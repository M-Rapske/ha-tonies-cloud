"""Everything that changes what is on a creative tonie."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
import logging
from pathlib import Path
import random
import shutil
import tempfile
from typing import Any
from urllib.parse import unquote, urlsplit

import aiohttp

from homeassistant.components import media_source
from homeassistant.components.media_player import BrowseError, async_process_play_media_url
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.network import NoURLAvailableError

from .const import AUDIO_TYPES, DOMAIN, MAX_FEED_BYTES, MAX_SECONDS, MAX_UPLOAD_BYTES
from .coordinator import ToniesCoordinator
from .logic import clean_title, natural, parse_feed, pick_episodes

_LOGGER = logging.getLogger(__name__)

DOWNLOAD_TIMEOUT = aiohttp.ClientTimeout(total=1800, sock_connect=30, sock_read=60)
CONVERT_TIMEOUT = 900
CHUNK = 1024 * 1024
BY_MIME = {"audio/mpeg": "mp3", "audio/mp3": "mp3", "audio/mp4": "m4a", "audio/x-m4a": "m4a",
           "audio/aac": "aac", "audio/ogg": "ogg", "audio/opus": "opus", "audio/flac": "flac",
           "audio/x-flac": "flac", "audio/wav": "wav", "audio/x-wav": "wav", "audio/webm": "webm"}

Chapters = list[dict[str, Any]]


def problem(key: str, **placeholders: str) -> ServiceValidationError:
    return ServiceValidationError(
        translation_domain=DOMAIN, translation_key=key, translation_placeholders=placeholders
    )


class Workspace:
    """A temporary folder that is always cleaned up."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    async def __aenter__(self) -> Path:
        self.path = Path(
            await self.hass.async_add_executor_job(lambda: tempfile.mkdtemp(prefix=f"{DOMAIN}_"))
        )
        return self.path

    async def __aexit__(self, *_: object) -> None:
        await self.hass.async_add_executor_job(lambda: shutil.rmtree(self.path, ignore_errors=True))


# ---------- chapters ----------
async def async_change_chapters(
    coordinator: ToniesCoordinator, tonie_id: str, change: Callable[[Chapters], Chapters]
) -> None:
    """Read the current chapters from the cloud, change them and write them back."""
    async with coordinator.tonie_lock(tonie_id):
        house = coordinator.data["creatives"][tonie_id]["householdId"]
        client = coordinator.client
        current = await coordinator.async_call(client.async_creative(house, tonie_id))
        chapters = current.get("chapters")
        if not isinstance(chapters, list):
            raise problem("cloud_error", error="chapters missing")
        new = change([dict(c) for c in chapters])
        if new == chapters:
            return
        answer = await coordinator.async_call(
            client.async_update_creative(house, tonie_id, {"chapters": new})
        )
        coordinator.async_take_creative(tonie_id, answer)
    await coordinator.async_request_refresh()


async def async_add_uploads(
    coordinator: ToniesCoordinator,
    tonie_id: str,
    uploads: list[tuple[str, str]],
    *,
    position: str = "auto",
    replace: bool = False,
) -> None:
    """Put uploaded files on the tonie. uploads: file id and title."""
    new = [
        {"id": file_id, "file": file_id, "title": title, "seconds": 0, "transcoding": False}
        for file_id, title in uploads
    ]
    first = position == "start" or (
        position == "auto" and bool(coordinator.data["creatives"][tonie_id].get("live"))
    )
    if replace:
        await async_change_chapters(coordinator, tonie_id, lambda _: new)
    elif first:
        await async_change_chapters(coordinator, tonie_id, lambda c: [*new, *c])
    else:
        async with coordinator.tonie_lock(tonie_id):
            house = coordinator.data["creatives"][tonie_id]["householdId"]
            for file_id, title in uploads:
                answer = await coordinator.async_call(
                    coordinator.client.async_add_chapter(house, tonie_id, title, file_id)
                )
                coordinator.async_take_creative(tonie_id, answer)
        await coordinator.async_request_refresh()


