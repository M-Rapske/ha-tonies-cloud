import asyncio
import json
import time
from types import SimpleNamespace
from unittest.mock import patch

import aiomqtt
import pytest
from homeassistant import config_entries
from homeassistant.core import Context
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError, Unauthorized
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.tonies_cloud.const import DOMAIN

from .cloud import V2, Cloud

DATA = {"username": "someone@example.com", "password": "pw"}


@pytest.fixture
def cloud():
    fake = Cloud()
    with (
        patch("custom_components.tonies_cloud.async_get_clientsession", return_value=fake),
        patch("custom_components.tonies_cloud.config_flow.async_get_clientsession", return_value=fake),
    ):
        yield fake


@pytest.fixture
async def entry(hass, cloud):
    result = MockConfigEntry(domain=DOMAIN, data=DATA, unique_id="u1")
    result.add_to_hass(hass)
    hass.states.async_set("device_tracker.box", "home", {"mac": "90:9A:77:15:54:EC"})
    assert await hass.config_entries.async_setup(result.entry_id)
    await hass.async_block_till_done()
    return result


async def test_flow(hass, cloud):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {**DATA, "password": "bad"})
    assert result["errors"] == {"base": "invalid_auth"}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], DATA)
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    assert result["result"].state is config_entries.ConfigEntryState.LOADED


async def test_box(hass, cloud, entry):
    assert hass.states.get("binary_sensor.rote_box_awake").state == "on"
    assert hass.states.get("select.rote_box_maximum_volume").state == "50"
    await hass.services.async_call(
        "select", "select_option", {"entity_id": "select.rote_box_maximum_volume", "option": "25"}, blocking=True
    )
    assert cloud.boxes[0]["maxVolume"] == 25
    assert hass.states.get("binary_sensor.rote_box_settings_pending").state == "on"
    assert hass.states.get("sensor.zuhause_collection").state == "130"


async def test_chapters(hass, cloud, entry, tmp_path):
    device = next(
        d for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
        if (DOMAIN, "creative_C1") in d.identifiers
    )

    async def call(name, **data):
        await hass.services.async_call(DOMAIN, name, {"device_id": device.id, **data}, blocking=True)
        await hass.async_block_till_done()
        return [c["title"] for c in cloud.creative["C1"]["chapters"]]

    assert await call("sort_chapters", order="title") == ["Teil 1", "Teil 2", "Teil 10"]
    assert await call("edit_chapters", order=["a"], titles={"b": "Neu"}, remove=["c"]) == ["Teil 10", "Neu"]
    with pytest.raises(ServiceValidationError):
        await call("remove_chapter", chapter="99")
    (tmp_path / "a.mp3").write_bytes(b"x")
    hass.config.allowlist_external_dirs = {str(tmp_path)}
    assert await call("add_audio", path=str(tmp_path / "a.mp3"), title="Lied") == ["Teil 10", "Neu", "Lied"]


async def test_addresses_are_for_admins(hass, cloud, entry, tmp_path):
    device = next(
        d for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
        if (DOMAIN, "creative_C1") in d.identifiers
    )
    await hass.auth.async_create_user("Owner", group_ids=["system-admin"])
    admin = await hass.auth.async_create_user("Admin", group_ids=["system-admin"])
    user = await hass.auth.async_create_user("User", group_ids=["system-users"])
    assert admin.is_admin and not user.is_admin
    address = "http://192.168.1.1/a.mp3"
    calls = [
        ("add_audio", {"url": address}), ("add_audio", {"media": address}),
        ("add_audio", {"media": {"media_content_id": address}}), ("load_podcast", {"feed_url": address}),
    ]

    async def call(name, data, context):
        await hass.services.async_call(
            DOMAIN, name, {"device_id": device.id, **data}, blocking=True, context=context
        )

    with (
        patch("custom_components.tonies_cloud.content.async_download", side_effect=ValueError("fetched")) as load,
        patch("custom_components.tonies_cloud.services.async_load_podcast", return_value=[]) as podcast,
    ):
        for name, data in calls:
            with pytest.raises(Unauthorized):
                await call(name, data, Context(user_id=user.id))
        assert not load.called and not podcast.called
        for context in (Context(user_id=admin.id), Context()):  # without a user: an automation
            for name, data in calls[:3]:
                with pytest.raises(ValueError, match="fetched"):
                    await call(name, data, context)
            await call(*calls[3], context)
        assert (load.call_count, podcast.call_count) == (6, 2)

    # what does not need an address still works for everyone
    (tmp_path / "a.mp3").write_bytes(b"x")
    hass.config.allowlist_external_dirs = {str(tmp_path)}
    await call("add_audio", {"path": str(tmp_path / "a.mp3"), "title": "Lied"}, Context(user_id=user.id))
    assert cloud.creative["C1"]["chapters"][-1]["title"] == "Lied"


