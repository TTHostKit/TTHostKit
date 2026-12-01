"""The phone companion: what it answers, and above all what it refuses."""
import json
import socket
import urllib.error
import urllib.request

import pytest

from tthostkit import companion as c
from tthostkit.db import Database
from tthostkit.settings import Settings, FIELDS
from tthostkit.settings_schema import HELP

KEY = "test-key-123"


class Sig:
    def __init__(self):
        self.n = 0

    def emit(self, *_a):
        self.n += 1


class Engine:
    def __init__(self):
        self.paused = False
        self.recorders: dict = {}
        self.sessions: dict = {}
        self.state_changed = Sig()
        self.accounts_changed = Sig()
        self.checked = []

    def set_paused(self, on):
        self.paused = on

    def check_now(self, account_id=None):
        self.checked.append(account_id)

    def toggle_recording(self, handle):
        self.recorders[handle] = 1

    def mark_moment(self, handle, note=""):
        return None


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_a, **_k):
        return None


def call(port, path, cookie=KEY, method="GET", body=None, headers=None):
    """(status, headers, body bytes) without following a redirect."""
    h = dict(headers or {})
    if cookie:
        h["Cookie"] = f"{c.COOKIE}={cookie}"
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=body, method=method, headers=h)
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=10) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def post(port, action, cookie=KEY, hdr=True, **args):
    h = {"Content-Type": "application/json"} | ({"X-TTHK": "1"} if hdr else {})
    s, _h, b = call(port, "/api/do", cookie, "POST", json.dumps({"action": action, **args}).encode(), h)
    return s, json.loads(b)


@pytest.fixture()
def phone(tmp_path):
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "companion.control": True})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    aid = db.add_account("demo0.user")
    pic = dp.avatars / "demo0.jpg"
    pic.write_bytes(bytes(range(256)) * 4)                       # 1024 bytes that are easy to check
    db.update_account(aid, nickname="Demo", followers=10, is_live=1, avatar_path=str(pic))
    db.add_event("live_start", "Demo is LIVE", "body", aid, "demo0.user")
    eng = Engine()
    api = c.Api(db, s, dp, eng)
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    srv = c.CompanionServer(port, api, KEY, host="127.0.0.1")
    assert srv.start()
    yield {"port": port, "api": api, "db": db, "settings": s, "engine": eng, "aid": aid, "srv": srv}
    srv.stop()


def test_nothing_without_the_key(phone):
    p = phone["port"]
    assert call(p, "/", cookie="")[0] == 401
    s, _h, b = call(p, "/api/home", cookie="")
    assert s == 401 and json.loads(b) == {"error": "unpaired"}
    assert call(p, "/api/home", cookie="wrong")[0] == 401
    assert call(p, "/media/avatar/a/%d" % phone["aid"], cookie="")[0] == 401
    assert call(p, "/app.js", cookie="")[0] == 401
    assert call(p, "/icon.png", cookie="")[0] == 200                      # the pairing page shows it
    assert post(p, "pause", cookie="", on=True)[0] == 401 and phone["engine"].paused is False


def test_pairing_sets_a_cookie_scripts_cannot_read(phone):
    s, h, _b = call(phone["port"], "/pair?k=" + KEY, cookie="")
    assert s == 302 and h["Location"] == "/"
    assert f"{c.COOKIE}={KEY}" in h["Set-Cookie"] and "HttpOnly" in h["Set-Cookie"] and "SameSite=Strict" in h["Set-Cookie"]
    assert call(phone["port"], "/pair?k=nope", cookie="")[0] == 401


def test_wrong_keys_lock_the_address_out(phone):
    for _ in range(10):
        assert call(phone["port"], "/pair?k=guess", cookie="")[0] == 401
    assert call(phone["port"], "/pair?k=guess", cookie="")[0] == 429
    assert call(phone["port"], "/pair?k=" + KEY, cookie="")[0] == 302     # the right key always pairs: the owner cannot be locked out
    assert call(phone["port"], "/pair", cookie="")[0] == 401               # no key at all is not a wrong try
    lock = c.Lockout(tries=2, window=60)
    lock.wrong("a", 100)
    lock.wrong("a", 101)
    assert lock.blocked("a", 102) and not lock.blocked("b", 102) and not lock.blocked("a", 200)


