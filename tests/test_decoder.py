import pytest

from custom_components.wifi_qr_decoder.decoder import decode_wifi_qr, parse_wifi_qr

from .common import qr_png


@pytest.mark.parametrize(
    "password",
    ["plain123", 'pa;ss:wo\\rd,"x"', "ends\\", ";;", "P:x;S:y", "heslo-ľšč", "a b"],
)
def test_round_trip(password):
    assert decode_wifi_qr(qr_png("Guest; 5G: home", password)) == (
        "Guest; 5G: home",
        password,
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("WIFI:S:Open;T:nopass;;", ("Open", None)),
        ("WIFI:S:Open;P:;;", ("Open", "")),
        ("WIFI:P:secret;S:Net", ("Net", "secret")),
        ("WIFI:S:Net;P:a:b;;", ("Net", "a:b")),
        ("WIFI:", (None, None)),
        ("WIFI:S:Net\\", ("Net", None)),
        ("https://example.com", (None, None)),
    ],
)
def test_parse(text, expected):
    assert parse_wifi_qr(text) == expected
