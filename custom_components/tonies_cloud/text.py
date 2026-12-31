"""Names of boxes and creative tonies."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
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
    add_dynamic(
        entry, async_add_entities,
        box=lambda i: [
            BoxName(c, i, "name"),
            *([BedtimeColor(c, i, "bedtime_color")] if c.data["boxes"][i].get("bedtimeLightringColor") else []),
        ],
        creative=lambda i: [CreativeName(c, i, "name")],
    )


class BoxName(BoxEntity, TextEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min = 1
    _attr_native_max = 50

    @property
    def native_value(self) -> str | None:
        return self.item.get("name")

    async def async_set_value(self, value: str) -> None:
        await self.coordinator.async_set_box(self.item_id, name=value)


class BedtimeColor(BoxEntity, TextEntity):
    """Color of the light ring at bedtime, like #ab5f12."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_pattern = "#[0-9a-fA-F]{6}"

    @property
    def native_value(self) -> str | None:
        return self.item.get("bedtimeLightringColor")

    async def async_set_value(self, value: str) -> None:
        await self.coordinator.async_set_box(self.item_id, bedtimeLightringColor=value.lower())


class CreativeName(CreativeEntity, TextEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min = 1
    _attr_native_max = 100

    @property
    def native_value(self) -> str | None:
        return self.item.get("name")

    async def async_set_value(self, value: str) -> None:
        await self.coordinator.async_set_creative(self.item_id, name=value)
