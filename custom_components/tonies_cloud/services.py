"""Actions."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components.media_source import is_media_source_id
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import Unauthorized
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.util import dt as dt_util

from .card import card_data, loaded, may_control
from .const import DOMAIN, MAX_CHAPTERS
from .content import (
    async_add_uploads,
    async_change_chapters,
    async_load_folder,
    async_load_podcast,
    async_upload_file,
    async_upload_media,
    async_upload_url,
    check_room,
    problem,
)
from .coordinator import ToniesCoordinator
from .logic import clean_title, find_chapter, seconds_until, sort_chapters
from .player import MAX_TIMER, MIN_TIMER, TONES, async_sleep_timer

DEVICE = {vol.Required("device_id"): cv.string}
CHAPTER = {**DEVICE, vol.Required("chapter"): cv.string}

ADD = vol.All(
    vol.Schema(
        {
            **DEVICE,
            vol.Exclusive("media", "source"): vol.Any(
                cv.string, vol.Schema({vol.Required("media_content_id"): cv.string}, extra=vol.ALLOW_EXTRA)
            ),
            vol.Exclusive("url", "source"): cv.url,
            vol.Exclusive("path", "source"): cv.string,
            vol.Optional("title"): cv.string,
            vol.Optional("position", default="auto"): vol.In(["auto", "start", "end"]),
            vol.Optional("replace", default=False): cv.boolean,
        }
    ),
    cv.has_at_least_one_key("media", "url", "path"),
)
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
BEDTIME_FIELDS = {
    "name": "name", "sleep_time": "sleepTime", "wakeup_time": "wakeupTime", "days": "days", "enabled": "enabled",
}
PERCENT = vol.All(vol.Coerce(int), vol.Range(min=0, max=100))
COUNT = vol.All(vol.Coerce(int), vol.Range(min=1, max=MAX_CHAPTERS))


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register all actions."""

    async def check(call: ServiceCall, coordinator: ToniesCoordinator, tonie_id: str) -> None:
        if call.context.user_id:
            user = await hass.auth.async_get_user(call.context.user_id)
            if user is None or not may_control(hass, user, coordinator, tonie_id):
                raise Unauthorized(context=call.context)

    async def admin_only(call: ServiceCall) -> None:
        """Automations with their own trigger have no user and may go on."""
        if call.context.user_id:
            user = await hass.auth.async_get_user(call.context.user_id)
            if user is None or not user.is_admin:
                raise Unauthorized(context=call.context)

    async def target(call: ServiceCall) -> tuple[ToniesCoordinator, str]:
        """The creative tonie behind a device."""
        device = dr.async_get(hass).async_get(call.data["device_id"])
        keys = {i[1] for i in device.identifiers if i[0] == DOMAIN} if device else set()
        for entry in loaded(hass):
            for tonie_id in entry.runtime_data.data["creatives"]:
                if f"creative_{tonie_id}" in keys:
                    await check(call, entry.runtime_data, tonie_id)
                    return entry.runtime_data, tonie_id
        raise problem("no_creative")

    async def figure(call: ServiceCall) -> tuple[ToniesCoordinator, str, str]:
        """Any tonie by its id."""
        tonie_id = call.data["tonie_id"]
        for entry in loaded(hass):
            c = entry.runtime_data
            if tonie_id in c.collection:
                house = c.collection[tonie_id]["household"]
            elif tonie_id in c.data["creatives"]:
                house = c.data["creatives"][tonie_id]["householdId"]
            else:
                continue
            await admin_only(call)
            return c, house, tonie_id
        raise problem("gone")

    async def box(call: ServiceCall) -> tuple[ToniesCoordinator, str]:
        """The Toniebox 2 behind a device."""
        device = dr.async_get(hass).async_get(call.data["device_id"])
        keys = {i[1] for i in device.identifiers if i[0] == DOMAIN} if device else set()
        for entry in loaded(hass):
            c = entry.runtime_data
            for box_id in c.live:
                if f"box_{box_id}" in keys and box_id in c.data["boxes"]:
                    if call.context.user_id:
                        user = await hass.auth.async_get_user(call.context.user_id)
                        if user is None or not may_control(hass, user, c, box_id, "firmware"):
                            raise Unauthorized(context=call.context)
                    return c, box_id
        raise problem("no_box2")

    async def sleep_timer(call: ServiceCall) -> None:
        c, box_id = await box(call)
        await async_sleep_timer(c, box_id, call.data["minutes"] * 60)

    async def set_alarm(call: ServiceCall) -> None:
        c, box_id = await box(call)
        d = call.data
        zone = dt_util.get_time_zone(c.data["boxes"][box_id].get("timezone") or "") or dt_util.get_default_time_zone()
        seconds = seconds_until(d["time"], dt_util.utcnow().astimezone(zone))
        if not MIN_TIMER <= seconds <= MAX_TIMER:
            raise problem("alarm_range")
        await async_sleep_timer(
            c, box_id, seconds, {"tone": d["tone"], "volume": d["volume"], "light": d["morning_light"]}
        )

    async def save_bedtime(call: ServiceCall) -> None:
        c, box_id = await box(call)
        fields = {api: call.data[key] for key, api in BEDTIME_FIELDS.items() if key in call.data}
        for key in ("sleepTime", "wakeupTime"):
            if key in fields:
                fields[key] = fields[key].strftime("%H:%M")
        bedtime = call.data.get("bedtime_id")
        if not bedtime and not {"sleepTime", "wakeupTime", "days"} <= fields.keys():
            raise problem("bedtime_incomplete")
        house = c.data["boxes"][box_id]["householdId"]
        await c.async_call(c.client.async_save_bedtime(
            house, box_id, bedtime, fields if bedtime else {"name": "Home Assistant", "enabled": True, **fields}
        ))
        await c.async_refresh()

    async def delete_bedtime(call: ServiceCall) -> None:
        c, box_id = await box(call)
        await c.async_call(
            c.client.async_delete_bedtime(c.data["boxes"][box_id]["householdId"], box_id, call.data["bedtime_id"])
        )
        await c.async_refresh()

    async def add_audio(call: ServiceCall) -> None:
        c, tonie_id = await target(call)
        data = call.data
        media = data.get("media")
        if isinstance(media, dict):
            media = media["media_content_id"]
        # Home Assistant requests the address itself and reaches the local network
        if data.get("url") or (media and not is_media_source_id(media)):
            await admin_only(call)
        if not data["replace"]:
            check_room(c, tonie_id)
        title = data.get("title")
        if media:
            upload = await async_upload_media(c, media, title)
        elif url := data.get("url"):
            upload = await async_upload_url(c, url, title)
        else:
            path = Path(data["path"])
            if not await hass.async_add_executor_job(hass.config.is_allowed_path, str(path)):
                raise problem("path")
            upload = await async_upload_file(c, path, title or path.stem)
        await async_add_uploads(c, tonie_id, [upload], position=data["position"], replace=data["replace"])

    async def load_podcast(call: ServiceCall) -> ServiceResponse:
        c, tonie_id = await target(call)
        await admin_only(call)  # Home Assistant requests the feed and its episodes itself
        d = call.data
        titles = await async_load_podcast(
            c, tonie_id, d["feed_url"], episodes=d["episodes"], order=d["order"],
            replace=d["replace"], max_minutes=d["max_minutes"],
        )
        return {"added": list(titles)}

    async def load_folder(call: ServiceCall) -> ServiceResponse:
        c, tonie_id = await target(call)
        d = call.data
        titles = await async_load_folder(
            c, tonie_id, d["folder"], count=d["count"], order=d["order"], replace=d["replace"]
        )
        return {"added": list(titles)}

    def index(chapters: list[dict[str, Any]], wanted: str) -> int:
        try:
            return find_chapter(chapters, wanted)
        except ValueError as err:
            raise problem("no_chapter", chapter=wanted) from err

    def edit(change: Callable[[list[dict[str, Any]], dict[str, Any]], list[dict[str, Any]]]) -> Callable[
        [ServiceCall], Awaitable[None]
    ]:
        async def handler(call: ServiceCall) -> None:
            c, tonie_id = await target(call)
            await async_change_chapters(c, tonie_id, lambda chapters: change(chapters, call.data))

        return handler

    def remove(chapters: list[dict[str, Any]], d: dict[str, Any]) -> list[dict[str, Any]]:
        del chapters[index(chapters, d["chapter"])]
        return chapters

    def rename(chapters: list[dict[str, Any]], d: dict[str, Any]) -> list[dict[str, Any]]:
        chapters[index(chapters, d["chapter"])]["title"] = clean_title(d["title"])
        return chapters

    def move(chapters: list[dict[str, Any]], d: dict[str, Any]) -> list[dict[str, Any]]:
        chapter = chapters.pop(index(chapters, d["chapter"]))
        chapters.insert(min(d["position"] - 1, len(chapters)), chapter)
        return chapters

    def edit_all(chapters: list[dict[str, Any]], d: dict[str, Any]) -> list[dict[str, Any]]:
        """Several changes at once. Chapters nobody mentioned stay, so nothing gets lost by accident."""
        order = {key: i for i, key in enumerate(d["order"])}
        chapters = [c for c in chapters if c.get("id") not in d["remove"]]
        for chapter in chapters:
            if title := d["titles"].get(chapter.get("id")):
                chapter["title"] = clean_title(title)
        return sorted(chapters, key=lambda c: order.get(c.get("id"), len(order)))

    async def set_lock(call: ServiceCall) -> None:
        c, house, tonie_id = await figure(call)
        if tonie_id not in c.collection:
            raise problem("gone")
        await c.async_call(c.client.async_lock_tonie(house, tonie_id, call.data["locked"]))
        c.collection[tonie_id] = {**c.collection[tonie_id], "locked": call.data["locked"]}
        c.async_changed()

    async def remove_tune(call: ServiceCall) -> None:
        c, house, tonie_id = await figure(call)
        await c.async_call(c.client.async_remove_tune(house, tonie_id))
        await c.async_full_refresh()

    async def read_messages(call: ServiceCall) -> None:
        for entry in loaded(hass):
            c = entry.runtime_data
            for message in c.data["notifications"]:
                if not message.get("read"):
                    await c.async_call(c.client.async_read_notification(message["id"]))
                    message["read"] = True
            c.async_changed()

    async def refresh(call: ServiceCall) -> None:
        for entry in loaded(hass):
            await entry.runtime_data.async_full_refresh()

    async def get_collection(call: ServiceCall) -> ServiceResponse:
        search = (call.data.get("search") or "").casefold()
        return {
            "tonies": [
                t for t in card_data(hass)[1]
                if search in f"{t['title']} {t['series'] or ''}".casefold()
            ]
        }

    def register(name: str, handler: Any, schema: Any, response: SupportsResponse = SupportsResponse.NONE) -> None:
        hass.services.async_register(
            DOMAIN, name, handler, schema=schema if isinstance(schema, vol.All) else vol.Schema(schema),
            supports_response=response,
        )

    register("add_audio", add_audio, ADD)
    register("load_podcast", load_podcast, {
        **DEVICE, vol.Required("feed_url"): cv.url, vol.Optional("episodes", default=3): COUNT,
        vol.Optional("order", default="newest"): vol.In(["newest", "oldest", "random"]),
        vol.Optional("max_minutes", default=85): vol.All(vol.Coerce(int), vol.Range(min=1, max=90)),
        vol.Optional("replace", default=True): cv.boolean,
    }, SupportsResponse.OPTIONAL)
    register("load_folder", load_folder, {
        **DEVICE, vol.Required("folder"): cv.string, vol.Optional("count", default=5): COUNT,
        vol.Optional("order", default="name"): vol.In(["name", "reverse", "random"]),
        vol.Optional("replace", default=True): cv.boolean,
    }, SupportsResponse.OPTIONAL)
    register("remove_chapter", edit(remove), CHAPTER)
    register("rename_chapter", edit(rename), {**CHAPTER, vol.Required("title"): cv.string})
    register("move_chapter", edit(move), {**CHAPTER, vol.Required("position"): COUNT})
    register("sort_chapters", edit(lambda c, d: sort_chapters(c, d["order"])), {
        **DEVICE, vol.Optional("order", default="title"): vol.In(["title", "duration", "reverse", "random"]),
    })
    register("edit_chapters", edit(edit_all), {
        **DEVICE, vol.Optional("order", default=list): [cv.string],
        vol.Optional("titles", default=dict): {cv.string: cv.string},
        vol.Optional("remove", default=list): [cv.string],
    })
    register("clear", edit(lambda c, d: []), DEVICE)
    register("set_lock", set_lock, {vol.Required("tonie_id"): cv.string, vol.Required("locked"): cv.boolean})
    register("remove_tune", remove_tune, {vol.Required("tonie_id"): cv.string})
    register("sleep_timer", sleep_timer, {
        **DEVICE, vol.Required("minutes"): vol.All(vol.Coerce(int), vol.Range(min=0, max=1092)),
    })
    register("set_alarm", set_alarm, {
        **DEVICE, vol.Required("time"): cv.time, vol.Optional("tone", default="morning_glow"): vol.In(list(TONES)),
        vol.Optional("volume", default=50): PERCENT, vol.Optional("morning_light", default=True): cv.boolean,
    })
    register("save_bedtime", save_bedtime, {
        **DEVICE, vol.Optional("bedtime_id"): cv.string, vol.Optional("name"): cv.string,
        vol.Optional("sleep_time"): cv.time, vol.Optional("wakeup_time"): cv.time,
        vol.Optional("days"): vol.All(cv.ensure_list, [vol.In(DAYS)]), vol.Optional("enabled"): cv.boolean,
    })
    register("delete_bedtime", delete_bedtime, {**DEVICE, vol.Required("bedtime_id"): cv.string})
    register("read_messages", read_messages, {})
    register("refresh", refresh, {})
    register("get_collection", get_collection, {vol.Optional("search"): cv.string}, SupportsResponse.ONLY)
