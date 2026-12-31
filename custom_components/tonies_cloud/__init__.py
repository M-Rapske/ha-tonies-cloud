"""Tonies Cloud: Tonieboxes, creative tonies and the collection of a tonies account."""

from __future__ import annotations

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.typing import ConfigType

from .api import ToniesClient
from .card import async_setup_card
from .const import DOMAIN, SIGNAL_UPDATE
from .coordinator import ToniesConfigEntry, ToniesCoordinator, storage
from .services import async_setup_services

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.EVENT,
    Platform.MEDIA_PLAYER,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TEXT,
    Platform.TIME,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    async_setup_services(hass)
    await async_setup_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ToniesConfigEntry) -> bool:
    client = ToniesClient(
        async_get_clientsession(hass), entry.data[CONF_USERNAME], entry.data[CONF_PASSWORD]
    )
    coordinator = ToniesCoordinator(hass, entry, client)
    await coordinator.async_load()
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    coordinator.async_start()
    entry.async_on_unload(entry.add_update_listener(_async_options_changed))
    # the cards show the data as soon as the entry counts as loaded
    entry.async_on_unload(
        entry.async_on_state_change(lambda: async_dispatcher_send(hass, SIGNAL_UPDATE))
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ToniesConfigEntry) -> bool:
    done = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if done:
        await entry.runtime_data.async_stop()
        async_dispatcher_send(hass, SIGNAL_UPDATE)
    return done


async def async_remove_entry(hass: HomeAssistant, entry: ToniesConfigEntry) -> None:
    await storage(hass, entry.entry_id).async_remove()


async def _async_options_changed(hass: HomeAssistant, entry: ToniesConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_remove_config_entry_device(
    hass: HomeAssistant, entry: ToniesConfigEntry, device: dr.DeviceEntry
) -> bool:
    """Allow deleting devices that are gone from the account."""
    data = entry.runtime_data.data
    present = {
        *(f"box_{x}" for x in data["boxes"]), *(f"creative_{x}" for x in data["creatives"]),
        *(f"household_{x}" for x in data["households"]),
    }
    return not any(i[0] == DOMAIN and i[1] in present for i in device.identifiers)
