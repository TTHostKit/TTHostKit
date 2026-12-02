"""Sharing: the report of a live, alerts to a team's Discord or Telegram, and moving data to another PC."""
import json
import logging
import sqlite3
import threading
import time
import zipfile
from pathlib import Path

import pytest

from tthostkit import hostdata, notifier, report, transfer
from tthostkit.db import SCHEMA_VERSION, Database
from tthostkit.paths import DataPaths
from tthostkit.settings import Settings

EVIL = '<script>alert(1)</script><img src=x onerror=alert(2)>"\'&'
HOOK = "https://discord.com/api/webhooks/123456789012345678/AbCdEfGhIjKlMnOpQrStUvWxYz0123456789_-abcdefgh"
TOKEN = "1234567890:AAEhBP0av28FooBarBazQuxQuuxCorgeGrault1"
CHAT = "-1001234567890"


def U(i, nick=None):
    return {"id": str(7000 + i), "handle": f"v{i}.demo", "nickname": nick or f"Viewer {i}"}


def make(tmp_path: Path, name: str = "pc", lives: int = 4, evil: bool = False):
    """A data folder with one account and some finished lives. Returns (db, dp, settings, account)."""
    hostdata._CACHE.clear()
    root = tmp_path / name / "data"
    dp = DataPaths(root).ensure()
    s = Settings(tmp_path / name / "settings" / "settings.json")
    db = Database(dp.db)
    aid = db.add_account("nova.demo")
    db.update_account(aid, nickname="Nova", user_id="900")
    base = time.time() - 30 * 86400 + hash(name) % 1000
    for i in range(lives):
        start = base + i * 86400
        last = i == lives - 1
        ev = [{"t": "connect", "ts": start, "room_id": str(100 + i), "title": "Demo live"}]
        for m in range(40):
            ev.append({"t": "stats", "ts": start + m * 60, "viewers": 100 + i * 10 + m, "likes": m})
            ev.append({"t": "comment", "ts": start + m * 60 + 5, "user": U(1), "text": EVIL if evil and last else "hello"})
        ev.append({"t": "gift", "ts": start + 300, "user": U(1), "gift": "Rose", "count": 5, "diamonds": 500 + i * 100})
        ev.append({"t": "gift", "ts": start + 600, "user": U(2), "gift": "Hat", "count": 1, "diamonds": 99})
        if last:
            ev.append({"t": "gift", "ts": start + 900, "user": U(3, EVIL if evil else "Maya"),
                       "gift": EVIL if evil else "Galaxy", "count": 1, "diamonds": 1000})
            ev.append({"t": "follow", "ts": start + 950, "user": U(4)})
        ev.sort(key=lambda e: e["ts"])
        f = dp.chatlogs / "nova.demo" / f"live{i}.jsonl"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("\n".join(json.dumps(e) for e in ev) + "\n", encoding="utf-8")
        sid = db.start_session(aid, str(100 + i), EVIL if evil and last else "Demo live", str(f))
        db.update_session(sid, started_ts=start, ended_ts=start + 2400, peak_viewers=150, comments=40, diamonds=600)
    return db, dp, s, db.account(aid)


# -- 1. the report ------------------------------------------------------------------------------------
def test_report_has_every_part(tmp_path):
    db, dp, s, acc = make(tmp_path)
    b = hostdata.grouped(db, acc["id"])[0]
    r = report.build(db, dp, s, b)
    assert set(r) >= {"html", "text", "title"} and r["title"].startswith("Live report · Nova (@nova.demo)")
    t = r["text"]
    for head in ("RECAP", "THANK YOU", "BEST MOMENTS", "WHAT TO REPEAT", "COMPARED WITH YOUR USUAL"):
        assert head in t
    assert "Diamonds: 1,899" in t and "Length: 40 min" in t and "New followers: 1" in t and "Comments: 40" in t
    assert "Peak viewers: 169" in t and "Estimated value: $9." in t and "Take-home" not in t
    assert "1. Maya (@v3.demo): 1,000 diamonds" in t and "Gave for the first time" in t
    assert "Maya sent Galaxy ×1 (1,000 diamonds)" in t
    assert "usual" in t and "Not enough yet" not in t.split("COMPARED")[1]
    h = r["html"]
    assert "<script" not in h.lower() and "http://" not in h and "https://" not in h and "src=" not in h
    assert "Content-Security-Policy" in h and "default-src 'none'" in h and "<style>" in h
    assert "#ffffff" in h and "@media print" in h
    assert "hostkit" not in h.lower() and "hostkit" not in t.lower()   # no "made with" mark


def test_report_take_home_and_not_enough(tmp_path):
    db, dp, s, acc = make(tmp_path, lives=1)
    s.set_many({"money.take_home": True, "money.platform_pct": 50.0, "money.agency_pct": 20.0})
    r = report.build(db, dp, s, hostdata.grouped(db, acc["id"])[0])
    assert "Take-home: $3.20" in r["text"] and "the platform&#x27;s 50% and the agency&#x27;s 20%" in r["html"]   # 1,599 diamonds
    assert "Not enough yet" in r["text"] and "first saved live" in r["html"]
    page = report.save(dp, r)
    assert page.suffix == ".html" and page.with_suffix(".txt").exists() and page.parent.name == "nova.demo"


