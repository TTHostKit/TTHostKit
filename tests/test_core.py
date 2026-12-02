"""Unit tests for the non-network core: run with  .venv\\Scripts\\python -X utf8 -m pytest tests"""
from __future__ import annotations

import datetime as dt
import json
import random
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from tthostkit import logic
from tthostkit.db import Database, normalize_handle
from tthostkit.live import find_users, pick_stream, user_info
from tthostkit.notifier import in_quiet_hours, plan, sound_for
from tthostkit.settings import Settings, clean_overrides
from tthostkit.settings_schema import FIELDS, PER_ACCOUNT_KEYS, SCHEMA, coerce, defaults
from tthostkit.tiktok import NotFound, Profile, avatar_key, normalize_entry, parse_profile_html, tiktok_id_ts


# -- schema / settings ---------------------------------------------------------------
def test_schema_keys_unique_and_typed():
    keys = [f.key for s in SCHEMA for f in s.fields]
    assert len(keys) == len(set(keys))
    for f in FIELDS.values():
        assert f.type in {"bool", "int", "float", "str", "secret", "choice", "time", "path", "file", "list"}
        assert coerce(f.key, f.default) == f.default, f.key
        if f.type == "choice":
            assert f.default in [c[0] for c in f.choices]


def test_coerce_clamps_and_falls_back():
    assert coerce("monitor.live_interval", 1) == FIELDS["monitor.live_interval"].min
    assert coerce("monitor.live_interval", "abc") == FIELDS["monitor.live_interval"].default
    assert coerce("general.theme", "purple") == "dark"
    assert coerce("notify.quiet_start", "7:5") == "07:05"
    assert coerce("notify.quiet_start", "25:00") == FIELDS["notify.quiet_start"].default
    assert coerce("live.auto_record", "yes") is True


def test_settings_roundtrip_and_overrides(tmp_path):
    f = tmp_path / "s.json"
    s = Settings(f)
    assert s.get("notify.ntfy_topic").startswith("tthostkit-")
    topic = s.get("notify.ntfy_topic")
    seen = []
    s.on_change(seen.append)
    assert s.set("monitor.live_interval", 300)
    assert not s.set("monitor.live_interval", 300)
    s2 = Settings(f)
    assert s2.get("monitor.live_interval") == 300
    assert s2.get("notify.ntfy_topic") == topic
    assert seen == [{"monitor.live_interval"}]
    ov = {"monitor.live_interval": 45, "general.theme": "light"}
    assert s2.get("monitor.live_interval", ov) == 45
    assert s2.get("general.theme", ov) == "dark"  # not per-account
    assert clean_overrides(ov) == {"monitor.live_interval": 45}


def test_corrupt_settings_recovers(tmp_path):
    f = tmp_path / "s.json"
    f.write_text("{not json", encoding="utf-8")
    s = Settings(f)
    assert s.get("general.theme") == "dark"
    assert json.loads(f.read_text(encoding="utf-8"))["general.theme"] == "dark"


def test_per_account_keys_cover_intervals():
    for k in ("monitor.live_interval", "monitor.posts_interval", "live.auto_record", "posts.auto_download"):
        assert k in PER_ACCOUNT_KEYS


# -- pacing ----------------------------------------------------------------------------
def test_next_delay_jitter_bounds():
    rng = random.Random(1)
    for _ in range(200):
        d = logic.next_delay(100, 20, 0, 60, 3600, rng)
        assert 80 <= d <= 120


def test_next_delay_backoff_grows_and_caps():
    rng = random.Random(2)
    d1 = logic.next_delay(30, 0, 1, 60, 3600, rng)
    d3 = logic.next_delay(30, 0, 3, 60, 3600, rng)
    d20 = logic.next_delay(30, 0, 20, 60, 3600, rng)
    assert d1 == 60 and d3 == 240 and d20 == 3600
    assert logic.next_delay(600, 0, 1, 60, 3600, rng) == 600  # never faster than the healthy interval


