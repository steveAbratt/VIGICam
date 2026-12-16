"""What the camera physically has, where its firmware reports more than that."""
from __future__ import annotations

import re
import urllib.parse

# The model number itself ends in "I" (C330I, C340I), not just the name ("C230I Mini" is
# IR-only; "C440 Mini" is not).
_IR_ONLY_MODEL = re.compile(r"\b[A-Z]+\d+I\b")


def has_siren(data: dict) -> bool:
    """Firmware reports the sound-alarm settings on every model; only cameras with a
    speaker answer the speaker read (C330 and C330i return it empty, #76)."""
    return bool(data.get("speaker"))


def has_white_light(data: dict) -> bool:
    """False only for IR-only models. Their firmware still reports every white-light
    setting (C330i, C340i: #76, #78), so the "i" TP-Link gives them is the tell.
    Callers keep their own check that the setting exists at all."""
    model = urllib.parse.unquote(data.get("device_info", {}).get("device_model") or "")
    return not _IR_ONLY_MODEL.search(model.upper())
