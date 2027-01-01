import logging
import re
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

# Shown as the password sensor state instead of the real password.
MASKED_PASSWORD = "********"
NO_PASSWORD = "none"


def normalize_ssid(ssid: str) -> str:
    ssid = ssid.lower().strip()
    ssid = re.sub(r"[^a-z0-9_]+", "_", ssid)
    ssid = re.sub(r"_+", "_", ssid)
    return ssid.strip("_")


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up sensors for a config entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]

    entities = [
        WifiSSIDSensor(coordinator, entry),
        WifiPasswordSensor(coordinator, entry),
        WifiDecodeStatusSensor(coordinator, entry),
    ]
    async_add_entities(entities)


class WifiBaseSensor(CoordinatorEntity, SensorEntity):
    """Base class for WiFi QR Decoder sensors."""

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self.entry = entry
        self._ssid = None
        self._safe_ssid = None
        self._update_ssid_context()

    def _update_ssid_context(self):
        data = self.coordinator.data or {}
        ssid = data.get("ssid")
        if ssid:
            self._ssid = ssid
            self._safe_ssid = normalize_ssid(ssid)
        else:
            self._ssid = "Unknown"
            self._safe_ssid = f"entry_{self.entry.entry_id}"

    @property
    def device_info(self) -> DeviceInfo:
        """Group sensors under one device per config entry."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.entry.entry_id)},
            name=self.entry.title,
            manufacturer="WiFi QR Decoder",
            model="QR WiFi Credential Extractor",
        )

    @property
    def available(self):
        return self.coordinator.last_update_success

    async def async_update(self):
        """Request coordinator refresh."""
        await self.coordinator.async_request_refresh()

    @property
    def should_poll(self) -> bool:
        return False

    @property
    def extra_state_attributes(self):
        attrs = {}
        if self._ssid and self._ssid != "Unknown":
            attrs["decoded_ssid"] = self._ssid
        return attrs

    @property
    def _data(self):
        return self.coordinator.data or {}


class WifiSSIDSensor(WifiBaseSensor):
    """Sensor for decoded SSID."""

    _attr_translation_key = "ssid"  # Used by the dashboard card

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_{self._safe_ssid}_ssid"

    @property
    def name(self):
        return f"{self._ssid} SSID"

    @property
    def native_value(self):
        self._update_ssid_context()
        return self._data.get("ssid")


class WifiPasswordSensor(WifiBaseSensor):
    """Sensor for the decoded WiFi password.

    The password is never used as the entity state, because states are written
    to the recorder, history and logbook. Instead the state is a masked
    placeholder and the real password is exposed through the ``password``
    attribute, which is excluded from the recorder database
    (``_unrecorded_attributes``). Read it with
    ``state_attr('sensor.<ssid>_password', 'password')``.
    """

    # Attributes listed here are kept in the live state machine but are not
    # written to the recorder database (and so not to history/logbook).
    _unrecorded_attributes = frozenset({"password"})
    _attr_translation_key = "password"  # Used by the dashboard card

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_{self._safe_ssid}_password"

    @property
    def name(self):
        return f"{self._ssid} Password"

    @property
    def native_value(self):
        self._update_ssid_context()
        password = self._data.get("password")
        if password is None:
            return None
        return MASKED_PASSWORD if password else NO_PASSWORD

    @property
    def extra_state_attributes(self):
        attrs = super().extra_state_attributes
        password = self._data.get("password")
        if password:
            attrs["password"] = password
        return attrs


class WifiDecodeStatusSensor(WifiBaseSensor):
    """Sensor for decode status."""

    _attr_translation_key = "decode_status"  # Used by the dashboard card

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_{self._safe_ssid}_decode_status"

    @property
    def name(self):
        return f"{self._ssid} Decode Status"

    @property
    def native_value(self):
        self._update_ssid_context()
        return self._data.get("status")

    @property
    def extra_state_attributes(self):
        attrs = super().extra_state_attributes
        attrs["image_entity"] = self.coordinator.image_entity_id
        return attrs