def check_room(coordinator: ToniesCoordinator, tonie_id: str) -> None:
    """Stop before a long upload if nothing fits any more."""
    tonie = coordinator.data["creatives"][tonie_id]
    left, chapters = tonie.get("secondsRemaining"), tonie.get("chaptersRemaining")
    if (left is not None and left < 1) or chapters == 0:
        raise problem("full")


# ---------- files ----------
async def _async_convert(source: Path) -> Path:
    """Turn any audio into MP3 with the FFmpeg that comes with Home Assistant."""
    target = source.with_name("converted.mp3")
    try:
        process = await asyncio.create_subprocess_exec(
            "ffmpeg", "-nostdin", "-loglevel", "error", "-protocol_whitelist", "file,pipe",
            "-i", f"file:{source}", "-vn", "-map", "0:a:0", "-c:a", "libmp3lame", "-b:a", "160k",
            f"file:{target}",
            stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.PIPE,
        )
    except OSError as err:
        raise problem("format") from err
    try:
        _, stderr = await asyncio.wait_for(process.communicate(), CONVERT_TIMEOUT)
    except BaseException as err:
        if process.returncode is None:
            process.kill()
            await process.wait()
        if isinstance(err, TimeoutError):
            raise problem("format") from err
        raise
    if process.returncode:
        _LOGGER.debug("FFmpeg: %s", stderr.decode(errors="replace")[-500:])
        raise problem("format")
    return target


async def async_upload_file(coordinator: ToniesCoordinator, path: Path, title: str) -> tuple[str, str]:
    """Upload a local file, converted if necessary. Returns file id and title."""
    hass = coordinator.hass

    def size() -> int:
        return path.stat().st_size

    try:
        bytes_ = await hass.async_add_executor_job(size)
    except OSError as err:
        raise problem("not_found") from err
    if not bytes_:
        raise problem("empty")
    if bytes_ > MAX_UPLOAD_BYTES:
        raise problem("too_large")

    async def send(source: Path, extension: str) -> str:
        file = await hass.async_add_executor_job(source.open, "rb")
        try:
            return await coordinator.async_call(
                coordinator.client.async_upload(file, f"audio.{extension}", AUDIO_TYPES[extension])
            )
        finally:
            await hass.async_add_executor_job(file.close)

    extension = path.suffix.lower().lstrip(".")
    if extension in AUDIO_TYPES:
        return await send(path, extension), clean_title(title)
    async with Workspace(hass) as folder:
        link = folder / "source"
        await hass.async_add_executor_job(lambda: link.symlink_to(path.resolve()))
        return await send(await _async_convert(link), "mp3"), clean_title(title)


async def async_download(hass: HomeAssistant, url: str, folder: Path) -> Path:
    """Download audio into the folder. The type comes from the server or the address."""
    if urlsplit(url).scheme not in ("http", "https"):
        raise problem("address")
    try:
        async with async_get_clientsession(hass).get(url, timeout=DOWNLOAD_TIMEOUT) as resp:
            if resp.status != 200:
                raise problem("download", error=f"HTTP {resp.status}")
            extension = Path(unquote(urlsplit(url).path)).suffix.lower().lstrip(".")
            if extension not in AUDIO_TYPES:
                extension = BY_MIME.get(resp.content_type, "bin")
            target = folder / f"audio.{extension}"
            file = await hass.async_add_executor_job(target.open, "wb")
            try:
                total = 0
                async for chunk in resp.content.iter_chunked(CHUNK):
                    total += len(chunk)
                    if total > MAX_UPLOAD_BYTES:
                        raise problem("too_large")
                    await hass.async_add_executor_job(file.write, chunk)
            finally:
                await hass.async_add_executor_job(file.close)
            return target
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        raise problem("download", error=type(err).__name__) from err


async def async_upload_url(coordinator: ToniesCoordinator, url: str, title: str | None) -> tuple[str, str]:
    name = title or Path(unquote(urlsplit(url).path)).stem
    async with Workspace(coordinator.hass) as folder:
        return await async_upload_file(coordinator, await async_download(coordinator.hass, url, folder), name)


