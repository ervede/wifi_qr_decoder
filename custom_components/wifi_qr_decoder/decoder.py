"""Decode WiFi credentials from a QR code image.

Never log the decoded text: it contains the WiFi password.
"""

from io import BytesIO

from PIL import Image
from pyzbar.pyzbar import decode

WIFI_PREFIX = "WIFI:"


def parse_wifi_qr(text: str) -> tuple[str | None, str | None]:
    """Return (ssid, password) from a ``WIFI:T:WPA;S:name;P:secret;;`` text.

    The characters ``\\ ; , : "`` are escaped with a backslash inside values.
    """
    if not text.startswith(WIFI_PREFIX):
        return None, None

    fields: dict[str, str] = {}
    key: str | None = None
    buffer: list[str] = []
    chars = iter(text[len(WIFI_PREFIX) :])

    for char in chars:
        if char == "\\":
            buffer.append(next(chars, ""))
        elif char == ":" and key is None:
            key = "".join(buffer)
            buffer = []
        elif char == ";":
            if key is not None:
                fields.setdefault(key, "".join(buffer))
            key = None
            buffer = []
        else:
            buffer.append(char)

    # Tolerate a missing trailing ";"
    if key is not None:
        fields.setdefault(key, "".join(buffer))

    return fields.get("S"), fields.get("P")


def decode_wifi_qr(image_bytes: bytes) -> tuple[str | None, str | None]:
    """Decode a WiFi QR code image. Blocking, run it in the executor."""
    with Image.open(BytesIO(image_bytes)) as image:
        for symbol in decode(image):
            ssid, password = parse_wifi_qr(symbol.data.decode("utf-8", "replace"))
            if ssid:
                return ssid, password
    return None, None
