"""Erasing one person on request: every place they are kept is cleaned, nobody else is touched, and they
are not written down again. All names here are made up."""
import json
import os
import sqlite3
import time

import pytest

from tthostkit import erase, hostdata, paths
from tthostkit.db import Database
from tthostkit.live import LiveSession

MAYA = {"id": "7001", "handle": "maya.demo", "nickname": "Maya"}
TWIN = {"id": "7002", "handle": "maya.two.demo", "nickname": "Maya"}   # another person with the same display name
LEO = {"id": "7003", "handle": "leo.demo", "nickname": "Leo"}
RIVAL = {"id": "7004", "handle": "rival.demo", "nickname": "Rival"}


def u(p, **more):
    return dict(p, followers=10, avatar="https://pictures.invalid/" + p["id"] + ".jpg", **more)


def lines_of(now):
    """One finished live as the app writes it: every shape a person can turn up in."""
    return [
        {"t": "connect", "ts": now, "room_id": "r1", "title": "Demo live"},
        {"t": "comment", "user": u(MAYA), "text": "hello from Maya", "emotes": [], "ts": now + 1},
        {"t": "comment", "user": u(TWIN), "text": "hello from the other Maya", "emotes": [], "ts": now + 2},
        {"t": "comment", "user": u(LEO), "text": "hi @maya.demo, good to see you ✨", "emotes": [], "ts": now + 3},
        {"t": "gift", "user": u(MAYA), "gift": "Rose", "count": 5, "diamonds": 5, "icon": "", "ts": now + 4, "mid": "m1"},
        {"t": "gift", "user": u(LEO), "gift": "Rose", "count": 1, "diamonds": 1, "icon": "", "ts": now + 5, "mid": "m2"},
        {"t": "follow", "user": u(MAYA), "ts": now + 6},
        {"t": "share", "user": u(MAYA), "ts": now + 7},
        {"t": "join", "user": u(MAYA), "ts": now + 8},
        {"t": "join", "user": u(TWIN), "ts": now + 9},
        {"t": "stats", "ts": now + 10, "viewers": 12, "likes": 40, "total_viewers": 30},
        {"t": "likes", "ts": now + 10, "by": [{"user": u(MAYA), "count": 9}, {"user": u(LEO), "count": 2}]},
        {"t": "likes", "ts": now + 11, "by": [{"user": u(MAYA), "count": 3}]},
        {"t": "rank", "ts": now + 12, "top": [u(MAYA, score=50), u(LEO, score=10)]},
        {"t": "guests", "ts": now + 13, "guests": [
            {"key": "user:7001", "id": "7001", "handle": "maya.demo", "nickname": "Maya", "avatar": "", "joined": now, "resolved": True, "initial": False},
            {"key": "user:7003", "id": "7003", "handle": "leo.demo", "nickname": "Leo", "avatar": "", "joined": now, "resolved": True, "initial": False}]},
        {"t": "scores", "ts": now + 14, "match_id": "1", "play_id": "2", "total": 30, "rows": [
            {"id": "7001", "handle": "maya.demo", "nickname": "Maya", "score": 20, "rank": 1, "host": False},
            {"id": "7003", "handle": "leo.demo", "nickname": "Leo", "score": 10, "rank": 2, "host": False}]},
        {"t": "battle", "ts": now + 15, "id": "b1", "status": "running", "start": now + 15, "duration": 300, "type": "1", "team": False,
         "sides": [{"id": "9000", "handle": "nova.demo", "nickname": "Nova", "score": 70, "mine": True, "team": False, "members": [],
                    "top": [{"id": "7001", "nickname": "Maya", "score": 40}, {"id": "7003", "nickname": "Leo", "score": 30}]},
                   {"id": "7004", "handle": "rival.demo", "nickname": "Rival", "score": 60, "mine": False, "team": False, "members": [], "top": []}]},
        {"t": "marker", "ts": now + 16, "note": "nice moment"},
        {"t": "people", "ts": now + 20, "rows": [
            {"user": u(MAYA), "comments": 1, "gifts": 5, "diamonds": 5, "likes": 12, "follows": 1, "shares": 1, "joins": 1, "first": now, "last": now + 9},
            {"user": u(TWIN), "comments": 1, "gifts": 0, "diamonds": 0, "likes": 0, "follows": 0, "shares": 0, "joins": 1, "first": now, "last": now + 9},
            {"user": u(LEO), "comments": 1, "gifts": 1, "diamonds": 1, "likes": 2, "follows": 0, "shares": 0, "joins": 0, "first": now, "last": now + 9}]},
    ]


def dump(recs, newline=b"\n"):
    return b"".join(json.dumps(r, ensure_ascii=False).encode("utf-8") + newline for r in recs)


