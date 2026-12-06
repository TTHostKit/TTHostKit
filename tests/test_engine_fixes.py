"""Defects found in a review of the engine, each with the check that it stays fixed. Nothing here
touches the network or the real ffmpeg; the names are made up."""
import asyncio
import logging
import os
import sqlite3
import sys
import time
import types
from pathlib import Path

import pytest

from tthostkit import cleanup, logic, paths
from tthostkit.db import Database
from tthostkit.recorder import Recorder

DAY = 86400.0
REAL_SLEEP = asyncio.sleep


def make_engine(tmp_path, monkeypatch, handles=("nova",)):
    monkeypatch.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    monkeypatch.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp_path / "settings"))
    from PySide6.QtWidgets import QApplication
    from tthostkit.engine import Engine
    from tthostkit.settings import Settings
    app = QApplication.instance() or QApplication([])  # noqa: F841
    s = Settings()
    s.set("storage.data_root", str(tmp_path / "data"))
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    ids = [db.add_account(h) for h in handles]
    eng = Engine(s, db, dp)
    monkeypatch.setattr(eng.notifier, "notify", lambda *a, **k: "")  # no pop-ups on the PC running the tests
    return eng, s, db, dp, ids


def quick_sleep(monkeypatch, stop_at: float | None = None):
    """Waits inside the engine pass at once. A wait of `stop_at` seconds or more ends the coroutine."""
    async def fast(delay, *a, **k):
        if stop_at is not None and delay >= stop_at:
            raise asyncio.CancelledError
        await REAL_SLEEP(0)
    monkeypatch.setattr(asyncio, "sleep", fast)


def old(p: Path, days: float, data: bytes = b"x" * 100) -> Path:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    t = time.time() - days * DAY
    os.utime(p, (t, t))
    return p


def n_events(db, kind: str) -> int:
    return db.one("SELECT COUNT(*) n FROM events WHERE kind=?", (kind,))["n"]


# -- 1: the check loops never stop for good ----------------------------------------------------
def test_check_loop_survives_a_database_error(tmp_path, monkeypatch):
    from tthostkit.engine import AccountWorker
    eng, s, db, dp, (aid,) = make_engine(tmp_path, monkeypatch)
    w = AccountWorker(aid)
    quick_sleep(monkeypatch)
    calls = {"fn": 0, "write": 0}
    real_update = db.update_account

    def update(account_id, **fields):
        if "last_error" in fields and fields["last_error"]:
            calls["write"] += 1
            if calls["write"] == 1:
                raise sqlite3.OperationalError("database or disk is full")
        return real_update(account_id, **fields)

    monkeypatch.setattr(db, "update_account", update)

    async def check(acc):
        calls["fn"] += 1
        if calls["fn"] == 1:
            raise RuntimeError("TikTok said something odd")   # its handler writes to the database, which fails
        real_update(aid, enabled=0)                             # third round: the loop sees this and ends tidily
        w.wake["posts"].set()

    async def go():
        await asyncio.wait_for(eng._loop_for(w, "posts", check, 0.0), 10)

    try:
        asyncio.run(go())
    finally:
        w.loop.close()
    assert calls["write"] == 1 and calls["fn"] == 2      # the check ran again after the error it could not write down


def test_update_checks_survive_a_database_error(tmp_path, monkeypatch):
    eng, s, db, dp, _ids = make_engine(tmp_path, monkeypatch)
    s.set("updates.app_check", True)
    s.set("updates.enabled", False)
    seen = {"one": 0, "checks": 0, "sleeps": 0}
    real_one = db.one

    def one(sql, args=()):
        seen["one"] += 1
        if seen["one"] == 1:
            raise sqlite3.OperationalError("database is locked")
        return real_one(sql, args)

    async def check_app_update(notify=True):
        seen["checks"] += 1
        return ""

    async def fast(delay, *a, **k):
        seen["sleeps"] += 1
        if seen["sleeps"] >= 4:
            raise asyncio.CancelledError
        await REAL_SLEEP(0)

    monkeypatch.setattr(db, "one", one)
    monkeypatch.setattr(eng, "check_app_update", check_app_update)
    monkeypatch.setattr(asyncio, "sleep", fast)
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(eng._updater())
    assert seen["checks"] >= 1          # the round after the failed one still ran