# -- change detection --------------------------------------------------------------------
def prof(**kw):
    base = dict(handle="x", user_id="1", nickname="A", signature="bio", avatar_url="https://p/tos/abc~tplv.jpg?s=1",
                followers=990)
    base.update(kw)
    return Profile(**base)


def test_profile_first_fetch_is_silent():
    assert logic.profile_changes({}, prof(), 1000) == []


def test_profile_changes_detected():
    old = {"user_id": "1", "nickname": "A", "signature": "bio", "avatar_key": avatar_key("https://p/tos/abc~x.jpg?a=2"),
           "followers": 990}
    ev = logic.profile_changes(old, prof(nickname="B", signature="new", avatar_url="https://p/tos/zzz~x.jpg",
                                         followers=1005), 1000)
    kinds = [e["kind"] for e in ev]
    assert kinds == ["profile_nickname", "profile_bio", "profile_avatar", "followers_milestone"]


def test_avatar_key_ignores_signature_and_size():
    a = avatar_key("https://p16.cdn/tos-alisg-avt-0068/7f1e~tplv-tiktokx-cropcenter:1080:1080.jpeg?x-expires=1&sig=a")
    b = avatar_key("https://p77.cdn/tos-alisg-avt-0068/7f1e~tplv-tiktokx-cropcenter:720:720.jpeg?x-expires=2&sig=b")
    assert a == b == "tos-alisg-avt-0068/7f1e"


def test_new_posts_baseline():
    listed = [{"id": "1"}, {"id": "2"}]
    fresh, base = logic.new_posts(set(), listed, baselined=False)
    assert base and len(fresh) == 2
    fresh, base = logic.new_posts({"1", "2"}, listed + [{"id": "3"}], baselined=True)
    assert not base and [p["id"] for p in fresh] == ["3"]


# -- parsing --------------------------------------------------------------------------------
def page(user: dict, stats: dict, status: int = 0) -> str:
    data = {"__DEFAULT_SCOPE__": {"webapp.user-detail": {"statusCode": status,
                                                         "userInfo": {"user": user, "stats": stats}}}}
    return f'<html><script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">{json.dumps(data)}</script></html>'


def test_parse_profile_html():
    p = parse_profile_html(page({"id": "6700000000000000001", "uniqueId": "demo.user", "nickname": "N", "signature": "S",
                                 "avatarLarger": "https://a/b/c~d.jpg", "roomId": "77", "privateAccount": False},
                                {"followerCount": 2486, "followingCount": 21, "heart": 10700, "videoCount": 3}), "demo.user")
    assert p.user_id == "6700000000000000001" and p.followers == 2486 and p.hearts == 10700 and p.room_id == "77"


def test_parse_profile_not_found():
    with pytest.raises(NotFound):
        parse_profile_html(page({}, {}, 10221), "nobody")


def test_entry_normalisation_and_id_time():
    e = normalize_entry({"id": "7691057311380475154", "url": "https://www.tiktok.com/@z/photo/7691057311380475154",
                         "thumbnails": [{"url": "a"}, {"url": "b"}]}, "z")
    assert e["kind"] == "photo" and e["thumb_url"] == "b"
    ts = tiktok_id_ts("7691057311380475154")
    assert 1.7e9 < ts < 1.9e9


def test_handles():
    assert normalize_handle(" @Demo.User ") == "demo.user"
    assert normalize_handle("https://www.tiktok.com/@demo.user/video/1?lang=en") == "demo.user"
    assert logic.parse_handles("@aa, bb\nhttps://www.tiktok.com/@cc?x=1  @aa") == ["aa", "bb", "cc"]


def test_human_formats():
    assert logic.human_count(2486) == "2.5K"
    assert logic.human_count(1_000_000) == "1M"
    assert logic.human_count(None) == "–"
    assert logic.human_duration(3725) == "1:02:05"
    assert logic.human_ago(10) == "just now"