def make(tmp_path):
    dp = paths.DataPaths(tmp_path / "data").ensure()
    db = Database(dp.db)
    aid = db.add_account("nova.demo")
    now = time.time() - 86400
    folder = dp.chatlogs / "nova.demo"
    folder.mkdir(parents=True)
    old = time.time() - 3600
    logs = {
        "one": folder / "2026-01-01_10-00-00.jsonl",      # written on Windows: lines end \r\n
        "two": folder / "2026-01-02_10-00-00.jsonl",      # lines end \n, and the last one was cut off by a crash
        "quiet": folder / "2026-01-03_10-00-00.jsonl",    # Maya was not there
    }
    starts = {"one": now, "two": now + 7200, "quiet": now + 14400}
    logs["one"].write_bytes(dump(lines_of(starts["one"]), b"\r\n"))
    logs["two"].write_bytes(dump(lines_of(starts["two"])) + b'{"t": "comment", "user": {"id": "7001", "han')
    logs["quiet"].write_bytes(dump([r for r in lines_of(starts["quiet"]) if "7001" not in json.dumps(r) and "maya.demo" not in json.dumps(r)]))
    for f in logs.values():
        os.utime(f, (old, old))
    for name, f in logs.items():
        sid = db.start_session(aid, "room-" + name, "Demo live", str(f))
        db.update_session(sid, started_ts=starts[name], ended_ts=starts[name] + 1000)
    for p in (MAYA, TWIN, LEO):
        db.cache_user(p["id"], p["handle"], p["nickname"], "https://pictures.invalid/x.jpg")
        db.add_sighting(1, "nova.demo", p["id"], p["handle"], p["nickname"], "comment", "hello")
        db.add_guest(1, "nova.demo", "user:" + p["id"], p["id"], p["handle"], p["nickname"])
        db.set_viewer_note(p["id"], "note about " + p["handle"])
        pic = dp.viewer_pic(p["id"])
        pic.parent.mkdir(parents=True, exist_ok=True)
        pic.write_bytes(b"jpg" + p["id"].encode())
        db.add_event("audience_spotted", f"{p['nickname']} commented in a live", "", aid, "nova.demo", data={"user": u(p), "kind": "comment"})
        db.add_event("guest_join", f"@{p['handle']} joined on screen", "", aid, "nova.demo",
                     data={"key": "user:" + p["id"], "id": p["id"], "handle": p["handle"], "nickname": p["nickname"]})
    db.merge_relations(aid, "followers", [{"id": p["id"], "handle": p["handle"], "nickname": p["nickname"]} for p in (MAYA, TWIN, LEO)], True)
    db.add_event("new_post", "A new post", "", aid, "nova.demo", data={"id": "7001999"})
    trig = dp.root / "Triggers" / "events.jsonl"
    trig.parent.mkdir()
    trig.write_bytes(dump([
        {"type": "gift_tier", "ts": now, "host": "nova.demo", "tier": 1, "diamonds": 5, "gift": "Rose", "count": 5, "user": {"handle": "maya.demo", "nickname": "Maya"}},
        {"type": "gift_tier", "ts": now, "host": "nova.demo", "tier": 1, "diamonds": 9, "gift": "Rose", "count": 9, "user": {"handle": "maya.two.demo", "nickname": "Maya"}}]))
    return dp, db, aid, logs, now


def raw_lines(path):
    return path.read_bytes().splitlines(keepends=True)


def rows(db, table, where="1=1", args=()):
    return db.one(f"SELECT COUNT(*) n FROM {table} WHERE {where}", args)["n"]


# -- preview -----------------------------------------------------------------------------------------
def test_preview_counts_everything_and_touches_nothing(tmp_path):
    dp, db, _aid, logs, _now = make(tmp_path)
    before = {f: (f.read_bytes(), f.stat().st_mtime_ns) for f in logs.values()}
    p = erase.preview(db, dp, MAYA)
    assert p["logs"] == 2 and p["open_logs"] == [] and p["failed"] == []
    assert p["chat"] == {"comments": 2, "gifts": 2, "diamonds": 10, "follows": 2, "shares": 2, "joins": 2, "other": 0, "mentions": 14}
    assert p["db"] == {"viewers": 1, "sightings": 1, "guests": 1, "relations": 1, "notes": 1, "activity": 2}
    assert p["pictures"] == 1 and p["triggers"] == 1 and not p["watched"] and not p["kept_out"]
    assert p["total"] == 10 + 14 + 7 + 1 + 1
    assert {f: (f.read_bytes(), f.stat().st_mtime_ns) for f in logs.values()} == before
    assert rows(db, "users_cache") == 3 and dp.viewer_pic("7001").exists()
    assert db.erased_marks()[1] == frozenset()
    text = "\n".join(erase.summary(p))
    assert "2 comments, 2 gifts, 2 follows, 2 shares, 2 joins (10 diamonds)" in text and "1 private note" in text and "2 lives" in text


