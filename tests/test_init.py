import logging
from datetime import timedelta

import pytest
from homeassistant.components.image import ImageEntity
from homeassistant.config_entries import ConfigEntryState
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.wifi_qr_decoder.const import CONF_IMAGE_ENTITY, DOMAIN

from .common import qr_png, text_png

IMAGE = "image.guest_qr"
SSID = "sensor.guest_ssid"
PASSWORD = "sensor.guest_password"
STATUS = "sensor.guest_decode_status"


class FakeImage(ImageEntity):
    _attr_should_poll = False
    _attr_content_type = "image/png"
    entity_id = IMAGE

    def __init__(self, hass, data):
        super().__init__(hass)
        self.reads = 0
        self.error = None
        self.data = data
        self._attr_image_last_updated = dt_util.utcnow()

    async def async_image(self):
        self.reads += 1
        if self.error:
            raise self.error
        return self.data

    def change(self, data):
        self.data = data
        self._attr_image_last_updated += timedelta(seconds=1)
        self.async_write_ha_state()

    def set_available(self, available):
        self._attr_available = available
        self.async_write_ha_state()


@pytest.fixture
async def image(hass):
    assert await async_setup_component(hass, "image", {})
    return FakeImage(hass, qr_png("Guest", "first;one"))


@pytest.fixture
def entry(hass):
    entry = MockConfigEntry(
        domain=DOMAIN, title="Guest", data={CONF_IMAGE_ENTITY: IMAGE}
    )
    entry.add_to_hass(hass)
    return entry


async def add_image(hass, image):
    await hass.data["image"].async_add_entities([image])
    await hass.async_block_till_done()


async def setup_entry(hass, entry):
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def pass_time(hass, seconds):
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=seconds))
    await hass.async_block_till_done(wait_background_tasks=True)


def password(hass):
    return hass.states.get(PASSWORD).attributes.get("password")


async def test_setup_without_any_url(hass, image, entry):
    """The image is read in-process, so no URL or UniFi entry is needed."""
    hass.config.external_url = "http://unreachable.invalid"
    await add_image(hass, image)
    await setup_entry(hass, entry)

    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(SSID).state == "Guest"
    assert hass.states.get(STATUS).state == "ok"
    assert hass.states.get(PASSWORD).state == "********"
    assert password(hass) == "first;one"


async def test_setup_retries_until_image_exists(hass, image, entry):
    await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY

    await pass_time(hass, 60)
    assert entry.state is ConfigEntryState.SETUP_RETRY

    await add_image(hass, image)
    await pass_time(hass, 600)
    assert entry.state is ConfigEntryState.LOADED
    assert password(hass) == "first;one"


async def test_password_change_is_picked_up(hass, image, entry):
    await add_image(hass, image)
    await setup_entry(hass, entry)

    image.change(qr_png("Guest", "second"))
    await hass.async_block_till_done()
    assert password(hass) == "second"

    # A second change inside the refresh cooldown is delayed, not lost
    image.change(qr_png("Guest", "third"))
    await hass.async_block_till_done()
    await pass_time(hass, 15)
    assert password(hass) == "third"


async def test_token_rotation_does_not_decode_again(hass, image, entry):
    await add_image(hass, image)
    await setup_entry(hass, entry)
    reads = image.reads

    image.async_update_token()
    image.async_write_ha_state()
    await hass.async_block_till_done()
    assert image.reads == reads


async def test_image_outage_keeps_password_and_recovers(hass, image, entry):
    await add_image(hass, image)
    await setup_entry(hass, entry)

    image.set_available(False)
    await hass.async_block_till_done()
    assert password(hass) == "first;one"

    image.data = qr_png("Guest", "changed")
    image.set_available(True)
    await hass.async_block_till_done()
    assert password(hass) == "changed"


async def test_read_error_then_recovery(hass, image, entry):
    await add_image(hass, image)
    await setup_entry(hass, entry)

    image.error = RuntimeError("boom")
    await hass.services.async_call(DOMAIN, "force_decode", blocking=True)
    await hass.async_block_till_done()
    assert hass.states.get(STATUS).state == "unavailable"

    image.error = None
    image.change(qr_png("Guest", "back"))
    await hass.async_block_till_done()
    await pass_time(hass, 15)
    assert password(hass) == "back"


@pytest.mark.parametrize(
    "data",
    [text_png("https://example.com"), b"not an image"],
    ids=["other_qr", "not_an_image"],
)
async def test_undecodable_image(hass, image, entry, data):
    image.data = data
    await add_image(hass, image)
    await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.guest_unknown_decode_status").state == "decode_failed"


async def test_password_is_never_logged(hass, image, entry, caplog):
    caplog.set_level(logging.DEBUG, logger="custom_components.wifi_qr_decoder")
    image.data = qr_png("Guest", "TopSecret99")
    await add_image(hass, image)
    await setup_entry(hass, entry)
    assert password(hass) == "TopSecret99"
    ours = [
        r.getMessage()
        for r in caplog.records
        if r.name.startswith("custom_components.wifi_qr_decoder")
    ]
    assert ours
    assert not any("TopSecret99" in message for message in ours)


async def test_unload_stops_tracking(hass, image, entry):
    await add_image(hass, image)
    await setup_entry(hass, entry)
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    reads = image.reads

    image.change(qr_png("Guest", "later"))
    await hass.async_block_till_done()
    assert image.reads == reads
    assert not hass.services.has_service(DOMAIN, "force_decode")
