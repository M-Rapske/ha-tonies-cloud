"""Switches."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import ToniesConfigEntry, ToniesCoordinator
from .entity import BoxEntity, CreativeEntity, add_dynamic

PARALLEL_UPDATES = 1

BOX_FIELDS = {
    "tap_and_tilt": "accelerometerEnabled",
    "skipping": "skippingEnabled",
    "scrubbing": "scrubbingEnabled",
}


async def async_setup_entry(
    hass: HomeAssistant, entry: ToniesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data

    def box(i: str) -> list[SwitchEntity]:
        raw = c.data["boxes"][i]
        return [
            *(BoxSwitch(c, i, k) for k, field in BOX_FIELDS.items() if raw.get(field) is not None),
            ScheduleSwitch(c, i, "schedule"),
            ScheduleSwitch(c, i, "schedule_headphones"),
        ]

    add_dynamic(
        entry, async_add_entities, box=box,
        creative=lambda i: [CreativeSwitch(c, i, "live"), CreativeSwitch(c, i, "private")],
    )
    known: set[tuple[str, str]] = set()

    @callback
    def bedtimes() -> None:
        present = {(box, b["id"]) for box, items in c.bedtimes.items() if box in c.data["boxes"] for b in items}
        new = present - known
        known.intersection_update(present)
        known.update(new)
        if new:
            async_add_entities(BedtimeSwitch(c, box, bedtime) for box, bedtime in sorted(new))

    bedtimes()
    entry.async_on_unload(c.async_add_listener(bedtimes))


class BoxSwitch(BoxEntity, SwitchEntity):
    """Skip by tapping, wind by tilting. A Toniebox 2 has a switch for each."""

    _attr_entity_category = EntityCategory.CONFIG

    @property
    def is_on(self) -> bool:
        return bool(self.item.get(BOX_FIELDS[self.key]))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_box(self.item_id, **{BOX_FIELDS[self.key]: True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_box(self.item_id, **{BOX_FIELDS[self.key]: False})


class BedtimeSwitch(BoxEntity, SwitchEntity):
    """A bedtime from the tonies app, Toniebox 2 only."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, bedtime: str) -> None:
        super().__init__(coordinator, item_id, "bedtime")
        self.bedtime = bedtime
        self._attr_unique_id = f"{item_id}_bedtime_{bedtime}"
        self._attr_translation_placeholders = {"name": (self._data or {}).get("name") or bedtime}

    @property
    def _data(self) -> dict[str, Any] | None:
        items = self.coordinator.bedtimes.get(self.item_id) or []
        return next((b for b in items if b["id"] == self.bedtime), None)

    @property
    def available(self) -> bool:
        return super().available and self._data is not None

    @property
    def is_on(self) -> bool:
        return (self._data or {}).get("enabled") is True

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self._data or {}
        return {
            "bedtime_id": self.bedtime, "sleep_time": data.get("sleepTime"),
            "wakeup_time": data.get("wakeupTime"), "days": data.get("days"),
        }

    async def _set(self, enabled: bool) -> None:
        c = self.coordinator
        await c.async_call(
            c.client.async_save_bedtime(self.item["householdId"], self.item_id, self.bedtime, {"enabled": enabled})
        )
        if self._data is not None:
            self._data["enabled"] = enabled
        c.async_changed()

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class ScheduleSwitch(BoxEntity, SwitchEntity):
    """Night schedule on or off, with or without headphones."""

    _attr_entity_category = EntityCategory.CONFIG

    @property
    def _field(self) -> str:
        return "headphones" if self.key == "schedule_headphones" else "enabled"

    @property
    def is_on(self) -> bool:
        return getattr(self.coordinator.schedules[self.item_id], self._field)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_schedule(self.item_id, **{self._field: True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_schedule(self.item_id, **{self._field: False})


class CreativeSwitch(CreativeEntity, SwitchEntity):
    """live: new content goes to the top. private: only boxes of this household may play it."""

    _attr_entity_category = EntityCategory.CONFIG

    @property
    def is_on(self) -> bool:
        return bool(self.item.get(self.key))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_creative(self.item_id, **{self.key: True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_creative(self.item_id, **{self.key: False})