# -- erase -------------------------------------------------------------------------------------------
def test_every_place_is_cleaned(tmp_path):
    dp, db, aid, logs, _now = make(tmp_path)
    done = erase.erase(db, dp, MAYA)
    assert done["total"] == 33 and done["kept_out"] and done["logs"] == 2
    for table in ("users_cache", "sightings", "guests", "relations"):
        assert rows(db, table, "user_id='7001'") == 0 and rows(db, table, "lower(handle)='maya.demo'") == 0, table
    assert db.viewer_note("7001") == ""
    assert not any("7001" in (r["data"] or "") and "7001999" not in r["data"] for r in db.q("SELECT data FROM events"))
    assert rows(db, "events", "kind='new_post'") == 1            # an entry that only looks alike (a post id) stays
    assert not dp.viewer_pic("7001").exists()
    for f in (logs["one"], logs["two"]):
        whole = [json.loads(x) for x in raw_lines(f) if x.strip().startswith(b"{") and x.strip().endswith(b"}")]
        text = json.dumps(whole)
        assert '"7001"' not in text and "user:7001" not in text and "hello from Maya" not in text
        assert sum(r["t"] == "comment" for r in whole) == 2 and sum(r["t"] == "gift" for r in whole) == 1
        assert not any(r["t"] in ("follow", "share") for r in whole)
        by = [r for r in whole if r["t"] == "likes"]
        assert len(by) == 1 and [x["user"]["id"] for x in by[0]["by"]] == ["7003"]          # a list left empty goes whole
        assert [x["id"] for r in whole if r["t"] == "rank" for x in r["top"]] == ["7003"]
        assert [x["id"] for r in whole if r["t"] == "guests" for x in r["guests"]] == ["7003"]
        assert [x["id"] for r in whole if r["t"] == "scores" for x in r["rows"]] == ["7003"]
        assert [x["user"]["id"] for r in whole if r["t"] == "people" for x in r["rows"]] == ["7002", "7003"]
        battle = next(r for r in whole if r["t"] == "battle")
        assert [x["id"] for x in battle["sides"][0]["top"]] == ["7003"] and battle["sides"][0]["score"] == 70
    trig = [json.loads(x) for x in raw_lines(dp.root / "Triggers" / "events.jsonl")]
    assert [t["user"]["handle"] for t in trig] == ["maya.two.demo"]
    # the others are all still there
    for p in (TWIN, LEO):
        assert rows(db, "users_cache", "user_id=?", (p["id"],)) == 1 and rows(db, "sightings", "user_id=?", (p["id"],)) == 1
        assert rows(db, "guests", "user_id=?", (p["id"],)) == 1 and rows(db, "relations", "user_id=?", (p["id"],)) == 1
        assert db.viewer_note(p["id"]) and dp.viewer_pic(p["id"]).read_bytes() == b"jpg" + p["id"].encode()
        assert rows(db, "events", "data LIKE ?", (f'%"{p["id"]}"%',)) == 2
    assert db.account(aid)["handle"] == "nova.demo" and rows(db, "live_sessions") == 3


def test_other_peoples_lines_stay_byte_for_byte(tmp_path):
    dp, db, _aid, logs, _now = make(tmp_path)
    before = {k: raw_lines(f) for k, f in logs.items()}
    stamp = {k: f.stat().st_mtime_ns for k, f in logs.items()}
    erase.erase(db, dp, MAYA)
    for k in ("one", "two"):
        after = raw_lines(logs[k])
        untouched = [x for x in before[k] if b"7001" not in x and b"maya.demo" not in x]
        assert [x for x in after if x in untouched] == untouched               # every one of them, in the same order
        assert logs[k].stat().st_mtime_ns != stamp[k]                          # the file is seen as changed
    one, two = raw_lines(logs["one"]), raw_lines(logs["two"])
    assert all(x.endswith(b"\r\n") for x in one) and not any(x.endswith(b"\r\n") for x in two)   # line ends kept as they were
    assert b"good to see you \xe2\x9c\xa8" in logs["one"].read_bytes()         # not re-encoded
    assert before["one"][3] in one                                             # Leo's line that only mentions her username
    assert two[-1] == b'{"t": "comment", "user": {"id": "7001", "han'          # a broken line is nobody's: left alone
    assert raw_lines(logs["quiet"]) == before["quiet"] and logs["quiet"].stat().st_mtime_ns == stamp["quiet"]


def test_a_second_run_finds_nothing_and_changes_nothing(tmp_path):
    dp, db, _aid, logs, _now = make(tmp_path)
    erase.erase(db, dp, MAYA)
    state = {f: (f.read_bytes(), f.stat().st_mtime_ns) for f in logs.values()}
    marks = db.erased_marks()
    again = erase.erase(db, dp, MAYA)
    assert again["total"] == 0 and again["logs"] == 0 and again["failed"] == [] and again["kept_out"]
    assert sum(again["db"].values()) == 0 and erase.summary(again) == []
    assert {f: (f.read_bytes(), f.stat().st_mtime_ns) for f in logs.values()} == state
    assert db.erased_marks() == marks                                           # she is on the list once, not twice


