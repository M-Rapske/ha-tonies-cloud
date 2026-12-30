"""Choices: box settings and the values of the night schedule."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import LED_LEVELS, TAP_DIRECTIONS, UNCHANGED, VOLUMES
from .coordinator import ToniesConfigEntry, ToniesCoordinator
from .entity import BoxEntity, add_dynamic

PARALLEL_UPDATES = 1

SETTINGS = {
    "max_volume": ("maxVolume", VOLUMES),
    "max_headphone_volume": ("maxHeadphoneVolume", VOLUMES),
    "led": ("ledLevel", LED_LEVELS),
    "tap_direction": ("tapDirection", TAP_DIRECTIONS),
}


async def async_setup_entry(
    hass: HomeAssistant, entry: ToniesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data

    def box(i: str) -> list[SelectEntity]:
        raw = c.data["boxes"][i]
        led = raw.get("ledLevel") is not None
        keys = ["night_volume", "day_volume", *(["night_led", "day_led"] if led else [])]
        return [
            *(BoxSetting(c, i, k) for k, (field, _) in SETTINGS.items() if raw.get(field) is not None),
            *(ScheduleValue(c, i, k) for k in keys),
        ]

    add_dynamic(entry, async_add_entities, box=box)


class BoxSetting(BoxEntity, SelectEntity):
    """A setting stored in the cloud."""

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, key: str) -> None:
        super().__init__(coordinator, item_id, key)
        self.field, self._attr_options = SETTINGS[key]
        if key not in ("max_volume", "max_headphone_volume"):
            self._attr_entity_category = EntityCategory.CONFIG

    @property
    def current_option(self) -> str | None:
        value = str(self.item.get(self.field))
        return value if value in self._attr_options else None

    async def async_select_option(self, option: str) -> None:
        value: int | str = int(option) if option.isdecimal() else option
        await self.coordinator.async_set_box(self.item_id, **{self.field: value})


class ScheduleValue(BoxEntity, SelectEntity):
    """What the schedule sets at night or during the day."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, key: str) -> None:
        super().__init__(coordinator, item_id, key)
        self.field = key
        self._attr_options = [UNCHANGED, *LED_LEVELS] if key.endswith("led") else VOLUMES

    @property
    def current_option(self) -> str:
        return str(getattr(self.coordinator.schedules[self.item_id], self.field))

    async def async_select_option(self, option: str) -> None:
        value: int | str = int(option) if option.isdecimal() else option
        await self.coordinator.async_set_schedule(self.item_id, **{self.field: value})