def test_reading(phone):
    p = phone["port"]
    s, h, b = call(p, "/api/home")
    d = json.loads(b)
    assert s == 200 and h["Cache-Control"] == "no-store" and d["live"][0]["handle"] == "demo0.user"
    assert d["recent"][0]["title"] == "Demo is LIVE" and d["state"]["control"] is True
    assert json.loads(call(p, "/api/accounts")[2])["accounts"][0]["avatar"].startswith("/media/avatar/a/")
    acc = json.loads(call(p, f"/api/account/{phone['aid']}")[2])
    assert acc["switches"] == {"enabled": True, "notify.enabled": True, "live.auto_record": False}
    assert call(p, "/api/account/999")[0] == 404 and call(p, "/api/live/1:nope")[0] == 404 and call(p, "/api/nothing")[0] == 404
    meta = json.loads(call(p, "/api/meta")[2])
    assert [k for k, _ in meta["insights"]][0] == "overview" and all(k != "custom" for k, _ in meta["periods"])
    assert json.loads(call(p, "/api/insight/overview?account=%d" % phone["aid"])[2])["view"]["title"]
    assert json.loads(call(p, "/api/search?q=dem")[2])["accounts"][0]["name"] == "Demo"
    assert json.loads(call(p, "/api/lives")[2]) == {"lives": []}


def test_files_come_from_the_database_never_from_a_path(phone):
    p, aid = phone["port"], phone["aid"]
    s, h, b = call(p, f"/media/avatar/a/{aid}")
    assert s == 200 and len(b) == 1024 and h["Content-Type"] == "image/jpeg"
    s, h, b = call(p, f"/media/avatar/a/{aid}", headers={"Range": "bytes=10-19"})
    assert s == 206 and b == bytes(range(10, 20)) and h["Content-Range"] == "bytes 10-19/1024"
    assert call(p, f"/media/avatar/a/{aid}", headers={"Range": "bytes=5000-"})[0] == 416
    for bad in ("/media/post/1/..%2F..%2Fsettings.json", "/media/rec/..%2F..%2Fx/0", "/media/avatar/a/x", "/media/thumb/1/none",
                "/media/file/C:%5CWindows%5Cwin.ini", "/media/avatar/u/..%2F..%2F..%2Fsettings"):
        assert call(p, bad)[0] == 404, bad
    api = phone["api"]
    assert api.media("rec", "../../x", "0") is None and api.media("post", "1", "../../etc/passwd") is None and api.media("nope", "1") is None
    # a file the database names is still refused when it is not a picture or a video
    secret = phone["settings"].data_paths().root / "notes.txt"
    secret.write_text("private")
    phone["db"].update_account(aid, avatar_path=str(secret))
    assert call(p, f"/media/avatar/a/{aid}")[0] == 404


def test_changes_need_the_page_header_and_the_setting(phone):
    p, eng = phone["port"], phone["engine"]
    assert post(p, "pause", hdr=False, on=True)[0] == 403 and eng.paused is False          # another website cannot send this
    s, b = call(p, "/api/do", KEY, "POST", b"action=pause", {"Content-Type": "application/x-www-form-urlencoded", "X-TTHK": "1"})[::2]
    assert s == 403
    assert post(p, "pause", on=True) == (200, {"ok": True}) and eng.paused is True
    assert post(p, "check", account_id=phone["aid"])[1]["ok"] and eng.checked == [phone["aid"]]
    assert post(p, "record", handle="demo0.user")[1]["ok"] and "demo0.user" in eng.recorders
    assert post(p, "record", handle="someone.else")[1]["ok"] is False
    assert post(p, "mark", handle="demo0.user")[1]["ok"] is False
    assert post(p, "format_disk")[1]["ok"] is False
    phone["settings"].set("companion.control", False)
    r = post(p, "pause", on=False)[1]
    assert r["ok"] is False and "switched off" in r["error"] and eng.paused is True