def test_a_live_that_is_still_on_is_skipped(tmp_path):
    dp, db, _aid, logs, _now = make(tmp_path)
    before = logs["two"].read_bytes()
    done = erase.erase(db, dp, MAYA, busy={str(logs["two"])})
    assert done["open_logs"] == [str(logs["two"])] and done["logs"] == 1 and logs["two"].read_bytes() == before
    assert done["chat"]["comments"] == 1                                        # only what was really removed is counted
    later = erase.erase(db, dp, MAYA)                                           # the live has ended: the rest goes now
    assert later["open_logs"] == [] and later["logs"] == 1 and b'"hello from Maya"' not in logs["two"].read_bytes()
    # a live the database still has as running is left alone too, whatever the caller says
    dp2, db2, _a, logs2, _n = make(tmp_path / "second")
    db2.x("UPDATE live_sessions SET ended_ts=NULL WHERE chatlog_path=?", (str(logs2["one"]),))
    kept = logs2["one"].read_bytes()
    assert erase.erase(db2, dp2, MAYA)["open_logs"] == [str(logs2["one"])] and logs2["one"].read_bytes() == kept


def test_a_log_written_to_meanwhile_is_left_for_later(tmp_path, monkeypatch):
    dp, db, _aid, logs, _now = make(tmp_path)
    real, wrote = erase.scrub, []

    def slow(rec, hit):
        if not wrote:  # a room writes a line to the first log while that log is being read
            with open(logs["one"], "ab") as fh:
                fh.write(b'{"t": "stats", "ts": 1}\r\n')
            wrote.append(1)
        return real(rec, hit)
    monkeypatch.setattr(erase, "scrub", slow)
    before = logs["one"].read_bytes()
    done = erase.erase(db, dp, MAYA)
    assert done["open_logs"] == [str(logs["one"])] and done["logs"] == 1 and done["failed"] == []
    assert logs["one"].read_bytes() == before + b'{"t": "stats", "ts": 1}\r\n'   # the new line was not lost


# -- who is who ----------------------------------------------------------------------------------------
def test_the_same_display_name_is_another_person(tmp_path):
    dp, db, _aid, logs, _now = make(tmp_path)
    erase.erase(db, dp, MAYA)
    text = logs["one"].read_bytes()
    assert b"hello from the other Maya" in text and text.count(b'"id": "7002"') == 3
    assert db.cached_user("7002")["nickname"] == "Maya" and not db.keeps_out("7002", "maya.two.demo")
    # a name alone is no way to pick a person
    with pytest.raises(ValueError):
        erase.erase(db, dp, {"nickname": "Maya"})
    assert db.cached_user("7002") is not None


def test_the_id_decides_and_the_username_is_only_a_fallback(tmp_path):
    dp, db, _aid, logs, now = make(tmp_path)
    extra = [
        {"t": "comment", "user": {"id": "8888", "handle": "maya.demo", "nickname": "New owner"}, "text": "took the old username", "ts": now + 30},
        {"t": "comment", "user": {"id": "", "handle": "Maya.Demo", "nickname": "Maya"}, "text": "a line saved without an id", "ts": now + 31},
        {"t": "comment", "user": {"id": "7001", "handle": "maya.renamed.demo", "nickname": "Maya"}, "text": "after she changed her username", "ts": now + 32},
    ]
    with open(logs["quiet"], "ab") as fh:
        fh.write(dump(extra))
    erase.erase(db, dp, MAYA)
    text = logs["quiet"].read_bytes()
    assert b"took the old username" in text                 # another id: another person, though the username matches
    assert b"a line saved without an id" not in text        # no id on the line: the username is all there is
    assert b"after she changed her username" not in text    # her id under any username
    who = erase.find(db, MAYA)
    assert who.hit("7001", "anything") and not who.hit("8888", "maya.demo") and who.hit("", "@Maya.Demo") and not who.hit("", "")
    assert db.keeps_out("7001", "x") and not db.keeps_out("8888", "maya.demo") and db.keeps_out("", "maya.demo")


def test_erasing_by_username_alone(tmp_path):
    dp, db, _aid, logs, _now = make(tmp_path)
    # the database knows one id for the username: it is taken up, so her lines under that id go too
    done = erase.erase(db, dp, {"handle": "@Maya.Demo"})
    assert done["person"]["id"] == "7001" and done["db"]["viewers"] == 1 and not dp.viewer_pic("7001").exists()
    assert b"hello from Maya" not in logs["one"].read_bytes() and db.keeps_out("7001")
    # nothing known about the username: the lines that carry it go, and the username itself is kept out
    with open(logs["quiet"], "ab") as fh:
        fh.write(dump([{"t": "comment", "user": {"id": "5555", "handle": "kai.demo", "nickname": "Kai"}, "text": "hi", "ts": 5}]))
    done = erase.erase(db, dp, {"handle": "kai.demo"})
    assert done["chat"]["comments"] == 1 and db.keeps_out("5555", "kai.demo") and db.keeps_out("", "kai.demo")
    assert not db.keeps_out("5555", "someone.else.demo")


