"""Connects the dashboard cards: script, live data and uploads from the browser."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from aiohttp import BodyPartReader, web
import voluptuous as vol

from homeassistant.auth.models import User
from homeassistant.auth.permissions.const import POLICY_CONTROL
from homeassistant.components import websocket_api
from homeassistant.components.http import KEY_HASS, HomeAssistantView, StaticPathConfig
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DOMAIN, MAX_UPLOAD_BYTES, SIGNAL_UPDATE
from .content import Workspace, async_add_uploads, async_upload_file, check_room
from .coordinator import ToniesConfigEntry, ToniesCoordinator
from .entity import web_image

CARD_FILE = "tonies-cloud-cards.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILE}"
CHUNK = 1024 * 1024


async def async_setup_card(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, subscribe)
    if getattr(hass, "http", None) is None:
        return
    hass.http.register_view(UploadView)
    card = Path(__file__).parent / "frontend" / CARD_FILE
    changed = await hass.async_add_executor_job(lambda: int(card.stat().st_mtime))
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(card), False)])
    if "frontend" in hass.config.components:
        from homeassistant.components.frontend import add_extra_js_url

        add_extra_js_url(hass, f"{CARD_URL}?v={changed}")


def loaded(hass: HomeAssistant) -> list[ToniesConfigEntry]:
    return [e for e in hass.config_entries.async_entries(DOMAIN) if e.state is ConfigEntryState.LOADED]


def may_control(
    hass: HomeAssistant, user: User, coordinator: ToniesCoordinator, item_id: str, key: str = "chapters"
) -> bool:
    """People may change a tonie if they may control its entities."""
    if user.is_admin:
        return True
    entity = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{item_id}_{key}")
    return entity is not None and user.permissions.check_entity(entity, POLICY_CONTROL)


# ---------- data for the cards ----------
@callback
def _entities(hass: HomeAssistant, entry: ToniesConfigEntry) -> dict[str, dict[str, str]]:
    """Entity ids by item and key, because people may rename entities."""
    result: dict[str, dict[str, str]] = {}
    for entity in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id):
        item, _, rest = entity.unique_id.partition(f"_{entity.translation_key}")
        if entity.disabled_by is None and entity.translation_key:
            result.setdefault(item, {})[f"{entity.translation_key}{rest}"] = entity.entity_id
    return result


def _figure(c: ToniesCoordinator, box_id: str) -> dict[str, Any] | None:
    figure = c.figure(box_id)
    return {**figure, "image": web_image(figure["image"])} if figure else None


@callback
def card_data(hass: HomeAssistant) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Return live data and the collection."""
    data: dict[str, Any] = {"boxes": [], "creatives": [], "households": [], "messages": [], "ok": True, "played": {}}
    collection: list[dict[str, Any]] = []
    entries = loaded(hass)
    data["configured"], data["loaded"] = bool(hass.config_entries.async_entries(DOMAIN)), bool(entries)
    for entry in entries:
        c = entry.runtime_data
        entities = _entities(hass, entry)
        devices = {
            i[1]: d.id
            for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
            for i in d.identifiers if i[0] == DOMAIN
        }
        data["ok"] = data["ok"] and c.last_update_success
        for house in c.data["households"].values():
            data["households"].append({"id": house["id"], "name": house.get("name"), "collection_ok": c.collection_ok,
                                       "entities": entities.get(house["id"], {})})
        for i, box in c.data["boxes"].items():
            data["boxes"].append({
                "id": i, "device": devices.get(f"box_{i}"), "name": box.get("name") or i,
                "household": box["householdId"],
                "image": web_image(box.get("frontImageUrl")) or web_image(box.get("imageUrl")),
                "pending": box.get("settingsApplied") is False, "offline_mode": bool(box.get("offlineMode")),
                "generation": box.get("generation"), "tracker": c.trackers.get(i),
                "entities": entities.get(i, {}), "live": i in c.live, "figure": _figure(c, i),
                "bedtimes": [
                    {"id": b["id"], "name": b.get("name") or "", "sleep": b.get("sleepTime"),
                     "wake": b.get("wakeupTime"), "days": b.get("days") or []}
                    for b in c.bedtimes.get(i) or []
                ],
            })
        data["played"] |= {k: round(v) for k, v in c.figure_seconds.items()}
        for i, t in c.data["creatives"].items():
            data["creatives"].append({
                "id": i, "device": devices.get(f"creative_{i}"), "name": t.get("name") or i,
                "household": t["householdId"], "image": web_image(t.get("imageUrl")),
                "seconds": t.get("secondsPresent"), "left": t.get("secondsRemaining"),
                "converting": bool(t.get("transcoding")), "changed": t.get("lastUpdate"),
                "errors": [e.get("reason") for e in t.get("transcodingErrors") or []],
                "tune": c.tunes.get(i), "live": bool(t.get("live")), "private": bool(t.get("private")),
                "chapters": [
                    {"id": x.get("id"), "title": x.get("title") or "", "seconds": x.get("seconds") or 0,
                     "converting": bool(x.get("transcoding"))}
                    for x in t.get("chapters") or []
                ],
                "entities": entities.get(i, {}),
            })
        data["messages"] += [
            {"id": n["id"], "text": n.get("text") or "", "time": n.get("timestamp")}
            for n in c.data["notifications"] if not n.get("read")
        ]
        collection += [
            {**t, "image": web_image(t["image"]), "seen": c.first_seen.get(t["id"])}
            for t in c.collection.values()
        ]
    return data, collection


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@callback
def subscribe(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Send the data now and after every change. The collection only if it changed."""
    sent: list[Any] = [None, None]

    @callback
    def send() -> None:
        data, collection = card_data(hass)
        event: dict[str, Any] = {}
        if data != sent[0]:
            event["data"] = sent[0] = data
        if collection != sent[1]:
            event["collection"] = sent[1] = collection
        if event:
            connection.send_message(websocket_api.event_message(msg["id"], event))

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SIGNAL_UPDATE, send)
    connection.send_result(msg["id"])
    send()


# ---------- upload ----------
class UploadView(HomeAssistantView):
    """Takes a recording or a file from the card."""

    url = f"/api/{DOMAIN}/upload/{{tonie_id}}"
    name = f"api:{DOMAIN}:upload"

    async def post(self, request: web.Request, tonie_id: str) -> web.Response:
        hass = request.app[KEY_HASS]
        coordinator = next(
            (e.runtime_data for e in loaded(hass) if tonie_id in e.runtime_data.data["creatives"]), None
        )
        if coordinator is None:
            return self.json_message("gone", 404)
        if not may_control(hass, request["hass_user"], coordinator, tonie_id):
            return self.json_message("not_allowed", 403)
        request._client_max_size = MAX_UPLOAD_BYTES
        title, position = "", "auto"
        try:
            check_room(coordinator, tonie_id)
            async with Workspace(hass) as folder:
                path: Path | None = None
                reader = await request.multipart()
                while (part := await reader.next()) is not None:
                    if not isinstance(part, BodyPartReader):
                        continue
                    if part.name in ("title", "position"):
                        value = (await part.read_chunk(2048)).decode("utf-8", "replace")
                        title, position = (value, position) if part.name == "title" else (title, value)
                    elif part.name == "file" and path is None:
                        suffix = Path(part.filename or "").suffix.lower()
                        safe = suffix if suffix[1:].isalnum() and suffix.isascii() and len(suffix) < 6 else ".bin"
                        path = folder / f"upload{safe}"
                        await self._receive(hass, part, path)
                if path is None:
                    return self.json_message("empty", 400)
                upload = await async_upload_file(coordinator, path, title)
            if position not in ("start", "end"):
                position = "auto"
            await async_add_uploads(coordinator, tonie_id, [upload], position=position)
        except HomeAssistantError as err:
            return self.json_message(getattr(err, "translation_key", None) or "cloud_error", 400)
        except ValueError:
            return self.json_message("empty", 400)
        return self.json({"ok": True})

    @staticmethod
    async def _receive(hass: HomeAssistant, part: BodyPartReader, path: Path) -> None:
        file = await hass.async_add_executor_job(path.open, "wb")
        try:
            total = 0
            while chunk := await part.read_chunk(CHUNK):
                total += len(chunk)
                if total > MAX_UPLOAD_BYTES:
                    raise web.HTTPRequestEntityTooLarge(MAX_UPLOAD_BYTES, total)
                await hass.async_add_executor_job(file.write, chunk)
        finally:
            await hass.async_add_executor_job(file.close)