def test_stale_live_state_is_reset_and_a_dead_check_is_restarted(tmp_path, monkeypatch):
    """Runs a real engine (no network: every check is replaced)."""
    eng, s, db, dp, ids = make_engine(tmp_path, monkeypatch, ("nova", "orion"))
    db.update_account(ids[0], is_live=1, room_id="777", live_title="old title", live_since=time.time() - 14 * 3600)
    ran: dict[int, int] = {}

    async def fake(acc):
        ran[acc["id"]] = ran.get(acc["id"], 0) + 1
        await REAL_SLEEP(0.01)

    for name in ("check_live", "check_profile", "check_posts", "check_stories", "check_relations"):
        monkeypatch.setattr(eng, name, fake)
    monkeypatch.setattr(eng, "_relations_due_in", lambda acc: 0.0)
    s.set("monitor.stagger", 0)
    eng.start()
    try:
        a = db.account(ids[0])
        assert not a["is_live"] and a["room_id"] is None and a["live_title"] is None
        end = time.time() + 15
        while time.time() < end and not (ids[1] in eng.workers and len(eng.workers[ids[1]].tasks) == 5):
            time.sleep(0.1)
        w = eng.workers[ids[1]]
        w.loop.call_soon_threadsafe(w.tasks[0].cancel)        # one of its checks dies
        end = time.time() + 15
        while time.time() < end and eng.workers.get(ids[1]) is w:
            time.sleep(0.1)
        fresh = eng.workers.get(ids[1])
        end = time.time() + 15
        while time.time() < end and not (fresh is not None and len(fresh.tasks) == 5):
            time.sleep(0.1)
            fresh = eng.workers.get(ids[1])
        assert fresh is not None and fresh is not w and len(fresh.tasks) == 5
        assert not any(t.done() for t in fresh.tasks)
    finally:
        eng.shutdown(5)


# -- 4: what a crash in the middle of a live left behind ------------------------------------------
def test_start_up_closes_lives_left_open(tmp_path, monkeypatch):
    eng, s, db, dp, (aid,) = make_engine(tmp_path, monkeypatch)
    db.update_account(aid, is_live=1, room_id="1", live_title="t")
    chat = old(dp.chatlogs / "nova" / "a.jsonl", 2)
    with_log = db.start_session(aid, "1", "t", str(chat))
    no_log = db.start_session(aid, "2", "t", str(dp.chatlogs / "nova" / "missing.jsonl"))
    closed = db.start_session(aid, "3", "t", "")
    db.update_session(with_log, started_ts=time.time() - 3 * DAY)
    db.update_session(no_log, started_ts=1000.0)
    db.update_session(closed, ended_ts=5.0)
    eng._reset_live_state()
    a = db.account(aid)
    assert a["is_live"] == 0 and a["room_id"] is None and a["live_title"] is None
    row = {r["id"]: r["ended_ts"] for r in db.q("SELECT id, ended_ts FROM live_sessions")}
    assert abs(row[with_log] - chat.stat().st_mtime) < 2      # ended when its chat log was last written
    assert row[no_log] == 1000.0                              # no log to go by: its start
    assert row[closed] == 5.0                                 # a live that had an end keeps it


# -- 5: one wrong "not live" does not end a live --------------------------------------------------
def test_live_ends_only_when_still_not_live_after_the_grace(tmp_path, monkeypatch):
    from tthostkit.engine import AccountWorker
    eng, s, db, dp, (aid,) = make_engine(tmp_path, monkeypatch)
    s.set("live.end_grace", 90)
    for k in ("live.auto_connect", "live.auto_record", "live.auto_open"):
        s.set(k, False)
    answers: list[bool] = []
    monkeypatch.setattr(eng, "client", lambda acc=None: types.SimpleNamespace(is_live=lambda h: _async(answers.pop(0))))
    w = eng.workers[aid] = AccountWorker(aid)
    db.update_account(aid, is_live=1, live_since=time.time() - 600)

    def check(answer: bool):
        answers.append(answer)
        asyncio.run(eng.check_live(db.account(aid)))
        return db.account(aid)["is_live"]

    try:
        assert check(False) == 1 and w.not_live_since > 0          # only noted
        assert check(True) == 1 and w.not_live_since == 0          # it was a wrong answer
        assert check(False) == 1
        assert check(False) == 1                                    # asked again too soon: still waiting
        w.not_live_since -= 100                                     # the grace period has passed
        assert check(False) == 0 and w.not_live_since == 0
        assert n_events(db, "live_end") == 1
    finally:
        eng.workers.clear()
        w.loop.close()


async def _async(v):
    return v


# -- 8: the digest belongs to a live that was connected to ----------------------------------------
def test_digest_only_after_a_live_that_was_captured(tmp_path, monkeypatch):
    eng, s, db, dp, (aid,) = make_engine(tmp_path, monkeypatch)
    s.set("postlive.digest", True)
    s.set("reports.number_alerts", True)
    done: list[str] = []
    monkeypatch.setattr(eng, "_post_live_digest", lambda acc: done.append("digest"))
    monkeypatch.setattr(eng, "_number_alerts", lambda acc: done.append("numbers"))

    def end_live():
        db.update_account(aid, is_live=1, live_since=time.time() - 60)
        asyncio.run(eng._mark_ended(db.account(aid)))
        stop = time.time() + 2
        while time.time() < stop and len(done) < 2:
            time.sleep(0.05)

    end_live()
    assert done == [] and n_events(db, "live_end") == 1       # never connected: nothing to sum up
    eng._captured.add("nova")
    end_live()
    assert sorted(done) == ["digest", "numbers"]
    done.clear()
    end_live()
    assert done == []                                         # and not again for the next live