def test_a_rival_host_keeps_the_score_and_loses_the_name(tmp_path):
    dp, db, _aid, logs, _now = make(tmp_path)
    erase.erase(db, dp, RIVAL)
    battle = next(json.loads(x) for x in raw_lines(logs["one"]) if b'"battle"' in x)
    assert battle["sides"][1] == {"id": erase.GONE, "handle": "", "nickname": "", "score": 60, "mine": False, "team": False,
                                  "members": [], "top": []}
    assert battle["sides"][0]["nickname"] == "Nova"
    team = {"t": "battle", "ts": 1, "sides": [{"id": "team:2", "team": True, "handle": "", "nickname": "Rival & Leo", "score": 9, "top": [],
                                               "members": [dict(RIVAL, score=4), dict(LEO, score=5)]}]}
    new, why = erase.scrub(team, erase.find(db, RIVAL).hit)
    assert why == "listed" and new["sides"][0]["nickname"] == "Host & Leo" and new["sides"][0]["members"][0]["id"] == erase.GONE
    assert team["sides"][0]["members"][0]["id"] == "7004"                       # the line given is not changed
    same, why = erase.scrub(team, erase.find(db, MAYA).hit)
    assert same is team and why == ""


def test_an_account_that_is_watched_is_not_erased_here(tmp_path):
    dp, db, _aid, _logs, _now = make(tmp_path)
    assert erase.preview(db, dp, {"handle": "nova.demo"})["watched"]
    with pytest.raises(ValueError):
        erase.erase(db, dp, {"handle": "nova.demo"})
    assert db.account(handle="nova.demo") is not None and db.erased_marks()[1] == frozenset()


# -- the rewrite ---------------------------------------------------------------------------------------
def leftovers(root):
    return [f for f, _e in paths.walk(root) if f.name.endswith(erase.TEMP_SUFFIX)
            or ("Backups" in f.parts and f.name.endswith((".part", "-wal", "-shm", "-journal")))]


def test_no_temporary_file_is_left(tmp_path):
    dp, db, _aid, _logs, _now = make(tmp_path)
    db.daily_backup(dp.root / "Backups")
    erase.erase(db, dp, MAYA)
    assert leftovers(dp.root) == []


def test_a_log_that_cannot_be_swapped_stays_whole(tmp_path, monkeypatch):
    dp, db, _aid, logs, _now = make(tmp_path)
    before = {f: f.read_bytes() for f in logs.values()}
    monkeypatch.setattr(erase.time, "sleep", lambda _s: None)

    def held(_src, _dst):
        raise PermissionError("in use")
    monkeypatch.setattr(erase.os, "replace", held)
    done = erase.erase(db, dp, MAYA)
    assert sorted(done["failed"]) == sorted([str(logs["one"]), str(logs["two"]), str(dp.root / "Triggers" / "events.jsonl")])
    assert done["logs"] == 0 and done["chat"]["comments"] == 0
    assert {f: f.read_bytes() for f in logs.values()} == before and leftovers(dp.root) == []
    monkeypatch.undo()
    assert erase.erase(db, dp, MAYA)["logs"] == 2                               # the next run finishes the job


def test_the_database_part_is_all_or_nothing(tmp_path, monkeypatch):
    dp, db, _aid, _logs, _now = make(tmp_path)

    def broken(_c, _who):
        raise sqlite3.OperationalError("disk full")
    monkeypatch.setattr(erase, "_remember", broken)
    with pytest.raises(sqlite3.OperationalError):
        erase.erase(db, dp, MAYA)
    assert rows(db, "users_cache", "user_id='7001'") == 1 and rows(db, "sightings", "user_id='7001'") == 1
    assert db.viewer_note("7001") and rows(db, "relations", "user_id='7001'") == 1
    db.add_event("note", "the next writer is not held up")                       # the write lock was given back


def test_a_trigger_line_the_engine_writes_during_the_rewrite_is_not_lost(tmp_path, monkeypatch):
    import collections
    import threading
    import types
    from tthostkit.engine_services import ServicesMixin
    dp, db, _aid, _logs, _now = make(tmp_path)
    trig = dp.root / "Triggers" / "events.jsonl"
    engine = types.SimpleNamespace(_recent_gifts={}, dp=dp, overlay=None, settings={"trigger.enabled": True, "trigger.tiers": "100"})
    gift = {"user": {"id": "7009", "handle": "zoe.demo", "nickname": "Zoe"}, "gift": "Galaxy", "count": 1, "diamonds": 1000}
    writers = []
    real = erase._replace

    def slow(path, lines):
        if path == trig:   # the engine gets a gift between the read of the file and the swap
            t = threading.Thread(target=ServicesMixin._gift_seen, args=(engine, "nova.demo", gift))
            t.start()
            t.join(0.4)
            writers.append(t)
        return real(path, lines)
    monkeypatch.setattr(erase, "_replace", slow)
    done = erase.erase(db, dp, MAYA)
    writers[0].join(5)
    assert done["triggers"] == 1 and str(trig) not in done["failed"]
    kept = [json.loads(x) for x in raw_lines(trig)]                              # every line whole, none lost
    assert [r["user"]["handle"] for r in kept] == ["maya.two.demo", "zoe.demo"]
    assert collections.Counter(type(r) for r in kept) == {dict: 2}


