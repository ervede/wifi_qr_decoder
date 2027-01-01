from io import BytesIO

import segno
from segno import helpers


def _png(qr) -> bytes:
    buffer = BytesIO()
    qr.save(buffer, kind="png", scale=6)
    return buffer.getvalue()


def qr_png(ssid: str, password: str) -> bytes:
    return _png(helpers.make_wifi(ssid=ssid, password=password, security="WPA"))


def text_png(text: str) -> bytes:
    return _png(segno.make(text))
