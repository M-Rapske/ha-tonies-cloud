"""Buttons."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .content import async_change_chapters
from .coordinator import ToniesConfigEntry
from .entity import BoxEntity, CreativeEntity, HouseholdEntity, add_dynamic
from .logic import sort_chapters
from .player import async_sleep_now

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ToniesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    c = entry.runtime_data
    add_dynamic(
        entry, async_add_entities,
        creative=lambda i: [Shuffle(c, i, "shuffle"), Clear(c, i, "clear")],
        household=lambda i: [Refresh(c, i, "refresh")],
        box=lambda i: [Sleep(c, i, "sleep")] if i in c.live else [],
    )


class Shuffle(CreativeEntity, ButtonEntity):
    """Mix the chapters."""

    async def async_press(self) -> None:
        await async_change_chapters(self.coordinator, self.item_id, lambda c: sort_chapters(c, "random"))


class Clear(CreativeEntity, ButtonEntity):
    """Delete all chapters. Disabled by default because it cannot be undone."""

    _attr_entity_registry_enabled_default = False
    _attr_entity_category = EntityCategory.CONFIG

    async def async_press(self) -> None:
        await async_change_chapters(self.coordinator, self.item_id, lambda c: [])


class Sleep(BoxEntity, ButtonEntity):
    """Send a Toniebox 2 to sleep. Only a person at the box can wake it up again."""

    async def async_press(self) -> None:
        await async_sleep_now(self.coordinator, self.item_id)


class Refresh(HouseholdEntity, ButtonEntity):
    """Read everything again."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    async def async_press(self) -> None:
        await self.coordinator.async_full_refresh()