# -- the copies of the database --------------------------------------------------------------------------
def test_the_copies_of_the_database_are_cleaned_too(tmp_path):
    dp, db, _aid, _logs, _now = make(tmp_path)
    copy = db.daily_backup(dp.root / "Backups")
    before_upgrade = db.copy_to(dp.db.with_name(dp.db.stem + ".before-v3.sqlite3"))
    assert erase.preview(db, dp, MAYA)["backups"] == 2
    done = erase.erase(db, dp, MAYA)
    assert done["backups"] == 2 and done["backups_failed"] == []
    for f in (copy, before_upgrade):
        old = Database(f)
        assert rows(old, "users_cache", "user_id='7001'") == 0 and rows(old, "relations", "user_id='7001'") == 0
        assert rows(old, "users_cache") == 2 and old.viewer_note("7001") == "" and old.viewer_note("7003")
        assert old.keeps_out("7001") and not old.keeps_out("7002")              # put back, it still does not store her
        old.close()
    assert erase.erase(db, dp, MAYA)["backups"] == 0
    (dp.root / "Backups" / "tiktokwatch-2020-01-01.sqlite3").write_bytes(b"not a database")
    assert len(erase.erase(db, dp, LEO)["backups_failed"]) == 1                 # said, and the rest still done
    assert db.cached_user("7003") is None


def test_the_copies_an_import_leaves_in_backups_are_cleaned_too(tmp_path):
    dp, db, _aid, _logs, _now = make(tmp_path)
    folder = dp.root / "Backups"
    before_import = db.copy_to(folder / (dp.db.stem + ".before-import-2026-01-05_10-00-00.sqlite3"))   # transfer.import_bundle
    replaced = db.copy_to(folder / (dp.db.stem + ".replaced-2026-01-05_10-00-09" + dp.db.suffix))      # transfer.apply_pending
    assert erase.preview(db, dp, MAYA)["backups"] == 2
    done = erase.erase(db, dp, MAYA)
    assert done["backups"] == 2 and done["backups_failed"] == []
    for f in (before_import, replaced):
        old = Database(f)
        assert rows(old, "users_cache", "user_id='7001'") == 0 and rows(old, "sightings", "user_id='7001'") == 0
        assert old.viewer_note("7001") == "" and old.viewer_note("7003") and rows(old, "users_cache") == 2
        assert old.keeps_out("7001") and not old.keeps_out("7002")
        old.close()


# -- not stored again --------------------------------------------------------------------------------------
def test_an_erased_person_is_not_written_to_the_database_again(tmp_path):
    dp, db, aid, _logs, _now = make(tmp_path)
    erase.erase(db, dp, MAYA)
    db.cache_user("7001", "maya.demo", "Maya")
    db.cache_users([("7001", "maya.demo", "Maya", ""), ("7009", "zoe.demo", "Zoe", "")])
    assert db.add_sighting(1, "nova.demo", "7001", "maya.demo", "Maya", "comment", "back again") == 0
    assert db.add_guest(1, "nova.demo", "user:7001", "7001", "", "") == 0
    added, _gone = db.merge_relations(aid, "followers", [{"id": "7001", "handle": "maya.demo"}, {"id": "7003", "handle": "leo.demo"},
                                                         {"id": "7009", "handle": "zoe.demo"}], True)
    assert added == 1
    for table in ("users_cache", "sightings", "guests", "relations"):
        assert rows(db, table, "user_id='7001'") == 0, table
    assert db.cached_user("7009") is not None and rows(db, "relations", "user_id='7009'") == 1
    assert rows(db, "relations", "user_id='7002' AND gone_ts IS NOT NULL") == 1    # the list still works as before for the others


def test_the_list_holds_no_id_and_no_name(tmp_path):
    dp, db, _aid, _logs, _now = make(tmp_path)
    erase.erase(db, dp, MAYA)
    held = " ".join(r["value"] for r in db.q("SELECT value FROM meta WHERE key IN ('erase_salt', 'erased_people')"))
    assert "7001" not in held and "maya" not in held.lower() and len(json.loads(db.one("SELECT value FROM meta WHERE key='erased_people'")["value"])) == 2
    again = Database(dp.db)                                                      # the list is in the database: it is there after a restart
    assert again.keeps_out("7001") and erase.on_list(again, MAYA) and not erase.on_list(again, LEO)
    again.close()


