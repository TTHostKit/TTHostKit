"""Recording status: armed or not, missed lives and their reasons, "Keep for ever" under every clean-up
path, clean-up safety, and one recording sent to a paired phone."""
import http.client
import os
import threading
import time
import types

import pytest

from tthostkit import cleanup, companion, paths, recstatus, shrink
from tthostkit.db import Database
from tthostkit.settings_schema import EVENT_HELP, EVENT_KINDS, FIELDS, HELP, defaults

DAY = 86400.0


class Settings:
    def __init__(self, **over):
        self.v = {**defaults(), **{k.replace("__", "."): v for k, v in over.items()}}

    def get(self, key, overrides=None):
        if overrides and key in overrides:
            return overrides[key]
        return self.v.get(key)


class Engine:
    """As much of the engine as recording status looks at."""

    def __init__(self, db, dp, settings):
        self.db, self.dp, self.settings = db, dp, settings
        self.paused = self.offline = self._stopping = False
        self.limit_until = 0.0
        self.recorders, self.events, self.companion = {}, [], None

    def who(self, acc, handle=""):
        return f"@{(acc or {}).get('handle') or handle}"

    def emit_event(self, kind, title, body="", acc=None, url="", data=None, **_k):
        self.events.append((kind, title, body))


def make(tmp_path, **settings):
    dp = paths.DataPaths(tmp_path / "data").ensure()
    dp.clips.mkdir(parents=True, exist_ok=True)
    db = Database(dp.db)
    recstatus._disk_probe.clear()
    recstatus._ffmpeg_probe.clear()
    return dp, db, Engine(db, dp, Settings(**settings))


def put(folder, name, age_days=0.0, size=1000, now=None):
    folder.mkdir(parents=True, exist_ok=True)
    p = folder / name
    p.write_bytes(b"x" * size)
    t = (now or time.time()) - age_days * DAY
    os.utime(p, (t, t))
    return p


def stamp(ts):
    return time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(ts))


# -- settings and tables ---------------------------------------------------------------------------
def test_the_new_setting_event_and_tables_are_there(tmp_path):
    assert "missed_live" in dict(EVENT_KINDS) and 0 < len(EVENT_HELP["missed_live"]) <= 140
    assert FIELDS["live.disk_warn_gb"].default == 10.0 and 0 < len(HELP["live.disk_warn_gb"]) <= 140
    assert FIELDS["notify.ev.missed_live.toast"].default is True
    dp, db, _e = make(tmp_path)
    assert {r["name"] for r in db.q("SELECT name FROM sqlite_master WHERE type='table'")} >= {"missed_lives", "kept_files"}
    db.close()
    again = Database(dp.db)   # opened a second time: the tables are simply there
    assert recstatus.missed(again) == [] and recstatus.kept(again) == set()


# -- keep for ever ---------------------------------------------------------------------------------
def test_kept_marks_are_stored_relative_and_found_however_the_path_is_written(tmp_path):
    dp, db, _e = make(tmp_path)
    f = put(dp.recordings / "nova.demo", "nova.demo_2026-01-02_20-00-00.mp4")
    outside = put(tmp_path / "elsewhere", "clip.mp4")
    assert not recstatus.is_kept(db, f)
    recstatus.set_kept(db, f, True)
    recstatus.set_kept(db, f, True)                                  # twice is once
    recstatus.set_kept(db, outside, True)
    stored = sorted(r["path"] for r in db.q("SELECT path FROM kept_files"))
    assert "Recordings/nova.demo/nova.demo_2026-01-02_20-00-00.mp4" in stored and len(stored) == 2
    assert recstatus.is_kept(db, f) and recstatus.is_kept(db, str(f).replace("\\", "/")) and recstatus.is_kept(db, outside)
    k = recstatus.kept(db)
    assert str(f) in k and f in k and len(k) == 2 and "nonsense" not in k and None not in k
    if os.name == "nt":
        assert recstatus.is_kept(db, str(f).upper()) and str(f).upper() in k
    assert recstatus.kept_under(db, [dp.recordings]) == [str(f)]
    recstatus.set_kept(db, f, False)
    assert not recstatus.is_kept(db, f) and recstatus.is_kept(db, outside)


def test_a_moved_data_folder_keeps_its_marks(tmp_path):
    dp, db, _e = make(tmp_path)
    f = put(dp.recordings / "nova.demo", "nova.demo_2026-01-02_20-00-00.mp4")
    recstatus.set_kept(db, f, True)
    db.close()
    os.rename(tmp_path / "data", tmp_path / "moved")
    dp2 = paths.DataPaths(tmp_path / "moved")
    db2 = Database(dp2.db)
    assert recstatus.is_kept(db2, dp2.recordings / "nova.demo" / f.name)
    assert str(dp2.recordings / "nova.demo" / f.name) in recstatus.kept(db2)


