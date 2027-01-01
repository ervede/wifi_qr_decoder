from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.typing import ConfigType
from homeassistant.helpers import config_validation as cv
from homeassistant.loader import async_get_integration

from .const import CARD_FILENAME, CARD_URL, DOMAIN, PLATFORMS, SERVICE_FORCE_DECODE
from .coordinator import WifiQRCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType):
    """Load the dashboard card. YAML configuration is not used."""
    hass.data.setdefault(DOMAIN, {})

    card = Path(__file__).parent / "frontend" / CARD_FILENAME
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL, str(card), cache_headers=True)]
    )
    # The version in the URL makes browsers load the new card after an update
    integration = await async_get_integration(hass, DOMAIN)
    add_extra_js_url(hass, f"{CARD_URL}?v={integration.version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Set up WiFi QR Decoder from a config entry."""

    coordinator = WifiQRCoordinator(hass, entry)
    # Raises ConfigEntryNotReady when the image is not available yet (UniFi still
    # starting, for example). Home Assistant then keeps retrying in the background.
    await coordinator.async_config_entry_first_refresh()
    entry.async_on_unload(coordinator.async_track_image())

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Register service once
    if not hass.services.has_service(DOMAIN, SERVICE_FORCE_DECODE):

        async def handle_force_decode(call):
            """Handle manual force decode for all or a specific entry."""
            target_entry_id = call.data.get("config_entry_id")
            if target_entry_id:
                coord = hass.data[DOMAIN].get(target_entry_id)
                if coord:
                    await coord.async_request_refresh()
            else:
                for coord in hass.data[DOMAIN].values():
                    await coord.async_request_refresh()

        hass.services.async_register(
            DOMAIN,
            SERVICE_FORCE_DECODE,
            handle_force_decode,
        )

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)

    # If no entries left, remove service
    if not hass.data[DOMAIN]:
        if hass.services.has_service(DOMAIN, SERVICE_FORCE_DECODE):
            hass.services.async_remove(DOMAIN, SERVICE_FORCE_DECODE)

    return unload_ok