# -- 2, 3, 9: recordings ----------------------------------------------------------------------------
class FakeRecorder:
    made: list["FakeRecorder"] = []
    exits_at_once = True

    def __init__(self, ffmpeg, url, out_dir, handle, *a, **k):
        self.ts_path = Path(out_dir) / handle / f"{handle}_{len(FakeRecorder.made)}.ts"
        self.started = time.time()
        self.stop_reason = ""
        self.gone = asyncio.Event()
        self.exits = FakeRecorder.exits_at_once
        FakeRecorder.made.append(self)

    async def start(self):
        await REAL_SLEEP(0.02)

    async def wait(self):
        if not (self.exits or self.gone.is_set()):
            await self.gone.wait()
        return 0

    async def stop(self):
        self.gone.set()
        return None


@pytest.fixture
def rec(tmp_path, monkeypatch):
    eng, s, db, dp, (aid,) = make_engine(tmp_path, monkeypatch)
    FakeRecorder.made = []
    FakeRecorder.exits_at_once = True
    monkeypatch.setattr("tthostkit.engine_record.Recorder", FakeRecorder)   # the file the recording code is in
    s.set("live.auto_record", True)
    db.update_account(aid, is_live=1)
    sess = types.SimpleNamespace(connected=True, ended=False, stream_url="http://stream.invalid/x", session_id=None)
    eng.sessions["nova"] = sess
    return eng, s, db, sess


def test_two_requests_start_one_recording(rec):
    eng, s, db, sess = rec
    FakeRecorder.exits_at_once = False

    async def go():
        await asyncio.gather(eng._start_recording("nova", "u"), eng._start_recording("nova", "u"))
        r = eng.recorders["nova"]
        await eng._stop_recording("nova")
        return r

    r = asyncio.run(go())
    assert FakeRecorder.made == [r] and not eng._starting


def test_recording_that_broke_off_is_started_again_a_few_times(rec, monkeypatch):
    eng, s, db, sess = rec
    quick_sleep(monkeypatch)

    async def go():
        await eng._start_recording("nova", "u")
        for _ in range(400):
            await REAL_SLEEP(0.005)
    asyncio.run(go())
    assert len(FakeRecorder.made) == 1 + eng.REC_RESTARTS       # every part broke off at once: it gives up
    assert "nova" not in eng.recorders


def test_recording_carries_on_in_a_new_part(rec, monkeypatch):
    eng, s, db, sess = rec
    quick_sleep(monkeypatch)

    async def go():
        await eng._start_recording("nova", "u")       # this part ends by itself
        FakeRecorder.exits_at_once = False             # the next one keeps going
        for _ in range(200):
            await REAL_SLEEP(0.005)
        second = eng.recorders.get("nova")
        await eng._stop_recording("nova")              # the user stops it: no new part after that
        for _ in range(50):
            await REAL_SLEEP(0.005)
        return second
    second = asyncio.run(go())
    assert len(FakeRecorder.made) == 2 and second is FakeRecorder.made[1]
    assert "nova" not in eng.recorders


@pytest.mark.parametrize("why", ["stopped on purpose", "auto-record off", "live over"])
def test_recording_is_not_started_again_when_it_should_stay_stopped(rec, monkeypatch, why):
    eng, s, db, sess = rec
    quick_sleep(monkeypatch)
    if why == "auto-record off":
        s.set("live.auto_record", False)
    elif why == "live over":
        sess.ended = True

    async def go():
        FakeRecorder.exits_at_once = why != "stopped on purpose"
        await eng._start_recording("nova", "u")
        if why == "stopped on purpose":
            FakeRecorder.made[0].stop_reason = "maximum length reached"
            FakeRecorder.made[0].gone.set()
        for _ in range(100):
            await REAL_SLEEP(0.005)
    asyncio.run(go())
    assert len(FakeRecorder.made) == 1


def test_record_button_never_stops_a_recording(rec, monkeypatch):
    eng, s, db, sess = rec
    begun: list[str] = []

    async def begin(handle):
        begun.append(handle)

    monkeypatch.setattr(eng, "_begin_recording", begin)
    monkeypatch.setattr(eng, "submit_for", lambda handle, coro: asyncio.run(coro))
    running = object()
    eng.recorders["nova"] = running
    eng.start_recording("nova")
    assert begun == [] and eng.recorders["nova"] is running      # already recording: left alone
    del eng.recorders["nova"]
    eng._starting.add("nova")
    eng.start_recording("nova")
    assert begun == []                                           # just starting: left alone
    eng._starting.clear()
    eng.start_recording("nova")
    assert begun == ["nova"]