def library(tmp_path):
    """Old files of every kind for one account; one recording is kept, with the chat log of its live."""
    dp, db, e = make(tmp_path)
    now = time.time()
    aid = db.add_account("nova.demo")
    live = now - 40 * DAY
    f = {
        "kept": put(dp.recordings / "nova.demo", f"nova.demo_{stamp(live)}.mp4", 40, 5000, now),
        "part2": put(dp.recordings / "nova.demo", f"nova.demo_{stamp(live + 1800)}.mp4", 40, 4000, now),
        "plain": put(dp.recordings / "nova.demo", f"nova.demo_{stamp(now - 60 * DAY)}.mp4", 60, 3000, now),
        "kept_log": put(dp.chatlogs / "nova.demo", f"{stamp(live)}.jsonl", 40, 100, now),
        "plain_log": put(dp.chatlogs / "nova.demo", f"{stamp(now - 60 * DAY)}.jsonl", 60, 100, now),
        "clip": put(dp.clips / "nova.demo", "best.mp4", 50, 700, now),
        "kept_clip": put(dp.clips / "nova.demo", "wedding.mp4", 50, 800, now),
    }
    f["thumb"] = put(dp.cache / "thumbs", f["kept"].stem + ".jpg", 90, 50, now)
    f["other_thumb"] = put(dp.cache / "thumbs", "7300000000000000001.jpg", 90, 50, now)
    sid = db.start_session(aid, "room1", "t", str(f["kept_log"]))
    db.x("UPDATE live_sessions SET started_ts=?, ended_ts=?, recording_path=? WHERE id=?", (live, live + 3600, str(f["part2"]), sid))
    sid2 = db.start_session(aid, "room0", "t", str(f["plain_log"]))
    db.x("UPDATE live_sessions SET started_ts=?, ended_ts=? WHERE id=?", (now - 60 * DAY, now - 60 * DAY + 600, sid2))
    recstatus.set_kept(db, f["kept"], True)
    recstatus.set_kept(db, f["kept_clip"], True)
    return dp, db, e, f, now, aid


def bin_it(binned):
    return lambda p: (binned.append(p), os.remove(p))[0] is None


def test_the_age_rule_never_removes_a_kept_recording_its_chat_log_or_its_picture(tmp_path):
    dp, db, _e, f, now, _aid = library(tmp_path)
    rule = {"recordings": 30, "chatlogs": 30, "clips": 30, "cache": 30}
    pl = cleanup.plan(dp, db, rule, now=now)
    assert {x.name for x in pl["recordings"]["files"]} == {f["part2"].name, f["plain"].name}
    assert pl["chatlogs"]["files"] == [f["plain_log"]] and pl["clips"]["files"] == [f["clip"]]
    assert pl["cache"]["files"] == [f["other_thumb"]]
    assert pl.kept == {"recordings": (1, 5000), "chatlogs": (1, 100), "clips": (1, 800), "cache": (1, 50)}   # the preview can say so
    assert pl.kept_total() == (4, 5950) and pl.incomplete == []
    binned = []
    done = cleanup.apply(pl, db, bin_it(binned))
    assert done["files"] == 5 and done["kept"] == 0 and not done["failed"]
    for name in ("kept", "kept_log", "kept_clip", "thumb"):
        assert f[name].exists(), name
    for name in ("part2", "plain", "plain_log", "clip", "other_thumb"):
        assert not f[name].exists(), name
    s = db.one("SELECT chatlog_path FROM live_sessions WHERE room_id='room1'")
    assert s["chatlog_path"] == str(f["kept_log"])                      # the kept live still has its chat


def test_the_size_cap_never_removes_a_kept_recording_and_does_not_count_it(tmp_path):
    dp, db, _e, f, now, _aid = library(tmp_path)
    # 12,000 bytes of recordings, 5,000 of them kept: the other 7,000 must fit in 4,500, so only the oldest goes
    pl = cleanup.plan(dp, db, {}, max_recordings_gb=4500 / cleanup.GB, now=now)
    assert pl["recordings"]["files"] == [f["plain"]] and pl.kept["recordings"] == (1, 5000)
    tiny = cleanup.plan(dp, db, {}, max_recordings_gb=1 / cleanup.GB, now=now)       # a cap nothing fits in
    assert f["kept"] not in tiny["recordings"]["files"] and len(tiny["recordings"]["files"]) == 2
    cleanup.apply(tiny, db, bin_it([]))
    assert f["kept"].exists() and not f["plain"].exists() and not f["part2"].exists()


def test_one_account_clean_up_skips_kept_files_too(tmp_path):
    dp, db, _e, f, now, aid = library(tmp_path)
    pl = cleanup.plan(dp, db, {"recordings": 30, "chatlogs": 30, "clips": 30}, account={"id": aid, "handle": "nova.demo"}, now=now)
    every = [x for e in pl.values() for x in e["files"]]
    assert f["kept"] not in every and f["kept_log"] not in every and f["kept_clip"] not in every and len(every) == 4


def test_a_recording_marked_after_the_preview_is_still_safe(tmp_path):
    dp, db, _e, f, now, _aid = library(tmp_path)
    pl = cleanup.plan(dp, db, {"recordings": 30}, now=now)
    assert f["plain"] in pl["recordings"]["files"]
    recstatus.set_kept(db, f["plain"], True)                              # the user marks it while the question is open
    done = cleanup.apply(pl, db, bin_it([]))
    assert f["plain"].exists() and done["kept"] == 1 and done["files"] == 1