def test_report_escapes_what_strangers_typed(tmp_path):
    db, dp, s, acc = make(tmp_path, evil=True)
    r = report.build(db, dp, s, hostdata.grouped(db, acc["id"])[0])
    h = r["html"]
    assert "<script" not in h.lower() and "<img" not in h.lower() and "onerror=alert(2)>" not in h
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in h          # the name is there, as text
    body = h.split("</style>", 1)[1]
    import re
    tags = set(re.findall(r"<\s*/?\s*([a-zA-Z0-9]+)", body))
    assert tags <= {"body", "div", "h1", "h2", "h3", "p", "table", "tr", "td", "th", "ul", "li", "span", "html", "head"}
    assert report.esc('a"b<c>') == "a&quot;b&lt;c&gt;"
    assert "<script>alert(1)</script>" in r["text"]              # plain text stays as typed


def test_after_live_saves_the_newest(tmp_path):
    db, dp, s, acc = make(tmp_path)
    page = report.after_live(db, dp, s, acc)
    assert page and Path(page).is_file() and "_live_report_" in Path(page).name


# -- 2. Discord and Telegram ---------------------------------------------------------------------------
def team(tmp_path, post=None, **more):
    s = Settings(tmp_path / "s" / "settings.json")
    s.set_many({"notify.discord_enabled": True, "notify.discord_webhook": HOOK, "notify.telegram_enabled": True,
                "notify.telegram_token": TOKEN, "notify.telegram_chat": CHAT, **more})
    calls = []
    clock = {"t": 1000.0, "slept": []}

    def default(url, payload, proxy):
        calls.append((url, payload, proxy))
        return 204, {}, ""

    def wrapped(url, payload, proxy):
        if post is not None:
            calls.append((url, payload, proxy))
            return post(url, payload, proxy)
        return default(url, payload, proxy)

    def sleep(n):
        clock["slept"].append(n)
        clock["t"] += n
    t = notifier.TeamChannels(s, post=wrapped, clock=lambda: clock["t"], sleep=sleep)
    return t, s, calls, clock


@pytest.mark.parametrize("bad", [
    "http://discord.com/api/webhooks/123456789012345678/" + "a" * 40,            # not https
    "https://discord.com.evil.example/api/webhooks/123456789012345678/" + "a" * 40,
    "https://evil.example/api/webhooks/123456789012345678/" + "a" * 40,
    "https://discord.com@evil.example/api/webhooks/123456789012345678/" + "a" * 40,
    "https://user:pw@discord.com/api/webhooks/123456789012345678/" + "a" * 40,
    "https://discord.com:8443/api/webhooks/123456789012345678/" + "a" * 40,
    "https://discord.com/api/users/@me",
    "https://discord.com/api/webhooks/123456789012345678/" + "a" * 40 + "/../../users",
    "https://discord.com/api/webhooks/123456789012345678/" + "a" * 40 + "?wait=true&x=https://evil.example",
    "https://ptb.discord.com/api/webhooks/123456789012345678/" + "a" * 40,
    "file:///etc/passwd", "", "discord",
])
def test_discord_link_is_checked_strictly(bad):
    with pytest.raises(notifier.ChannelError) as e:
        notifier.discord_request(bad)
    assert "a" * 40 not in str(e.value)      # the reason never repeats the link


def test_good_addresses():
    assert notifier.discord_request(" " + HOOK + "/ ") == HOOK
    assert notifier.discord_request(HOOK.replace("discord.com", "discordapp.com")).startswith("https://discordapp.com/")
    assert notifier.discord_request(HOOK + "?thread_id=123456789012").endswith("?thread_id=123456789012")
    url, chat = notifier.telegram_request(TOKEN, CHAT)
    assert url == f"https://api.telegram.org/bot{TOKEN}/sendMessage" and chat == CHAT
    assert notifier.telegram_request(TOKEN, "@team_channel")[1] == "@team_channel"
    for tok, ch in ((TOKEN + "/../x", CHAT), ("abc", CHAT), (TOKEN, "12 34"), (TOKEN, "https://evil.example"), (TOKEN, "")):
        with pytest.raises(notifier.ChannelError):
            notifier.telegram_request(tok, ch)
    assert notifier.host_allowed("discord", HOOK) and notifier.host_allowed("telegram", url)
    assert not notifier.host_allowed("discord", url) and not notifier.host_allowed("telegram", HOOK)
    assert not notifier.host_allowed("telegram", "https://api.telegram.org.evil.example/bot1/sendMessage")
    assert not notifier.host_allowed("telegram", "http://api.telegram.org/bot1/sendMessage")


def test_messages_are_plain(tmp_path):
    p = notifier.discord_payload("**Nova** went live @everyone", "[click](https://evil.example) `x` <@123> _hi_ ||s||", "https://www.tiktok.com/@nova.demo")
    c = p["content"]
    assert p["allowed_mentions"] == {"parse": []} and p["flags"] & 4
    assert "\\*\\*Nova\\*\\*" in c and "@everyone" not in c and "\\[click\\]\\(https" in c and "\\`x\\`" in c
    assert "\\<@" in c and "\\_hi\\_" in c and "\\|\\|s\\|\\|" in c
    assert c.endswith("<https://www.tiktok.com/@nova.demo>")
    assert "javascript" not in notifier.discord_payload("t", "b", "javascript:alert(1)")["content"]
    assert len(notifier.discord_payload("t" * 5000, "b" * 5000)["content"]) <= 2000
    assert notifier.discord_payload("t", "b", silent=True)["flags"] & 4096
    tp = notifier.telegram_payload(CHAT, "<b>Nova</b> *live*", "_x_ [a](b)", "https://www.tiktok.com/@nova.demo", silent=True)
    assert "parse_mode" not in tp and tp["chat_id"] == CHAT and tp["disable_notification"] is True
    assert tp["text"] == "<b>Nova</b> *live*\n_x_ [a](b)\nhttps://www.tiktok.com/@nova.demo" and len(tp["text"]) <= 4096


