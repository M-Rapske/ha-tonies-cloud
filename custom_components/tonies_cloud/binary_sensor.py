"""Binary sensors."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import ToniesConfigEntry, ToniesCoordinator
from .entity import BoxEntity, CreativeEntity, add_dynamic

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: ToniesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data
    add_dynamic(
        entry,
        async_add_entities,
        box=lambda i: [
            Awake(c, i, "awake"),
            SettingsPending(c, i, "settings_pending"),
            *([LiveSensor(c, i, "charging"), LiveSensor(c, i, "headphones")] if i in c.live else []),
        ],
        creative=lambda i: [Converting(c, i, "converting"), ConversionProblem(c, i, "conversion_problem")],
    )


class Awake(BoxEntity, BinarySensorEntity):
    """The box is on and connected to the WLAN, seen by a device tracker."""

    _attr_device_class = BinarySensorDeviceClass.RUNNING

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.tracker_known(self.item_id)

    @property
    def is_on(self) -> bool:
        return self.coordinator.usage[self.item_id].awake

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"device_tracker": self.coordinator.trackers.get(self.item_id)}


class LiveSensor(BoxEntity, BinarySensorEntity):
    """Charging or headphones, reported by a Toniebox 2 itself."""

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, key: str) -> None:
        super().__init__(coordinator, item_id, key)
        self._attr_device_class = (
            BinarySensorDeviceClass.BATTERY_CHARGING if key == "charging"
            else BinarySensorDeviceClass.CONNECTIVITY
        )

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.push_connected

    @property
    def is_on(self) -> bool | None:
        return getattr(self.coordinator.live[self.item_id], self.key)


class SettingsPending(BoxEntity, BinarySensorEntity):
    """The box has not fetched the latest settings yet."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool | None:
        applied = self.item.get("settingsApplied")
        return None if applied is None else not applied


class Converting(CreativeEntity, BinarySensorEntity):
    """The cloud prepares new content."""

    _attr_device_class = BinarySensorDeviceClass.RUNNING
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool:
        return bool(self.item.get("transcoding"))


class ConversionProblem(CreativeEntity, BinarySensorEntity):
    """The cloud refused content during the last conversion."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool:
        return bool(self.item.get("transcodingErrors"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"reasons": [e.get("reason") for e in self.item.get("transcodingErrors") or []]}