async def async_upload_media(
    coordinator: ToniesCoordinator, media_id: str, title: str | None
) -> tuple[str, str]:
    """Upload something from the media browser, speech from a TTS service included."""
    hass = coordinator.hass
    if not media_source.is_media_source_id(media_id):
        return await async_upload_url(coordinator, media_id, title)
    try:
        media = await media_source.async_resolve_media(hass, media_id, None)
        path = getattr(media, "path", None)
        name = title or Path(unquote(urlsplit(media_id).path)).stem
        if path is not None:
            return await async_upload_file(coordinator, Path(path), name)
        url = async_process_play_media_url(hass, media.url)
    except (media_source.Unresolvable, NoURLAvailableError) as err:
        raise problem("not_found") from err
    return await async_upload_url(coordinator, url, name)


# ---------- podcasts and folders ----------
async def async_load_podcast(
    coordinator: ToniesCoordinator, tonie_id: str, feed_url: str, *,
    episodes: int, order: str, replace: bool, max_minutes: int,
) -> list[str]:
    """Put episodes of a podcast on a tonie. Returns the titles, empty if nothing changed."""
    hass = coordinator.hass
    if urlsplit(feed_url).scheme not in ("http", "https"):
        raise problem("address")
    try:
        async with async_get_clientsession(hass).get(feed_url, timeout=DOWNLOAD_TIMEOUT) as resp:
            if resp.status != 200:
                raise problem("download", error=f"HTTP {resp.status}")
            data = bytearray()
            async for chunk in resp.content.iter_chunked(CHUNK):
                data += chunk
                if len(data) > MAX_FEED_BYTES:
                    raise problem("too_large")
        items = await hass.async_add_executor_job(parse_feed, bytes(data))
    except (aiohttp.ClientError, TimeoutError) as err:
        raise problem("download", error=type(err).__name__) from err
    except ValueError as err:
        raise problem("feed") from err
    if order == "oldest":
        items.reverse()
    elif order == "random":
        random.shuffle(items)
    tonie = coordinator.data["creatives"][tonie_id]
    present = [c.get("title") for c in tonie.get("chapters") or []]
    room: float = min(max_minutes * 60, MAX_SECONDS)
    if not replace:
        items = [e for e in items if e["title"] not in present]
        left = tonie.get("secondsRemaining")
        room = min(room, left if left is not None else room)
    chosen = pick_episodes(items, episodes, room)
    titles = [e["title"] for e in chosen]
    if not chosen:
        if replace:
            raise problem("feed")
        return []
    if replace and order != "random" and titles == present:
        return []  # already on the tonie, no need to convert again
    uploads = [await async_upload_url(coordinator, e["url"], e["title"]) for e in chosen]
    await async_add_uploads(coordinator, tonie_id, uploads, replace=replace)
    return titles


async def async_load_folder(
    coordinator: ToniesCoordinator, tonie_id: str, folder: str, *,
    count: int, order: str, replace: bool,
) -> list[str]:
    """Put audio files of a media folder on a tonie. Returns the titles."""
    try:
        content = await media_source.async_browse_media(coordinator.hass, folder)
    except (BrowseError, media_source.Unresolvable) as err:
        raise problem("not_found") from err
    files = [
        c for c in content.children or []
        if c.can_play and str(c.media_content_type).startswith(("audio", "music"))
    ]
    if not files:
        raise problem("folder_empty")
    files.sort(key=lambda c: natural(c.title))
    if order == "random":
        random.shuffle(files)
    elif order == "reverse":
        files.reverse()
    tonie = coordinator.data["creatives"][tonie_id]
    present = [c.get("title") for c in tonie.get("chapters") or []]
    chosen = [(f.media_content_id, clean_title(Path(f.title).stem)) for f in files]
    if not replace:
        chosen = [c for c in chosen if c[1] not in present]
    chosen = chosen[:count]
    titles = [t for _, t in chosen]
    if not chosen or (replace and order != "random" and titles == present):
        return []
    uploads = [await async_upload_media(coordinator, media, title) for media, title in chosen]
    await async_add_uploads(coordinator, tonie_id, uploads, replace=replace)
    return titles