def test_deliver_goes_only_to_the_service_and_uses_the_proxy(tmp_path):
    t, s, calls, _c = team(tmp_path, **{"network.proxy": "http://127.0.0.1:8080"})
    t.deliver("discord", "Nova went live", "now")
    t.deliver("telegram", "Nova went live", "now")
    assert [c[0].split("/")[2] for c in calls] == ["discord.com", "api.telegram.org"]
    assert all(c[2] == "http://127.0.0.1:8080" for c in calls)
    s.set("notify.discord_webhook", "https://evil.example/api/webhooks/123456789012345678/" + "a" * 40)
    with pytest.raises(notifier.ChannelError):
        t.deliver("discord", "x", "y")
    assert len(calls) == 2 and t.send("discord", "x", "y") is False      # nothing was sent to the other host


def test_redirect_and_errors_are_refused_without_the_secret(tmp_path):
    t, _s, calls, _c = team(tmp_path, post=lambda u, p, x: (302, {"location": "https://evil.example/"}, ""))
    with pytest.raises(notifier.ChannelError) as e:
        t.deliver("discord", "a", "b")
    assert "somewhere else" in str(e.value) and len(calls) == 1          # not followed

    def boom(url, payload, proxy):
        raise RuntimeError(f"cannot connect to {url}")
    t2, _s2, _calls, _c2 = team(tmp_path, post=boom)
    for ch in ("discord", "telegram"):
        with pytest.raises(notifier.ChannelError) as e:
            t2.deliver(ch, "a", "b")
        assert HOOK.rsplit("/", 1)[1] not in str(e.value) and TOKEN not in str(e.value) and TOKEN.split(":")[1] not in str(e.value)
    t3, _s3, _c3, _k = team(tmp_path, post=lambda u, p, x: (404, {}, '{"message": "Unknown Webhook"}'))
    with pytest.raises(notifier.ChannelError) as e:
        t3.test("discord")
    assert "does not know this webhook" in str(e.value)


def test_429_is_obeyed_and_failures_back_off(tmp_path):
    answers = [(429, {"retry-after": "2"}, ""), (204, {}, "")]
    t, _s, calls, clock = team(tmp_path, post=lambda u, p, x: answers.pop(0))
    assert t.process("discord", clock["t"], "a", "b") == "sent"
    assert clock["slept"] == [2.0] and len(calls) == 2                   # waited exactly what was asked, then once more
    # a long pause: nothing more is sent until it is over, and send() refuses instead of queueing a storm
    t, _s, calls, clock = team(tmp_path, post=lambda u, p, x: (429, {}, '{"parameters": {"retry_after": 600}}'))
    assert t.process("telegram", clock["t"], "a", "b") == "paused" and len(calls) == 1
    assert t.until["telegram"] == clock["t"] + 600
    assert t.process("telegram", clock["t"], "a", "b") == "paused" and len(calls) == 1
    assert t.send("telegram", "a", "b") is False
    assert t.send("discord", "a", "b") is True                           # the other channel is not held up
    clock["t"] += 601
    assert t.process("telegram", clock["t"], "a", "b") == "paused" and len(calls) >= 2
    # plain failures: no retry of the same alert, and after three in a row the channel is left alone
    t, _s, calls, clock = team(tmp_path, post=lambda u, p, x: (500, {}, "oops"))
    for _ in range(3):
        assert t.process("discord", clock["t"], "a", "b") == "failed"
    n = len([c for c in calls if "discord" in c[0]])
    assert n == 3 and t.process("discord", clock["t"], "a", "b") == "paused"
    assert len([c for c in calls if "discord" in c[0]]) == 3
    assert t.process("discord", clock["t"] - 10_000, "a", "b") == "old"


def test_a_broken_channel_never_blocks_the_other(tmp_path):
    gate, got = threading.Event(), threading.Event()

    def post(url, payload, proxy):
        if "discord" in url:
            gate.wait(5)
            raise RuntimeError("down")
        got.set()
        return 200, {}, "{}"
    s = Settings(tmp_path / "s" / "settings.json")
    s.set_many({"notify.discord_webhook": HOOK, "notify.telegram_token": TOKEN, "notify.telegram_chat": CHAT})
    t = notifier.TeamChannels(s, post=post)
    t0 = time.time()
    assert t.send("discord", "a", "b") and t.send("telegram", "a", "b")
    assert time.time() - t0 < 1                                          # send() only queues
    assert got.wait(5)                                                   # Telegram went out while Discord hung
    gate.set()


def test_plan_has_the_two_channels(tmp_path):
    s = Settings(tmp_path / "settings.json")
    p = notifier.plan(s, "live_start")
    assert p.discord is False and p.telegram is False                    # off until switched on
    s.set_many({"notify.discord_enabled": True, "notify.telegram_enabled": True})
    p = notifier.plan(s, "live_start")
    assert p.discord and p.telegram
    assert not notifier.plan(s, "download_done").discord                 # per-event switch, off by default for this one
    s.set("notify.ev.live_start.telegram", False)
    p = notifier.plan(s, "live_start")
    assert p.discord and not p.telegram
    s.set("notify.dnd", True)
    assert not notifier.plan(s, "live_start").discord