def test_nothing_is_removed_when_the_kept_list_cannot_be_read(tmp_path):
    dp, db, _e, f, now, _aid = library(tmp_path)
    pl = cleanup.plan(dp, db, {"recordings": 30}, now=now)
    db.x("DROP TABLE kept_files")
    with pytest.raises(Exception):
        cleanup.plan(dp, db, {"recordings": 30}, now=now)
    with pytest.raises(Exception):
        cleanup.apply(pl, db, bin_it([]))
    assert all(p.exists() for p in f.values())
    assert recstatus.kept(db) == set() and recstatus.is_kept(db, f["kept"]) is False   # the screen's own questions do not raise


def test_keep_the_newest_few_never_lets_a_kept_or_half_made_recording_go(tmp_path):
    dp, db, _e, f, now, _aid = library(tmp_path)
    folder = dp.recordings / "nova.demo"
    new = put(folder, "nova.demo_2026-06-01_10-00-00.mp4", 1, 10, now)
    files = [(p, p.stat().st_mtime) for p in folder.iterdir()]
    assert set(shrink.beyond_newest(files, 1)) == {f["kept"], f["part2"], f["plain"]}          # without the marks: as before
    assert set(shrink.beyond_newest(files, 1, recstatus.kept_strict(db))) == {f["part2"], f["plain"]}
    assert set(shrink.beyond_newest(files, 1, {str(f["kept"])})) == {f["part2"], f["plain"]}
    part = put(folder, "nova.demo_2026-05-01_10-00-00.part.mp4", 3, 10, now)                  # being finished from its .ts
    ts = put(folder, "nova.demo_2026-05-01_10-00-00.ts", 3, 10, now)
    small = put(folder, f["plain"].stem + ".shrinking.mp4", 0, 10, now)                       # the oldest is being made smaller
    files = [(p, p.stat().st_mtime) for p in folder.iterdir()]
    gone = shrink.beyond_newest(files, 1, recstatus.kept_strict(db))
    assert gone == [f["part2"]] and new not in gone and part not in gone and ts not in gone and small not in gone


# -- clean-up safety --------------------------------------------------------------------------------
def test_files_being_put_together_and_what_they_are_made_from_are_left_alone(tmp_path):
    dp, db, _e = make(tmp_path)
    now = time.time()
    folder = dp.recordings / "nova.demo"
    ts = put(folder, "nova.demo_2026-01-01_10-00-00.ts", 2, 4000, now)             # recorded two days ago, being remuxed now
    part = put(folder, "nova.demo_2026-01-01_10-00-00.part.mp4", 2, 3000, now)
    big = put(folder, "nova.demo_2026-01-02_10-00-00.mp4", 2, 5000, now)           # being made smaller
    small = put(folder, "nova.demo_2026-01-02_10-00-00.shrinking.mp4", 2, 100, now)
    free = put(folder, "nova.demo_2026-01-03_10-00-00.mp4", 2, 1000, now)
    assert cleanup.half_made(part.name) and cleanup.half_made(small.name) and not cleanup.half_made(big.name)
    pl = cleanup.plan(dp, db, {"recordings": 1}, max_recordings_gb=1 / cleanup.GB, now=now)
    assert pl["recordings"]["files"] == [free]
    # work that began after the preview is noticed when the files are removed
    late = put(folder, "nova.demo_2026-01-03_10-00-00.shrinking.mp4", 0, 10, now)
    done = cleanup.apply(pl, db, bin_it([]))
    assert done["files"] == 0 and done["kept"] == 1
    assert all(p.exists() for p in (ts, part, big, small, free, late))


def test_a_folder_that_cannot_be_read_to_the_end_is_not_cleaned(tmp_path, monkeypatch):
    dp, db, _e = make(tmp_path)
    now = time.time()
    a = put(dp.recordings / "nova.demo", "a.mp4", 50, 10, now)
    b = put(dp.recordings / "orion.demo", "b.mp4", 50, 10, now)
    old_log = put(dp.chatlogs / "nova.demo", "old.jsonl", 50, 10, now)
    real = os.scandir
    locked = str(dp.recordings / "orion.demo")

    def scandir(folder="."):
        if os.path.normcase(str(folder)) == os.path.normcase(locked):
            raise PermissionError(folder)
        return real(folder)
    monkeypatch.setattr(os, "scandir", scandir)
    files, complete = cleanup._scan(dp.recordings, None)
    assert files == [a] and complete is False
    pl = cleanup.plan(dp, db, {"recordings": 30, "chatlogs": 30}, max_recordings_gb=1 / cleanup.GB, now=now)
    assert "recordings" not in pl and pl.incomplete == ["recordings"]        # half a list is not a list to delete from
    assert pl["chatlogs"]["files"] == [old_log]                               # the kinds that could be read are cleaned as usual
    monkeypatch.undo()
    assert cleanup._scan(dp.recordings, None)[1] and cleanup._scan(tmp_path / "missing", None) == ([], True)
    assert {x.name for x in cleanup.plan(dp, db, {"recordings": 30}, now=now)["recordings"]["files"]} == {"a.mp4", "b.mp4"}
    assert a.exists() and b.exists()


