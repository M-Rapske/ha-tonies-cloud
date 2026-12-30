"""Base classes: every box, creative tonie and household is a device."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import ToniesConfigEntry, ToniesCoordinator

GENERATIONS = {"classic": "Toniebox", "rosered": "Toniebox", "tng": "Toniebox 2"}


def web_image(url: Any) -> str | None:
    return url if isinstance(url, str) and url.startswith("https://") else None


@callback
def add_dynamic(
    entry: ToniesConfigEntry,
    add: AddConfigEntryEntitiesCallback,
    *,
    box: Callable[[str], Iterable[Entity]] | None = None,
    creative: Callable[[str], Iterable[Entity]] | None = None,
    household: Callable[[str], Iterable[Entity]] | None = None,
) -> None:
    """Create entities now and whenever a new box or tonie turns up."""
    coordinator = entry.runtime_data
    known: set[tuple[str, str]] = set()

    @callback
    def check() -> None:
        new: list[Entity] = []
        for kind, make in (("households", household), ("boxes", box), ("creatives", creative)):
            if make is None:
                continue
            present = coordinator.data[kind]
            known.difference_update({k for k in known if k[0] == kind and k[1] not in present})
            for key in present:
                if (kind, key) not in known:
                    known.add((kind, key))
                    new.extend(make(key))
        if new:
            add(new)

    check()
    entry.async_on_unload(coordinator.async_add_listener(check))


class ToniesEntity(CoordinatorEntity[ToniesCoordinator]):
    """Common parts."""

    _attr_has_entity_name = True
    kind: str

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, key: str) -> None:
        super().__init__(coordinator)
        self.item_id, self.key = item_id, key
        self._attr_unique_id = f"{item_id}_{key}"
        self._attr_translation_key = key

    @property
    def item(self) -> dict[str, Any]:
        return self.coordinator.data[self.kind][self.item_id]

    @property
    def available(self) -> bool:
        return super().available and self.item_id in self.coordinator.data[self.kind]


class BoxEntity(ToniesEntity):
    """Belongs to a Toniebox."""

    kind = "boxes"

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, key: str) -> None:
        super().__init__(coordinator, item_id, key)
        box = self.item
        mac = box.get("macAddress")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"box_{item_id}")},
            connections={(dr.CONNECTION_NETWORK_MAC, dr.format_mac(mac))} if mac else set(),
            name=box.get("name") or f"Toniebox {item_id}",
            manufacturer="tonies",
            model=GENERATIONS.get(str(box.get("generation")), "Toniebox"),
            serial_number=item_id,
            sw_version=str(box["firmwareVersion"]) if box.get("firmwareVersion") else None,
        )


class CreativeEntity(ToniesEntity):
    """Belongs to a creative tonie."""

    kind = "creatives"

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, key: str) -> None:
        super().__init__(coordinator, item_id, key)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"creative_{item_id}")},
            name=self.item.get("name") or f"Kreativ-Tonie {item_id}",
            manufacturer="tonies",
            model="Kreativ-Tonie",
        )


class HouseholdEntity(ToniesEntity):
    """Belongs to a household."""

    kind = "households"

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, key: str) -> None:
        super().__init__(coordinator, item_id, key)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"household_{item_id}")},
            name=self.item.get("name") or "Tonies",
            manufacturer="tonies",
            model="Haushalt",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://my.tonies.com",
        )