def test_recorder_never_takes_the_name_of_an_existing_file(tmp_path, monkeypatch):
    monkeypatch.setattr(time, "strftime", lambda *a: "2026-01-02_03-04-05")
    first = Recorder("ffmpeg", "u", tmp_path, "nova")
    first.ts_path.parent.mkdir(parents=True)
    first.ts_path.write_bytes(b"x")
    second = Recorder("ffmpeg", "u", tmp_path, "nova")
    assert second.ts_path.name == "nova_2026-01-02_03-04-05_2.ts"
    second.ts_path.with_suffix(".mp4").write_bytes(b"x")          # a finished recording has that name
    third = Recorder("ffmpeg", "u", tmp_path, "nova")
    assert third.ts_path.name == "nova_2026-01-02_03-04-05_3.ts"


# -- 10: a finished file is put together under another name ----------------------------------------
def _recorded(tmp_path) -> Recorder:
    r = Recorder("ffmpeg", "u", tmp_path, "nova")
    r.ts_path.parent.mkdir(parents=True, exist_ok=True)
    r.ts_path.write_bytes(b"t" * 70000)
    return r


def test_remux_writes_a_part_file_first(tmp_path, monkeypatch):
    seen = {}

    async def good(args, timeout=0, cwd=None):
        seen["out"] = Path(args[-1])
        seen["final_there"] = Path(args[-1].replace(".part.mp4", ".mp4")).exists()
        Path(args[-1]).write_bytes(b"m" * 500)
        return 0, "", ""

    monkeypatch.setattr("tthostkit.recorder.run_proc", good)
    r = _recorded(tmp_path)
    out = asyncio.run(r.finalize())
    assert seen["out"].name.endswith(".part.mp4") and not seen["final_there"]
    assert out == r.ts_path.with_suffix(".mp4") and out.read_bytes() == b"m" * 500
    assert not seen["out"].exists() and not r.ts_path.exists()


def test_failed_or_interrupted_remux_keeps_the_ts(tmp_path, monkeypatch):
    async def bad(args, timeout=0, cwd=None):
        Path(args[-1]).write_bytes(b"half")
        return 1, "", "could not write"

    async def cut_short(args, timeout=0, cwd=None):
        Path(args[-1]).write_bytes(b"half")
        raise asyncio.CancelledError

    monkeypatch.setattr("tthostkit.recorder.run_proc", bad)
    r = _recorded(tmp_path)
    assert asyncio.run(r.finalize()) == r.ts_path
    assert sorted(p.name for p in r.ts_path.parent.iterdir()) == [r.ts_path.name]

    monkeypatch.setattr("tthostkit.recorder.run_proc", cut_short)
    r2 = _recorded(tmp_path / "again")
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(r2.finalize())
    assert sorted(p.name for p in r2.ts_path.parent.iterdir()) == [r2.ts_path.name]


def test_run_proc_kills_the_tool_when_cancelled():
    from tthostkit import tiktok
    real = asyncio.create_subprocess_exec
    made = []

    async def spy(*a, **k):
        p = await real(*a, **k)
        made.append(p)
        return p

    async def go():
        asyncio.create_subprocess_exec = spy
        try:
            t = asyncio.ensure_future(tiktok.run_proc([sys.executable, "-c", "import time; time.sleep(120)"], timeout=120))
            for _ in range(200):
                if made:
                    break
                await REAL_SLEEP(0.05)
            await REAL_SLEEP(0.3)
            t.cancel()
            with pytest.raises(asyncio.CancelledError):
                await t
            return await asyncio.wait_for(made[0].wait(), 10)
        finally:
            asyncio.create_subprocess_exec = real

    assert asyncio.run(go()) is not None       # the tool ended instead of running on for two minutes


def test_half_made_files_are_removed_at_start_up(tmp_path, monkeypatch):
    eng, s, db, dp, _ids = make_engine(tmp_path, monkeypatch)
    folder = dp.recordings / "nova"
    part = old(folder / "nova_2026-01-01_10-00-00.part.mp4", 1)
    ts = old(folder / "nova_2026-01-01_10-00-00.ts", 1)
    whole = old(folder / "nova_2025-12-31_10-00-00.mp4", 2)
    named = old(dp.recordings / "my.part.time" / "my.part.time_2026-01-01_10-00-00.mp4", 1)
    assert eng._remove_part_files() == 1
    assert not part.exists() and ts.exists() and whole.exists() and named.exists()