async def test_card_and_upload(hass, cloud, entry, hass_client, hass_ws_client):
    ws = await hass_ws_client(hass)
    await ws.send_json_auto_id({"type": "tonies_cloud/subscribe"})
    assert (await ws.receive_json())["success"]
    event = (await ws.receive_json())["event"]
    assert event["data"]["boxes"][0]["entities"]["max_volume"] == "select.rote_box_maximum_volume"
    assert len(event["collection"]) == 130
    client = await hass_client()
    assert (await client.get("/tonies_cloud/tonies-cloud-cards.js")).status == 200
    from aiohttp import FormData

    form = FormData()
    form.add_field("title", "Aufnahme")
    form.add_field("file", b"x", filename="a.mp3")
    assert (await client.post("/api/tonies_cloud/upload/C1", data=form)).status == 200
    assert cloud.creative["C1"]["chapters"][-1]["title"] == "Aufnahme"


async def test_options(hass, cloud, entry):
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert [str(k) for k in result["data_schema"].schema] == ["Rote Box", "scan_interval"]
    assert next(iter(result["data_schema"].schema)).description == {"suggested_value": "device_tracker.box"}
    hass.states.async_set("device_tracker.other", "not_home")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"Rote Box": "device_tracker.other", "scan_interval": 15}
    )
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    assert entry.options == {"scan_interval": 15, "trackers": {"AAAA1111": "device_tracker.other"}}
    assert hass.states.get("binary_sensor.rote_box_awake").state == "off"


async def test_no_warnings(hass, cloud, entry, caplog):
    await hass.services.async_call(DOMAIN, "refresh", {}, blocking=True)
    await hass.async_block_till_done()
    lines = [r.getMessage() for r in caplog.records if r.levelname in ("WARNING", "ERROR") and "tonies_cloud" in r.getMessage()]
    assert [x for x in lines if "has not been tested" not in x] == []


async def test_unload(hass, cloud, entry):
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("select.rote_box_maximum_volume").state == "unavailable"


MAC = V2["macAddress"]


class FakeMqtt(aiomqtt.Client):
    """The real client with its arguments, but without a network."""

    made: list["FakeMqtt"] = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.host, self.kwargs, self.topics, self.sent, self.queue = args[0], kwargs, [], [], asyncio.Queue()
        FakeMqtt.made.append(self)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return None

    async def subscribe(self, topic, **kwargs):
        self.topics.append(topic)

    async def publish(self, topic, payload=None, **kwargs):
        self.sent.append((topic.removeprefix(f"external/toniebox/{MAC}/app-control/"), json.loads(payload)))

    @property
    def messages(self):
        async def read():
            while True:
                item = await self.queue.get()
                if isinstance(item, Exception):
                    raise item
                yield item
        return read()


@pytest.fixture
async def live(hass, cloud):
    cloud.boxes.append(dict(V2))
    cloud.bedtimes = [
        {"id": "B1", "name": "Schule", "sleepTime": "19:00", "wakeupTime": "06:40", "days": ["monday"], "enabled": True}
    ]
    FakeMqtt.made = []
    with patch("aiomqtt.Client", FakeMqtt):
        entry = MockConfigEntry(domain=DOMAIN, data=DATA, unique_id="u1")
        entry.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry.entry_id)

        async def settle():
            for _ in range(5):
                await asyncio.sleep(0)
            await hass.async_block_till_done(wait_background_tasks=False)

        await settle()

        async def say(topic, data):
            FakeMqtt.made[-1].queue.put_nowait(
                SimpleNamespace(topic=f"external/toniebox/{MAC}/{topic}", payload=json.dumps(data).encode())
            )
            await settle()

        yield SimpleNamespace(entry=entry, say=say, settle=settle)
        await hass.config_entries.async_unload(entry.entry_id)


