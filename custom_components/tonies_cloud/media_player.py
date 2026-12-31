"""Player of a Toniebox 2."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.media_player import (
    BrowseMedia,
    MediaClass,
    MediaPlayerDeviceClass,
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
    MediaType,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .content import problem
from .coordinator import ToniesConfigEntry, ToniesCoordinator
from .entity import BoxEntity, add_dynamic, web_image
from .logic import Live
from .player import LEVELS, async_sleep_now

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ToniesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data
    add_dynamic(
        entry, async_add_entities,
        box=lambda i: [Player(c, i, "player")] if i in c.live else [],
    )


class Player(BoxEntity, MediaPlayerEntity):
    """Shows and controls what the box plays."""

    _attr_name = None
    _attr_device_class = MediaPlayerDeviceClass.SPEAKER
    _attr_media_content_type = MediaType.MUSIC
    _attr_media_image_remotely_accessible = True
    _attr_volume_step = 1 / LEVELS
    _attr_supported_features = (
        MediaPlayerEntityFeature.PLAY
        | MediaPlayerEntityFeature.PAUSE
        | MediaPlayerEntityFeature.NEXT_TRACK
        | MediaPlayerEntityFeature.PREVIOUS_TRACK
        | MediaPlayerEntityFeature.SEEK
        | MediaPlayerEntityFeature.VOLUME_SET
        | MediaPlayerEntityFeature.VOLUME_STEP
        | MediaPlayerEntityFeature.TURN_OFF
        | MediaPlayerEntityFeature.PLAY_MEDIA
        | MediaPlayerEntityFeature.BROWSE_MEDIA
    )

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, key: str) -> None:
        super().__init__(coordinator, item_id, key)

    @property
    def live(self) -> Live:
        return self.coordinator.live[self.item_id]

    @property
    def figure(self) -> dict[str, Any]:
        return self.coordinator.figure(self.item_id) or {}

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.push_connected

    @property
    def state(self) -> MediaPlayerState | None:
        live = self.live
        if live.online is False:
            return MediaPlayerState.OFF
        if not live.figure or live.ended:
            return MediaPlayerState.IDLE if live.online else None
        if live.paused:
            return MediaPlayerState.PAUSED
        return MediaPlayerState.BUFFERING if live.loading else MediaPlayerState.PLAYING

    @property
    def media_title(self) -> str | None:
        chapters, chapter = self.figure.get("chapters") or [], self.live.chapter
        if chapter is not None and 0 <= chapter < len(chapters) and chapters[chapter]["title"]:
            return chapters[chapter]["title"]
        return self.figure.get("title")

    @property
    def media_artist(self) -> str | None:
        return self.figure.get("title")

    @property
    def media_album_name(self) -> str | None:
        return self.figure.get("series")

    @property
    def media_image_url(self) -> str | None:
        return web_image(self.figure.get("image"))

    @property
    def media_track(self) -> int | None:
        return None if self.live.chapter is None else self.live.chapter + 1

    @property
    def media_duration(self) -> int | None:
        return None if self.live.duration is None else round(self.live.duration)

    @property
    def media_position(self) -> int | None:
        return None if self.live.position is None else round(self.live.position)

    @property
    def media_position_updated_at(self) -> datetime | None:
        return None if self.live.position is None else self.live.position_at

    @property
    def volume_level(self) -> float | None:
        return None if self.live.level is None else max(0.0, min(1.0, self.live.level / LEVELS))

    # ---------- commands ----------
    async def _send(self, name: str, payload: dict[str, Any]) -> None:
        await self.coordinator.async_command(self.item_id, (name, payload))

    async def _jump(self, chapter: int, seconds: float = 0) -> None:
        if not self.live.figure:
            raise problem("no_figure")
        total = len(self.figure.get("chapters") or [])
        if chapter < 0 or (total and chapter >= total):
            return
        await self._send("playback", {"action": "setPosition", "chapter": chapter, "ms": round(seconds * 1000)})

    async def async_media_play(self) -> None:
        await self._send("playback", {"action": "start"})

    async def async_media_pause(self) -> None:
        await self._send("playback", {"action": "pause"})

    async def async_media_next_track(self) -> None:
        await self._jump((self.live.chapter or 0) + 1)

    async def async_media_previous_track(self) -> None:
        await self._jump(max(0, (self.live.chapter or 0) - 1))

    async def async_media_seek(self, position: float) -> None:
        await self._jump(self.live.chapter or 0, position)

    async def async_set_volume_level(self, volume: float) -> None:
        await self._send("volume", {"level": max(0, min(LEVELS, round(volume * LEVELS)))})

    async def async_turn_off(self) -> None:
        await async_sleep_now(self.coordinator, self.item_id)

    async def async_play_media(self, media_type: MediaType | str, media_id: str, **kwargs: Any) -> None:
        """Play a chapter of the figure on the box: chapter:1 is the first one."""
        number = media_id.removeprefix("chapter:")
        if not number.isdecimal() or int(number) < 1:
            raise problem("no_chapter", chapter=media_id)
        await self._jump(int(number) - 1)

    async def async_browse_media(
        self, media_content_type: MediaType | str | None = None, media_content_id: str | None = None
    ) -> BrowseMedia:
        return BrowseMedia(
            media_class=MediaClass.ALBUM,
            media_content_id="chapters",
            media_content_type=MediaType.ALBUM,
            title=self.figure.get("title") or "Toniebox",
            can_play=False,
            can_expand=True,
            thumbnail=self.media_image_url,
            children_media_class=MediaClass.TRACK,
            children=[
                BrowseMedia(
                    media_class=MediaClass.TRACK,
                    media_content_id=f"chapter:{number}",
                    media_content_type=MediaType.TRACK,
                    title=chapter["title"] or str(number),
                    can_play=True,
                    can_expand=False,
                )
                for number, chapter in enumerate(self.figure.get("chapters") or [], 1)
            ],
        )
