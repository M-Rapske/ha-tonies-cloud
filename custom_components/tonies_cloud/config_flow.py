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
from .logic import is_live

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
    """Update interval and the device tracker of each box on one page."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        old = self.config_entry.options
        trackers = dict(old.get(CONF_TRACKERS) or {})
        coordinator = getattr(self.config_entry, "runtime_data", None)
        boxes = coordinator.data["boxes"] if coordinator is not None and coordinator.data else {}
        # A Toniebox 2 tells by itself when it is awake
        boxes = {i: box for i, box in boxes.items() if not is_live(box)}
        # The form shows a key without translation as it is, so the name of the box is the label.
        names = [box.get("name") or box_id for box_id, box in boxes.items()]
        fields = {
            f"{name} ({box_id})" if names.count(name) > 1 or name == CONF_SCAN_INTERVAL else name: box_id
            for name, box_id in zip(names, boxes, strict=True)
        }
        if user_input is not None:
            for label, box_id in fields.items():
                if chosen := user_input.get(label):
                    trackers[box_id] = chosen
                else:
                    trackers.pop(box_id, None)
            return self.async_create_entry(
                data={CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]), CONF_TRACKERS: trackers}
            )
        schema: dict[Any, Any] = {
            vol.Optional(
                label,
                description={"suggested_value": trackers.get(box_id) or coordinator.trackers.get(box_id)},
            ): EntitySelector(EntitySelectorConfig(domain="device_tracker"))
            for label, box_id in fields.items()
        }
        schema[
            vol.Required(CONF_SCAN_INTERVAL, default=old.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_MINUTES))
        ] = NumberSelector(
            NumberSelectorConfig(
                min=5, max=240, step=1, mode=NumberSelectorMode.BOX, unit_of_measurement="min"
            )
        )
        macs = [f"{label}: {boxes[box_id].get('macAddress') or '–'}" for label, box_id in fields.items()]
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(schema),
            description_placeholders={"macs": ", ".join(macs) or "–"},
        )
