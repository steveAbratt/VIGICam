"""What the camera physically has, where its firmware reports more than that.

Decided once at setup and kept in entry_data["hardware"], so entity creation and the
Alarm guard agree for the whole session instead of one transient read changing one but
not the other.
"""
from __future__ import annotations

import re
import urllib.parse

# The model number itself ends in "I" (C330I, C340I), not just the name ("C230I Mini" is
# IR-only; "C440 Mini" is not). Only matched on the URL-decoded model.
_IR_ONLY_MODEL = re.compile(r"\b[A-Z]+\d+I\b", re.I)


def has_siren(data: dict) -> bool:
    """Firmware reports the sound-alarm settings on every model; only cameras with a
    speaker answer the speaker read (C330 and C330i return it empty, #76)."""
    return bool(data.get("speaker"))


def has_white_light(data: dict) -> bool:
    """False only for IR-only models. Their firmware still reports every white-light
    setting (C330i: #76; C340i: #78), so the "I" TP-Link gives them is the tell.
    Callers keep their own check that the setting exists at all."""
    model = urllib.parse.unquote(data.get("device_info", {}).get("device_model") or "")
    return not _IR_ONLY_MODEL.search(model)


def detect_hardware(data: dict, siren_seen_before: bool = False) -> dict[str, bool]:
    """The camera's outputs. A siren seen on an earlier start is kept: an empty speaker
    read can be a failed read, and losing Alarm Sound for a session over it is worse
    than showing it on a camera that answered the speaker read before."""
    return {
        "siren": has_siren(data) or siren_seen_before,
        "white_light": has_white_light(data),
    }


def hardware_allows(key: str, hardware: dict[str, bool]) -> bool:
    """Whether the entity with this key has hardware to act on. Unlisted keys: yes."""
    siren = hardware.get("siren", True)
    white = hardware.get("white_light", True)
    needs = {
        "sound_alarm": siren,
        "alarm_sound_times": siren,
        "light_alarm": white,
        "spotlight": white,
        "full_color_people_enhance": white,
        "full_color_vehicle_enhance": white,
        # The master Alarm and its trigger/stop act through whichever output exists.
        "alarm": siren or white,
        "alarm_trigger": siren or white,
        "alarm_stop": siren or white,
    }
    return needs.get(key, True)
