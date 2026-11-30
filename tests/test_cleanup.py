"""Data management: rules, preview and removal."""
import os
import time

from tiktokwatch import cleanup, paths
from tiktokwatch.db import Database

DAY = 86400.0


def make(tmp_path):
    dp = paths.DataPaths(tmp_path / "data").ensure()
    for p in (dp.clips, dp.exports):
        p.mkdir(parents=True, exist_ok=True)
    db = Database(dp.db)
    aid = db.add_account("host.demo")
    other = db.add_account("other.demo")
    now = time.time()

    def f(folder, name, age_days, size=1000):
        folder.mkdir(parents=True, exist_ok=True)
        p = folder / name
        p.write_bytes(b"x" * size)
        t = now - age_days * DAY
        os.utime(p, (t, t))
        return p

    files = {
        "old_rec": f(dp.recordings / "host.demo", "host.demo_old.mp4", 40, 5000),
        "new_rec": f(dp.recordings / "host.demo", "host.demo_new.mp4", 2, 7000),
        "other_rec": f(dp.recordings / "other.demo", "other.demo_old.mp4", 50, 3000),
        "fresh_rec": f(dp.recordings / "host.demo", "host.demo_now.ts", 0, 9000),
        "old_log": f(dp.chatlogs / "host.demo", "old.jsonl", 40),
        "old_post": f(dp.downloads / "host.demo", "post.mp4", 90, 2000),
    }
    sid = db.start_session(aid, "room1", "t", str(files["old_log"]))
    db.update_session(sid, recording_path=str(files["old_rec"]), ended_ts=now - 40 * DAY)
    db.add_post(aid, {"id": "p1", "url": "u", "title": "t", "kind": "video"}, baseline=False)
    db.x("UPDATE posts SET downloaded=1, file_path=? WHERE id='p1'", (str(files["old_post"]),))
    for age in (400, 200, 10):
        db.add_event("new_post", "old" if age > 100 else "new", "", aid, "host.demo", ts=now - age * DAY)
        db.x("INSERT INTO profile_history(account_id, ts, followers) VALUES(?,?,?)", (aid, now - age * DAY, 1))
    return dp, db, aid, other, files, now


def test_nothing_is_removed_without_a_rule(tmp_path):
    dp, db, _aid, _o, _files, now = make(tmp_path)
    assert cleanup.plan(dp, db, {}, now=now) == {}
    inv = cleanup.inventory(dp, db)
    assert inv["recordings"]["count"] == 4 and inv["recordings"]["bytes"] == 24000
    assert inv["activity"]["count"] == 3 and inv["chatlogs"]["count"] == 1


def test_rules_preview_and_apply(tmp_path):
    dp, db, aid, _o, files, now = make(tmp_path)
    pl = cleanup.plan(dp, db, {"recordings": 30, "chatlogs": 30, "downloads": 30, "activity": 100, "history": 300}, now=now)
    assert {f.name for f in pl["recordings"]["files"]} == {"host.demo_old.mp4", "other.demo_old.mp4"}
    assert pl["recordings"]["bytes"] == 8000 and pl["activity"]["rows"] == 2 and pl["history"]["rows"] == 1
    assert cleanup.totals(pl) == {"files": 4, "bytes": 11000, "rows": 3}
    assert all(f.exists() for f in files.values())             # a preview removes nothing
    binned = []
    done = cleanup.apply(pl, db, lambda p: (binned.append(p), os.remove(p))[0] is None)
    assert done["files"] == 4 and done["rows"] == 3 and not done["failed"] and len(binned) == 4
    assert not files["old_rec"].exists() and files["new_rec"].exists() and files["fresh_rec"].exists()
    s = db.one("SELECT recording_path, chatlog_path FROM live_sessions")
    assert s["recording_path"] is None and s["chatlog_path"] is None   # no pointers to missing files
    p = db.one("SELECT downloaded, file_path FROM posts WHERE id='p1'")
    assert p["downloaded"] == 0 and p["file_path"] is None
    assert db.one("SELECT COUNT(*) n FROM events")["n"] == 1
    assert not (dp.recordings / "other.demo").exists()         # an emptied folder is tidied away
    assert cleanup.plan(dp, db, {"recordings": 30, "activity": 100}, now=now) == {}  # nothing left to do


def test_one_account_busy_files_and_size_cap(tmp_path):
    dp, db, aid, _o, files, now = make(tmp_path)
    one = cleanup.plan(dp, db, {"recordings": 30}, account={"id": aid, "handle": "host.demo"}, now=now)
    assert [f.name for f in one["recordings"]["files"]] == ["host.demo_old.mp4"]
    held = cleanup.plan(dp, db, {"recordings": 30}, busy={str(files["old_rec"])}, now=now)
    assert [f.name for f in held["recordings"]["files"]] == ["other.demo_old.mp4"]   # a file in use is kept
    cap = cleanup.plan(dp, db, {}, max_recordings_gb=9000 / cleanup.GB, now=now)
    # 15,000 bytes of settled recordings must fit in 9,000: the two oldest go, the newest stays
    assert {f.name for f in cap["recordings"]["files"]} == {"other.demo_old.mp4", "host.demo_old.mp4"}
    assert files["fresh_rec"] not in cap["recordings"]["files"]   # written in the last hour: left alone
    failed = cleanup.apply(one, db, lambda p: False)
    assert failed["files"] == 0 and failed["failed"] == [str(files["old_rec"])] and files["old_rec"].exists()
    assert cleanup.fmt_size(1536) == "2 KB" and cleanup.fmt_size(5 * cleanup.GB) == "5.0 GB"