def test_adding_and_switching_an_account(phone):
    p, db, aid = phone["port"], phone["db"], phone["aid"]
    for bad in ("", "a", "has space", "../../x", "<script>", "x" * 40):
        assert post(p, "add", handle=bad)[1]["ok"] is False, bad
    assert post(p, "add", handle="demo0.user")[1]["ok"] is False                           # already there
    r = post(p, "add", handle="https://www.tiktok.com/@New.Demo?lang=en")[1]
    assert r["ok"] and db.account(r["account_id"])["handle"] == "new.demo" and phone["engine"].accounts_changed.n == 1
    assert post(p, "set", account_id=aid, key="enabled", on=False)[1]["ok"] and not db.account(aid)["enabled"]
    assert post(p, "set", account_id=aid, key="live.auto_record", on=True)[1]["ok"]
    assert db.account(aid)["overrides"]["live.auto_record"] is True
    assert post(p, "set", account_id=aid, key="storage.data_root", on=True)[1]["ok"] is False   # only three switches
    assert post(p, "set", account_id=aid, key="avatar_path", on=True)[1]["ok"] is False


def test_forgetting_a_phone_clears_the_cookie(phone):
    s, h, _b = call(phone["port"], "/api/forget", KEY, "POST", b"{}", {"Content-Type": "application/json", "X-TTHK": "1"})
    assert s == 200 and "Max-Age=0" in h["Set-Cookie"]


def test_small_pieces():
    assert c.thin(list(range(1000)), 10)[-1] == 999 and len(c.thin(list(range(1000)), 10)) == 10 and c.thin([1, 2], 10) == [1, 2]
    assert c.plain({"a": (1, {2}), 3: None}) == {"a": [1, [2]], "3": None}
    assert c.pair_url(8787, "a b", "192.168.1.5") == "http://192.168.1.5:8787/pair?k=a%20b"
    assert len(c.new_token()) >= 30 and c.new_token() != c.new_token()
    for key in ("companion.enabled", "companion.control", "companion.port", "companion.token"):
        assert key in FIELDS and 0 < len(HELP[key]) <= 140
    assert FIELDS["companion.enabled"].default is False                                    # off until someone switches it on


def test_the_page_never_puts_tiktok_text_on_screen_as_markup():
    js = (c.WEB / "app.js").read_text(encoding="utf-8")
    assert js.count("innerHTML") == 2                 # the app's own icon and chart drawings only
    assert "eval(" not in js and "document.write" not in js and "http://" not in js.replace("http://www.w3.org", "")


def test_phone_preview_window_and_alert_samples(tmp_path):
    """Trying it on the PC: the browser is asked for a phone-sized window with its own profile, and the alert
    preview shows only the events whose phone switch is on."""
    from tthostkit.ui import phone_preview as pp

    args = pp.phone_window_args(tmp_path / "browser.exe", "http://127.0.0.1:8787/pair?k=abc", tmp_path / "prof")
    assert args[1] == "--app=http://127.0.0.1:8787/pair?k=abc"
    assert f"--window-size={pp.PHONE_W},{pp.PHONE_H}" in args
    assert f"--user-data-dir={tmp_path / 'prof'}" in args

    class S:
        def __init__(self, on):
            self.on = on

        def get(self, key, _ov=None):
            kind, what = key.split(".")[2:4]
            return (kind in self.on) if what == "ntfy" else 5

    got = pp.sample_alerts(S({"live_start", "recording_done"}))
    assert [a["kind"] for a in got] == ["live_start", "recording_done"]
    assert got[0]["title"].endswith("Nova is LIVE") and got[0]["priority"] == 5
    assert pp.sample_alerts(S(set())) == []
    kinds = {k for k, _l in __import__("tthostkit.settings_schema", fromlist=["EVENT_KINDS"]).EVENT_KINDS}
    assert all(k in kinds for k, *_ in pp.SAMPLES)
