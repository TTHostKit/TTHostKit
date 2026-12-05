"""Speed and memory fixes, each with the proof that what the app shows did not change: the same numbers from
the lighter events, the same files from the quicker folder reads, the same rows from the new indexes.
The names are made up; nothing here touches the network."""
from __future__ import annotations

import asyncio
import collections
import gzip
import json
import os
import random
import socket
import sqlite3
import sys
import threading
import time
import types
from collections import Counter, defaultdict
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tthostkit import analytics, cleanup, companion, hostdata, hostkit, paths, replay, views  # noqa: E402
from tthostkit import db as dbm  # noqa: E402
from tthostkit import insights as ins  # noqa: E402
from tthostkit.db import Database  # noqa: E402
from tthostkit.drill import Section, key_of, name_of  # noqa: E402
from tthostkit.recorder import safe_name  # noqa: E402
from tthostkit.settings import Settings  # noqa: E402
from tests.test_companion import KEY, call  # noqa: E402
from tests.test_companion import Engine as PhoneEngine  # noqa: E402
from tests.test_db_safety import version_1  # noqa: E402

DAY = 86400.0
NOW = float(int(time.time()))
WORDS = ["music", "tonight", "dance", "hello", "queen", "battle", "guitar", "singing", "lovely", "welcome", "stream", "again"]


# -- lives as the app saves them: with pictures' links, gift icons and emotes ----------------------------
def person(i: int, nick: str | None = None) -> dict:
    return {"id": str(7000 + i), "handle": f"viewer{i}.demo", "nickname": f"Viewer {i}" if nick is None else nick,
            "followers": i * 3, "avatar": f"https://pics.example/{i}/" + "p" * 80 + ".jpeg"}


def saved_live(i: int, start: float, rnd: random.Random, minutes: int = 45) -> list[dict]:
    """The lines of one live's chat log, as live.py writes them."""
    recs: list[dict] = [{"t": "connect", "ts": start, "room_id": f"R{i}", "title": f"Live {i}"}]
    regulars = [person(k) for k in range(1, 9)]
    gifters = [person(1), person(2)] + ([person(3)] if i < 3 else []) + ([person(9 + i)] if i % 2 else [])
    n = 0
    for m in range(minutes):
        t = start + m * 60
        recs.append({"t": "stats", "ts": t + 1, "viewers": 80 + 5 * i + (m % 7), "likes": 100 * m, "total_viewers": 500 + m})
        for k in range(3):
            u = rnd.choice(regulars + [person(20 + i)])
            text = " ".join(rnd.sample(WORDS, 3)) + (" when is the next live?" if (m + k) % 11 == 0 else "")
            emotes = [{"id": "e1", "url": "https://pics.example/emote.png"}] if (m + k) % 5 == 0 else []
            recs.append({"t": "comment", "user": u, "text": text, "emotes": emotes, "ts": t + 5 + k * 7})
        if m % 4 == 0:
            g = rnd.choice(gifters)
            n += 1
            recs.append({"t": "gift", "user": g, "gift": "Rose", "count": 1 + m % 3, "diamonds": 10 * (1 + m % 5) * (i + 1),
                         "icon": "https://pics.example/rose.png", "ts": t + 30, "mid": f"m{i}-{n}"})
        if m % 15 == 3:
            recs.append({"t": "likes", "ts": t + 40, "by": [{"user": person(30 + i), "count": 12}, {"user": person(4), "count": 3}]})
            recs.append({"t": "rank", "ts": t + 41, "top": [dict(person(1), score=900 - m), dict(person(2), score=400)]})
    recs.append({"t": "comment", "user": person(5), "text": "", "emotes": [{"id": "e2", "url": "https://pics.example/e2.png"}], "ts": start + 70})
    recs.append({"t": "comment", "user": person(6, "Renamed"), "text": "music tonight under a new name", "emotes": [], "ts": start + 1500})
    for k, who in enumerate((person(40 + i), person(6), person(7))):
        recs.append({"t": "follow", "user": who, "ts": start + 200 + k * 60})
    recs.append({"t": "share", "user": person(8), "ts": start + 400})
    recs.append({"t": "join", "user": person(50 + i), "ts": start + 410})
    recs.append({"t": "marker", "ts": start + 420, "note": "a good moment"})
    if i % 2 == 0:
        guest = {"key": "user:9001", "id": "9001", "handle": "guest.demo", "nickname": "Guest", "avatar": "https://pics.example/guest.jpeg",
                 "joined": start + 300, "resolved": True, "initial": False}
        recs.append({"t": "guests", "guests": [guest], "ts": start + 300})
        recs.append({"t": "guests", "guests": [dict(guest, left=start + 900)], "ts": start + 900})
    if i % 3 == 0:
        for s, mine, theirs in ((0, 0, 0), (150, 500, 200), (300, 900, 400)):
            recs.append({"t": "battle", "ts": start + 600 + s, "id": f"b{i}", "start": start + 600, "duration": 300,
                         "status": "running" if s < 300 else "ended",
                         "sides": [{"id": "1", "mine": True, "score": mine, "nickname": "Nova"},
                                   {"id": "2", "score": theirs, "nickname": "Remy", "handle": "remy.demo"}]})
    seen = {r["user"]["id"]: r["user"] for r in recs if isinstance(r.get("user"), dict)}
    rows = [{"user": u, "comments": 1, "gifts": 0, "diamonds": 0, "likes": 2, "follows": 0, "shares": 0, "joins": 1,
             "first": start, "last": start + 60} for u in list(seen.values()) + [person(60 + i), person(61)]]
    recs.append({"t": "seen", "ts": start + minutes * 60 - 2, "types": {"CommentEvent": 5}})
    recs.append({"t": "people", "ts": start + minutes * 60 - 1, "rows": rows})
    return recs


def write_log(path: Path, recs: list[dict]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in recs) + "\n", encoding="utf-8")
    return str(path)


def add_session(db, aid, room, start, end, log=""):
    return db.x("INSERT INTO live_sessions(account_id, room_id, started_ts, ended_ts, chatlog_path) VALUES(?,?,?,?,?)",
                (aid, room, start, end, log))


def make_api(tmp_path):
    hostdata._CACHE.clear()
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    return companion.Api(db, s, dp, None), db, dp


@pytest.fixture()
def saved(tmp_path, monkeypatch):
    """Two accounts with saved lives: nova with eight in the last month and two before it, orion with two.
    The clock stands still, so two readings of the same view are the same to the letter."""
    monkeypatch.setattr(time, "time", lambda: NOW)
    api, db, dp = make_api(tmp_path)
    rnd = random.Random(7)
    nova, orion = db.add_account("nova"), db.add_account("orion")
    for i, ago in enumerate((41, 36, 26, 22, 17, 13, 9, 6, 3, 1)):
        start = NOW - ago * DAY - 7200
        recs = saved_live(i, start, rnd)
        log = write_log(dp.chatlogs / "nova" / f"live{i}.jsonl", recs)
        add_session(db, nova, f"R{i}", start, start + 45 * 60, log)
        if i == 4:  # the app reconnected: a second log, which repeats the last chat line and one gift
            again = [{"t": "connect", "ts": start + 2710, "room_id": f"R{i}"}, dict(recs[-8], ts=start + 2711),
                     dict(next(r for r in recs if r["t"] == "gift"), ts=start + 2712),
                     {"t": "comment", "user": person(2), "text": "welcome again music", "emotes": [], "ts": start + 2800}]
            add_session(db, nova, f"R{i}", start + 2710, start + 3000, write_log(dp.chatlogs / "nova" / f"live{i}b.jsonl", again))
    for i, ago in enumerate((12, 4)):
        start = NOW - ago * DAY - 3600
        add_session(db, orion, f"O{i}", start, start + 45 * 60, write_log(dp.chatlogs / "orion" / f"live{i}.jsonl", saved_live(20 + i, start, rnd)))
    yield types.SimpleNamespace(api=api, db=db, dp=dp, nova=nova, orion=orion)
    hostdata._CACHE.clear()