def test_a_clean_up_writes_one_line_to_the_log(tmp_path, caplog):
    dp, db, _e, f, now, _aid = library(tmp_path)
    pl = cleanup.plan(dp, db, {"recordings": 30, "activity": 30}, now=now)
    with caplog.at_level("INFO", logger="tthostkit.cleanup"):
        cleanup.apply(pl, db, bin_it([]))
        cleanup.apply(cleanup.plan(dp, db, {"recordings": 30}, now=now), db, bin_it([]))     # nothing left: nothing said
    lines = [r.getMessage() for r in caplog.records if r.name == "tthostkit.cleanup"]
    assert len(lines) == 1 and "2 file(s) removed" in lines[0] and "recordings of lives: 2" in lines[0] and "0 could not be moved" in lines[0]


# -- health -----------------------------------------------------------------------------------------
def healthy(monkeypatch, free_gb=200.0, ffmpeg=True, exists=True):
    monkeypatch.setattr(recstatus._disk_probe, "fn", lambda _f: {"free": int(free_gb * recstatus.GB), "total": 500 * recstatus.GB, "exists": exists})
    monkeypatch.setattr(recstatus._ffmpeg_probe, "fn", lambda _c: ffmpeg)
    recstatus._disk_probe.clear()
    recstatus._ffmpeg_probe.clear()


def test_health_says_whether_recording_is_armed_and_for_whom(tmp_path, monkeypatch):
    dp, db, e = make(tmp_path)
    healthy(monkeypatch)
    h = recstatus.health(e, e.settings, dp)
    assert h["armed"] is False and h["accounts"] == [] and h["problems"] == [] and h["disk_low"] is False
    nova, orion, off = db.add_account("nova.demo"), db.add_account("orion.demo"), db.add_account("off.demo")
    db.update_account(nova, overrides={"live.auto_record": True})
    db.update_account(off, overrides={"live.auto_record": True}, enabled=0)
    h = recstatus.health(e, e.settings, dp)
    by = {a["handle"]: a for a in h["accounts"]}
    assert h["armed"] is True and h["ffmpeg_ok"] is True and h["problems"] == [] and h["limited_until"] == 0
    assert by["nova.demo"] == {"account_id": nova, "handle": "nova.demo", "nickname": "", "will_record": True, "why_not": ""}
    assert by["orion.demo"]["will_record"] is False and by["orion.demo"]["why_not"] == "Recording is off for this account"
    assert by["off.demo"]["why_not"] == "Watching is switched off for this account"
    assert h["disk_free"] == 200 * recstatus.GB and h["disk_total"] == 500 * recstatus.GB and h["folder"] == str(dp.recordings)
    assert len(h["fixes"]) == len(h["problems"]) and h["unread_missed"] == 0


def test_health_lists_what_is_in_the_way_most_serious_first(tmp_path, monkeypatch):
    dp, db, e = make(tmp_path)
    nova = db.add_account("nova.demo")
    db.update_account(nova, overrides={"live.auto_record": True})
    healthy(monkeypatch, free_gb=3.0, ffmpeg=False)
    e.paused, e.limit_until = True, time.time() + 1800
    h = recstatus.health(e, e.settings, dp)
    assert h["armed"] is False and h["ffmpeg_ok"] is False and h["disk_low"] and h["disk_full"] and h["limited_until"] == e.limit_until
    assert h["accounts"][0]["why_not"] == "ffmpeg was not found"
    assert [p.split(",")[0].split(" ")[0] for p in h["problems"]] == ["ffmpeg", "Only", "Checking", "TikTok"]
    assert [f and f["action"] for f in h["fixes"]] == ["setting", "folder", "resume", None]
    assert all(p.endswith(".") and len(p) > 40 for p in h["problems"])               # whole sentences that say what to do
    rest = h["problems"][3]                                      # a rest pauses profile checks only: the live check runs on
    assert "profile checks" in rest and "Live checks and recording carry on" in rest and "seen late" not in rest
    healthy(monkeypatch, free_gb=7.0)
    e.paused, e.limit_until = False, 0.0
    h = recstatus.health(e, e.settings, dp)
    assert h["armed"] and h["disk_low"] and not h["disk_full"] and len(h["problems"]) == 1 and h["problems"][0].startswith("7.0 GB is free")
    e.settings.v["live.disk_warn_gb"] = 6.0
    recstatus._disk_probe.clear()
    assert recstatus.health(e, e.settings, dp)["problems"] == []
    healthy(monkeypatch, exists=False)
    h = recstatus.health(e, e.settings, dp)
    assert not h["armed"] and "cannot be reached" in h["problems"][0] and h["fixes"][0]["arg"] == "storage.recordings"


def test_someone_who_records_nothing_is_not_told_about_recording(tmp_path, monkeypatch):
    dp, db, e = make(tmp_path)
    db.add_account("nova.demo")
    healthy(monkeypatch, free_gb=1.0, ffmpeg=False)
    e.paused = True
    h = recstatus.health(e, e.settings, dp)
    assert h["armed"] is False and h["problems"] == [] and h["disk_low"] is True


def test_health_never_raises_and_never_waits_for_a_slow_disk(tmp_path, monkeypatch):
    dp, db, e = make(tmp_path)
    assert recstatus.health(object(), e.settings, dp)["armed"] is False            # an engine with nothing on it
    assert recstatus.health(None, None, None)["problems"] == []
    gate = threading.Event()
    monkeypatch.setattr(recstatus._disk_probe, "fn", lambda _f: gate.wait(20) and None)
    recstatus._disk_probe.clear()
    t0 = time.monotonic()
    h = recstatus.health(e, e.settings, dp)
    assert time.monotonic() - t0 < 3 and h["disk_free"] is None and h["disk_low"] is False   # unknown, not a guess
    gate.set()


