"""Alarm and white-light entities only for hardware the camera has (#76, #78)."""
import pytest

from vigicam_pure.hardware import has_siren, has_white_light


@pytest.mark.parametrize(
    ("model", "expected"),
    [
        ("VIGI%20C330I", False),
        ("VIGI%20C340I", False),
        ("VIGI C230I Mini", False),
        ("VIGI%20C330", True),
        ("VIGI C540V", True),
        ("VIGI C440 Mini", True),
        ("InSight%20S245", True),
        ("", True),
        (None, True),
    ],
)
def test_white_light_by_model(model, expected):
    assert has_white_light({"device_info": {"device_model": model}}) is expected


def test_white_light_without_device_info():
    assert has_white_light({}) is True


@pytest.mark.parametrize(
    ("speaker", "expected"),
    [({}, False), (None, False), ({"volume": "50", "mute": "off"}, True)],
)
def test_siren_needs_speaker_reply(speaker, expected):
    assert has_siren({"speaker": speaker}) is expected