# -- 14: what ffmpeg says is read, and kept for the log --------------------------------------------
def test_ffmpeg_messages_are_read_and_logged(tmp_path, monkeypatch, caplog):
    script = ("import sys\n"
              "for i in range(3000):\n"
              "    sys.stderr.write('line %d ' % i + 'x' * 80 + '\\n')\n"   # far more than a pipe holds unread
              "sys.exit(3)\n")
    real = asyncio.create_subprocess_exec

    async def python_instead(*args, **k):
        return await real(sys.executable, "-c", script, **k)

    r = Recorder(sys.executable, "u", tmp_path, "nova")

    async def go():
        asyncio.create_subprocess_exec = python_instead
        try:
            await r.start()
        finally:
            asyncio.create_subprocess_exec = real
        code = await asyncio.wait_for(r.wait(), 30)
        await asyncio.wait_for(r._errs, 10)
        r._watch.cancel()
        return code

    with caplog.at_level(logging.WARNING, logger="tthostkit.recorder"):
        assert asyncio.run(go()) == 3
    assert r.exit_code == 3 and len(r.last_errors) == 20 and r.last_errors[-1].startswith("line 2999 ")
    assert any("ended with code 3" in m and "line 2999" in m for m in caplog.messages)


# -- 6, 7: accounts whose names make the same folder ------------------------------------------------
def test_shared_folder_is_recognised():
    assert paths.shares_folder("jane", ["jane_", "orion"])
    assert paths.shares_folder("_jane", ["jane"]) and paths.shares_folder("jane.", ["JANE"])
    assert not paths.shares_folder("jane", ["jane", "orion", "jane_2"])   # itself in the list does not count
    assert not paths.shares_folder("jane", [])
    assert paths.shares_folder("__", ["..."])                             # both have no name of their own


def test_account_folders_gives_nothing_for_a_shared_folder(tmp_path):
    dp = paths.DataPaths(tmp_path / "data").ensure()
    (dp.recordings / "jane").mkdir()
    assert dp.account_folders("jane") == [dp.recordings / "jane"]
    assert dp.account_folders("jane", ["orion"]) == [dp.recordings / "jane"]
    assert dp.account_folders("jane", ["orion", "jane_"]) == []
    assert dp.account_folders("jane_", ["jane"]) == []


def test_per_account_clean_up_leaves_a_shared_folder_alone(tmp_path):
    dp = paths.DataPaths(tmp_path / "data").ensure()
    db = Database(dp.db)
    jane, orion = db.add_account("jane"), db.add_account("orion")
    old(dp.recordings / "jane" / "jane_a.mp4", 40)
    old(dp.recordings / "orion" / "orion_a.mp4", 40)
    db.add_event("new_post", "old", "", jane, "jane", ts=time.time() - 400 * DAY)
    rule = {"recordings": 30, "activity": 100}
    one = cleanup.plan(dp, db, rule, account={"id": jane, "handle": "jane"})
    assert [f.name for f in one["recordings"]["files"]] == ["jane_a.mp4"]
    other = db.add_account("jane_")                              # now two accounts use the folder "jane"
    for acc in ({"id": jane, "handle": "jane"}, {"id": other, "handle": "jane_"}):
        pl = cleanup.plan(dp, db, rule, account=acc)
        assert "recordings" not in pl
    assert cleanup.plan(dp, db, rule, account={"id": jane, "handle": "jane"})["activity"]["rows"] == 1  # its own entries still go
    assert [f.name for f in cleanup.plan(dp, db, rule, account={"id": orion, "handle": "orion"})["recordings"]["files"]] == ["orion_a.mp4"]
    assert len(cleanup.plan(dp, db, rule)["recordings"]["files"]) == 2   # the rule for everything is as before


def test_underscore_only_handle_lists_nobody_elses_files(tmp_path):
    dp = paths.DataPaths(tmp_path / "data").ensure()
    db = Database(dp.db)
    aid = db.add_account("__")
    old(dp.recordings / "orion" / "orion_a.mp4", 40)
    assert cleanup._files(dp.recordings, "__") == []
    assert cleanup.plan(dp, db, {"recordings": 30}, account={"id": aid, "handle": "__"}) == {}
    assert cleanup.inventory(dp, db, {"id": aid, "handle": "__"})["recordings"]["count"] == 0


