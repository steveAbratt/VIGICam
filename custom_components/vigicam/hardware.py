"""What the camera physically has, where its firmware reports more than that.

Decided once at setup and kept in entry_data["hardware"], so entity creation and the
Alarm guard agree for the whole session instead of one transient read changing one but
not the other.
"""
from __future__ import annotations

import re
import urllib.parse

# The model number itself ends in "I" (C330I, C340I): "C230I Mini" is IR-only, "C440 Mini"
# is not.
_IR_ONLY_MODEL = re.compile(r"\b[A-Z]+\d+I\b", re.I)

# Which hardware each entity key needs; any one listed is enough. Unlisted keys need none.
_NEEDS: dict[str, tuple[str, ...]] = {
    "sound_alarm": ("siren",),
    "alarm_sound_times": ("siren",),
    "light_alarm": ("white_light",),
    "spotlight": ("white_light",),
    "full_color_people_enhance": ("white_light",),
    "full_color_vehicle_enhance": ("white_light",),
    # The master Alarm and its trigger/stop act through whichever output exists.
    "alarm": ("siren", "white_light"),
    "alarm_trigger": ("siren", "white_light"),
    "alarm_stop": ("siren", "white_light"),
}


def siren_from_reads(data: dict, combined: bool) -> bool | None:
    """True with a speaker, False without, None when this read can't tell.

    Firmware reports the sound-alarm settings on every model; only cameras with a speaker
    answer the speaker read. Only a combined read decides: there the speaker and
    microphone sections arrive in one reply, so a microphone beside no speaker means no
    speaker (C330, C330i: #76). Read one module at a time, the speaker request can fail
    alone, and a lone reply can carry a bare status that looks like an answer.
    """
    if not combined:
        return None
    if data.get("speaker"):
        return True
    if data.get("microphone"):
        return False
    return None


def has_white_light(data: dict) -> bool:
    """False only for IR-only models. Their firmware still reports every white-light
    setting (C330i: #76; C340i: #78), so the "I" TP-Link gives them is the tell.
    Callers keep their own check that the setting exists at all."""
    model = urllib.parse.unquote(data.get("device_info", {}).get("device_model") or "")
    return not _IR_ONLY_MODEL.search(model)


def detect_hardware(
    data: dict, combined: bool, siren_remembered: bool | None = None
) -> tuple[dict[str, bool], bool]:
    """The camera's outputs, and whether this read decided the siren (so it is worth
    remembering). When it can't tell, use the last answer; with none, assume a siren,
    since hiding a real one is worse than showing a switch that does nothing."""
    siren = siren_from_reads(data, combined)
    decided = siren is not None
    if siren is None:
        siren = True if siren_remembered is None else siren_remembered
    return {"siren": siren, "white_light": has_white_light(data)}, decided


def hardware_allows(key: str, hardware: dict[str, bool]) -> bool:
    needs = _NEEDS.get(key)
    return needs is None or any(hardware[h] for h in needs)


def alarm_has_output(data: dict, recently_on: set[str], hardware: dict[str, bool]) -> bool:
    """The Alarm master only arms the camera's alarm: with every output off it stores "on"
    and does nothing (#79, C540S and C350; the camera's own web page behaves the same).
    Only outputs the camera has count: a C330 reports its absent siren as "on". Firmware
    without the separate outputs is not blocked, and any value but "off" counts as on.
    """
    if recently_on & {"light_alarm", "sound_alarm"}:
        return True
    alarm = data.get("alarm", {})
    outputs = [
        alarm[field]
        for field, key in (("light_alarm_enabled", "light_alarm"), ("sound_alarm_enabled", "sound_alarm"))
        if field in alarm and hardware_allows(key, hardware)
    ]
    return not outputs or any(v != "off" for v in outputs)