def test_secrets_never_reach_the_log(tmp_path):
    s = Settings(tmp_path / "settings.json")
    s.set_many({"notify.discord_webhook": HOOK, "notify.telegram_token": TOKEN, "companion.token": "pairing-key-abcdef123456"})
    f = tmp_path / "app.log"
    lg = logging.getLogger("tthostkit.masktest")
    h = logging.FileHandler(f, encoding="utf-8")
    logging.getLogger("tthostkit").addHandler(h)
    lg.setLevel(logging.DEBUG)
    try:
        assert notifier.install_log_mask(s) >= 1
        notifier.install_log_mask(s)                                      # twice is harmless
        assert sum(isinstance(x, notifier.LogMask) for x in h.filters) == 1
        lg.warning("posting to %s failed", HOOK)
        lg.warning("telegram https://api.telegram.org/bot%s/sendMessage said no", TOKEN)
        lg.warning("another hook https://discordapp.com/api/webhooks/999999999999/zzzzzzzzzzzzzzzzzzzzzzzzzzzzzz and bare %s", TOKEN)
        lg.warning("the pairing key is pairing-key-abcdef123456")
        try:
            raise RuntimeError(f"POST {HOOK} and bot{TOKEN} failed")
        except RuntimeError:
            lg.exception("crash")
        lg.info("an ordinary line with 12:30 in it")
    finally:
        logging.getLogger("tthostkit").removeHandler(h)
        h.close()
    text = f.read_text(encoding="utf-8")
    for secret in (HOOK, HOOK.rsplit("/", 1)[1], TOKEN, TOKEN.split(":")[1], "zzzzzzzzzz", "pairing-key-abcdef123456"):
        assert secret not in text
    assert "crash" in text and "RuntimeError" in text and notifier.MASKED in text and "an ordinary line with 12:30 in it" in text
    assert notifier.mask(f"x {HOOK} y") == f"x https://discord.com/api/webhooks/{notifier.MASKED} y"


def test_the_ntfy_topic_never_reaches_the_log_or_an_error(tmp_path, monkeypatch, caplog):
    import httpx
    s = Settings(tmp_path / "settings.json")
    made = s.get("notify.ntfy_topic")                                     # the one the app makes: long and random
    assert made.startswith("tthostkit-") and len(made) >= notifier.TOPIC_MASK_MIN

    class Answer:
        status_code, text = 400, ""

    class Client:
        fail = None

        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def post(self, url, json=None, headers=None):
            if Client.fail:
                raise httpx.ConnectError(Client.fail.format(topic=json["topic"], auth=(headers or {}).get("Authorization", "")))
            Answer.text = '{"error": "no such topic ' + json["topic"] + '"}'
            return Answer()
    monkeypatch.setattr(httpx, "Client", Client)
    n = notifier.Notifier(s, tmp_path / "icon.png", lambda arg: None)
    for topic in (made, "alerts", "ab1"):                                # also a short everyday word a person chose
        s.set_many({"notify.ntfy_topic": topic, "notify.ntfy_token": "tk_ntfysecret123", "notify.ntfy_server": "https://maya:pw123456@ntfy.invalid"})
        for fail in (None, "could not send {topic} with {auth} to https://maya:pw123456@ntfy.invalid/{topic}"):
            Client.fail = fail
            with pytest.raises(RuntimeError) as e:                        # what the "Send test to phone" button shows
                n.ntfy("Title", "Body")
            caplog.clear()
            with caplog.at_level(logging.WARNING, logger="tthostkit"):
                n._ntfy_safe("Title", "Body")                             # what an alert that fails writes to the log
            for text in (str(e.value), caplog.text):
                assert topic not in text
                assert "tk_ntfysecret123" not in text and "pw123456" not in text and notifier.MASKED in text
            assert e.value.__cause__ is None and (e.value.__context__ is None or e.value.__suppress_context__)
    # and wherever else a line names the app's own topic, the log's mask hides it; an everyday word is not blanked
    s.set_many({"notify.ntfy_topic": made})
    assert made in notifier.secret_values(s) and notifier.mask(f"subscribe to {made}", notifier.secret_values(s)) == f"subscribe to {notifier.MASKED}"
    s.set_many({"notify.ntfy_topic": "alerts"})
    assert notifier.mask("Discord alerts are piling up", notifier.secret_values(s)) == "Discord alerts are piling up"


def test_the_new_settings_exist_with_short_help():
    from tthostkit.settings_schema import EVENT_KINDS, FIELDS
    for k in ("notify.discord_enabled", "notify.discord_webhook", "notify.telegram_enabled", "notify.telegram_token", "notify.telegram_chat"):
        assert FIELDS[k].group == "Channels" and 0 < len(FIELDS[k].help) <= 140
    assert FIELDS["notify.discord_webhook"].type == "secret" and FIELDS["notify.telegram_token"].type == "secret"
    assert FIELDS["notify.discord_enabled"].default is False and FIELDS["notify.telegram_enabled"].default is False
    for kind, _l in EVENT_KINDS:
        assert f"notify.ev.{kind}.discord" in FIELDS and f"notify.ev.{kind}.telegram" in FIELDS


