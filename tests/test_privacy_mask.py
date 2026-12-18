"""Privacy Mask writes: unspecified values are kept, and a style change on a mask that
stays on is sent as off, then on (the camera ignores it otherwise)."""
import asyncio

import aiohttp
import pytest

from vigicam_pure.openapi import (
    VIGIOpenAPI,
    VIGIOpenAPIConnectionError,
    VIGIOpenAPIError,
    set_privacy_mask,
)


class FakeOpenAPI:
    host = "camera"

    def __init__(self, enabled, cover_type, fail_on=()):
        self.state = {"enabled": enabled}
        if cover_type is not None:
            self.state["cover_type"] = cover_type
        self.sets = []
        self.fail_on = set(fail_on)  # 1-based numbers of setPrivacyMask calls that fail

    async def call(self, method, params=None):
        if method == "getPrivacyMask":
            return {"method": method, "result": dict(self.state), "errCode": 0}
        assert method == "setPrivacyMask"
        self.sets.append(params)
        if len(self.sets) in self.fail_on:
            raise VIGIOpenAPIError("refused")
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
    assert sends(api) == sent


def sends(api):
    return [(p["enabled"], p.get("cover_type")) for p in api.sets]


def test_failed_style_change_puts_the_mask_back_on():
    api = FakeOpenAPI("on", "0", fail_on={2})
    with pytest.raises(VIGIOpenAPIError):
        asyncio.run(set_privacy_mask(api, cover_type="1"))
    assert sends(api) == [("off", "1"), ("on", "1"), ("on", "0")]
    assert api.state == {"enabled": "on", "cover_type": "0"}


def test_failed_off_step_still_puts_the_mask_back_on():
    # The reply to "off" can be lost after the camera has applied it.
    api = FakeOpenAPI("on", "0", fail_on={1})
    with pytest.raises(VIGIOpenAPIError):
        asyncio.run(set_privacy_mask(api, cover_type="1"))
    assert sends(api) == [("off", "1"), ("on", "0")]


def test_no_cover_type_reported_is_not_invented():
    api = FakeOpenAPI("off", None)
    asyncio.run(set_privacy_mask(api, enabled=True))
    assert api.sets == [{"enabled": "on"}]


@pytest.mark.parametrize("stage", ["login", "request"])
def test_network_errors_are_connection_errors(stage, monkeypatch):
    api = VIGIOpenAPI("192.0.2.1", "u", "p")

    async def fail(*_args):
        raise aiohttp.ClientConnectionError("down")

    async def stok():
        return "s"

    monkeypatch.setattr(api, "_ensure_stok", fail if stage == "login" else stok)
    monkeypatch.setattr(api, "_call_raw", fail)
    with pytest.raises(VIGIOpenAPIConnectionError):
        asyncio.run(api.call("getPrivacyMask"))


def test_non_object_reply_is_rejected():
    class Reply:
        async def json(self, content_type=None):
            return None

    with pytest.raises(ValueError):
        asyncio.run(VIGIOpenAPI._json_object(Reply()))