def test_keep_newest_skips_a_shared_folder(tmp_path, monkeypatch, caplog):
    eng, s, db, dp, _ids = make_engine(tmp_path, monkeypatch, ("jane", "orion"))
    from PySide6.QtCore import QFile
    binned: list[str] = []
    monkeypatch.setattr(QFile, "moveToTrash", staticmethod(lambda p: (binned.append(p), os.remove(p))[1] is None))
    folder = dp.recordings / "jane"
    files = [old(folder / f"jane_{i}.mp4", 10 - i) for i in range(3)]
    db.add_account("jane_")
    with caplog.at_level(logging.WARNING, logger="tthostkit.engine"):
        assert eng._keep_newest("jane", folder, 1) == 0 and eng._keep_newest("jane", folder, 1) == 0
    assert all(f.exists() for f in files) and not binned
    assert sum("shares its recordings folder" in m for m in caplog.messages) == 1    # said once
    db.remove_account(db.account(handle="jane_")["id"])
    assert eng._keep_newest("jane", folder, 1) == 2
    assert [f.exists() for f in files] == [False, False, True]


# -- 11: the cache rule only removes what is fetched again -----------------------------------------
def test_cache_rule_keeps_sign_in_and_pictures(tmp_path):
    dp = paths.DataPaths(tmp_path / "data").ensure()
    db = Database(dp.db)
    aid = db.add_account("nova")
    keep = [old(dp.cache / "web" / "Network" / "Cookies", 90), old(dp.cache / "web" / "tiktok_cookies.txt", 90),
            old(dp.viewer_pics / "12345.jpg", 90), old(dp.avatars / "nova_abc.jpg", 90), old(dp.cache / "loose.bin", 90)]
    thumb = old(dp.cache / "thumbs" / "p1.jpg", 90)
    go = [old(dp.cache / "play" / "clip_p1.mp4", 90), old(dp.cache / "emotes" / "e1.img", 90), thumb]
    fresh = old(dp.cache / "thumbs" / "p2.jpg", 2)
    db.add_post(aid, {"id": "p1", "url": "u", "title": "t", "kind": "video"}, baseline=False)
    db.add_post(aid, {"id": "p2", "url": "u", "title": "t", "kind": "video"}, baseline=False)
    db.update_post(aid, "p1", thumb_path=str(thumb))
    db.update_post(aid, "p2", thumb_path=str(fresh))
    pl = cleanup.plan(dp, db, {"cache": 30})
    assert sorted(pl["cache"]["files"]) == sorted(go)
    assert cleanup.inventory(dp, db)["cache"]["count"] == 4       # only what the rule can remove is counted
    done = cleanup.apply(pl, db, lambda p: False)
    assert done["files"] == 3 and not done["failed"]
    assert all(f.exists() for f in keep) and fresh.exists() and not any(f.exists() for f in go)
    rows = {r["id"]: r["thumb_path"] for r in db.q("SELECT id, thumb_path FROM posts")}
    assert rows == {"p1": None, "p2": str(fresh)}                # no pointer to the missing picture


# -- 12: housekeeping gets past the folder of gifters' pictures ------------------------------------
def test_housekeeping_reaches_the_player_cache(tmp_path, monkeypatch):
    eng, s, db, dp, (aid,) = make_engine(tmp_path, monkeypatch)
    s.set("storage.auto_clean", False)
    s.set("storage.cache_keep_days", 30)
    gifter = old(dp.viewer_pics / "777.jpg", 300)
    t = time.time() - 300 * DAY
    os.utime(dp.viewer_pics, (t, t))
    unused = old(dp.avatars / "gone_abc.jpg", 300)
    used = old(dp.avatars / "nova_abc.jpg", 300)
    db.update_account(aid, avatar_path=str(used))
    played = old(dp.cache / "play" / "v_1.mp4", 5)
    recent = old(dp.cache / "play" / "v_2.mp4", 1)
    quick_sleep(monkeypatch, stop_at=6 * 3600)
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(eng._housekeeping())
    assert gifter.exists() and used.exists() and recent.exists()
    assert not unused.exists() and not played.exists()


# -- 13: a partial list read does not forget who left ------------------------------------------------
def test_partial_list_read_keeps_earlier_gone_marks(tmp_path, monkeypatch):
    eng, s, db, dp, (aid,) = make_engine(tmp_path, monkeypatch)
    u = [{"id": str(i), "handle": f"viewer{i}", "nickname": f"V{i}"} for i in range(1, 5)]
    db.merge_relations(aid, "followers", u, complete=True)
    db.merge_relations(aid, "followers", u[:2], complete=True)         # a whole read: 3 and 4 left
    db.update_account(aid, sec_uid="sec", followers=1000, following=0)

    async def list_relations(handle, sec_uid, kind, cap, delay, sem, keep):
        return ([u[0], u[2]], True) if kind == "followers" else ([], True)   # 2 of 1000: only a part

    monkeypatch.setattr(eng, "client", lambda acc=None: types.SimpleNamespace(list_relations=list_relations))
    asyncio.run(eng.check_relations(db.account(aid)))
    gone = {r["user_id"]: r["gone_ts"] is not None for r in db.q("SELECT user_id, gone_ts FROM relations WHERE kind='followers'")}
    assert gone == {"1": False, "2": False, "3": False, "4": True}   # 3 was seen again; 4 is still gone; 2 not marked