def test_the_real_disk_and_ffmpeg_lookups_answer(tmp_path):
    d = recstatus._disk(str(tmp_path / "not" / "there" / "yet"))
    assert d["free"] > 0 and d["total"] >= d["free"] and d["exists"] is False
    assert recstatus._disk(str(tmp_path))["exists"] is True
    assert recstatus._ffmpeg(str(tmp_path / "no-such-ffmpeg.exe")) in (True, False)


# -- missed lives -----------------------------------------------------------------------------------
def test_missed_lives_are_listed_newest_first_and_marked_as_read(tmp_path):
    _dp, db, _e = make(tmp_path)
    now = time.time()
    a = recstatus.add_missed(db, 1, "nova.demo", "not_recorded", "The disk was full", "The live lasted about 40 min.", ts=now - 100)
    b = recstatus.add_missed(db, 2, "orion.demo", "partial", "ffmpeg stopped 3 times", ts=now - 50)
    rows = recstatus.missed(db)
    assert [r["id"] for r in rows] == [b, a] and recstatus.unread(db) == 2
    assert rows[1] == {"id": a, "account_id": 1, "handle": "nova.demo", "ts": now - 100, "kind": "not_recorded",
                       "reason": "The disk was full", "detail": "The live lasted about 40 min.", "seen": False}
    recstatus.mark_seen(db, [a])
    assert [r["id"] for r in recstatus.missed(db, unread_only=True)] == [b] and recstatus.unread(db) == 1
    assert len(recstatus.missed(db, limit=1)) == 1 and len(recstatus.missed(db)) == 2      # read ones are still listed
    recstatus.mark_seen(db, None)
    assert recstatus.unread(db) == 0


def test_unread_notes_of_a_closed_app_are_merged_into_one_line_per_account(tmp_path):
    _dp, db, _e = make(tmp_path)
    now = time.time()
    first = recstatus.add_missed(db, 1, "nova.demo", "unseen", "The app was closed from 22:00 to 07:00", ts=now - 2 * DAY, merge=True)
    again = recstatus.add_missed(db, 1, "nova.demo", "unseen", "The app was closed from 23:00 to 08:00", ts=now - DAY, merge=True)
    other = recstatus.add_missed(db, 2, "orion.demo", "unseen", "The app was closed from 23:00 to 08:00", ts=now - DAY, merge=True)
    assert again == first and other != first
    row = [r for r in recstatus.missed(db) if r["id"] == first][0]
    assert row["reason"] == "The app was closed from 23:00 to 08:00" and row["detail"] == "Earlier: The app was closed from 22:00 to 07:00"
    recstatus.mark_seen(db, [first])
    assert recstatus.add_missed(db, 1, "nova.demo", "unseen", "The app was closed from 21:00 to 06:00", ts=now, merge=True) != first


def test_removing_an_account_removes_its_missed_lives(tmp_path):
    _dp, db, _e = make(tmp_path)
    aid = db.add_account("nova.demo")
    recstatus.add_missed(db, aid, "nova.demo", "not_recorded", "The disk was full")
    db.remove_account(aid)
    assert recstatus.missed(db) == []


def test_at_start_up_a_long_gap_is_noted_only_for_accounts_that_are_recorded(tmp_path):
    _dp, db, e = make(tmp_path)
    now = time.time()
    nova, orion, new = db.add_account("nova.demo"), db.add_account("orion.demo"), db.add_account("new.demo")
    db.update_account(nova, overrides={"live.auto_record": True}, last_live_ts=now - 3 * 3600 - 30)
    db.update_account(orion, last_live_ts=now - 3 * 3600 - 30)                       # not recorded: nothing to miss
    db.update_account(new, overrides={"live.auto_record": True})                      # never checked yet
    db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (recstatus.ALIVE_KEY, str(now - 3 * 3600)))
    recstatus._tracker(e).thread = threading.current_thread()                         # no once-a-minute thread in this test
    recstatus.on_start(e, now)
    rows = recstatus.missed(db)
    assert [(r["handle"], r["kind"]) for r in rows] == [("nova.demo", "unseen")]
    assert rows[0]["reason"] == f"The app was closed {recstatus.span(now - 3 * 3600, now)}" and rows[0]["reason"].startswith("The app was closed from ")
    assert e.events == []                                                             # "may have missed" is listed, never an alert
    assert float(db.one("SELECT value FROM meta WHERE key=?", (recstatus.ALIVE_KEY,))["value"]) == now


def test_a_short_gap_at_start_up_is_not_worth_a_note(tmp_path):
    _dp, db, e = make(tmp_path)
    now = time.time()
    nova = db.add_account("nova.demo")
    db.update_account(nova, overrides={"live.auto_record": True}, last_live_ts=now - 610)
    db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (recstatus.ALIVE_KEY, str(now - 600)))    # a restart, an update
    recstatus._tracker(e).thread = threading.current_thread()
    recstatus.on_start(e, now)
    assert recstatus.missed(db) == [] and recstatus.UNSEEN_GAP == 1200
    # no note of when the app last ran (the first start of this version): the last check that worked stands in
    db.x("DELETE FROM meta WHERE key=?", (recstatus.ALIVE_KEY,))
    db.update_account(nova, last_live_ts=now - 7200)
    recstatus.on_start(e, now)
    assert recstatus.missed(db)[0]["reason"].startswith("No checks were made from ")


