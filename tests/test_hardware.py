"""Alarm and white-light entities only for hardware the camera has (#76, #78)."""
import pathlib
import re

import pytest

from vigicam_pure.hardware import (
    _NEEDS,
    alarm_has_output,
    detect_hardware,
    hardware_allows,
    has_white_light,
    siren_from_reads,
)

_SRC = pathlib.Path(__file__).resolve().parent.parent / "custom_components" / "vigicam"


@pytest.mark.parametrize(
    ("model", "expected"),
    [
        ("VIGI%20C330I", False),
        ("VIGI%20C340I", False),
        ("VIGI C330i", False),
        ("VIGI%20C330", True),
        ("VIGI C540V", True),
        ("InSight%20S245", True),
        ("InSight S385PI", True),
        ("", True),
        (None, True),
    ],
)
def test_white_light_by_model(model, expected):
    assert has_white_light({"device_info": {"device_model": model}}) is expected


def test_white_light_without_device_info():
    assert has_white_light({}) is True


MIC = {"volume": "40", "mute": "off"}


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({"speaker": {"volume": "50"}, "microphone": MIC}, True),
        # C330 / C330i (#76): the audio module answers, the speaker section is empty.
        ({"speaker": {}, "microphone": MIC}, False),
        # The whole audio read failed: can't tell.
        ({"speaker": {}, "microphone": {}}, None),
        ({}, None),
    ],
)
def test_siren_from_reads(data, expected):
    assert siren_from_reads(data, combined=True) is expected


def test_reads_one_module_at_a_time_never_decide_the_siren():
    # The speaker request can fail alone while the microphone answers.
    assert siren_from_reads({"speaker": {}, "microphone": MIC}, combined=False) is None
    assert siren_from_reads({"speaker": {"error_code": 0}, "microphone": MIC}, combined=False) is None


# Bruce's C330 and C330I diagnostics (#76): both report every alarm field; neither has a speaker.
C330 = {"device_info": {"device_model": "VIGI%20C330"}, "speaker": {}, "microphone": MIC}
C330I = {"device_info": {"device_model": "VIGI%20C330I"}, "speaker": {}, "microphone": MIC}
C540 = {"device_info": {"device_model": "VIGI%20C540"}, "speaker": {"volume": "50"}, "microphone": MIC}
FAILED_AUDIO = {"device_info": {"device_model": "VIGI%20C540"}, "speaker": {}, "microphone": {}}


def test_c330_keeps_light_alarm_loses_siren():
    hw = detect_hardware(C330, True)[0]
    assert hardware_allows("light_alarm", hw) and hardware_allows("alarm", hw)
    assert not hardware_allows("sound_alarm", hw)
    assert not hardware_allows("alarm_sound_times", hw)


def test_c330i_loses_every_alarm_and_white_light_entity():
    hw = detect_hardware(C330I, True)[0]
    for key in ("alarm", "alarm_trigger", "alarm_stop", "light_alarm", "sound_alarm",
                "spotlight", "full_color_people_enhance"):
        assert not hardware_allows(key, hw), key


def test_full_camera_keeps_everything():
    hw = detect_hardware(C540, True)[0]
    assert all(hardware_allows(k, hw) for k in _NEEDS)


def test_failed_audio_read_falls_back_to_the_last_answer():
    for combined in (True, False):
        hw, decided = detect_hardware(FAILED_AUDIO, combined, siren_remembered=False)
        assert hw["siren"] is False and decided is False
    # First start with no answer yet: keep Alarm Sound rather than hide a real siren.
    hw, decided = detect_hardware(C330, False)
    assert hw["siren"] is True and decided is False


def test_a_combined_read_overrides_the_remembered_answer():
    assert detect_hardware(C330, True, siren_remembered=True) == (
        {"siren": False, "white_light": True}, True)
    assert detect_hardware(C540, True, siren_remembered=False)[0]["siren"] is True


def test_unlisted_keys_need_nothing():
    assert hardware_allows("motion_detection", {"siren": False, "white_light": False})


def test_every_gated_key_is_a_real_entity_key():
    # A typo here would silently leave an entity ungated.
    source = "\n".join(p.read_text() for p in _SRC.glob("*.py"))
    keys = set(re.findall(r'key="([a-z_]+)"', source))
    keys |= set(re.findall(r'_switch_switch\("([a-z_]+)"', source))
    keys |= set(re.findall(r'AlarmButtonDesc\(\s*"([a-z_]+)"', source))
    keys.add("spotlight")  # light.py: the one entity without a description
    assert set(_NEEDS) <= keys, set(_NEEDS) - keys


NO_SIREN = {"siren": False, "white_light": True}
BOTH = {"siren": True, "white_light": True}


@pytest.mark.parametrize(
    ("alarm", "recently_on", "hardware", "allowed"),
    [
        # C330: siren reported "on" but absent, light off -> nothing to set off.
        ({"light_alarm_enabled": "off", "sound_alarm_enabled": "on"}, set(), NO_SIREN, False),
        ({"light_alarm_enabled": "on", "sound_alarm_enabled": "on"}, set(), NO_SIREN, True),
        ({"light_alarm_enabled": "off", "sound_alarm_enabled": "on"}, set(), BOTH, True),
        ({"light_alarm_enabled": "off", "sound_alarm_enabled": "off"}, set(), BOTH, False),
        # A sibling switched on moments ago, not yet in the poll (#106).
        ({"light_alarm_enabled": "off", "sound_alarm_enabled": "off"}, {"light_alarm"}, BOTH, True),
        # Firmware without separate outputs is not blocked.
        ({"enabled": "off"}, set(), BOTH, True),
    ],
)
def test_alarm_needs_an_output_the_camera_has(alarm, recently_on, hardware, allowed):
    assert alarm_has_output({"alarm": alarm}, recently_on, hardware) is allowed
