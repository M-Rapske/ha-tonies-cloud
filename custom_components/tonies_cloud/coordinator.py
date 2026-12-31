"""Keeps the data of one tonies account up to date."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import datetime, timedelta
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, STATE_HOME, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_call_later,
    async_track_state_change_event,
    async_track_time_change,
)
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import ToniesAuthError, ToniesClient, ToniesError
from .const import (
    COLLECTION_INTERVAL,
    CONF_SCAN_INTERVAL,
    CONF_TRACKERS,
    CONVERTING_INTERVAL,
    DEFAULT_SCAN_MINUTES,
    DOMAIN,
    SIGNAL_UPDATE,
)
from .logic import Live, Schedule, Usage, content_tonie, is_live

if TYPE_CHECKING:
    from .push import PushChannel

_LOGGER = logging.getLogger(__name__)

type ToniesConfigEntry = ConfigEntry[ToniesCoordinator]
type FigureListener = Callable[[str, str, dict[str, Any]], None]
type CollectionListener = Callable[[str, dict[str, Any]], None]

SAVE_DELAY = 30
REMOVE_AFTER = timedelta(minutes=30)


def storage(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    return Store(hass, 1, f"{DOMAIN}.{entry_id}")


class ToniesCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """data: households, boxes, creatives and notifications, each by id."""

    config_entry: ToniesConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ToniesConfigEntry, client: ToniesClient) -> None:
        minutes = int(entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_MINUTES))
        self.normal_interval = timedelta(minutes=minutes)
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=self.normal_interval
        )
        self.client = client
        self.store = storage(hass, entry.entry_id)
        self.schedules: dict[str, Schedule] = {}
        self.usage: dict[str, Usage] = {}
        self.trackers: dict[str, str | None] = {}
        self.collection: dict[str, dict[str, Any]] = {}
        self.collection_ok = False
        self.first_seen: dict[str, str | None] = {}
        self._baseline = False
        self._collection_at: datetime | None = None
        self._collection_failed = False
        self._stored_usage: dict[str, Any] = {}
        self._listeners_collection: list[CollectionListener] = []
        self.live: dict[str, Live] = {}
        self.played: dict[str, Usage] = {}
        self.figure_seconds: dict[str, float] = {}
        self.bedtimes: dict[str, list[dict[str, Any]]] = {}
        self._stored_played: dict[str, Any] = {}
        self._listeners_figure: list[FigureListener] = []
        self._push: PushChannel | None = None
        self._push_task: asyncio.Task[None] | None = None
        self._fresh = False
        self.tunes: dict[str, str] = {}
        self._missing: dict[str, datetime] = {}
        self._unsub_trackers: CALLBACK_TYPE | None = None
        self._unsub_wake: CALLBACK_TYPE | None = None
        self._schedule_busy = asyncio.Lock()
        self._tonie_locks: dict[str, asyncio.Lock] = {}

    # ---------- storage ----------
    async def async_load(self) -> None:
        stored = await self.store.async_load() or {}
        self.schedules = {k: Schedule.load(v) for k, v in (stored.get("schedules") or {}).items()}
        self._stored_usage = stored.get("usage") or {}
        self._stored_played = stored.get("played") or {}
        self.figure_seconds = stored.get("figure_seconds") or {}
        self.first_seen = stored.get("first_seen") or {}
        self._baseline = bool(stored.get("baseline"))

    def _dump(self) -> dict[str, Any]:
        return {
            "schedules": {k: vars(v).copy() for k, v in self.schedules.items()},
            "usage": {**self._stored_usage, **{k: v.dump() for k, v in self.usage.items()}},
            "played": {**self._stored_played, **{k: v.dump() for k, v in self.played.items()}},
            "figure_seconds": {k: round(v) for k, v in self.figure_seconds.items()},
            "first_seen": self.first_seen,
            "baseline": self._baseline,
        }

    @callback
    def save(self) -> None:
        self.store.async_delay_save(self._dump, SAVE_DELAY)

    # ---------- cloud ----------
    async def _async_update_data(self) -> dict[str, Any]:
        try:
            data = await self._async_fetch()
        except ToniesAuthError as err:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key="login_failed"
            ) from err
        except ToniesError as err:
            raise UpdateFailed(str(err)) from err
        self._fresh = True
        converting = any(t.get("transcoding") for t in data["creatives"].values())
        self.update_interval = CONVERTING_INTERVAL if converting else self.normal_interval
        for box_id in data["boxes"]:
            self.schedules.setdefault(box_id, Schedule())
            if box_id not in self.usage:
                self.usage[box_id] = Usage.load(self._stored_usage.get(box_id))
            if is_live(data["boxes"][box_id]) and box_id not in self.live:
                self.live[box_id] = Live()
                self.played[box_id] = Usage.load(self._stored_played.get(box_id))
        return data

    async def _async_fetch(self) -> dict[str, Any]:
        client = self.client
        houses = await client.async_households()
        boxes, creatives = {}, {}
        for house in houses:
            for box in await client.async_boxes(house["id"]):
                boxes[box["id"]] = {**box, "householdId": house["id"]}
                if "sleepTimerAlarm" in (box.get("features") or []):
                    await self._async_fetch_bedtimes(house["id"], box["id"])
            for tonie in await client.async_creatives(house["id"]):
                creatives[tonie["id"]] = {**tonie, "householdId": house["id"]}
        await self._async_fetch_collection()
        try:
            notifications = await client.async_notifications()
        except ToniesAuthError:
            raise
        except ToniesError as err:
            _LOGGER.debug("Notifications not available: %s", err)
            notifications = (self.data or {}).get("notifications", [])
        return {
            "households": {h["id"]: h for h in houses},
            "boxes": boxes,
            "creatives": creatives,
            "notifications": notifications,
        }

    async def _async_fetch_bedtimes(self, house: str, box_id: str) -> None:
        try:
            self.bedtimes[box_id] = await self.client.async_bedtimes(house, box_id)
        except ToniesAuthError:
            raise
        except ToniesError as err:
            _LOGGER.debug("Bedtimes not available: %s", err)

    async def _async_fetch_collection(self) -> None:
        now = dt_util.utcnow()
        if self._collection_at and now - self._collection_at < COLLECTION_INTERVAL:
            return
        try:
            nodes, tunes = await self.client.async_collection()
            found = {n["id"]: content_tonie(n, tunes) for n in nodes if n.get("id")}
        except ToniesAuthError:
            raise
        except (ToniesError, KeyError, TypeError, AttributeError) as err:
            if not self._collection_failed:
                _LOGGER.warning("The tonie collection could not be read: %s", err)
            self._collection_failed = True
            return
        self._collection_failed, self._collection_at = False, now
        self._compare_collection(found, now)
        self.tunes = tunes
        self.collection, self.collection_ok = found, True

    def _compare_collection(self, found: dict[str, dict[str, Any]], now: datetime) -> None:
        """Remember when a tonie turned up. The first list is only the starting point."""
        changed = False
        for tonie_id, tonie in found.items():
            if tonie_id not in self.first_seen:
                self.first_seen[tonie_id] = now.isoformat() if self._baseline else None
                changed = True
            if self.collection_ok and tonie_id not in self.collection:
                self._tell("added", tonie)
        if self.collection_ok:
            for tonie_id, tonie in self.collection.items():
                if tonie_id not in found:
                    self._tell("removed", tonie)
        if changed or not self._baseline:
            self._baseline = True
            self.save()

    @callback
    def _tell(self, kind: str, tonie: dict[str, Any]) -> None:
        for listener in list(self._listeners_collection):
            listener(kind, tonie)

    @callback
    def async_listen_collection(self, listener: CollectionListener) -> CALLBACK_TYPE:
        self._listeners_collection.append(listener)
        return lambda: self._listeners_collection.remove(listener)

    async def async_full_refresh(self) -> None:
        """Read everything again, the collection too."""
        self._collection_at = None
        await self.async_refresh()

    @callback
    def async_changed(self) -> None:
        """Data changed without a request to the cloud."""
        self.async_update_listeners()

    @callback
    def async_update_listeners(self) -> None:
        super().async_update_listeners()
        async_dispatcher_send(self.hass, SIGNAL_UPDATE)

    # ---------- changes ----------
    def tonie_lock(self, tonie_id: str) -> asyncio.Lock:
        return self._tonie_locks.setdefault(tonie_id, asyncio.Lock())

    async def async_call(self, action: Any) -> Any:
        """Run a change and turn errors into messages for people."""
        try:
            return await action
        except ToniesAuthError as err:
            self.config_entry.async_start_reauth(self.hass)
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="login_failed"
            ) from err
        except ToniesError as err:
            key = {403: "not_allowed", 404: "gone", 429: "too_many"}.get(err.status or 0, "cloud_error")
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=key,
                translation_placeholders={"error": str(err)},
            ) from err

    async def async_set_box(self, box_id: str, **fields: Any) -> None:
        box = self.data["boxes"][box_id]
        answer = await self.async_call(self.client.async_update_box(box["householdId"], box_id, fields))
        current = self.data["boxes"].get(box_id, box)
        self.data["boxes"][box_id] = {
            **current, "settingsApplied": False, **fields,
            **(answer if isinstance(answer, dict) and answer.get("id") else {}),
            "householdId": box["householdId"],
        }
        self.async_changed()

    @callback
    def async_take_creative(self, tonie_id: str, answer: Any, **fields: Any) -> None:
        """Show the answer of a change right away and follow the conversion."""
        old = self.data["creatives"].get(tonie_id)
        if old is None:
            return
        new = {**old, **fields}
        if isinstance(answer, dict) and answer.get("id"):
            new.update(answer)
        new["householdId"] = old["householdId"]
        self.data["creatives"][tonie_id] = new
        self.async_changed()

    async def async_set_creative(self, tonie_id: str, **fields: Any) -> None:
        async with self.tonie_lock(tonie_id):
            house = self.data["creatives"][tonie_id]["householdId"]
            answer = await self.async_call(self.client.async_update_creative(house, tonie_id, fields))
            self.async_take_creative(tonie_id, answer, **fields)

    # ---------- schedule ----------
    async def async_set_schedule(self, box_id: str, **changes: Any) -> None:
        schedule = self.schedules[box_id]
        for key, value in changes.items():
            setattr(schedule, key, value)
        schedule.applied = None
        self.save()
        self.async_changed()
        await self.async_run_schedules()

    async def async_run_schedules(self) -> None:
        """Bring boxes to the settings of the current period, once per switch.

        Runs every minute, so a failed attempt is repeated and a switch
        that was missed while Home Assistant was off is caught up. Manual changes stay until
        the next switch.
        """
        if self._schedule_busy.locked() or not self.data:
            return
        async with self._schedule_busy:
            now = dt_util.now()
            for box_id, schedule in list(self.schedules.items()):
                box = self.data["boxes"].get(box_id)
                if box is None or not schedule.enabled:
                    continue
                period, key = schedule.period(now)
                if schedule.applied == key:
                    continue
                fields = {k: v for k, v in schedule.wanted(period).items() if box.get(k) != v}
                if fields:
                    try:
                        await self.async_set_box(box_id, **fields)
                    except HomeAssistantError as err:
                        _LOGGER.debug("Schedule not applied yet: %s", err)
                        continue
                if schedule.period(dt_util.now())[1] == key and schedule.enabled:
                    schedule.applied = key
                    self.save()

    # ---------- time awake ----------
    def _find_tracker(self, box_id: str) -> str | None:
        """Find the device tracker of a box: chosen in the options or by MAC address."""
        chosen = (self.config_entry.options.get(CONF_TRACKERS) or {}).get(box_id)
        if chosen:
            return chosen
        mac = self.data["boxes"][box_id].get("macAddress")
        if not mac:
            return None
        mac = dr.format_mac(mac)
        for state in self.hass.states.async_all("device_tracker"):
            found = state.attributes.get("mac")
            if found and dr.format_mac(str(found)) == mac:
                return state.entity_id
        devices, entities = dr.async_get(self.hass), er.async_get(self.hass)
        connection = {(dr.CONNECTION_NETWORK_MAC, mac)}
        if hasattr(devices, "async_get_devices"):
            matches = devices.async_get_devices(connections=connection)
        else:
            match = devices.async_get_device(connections=connection)
            matches = [match] if match else []
        for device in matches:
            for entity in er.async_entries_for_device(entities, device.id):
                if entity.domain == "device_tracker":
                    return entity.entity_id
        return None

    @callback
    def _refresh_trackers(self) -> None:
        trackers = {box_id: self._find_tracker(box_id) for box_id in self.data["boxes"]}
        if trackers == self.trackers and self._unsub_trackers:
            return
        self.trackers = trackers
        if self._unsub_trackers:
            self._unsub_trackers()
        ids = sorted({t for t in trackers.values() if t})
        self._unsub_trackers = (
            async_track_state_change_event(self.hass, ids, self._tracker_changed) if ids else None
        )

    def tracker_known(self, box_id: str) -> bool:
        if box_id in self.live:
            return self.push_connected and self.live[box_id].online is not None
        tracker = self.trackers.get(box_id)
        state = self.hass.states.get(tracker) if tracker else None
        return state is not None and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)

    @callback
    def _count(self) -> bool:
        """Update the time awake of all boxes. Returns whether a box woke up."""
        now, woke = dt_util.now(), False
        for box_id in self.live:
            self._count_live(box_id, self.live[box_id].figure)
        for box_id, tracker in self.trackers.items():
            if box_id in self.live or not tracker or box_id not in self.usage:
                continue
            state = self.hass.states.get(tracker)
            awake = state is not None and state.state == STATE_HOME
            woke = woke or (awake and not self.usage[box_id].awake)
            self.usage[box_id].update(now, awake)
        return woke

    @callback
    def _tracker_changed(self, _event: Event[Any]) -> None:
        woke = self._count()
        self.save()
        self.async_changed()
        if woke and not self._unsub_wake:
            # a box fetches new settings after waking up, so look again a little later
            self._unsub_wake = async_call_later(self.hass, 90, self._after_wake)

    async def _after_wake(self, _now: datetime) -> None:
        self._unsub_wake = None
        await self.async_request_refresh()

    async def _minute(self, now: datetime) -> None:
        before = {k: v.dump() for k, v in self.usage.items()}
        self._count()
        # a tracker is not needed for boxes that report themselves
        if before != {k: v.dump() for k, v in self.usage.items()}:
            if now.minute % 10 == 0:
                self.save()
            self.async_changed()
        await self.async_run_schedules()

    # ---------- Toniebox 2 ----------
    @property
    def push_connected(self) -> bool:
        return self._push is not None and self._push.connected

    @callback
    def _sync_push(self) -> None:
        """Keep the live connection open for all boxes that have one."""
        macs = {
            str(self.data["boxes"][i]["macAddress"]).upper()
            for i in self.live if (self.data["boxes"].get(i) or {}).get("macAddress")
        }
        if macs == (self._push.macs if self._push else set()):
            return
        if self._push_task:
            self._push_task.cancel()
        self._push = self._push_task = None
        if macs:
            # only needed with a Toniebox 2, so other accounts never load it
            from .push import PushChannel

            self._push = PushChannel(self.client, macs, self.async_live_message, self._push_state)
            self._push_task = self.config_entry.async_create_background_task(
                self.hass, self._async_run_push(self._push), f"{DOMAIN}_push"
            )

    async def _async_run_push(self, push: PushChannel) -> None:
        try:
            await push.async_run()
        except ToniesAuthError:
            self.config_entry.async_start_reauth(self.hass)

    async def _async_stop_push(self) -> None:
        task, self._push_task, self._push = self._push_task, None, None
        if task:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)

    @callback
    def _push_state(self, connected: bool) -> None:
        if not connected:  # nobody knows what the boxes do meanwhile, so stop counting
            now = dt_util.now()
            for box_id, live in self.live.items():
                self._count_live(box_id, live.figure)
                self.usage[box_id].update(now, False)
                self.played[box_id].update(now, False)
        self.async_changed()

    @callback
    def _count_live(self, box_id: str, figure: str | None) -> None:
        """Count time awake and playing up to now. figure: what was on the box until now."""
        live, now = self.live[box_id], dt_util.now()
        played = self.played[box_id]
        same_day, before = played.day == now.date().isoformat(), played.seconds
        up = self.push_connected
        self.usage[box_id].update(now, up and live.online is True)
        played.update(now, up and live.playing)
        gained = played.seconds - (before if same_day else 0)
        if figure and gained > 0:
            self.figure_seconds[figure] = self.figure_seconds.get(figure, 0) + gained

    @callback
    def async_live_message(self, mac: str, topic: str, data: Any) -> None:
        """Handle a message of a Toniebox 2."""
        box_id = next(
            (i for i in self.live
             if str((self.data["boxes"].get(i) or {}).get("macAddress")).upper() == mac), None
        )
        if box_id is None:
            return
        live, box = self.live[box_id], self.data["boxes"][box_id]
        if topic == "fresh-tonies":  # content of a figure changed
            self.hass.async_create_task(self.async_request_refresh())
            return
        if topic == "settings-applied":
            box["settingsApplied"] = data is not False
            self.async_changed()
            return
        before = live.figure
        old = self.figure(box_id)
        change = live.apply(topic, data, dt_util.utcnow())
        self._count_live(box_id, before)
        if live.figure and live.info_for != (live.figure, live.version) and live.online is not False:
            live.info_for = (live.figure, live.version)
            self.config_entry.async_create_background_task(
                self.hass, self._async_figure_info(box_id, live.figure, live.version), f"{DOMAIN}_figure"
            )
        if change:
            self.save()
            shown = self.figure(box_id) if change == "placed" else old
            for listener in list(self._listeners_figure):
                listener(box_id, change, shown or {})
        self.async_changed()

    async def _async_figure_info(self, box_id: str, figure: str, version: int) -> None:
        """Chapters of bought figures often only come from here."""
        try:
            info = await self.client.async_playback_info(box_id, figure, version)
        except ToniesError as err:
            _LOGGER.debug("Figure details not available: %s", err)
            return
        live = self.live[box_id]
        if live.info_for == (figure, version):
            live.info = info
            self.async_changed()

    @callback
    def async_listen_figure(self, listener: FigureListener) -> CALLBACK_TYPE:
        self._listeners_figure.append(listener)
        return lambda: self._listeners_figure.remove(listener)

    def figure(self, box_id: str) -> dict[str, Any] | None:
        """The figure on a Toniebox 2 with everything known about it."""
        live = self.live.get(box_id)
        if live is None or not live.figure:
            return None
        creative, bought = self.data["creatives"].get(live.figure), self.collection.get(live.figure)
        known, info = creative or bought or {}, live.info
        listed = info.get("chapters") or known.get("chapters") or []
        chapters = [
            {"title": c.get("title") or c.get("tuneTitle") or "", "seconds": c.get("seconds") or 0}
            for c in listed if isinstance(c, dict)
        ]
        return {
            "id": live.figure,
            "title": known.get("name") or known.get("title") or info.get("title") or live.figure,
            "series": known.get("series") or info.get("series"),
            "image": known.get("imageUrl") or known.get("image") or info.get("tonieImageUrl"),
            "chapters": chapters,
        }

    async def async_command(self, box_id: str, *commands: tuple[str, dict[str, Any]]) -> None:
        """Send commands to a Toniebox 2. It only hears them while it is awake."""
        if box_id not in self.live or self._push is None or not self.push_connected:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="no_live")
        if self.live[box_id].online is False:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="asleep")
        mac = str(self.data["boxes"][box_id]["macAddress"]).upper()
        for name, payload in commands:
            await self.async_call(self._push.async_send(mac, name, payload))

    # ---------- life cycle ----------
    @callback
    def async_start(self) -> None:
        """Start once the entities exist."""
        entry = self.config_entry

        @callback
        def updated() -> None:
            if self.last_update_success and self._fresh:
                self._fresh = False
                self._refresh_trackers()
                self._remove_stale_devices()
                self._sync_push()

        updated()
        self._count()
        self.async_changed()  # the entities were created before the trackers were known
        entry.async_on_unload(self.async_add_listener(updated))
        entry.async_on_unload(async_track_time_change(self.hass, self._minute, second=0))
        entry.async_on_unload(
            self.hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, self._stopping)
        )
        entry.async_create_background_task(self.hass, self.async_run_schedules(), f"{DOMAIN}_schedule")

    @callback
    def _stopping(self, _event: Event[Any]) -> None:
        self._count()

    async def async_stop(self) -> None:
        for unsub in (self._unsub_trackers, self._unsub_wake):
            if unsub:
                unsub()
        self._unsub_trackers = self._unsub_wake = None
        await self._async_stop_push()
        self._count()
        await self.store.async_save(self._dump())

    @callback
    def _remove_stale_devices(self) -> None:
        """Remove devices that are gone from the account for a while."""
        wanted = {
            *(f"box_{x}" for x in self.data["boxes"]),
            *(f"creative_{x}" for x in self.data["creatives"]),
            *(f"household_{x}" for x in self.data["households"]),
        }
        registry, now = dr.async_get(self.hass), dt_util.utcnow()
        for device in dr.async_entries_for_config_entry(registry, self.config_entry.entry_id):
            keys = {i[1] for i in device.identifiers if i[0] == DOMAIN}
            if keys & wanted:
                self._missing.pop(device.id, None)
            elif now - self._missing.setdefault(device.id, now) >= REMOVE_AFTER:
                self._missing.pop(device.id)
                registry.async_remove_device(device.id)