def everything_shown(s) -> dict[str, str]:
    """Every analytics view of the phone, its people and lives pages, and what the PC's pages work out from the
    same events, as text."""
    api = companion.Api(s.db, s.api.settings, s.dp, None)  # a new one: nothing kept from an earlier reading
    out: dict[str, str] = {}
    for tab, _label in companion.INSIGHTS:
        for period in ("all", "30"):
            r = api.insight(tab, s.nova, period)
            assert r["view"] is not None, (tab, period, r)
            if period == "all" and not tab.startswith("post"):   # (the three post views: no post is saved here)
                assert not r["empty"], (tab, r)                      # every view has something to say about this data
            out[f"insight {tab} {period}"] = json.dumps(r, sort_keys=True)
    ppl = api.people(s.nova, "all")
    out["people"] = json.dumps(ppl, sort_keys=True)
    for p in ppl["people"][:4]:
        out["person " + p["id"]] = json.dumps(api.person(s.nova, p["id"]), sort_keys=True)
    for row in api.lives(s.nova, 40)["lives"]:
        out["live " + row["key"]] = json.dumps(api.live(row["key"]), sort_keys=True)
        out["timeline " + row["key"]] = json.dumps(api.timeline(row["key"], 0, 5000), sort_keys=True)
    bl = hostdata.broadcasts(s.db, s.nova)
    out["scorecard"] = json.dumps(analytics.host_scorecard(bl, 0.005), sort_keys=True, default=str)
    out["supporter"] = json.dumps(hostkit.supporter_history("7001", bl), sort_keys=True, default=str)
    for b in bl:
        out["audience " + b["key"]] = json.dumps(analytics.audience(b["events"]), sort_keys=True, default=str)
        out["replay " + b["key"]] = json.dumps(replay.build_timeline(b["events"], b["start"]), sort_keys=True)
        out["csv " + b["key"]] = ins.chat_csv(b["events"], b["start"])
        out["analysis " + b["key"]] = json.dumps(ins.analyse(b["events"], b["start"], b["end"]), sort_keys=True)
    return out


# -- 1. the lighter events give the same views, to the letter --------------------------------------------
def test_events_without_pictures_links_give_every_view_unchanged(saved, monkeypatch):
    assert len(companion.INSIGHTS) == 19
    light = everything_shown(saved)
    newest = hostdata.grouped(saved.db, saved.nova)[0]
    ev = hostdata.load_broadcast(newest)[1]
    text = json.dumps(ev)
    assert "avatar" not in text and "emotes" not in text and '"icon"' not in text      # what was left out
    mine = [e["user"] for e in ev if e["t"] == "comment" and e["user"]["id"] == "7001"]
    assert len(mine) > 3 and all(u is mine[0] for u in mine)                            # one dict for a viewer, not one per line
    names = {e["user"]["nickname"] for e in ev if isinstance(e.get("user"), dict) and e["user"]["id"] == "7006"}
    assert names == {"Viewer 6", "Renamed"}                                             # a changed name is never shared away
    assert len({id(k) for e in ev for k in e if k == "ts"}) == 1                        # field names are held once
    # the same lives read whole, as before the change
    real = ins.load_events
    monkeypatch.setattr(ins, "load_events", lambda logs, slim=False: real(logs))
    hostdata._CACHE.clear()
    whole = everything_shown(saved)
    full = hostdata.load_broadcast(newest)[1]
    assert "avatar" in json.dumps(full) and "emotes" in json.dumps(full) and '"icon"' in json.dumps(full)
    assert len(full) == len(ev) and [e["ts"] for e in full] == [e["ts"] for e in ev]
    assert set(light) == set(whole)
    for k in light:
        assert light[k] == whole[k], k
    # and with every live of the account read for every view, as it was before only the period's lives were
    monkeypatch.setattr(views, "in_range", lambda *_spans: (lambda _start, _end: True))
    hostdata._CACHE.clear()
    every = everything_shown(saved)
    for k in light:
        assert light[k] == every[k], k


def test_a_log_with_a_line_cut_off_reads_the_same_either_way(tmp_path):
    good = saved_live(0, NOW - DAY, random.Random(1), 6)
    p = tmp_path / "cut.jsonl"
    text = "\n".join(json.dumps(r, ensure_ascii=False) for r in good)
    for body in (text + "\n", text + '\n{"t": "comment", "user": {"id": "1", "ha', "\n\n" + text.replace("\n", "\n\n", 3) + "\n[1, 2]\n7\n",
                 text.replace("music", "mu sic") + "\n", ""):
        p.write_text(body, encoding="utf-8")
        whole, light = ins.read_log(p), ins.read_log(p, slim=True)
        assert len(whole) == len(light) and [r["t"] for r in whole] == [r["t"] for r in light]
        assert [r.get("text") for r in whole] == [r.get("text") for r in light]
        assert [(r.get("user") or {}).get("id") for r in whole] == [(r.get("user") or {}).get("id") for r in light]
    assert ins.read_log(tmp_path / "missing.jsonl", slim=True) == []


def test_a_persons_page_and_supporters_match_going_through_every_line(saved):
    bl = hostdata.broadcasts(saved.db, saved.nova)
    assert all(b["memo"] is not None for b in bl)
    old = ins.supporters([b["events"] for b in bl])
    assert hostdata.supporters(bl) == old and ins.supporters_from(ins.supporter_part(b["events"]) for b in bl) == old
    again = hostdata.supporters(bl)
    again[0]["diamonds"] = -1                                           # the caller's own rows: nothing kept is changed
    assert hostdata.supporters(bl) == old
    assert hostdata.supporters([dict(b, memo=None) for b in bl][2:5]) == ins.supporters([b["events"] for b in bl[2:5]])
    uid = "7002"
    lives, said, total = [], [], 0                                      # the page as it was built before: every event of every live
    for b in bl:
        d = c = g = 0
        for e in b["events"]:
            u = e.get("user") if isinstance(e.get("user"), dict) else {}
            if str(u.get("id") or "") != uid:
                continue
            if e.get("t") == "gift":
                d += int(e.get("diamonds") or 0)
                g += int(e.get("count") or 1)
                said.append([e["ts"], "g", f"{e.get('gift') or 'Gift'} ×{int(e.get('count') or 1)}", int(e.get("diamonds") or 0)])
            elif e.get("t") == "comment":
                c += 1
                said.append([e["ts"], "c", str(e.get("text") or ""), 0])
        if d or c:
            lives.append({"key": b["key"], "start": b["start"], "title": b["title"], "diamonds": d, "gifts": g, "comments": c})
            total += d
    got = saved.api.person(saved.nova, uid)
    assert got["lives"] == lives[::-1] and got["said"] == said[-60:][::-1] and got["diamonds"] == total and total > 0
    assert saved.api.person(saved.nova, "nobody") is None


def test_supporters_in_parts_handle_odd_lines_like_the_whole():
    a, b = {"id": "1", "handle": "", "nickname": ""}, {"id": "1", "handle": "one.demo", "nickname": " One  A "}
    lives = [[{"t": "comment", "ts": 0, "user": a, "text": "x"}, {"t": "gift", "ts": 5, "user": b, "diamonds": 7},
              {"t": "follow", "ts": 9.0, "user": a}, {"t": "comment", "ts": 3, "user": {"handle": "two.demo"}, "text": "y"}],
             [{"t": "gift", "ts": 50, "user": a, "diamonds": 0, "count": 3}, {"t": "comment", "ts": 0, "user": a, "text": "z"},
              {"t": "comment", "ts": 60, "user": None, "text": "nobody"}, {"t": "stats", "ts": 61, "viewers": 5}],
             [], [{"t": "comment", "ts": 70, "user": {"handle": "two.demo", "nickname": "Two"}, "text": "y"}]]
    assert ins.supporters_from(ins.supporter_part(ev) for ev in lives) == ins.supporters(lives)
    assert ins.supporters_from([]) == ins.supporters([]) == []