# -- 3. moving data to another PC ----------------------------------------------------------------------
def old_pc(tmp_path):
    db, dp, s, acc = make(tmp_path, "old")
    s.set_many({"notify.discord_webhook": HOOK, "notify.telegram_token": TOKEN, "notify.telegram_chat": CHAT,
                "notify.ntfy_token": "tk_ntfysecret123", "companion.token": "pairing-key-abcdef123456", "companion.enabled": True,
                "network.proxy": "http://user:pw@127.0.0.1:8080", "live.ffmpeg_path": "C:/tools/ffmpeg.exe",
                "insights.currency": "£", "monitor.live_interval": 90})
    (dp.recordings / "nova.demo").mkdir(parents=True)
    (dp.recordings / "nova.demo" / "live0.mp4").write_bytes(b"\x00\x01video" * 5000)
    (dp.downloads / "nova.demo").mkdir(parents=True)
    (dp.downloads / "nova.demo" / "post1.mp4").write_bytes(b"post" * 100)
    (dp.avatars / "nova.jpg").write_bytes(b"jpg")
    db.update_account(acc["id"], avatar_path=str(dp.avatars / "nova.jpg"))
    db.x("UPDATE live_sessions SET recording_path=? WHERE id=1", (str(dp.recordings / "nova.demo" / "live0.mp4"),))
    db.add_event("postlive", "After the live", "x", acc["id"], "nova.demo", "", {"file": str(dp.exports / "nova.demo" / "a.txt")})
    return db, dp, s, acc


def test_export_manifest_and_secrets(tmp_path):
    db, dp, s, _acc = old_pc(tmp_path)
    out = tmp_path / "bundle.zip"
    seen = []
    man = transfer.export_bundle(dp, s, out, {"chatlogs": True}, lambda d, t, w: seen.append((d, t)), None, db=db)
    assert out.is_file() and not Path(str(out) + ".part").exists() and not list(tmp_path.glob(".bundle-db-*"))
    assert seen and seen[-1][0] == seen[-1][1]
    assert man["app_version"] and man["schema_version"] == SCHEMA_VERSION and man["format"] == transfer.FORMAT
    assert man["counts"]["accounts"] == 1 and man["counts"]["lives"] == 4 and man["parts"]["chatlogs"]["files"] == 4
    assert man["includes"] == {"database": True, "settings": True, "alert_keys": False, "chatlogs": True, "downloads": False,
                               "recordings": False}
    with zipfile.ZipFile(out) as zf:
        names = set(zf.namelist())
        assert transfer.DB_NAME in names and "settings.json" in names and "manifest.json" in names and "avatars/nova.jpg" in names
        assert not any(n.startswith(("recordings/", "downloads/")) for n in names)
        import hashlib
        for row in man["files"]:
            data = zf.read(row["name"])
            assert len(data) == row["size"] and hashlib.sha256(data).hexdigest() == row["sha256"]
        st = json.loads(zf.read("settings.json"))
        raw = b"".join(zf.read(n) for n in names if not n.startswith("database/"))
    assert st["insights.currency"] == "£" and st["monitor.live_interval"] == 90
    for k in ("notify.discord_webhook", "notify.telegram_token", "notify.telegram_chat", "notify.ntfy_token", "notify.ntfy_topic",
              "companion.token", "companion.enabled", "network.proxy", "live.ffmpeg_path", "storage.data_root"):
        assert k not in st
    for secret in (HOOK.encode(), TOKEN.encode(), b"tk_ntfysecret123", b"pairing-key-abcdef123456", b"user:pw@"):
        assert secret not in raw
    # with "include my alert keys": the keys go in, the phone pairing still never does
    man2 = transfer.export_bundle(dp, s, tmp_path / "keys.zip", {"alert_keys": True, "recordings": True, "downloads": True}, None, None, db=db)
    with zipfile.ZipFile(tmp_path / "keys.zip") as zf:
        st2 = json.loads(zf.read("settings.json"))
        assert "recordings/nova.demo/live0.mp4" in zf.namelist() and "downloads/nova.demo/post1.mp4" in zf.namelist()
        assert zf.getinfo("recordings/nova.demo/live0.mp4").compress_type == zipfile.ZIP_STORED
    assert st2["notify.discord_webhook"] == HOOK and st2["notify.telegram_token"] == TOKEN and man2["includes"]["alert_keys"]
    assert not any(k.startswith("companion.") for k in st2) and "network.proxy" not in st2


def test_export_cancel_and_space(tmp_path, monkeypatch):
    db, dp, s, _acc = old_pc(tmp_path)
    out = tmp_path / "c.zip"
    stop = threading.Event()
    with pytest.raises(transfer.Cancelled):
        transfer.export_bundle(dp, s, out, {"chatlogs": True, "recordings": True}, lambda d, t, w: stop.set(), stop, db=db)
    assert not out.exists() and not Path(str(out) + ".part").exists() and not list(tmp_path.glob(".c-db-*"))
    monkeypatch.setattr(transfer, "free_space", lambda folder: 1000)
    with pytest.raises(transfer.TransferError) as e:
        transfer.export_bundle(dp, s, out, {}, None, None, db=db)
    assert "Not enough free space" in str(e.value) and not out.exists()
    sz = transfer.sizes(dp)
    assert sz["database"] > 0 and sz["chatlogs"][0] == 4 and sz["recordings"] == (1, 35000)