def test_a_stretch_without_checks_while_the_app_runs_says_why(tmp_path):
    _dp, db, e = make(tmp_path)
    nova = db.add_account("nova.demo")
    db.update_account(nova, overrides={"live.auto_record": True})
    acc = db.account(nova)
    t0 = time.time() - 4 * 3600
    recstatus.on_check(e, acc, False, t0)
    recstatus.on_check(e, acc, False, t0 + 300)                                       # an ordinary interval: nothing
    assert recstatus.missed(db) == []
    recstatus.beat(e, t0 + 360)
    recstatus.beat(e, t0 + 360 + 3000)                                                # the PC slept for 50 minutes
    recstatus.on_check(e, acc, False, t0 + 3400)
    assert recstatus.missed(db)[0]["reason"] == f"The PC was asleep {recstatus.span(t0 + 300, t0 + 3400)}"
    recstatus.mark_seen(db, None)
    e.limit_until = t0 + 9000
    for i in range(1, 30):
        recstatus.beat(e, t0 + 3400 + i * 60)
    recstatus.on_check(e, acc, False, t0 + 3400 + 1800)
    assert recstatus.missed(db)[0]["reason"].startswith("TikTok was limiting checks from ")
    recstatus.mark_seen(db, None)
    # switched off for a while: not "unseen" when it comes back
    db.update_account(nova, enabled=0)
    recstatus.beat(e, t0 + 6000)
    db.update_account(nova, enabled=1)
    recstatus.on_check(e, db.account(nova), False, t0 + 9000)
    assert recstatus.missed(db, unread_only=True) == []


class Rec:
    def __init__(self, started, ended, reason="", alone=False):
        self.started, self.ended_at, self.stop_reason, self.ended_alone = started, ended, reason, alone


def live_of(e, db, record=True, handle="nova.demo"):
    aid = db.add_account(handle)
    if record:
        db.update_account(aid, overrides={"live.auto_record": True})
    return db.account(aid)


def test_a_live_recorded_whole_is_not_a_miss(tmp_path, monkeypatch):
    _dp, db, e = make(tmp_path)
    healthy(monkeypatch)
    acc = live_of(e, db)
    t0 = time.time() - 7200
    recstatus.on_check(e, acc, True, t0)
    r = Rec(t0 + 20, t0 + 3500, alone=True)                     # the stream ended, ffmpeg with it
    recstatus.on_record_start(e, "nova.demo", r)
    recstatus.on_record_stop(e, "nova.demo", r, "file.mp4")
    for i in range(3):                                           # tried again while the end was not yet known: nothing came
        again = Rec(t0 + 3510 + i * 10, t0 + 3515 + i * 10, alone=True)
        recstatus.on_record_start(e, "nova.demo", again)
        recstatus.on_record_stop(e, "nova.demo", again, None)
    sess = types.SimpleNamespace(room_info={}, stream_url="http://x")
    assert recstatus.on_live_end(e, acc, sess, True, now=t0 + 3900) is None
    assert recstatus.missed(db) == [] and e.events == []


def test_a_live_that_was_not_recorded_says_why_and_alerts_once(tmp_path, monkeypatch):
    _dp, db, e = make(tmp_path)
    healthy(monkeypatch)
    acc = live_of(e, db)
    t0 = time.time() - 7200
    sess = types.SimpleNamespace(room_info={}, stream_url="http://x")
    recstatus.on_check(e, acc, True, t0)
    recstatus.on_record_failed(e, "nova.demo", "ffmpeg not found at C:/tools/ffmpeg.exe")
    v = recstatus.on_live_end(e, acc, sess, True, now=t0 + 2400)
    assert v["kind"] == "not_recorded" and v["reason"] == "ffmpeg was not found" and v["detail"] == "The live was seen for 40 min."
    assert e.events == [("missed_live", "@nova.demo's live was not recorded", "ffmpeg was not found. The live was seen for 40 min.")]
    assert recstatus.on_live_end(e, acc, sess, True, now=t0 + 2500) is None and len(e.events) == 1     # told once

    def end(setup, joined=True, url="http://x", **health):
        recstatus.mark_seen(db, None)
        healthy(monkeypatch, **health)
        recstatus.on_check(e, acc, True, t0)
        setup()
        return recstatus.on_live_end(e, acc, types.SimpleNamespace(room_info={}, stream_url=url), joined, now=t0 + 2400)

    def low_disk():
        r = Rec(t0 + 10, t0 + 20, "low disk space")
        recstatus.on_record_start(e, "nova.demo", r)
        recstatus.on_record_stop(e, "nova.demo", r, None)
    assert end(low_disk)["reason"] == "The disk was full"
    assert end(lambda: None, free_gb=1.0)["reason"] == "The disk was full"

    def thrice():
        for i in range(3):
            r = Rec(t0 + 10 + i * 30, t0 + 12 + i * 30, alone=True)
            recstatus.on_record_start(e, "nova.demo", r)
            recstatus.on_record_stop(e, "nova.demo", r, None)
    assert end(thrice)["reason"] == "ffmpeg stopped 3 times without saving anything"
    assert end(lambda: None, joined=False)["reason"] == "The app could not join the live"
    assert end(lambda: None, url="")["reason"] == "TikTok gave no video address for this live"
    assert end(lambda: recstatus.on_record_failed(e, "nova.demo", "access denied"))["reason"] == "The recording could not start: access denied"
    assert all(k == "missed_live" for k, _t, _b in e.events) and len(e.events) == 7