def test_a_new_live_leaves_an_erased_person_out_of_its_log(tmp_path):
    dp, db, _aid, _logs, now = make(tmp_path)
    erase.erase(db, dp, MAYA)
    log = dp.chatlogs / "nova.demo" / "2026-02-01_10-00-00.jsonl"
    sess = LiveSession("nova.demo", 1, lambda _k, _p: None, chatlog=log)
    sess.keep_out = erase.guard(db)
    sess._fh = open(log, "a", encoding="utf-8")
    shared = lines_of(now)
    for rec in shared:
        sess._log(rec)
    sess._fh.close()
    text = log.read_text(encoding="utf-8")
    assert "7001" not in text and "maya.demo, good to see you" in text and "hello from the other Maya" in text
    written = [json.loads(x) for x in text.splitlines()]
    assert [r["t"] for r in written].count("comment") == 2 and len(written) == len(shared) - 6
    assert len(shared[14]["guests"]) == 2                                        # what the room holds in memory is not changed
    # what the room reports is not turned into database rows, alerts or pictures either
    assert erase.holds_back(db, {"user": u(MAYA), "text": "hi"}) and erase.holds_back(db, {"guest": {"key": "user:7001", "id": "7001"}})
    assert not erase.holds_back(db, {"user": u(TWIN)}) and not erase.holds_back(db, {"viewers": 3, "guests": []})
    assert not erase.holds_back(db, {"user": None}) and not erase.holds_back(db, None)


def test_nothing_is_held_back_while_nobody_was_erased(tmp_path):
    _dp, db, _aid, _logs, now = make(tmp_path)
    keep = erase.guard(db)
    for rec in lines_of(now):
        assert keep(rec) is rec
    assert not erase.holds_back(db, {"user": u(MAYA)}) and not db.keeps_out("7001", "maya.demo")


def test_storing_someone_again(tmp_path):
    dp, db, _aid, _logs, _now = make(tmp_path)
    erase.erase(db, dp, MAYA)
    erase.erase(db, dp, LEO)
    assert erase.allow_again(db, MAYA) and not erase.allow_again(db, MAYA)
    assert not db.keeps_out("7001", "maya.demo") and db.keeps_out("7003")
    db.cache_user("7001", "maya.demo", "Maya")
    assert db.cached_user("7001") is not None and db.cached_user("7003") is None
    done = erase.erase(db, dp, TWIN, remember=False)                             # erased once, without the list
    assert done["db"]["viewers"] == 1 and not done["kept_out"] and not db.keeps_out("7002")


# -- settings and memory -------------------------------------------------------------------------------------
class FakeSettings(dict):
    def set_many(self, values):
        self.update(values)


def test_the_spot_list_and_exports(tmp_path):
    dp, db, _aid, _logs, _now = make(tmp_path)
    s = FakeSettings({"audience.extra_handles": "@Maya.Demo, leo.demo"})
    folder = dp.exports / "nova.demo"
    folder.mkdir(parents=True)
    (folder / "supporters.csv").write_text("Username,Name\nmaya.demo,Maya\nleo.demo,Leo\n", encoding="utf-8-sig")
    (folder / "others.csv").write_text("Username,Name\nmaya.demo.fans,Fans\nnotmaya.demo,Other\n", encoding="utf-8")
    p = erase.preview(db, dp, MAYA, settings=s)
    assert p["spot_list"] and s["audience.extra_handles"] == "@Maya.Demo, leo.demo"
    assert p["exports"] == [str(folder / "supporters.csv")]
    done = erase.erase(db, dp, MAYA, settings=s)
    assert done["spot_list"] and s["audience.extra_handles"] == "leo.demo"
    assert (folder / "supporters.csv").exists() and done["exports"] == [str(folder / "supporters.csv")]   # told, never deleted


def test_what_was_read_into_memory_is_let_go(tmp_path):
    dp, db, _aid, _logs, _now = make(tmp_path)
    hostdata._CACHE.clear()
    bl = hostdata.grouped(db)
    before = hostdata.supporters(hostdata.broadcasts(db, 1))
    assert any(r.get("id") == "7001" for r in before) and len(hostdata._CACHE) == len(bl) > 0
    erase.erase(db, dp, MAYA)
    assert len(hostdata._CACHE) == 0 and hostdata._SUPPORTERS == []
    after = hostdata.supporters(hostdata.broadcasts(db, 1))
    assert after and not any(r.get("id") == "7001" for r in after)

    class Engine:
        chat_buffers = {"nova.demo": __import__("collections").deque([("comment", {"user": u(LEO)}), ("gift", {"user": u(LEO)})])}
        _recent_gifts = {"nova.demo": __import__("collections").deque([{"user": u(LEO), "gift": "Rose"}, {"user": u(TWIN), "gift": "Rose"}])}
    erase.forget_in_engine(Engine, db, LEO)
    assert list(Engine.chat_buffers["nova.demo"]) == [] and [g["user"]["id"] for g in Engine._recent_gifts["nova.demo"]] == ["7002"]
    hostdata._CACHE.clear()

