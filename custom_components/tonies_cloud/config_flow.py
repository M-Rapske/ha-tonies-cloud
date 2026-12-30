"""Setup and options."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import ToniesAuthError, ToniesClient, ToniesError
from .const import CONF_SCAN_INTERVAL, CONF_TRACKERS, DEFAULT_SCAN_MINUTES, DOMAIN
from .coordinator import ToniesConfigEntry

_LOGGER = logging.getLogger(__name__)

PASSWORD = TextSelector(
    TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="current-password")
)
EMAIL = TextSelector(TextSelectorConfig(type=TextSelectorType.EMAIL, autocomplete="username"))


class ToniesConfigFlow(ConfigFlow, domain=DOMAIN):
    """Log in with the account of my.tonies.com."""

    VERSION = 1

    async def _async_check(self, username: str, password: str) -> tuple[str | None, str | None]:
        """Return the account id or an error."""
        client = ToniesClient(async_get_clientsession(self.hass), username, password)
        try:
            await client.async_login()
            me = await client.async_me()
        except ToniesAuthError:
            return None, "invalid_auth"
        except ToniesError:
            return None, "cannot_connect"
        except Exception:
            _LOGGER.exception("Unexpected error during login")
            return None, "unknown"
        return str(me.get("uuid") or username.lower()), None

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            username = user_input[CONF_USERNAME].strip()
            account, error = await self._async_check(username, user_input[CONF_PASSWORD])
            if error:
                errors["base"] = error
            else:
                await self.async_set_unique_id(account)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=username,
                    data={CONF_USERNAME: username, CONF_PASSWORD: user_input[CONF_PASSWORD]},
                )
        schema = vol.Schema({vol.Required(CONF_USERNAME): EMAIL, vol.Required(CONF_PASSWORD): PASSWORD})
        if user_input:
            schema = self.add_suggested_values_to_schema(
                schema, {CONF_USERNAME: user_input[CONF_USERNAME]}
            )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        entry = self._get_reauth_entry()
        username = entry.data[CONF_USERNAME]
        if user_input is not None:
            account, error = await self._async_check(username, user_input[CONF_PASSWORD])
            if error:
                errors["base"] = error
            else:
                await self.async_set_unique_id(account)
                self._abort_if_unique_id_mismatch()
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_PASSWORD: user_input[CONF_PASSWORD]}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD}),
            description_placeholders={"username": username},
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ToniesConfigEntry) -> OptionsFlow:
        return ToniesOptionsFlow()


class ToniesOptionsFlow(OptionsFlow):
    """Update interval, then the device tracker of each box."""

    def __init__(self) -> None:
        self._options: dict[str, Any] = {}
        self._boxes: list[tuple[str, str]] = []

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        old = self.config_entry.options
        if user_input is not None:
            self._options = {
                CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                CONF_TRACKERS: dict(old.get(CONF_TRACKERS) or {}),
            }
            coordinator = getattr(self.config_entry, "runtime_data", None)
            if coordinator is not None and coordinator.data:
                self._boxes = [(i, b.get("name") or i) for i, b in coordinator.data["boxes"].items()]
            return await self.async_step_tracker()
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_SCAN_INTERVAL, default=old.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_MINUTES)
                    ): NumberSelector(
                        NumberSelectorConfig(
                            min=5, max=240, step=1, mode=NumberSelectorMode.BOX,
                            unit_of_measurement="min",
                        )
                    )
                }
            ),
        )

    async def async_step_tracker(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        trackers = self._options[CONF_TRACKERS]
        if user_input is not None:
            box_id, _ = self._boxes.pop(0)
            if chosen := user_input.get("tracker"):
                trackers[box_id] = chosen
            else:
                trackers.pop(box_id, None)
        if not self._boxes:
            return self.async_create_entry(data=self._options)
        box_id, name = self._boxes[0]
        coordinator = self.config_entry.runtime_data
        found = trackers.get(box_id) or coordinator.trackers.get(box_id)
        mac = coordinator.data["boxes"].get(box_id, {}).get("macAddress") or "–"
        return self.async_show_form(
            step_id="tracker",
            data_schema=vol.Schema(
                {
                    vol.Optional("tracker", description={"suggested_value": found}): EntitySelector(
                        EntitySelectorConfig(domain="device_tracker")
                    )
                }
            ),
            description_placeholders={"box": name, "mac": mac},
            last_step=len(self._boxes) == 1,
        )
