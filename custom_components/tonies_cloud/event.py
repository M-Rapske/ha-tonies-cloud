"""Event when a tonie joins or leaves the collection."""

from __future__ import annotations

from typing import Any

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import ToniesConfigEntry
from .entity import BoxEntity, HouseholdEntity, add_dynamic, web_image

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: ToniesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data
    add_dynamic(
        entry, async_add_entities,
        household=lambda i: [CollectionEvent(c, i, "collection_change")],
        box=lambda i: [FigureEvent(c, i, "figure_change")] if i in c.live else [],
    )


class FigureEvent(BoxEntity, EventEntity):
    """A figure was placed on a Toniebox 2 or taken off."""

    _attr_event_types = ["placed", "removed"]

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.async_listen_figure(self._changed))

    @callback
    def _changed(self, box_id: str, kind: str, figure: dict[str, Any]) -> None:
        if box_id != self.item_id:
            return
        self._trigger_event(
            kind,
            {"tonie_id": figure.get("id"), "title": figure.get("title"), "series": figure.get("series")},
        )
        self.async_write_ha_state()


class CollectionEvent(HouseholdEntity, EventEntity):
    """A new figure shows up after it was placed on a box for the first time."""

    _attr_event_types = ["added", "removed"]

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.async_listen_collection(self._changed))

    @callback
    def _changed(self, kind: str, tonie: dict[str, Any]) -> None:
        if tonie["household"] != self.item_id:
            return
        self._trigger_event(
            kind,
            {
                "tonie_id": tonie["id"], "title": tonie["title"], "series": tonie["series"],
                "image": web_image(tonie["image"]),
            },
        )
        self.async_write_ha_state()