# -- 2. what is held in memory is bounded, and what was let go is read again ---------------------------------
def test_the_store_keeps_within_its_bound_and_reads_again_what_it_let_go(saved, monkeypatch):
    reads = []
    real = ins.load_events
    monkeypatch.setattr(ins, "load_events", lambda logs, slim=False: (reads.append(list(logs)), real(logs, slim))[1])
    first = hostdata.broadcasts(saved.db, saved.nova)
    sizes = [len(b["events"]) for b in first]
    assert len(first) == 10 and len(reads) == 10 and hostdata._CACHE.events == sum(sizes)
    hostdata._CACHE.clear()
    reads.clear()
    monkeypatch.setattr(hostdata, "MAX_EVENTS", sizes[-1] + sizes[-2] + sizes[-3] + 5)       # room for the three newest lives
    bl = hostdata.broadcasts(saved.db, saved.nova)
    c = hostdata._CACHE
    assert [len(b["events"]) for b in bl] == sizes                                           # the caller has all of them
    held = [k for k, e in c.items() if e.ev is not None]
    assert 0 < c.events <= hostdata.MAX_EVENTS and c.events == sum(c[k].n for k in held)
    assert sorted(held) == sorted(b["key"] for b in bl[-3:])                                 # the newest lives stay ready
    assert len(c) == 10 and all(e.a["comments"] > 0 for e in c.values())                     # every analysis is still there
    reads.clear()
    groups = {g["key"]: g for g in hostdata.grouped(saved.db, saved.nova)}
    oldest = groups[bl[0]["key"]]
    assert hostdata.load_analysis(oldest) is bl[0]["a"] and not reads                        # no read for the analysis alone
    a, ev = hostdata.load_broadcast(oldest)                                                  # its events were let go: read again
    assert len(reads) == 1 and a is bl[0]["a"] and ev == bl[0]["events"] and ev is not bl[0]["events"]
    assert c.events <= hostdata.MAX_EVENTS
    reads.clear()
    again = hostdata.broadcasts(saved.db, saved.nova)
    assert [b["events"] for b in again] == [b["events"] for b in bl] and 0 < len(reads) <= 8  # the newest were not read again
    assert c.events <= hostdata.MAX_EVENTS
    monkeypatch.setattr(hostdata, "MAX_KEPT", 4)
    hostdata.broadcasts(saved.db, saved.nova)
    assert len(c) == 4 and c.events == sum(e.n for e in c.values() if e.ev is not None)


def test_a_finished_live_is_served_without_looking_at_the_disk(saved, monkeypatch):
    hostdata.broadcasts(saved.db, saved.nova)
    groups = hostdata.grouped(saved.db, saved.nova)
    logs = {p for g in groups for p in g["logs"]}
    looked = []
    real_m, real_e, real_load = os.path.getmtime, os.path.exists, ins.load_events
    monkeypatch.setattr(os.path, "getmtime", lambda p: (looked.append(p) if str(p) in logs else None, real_m(p))[1])
    monkeypatch.setattr(os.path, "exists", lambda p: (looked.append(p) if str(p) in logs else None, real_e(p))[1])
    monkeypatch.setattr(ins, "load_events", lambda *a, **k: (looked.append("read"), real_load(*a, **k))[1])
    for g in groups:
        a, ev = hostdata.load_broadcast(g)
        assert a["comments"] and ev
    assert len(hostdata.broadcasts(saved.db, saved.nova)) == 10 and saved.api.lives(saved.nova, 40)["lives"]
    assert looked == []


def test_a_live_in_progress_still_notices_new_lines(tmp_path):
    api, db, dp = make_api(tmp_path)
    aid = db.add_account("nova")
    t0 = time.time() - 600
    log = dp.chatlogs / "nova" / "now.jsonl"
    recs = [{"t": "connect", "ts": t0, "room_id": "R1"}, {"t": "comment", "ts": t0 + 5, "user": person(1), "text": "hello music", "emotes": []}]
    write_log(log, recs)
    add_session(db, aid, "R1", t0, None, str(log))                     # no end time, written a moment ago: in progress
    b = hostdata.broadcasts(db, aid)[0]
    assert b["open"] and len(b["events"]) == 1 and b["a"]["comments"] == 1
    assert hostdata.broadcasts(db, aid)[0]["events"] is b["events"]    # nothing changed: the same reading
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"t": "comment", "ts": t0 + 9, "user": person(2), "text": "welcome", "emotes": []}) + "\n")
    st = os.stat(log)
    os.utime(log, (st.st_atime, st.st_mtime + 2))
    b2 = hostdata.broadcasts(db, aid)[0]
    assert len(b2["events"]) == 2 and b2["a"]["comments"] == 2 and b2["memo"] is not b["memo"]
    db.x("UPDATE live_sessions SET ended_ts=? WHERE account_id=?", (t0 + 60, aid))
    done = hostdata.broadcasts(db, aid)[0]
    assert not done["open"] and len(done["events"]) == 2
    hostdata._CACHE.clear()


def test_the_store_is_safe_from_several_threads(saved, monkeypatch):
    want = [len(b["events"]) for b in hostdata.broadcasts(saved.db, saved.nova)]
    hostdata._CACHE.clear()
    monkeypatch.setattr(hostdata, "MAX_EVENTS", want[-1] + want[-2])
    got, errors = [], []

    def work():
        try:
            for _ in range(3):
                got.append([len(b["events"]) for b in hostdata.broadcasts(Database(saved.dp.db), saved.nova)])
        except Exception as e:  # noqa: BLE001
            errors.append(e)
    threads = [threading.Thread(target=work) for _ in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(120)
    c = hostdata._CACHE
    assert not errors and len(got) == 18 and all(g == want for g in got)
    assert c.events <= hostdata.MAX_EVENTS and c.events == sum(e.n for e in c.values() if e.ev is not None) and not c.loading


def test_only_the_lives_asked_for_are_read(saved, monkeypatch):
    reads = []
    real = ins.load_events
    monkeypatch.setattr(ins, "load_events", lambda logs, slim=False: (reads.append(1), real(logs, slim))[1])
    whole = hostdata.broadcasts(saved.db, saved.nova)
    for start, end in ((NOW - 30 * DAY, NOW), (NOW - 10 * DAY, NOW - 2 * DAY), (0.0, NOW), (NOW + 5, NOW + 9)):
        hostdata._CACHE.clear()
        reads.clear()
        part = hostdata.broadcasts(saved.db, saved.nova, keep=views.in_range((start, end)))
        assert [b["key"] for b in part] == [b["key"] for b in views.within(whole, start, end)] and len(reads) == len(part)
        touch = hostdata.broadcasts(saved.db, saved.nova, keep=views.touching(start, end))
        assert [b["key"] for b in touch] == [b["key"] for b in views.overlapping(whole, start, end)]
    edge = whole[3]["start"] + 600                                    # a range that starts in the middle of a live
    assert [b["key"] for b in hostdata.broadcasts(saved.db, saved.nova, keep=views.touching(edge, edge + 60))] == [whole[3]["key"]]
    assert hostdata.broadcasts(saved.db, saved.nova, keep=views.in_range((edge, edge + 60))) == []


# -- 3. recordings: the folder is read once for a whole list of lives ----------------------------------------
def old_find_recordings(folder, start, end, known=(), slack=120):
    """replay.find_recordings as it was: the folder listed, and every file looked at, for each live."""
    found = {}
    for p in known:
        if p and Path(p).exists():
            found[str(Path(p))] = {"path": str(Path(p)), "start": replay.recording_start(p) or start}
    folder = Path(folder)
    if folder.is_dir():
        for f in folder.iterdir():
            if f.suffix.lower() not in replay.VIDEO_EXT or not f.is_file():
                continue
            t = replay.recording_start(f)
            if t is not None and start - slack <= t <= max(end, start) + slack:
                found.setdefault(str(f), {"path": str(f), "start": t})
    out = []
    for p, r in found.items():
        f = Path(p)
        if f.suffix.lower() == ".ts" and any(str(f.with_suffix(e)) in found for e in (".mp4", ".mkv")):
            continue
        out.append(r)
    out.sort(key=lambda r: r["start"])
    return out


def stamp(ts: float) -> str:
    return time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(ts))


