"""Live connection to a Toniebox 2 (MQTT over WebSocket). First generation boxes do not have it."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
import json
import logging
import time
from typing import Any
import uuid

import aiomqtt

from homeassistant.util.ssl import get_default_context

from .api import ToniesAuthError, ToniesClient, ToniesError

_LOGGER = logging.getLogger(__name__)

HOST = "ici.tonie.cloud"
PREFIX = "external/toniebox"
TOPICS = (
    "metrics/battery",
    "metrics/headphones",
    "online-state",
    "playback/state",
    "volume/state",
    "app-reply/bedtime-state",
    "settings-applied",
    "fresh-tonies",
)
FIRST_WAIT, LONGEST_WAIT = 5, 300
# The broker ends the connection when the login token expires after about five minutes
EXPIRY_GRACE = 15


class PushChannel:
    """Stays connected until stopped and passes every message on."""

    def __init__(
        self,
        client: ToniesClient,
        macs: set[str],
        on_message: Callable[[str, str, Any], None],
        on_state: Callable[[bool], None],
    ) -> None:
        self._client = client
        self.macs = macs
        self._on_message = on_message
        self._on_state = on_state
        self._mqtt: aiomqtt.Client | None = None
        self.connected = False

    def _set(self, connected: bool) -> None:
        if connected != self.connected:
            self.connected = connected
            self._on_state(connected)

    async def async_run(self) -> None:
        """Connect again and again. Only a rejected login ends this."""
        wait, user = FIRST_WAIT, None
        try:
            while True:
                started, lifetime = time.monotonic(), 0.0
                try:
                    user = user or (await self._client.async_me()).get("uuid")
                    if not user:
                        raise ToniesError("Account id missing")
                    token, lifetime = await self._client.async_fresh_token()
                    started = time.monotonic()
                    await self._async_session(str(user), token)
                except ToniesAuthError:
                    raise
                except (aiomqtt.MqttError, ToniesError, OSError, TimeoutError) as err:
                    _LOGGER.debug("Live connection ended: %s", err)
                lasted = time.monotonic() - started
                if lasted > 60 and lasted >= lifetime - EXPIRY_GRACE:
                    wait = FIRST_WAIT
                    continue  # expected, go on at once with a new token
                self._set(False)
                if lasted > 60:
                    wait = FIRST_WAIT
                await asyncio.sleep(wait)
                wait = min(wait * 2, LONGEST_WAIT)
        finally:
            self._mqtt = None
            self._set(False)

    async def _async_session(self, user: str, token: str) -> None:
        async with aiomqtt.Client(
            HOST,
            port=443,
            username=user,
            password=token,
            identifier=f"{user}_ha_tonies_cloud_{uuid.uuid4().hex[:12]}",
            protocol=aiomqtt.ProtocolVersion.V5,
            transport="websockets",
            websocket_path="/",
            tls_context=get_default_context(),
            keepalive=60,
            timeout=30,
        ) as mqtt:
            for mac in sorted(self.macs):
                for topic in TOPICS:
                    await mqtt.subscribe(f"{PREFIX}/{mac}/{topic}", qos=1)
            self._mqtt = mqtt
            try:
                self._set(True)
                async for message in mqtt.messages:
                    self._handle(str(message.topic), message.payload)
            finally:
                self._mqtt = None

    def _handle(self, topic: str, payload: Any) -> None:
        parts = topic.split("/", 3)
        if len(parts) != 4 or "/".join(parts[:2]) != PREFIX:
            return
        data: Any = None
        if payload:
            try:
                data = json.loads(payload)
            except (ValueError, TypeError):
                _LOGGER.debug("Unreadable live message on %s", parts[3])
                return
        try:
            self._on_message(parts[2].upper(), parts[3], data)
        except Exception:
            _LOGGER.exception("Live message on %s could not be used", parts[3])

    async def async_send(self, mac: str, command: str, payload: dict[str, Any]) -> None:
        """Send a command the way the app does."""
        mqtt = self._mqtt
        if mqtt is None:
            raise ToniesError("Live connection not available")
        try:
            await mqtt.publish(f"{PREFIX}/{mac}/app-control/{command}", json.dumps(payload), qos=1)
        except aiomqtt.MqttError as err:
            raise ToniesError(f"Command not sent: {err}") from err
