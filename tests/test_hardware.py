"""Alarm and white-light entities only for hardware the camera has (#76, #78)."""
import pytest

from vigicam_pure.hardware import detect_hardware, hardware_allows, has_siren, has_white_light


@pytest.mark.parametrize(
    ("model", "expected"),
    [
        ("VIGI%20C330I", False),
        ("VIGI%20C340I", False),
        ("VIGI C230I Mini", False),
        ("VIGI C330i", False),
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


# Bruce's C330 and C330I diagnostics (#76): both report every alarm field; neither has a speaker.
C330 = {"device_info": {"device_model": "VIGI%20C330"}, "speaker": {}}
C330I = {"device_info": {"device_model": "VIGI%20C330I"}, "speaker": {}}
C540 = {"device_info": {"device_model": "VIGI%20C540"}, "speaker": {"volume": "50"}}


def test_c330_keeps_light_alarm_loses_siren():
    hw = detect_hardware(C330)
    assert hardware_allows("light_alarm", hw) and hardware_allows("alarm", hw)
    assert not hardware_allows("sound_alarm", hw)
    assert not hardware_allows("alarm_sound_times", hw)


def test_c330i_loses_every_alarm_and_white_light_entity():
    hw = detect_hardware(C330I)
    for key in ("alarm", "alarm_trigger", "alarm_stop", "light_alarm", "sound_alarm",
                "spotlight", "full_color_people_enhance"):
        assert not hardware_allows(key, hw), key


def test_full_camera_keeps_everything():
    hw = detect_hardware(C540)
    assert all(hardware_allows(k, hw) for k in ("alarm", "sound_alarm", "light_alarm", "spotlight"))


def test_siren_seen_before_survives_a_failed_speaker_read():
    assert detect_hardware(C330, siren_seen_before=True)["siren"] is True


def test_unlisted_keys_and_missing_hardware_default_to_allowed():
    assert hardware_allows("motion_detection", {"siren": False, "white_light": False})
    assert hardware_allows("sound_alarm", {})
