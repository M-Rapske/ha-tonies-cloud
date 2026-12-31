"""Settings of a Toniebox 2 in percent."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import PERCENTAGE, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import ToniesConfigEntry, ToniesCoordinator
from .entity import BoxEntity, add_dynamic

PARALLEL_UPDATES = 1

FIELDS = {
    "max_volume": ("maxVolume", 1),
    "max_headphone_volume": ("maxHeadphoneVolume", 1),
    "light": ("lightringBrightness", 0),
    "bedtime_volume": ("bedtimeMaxVolume", 1),
    "bedtime_headphone_volume": ("bedtimeMaxHeadphoneVolume", 1),
    "bedtime_light": ("bedtimeLightringBrightness", 0),
}


async def async_setup_entry(
    hass: HomeAssistant, entry: ToniesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data
    add_dynamic(
        entry, async_add_entities,
        box=lambda i: [
            BoxNumber(c, i, k) for k, (field, _) in FIELDS.items()
            if i in c.live and c.data["boxes"][i].get(field) is not None
        ],
    )


class BoxNumber(BoxEntity, NumberEntity):
    """A percentage stored in the cloud."""

    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, key: str) -> None:
        super().__init__(coordinator, item_id, key)
        self.field, self._attr_native_min_value = FIELDS[key]
        if not key.startswith("max_"):
            self._attr_entity_category = EntityCategory.CONFIG

    @property
    def native_value(self) -> float | None:
        return self.item.get(self.field)

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.async_set_box(self.item_id, **{self.field: round(value)})