def test_import_replaces_after_a_backup_and_rebases_paths(tmp_path):
    db, dp, s, _acc = old_pc(tmp_path)
    out = tmp_path / "bundle.zip"
    transfer.export_bundle(dp, s, out, {"chatlogs": True, "recordings": True, "alert_keys": False}, None, None, db=db)
    db.close()
    # the other PC: its own account, its own settings and pairing
    hostdata._CACHE.clear()
    dp2 = DataPaths(tmp_path / "new" / "data").ensure()
    s2 = Settings(tmp_path / "new" / "settings" / "settings.json")
    s2.set_many({"companion.token": "new-pc-pairing-key-000000", "notify.discord_webhook": HOOK.replace("AbCd", "ZZZZ"),
                 "network.proxy": "socks5://127.0.0.1:1080", "storage.data_root": str(dp2.root)})
    db2 = Database(dp2.db)
    db2.add_account("kiran.demo")
    (dp2.chatlogs / "nova.demo").mkdir(parents=True)
    (dp2.chatlogs / "nova.demo" / "live0.jsonl").write_text("mine\n", encoding="utf-8")    # same name, different content
    man = transfer.inspect_bundle(out)
    assert man["counts"]["lives"] == 4 and transfer.counts_of(dp2.db)["accounts"] == 1
    res = transfer.import_bundle(out, dp2, s2, None, None, db=db2)
    assert res["pending"] is True and res["added"] == 5 and res["differs"] == 1 and res["already"] == 0
    assert (dp2.chatlogs / "nova.demo" / "live0.jsonl").read_text(encoding="utf-8") == "mine\n"        # never overwritten
    assert (dp2.recordings / "nova.demo" / "live0.mp4").stat().st_size == 35000
    assert Path(res["backup"]).is_file() and transfer.counts_of(res["backup"], still=True)["accounts"] == 1
    # with the app "running" nothing is replaced yet
    assert [a["handle"] for a in db2.accounts()] == ["kiran.demo"] and transfer.pending(dp2)["bundle"] == "bundle.zip"
    assert s2.get("insights.currency") == "$"
    db2.close()
    done = transfer.apply_at_start(s2)                                    # what app.main does before opening the database
    assert done["ok"] and Path(done["kept"]).is_file() and transfer.counts_of(done["kept"], still=True)["accounts"] == 1
    assert transfer.pending(dp2) is None and transfer.last_result(dp2)["ok"] and transfer.apply_at_start(s2) is None
    db3 = Database(dp2.db)
    assert [a["handle"] for a in db3.accounts()] == ["nova.demo"] and db3.check() == "ok"
    acc = db3.accounts()[0]
    assert Path(acc["avatar_path"]) == dp2.avatars / "nova.jpg" and Path(acc["avatar_path"]).is_file()
    rows = db3.q("SELECT recording_path, chatlog_path FROM live_sessions ORDER BY id")
    assert Path(rows[0]["recording_path"]) == dp2.recordings / "nova.demo" / "live0.mp4"
    assert all(Path(r["chatlog_path"]).parent == dp2.chatlogs / "nova.demo" and Path(r["chatlog_path"]).is_file() for r in rows)
    ev = json.loads(db3.one("SELECT data FROM events WHERE kind='postlive'")["data"])
    assert Path(ev["file"]) == dp2.exports / "nova.demo" / "a.txt"
    assert len(hostdata.grouped(db3, acc["id"])) == 4
    db3.close()
    # settings: the travelling ones came over; this PC's pairing, proxy and its own alert keys stayed
    assert s2.get("insights.currency") == "£" and s2.get("monitor.live_interval") == 90
    assert s2.get("companion.token") == "new-pc-pairing-key-000000" and s2.get("network.proxy") == "socks5://127.0.0.1:1080"
    assert s2.get("notify.discord_webhook") == HOOK.replace("AbCd", "ZZZZ") and s2.get("notify.telegram_token") == ""
    assert s2.get("storage.data_root") == str(dp2.root)


def test_an_import_keeps_this_pcs_pairing_key_and_its_list_of_helpers(tmp_path):
    import sqlite3
    from tthostkit import team
    db, dp, s, _acc = old_pc(tmp_path)
    _maya, old_key = team.Team(db).add("Maya", "full")                    # a helper paired with the OLD PC
    out = tmp_path / "bundle.zip"
    transfer.export_bundle(dp, s, out, {}, None, None, db=db)
    assert team.Team(db).verify(old_key)["name"] == "Maya"                # exporting changed nothing on the old PC
    db.close()
    with zipfile.ZipFile(out) as zf:                                      # and her key's hash does not travel
        (tmp_path / "in-bundle.sqlite3").write_bytes(zf.read(transfer.DB_NAME))
    c = sqlite3.connect(str(tmp_path / "in-bundle.sqlite3"))
    assert c.execute("SELECT COUNT(*) FROM companion_people").fetchone()[0] == 0
    c.close()
    # a bundle from a version that still carried the list: put Maya back into the file's database
    c = sqlite3.connect(str(tmp_path / "in-bundle.sqlite3"))
    c.execute("INSERT INTO companion_people(id, name, access, salt, key_hash, created) VALUES(1, 'Maya', 'full', 'aa', 'bb', 1.0)")
    c.commit()
    c.close()
    carried = (tmp_path / "in-bundle.sqlite3").read_bytes()

    def with_list(files, man):
        import hashlib
        files[transfer.DB_NAME] = carried
        for row in man["files"]:
            if row["name"] == transfer.DB_NAME:
                row.update(size=len(carried), sha256=hashlib.sha256(carried).hexdigest())
        return man
    old_style = rezip(out, tmp_path / "old-style.zip", with_list)
    # the new PC: its own pairing key, and two helpers of its own
    hostdata._CACHE.clear()
    dp2 = DataPaths(tmp_path / "new" / "data").ensure()
    s2 = Settings(tmp_path / "new" / "settings" / "settings.json")
    s2.set_many({"companion.token": "new-pc-pairing-key-000000", "companion.enabled": True, "storage.data_root": str(dp2.root)})
    db2 = Database(dp2.db)
    crew = team.Team(db2)
    _leo, leo_key = crew.add("Leo", "view")
    _zoe, zoe_key = crew.add("Zoe", "full")
    before = db2.q("SELECT * FROM companion_people ORDER BY id")
    before = [dict(r) for r in before]
    transfer.import_bundle(old_style, dp2, s2, None, None, db=db2)
    db2.close()
    assert transfer.apply_at_start(s2)["ok"]
    db3 = Database(dp2.db)
    assert [a["handle"] for a in db3.accounts()] == ["nova.demo"]         # the data is the file's …
    assert [dict(r) for r in db3.q("SELECT * FROM companion_people ORDER BY id")] == before   # … the helpers are this PC's
    crew = team.Team(db3)
    assert crew.verify(leo_key)["access"] == "view" and crew.verify(zoe_key)["name"] == "Zoe"
    assert crew.verify(old_key) is None and [p["name"] for p in crew.people()] == ["Leo", "Zoe"]
    assert s2.get("companion.token") == "new-pc-pairing-key-000000" and s2.get("companion.enabled") is True
    db3.close()
    # a PC with no helpers gets none from the file either
    dp4 = DataPaths(tmp_path / "bare" / "data").ensure()
    s4 = Settings(tmp_path / "bare" / "settings.json")
    assert transfer.import_bundle(old_style, dp4, s4, None, None, apply_now=True)["applied"]
    db4 = Database(dp4.db)
    assert team.Team(db4).people() == [] and team.Team(db4).verify(old_key) is None
    db4.close()