def test_the_kept_summary_of_a_rewritten_log_goes(tmp_path):
    summaries = pytest.importorskip("tthostkit.summaries")
    from tthostkit import insights
    dp, db, _aid, logs, now = make(tmp_path)
    folder = dp.cache / "summaries"
    for name in ("one", "quiet"):
        st = summaries.stamp([str(logs[name])])
        assert summaries.write(folder, st, insights.load_events([str(logs[name])], slim=True), now, now + 1000, None)
    assert len(list(folder.glob("*" + summaries.SUFFIX))) == 2
    erase.erase(db, dp, MAYA)
    left = list(folder.glob("*"))
    assert left == [summaries.path_for(folder, [str(logs["quiet"])])]             # the live she was not in keeps its summary


# -- the window ------------------------------------------------------------------------------------------------
class _Signal:
    def __init__(self):
        self.sent = 0

    def emit(self, *_a):
        self.sent += 1


def _window(tmp_path):
    from PySide6.QtWidgets import QApplication, QWidget
    app = QApplication.instance() or QApplication([])
    dp, db, _aid, logs, _now = make(tmp_path)

    class Engine:
        accounts_changed = _Signal()
        chat_buffers: dict = {}
        _recent_gifts: dict = {}
        busy: set = set()

        def busy_files(self):
            return set(self.busy)

    class Win(QWidget):
        def toast(self, text, tone="neutral"):
            self.toasts.append((text, tone))

        def page(self, _name):
            return None

        def browse(self, _handle):
            pass
    win = Win()
    win.db, win.engine, win.settings, win.toasts = db, Engine(), FakeSettings(), []
    win.engine.dp = dp
    return app, win, dp, db, logs


def _until(app, done, seconds=30.0):
    end = time.time() + seconds
    while time.time() < end and not done():
        app.processEvents()
        time.sleep(0.01)
    app.processEvents()
    return done()


def test_the_person_menu_offers_it_except_for_a_watched_account(tmp_path):
    from tthostkit.ui import people
    _app, win, _dp, db, _logs = _window(tmp_path)
    texts = [a.text() for a in people.build_menu(win, win, MAYA).actions()]
    assert "Erase this person's data…" in texts and "Store this person's data again…" not in texts
    assert texts.index("Erase this person's data…") > texts.index("Start watching this account")   # last, after a separator
    assert "Erase this person's data…" not in [a.text() for a in people.build_menu(win, win, {"handle": "nova.demo"}).actions()]
    assert "Erase this person's data…" not in [a.text() for a in people.build_menu(win, win, {"nickname": "Maya"}).actions()]
    erase.erase(db, win.engine.dp, MAYA)
    assert "Store this person's data again…" in [a.text() for a in people.build_menu(win, win, MAYA).actions()]
    win.deleteLater()


def test_the_window_counts_first_and_erases_off_the_screen_thread(tmp_path):
    import threading

    from PySide6.QtCore import Qt

    from tthostkit.ui import erase as ui
    app, win, dp, db, logs = _window(tmp_path)
    win.engine.busy = {str(logs["two"])}
    seen = []
    real = erase.erase

    def spy(*a, **k):
        seen.append(threading.current_thread() is threading.main_thread())
        return real(*a, **k)
    d = ui.EraseDialog(win, None, MAYA)
    d.setAttribute(Qt.WA_DontShowOnScreen)
    d.show()
    assert not d.go.isEnabled() and d.lines.text() == "Counting…"                # nothing can be erased before the count is in
    assert _until(app, lambda: d.found is not None)
    assert d.go.isEnabled() and "1 comment, 1 gift" in d.lines.text() and "1 private note" in d.lines.text()
    assert "One live is still on; erase again after it ends." in d.warn.text() and "recordings" in d.kept.text()
    assert db.cached_user("7001") is not None                                    # looking has removed nothing
    erase.erase = spy
    try:
        d.go.click()
        assert _until(app, lambda: d.go.isHidden())
    finally:
        erase.erase = real
    assert seen == [False]
    assert db.cached_user("7001") is None and db.keeps_out("7001") and not dp.viewer_pic("7001").exists()
    assert d.lines.text().startswith("Erased:") and "They will not be stored again." in d.lines.text()
    assert "One live is still on" in d.warn.text() and win.toasts[-1][1] == "danger" and win.engine.accounts_changed.sent >= 1
    note = db.q("SELECT title, body, data FROM events WHERE kind='cleanup'")
    assert len(note) == 1 and "maya" not in (note[0]["title"] + note[0]["body"] + note[0]["data"]).lower() and "7001" not in note[0]["body"]
    d.close()
    w = ui.EraseDialog(win, None, {"handle": "nova.demo"})
    w.setAttribute(Qt.WA_DontShowOnScreen)
    w.show()
    assert _until(app, lambda: w.found is not None)
    assert not w.go.isEnabled() and "remove the account" in w.lines.text()
    w.close()
    win.deleteLater()
