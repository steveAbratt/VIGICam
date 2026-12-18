"""Privacy Mask writes: unspecified values are kept, and a style change on a mask that
stays on is sent as off, then on (the camera ignores it otherwise)."""
import asyncio

import pytest

from vigicam_pure.openapi import set_privacy_mask


class FakeOpenAPI:
    def __init__(self, enabled, cover_type):
        self.state = {"enabled": enabled, "cover_type": cover_type}
        self.sets = []

    async def call(self, method, params=None):
        if method == "getPrivacyMask":
            return {"method": method, "result": dict(self.state), "errCode": 0}
        assert method == "setPrivacyMask"
        self.sets.append(params)
        self.state = dict(params)
        return {"method": method, "errCode": 0}


@pytest.mark.parametrize(
    ("start", "kwargs", "sent"),
    [
        # Switch on or off: the style is kept.
        (("off", "1"), {"enabled": True}, [("on", "1")]),
        (("on", "0"), {"enabled": False}, [("off", "0")]),
        # Style change while on: off first, so the camera applies it.
        (("on", "0"), {"cover_type": "1"}, [("off", "1"), ("on", "1")]),
        # Style change while off: a single write; the mask stays off.
        (("off", "0"), {"cover_type": "1"}, [("off", "1")]),
        # Same style while on: no needless off.
        (("on", "1"), {"cover_type": "1"}, [("on", "1")]),
    ],
)
def test_set_privacy_mask(start, kwargs, sent):
    api = FakeOpenAPI(*start)
    asyncio.run(set_privacy_mask(api, **kwargs))
    assert [(p["enabled"], p["cover_type"]) for p in api.sets] == sent