def test_import_at_once_into_an_empty_pc_and_cancel_pending(tmp_path):
    db, dp, s, _acc = old_pc(tmp_path)
    out = tmp_path / "bundle.zip"
    transfer.export_bundle(dp, s, out, {"alert_keys": True}, None, None, db=db)
    dp2 = DataPaths(tmp_path / "new" / "data").ensure()
    s2 = Settings(tmp_path / "new" / "settings.json")
    res = transfer.import_bundle(out, dp2, s2, None, None, apply_now=True)
    assert res["applied"] and res["backup"] == "" and transfer.counts_of(dp2.db)["lives"] == 4
    assert s2.get("notify.discord_webhook") == HOOK and s2.get("companion.token") == ""
    res = transfer.import_bundle(out, dp2, s2, None, None)
    assert transfer.pending(dp2) and transfer.cancel_pending(dp2) and transfer.pending(dp2) is None
    assert not (transfer.import_dir(dp2) / "staged.sqlite3").exists() and transfer.apply_pending(dp2, s2) is None


def rezip(src: Path, dest: Path, change) -> Path:
    """A copy of a bundle with its contents altered by change(files: dict name -> bytes, manifest) -> manifest."""
    with zipfile.ZipFile(src) as zf:
        files = {n: zf.read(n) for n in zf.namelist() if n != "manifest.json"}
        man = json.loads(zf.read("manifest.json"))
    man = change(files, man)
    with zipfile.ZipFile(dest, "w") as zf:
        for n, data in files.items():
            zf.writestr(n, data)
        if man is not None:
            zf.writestr("manifest.json", json.dumps(man))
    return dest


def test_import_refuses_what_it_should(tmp_path):
    import hashlib
    db, dp, s, _acc = old_pc(tmp_path)
    out = tmp_path / "bundle.zip"
    transfer.export_bundle(dp, s, out, {"chatlogs": True}, None, None, db=db)
    dp2 = DataPaths(tmp_path / "new" / "data").ensure()
    s2 = Settings(tmp_path / "new" / "settings.json")
    db2 = Database(dp2.db)
    db2.add_account("kiran.demo")

    def refused(bundle, words):
        with pytest.raises(transfer.TransferError) as e:
            transfer.import_bundle(bundle, dp2, s2, None, None, db=db2)
        assert words in str(e.value), str(e.value)
        assert transfer.pending(dp2) is None and [a["handle"] for a in db2.accounts()] == ["kiran.demo"]

    def newer(files, man):
        man["schema_version"] = SCHEMA_VERSION + 1
        return man
    refused(rezip(out, tmp_path / "newer.zip", newer), "newer")

    def newer_inside(files, man):        # the manifest lies; the database itself says it is newer
        p = tmp_path / "x.sqlite3"
        p.write_bytes(files[transfer.DB_NAME])
        c = sqlite3.connect(p)
        c.execute("UPDATE meta SET value=? WHERE key='schema_version'", (str(SCHEMA_VERSION + 5),))
        c.commit()
        c.close()
        files[transfer.DB_NAME] = p.read_bytes()
        row = next(r for r in man["files"] if r["name"] == transfer.DB_NAME)
        row["size"], row["sha256"] = len(files[transfer.DB_NAME]), hashlib.sha256(files[transfer.DB_NAME]).hexdigest()
        return man
    refused(rezip(out, tmp_path / "newer2.zip", newer_inside), "newer than this app reads")

    def add(name):
        def change(files, man):
            files[name] = b"x"
            man["files"].append({"name": name, "size": 1, "sha256": hashlib.sha256(b"x").hexdigest()})
            return man
        return change
    for i, bad in enumerate(("../evil.txt", "chatlogs/../../evil.txt", "/abs/evil.txt", "C:/evil.txt", "chatlogs\\..\\evil.txt",
                             "chatlogs/a/./b.txt", "elsewhere/evil.txt", "chatlogs/CON.txt", "chatlogs/x:stream", "database/other.sqlite3",
                             "chatlogs/trailing./x.txt")):
        refused(rezip(out, tmp_path / f"bad{i}.zip", add(bad)), "not allowed")
        assert not transfer.safe_name(bad)
    assert transfer.safe_name("chatlogs/nova.demo/2026-11-30_09-42-00.jsonl") and transfer.safe_name("recordings/a b/c (1).mp4")
    assert not (tmp_path / "evil.txt").exists() and not (tmp_path / "new" / "evil.txt").exists()

    def unlisted(files, man):
        files["chatlogs/extra.jsonl"] = b"x"
        return man
    refused(rezip(out, tmp_path / "unlisted.zip", unlisted), "does not name")

    def missing(files, man):
        del files[next(n for n in files if n.startswith("chatlogs/"))]
        return man
    refused(rezip(out, tmp_path / "missing.zip", missing), "incomplete")

    def corrupt(files, man):
        n = next(n for n in sorted(files) if n.startswith("chatlogs/"))
        files[n] = files[n][:-5] + b"XXXXX"
        return man
    refused(rezip(out, tmp_path / "corrupt.zip", corrupt), "checksum")
    assert not list(dp2.chatlogs.rglob("*.importing"))

    def bad_db(files, man):
        files[transfer.DB_NAME] = b"not a database" * 100
        row = next(r for r in man["files"] if r["name"] == transfer.DB_NAME)
        row["size"], row["sha256"] = len(files[transfer.DB_NAME]), hashlib.sha256(files[transfer.DB_NAME]).hexdigest()
        return man
    refused(rezip(out, tmp_path / "baddb.zip", bad_db), "damaged")
    refused(rezip(out, tmp_path / "noman.zip", lambda files, man: None), "no list of contents")
    (tmp_path / "junk.zip").write_bytes(b"hello")
    refused(tmp_path / "junk.zip", "damaged")

    def link(files, man):
        return man
    lk = rezip(out, tmp_path / "link.zip", link)
    with zipfile.ZipFile(lk, "a") as zf:
        info = zipfile.ZipInfo("chatlogs/link")
        info.external_attr = (0o120777 << 16)
        zf.writestr(info, "/etc/passwd")
    refused(lk, "not allowed")
    db2.close()