def test_recordings_are_found_as_before(tmp_path):
    folder = tmp_path / "Recordings" / "nova"
    folder.mkdir(parents=True)
    t0 = float(int(time.time() - 5 * DAY))
    names = [f"nova_{stamp(t0)}.mp4", f"nova_{stamp(t0 + 1800)}.ts", f"nova_{stamp(t0 + 1800)}.mp4", f"nova_{stamp(t0 + 3000)}.ts",
             f"nova_{stamp(t0 + 3500)}.MKV", f"nova_{stamp(t0 - 100)}.mp4", f"nova_{stamp(t0 + 9000)}.mp4", "nova_notes.mp4",
             f"nova_{stamp(t0 + 60)}.txt", f"nova_{stamp(t0 + 3000)}.mkv.part", "holiday.mp4"]
    for n in names:
        (folder / n).write_bytes(b"x")
    (folder / f"nova_{stamp(t0 + 200)}.mp4").mkdir()                     # a folder with a recording's name is not a recording
    other = tmp_path / "Elsewhere" / f"nova_{stamp(t0 + 50)}.mp4"
    other.parent.mkdir()
    other.write_bytes(b"x")
    known = [str(other), str(tmp_path / "gone" / "nova_2020-01-01_00-00-00.mp4"), str(folder / names[0]), ""]
    for start, end in ((t0, t0 + 3600), (t0 - 500, t0 - 400), (t0 + 3400, t0 + 3300), (t0 + 8000, t0 + 9999), (0, 5)):
        for kn in ((), known):
            replay._SCANS.clear()
            assert replay.find_recordings(folder, start, end, kn) == old_find_recordings(folder, start, end, kn)
            assert replay.find_recordings(folder, start, end, kn, slack=5) == old_find_recordings(folder, start, end, kn, slack=5)
    assert replay.find_recordings(folder, t0, t0 + 3600)                 # and there is something to find
    assert replay.find_recordings(tmp_path / "nothing-here", t0, t0 + 60) == old_find_recordings(tmp_path / "nothing-here", t0, t0 + 60) == []
    assert replay.find_recordings(folder / names[0], t0, t0 + 60) == []  # a file is not a folder
    new = folder / f"nova_{stamp(t0 + 600)}.mp4"                         # a recording that appears is seen at once
    new.write_bytes(b"x")
    assert str(new) in [r["path"] for r in replay.find_recordings(folder, t0, t0 + 3600)]
    assert replay.find_recordings(folder, t0, t0 + 3600) == old_find_recordings(folder, t0, t0 + 3600)
    new.unlink()
    assert replay.find_recordings(folder, t0, t0 + 3600) == old_find_recordings(folder, t0, t0 + 3600)


def test_forty_lives_read_the_recordings_folder_once(tmp_path, monkeypatch):
    api, db, dp = make_api(tmp_path)
    aid = db.add_account("nova")
    folder = dp.recordings / safe_name("nova")
    folder.mkdir(parents=True, exist_ok=True)
    t0 = float(int(time.time() - 60 * DAY))
    for i in range(40):
        add_session(db, aid, f"R{i}", t0 + i * DAY, t0 + i * DAY + 3600)
        if i % 4 == 0:
            (folder / f"nova_{stamp(t0 + i * DAY + 30)}.mp4").write_bytes(b"x")
    for i in range(200):
        (folder / f"nova_{stamp(t0 - (i + 2) * DAY)}.mp4").write_bytes(b"x")
    replay._SCANS.clear()
    os.utime(folder, (time.time() - 60, time.time() - 60))   # a folder left alone for a minute: one that has just changed is read every time
    scans = []
    real = os.scandir
    monkeypatch.setattr(os, "scandir", lambda p=".": (scans.append(str(p)), real(p))[1])
    lives = api.lives(aid, 40)["lives"]
    assert scans.count(str(folder)) == 1
    assert len(lives) == 40 and [x["recorded"] for x in lives] == [bool(old_find_recordings(folder, x["start"], x["end"])) for x in lives]
    assert sum(x["recorded"] for x in lives) == 10


# -- 4. the views that were slow, against what they worked out before ----------------------------------------
def old_people(b):
    out = {}
    for e in b.get("events") or []:
        t = e.get("t")
        if t in ("comment", "gift", "follow", "share", "join"):
            k = key_of(views._user(e))
            if k:
                out[k] = views._user(e)
        elif t == "likes":
            for x in e.get("by") or []:
                k = key_of(x.get("user"))
                if k:
                    out[k] = x["user"]
        elif t == "people":
            for x in e.get("rows") or []:
                k = key_of(x.get("user"))
                if k:
                    out.setdefault(k, x["user"])
    return out


def old_follower_quality(broadcasts):
    bl = views._ordered(broadcasts)
    v = views.View("followers_back", "Do new followers come back?")
    present = [set(old_people(b)) for b in bl]
    t = Section("By live", ["Live", "Followed during it", "Seen in a later live", "Came back"])
    tot = back = 0
    for i, b in enumerate(bl[:-1]):
        new = {key_of(views._user(e)) for e in b.get("events") or [] if e.get("t") == "follow"} - {""}
        if not new:
            continue
        later = set().union(*present[i + 1:]) if i + 1 < len(present) else set()
        r = len(new & later)
        tot += len(new)
        back += r
        t.rows.append([time.strftime("%a %d %b %Y, %H:%M", time.localtime(b["start"])), len(new), r, views._pct(r, len(new))])
        t.people.append(None)
        t.when.append(b["start"] + 1)
    if not tot:
        v.answer = ["No follows during a live were saved in this period, or there is no later live to compare with yet."]
        return v
    t.rows.reverse()
    t.when.reverse()
    v.tiles = [views.Tile("Followed during a live", f"{tot:,}", "", "user-plus", "live"),
               views.Tile("Seen again later", views._pct(back, tot), f"{back:,} people", "trending-up", "success")]
    v.answer = [f"{views._pct(back, tot)} of the people who followed during a live were seen in a later one."]
    v.tables = [t]
    v.note = "The newest live is left out: nobody has had the chance to come back after it yet."
    return v


def _most(counter, k):
    """The k most counted; equals in alphabetical order, so the list does not depend on the order lives were read in."""
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:k]


