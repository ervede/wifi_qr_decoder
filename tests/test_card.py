"""The dashboard card that ships with the integration."""

from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration

from custom_components.wifi_qr_decoder.const import CARD_URL, DOMAIN

from .test_init import IMAGE, STATUS, add_image, entry, image, setup_entry  # noqa: F401


async def test_card_is_served_and_loaded(hass, image, entry, hass_client):  # noqa: F811
    await add_image(hass, image)
    await setup_entry(hass, entry)

    version = (await async_get_integration(hass, DOMAIN)).version
    assert f"{CARD_URL}?v={version}" in hass.data[DATA_EXTRA_MODULE_URL].urls

    response = await (await hass_client()).get(CARD_URL)
    assert response.status == 200
    assert "javascript" in response.headers["Content-Type"]
    assert "wifi-qr-decoder-card" in await response.text()


async def test_card_can_find_the_sensors(hass, image, entry):  # noqa: F811
    """Sensors created by earlier versions get a translation key as well."""
    registry = er.async_get(hass)
    old = registry.async_get_or_create(
        "sensor", DOMAIN, f"{entry.entry_id}_guest_password", config_entry=entry
    )
    assert old.translation_key is None

    await add_image(hass, image)
    await setup_entry(hass, entry)

    sensors = er.async_entries_for_config_entry(registry, entry.entry_id)
    assert {sensor.translation_key for sensor in sensors} == {
        "ssid",
        "password",
        "decode_status",
    }
    assert registry.async_get(old.entity_id).translation_key == "password"
    assert len({sensor.device_id for sensor in sensors}) == 1
    assert hass.states.get(STATUS).attributes["image_entity"] == IMAGE