# -- live helpers ---------------------------------------------------------------------------------
def test_pick_stream_quality():
    ri = {"stream_url": {"flv_pull_url": {"SD1": "sd", "HD1": "hd"}}}
    assert pick_stream(ri, "best") == "hd"
    assert pick_stream(ri, "SD1") == "sd"
    assert pick_stream({"stream_url": {"hls_pull_url": "h"}}) == "h"


def test_find_users_walks_messages():
    from dataclasses import dataclass, field

    @dataclass
    class User:
        id: int = 0
        display_id: str = ""
        nickname: str = ""

    @dataclass
    class Inner:
        users: list = field(default_factory=list)

    @dataclass
    class Event:
        inner: Inner = None
        text: str = "x"

    ev = Event(Inner([User(5, "guest1", "G")]))
    us = find_users(ev)
    assert us[0]["handle"] == "guest1" and us[0]["id"] == "5"
    assert user_info(None) is None


# -- notifications policy -----------------------------------------------------------------------------
def test_quiet_hours_overnight():
    at = lambda h, m=0: dt.datetime(2026, 1, 1, h, m)
    assert in_quiet_hours("23:00", "07:30", at(23, 30))
    assert in_quiet_hours("23:00", "07:30", at(3))
    assert not in_quiet_hours("23:00", "07:30", at(8))
    assert in_quiet_hours("09:00", "17:00", at(12))
    assert not in_quiet_hours("09:00", "09:00", at(9))


def test_plan_policy(tmp_path):
    s = Settings(tmp_path / "s.json")
    s.set_many({"notify.ntfy_enabled": True, "notify.quiet_enabled": True, "notify.quiet_start": "22:00",
                "notify.quiet_end": "06:00", "notify.quiet_mode": "live_only"})
    noon, night = dt.datetime(2026, 1, 1, 12), dt.datetime(2026, 1, 1, 23)
    p = plan(s, "new_post", now=noon)
    assert p.toast and p.ntfy
    assert not plan(s, "new_post", now=night).toast
    assert plan(s, "live_start", now=night).toast
    assert not plan(s, "live_start", {"notify.ev.live_start.toast": False}, now=noon).toast
    assert not plan(s, "new_post", now=noon, muted_until=noon.timestamp() + 60).toast
    # alerts can be switched off for one account, or for everyone
    off = plan(s, "live_start", {"notify.enabled": False}, now=noon)
    assert not off.toast and not off.ntfy and off.reason == "alerts are off for this account"
    assert plan(s, "live_start", {"notify.sound": "mail"}, now=noon).toast                       # other accounts are unaffected
    s.set("notify.enabled", False)
    assert not plan(s, "live_start", now=noon).toast and plan(s, "live_start", {"notify.enabled": True}, now=noon).toast
    s.set("notify.enabled", True)
    # the sound: one for everyone, and an account can have its own
    assert plan(s, "live_start", now=noon).sound == "default" and not plan(s, "live_start", now=noon).silent
    s.set("notify.sound", "mail")
    assert plan(s, "live_start", now=noon).sound == "mail"
    own = plan(s, "live_start", {"notify.sound": "call"}, now=noon)
    assert own.sound == "call" and not own.silent
    assert plan(s, "live_start", {"notify.sound": "none"}, now=noon).silent          # this account alone is silent
    wav = tmp_path / "ding.wav"
    wav.write_bytes(b"RIFF")
    mine = plan(s, "live_start", {"notify.sound": "file", "notify.sound_file": str(wav)}, now=noon)
    assert sound_for(mine.sound, mine.sound_file) == ("file", str(wav))
    assert sound_for("file", str(tmp_path / "moved.wav")) == ("default", "")          # a missing file never loses the alert
    assert sound_for("call2") == ("windows", "Call2") and sound_for("none") == ("silent", "") and sound_for("") == ("default", "")
    s.set("notify.dnd", True)
    assert not plan(s, "live_start", now=noon).toast