# -- 15: one install at a time ------------------------------------------------------------------------
def test_second_install_request_is_ignored(tmp_path, monkeypatch):
    from tthostkit import updater
    eng, s, db, dp, _ids = make_engine(tmp_path, monkeypatch)
    calls: list[str] = []

    def slow_apply(rel, *a, **k):
        calls.append(rel.version)
        time.sleep(0.3)
        return "done"

    monkeypatch.setattr(updater, "apply", slow_apply)
    eng.app_update = types.SimpleNamespace(version="9.9.9")

    async def go():
        return await asyncio.gather(eng.install_app_update(), eng.install_app_update())

    asyncio.run(go())
    assert calls == ["9.9.9"] and eng._installing is False
    asyncio.run(eng.install_app_update())                         # a later request works again
    assert len(calls) == 2


# -- 16: a post that slid into the listing is not new ------------------------------------------------
def test_split_new():
    fresh = [{"id": "a", "created_ts": 50}, {"id": "b", "created_ts": 200}, {"id": "c"}, {"id": "d", "created_ts": 100}]
    new, slid = logic.split_new(fresh, 100)
    assert [p["id"] for p in new] == ["b", "c", "d"] and [p["id"] for p in slid] == ["a"]
    assert logic.split_new(fresh, None) == (fresh, [])


def test_post_alerts(tmp_path, monkeypatch):
    eng, s, db, dp, (aid,) = make_engine(tmp_path, monkeypatch)
    s.set("posts.auto_download", False)
    s.set("posts.download_baseline", False)
    listing: list[dict] = []

    async def list_posts(handle, limit):
        return list(listing)

    monkeypatch.setattr(eng, "client", lambda acc=None: types.SimpleNamespace(list_posts=list_posts))

    def post(i: int) -> dict:
        return {"id": str(i), "created_ts": 1000.0 * i, "url": f"https://example.invalid/{i}", "title": f"post {i}", "kind": "video"}

    def check() -> int:
        asyncio.run(eng.check_posts(db.account(aid)))
        return n_events(db, "new_post")

    assert check() == 0 and not db.account(aid)["posts_baselined"]      # an empty first listing is no baseline
    listing[:] = [post(5), post(4), post(3)]
    assert check() == 0 and db.account(aid)["posts_baselined"] == 1     # existing posts, recorded silently
    listing[:] = [post(5), post(3), post(2)]                             # 4 was deleted, 2 slid in
    assert check() == 0 and "2" in db.known_post_ids(aid)
    listing[:] = [post(6), post(5), post(3)]
    assert check() == 1                                                  # a real new post is announced
    listing[:] = [post(6), post(5), post(3), {"id": "x", "url": "u", "title": "no date", "kind": "video"}]
    assert check() == 2                                                  # no date: announced rather than missed


# -- 17: numbers that are not numbers ------------------------------------------------------------------
def test_coerce_handles_infinity_and_nan():
    from tthostkit.settings_schema import FIELDS, coerce
    for key, f in FIELDS.items():
        if f.type in ("int", "float"):
            for bad in (float("inf"), float("-inf"), float("nan"), "Infinity", "nan", 10 ** 400):
                assert coerce(key, bad) == f.default, (key, bad)
    assert coerce("live.end_grace", 120.4) == 120 and coerce("live.min_free_gb", "7.5") == 7.5


# -- 18: small ones --------------------------------------------------------------------------------------
def test_connected_is_announced_when_the_chat_log_cannot_be_opened(tmp_path, monkeypatch):
    import TikTokLive
    from tthostkit.live import LiveSession

    class FakeClient:
        def __init__(self, unique_id="", **k):
            self.handlers = {}
            self.room_info = {"title": "hello"}
            self.room_id = 42
            self.web = None

        def on(self, ev):
            def deco(fn):
                self.handlers[ev.__name__] = fn
                return fn
            return deco

        def add_listener(self, ev, fn):
            pass

        async def start(self, fetch_room_info=True):
            await self.handlers["ConnectEvent"](None)
            return asyncio.ensure_future(REAL_SLEEP(0))

        async def disconnect(self):
            pass

    monkeypatch.setattr(TikTokLive, "TikTokLiveClient", FakeClient)
    blocker = tmp_path / "not_a_folder"
    blocker.write_text("x")
    got: list[str] = []
    sess = LiveSession("nova", 1, lambda kind, p: got.append(kind), chatlog=blocker / "chat.jsonl")
    asyncio.run(asyncio.wait_for(sess._connect_once(), 10))
    assert "connected" in got and sess.connected and sess._fh is None


