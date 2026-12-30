"""Start of night and day."""

from __future__ import annotations

from datetime import time

from homeassistant.components.time import TimeEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import ToniesConfigEntry
from .entity import BoxEntity, add_dynamic

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ToniesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data
    add_dynamic(
        entry, async_add_entities,
        box=lambda i: [ScheduleTime(c, i, "night_start"), ScheduleTime(c, i, "day_start")],
    )


class ScheduleTime(BoxEntity, TimeEntity):
    """When the schedule switches."""

    _attr_entity_category = EntityCategory.CONFIG

    @property
    def native_value(self) -> time:
        return time.fromisoformat(getattr(self.coordinator.schedules[self.item_id], self.key))

    async def async_set_value(self, value: time) -> None:
        text = value.replace(second=0, microsecond=0, tzinfo=None).isoformat()
        await self.coordinator.async_set_schedule(self.item_id, **{self.key: text})