def test_import_never_takes_dangerous_settings_from_a_file(tmp_path):
    db, dp, s, _acc = old_pc(tmp_path)
    out = tmp_path / "bundle.zip"
    transfer.export_bundle(dp, s, out, {}, None, None, db=db)

    def poison(files, man):
        import hashlib
        files["settings.json"] = json.dumps({"live.ffmpeg_path": "C:/evil.exe", "storage.data_root": "C:/elsewhere", "companion.token": "x" * 30,
                                             "companion.enabled": True, "network.proxy": "http://evil.example:1", "not.a.setting": 1,
                                             "insights.currency": "€"}).encode()
        row = next(r for r in man["files"] if r["name"] == "settings.json")
        row["size"], row["sha256"] = len(files["settings.json"]), hashlib.sha256(files["settings.json"]).hexdigest()
        return man
    bad = rezip(out, tmp_path / "poison.zip", poison)
    dp2 = DataPaths(tmp_path / "new" / "data").ensure()
    s2 = Settings(tmp_path / "new" / "settings.json")
    transfer.import_bundle(bad, dp2, s2, None, None, apply_now=True)
    assert s2.get("insights.currency") == "€"
    assert s2.get("live.ffmpeg_path") == "" and s2.get("storage.data_root") == "" and s2.get("companion.token") == ""
    assert s2.get("companion.enabled") is False and s2.get("network.proxy") == "" and "not.a.setting" not in s2.as_dict()


def test_a_failed_apply_keeps_the_old_database(tmp_path):
    db, dp, s, _acc = old_pc(tmp_path)
    out = tmp_path / "bundle.zip"
    transfer.export_bundle(dp, s, out, {}, None, None, db=db)
    dp2 = DataPaths(tmp_path / "new" / "data").ensure()
    s2 = Settings(tmp_path / "new" / "settings.json")
    db2 = Database(dp2.db)
    db2.add_account("kiran.demo")
    transfer.import_bundle(out, dp2, s2, None, None, db=db2)
    db2.close()
    (transfer.import_dir(dp2) / "staged.sqlite3").write_bytes(b"garbage" * 50)     # damaged between import and restart
    res = transfer.apply_pending(dp2, s2)
    assert res["ok"] is False and "nothing was replaced" in res["error"]
    assert transfer.counts_of(dp2.db)["accounts"] == 1 and transfer.pending(dp2) is None
    assert transfer.last_result(dp2)["ok"] is False
    db3 = Database(dp2.db)
    assert [a["handle"] for a in db3.accounts()] == ["kiran.demo"]
    db3.close()


def test_rebase_between_systems(tmp_path):
    pairs = [("C:\\Users\\maya\\AppData\\Local\\TTHostKit\\Data\\Recordings", Path("/new/rec")),
             ("C:\\Users\\maya\\AppData\\Local\\TTHostKit\\Data", Path("/new/data"))]
    assert Path(transfer.rebase("C:\\Users\\maya\\AppData\\Local\\TTHostKit\\Data\\Recordings\\nova\\a.mp4", pairs)) == Path("/new/rec/nova/a.mp4")
    assert Path(transfer.rebase("c:/users/maya/appdata/local/tthostkit/data/Cache/avatars/x.jpg", pairs)) == Path("/new/data/Cache/avatars/x.jpg")
    assert transfer.rebase("D:\\other\\a.mp4", pairs) == "D:\\other\\a.mp4" and transfer.rebase("", pairs) == "" and transfer.rebase(None, pairs) is None
    assert transfer.rebase("C:\\Users\\maya\\AppData\\Local\\TTHostKit\\DataOther\\x", pairs) == "C:\\Users\\maya\\AppData\\Local\\TTHostKit\\DataOther\\x"