def test_marker_on_a_closed_chat_log_does_not_raise(tmp_path):
    from tthostkit.live import LiveSession
    sess = LiveSession("nova", 1, lambda kind, p: None)
    sess._fh = open(tmp_path / "chat.jsonl", "a", encoding="utf-8")
    sess.mark("first")
    sess._fh.close()                       # the room's thread closed it a moment before
    assert sess.mark("second") > 0
    assert (tmp_path / "chat.jsonl").read_text(encoding="utf-8").count("marker") == 1


def test_updating_note_is_cleared_when_the_update_fails(tmp_path, monkeypatch):
    eng, s, db, dp, _ids = make_engine(tmp_path, monkeypatch)
    s.set("updates.yt_dlp", True)
    notes: list[str] = []
    eng.busy.connect(notes.append)

    async def broken(args, timeout=0, cwd=None):
        raise OSError("python not found")

    monkeypatch.setattr("tthostkit.engine_services.run_proc", broken)   # the file the update code is in
    with pytest.raises(OSError):
        asyncio.run(eng.run_updates())
    assert notes and notes[0] != "" and notes[-1] == ""


def test_a_failed_tool_update_is_tried_again_soon(tmp_path, monkeypatch):
    """A tool that was running when the update came (Windows will not replace it) must not wait a whole day."""
    eng, s, db, dp, _ids = make_engine(tmp_path, monkeypatch)
    s.set("updates.yt_dlp", True)
    answer = [(1, "", "ERROR: [WinError 5] Access is denied: 'gallery-dl.exe'")]

    async def pip(args, timeout=0, cwd=None):
        return answer[0]

    monkeypatch.setattr("tthostkit.engine_services.run_proc", pip)
    assert "Access is denied" in asyncio.run(eng.run_updates())
    assert db.one("SELECT value FROM meta WHERE key='last_update'") is None   # not counted as done
    answer[0] = (0, "Successfully installed gallery-dl-9.9", "")
    asyncio.run(eng.run_updates())
    assert db.one("SELECT value FROM meta WHERE key='last_update'") is not None


def test_gifter_pictures_are_still_noted_after_many_gifters(tmp_path, monkeypatch):
    eng, s, db, dp, _ids = make_engine(tmp_path, monkeypatch)
    eng._pic_seen.update(str(i) for i in range(20001))
    eng.want_viewer_pic({"id": "999999", "avatar": "https://example.invalid/a.jpg"})
    assert "999999" in eng._pic_seen and len(eng._pic_seen) < 20000


def test_lists_can_be_read_while_they_change(tmp_path, monkeypatch):
    eng, s, db, dp, _ids = make_engine(tmp_path, monkeypatch)
    eng.sessions["nova"] = types.SimpleNamespace(connected=True, chatlog=tmp_path / "c.jsonl")
    eng.recorders["nova"] = types.SimpleNamespace(ts_path=tmp_path / "r.ts")
    assert eng.busy_files() == {str(tmp_path / "c.jsonl"), str(tmp_path / "r.ts")}
    assert eng._overlay_account()["handle"] == "nova"


def test_an_account_set_not_to_use_the_sign_in_is_read_without_it(tmp_path, monkeypatch):
    """An account that blocked you is never read as you, while the others are."""
    eng, s, db, dp, ids = make_engine(tmp_path, monkeypatch)
    from tthostkit.session import cookie_file
    f = cookie_file(dp.cache)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    s.set("account.use_login", True)
    acc = db.account(ids[0])
    assert eng.client(acc).cookies_file and eng.client().cookies_file
    db.update_account(acc["id"], overrides={"account.use_login": False})
    assert eng.client(db.account(acc["id"])).cookies_file == ""
    s.set("account.use_login", False)                       # off for the app: off for every account
    db.update_account(acc["id"], overrides={"account.use_login": True})
    assert eng.client(db.account(acc["id"])).cookies_file == ""


def test_checks_other_than_live_wait_while_browse_is_used(tmp_path, monkeypatch):
    eng, s, db, dp, _ids = make_engine(tmp_path, monkeypatch)
    assert not eng.browsing()
    eng.note_browsing(True)
    assert eng.browsing() and 890 < eng.browse_until - time.time() <= 900   # ends by itself after 15 minutes
    s.set("account.browse_pause_minutes", 5)
    eng.note_browsing(True)
    assert 290 < eng.browse_until - time.time() <= 300
    s.set("account.pause_while_browsing", False)
    assert not eng.browsing()
    s.set("account.pause_while_browsing", True)
    eng.note_browsing(False)
    assert not eng.browsing()


def test_the_browser_says_chrome_without_the_qt_word():
    from tthostkit.ui.pages.browse import plain_chrome
    qt = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
          "QtWebEngine/6.140.0 Chrome/140.0.0.0 Safari/537.36")
    assert plain_chrome(qt) == ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                                "Chrome/140.0.0.0 Safari/537.36")