def old_chat_topics(broadcasts, previous=None, top=40):
    import re
    v = views.View("topics", "What do people talk about?")

    def count(bl):
        words, people_n, qs, where, n = Counter(), defaultdict(set), Counter(), {}, 0
        for b in bl:
            for e in b.get("events") or []:
                if e.get("t") != "comment":
                    continue
                text = " ".join(str(e.get("text") or "").split())
                if not text:
                    continue
                n += 1
                k = key_of(views._user(e))
                for w in set(re.findall(r"[^\W\d_]{3,}", text.lower(), flags=re.UNICODE)):
                    if w not in views.STOP:
                        people_n[w].add(k)
                        words[w] += 1
                if "?" in text and len(text) >= 6:
                    q = text.lower().strip(" ?!.")
                    qs[q] += 1
                    where.setdefault(q, (e["ts"], views._user(e)))
        return Counter({w: c for w, c in words.items() if len(people_n[w]) >= 2}), qs, where, n

    words, qs, where, n = count(broadcasts)
    if not n:
        v.answer = ["No chat was saved in this period."]
        return v
    before = count(previous)[0] if previous else Counter()
    t = Section("Words used most", ["Word", "Comments with it", "Share of chat", "Against the period before"])
    for w, c in _most(words, top):
        t.rows.append([w, c, views._pct(c, n), views.change(c, before.get(w)) if previous else ""])
    q = Section("Questions asked", ["Question", "Times asked", "First asked by", "When"])
    for text, c in _most(qs, top):
        ts, u = where[text]
        q.rows.append([text + "?", c, name_of(u), time.strftime("%a %d %b %H:%M", time.localtime(ts))])
        q.people.append(u)
        q.when.append(ts)
    v.tiles = [views.Tile("Comments read", f"{n:,}", "", "message", "accent"),
               views.Tile("Questions", f"{sum(qs.values()):,}", f"{len(qs):,} different", "search", "info")]
    if words:
        v.answer.append("Most used words: " + ", ".join(w for w, _c in _most(words, 5)) + ".")
    if qs:
        text, c = _most(qs, 1)[0]
        v.answer.append(f"Most asked: \"{text}?\" ({c} time{'s' if c != 1 else ''}).")
    rising = [(w, c) for w, c in _most(words, 200) if previous and c >= 5 and c > before.get(w, 0) * 2]
    if rising:
        v.answer.append("New or rising against the period before: " + ", ".join(w for w, _c in rising[:5]) + ".")
    v.chart = views.Chart("bars", [(w, c) for w, c in _most(words, 12)], "Comments containing each word")
    v.tables = [t, q]
    v.note = "Plain word counts in any language, leaving out a short list of common words. Emoji and numbers are not counted."
    return v


def busy_lives(n: int = 11, seed: int = 3) -> list[dict]:
    """Lives over six weeks with people who come and go, follow, ask questions, and words only one person uses."""
    rnd = random.Random(seed)
    who = [{"id": str(100 + i), "handle": f"fan{i}.demo", "nickname": f"Fan {i}"} for i in range(40)]
    who += [{"id": "", "handle": f"NoId{i}.demo", "nickname": ""} for i in range(4)]
    out = []
    for i in range(n):
        start = NOW - (45 - i * 4) * DAY
        here = rnd.sample(who, 14 + i % 5)
        ev = []
        for k in range(150):
            u = rnd.choice(here)
            text = " ".join(rnd.sample(WORDS, rnd.randint(1, 4)))
            if k % 9 == 0:
                text = rnd.choice(["What time tomorrow?", "where are you from ?", "song name??", "ok?"])
            if k % 31 == 0 and k % 41:
                own = "mine" + "".join("abcdefghij"[int(ch)] if ch.isdigit() else ch for ch in u["handle"].split(".")[0].lower())
                text = f"{own} says onlyme"                                              # a word one person repeats
            if k % 37 == 0:
                text = rnd.choice(["", "   ", "12 345", "the and for"])
            ev.append({"t": "comment", "ts": start + 10 + k * 13, "user": u if k % 41 else None, "text": text})
        for u in rnd.sample(who, 6):
            ev.append({"t": "follow", "ts": start + rnd.randint(5, 1900), "user": u})
        ev.append({"t": "follow", "ts": start + 7, "user": None})
        for u in rnd.sample(here, 4):
            ev.append({"t": "gift", "ts": start + rnd.randint(5, 1900), "user": u, "gift": "Rose", "count": 1, "diamonds": rnd.randint(1, 500)})
        ev.append({"t": "likes", "ts": start + 300, "by": [{"user": rnd.choice(who), "count": 3}, {"user": None, "count": 1}]})
        ev.append({"t": "share", "ts": start + 310, "user": rnd.choice(who)})
        ev.append({"t": "people", "ts": start + 1990, "rows": [{"user": u, "joins": 1} for u in rnd.sample(who, 9)] + [{"user": None}]})
        ev.sort(key=lambda e: e["ts"])
        b = {"start": start, "end": start + 2000, "key": f"1:{i}", "title": "", "open": False, "events": ev}
        b["a"] = ins.analyse(ev, b["start"], b["end"])
        out.append(b)
    return out


class ReadAgain(list):
    """Events that must not be gone through a second time."""

    def __iter__(self):
        raise AssertionError("the events of a live were read again")


def test_slow_views_give_what_they_gave_before_and_keep_what_they_worked_out(monkeypatch):
    bl = busy_lives()
    shown = companion.plain
    want = {"quality": shown(old_follower_quality(bl)), "topics": shown(old_chat_topics(bl, None)),
            "topics, compared": shown(old_chat_topics(bl[6:], bl[:6])), "few": shown(old_follower_quality(bl[:1])),
            "topics, none": shown(old_chat_topics([], None))}
    with monkeypatch.context() as m:                     # funnel and cohorts changed only in how they learn who was seen
        m.setattr(views, "_people", old_people)
        want["funnel"], want["cohorts"] = shown(views.funnel(bl)), shown(views.cohorts(bl))
    assert want["quality"]["tiles"] and want["topics"]["tables"][1]["rows"] and want["cohorts"]["tiles"] and want["funnel"]["tiles"]
    assert len(want["quality"]["tables"][0]["rows"]) >= 8 and any(r[2] for r in want["quality"]["tables"][0]["rows"])
    words = [r[0] for r in want["topics"]["tables"][0]["rows"]]
    assert "music" in words and "onlyme" in words and not any(w.startswith("mine") for w in words)

    def got(lives):
        return {"quality": shown(views.follower_quality(lives)), "topics": shown(views.chat_topics(lives, None)),
                "topics, compared": shown(views.chat_topics(lives[6:], lives[:6])), "few": shown(views.follower_quality(lives[:1])),
                "topics, none": shown(views.chat_topics([], None)), "funnel": shown(views.funnel(lives)), "cohorts": shown(views.cohorts(lives))}
    assert got(bl) == want                                # a hand-made live, nothing kept
    assert got(list(reversed(bl))) == want | {"topics, compared": shown(old_chat_topics(list(reversed(bl))[6:], list(reversed(bl))[:6])),
                                              "few": shown(old_follower_quality(bl[-1:])),
                                              "topics": shown(old_chat_topics(list(reversed(bl)), None))}
    kept = [dict(b, memo={}) for b in bl]                 # as hostdata hands them out
    assert got(kept) == want
    assert all({"people", "topics"} <= set(b["memo"]) for b in kept) and all("follow_keys" in b["memo"] for b in kept[:-1])
    for b in kept:
        b["events"] = ReadAgain([1])
    assert got(kept) == want                              # the second time nothing is gone through again
    with pytest.raises(TypeError):
        views._people(kept[0])["x"] = {}                  # and what is kept cannot be changed by a caller
    assert isinstance(views._follow_keys(kept[0]), frozenset)


def test_a_word_needs_two_people_across_the_whole_period():
    def live(i, lines):
        ev = [{"t": "comment", "ts": NOW - 9 * DAY + i * DAY + n, "user": u, "text": text} for n, (u, text) in enumerate(lines)]
        return {"start": NOW - 9 * DAY + i * DAY, "end": NOW - 9 * DAY + i * DAY + 600, "events": ev, "memo": {}, "a": {}}
    a, b, c = ({"id": str(i), "handle": f"w{i}.demo", "nickname": f"W{i}"} for i in (1, 2, 3))
    bl = [live(0, [(a, "pineapple pizza"), (a, "pineapple again"), (b, "pizza please")]),
          live(1, [(c, "pineapple forever"), (a, "solo solo solo")]), live(2, [(a, "solo again"), (None, "ghost"), (None, "ghost")])]
    for lives in (bl, [dict(x, memo=None) for x in bl]):
        v = views.chat_topics(lives, None)
        assert {r[0]: r[1] for r in v.tables[0].rows} == {"pineapple": 3, "pizza": 2} == \
               {r[0]: r[1] for r in old_chat_topics(lives, None).tables[0].rows}    # "again", "solo", "ghost": one person each
    assert [r[0] for r in views.chat_topics(bl[:1], None).tables[0].rows] == ["pizza"]      # in the first live alone, one person said it


