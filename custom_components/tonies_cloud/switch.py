"""Switches."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import ToniesConfigEntry
from .entity import BoxEntity, CreativeEntity, add_dynamic

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ToniesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data

    def box(i: str) -> list[SwitchEntity]:
        tilt = c.data["boxes"][i].get("accelerometerEnabled") is not None
        return [
            *([TapAndTilt(c, i, "tap_and_tilt")] if tilt else []),
            ScheduleSwitch(c, i, "schedule"),
            ScheduleSwitch(c, i, "schedule_headphones"),
        ]

    add_dynamic(
        entry, async_add_entities, box=box,
        creative=lambda i: [CreativeSwitch(c, i, "live"), CreativeSwitch(c, i, "private")],
    )


class TapAndTilt(BoxEntity, SwitchEntity):
    """Skip by tapping, wind by tilting."""

    _attr_entity_category = EntityCategory.CONFIG

    @property
    def is_on(self) -> bool:
        return bool(self.item.get("accelerometerEnabled"))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_box(self.item_id, accelerometerEnabled=True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_box(self.item_id, accelerometerEnabled=False)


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