def test_recording_off_is_noted_quietly_and_only_for_someone_who_records(tmp_path, monkeypatch):
    _dp, db, e = make(tmp_path)
    healthy(monkeypatch)
    acc = live_of(e, db, record=False)
    t0 = time.time() - 7200
    sess = types.SimpleNamespace(room_info={}, stream_url="http://x")
    recstatus.on_check(e, acc, True, t0)
    assert recstatus.on_live_end(e, acc, sess, True, now=t0 + 2400) is None and recstatus.missed(db) == []   # records nothing at all
    live_of(e, db, record=True, handle="orion.demo")
    recstatus.on_check(e, acc, True, t0)
    v = recstatus.on_live_end(e, acc, sess, True, now=t0 + 2400)
    assert v["reason"] == "Recording was off for this account" and v["alert"] is False and e.events == []
    recstatus.on_check(e, acc, True, t0)                                               # a blip of a few seconds is no live
    assert recstatus.on_live_end(e, acc, sess, True, now=t0 + 30) is None


def test_a_live_recorded_in_part_says_what_is_missing(tmp_path, monkeypatch):
    _dp, db, e = make(tmp_path)
    healthy(monkeypatch)
    acc = live_of(e, db)
    t0 = time.time() - 4 * 3600

    def run(parts, end, room=0.0, manual=False, first_check=True):
        recstatus.mark_seen(db, None)
        recstatus._tracker(e).last_ok.clear() if first_check else None
        recstatus.on_check(e, acc, True, t0)
        for r in parts:
            recstatus.on_record_start(e, "nova.demo", r)
            recstatus.on_record_stop(e, "nova.demo", r, "f.mp4")
        if manual:
            recstatus.on_manual_stop(e, "nova.demo")
        sess = types.SimpleNamespace(room_info={"create_time": room} if room else {}, stream_url="http://x")
        return recstatus.on_live_end(e, acc, sess, True, now=end)

    v = run([Rec(t0 + 10, t0 + 1800, "low disk space")], t0 + 7200)                   # ended early: the disk
    assert v["kind"] == "partial" and v["reason"] == "The disk was full"
    assert v["detail"] == "Recorded 30 min of the 2 h the live was seen for: the last 1 h 30 min are missing."
    assert e.events[-1][1] == "Part of @nova.demo's live was not recorded"
    v = run([Rec(t0 + 10, t0 + 3600, "maximum length reached")], t0 + 7200)
    assert v["reason"] == "The recording reached its maximum length of 6 hours"
    v = run([Rec(t0 + 10, t0 + 1000, alone=True), Rec(t0 + 1020, t0 + 2000, alone=True)], t0 + 7200)
    assert v["reason"] == "ffmpeg stopped 2 times"
    assert run([Rec(t0 + 10, t0 + 1800)], t0 + 7200, manual=True) is None              # stopped by hand: a choice, not a miss
    v = run([Rec(t0 + 10, t0 + 1000, alone=True), Rec(t0 + 1400, t0 + 3590, alone=True)], t0 + 3600)   # a hole in the middle
    assert v["reason"] == "The recording broke off once" and "7 min lost between its 2 parts" in v["detail"]
    v = run([Rec(t0 + 10, t0 + 3590)], t0 + 3600, room=t0 - 1500)                      # TikTok says it began 25 min before
    assert v["reason"] == "The live had already begun when the app started" and "the first 25 min are missing" in v["detail"]
    assert v["detail"].startswith("Recorded 1 h of about 1 h 25 min: ")
    n = len(e.events)
    assert run([Rec(t0 + 10, t0 + 3590)], t0 + 3600 + 500) is None and len(e.events) == n   # the end is noticed late: not "early"


def test_hooks_never_raise(tmp_path):
    for hook, args in ((recstatus.on_start, (object(),)), (recstatus.on_stop, (object(),)), (recstatus.on_check, (object(), {}, True)),
                       (recstatus.on_record_start, (None, "x", None)), (recstatus.on_record_stop, (None, "x", None, None)),
                       (recstatus.on_record_failed, (None, "x", "e")), (recstatus.on_manual_stop, (None, "x")),
                       (recstatus.on_live_end, (object(), {})), (recstatus.beat, (object(),))):
        assert hook(*args) is None


