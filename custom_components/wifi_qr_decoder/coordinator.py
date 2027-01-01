import asyncio
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, CONF_IMAGE_ENTITY
from .decoder import decode_wifi_qr

_LOGGER = logging.getLogger(__name__)

IMAGE_TIMEOUT = 10


class WifiQRCoordinator(DataUpdateCoordinator):
    """Coordinator for decoding WiFi QR codes."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry):
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{entry.entry_id}",
            update_interval=None,  # On image change or service call
        )
        self.entry = entry
        self.image_entity_id: str = entry.data[CONF_IMAGE_ENTITY]

    @callback
    def async_track_image(self) -> CALLBACK_TYPE:
        """Decode again whenever the image changes."""

        @callback
        def _image_changed(event) -> None:
            new_state = event.data["new_state"]
            old_state = event.data["old_state"]
            if new_state is None or new_state.state in (
                STATE_UNAVAILABLE,
                STATE_UNKNOWN,
            ):
                return
            # The state is the time the image last changed. Attribute-only
            # updates (the access token rotates every few minutes) are ignored.
            if old_state is not None and old_state.state == new_state.state:
                return
            self.hass.async_create_task(self.async_request_refresh())

        return async_track_state_change_event(
            self.hass, [self.image_entity_id], _image_changed
        )

    async def _async_get_image(self) -> bytes:
        """Read the image directly from the image entity, without HTTP."""
        entity_id = self.image_entity_id
        component = self.hass.data.get("image")
        entity = component.get_entity(entity_id) if component else None
        if entity is None or not entity.available:
            raise UpdateFailed(
                f"Image entity {entity_id} is not available. Check that it is "
                "enabled and that its integration is running"
            )

        try:
            async with asyncio.timeout(IMAGE_TIMEOUT):
                image = await entity.async_image()
        except Exception as err:
            raise UpdateFailed(
                f"Could not read image entity {entity_id}: {type(err).__name__}"
            ) from err

        if not image:
            raise UpdateFailed(f"Image entity {entity_id} returned no image")
        return image

    async def _async_update_data(self):
        """Decode the QR code for the configured image entity."""
        image = await self._async_get_image()

        try:
            ssid, password = await self.hass.async_add_executor_job(
                decode_wifi_qr, image
            )
        except OSError as err:  # Includes PIL.UnidentifiedImageError
            _LOGGER.warning("Cannot open image of %s: %s", self.image_entity_id, err)
            ssid = password = None

        status = "ok" if ssid else "decode_failed"
        if not ssid:
            _LOGGER.warning("No WiFi QR code found in %s", self.image_entity_id)

        return {
            "ssid": ssid,
            "password": password,
            "status": status,
        }
