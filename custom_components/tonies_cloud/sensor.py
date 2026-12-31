"""Sensors."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .coordinator import ToniesConfigEntry, ToniesCoordinator
from .entity import BoxEntity, CreativeEntity, HouseholdEntity, ToniesEntity, add_dynamic, web_image

PARALLEL_UPDATES = 0


def _time(value: Any) -> datetime | None:
    parsed = dt_util.parse_datetime(value) if isinstance(value, str) else None
    return dt_util.as_utc(parsed) if parsed else None


@dataclass(frozen=True, kw_only=True)
class Description(SensorEntityDescription):
    value: Callable[[ToniesCoordinator, str, dict[str, Any]], Any]
    attributes: Callable[[ToniesCoordinator, str, dict[str, Any]], dict[str, Any]] | None = None
    tracker: bool = False


def _minutes(value: Any) -> float | None:
    return None if value is None else round(value / 60, 1)


def _own(c: ToniesCoordinator, house: str) -> list[dict[str, Any]]:
    return [t for t in c.collection.values() if t["household"] == house]


MINUTES: dict[str, Any] = {
    "device_class": SensorDeviceClass.DURATION,
    "native_unit_of_measurement": UnitOfTime.MINUTES,
    "suggested_display_precision": 0,
}

BOX = (
    Description(
        key="awake_today", **MINUTES, state_class=SensorStateClass.TOTAL_INCREASING, tracker=True,
        value=lambda c, i, b: _minutes(c.usage[i].seconds),
    ),
    Description(
        key="starts_today", state_class=SensorStateClass.TOTAL_INCREASING, tracker=True,
        value=lambda c, i, b: c.usage[i].starts,
    ),
    Description(
        key="last_awake", device_class=SensorDeviceClass.TIMESTAMP, tracker=True,
        value=lambda c, i, b: c.usage[i].last.replace(second=0, microsecond=0) if c.usage[i].last else None,
    ),
    Description(
        key="firmware", entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda c, i, b: str(b["firmwareVersion"]) if b.get("firmwareVersion") else None,
    ),
    Description(
        key="registered", device_class=SensorDeviceClass.TIMESTAMP, entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False, value=lambda c, i, b: _time(b.get("registeredAt")),
    ),
)
LIVE = (
    Description(
        key="played_today", **MINUTES, state_class=SensorStateClass.TOTAL_INCREASING,
        value=lambda c, i, b: _minutes(c.played[i].seconds),
    ),
    Description(
        key="battery", device_class=SensorDeviceClass.BATTERY, native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT, value=lambda c, i, b: c.live[i].battery,
    ),
    Description(
        key="headphone_battery", device_class=SensorDeviceClass.BATTERY, native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT, value=lambda c, i, b: c.live[i].headphone_battery,
    ),
    Description(
        key="current_tonie", value=lambda c, i, b: ((c.figure(i) or {}).get("title") or "")[:255] or None,
        attributes=lambda c, i, b: {
            k: (c.figure(i) or {}).get(k) for k in ("id", "series")
        },
    ),
    Description(
        key="sleep_timer", device_class=SensorDeviceClass.TIMESTAMP,
        value=lambda c, i, b: c.live[i].sleep_until,
        attributes=lambda c, i, b: {"alarm": c.live[i].alarm},
    ),
)
CREATIVE = (
    Description(
        key="content", **MINUTES, state_class=SensorStateClass.MEASUREMENT,
        value=lambda c, i, t: _minutes(t.get("secondsPresent")),
    ),
    Description(
        key="free", **MINUTES, state_class=SensorStateClass.MEASUREMENT,
        value=lambda c, i, t: _minutes(t.get("secondsRemaining")),
    ),
    Description(
        key="chapters", state_class=SensorStateClass.MEASUREMENT,
        value=lambda c, i, t: t.get("chaptersPresent", len(t.get("chapters") or [])),
        attributes=lambda c, i, t: {
            "chapters": [
                {"id": x.get("id"), "title": x.get("title"), "seconds": round(x.get("seconds") or 0)}
                for x in t.get("chapters") or []
            ]
        },
    ),
    Description(
        key="last_change", device_class=SensorDeviceClass.TIMESTAMP, entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda c, i, t: _time(t.get("lastUpdate")),
    ),
)
HOUSEHOLD = (
    Description(
        key="collection", state_class=SensorStateClass.MEASUREMENT,
        value=lambda c, i, h: len(_own(c, i)) if c.collection_ok else None,
        attributes=lambda c, i, h: {"tonies": sorted(t["title"] for t in _own(c, i))},
    ),
    Description(
        key="collection_time", device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.HOURS, suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda c, i, h: (sum(t["seconds"] for t in _own(c, i)) / 3600 or None) if c.collection_ok else None,
    ),
    Description(
        key="creative_tonies", state_class=SensorStateClass.MEASUREMENT,
        value=lambda c, i, h: sum(t["householdId"] == i for t in c.data["creatives"].values()),
    ),
)
NOTIFICATIONS = Description(
    key="notifications", state_class=SensorStateClass.MEASUREMENT,
    value=lambda c, i, h: sum(not n.get("read") for n in c.data["notifications"]),
    attributes=lambda c, i, h: {
        "messages": [
            {"text": n.get("text"), "time": n.get("timestamp")}
            for n in c.data["notifications"] if not n.get("read")
        ][:20]
    },
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ToniesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data

    def household(i: str) -> list[ToniesSensor]:
        first = next(iter(c.data["households"]), None) == i  # messages belong to the account
        return [HouseholdSensor(c, i, d) for d in (*HOUSEHOLD, *((NOTIFICATIONS,) if first else ()))]

    add_dynamic(
        entry,
        async_add_entities,
        box=lambda i: [BoxSensor(c, i, d) for d in (*BOX, *(LIVE if i in c.live else ()))],
        creative=lambda i: [CreativeSensor(c, i, d) for d in CREATIVE],
        household=household,
    )


class ToniesSensor(ToniesEntity, SensorEntity):
    """A value from the coordinator."""

    entity_description: Description
    _unrecorded_attributes = frozenset({"chapters", "tonies", "messages"})

    def __init__(self, coordinator: ToniesCoordinator, item_id: str, description: Description) -> None:
        super().__init__(coordinator, item_id, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        return self.entity_description.value(self.coordinator, self.item_id, self.item)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        make = self.entity_description.attributes
        return make(self.coordinator, self.item_id, self.item) if make else None


class BoxSensor(ToniesSensor, BoxEntity):
    @property
    def available(self) -> bool:
        return super().available and (
            not self.entity_description.tracker
            or self.item_id in self.coordinator.live
            or bool(self.coordinator.trackers.get(self.item_id))
        )


class CreativeSensor(ToniesSensor, CreativeEntity):
    @property
    def entity_picture(self) -> str | None:
        return web_image(self.item.get("imageUrl")) if self.entity_description.key == "content" else None


class HouseholdSensor(ToniesSensor, HouseholdEntity):
    pass
