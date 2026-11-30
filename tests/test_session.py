"""TikTok sign-in helpers: detection, cookie file format, and that cookies stay on tiktok.com."""
from __future__ import annotations

import time

from tiktokwatch import session
from tiktokwatch.tiktok import TikTokClient


def ck(name, value="v", domain=".tiktok.com", **kw):
    return {"name": name, "value": value, "domain": domain, "path": "/", "secure": True, "http_only": False,
            "expires": 0, **kw}


def test_signed_in_detection():
    assert not session.signed_in([ck("ttwid")])
    assert session.signed_in([ck("sessionid")])
    assert not session.signed_in([ck("sessionid", value="")])
    assert not session.signed_in([ck("sessionid", expires=time.time() - 10)])
    assert not session.signed_in([ck("sessionid", domain=".example.com")])
    assert not session.signed_in([ck("sessionid", domain="nottiktok.com")])


def test_cookie_file_roundtrip_and_filtering(tmp_path):
    f = tmp_path / "web" / "c.txt"
    n = session.write_cookie_file([ck("sessionid", "abc", http_only=True, expires=1900000000),
                                   ck("msToken", "tok", domain="www.tiktok.com"),
                                   ck("other", "x", domain=".google.com")], f)
    assert n == 2
    text = f.read_text(encoding="utf-8")
    assert text.startswith("# Netscape HTTP Cookie File")
    assert "#HttpOnly_.tiktok.com\tTRUE\t/\tTRUE\t1900000000\tsessionid\tabc" in text
    assert "google" not in text
    assert session.read_cookie_file(f) == {"sessionid": "abc", "msToken": "tok"}


def test_client_uses_cookies_only_when_file_exists_and_only_when_signed(tmp_path):
    f = tmp_path / "c.txt"
    assert TikTokClient(cookies_file=str(f)).cookies_file == ""  # no file -> not used
    session.write_cookie_file([ck("sessionid", "abc")], f)
    c = TikTokClient(cookies_file=str(f))
    assert "cookies" not in c._kw()  # default requests (image servers etc.) never carry the sign-in
    assert c._kw(signed=True)["cookies"] == {"sessionid": "abc"}
    assert c._tool_args() == ["--cookies", str(f)]
    assert TikTokClient(proxy="http://p:1")._tool_args() == ["--proxy", "http://p:1"]