# -- 5. folders are walked once, and give the same files ------------------------------------------------------
def old_folder_stats(folders):
    n = size = 0
    for root in folders:
        for f in Path(root).rglob("*"):
            try:
                if f.is_file():
                    n += 1
                    size += f.stat().st_size
            except OSError:
                pass
    return n, size


def test_folders_are_counted_and_listed_as_before(tmp_path):
    from tthostkit.ui.pages.library import listed
    root = tmp_path / "Data"
    made = {"Recordings/nova/a.mp4": 10, "Recordings/nova/b.TS": 0, "Recordings/orion/c.mkv": 7, "ChatLogs/nova/2026-01-01.jsonl": 300,
            "ChatLogs/nova/old/deep/er/x.JSONL": 5, "ChatLogs/orion/y.jsonl": 1, "top.txt": 3, ".hidden": 2,
            "Recordings/nova/sub.mp4/inside.mp4": 4, "Cache/play/p.bin": 99, "Cache/emotes/e.img": 1}
    for name, size in made.items():
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"z" * size)
    (root / "Empty" / "nested").mkdir(parents=True)
    assert paths.folder_stats([root]) == old_folder_stats([root]) == (len(made), sum(made.values()))
    assert paths.folder_stats([root / "Recordings", root / "ChatLogs", root / "missing", root / "top.txt"]) == \
        old_folder_stats([root / "Recordings", root / "ChatLogs", root / "missing", root / "top.txt"])
    assert sorted(p for p, _e in paths.walk(root)) == sorted(root.rglob("*")) and len(list(paths.walk(root))) == len(made) + 15
    same = (lambda a, b: a == b) if sys.version_info[:2] == (3, 12) else (lambda a, b: sorted(a) == sorted(b))
    assert same([p for p, _e in paths.walk(root)], list(root.rglob("*")))                   # and, on the Python the app ships with, in the same order
    assert all(e.stat().st_size == p.stat().st_size and e.stat().st_mtime == p.stat().st_mtime and e.is_file() == p.is_file()
               for p, e in paths.walk(root))
    assert list(paths.walk(root / "missing")) == [] and list(paths.walk(root / "top.txt")) == []
    files = [f for f in root.rglob("*") if f.is_file()]
    assert same(cleanup._files(root, None), files) and len(files) == len(made)
    assert same(cleanup._files(root / "Recordings", "nova"), [f for f in (root / "Recordings" / "nova").rglob("*") if f.is_file()])
    assert same(cleanup._files(root / "Recordings", None, (".mp4", ".ts")),
                [f for f in (root / "Recordings").rglob("*") if f.is_file() and f.suffix.lower() in (".mp4", ".ts")])
    assert cleanup._files(root / "Recordings", "..") == [] and cleanup._files(root / "missing", None) == []
    for pattern in ("*", "*.jsonl", "*.mp4"):
        assert same(listed(root, pattern), list(root.rglob(pattern)))
        assert listed(root / "missing", pattern) == []
    assert len(listed(root, "*.jsonl")) == (3 if os.name == "nt" else 2)                     # as rglob: any case on Windows


def test_storage_page_is_counted_once_a_minute(tmp_path, monkeypatch):
    api, _db, dp = make_api(tmp_path)
    (dp.recordings / "nova").mkdir(parents=True, exist_ok=True)
    (dp.recordings / "nova" / "a.mp4").write_bytes(b"x" * 50)
    first = api.storage()
    assert {r["label"]: (r["files"], r["bytes"]) for r in first["folders"]}["Recordings"] == (1, 50)
    (dp.recordings / "nova" / "b.mp4").write_bytes(b"x" * 20)
    walks = []
    real = paths.folder_stats
    monkeypatch.setattr(paths, "folder_stats", lambda f: (walks.append(1), real(f))[1])
    assert api.storage() == first and not walks                                            # asked again within the minute
    api._storage = (api._storage[0] - companion.STORAGE_KEEP - 1, first)                    # a minute later
    assert {r["label"]: (r["files"], r["bytes"]) for r in api.storage()["folders"]}["Recordings"] == (2, 70) and walks


# -- 6. the phone app's own files are packed once and not sent twice ------------------------------------------
@pytest.fixture()
def phone(tmp_path, monkeypatch):
    web = tmp_path / "web"
    web.mkdir()
    for f in ("index.html", "app.js", "app.css"):
        (web / f).write_bytes((companion.WEB / f).read_bytes())
    monkeypatch.setattr(companion, "WEB", web)
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    dp = s.data_paths().ensure()
    api = companion.Api(Database(dp.db), s, dp, PhoneEngine())
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    srv = companion.CompanionServer(port, api, KEY, host="127.0.0.1")
    assert srv.start()
    yield types.SimpleNamespace(port=port, web=web)
    srv.stop()


def test_the_apps_own_files_carry_a_tag_and_are_not_sent_again(phone, monkeypatch):
    packs = []
    real = gzip.compress
    monkeypatch.setattr(companion.gzip, "compress", lambda data, *a, **k: (packs.append(len(data)), real(data, *a, **k))[1])
    raw = (phone.web / "app.js").read_bytes()
    s, h, body = call(phone.port, "/app.js")
    assert s == 200 and body == raw and h["Cache-Control"] == "no-cache" and "Content-Encoding" not in h
    tag = h["ETag"]
    assert tag.startswith('"') and tag.endswith('"') and len(tag) > 10
    s, h2, body = call(phone.port, "/app.js", headers={"If-None-Match": tag})
    assert s == 304 and body == b"" and h2["ETag"] == tag and h2["Cache-Control"] == "no-cache" and "Content-Length" not in h2
    assert call(phone.port, "/app.js", headers={"If-None-Match": f'"other", W/{tag}'})[0] == 304
    assert call(phone.port, "/app.js", headers={"If-None-Match": '"something-else"'})[0] == 200
    s, h3, packed = call(phone.port, "/app.js", headers={"Accept-Encoding": "gzip"})
    assert s == 200 and h3["Content-Encoding"] == "gzip" and gzip.decompress(packed) == raw and h3["ETag"] == tag
    assert int(h3["Content-Length"]) == len(packed) < len(raw)
    for _ in range(3):
        call(phone.port, "/app.js", headers={"Accept-Encoding": "gzip"})
    assert packs.count(len(raw)) == 1                                    # packed once, however often it is asked for
    s, hc, css = call(phone.port, "/app.css")
    assert s == 200 and css == (phone.web / "app.css").read_bytes() and hc["ETag"] != tag
    s, hi, page = call(phone.port, "/")
    assert s == 200 and page == (phone.web / "index.html").read_bytes() and hi["Cache-Control"] == "no-store" and hi["ETag"]
    assert call(phone.port, "/index.html", headers={"If-None-Match": hi["ETag"]})[0] == 304
    assert call(phone.port, "/app.js", cookie="")[0] == 401               # still nothing without the key
    # an update of the app replaces the file: a new tag, and the browser that holds the old one gets the new file
    (phone.web / "app.js").write_bytes(raw + b"\n// a newer version\n")
    st = os.stat(phone.web / "app.js")
    os.utime(phone.web / "app.js", (st.st_atime, st.st_mtime + 3))
    s, h4, body = call(phone.port, "/app.js", headers={"If-None-Match": tag})
    assert s == 200 and body == raw + b"\n// a newer version\n" and h4["ETag"] != tag
    assert call(phone.port, "/app.js", headers={"If-None-Match": h4["ETag"]})[0] == 304


# -- 7. the indexes, on a new database and on an old one ------------------------------------------------------
NEW_INDEXES = {"ix_users_find", "ix_relations_seen", "ix_events_acc_kind", "ix_sightings_host", "ix_guests_host", "ix_posts_id"}


def plan(db, sql, args=()):
    return " | ".join(r[3] for r in db.q("EXPLAIN QUERY PLAN " + sql, args))