def test_the_engine_calls_the_hooks(tmp_path):
    import inspect

    from tthostkit import engine, engine_checks, engine_live, engine_posts, engine_record, engine_services
    # the engine is one class in several files: each hook is there once, whichever file it is in
    src = "".join(inspect.getsource(m) for m in (engine, engine_checks, engine_live, engine_posts, engine_record, engine_services))
    for call in ("recstatus.on_start(self)", "recstatus.on_stop(self)", "recstatus.on_check(self, acc, live, now)",
                 "recstatus.on_live_end(self, acc, s, captured)", "recstatus.on_manual_stop(self, handle)",
                 "recstatus.on_record_failed(self, handle, str(e))", "recstatus.on_record_start(self, handle, r)",
                 "recstatus.on_record_stop(self, handle, r, out)", "recstatus.kept_strict(self.db)"):
        assert src.count(call) == 1, call


def test_the_recorder_notes_how_it_ended(tmp_path):
    import asyncio
    import sys

    from tthostkit.recorder import Recorder

    async def go():
        r = Recorder(sys.executable, "u", tmp_path, "nova.demo")
        assert r.ended_alone is None and r.ended_at == 0.0
        await r.stop()                               # never started: nothing ended by itself
        return r
    r = asyncio.run(go())
    assert r.ended_alone is False and r.ended_at > 0


# -- one recording on a paired phone ----------------------------------------------------------------
def test_shared_file_only_ever_answers_inside_the_two_folders(tmp_path):
    dp, _db, _e = make(tmp_path)
    rec = put(dp.recordings / "nova.demo", "nova.demo_2026-01-02_20-00-00.mp4")
    clip = put(dp.clips / "nova.demo", "best.mp4")
    secret = put(dp.root, "tthostkit-notes.mp4")
    outside = put(tmp_path / "elsewhere", "x.mp4")
    half = put(dp.recordings / "nova.demo", "nova.demo_2026-01-03_20-00-00.part.mp4")
    tok = recstatus._token
    assert recstatus.shared_file(dp, "r", tok("nova.demo/" + rec.name)) == rec.resolve()
    assert recstatus.shared_file(dp, "c", tok("nova.demo/best.mp4")) == clip.resolve()
    for where, rel in (("r", "../" + secret.name), ("r", "nova.demo/../../" + secret.name), ("r", str(outside)), ("r", "/etc/passwd"),
                       ("r", outside.as_posix()), ("r", "nova.demo\\" + rec.name), ("r", "nova.demo/./" + rec.name), ("r", ""),
                       ("r", "nova.demo"), ("r", "nova.demo/missing.mp4"), ("r", "nova.demo/" + half.name), ("x", "nova.demo/" + rec.name),
                       ("c", "nova.demo/" + rec.name), ("r", "nova.demo/" + rec.name + "\x00"), ("d", "tthostkit.sqlite3")):
        assert recstatus.shared_file(dp, where, tok(rel)) is None, (where, rel)
    assert recstatus.shared_file(dp, "r", "%%%not-base64") is None and recstatus.shared_file(dp, "r", "A" * 5000) is None
    try:
        os.symlink(outside, dp.recordings / "nova.demo" / "link.mp4")
    except (OSError, NotImplementedError):
        return                                        # this system does not let the test make links
    assert recstatus.shared_file(dp, "r", tok("nova.demo/link.mp4")) is None      # a link that leads out of the folder


def test_phone_link_and_the_companion_refuse_what_they_should(tmp_path):
    dp, db, e = make(tmp_path)
    rec = put(dp.recordings / "nova.demo", "nova.demo_2026-01-02_20-00-00.mp4", size=5000)
    note = put(dp.recordings / "nova.demo", "notes.txt")
    outside = put(tmp_path / "elsewhere", "x.mp4")
    assert recstatus.phone_link(e, rec) is None                                    # the phone app is off
    token = companion.new_token()
    api = companion.Api(db, e.settings, dp, None)
    srv = companion.CompanionServer(0, api, token, host="127.0.0.1")
    assert srv.start()
    try:
        srv.port = srv.httpd.server_address[1]
        e.companion = srv
        url = recstatus.phone_link(e, rec)
        assert url and url.startswith("http://") and f":{srv.port}/media/file/r/" in url and token not in url and "k=" not in url
        assert recstatus.phone_link(e, outside) is None and recstatus.phone_link(e, note) is None
        assert recstatus.phone_link(e, dp.recordings / "nova.demo" / "gone.mp4") is None
        path = url.split(f":{srv.port}", 1)[1]

        def get(p, cookie=""):
            c = http.client.HTTPConnection("127.0.0.1", srv.port, timeout=10)
            c.request("GET", p, headers={"Cookie": cookie} if cookie else {})
            r = c.getresponse()
            body = r.read()
            c.close()
            return r.status, body
        paired = f"{companion.COOKIE}={token}"
        assert get(path)[0] == 401 and b"Pair this phone" in get(path)[1]          # not paired: asked to pair, no file
        assert get(path, f"{companion.COOKIE}=wrong")[0] == 401
        status, body = get(path, paired)
        assert status == 200 and body == rec.read_bytes()
        tok = recstatus._token
        for bad in ("../../elsewhere/x.mp4", outside.as_posix(), "nova.demo/notes.txt", "nova.demo/missing.mp4", "../tthostkit.sqlite3"):
            assert get("/media/file/r/" + tok(bad), paired)[0] == 404, bad
        assert get("/media/file/z/" + tok("nova.demo/" + rec.name), paired)[0] == 404
    finally:
        srv.stop()