async def test_first_generation_never_connects(hass, cloud):
    FakeMqtt.made = []
    with patch("aiomqtt.Client", FakeMqtt):
        entry = MockConfigEntry(domain=DOMAIN, data=DATA, unique_id="u1")
        entry.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    assert FakeMqtt.made == []
    assert hass.states.async_entity_ids("media_player") == []


async def test_live_box(hass, cloud, live, caplog):
    mqtt = FakeMqtt.made[0]
    assert (mqtt.host, mqtt.kwargs["username"], mqtt.kwargs["port"]) == ("ici.tonie.cloud", "u1", 443)
    assert f"external/toniebox/{MAC}/playback/state" in mqtt.topics
    await live.say("online-state", {"onlineState": "connected"})
    await live.say("metrics/battery", {"percent": 81, "status": "discharging"})
    await live.say("volume/state", {"level": 6})
    # the first report only tells what is already on the box and is no event
    await live.say("playback/state", {"tonie": None})
    await live.say("playback/state", {
        "tonie": "T5", "chapter": 1, "paused": False, "chapterUntilMs": (time.time() + 60) * 1000,
        "chapterDuration": 90, "contentVersion": 7,
    })
    await live.settle()
    state = hass.states.get("media_player.neue_box")
    assert (state.state, state.attributes["volume_level"]) == ("playing", 0.5)
    assert (state.attributes["media_title"], state.attributes["media_artist"]) == ("Zwei", "Tonie 5")
    assert hass.states.get("sensor.neue_box_battery").state == "81"
    assert hass.states.get("binary_sensor.neue_box_awake").state == "on"
    assert hass.states.get("event.neue_box_figure_change").attributes["event_type"] == "placed"
    assert hass.states.get("switch.neue_box_bedtime_schule").state == "on"

    player = {"entity_id": "media_player.neue_box"}
    await hass.services.async_call("media_player", "media_pause", player, blocking=True)
    assert mqtt.sent[-1] == ("playback", {"action": "pause"})
    await hass.services.async_call("media_player", "volume_set", {**player, "volume_level": 1}, blocking=True)
    assert mqtt.sent[-1] == ("volume", {"level": 12})
    await hass.services.async_call(
        "number", "set_value", {"entity_id": "number.neue_box_maximum_volume", "value": 33}, blocking=True
    )
    assert cloud.boxes[1]["maxVolume"] == 33
    device = next(
        d for d in dr.async_entries_for_config_entry(dr.async_get(hass), live.entry.entry_id)
        if (DOMAIN, "box_BBBB2222") in d.identifiers
    )
    assert device.model == "Toniebox 2"
    await hass.services.async_call(DOMAIN, "sleep_timer", {"device_id": device.id, "minutes": 30}, blocking=True)
    assert mqtt.sent[-1] == ("stl", {"state": "on", "duration": 1800})

    await live.say("online-state", {"onlineState": "offline"})
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call("media_player", "media_play", player, blocking=True)
    assert "could not be used" not in caplog.text


async def test_live_connection_lost(hass, cloud, live):
    await live.say("online-state", {"onlineState": "connected"})
    assert hass.states.get("media_player.neue_box").state != "unavailable"
    FakeMqtt.made[0].queue.put_nowait(aiomqtt.MqttError("gone"))
    await live.settle()
    assert hass.states.get("media_player.neue_box").state == "unavailable"
    assert hass.states.get("number.neue_box_maximum_volume").state == "74"


async def test_live_box_has_no_tracker_option(hass, cloud, live):
    result = await hass.config_entries.options.async_init(live.entry.entry_id)
    assert [str(k) for k in result["data_schema"].schema] == ["Rote Box", "scan_interval"]