def test_the_new_indexes_are_there_and_are_used(tmp_path):
    fresh = Database(tmp_path / "new.sqlite3")
    old = tmp_path / "old.sqlite3"
    version_1(old)
    c = sqlite3.connect(old)
    assert not NEW_INDEXES & {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='index'")}
    c.close()
    upgraded = Database(old)
    assert dbm.SCHEMA_VERSION == 4 and set(dbm.MIGRATIONS) == {1, 2, 3}   # 3 -> 4 added comments and shares
    for db in (fresh, upgraded):
        assert db.schema_version() == 4
        assert NEW_INDEXES <= {r[0] for r in db.q("SELECT name FROM sqlite_master WHERE type='index'")}
        aid = db.add_account("orion")
        find = plan(db, "SELECT user_id, handle, nickname FROM users_cache WHERE handle LIKE ? OR nickname LIKE ? ORDER BY last_seen DESC LIMIT 30", ("%a%", "%a%"))
        assert "ix_users_find" in find and "TEMP B-TREE" not in find              # read newest first, no sorting of the whole table
        assert "ix_users_find" in plan(db, "DELETE FROM users_cache WHERE last_seen<?", (5,))   # clearing old viewers needs no index of its own
        page = plan(db, "SELECT * FROM relations WHERE account_id=? AND kind=? AND gone_ts IS NULL ORDER BY first_seen DESC, rowid DESC LIMIT ?", (aid, "followers", 2000))
        assert "ix_relations_seen" in page and "TEMP B-TREE" not in page
        assert "ix_events_acc_kind" in plan(db, "SELECT * FROM events WHERE ts>=? AND kind IN (?) AND account_id=? ORDER BY ts DESC, id DESC LIMIT ?", (0, "live_start", aid, 50))
        assert "ix_sightings_host" in plan(db, "DELETE FROM sightings WHERE host_handle=?", ("orion",))
        assert "ix_guests_host" in plan(db, "DELETE FROM guests WHERE host_handle=?", ("orion",))
        assert "ix_posts_id" in plan(db, "SELECT file_path FROM posts WHERE id=? AND downloaded=1", ("p1",))
    assert [a["handle"] for a in upgraded.accounts()] == ["nova", "orion"]         # and the old rows are all still there


def test_people_are_found_newest_first_with_the_index(tmp_path):
    db = Database(tmp_path / "a.sqlite3")
    c = db.conn()
    c.executemany("INSERT INTO users_cache(user_id, handle, nickname, avatar, last_seen) VALUES(?,?,?,?,?)",
                  [(str(i), f"fan{i}.demo", f"Fan {i}" if i % 3 else None, "", 1000 + (i * 37) % 500) for i in range(600)])
    c.commit()
    rows = db.q("SELECT user_id, handle, nickname FROM users_cache WHERE handle LIKE ? OR nickname LIKE ? ORDER BY last_seen DESC LIMIT 30", ("%n1%", "%an 1%"))
    want = sorted((r for r in c.execute("SELECT user_id, handle, nickname, last_seen FROM users_cache NOT INDEXED").fetchall()
                   if "an 1" in (r[2] or "").lower() or "n1" in r[1]), key=lambda r: -r[3])
    assert len(rows) == 30 and {r["user_id"] for r in rows} <= {r[0] for r in want}
    assert [1000 + (int(r["user_id"]) * 37) % 500 for r in rows] == [r[3] for r in want[:30]]


# -- 8. activity: the first page reads one page, and a search reads the newest rows only ---------------------
def test_the_first_page_of_activity_reads_one_page_and_names_every_kind(tmp_path, monkeypatch):
    api, db, _dp = make_api(tmp_path)
    nova, orion = db.add_account("nova"), db.add_account("orion")
    t0 = time.time() - 5000
    db.add_event("new_post", "Nova posted", "", nova, "nova", ts=t0)                       # the oldest row, and the only one of its kind
    db.add_event("guest_join", "A guest", "", orion, "orion", ts=t0 + 1)
    for i in range(70):
        db.add_event("live_start" if i % 2 else "live_end", f"Row {i}", "pineapple" if i == 3 else "", nova, "nova", ts=t0 + 10 + i)
    asked = []
    real = db.events
    monkeypatch.setattr(db, "events", lambda *a, **k: (asked.append((a, k)), real(*a, **k))[1])
    page = api.activity()
    distinct = sorted(r[0] for r in db.q("SELECT DISTINCT kind FROM events"))
    assert page["kinds"] == distinct == ["guest_join", "live_end", "live_start", "new_post"]
    assert len(page["events"]) == 60 and page["more"] is True and page["events"][0]["title"] == "Row 69"
    assert len(asked) == 1 and asked[0][0][4] == 61                                       # 61 rows, not 2,000
    last = page["events"][-1]["ts"]
    rest = api.activity(before=last)
    assert len(rest["events"]) == 12 and rest["more"] is False and rest["kinds"] == [] and rest["events"][-1]["title"] == "Nova posted"
    assert api.activity(limit=72)["more"] is False and api.activity(limit=71)["more"] is True
    assert api.activity(account_id=orion)["kinds"] == db.event_kinds(orion) == ["guest_join"]
    assert db.event_kinds(nova) == ["live_end", "live_start", "new_post"] and db.event_kinds(999) == []
    assert api.activity(kinds="live_start")["kinds"] == [] and len(api.activity(kinds="live_start", limit=200)["events"]) == 35
    found = api.activity(q="pineapple")
    assert [e["title"] for e in found["events"]] == ["Row 3"] and found["more"] is False and found["kinds"] == ["live_start"]
    assert Database(tmp_path / "empty.sqlite3").event_kinds() == []


def test_a_typed_search_reads_the_newest_rows_and_an_export_reads_them_all(tmp_path, monkeypatch):
    api, db, _dp = make_api(tmp_path)
    aid = db.add_account("nova")
    t0 = time.time() - 9000
    for i in range(50):
        db.add_event("live_start", f"Row {i}", "pineapple" if i in (2, 30, 47) else "plain", aid, "nova", ts=t0 + i)
    every = [r["title"] for r in db.events(search="pineapple")]
    assert every == ["Row 47", "Row 30", "Row 2"]                                          # an export: the whole table
    assert [r["title"] for r in db.events(search="pineapple", search_newest=20000)] == every
    assert [r["title"] for r in db.events(search="pineapple", search_newest=25)] == ["Row 47", "Row 30"]
    assert [r["title"] for r in db.events(search="pineapple", search_newest=25, before=t0 + 40)] == ["Row 30"]
    assert [r["title"] for r in db.events(search="pineapple", search_newest=3, account_id=aid, kinds=["live_start"])] == ["Row 47"]
    assert db.events(search="pineapple", search_newest=25, kinds=["live_end"]) == []
    assert len(db.events(search_newest=5)) == 50 and len(db.events(limit=7, search_newest=5)) == 7   # no text: nothing is cut short
    monkeypatch.setattr(companion, "SEARCH_NEWEST", 10)
    assert [e["title"] for e in api.search("pineapple")["events"]] == ["Row 47"]
    assert [e["title"] for e in api.activity(q="pineapple")["events"]] == ["Row 47"]
    assert dbm.SEARCH_NEWEST == 20000


# -- 9. the engine: the latest chat lines of a finished connection are let go ---------------------------------
def test_the_chat_lines_kept_for_a_live_go_when_its_connection_is_over(tmp_path, monkeypatch):
    from tests.test_engine_fixes import make_engine
    eng, _s, db, _dp, ids = make_engine(tmp_path, monkeypatch)
    acc = db.account(ids[0])
    emitted = []
    monkeypatch.setattr(eng, "check_now", lambda *a, **k: emitted.append(a))

    def session():
        return types.SimpleNamespace(session_id=None, users_seen={}, flushed_users=set(), stats=None)
    one, buf = session(), collections.deque(maxlen=2000)
    eng.sessions["nova"], eng.chat_buffers["nova"] = one, buf
    eng._on_live(one, acc, "comment", {"user": person(1), "text": "hello"}, buf)
    assert list(eng.chat_buffers["nova"]) == [("comment", {"user": person(1), "text": "hello"})]
    eng._on_live(one, acc, "closed", {"ended": False}, buf)
    assert "nova" not in eng.chat_buffers and "nova" not in eng.sessions and emitted           # gone with its session
    # a connection that was already replaced: its end must not take the new connection's lines away
    two, buf2 = session(), collections.deque(maxlen=2000)
    eng.sessions["nova"], eng.chat_buffers["nova"] = two, buf2
    eng._on_live(one, acc, "closed", {"ended": False}, buf)
    assert eng.chat_buffers["nova"] is buf2 and eng.sessions["nova"] is two


def test_the_live_library_is_loaded_off_the_loop(monkeypatch):
    import importlib
    import inspect
    from tthostkit import live, tiktok
    from tthostkit.engine import Engine
    src = inspect.getsource(live.LiveSession._connect_once)
    assert src.index('run_in_executor(None, importlib.import_module, "TikTokLive")') < src.index("from TikTokLive import")
    asked, threads = [], []
    real = importlib.import_module
    fake = types.ModuleType("TikTokLive")

    class Client:
        def __init__(self, **_k):
            self.web = types.SimpleNamespace(close=lambda: asyncio.sleep(0))

        async def is_live(self):
            return True
    fake.TikTokLiveClient = Client
    monkeypatch.setitem(__import__("sys").modules, "TikTokLive", fake)
    monkeypatch.setattr(importlib, "import_module",
                        lambda name, *a: (asked.append(name), threads.append(threading.current_thread()), real(name, *a))[2])
    monkeypatch.setattr(tiktok, "_live_library_loaded", False)

    async def go():
        me = threading.current_thread()
        c = tiktok.TikTokClient.__new__(tiktok.TikTokClient)
        c.proxy = ""
        assert await c.is_live("nova") is True and await c.is_live("nova") is True
        return me
    me = asyncio.run(go())
    assert asked == ["TikTokLive"] and threads[0] is not me                    # once, and on a helper thread
    eng = types.SimpleNamespace(_stopping=False)
    Engine._warm_live_library(eng)                                              # what the engine runs a few seconds after it starts
    assert asked == ["TikTokLive", "TikTokLive"]
    eng._stopping = True
    Engine._warm_live_library(eng)
    assert len(asked) == 2 and "threading.Timer(5.0, self._warm_live_library)" in inspect.getsource(Engine.start)


# -- the Analytics page: one store, no rebuild every minute, and reading off the window's thread --------------
@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def test_the_analytics_page_shows_the_same_views_and_reads_lives_off_the_windows_thread(app, tmp_path, monkeypatch):
    monkeypatch.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    monkeypatch.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp_path / "settings"))
    from tthostkit.engine import Engine
    from tthostkit.ui import theme
    from tthostkit.ui.main_window import MainWindow
    from tthostkit.ui.pages import insights as page_mod
    hostdata._CACHE.clear()
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "general.start_with_windows": False})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    aid = db.add_account("nova")
    rnd = random.Random(5)
    now = time.time()
    for i, ago in enumerate((20, 15, 11, 8, 5, 2)):
        start = now - ago * DAY
        add_session(db, aid, f"R{i}", start, start + 45 * 60, write_log(dp.chatlogs / "nova" / f"live{i}.jsonl", saved_live(i, start, rnd)))
    theme.apply(app, "dark")
    eng = Engine(s, db, dp)
    monkeypatch.setattr(eng.notifier, "notify", lambda *a, **k: "")
    w = MainWindow(app, s, db, eng)
    loop = asyncio.new_event_loop()
    th = threading.Thread(target=loop.run_forever, daemon=True)
    try:
        w.go("insights")
        page = w.page("insights")
        assert not hasattr(page, "_cache")                                     # the page's own second copy of every live is gone
        page.period.setCurrentIndex(page.period.findData("all"))
        builds = []
        real_funnel = views.funnel
        monkeypatch.setattr(views, "funnel", lambda bl: (builds.append(len(bl)), real_funnel(bl))[1])
        page.tab.set("funnel")
        page.refresh(force=True)                                               # the engine is not running: read here, as before
        assert builds == [6] and page.viewpanel._shown.key == "funnel"
        want = companion.view_json(real_funnel(hostdata.broadcasts(db, aid)))
        assert companion.view_json(page.viewpanel._shown) == want
        sig = page._sig
        monkeypatch.setattr(time, "time", lambda t=time.time: t() + 61)        # a minute later: nothing to work out again
        page.refresh()
        assert builds == [6] and page._sig == sig
        monkeypatch.undo()
        monkeypatch.setattr(views, "funnel", lambda bl: (builds.append(len(bl)), real_funnel(bl))[1])
        page.tab.set("overview")                                               # a view that reads the clock keeps the minute
        page.refresh(force=True)
        sig = page._sig
        monkeypatch.setattr(time, "time", lambda t=time.time: t() + 61)
        page.refresh()
        assert page._sig != sig
        monkeypatch.undo()
        for tab in ("broadcasts", "supporters", "times", "topics", "followers_back", "cohorts", "giving", "goals"):
            page.tab.set(tab)
            page.refresh(force=True)
        assert page.sup_rows and page.sup_rows == ins.supporters([hostdata.load_broadcast(b)[1] for b in page.blist[:200]])
        assert page._load(page.blist[0])[1] is hostdata.load_broadcast(page.blist[0])[1]
        # with the engine running, lives not yet read are read on a helper thread and the page says so meanwhile
        hostdata._CACHE.clear()
        monkeypatch.setattr(views, "funnel", lambda bl: (builds.append(len(bl)), real_funnel(bl))[1])
        monkeypatch.setattr(eng, "loop", loop)
        gate = threading.Event()
        real_ahead, where = hostdata.read_ahead, []
        monkeypatch.setattr(hostdata, "read_ahead", lambda bl, prepare=None: (gate.wait(20), where.append(threading.current_thread()),
                                                                              real_ahead(bl, prepare))[2])
        th.start()
        builds.clear()
        page._view_cache.clear()
        page.tab.set("funnel")
        page.refresh(force=True)
        assert page.viewpanel._shown.title == "Working…" and not builds and hostdata.unread(page.blist) == 6
        page.refresh()                                                         # a tick of the timer meanwhile starts nothing new
        gate.set()
        end = time.time() + 30
        while page.viewpanel._shown.title == "Working…" and time.time() < end:
            app.processEvents()
            time.sleep(0.02)
        assert builds == [6] and companion.view_json(page.viewpanel._shown) == want
        assert len(where) == 1 and where[0] is not threading.current_thread() and hostdata.unread(page.blist) == 0
        assert hostdata.unread(page.blist, "people") == 0 and hostdata.unread(page.blist, "topics") == 6
        assert page_mod.READ_AHEAD == 3 and page._reading is None
        # a view that counts every word of every comment: the lives are in memory, the counting is done there too
        page._view_cache.clear()
        page.tab.set("topics")
        page.refresh(force=True)
        assert page.viewpanel._shown.title == "Working…"
        end = time.time() + 30
        while page.viewpanel._shown.title == "Working…" and time.time() < end:
            app.processEvents()
            time.sleep(0.02)
        assert page.viewpanel._shown.key == "topics" and page.viewpanel._shown.tables and len(where) == 2
        assert hostdata.unread(page.blist, "topics") == 0 and page._reading is None
        page.refresh(force=True)                                               # everything is ready: shown at once
        assert page.viewpanel._shown.key == "topics" and len(where) == 2
    finally:
        monkeypatch.undo()
        loop.call_soon_threadsafe(loop.stop)
        if th.is_alive():
            th.join(5)
        for p in list(w.pages.values()):
            if hasattr(p, "shutdown"):
                p.shutdown()
        w.hide()
        w.deleteLater()
        app.processEvents()
        hostdata._CACHE.clear()