# -- database ------------------------------------------------------------------------------------------
def test_database_flow(tmp_path):
    db = Database(tmp_path / "t.sqlite3")
    aid = db.add_account("@Demo.User")
    assert db.add_account("demo.user") == aid
    db.update_account(aid, followers=10, overrides={"monitor.live_interval": 60})
    a = db.account(aid)
    assert a["overrides"] == {"monitor.live_interval": 60}
    assert db.add_history(aid, 1000, 10, 1, 1, 1, min_gap=600)
    assert not db.add_history(aid, 1100, 10, 1, 1, 1, min_gap=600)
    assert db.add_history(aid, 1200, 11, 1, 1, 1, min_gap=600)
    db.add_post(aid, {"id": "p1", "url": "u", "title": "t"}, baseline=True)
    db.add_post(aid, {"id": "p1", "url": "u", "title": "t"}, baseline=False)
    assert db.known_post_ids(aid) == {"p1"}
    eid = db.add_event("new_post", "T", account_id=aid, handle="demo.user")
    assert db.events(["new_post"])[0]["id"] == eid
    sid = db.start_session(aid, "r", "title")
    db.add_guest(sid, "demo.user", "rtc:1")
    db.add_sighting(sid, "demo.user", "7", "v.demo", "V", "comment", "hi")
    other = db.add_account("other.demo")
    keep = db.add_event("new_post", "K", account_id=other, handle="other.demo")
    db.add_event("recording_start", "Recording @demo.user", "f.ts", None, "demo.user")   # written with the handle only
    db.add_event("update", "Tool update check", "ok")                                     # about the app, not an account
    db.remove_account(aid)
    assert db.account(aid) is None
    assert [e["kind"] for e in db.events(["recording_start", "update"])] == ["update"]
    # nothing of the removed account is left: not its activity, its guests or the viewers seen in its lives
    assert [e["id"] for e in db.events(["new_post"])] == [keep]
    assert db.one("SELECT COUNT(*) FROM guests")[0] == 0 and db.one("SELECT COUNT(*) FROM sightings")[0] == 0
    db.x("INSERT INTO events(ts, account_id, handle, kind, title) VALUES(1, 999, 'gone.demo', 'new_post', 'old')")   # left by an earlier version
    db.add_event("recording_start", "Recording @gone.demo", "g.ts", None, "gone.demo")
    assert db.purge_orphans() == 2 and db.events(["recording_start"]) == [] and len(db.events(["update"])) == 1 and [e["id"] for e in db.events(["new_post"])] == [keep]
    assert db.one("PRAGMA journal_mode")[0] == "wal"


def test_every_setting_has_plain_help():
    for k, f in FIELDS.items():
        assert f.help and len(f.help) <= 140, k


def test_network_errors_are_recognised():
    class ConnectTimeout(Exception):
        pass

    assert logic.is_network_error(ConnectTimeout())
    assert logic.is_network_error(TimeoutError())
    assert logic.is_network_error(RuntimeError("curl: (28) Failed to connect to www.tiktok.com"))
    wrapped = RuntimeError("live check")
    wrapped.__cause__ = ConnectTimeout()
    assert logic.is_network_error(wrapped)
    assert not logic.is_network_error(ValueError("profile page had no data"))
    assert not logic.is_network_error(KeyError("user"))


def test_relations_csv_export():
    from tthostkit.relations_export import relations_csv
    text = relations_csv([
        {"user_id": "1", "handle": "ana.demo", "nickname": 'Ana "A", B', "followers": 12, "verified": 1,
         "first_seen": 1700000000, "last_seen": 1700003600, "gone_ts": None},
        {"user_id": "2", "handle": "", "nickname": "No Handle", "followers": None, "verified": 0,
         "first_seen": 1700000000, "last_seen": 1700000000, "gone_ts": 1700090000},
    ])
    lines = text.splitlines()
    assert lines[0].startswith("status,name,username,profile,followers")
    assert lines[1].startswith('current,"Ana ""A"", B",@ana.demo,https://www.tiktok.com/@ana.demo,12,yes,')
    assert lines[2].startswith("no longer listed,No Handle,,,,,")
    assert len(lines) == 3
