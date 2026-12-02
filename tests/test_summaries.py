"""The summary file kept per finished live (tthostkit/summaries.py): every view says the same with it as
without it, whatever state the summary is in, and nothing about it can break a page.
The names are made up; nothing here touches the network."""
from __future__ import annotations

import json
import os
import random
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tthostkit import analytics, cleanup, companion, hostdata, hostkit, replay, summaries  # noqa: E402
from tthostkit import insights as ins  # noqa: E402
from tests.test_perf_fixes import DAY, NOW, add_session, person, saved, saved_live, write_log  # noqa: E402,F401


@pytest.fixture(autouse=True)
def no_summaries_left_on():
    yield
    hostdata.keep_summaries(None)
    hostdata._CACHE.clear()


LIVES = 12  # the finished lives of `saved` that the views read between them: nova's ten and orion's two


def folder_of(s):
    return s.dp.cache / "summaries"


def shown(s, folder=None, full: bool = True) -> dict[str, str]:
    """Every view as text, read with nothing in memory: from the logs alone (folder None), or with summaries.
    Every analytics view of the phone, its people and lives pages, what the PC's pages work out from the same
    events, and the events and analysis all of them start from. full=False: only those events and analyses,
    of both accounts, and two of the views (every view is worked out from them and nothing else in the logs)."""
    hostdata.keep_summaries(folder)
    hostdata._CACHE.clear()
    if not full:
        api = companion.Api(s.db, s.api.settings, s.dp, None)
        quick = {f"insight {tab}": json.dumps(api.insight(tab, s.nova, "all"), sort_keys=True) for tab in ("overview", "gifting")}
        for b in hostdata.broadcasts(s.db, s.nova) + hostdata.broadcasts(s.db, s.orion):
            quick["a " + b["key"]] = json.dumps(b["a"], sort_keys=True)
            quick["events " + b["key"]] = json.dumps(b["events"], sort_keys=True)
        return quick
    api = companion.Api(s.db, s.api.settings, s.dp, None)  # a new one: nothing kept from an earlier reading
    out: dict[str, str] = {}
    for tab, _label in companion.INSIGHTS:
        for period in ("all", "30"):
            out[f"insight {tab} {period}"] = json.dumps(api.insight(tab, s.nova, period), sort_keys=True)
    ppl = api.people(s.nova, "all")
    out["people"] = json.dumps(ppl, sort_keys=True)
    for p in ppl["people"][:4]:
        out["person " + p["id"]] = json.dumps(api.person(s.nova, p["id"]), sort_keys=True)
    for row in api.lives(s.nova, 40)["lives"]:
        out["live " + row["key"]] = json.dumps(api.live(row["key"]), sort_keys=True)
        out["timeline " + row["key"]] = json.dumps(api.timeline(row["key"], 0, 5000), sort_keys=True)
    bl = hostdata.broadcasts(s.db, s.nova)
    assert len(ppl["people"]) > 5 and len(bl) >= 10          # there is something to compare
    out["scorecard"] = json.dumps(analytics.host_scorecard(bl, 0.005), sort_keys=True, default=str)
    out["supporter"] = json.dumps(hostkit.supporter_history("7002", bl), sort_keys=True, default=str)
    for b in bl:
        out["audience " + b["key"]] = json.dumps(analytics.audience(b["events"]), sort_keys=True, default=str)
        out["replay " + b["key"]] = json.dumps(replay.build_timeline(b["events"], b["start"]), sort_keys=True)
        out["csv " + b["key"]] = ins.chat_csv(b["events"], b["start"])
        out["a " + b["key"]] = json.dumps(b["a"], sort_keys=True)
        out["events " + b["key"]] = json.dumps(b["events"], sort_keys=True)
    return out


def count_reads(monkeypatch) -> list:
    """Every reading of chat logs from now on is noted in the list returned."""
    reads: list = []
    real = ins.load_events
    monkeypatch.setattr(ins, "load_events", lambda logs, slim=False: (reads.append(list(logs)), real(logs, slim))[1])
    return reads


def files(folder) -> list:
    return sorted(folder.glob("*" + summaries.SUFFIX)) if folder.is_dir() else []


def log_of(s, i: int) -> str:
    return str(s.dp.chatlogs / "nova" / f"live{i}.jsonl")


# -- 1. the same answers with no summary yet, and with one ---------------------------------------------------
def test_a_cold_and_a_warm_summary_give_every_view_unchanged(saved, monkeypatch):
    plain = shown(saved)
    folder = folder_of(saved)
    assert not folder.exists()                                   # without a folder to keep them in, none is written
    before = sorted(p for p in saved.dp.chatlogs.rglob("*"))
    reads = count_reads(monkeypatch)
    assert shown(saved, folder) == plain                         # cold: read from the logs, summaries left behind
    assert len(reads) == LIVES and len(files(folder)) == LIVES   # one summary per finished live
    assert sorted(p for p in saved.dp.chatlogs.rglob("*")) == before        # nothing is put beside the chat logs
    assert not list(folder.glob("*" + summaries.TMP_SUFFIX))                # and no half-written file stays
    reads.clear()
    analysed = []
    real = ins.analyse
    monkeypatch.setattr(ins, "analyse", lambda ev, *a, **k: (analysed.append(1), real(ev, *a, **k))[1])
    hostdata._CACHE.clear()
    bl = hostdata.broadcasts(saved.db, saved.nova)
    assert reads == [] and analysed == []                        # warm: no log is parsed, no analysis worked out again
    ev = bl[-1]["events"]
    mine = [e["user"] for e in ev if e["t"] == "comment" and e["user"]["id"] == "7001"]
    assert len(mine) > 3 and all(u is mine[0] for u in mine)     # still one dict for a viewer, not one per line
    assert len({id(e["t"]) for e in ev if e["t"] == "comment"}) == 1 and len({id(k) for e in ev for k in e if k == "ts"}) == 1
    assert "avatar" not in json.dumps(ev)
    monkeypatch.setattr(ins, "analyse", real)
    assert shown(saved, folder) == plain and reads == []         # warm: every view to the letter, from the summaries


def test_a_live_made_of_two_logs_is_one_summary_checked_against_both(saved, monkeypatch):
    plain = shown(saved)
    folder = folder_of(saved)
    shown(saved, folder)
    two = next(b for b in hostdata.grouped(saved.db, saved.nova) if len(b["logs"]) == 2)
    head = json.loads(summaries.path_for(folder, two["logs"]).read_bytes().split(b"\n", 1)[0])
    assert [x[0] for x in head["logs"]] == two["logs"] and head["v"] == summaries.VERSION
    assert all(x[1] == os.path.getsize(x[0]) and x[2] == os.stat(x[0]).st_mtime_ns for x in head["logs"])
    reads = count_reads(monkeypatch)
    st = os.stat(two["logs"][1])
    os.utime(two["logs"][1], ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000))   # the second log touched: same size, new time
    assert shown(saved, folder) == plain and reads == [two["logs"]]


# -- 2. a summary whose log has changed is not used, and is made again -----------------------------------------
def test_a_rewritten_log_is_read_again_and_its_summary_rebuilt(saved, monkeypatch):
    folder = folder_of(saved)
    old = shown(saved, folder)
    path = log_of(saved, 7)
    recs = [json.loads(x) for x in open(path, encoding="utf-8").read().splitlines()]
    gone = "7001"                                               # one person taken out of the log, as erasing them does
    kept = []
    for r in recs:
        if isinstance(r.get("user"), dict) and r["user"].get("id") == gone:
            continue
        if r["t"] == "people":
            r = dict(r, rows=[x for x in r["rows"] if x["user"]["id"] != gone])
        if r["t"] == "rank":
            r = dict(r, top=[x for x in r["top"] if x["id"] != gone])
        kept.append(r)
    assert len(kept) < len(recs)
    was = summaries.path_for(folder, [path]).read_bytes()
    write_log(saved.dp.chatlogs / "nova" / "live7.jsonl", kept)
    plain = shown(saved)                                        # the truth now, from the logs alone
    assert plain != old
    reads = count_reads(monkeypatch)
    assert shown(saved, folder) == plain                        # the stale summary is not believed
    assert reads == [[path]]                                    # only that live was read again
    now = summaries.path_for(folder, [path]).read_bytes()
    mark = '"id":"%s"' % gone
    assert mark in summaries.zlib.decompress(was.split(b"\n", 1)[1]).decode()
    assert now != was and mark not in summaries.zlib.decompress(now.split(b"\n", 1)[1]).decode()  # nothing of them is left in it
    reads.clear()
    assert shown(saved, folder) == plain and reads == []        # and the new summary is used from then on


def test_a_log_with_the_same_size_and_a_new_time_is_read_again(saved, monkeypatch):
    folder = folder_of(saved)
    shown(saved, folder)
    path = log_of(saved, 2)
    text = open(path, encoding="utf-8", newline="").read()
    assert "dance" in text
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text.replace("dance", "waltz"))                # as many bytes as before
    st = os.stat(path)
    os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns + 5_000_000_000))
    assert os.path.getsize(path) == st.st_size
    plain = shown(saved)
    reads = count_reads(monkeypatch)
    got = shown(saved, folder)
    assert got == plain and reads == [[path]] and "waltz" in got["events " + hostdata.grouped(saved.db, saved.nova)[7]["key"]]


def test_a_log_that_changes_while_it_is_read_leaves_no_summary(saved, monkeypatch):
    folder = folder_of(saved)
    path = log_of(saved, 9)
    real = ins.load_events

    def slow(logs, slim=False):
        ev = real(logs, slim)
        if list(logs) == [path]:                                # a line is added after the reading began
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"t": "comment", "user": person(3), "text": "late", "ts": NOW - DAY}) + "\n")
        return ev

    monkeypatch.setattr(ins, "load_events", slow)
    shown(saved, folder)
    assert len(files(folder)) == LIVES - 1 and not summaries.path_for(folder, [path]).exists()
    monkeypatch.setattr(ins, "load_events", real)
    assert shown(saved, folder) == shown(saved)                 # the late line is there the next time


# -- 3. a summary that cannot be trusted is the same as none ----------------------------------------------------
@pytest.mark.parametrize("damage", ["cut short", "rubbish", "empty", "rubbish after the header", "not zlib", "fewer events",
                                    "a list", "users missing"])
def test_a_corrupt_summary_falls_back_to_the_log(saved, monkeypatch, damage):
    plain = shown(saved, full=False)
    folder = folder_of(saved)
    shown(saved, folder, full=False)
    path = log_of(saved, 5)
    f = summaries.path_for(folder, [path])
    raw = f.read_bytes()
    head, body = raw.split(b"\n", 1)
    inner = json.loads(summaries.zlib.decompress(body))

    def again(obj, h=None):
        return (json.dumps(h).encode() if h else head) + b"\n" + summaries.zlib.compress(json.dumps(obj).encode())

    f.write_bytes({
        "cut short": raw[:len(raw) // 2],
        "rubbish": os.urandom(300),
        "empty": b"",
        "rubbish after the header": head + b"\n" + os.urandom(200),
        "not zlib": head + b"\n" + json.dumps(inner).encode(),
        "fewer events": again(dict(inner, events=dict(inner["events"], events=inner["events"]["events"][:-3]))),
        "a list": again([1, 2, 3]),
        "users missing": again(dict(inner, events=dict(inner["events"], users=inner["events"]["users"][:2]))),
    }[damage])
    reads = count_reads(monkeypatch)
    assert shown(saved, folder, full=False) == plain                        # no error reaches a page, and the answers are right
    assert reads == [[path]]
    assert f.read_bytes() == raw                                # and a good summary took its place


def test_a_summary_of_another_version_or_other_code_is_made_again(saved, monkeypatch):
    plain = shown(saved)
    folder = folder_of(saved)
    shown(saved, folder)
    f = summaries.path_for(folder, [log_of(saved, 5)])
    head, body = f.read_bytes().split(b"\n", 1)
    h = json.loads(head)
    f.write_bytes(json.dumps(dict(h, v=summaries.VERSION + 1)).encode() + b"\n" + body)   # written by a later app
    reads = count_reads(monkeypatch)
    assert shown(saved, folder) == plain and len(reads) == 1
    assert json.loads(f.read_bytes().split(b"\n", 1)[0])["v"] == summaries.VERSION
    reads.clear()
    monkeypatch.setattr(summaries, "VERSION", summaries.VERSION + 1)     # this app is the later one: none of them counts
    assert shown(saved, folder) == plain and len(reads) == LIVES
    reads.clear()
    assert shown(saved, folder) == plain and reads == []
    monkeypatch.setattr(summaries, "_code", ["0.0.0", 1, 2])             # the code that reads logs has changed
    assert shown(saved, folder) == plain and len(reads) == LIVES
    reads.clear()
    assert shown(saved, folder) == plain and reads == []


def test_the_kept_analysis_is_only_used_for_the_same_start_and_end(saved, monkeypatch):
    folder = folder_of(saved)
    shown(saved, folder)
    row = saved.db.one("SELECT id, ended_ts FROM live_sessions WHERE chatlog_path=?", (log_of(saved, 8),))
    saved.db.x("UPDATE live_sessions SET ended_ts=? WHERE id=?", (row["ended_ts"] + 1800, row["id"]))   # it ran half an hour longer
    plain = shown(saved)
    reads = count_reads(monkeypatch)
    assert shown(saved, folder) == plain and reads == []        # the events still stand; the analysis was worked out anew
    analysed = []
    real = ins.analyse
    monkeypatch.setattr(ins, "analyse", lambda ev, *a, **k: (analysed.append(1), real(ev, *a, **k))[1])
    hostdata._CACHE.clear()
    hostdata.broadcasts(saved.db, saved.nova)
    assert reads == [] and analysed == []                       # and kept, so the next start has it ready


# -- 4. a live in progress is never summarised --------------------------------------------------------------------
def test_an_open_live_is_read_from_its_log_and_never_summarised(saved, monkeypatch):
    start = NOW - 900
    recs = saved_live(11, start, random.Random(3), minutes=14)
    path = write_log(saved.dp.chatlogs / "nova" / "now.jsonl", recs)
    add_session(saved.db, saved.nova, "R-now", start, None, path)
    saved.db.x("UPDATE accounts SET is_live=1, room_id=? WHERE id=?", ("R-now", saved.nova))
    assert hostdata.grouped(saved.db, saved.nova)[0]["open"]
    plain = shown(saved)
    folder = folder_of(saved)
    reads = count_reads(monkeypatch)
    assert shown(saved, folder) == plain
    assert len(files(folder)) == LIVES and not summaries.path_for(folder, [path]).exists()
    reads.clear()
    with open(path, "a", encoding="utf-8") as fh:               # the live goes on
        fh.write(json.dumps({"t": "comment", "user": person(2), "text": "still here", "ts": NOW - 5}) + "\n")
    plain = shown(saved)
    reads.clear()
    assert shown(saved, folder) == plain and reads == [[path]]  # only the open live is read, every time
    assert not summaries.path_for(folder, [path]).exists()
    saved.db.x("UPDATE live_sessions SET ended_ts=? WHERE chatlog_path=?", (NOW - 1, path))   # it ends
    saved.db.x("UPDATE accounts SET is_live=0 WHERE id=?", (saved.nova,))
    plain = shown(saved)
    reads.clear()
    assert shown(saved, folder) == plain and reads == [[path]] and summaries.path_for(folder, [path]).exists()
    reads.clear()
    assert shown(saved, folder) == plain and reads == []


# -- 5. writing cannot break anything -----------------------------------------------------------------------------
def test_a_summary_that_cannot_be_written_changes_nothing(saved, monkeypatch, caplog):
    plain = shown(saved)
    blocked = saved.dp.cache / "summaries"
    blocked.write_text("a file where the folder should be")
    assert shown(saved, blocked) == plain                       # the folder cannot be made
    blocked.unlink()
    folder = folder_of(saved)
    real = os.replace

    def refuse(a, b):
        if str(b).endswith(summaries.SUFFIX):
            raise PermissionError("in use")
        return real(a, b)

    with monkeypatch.context() as m:
        m.setattr(summaries.os, "replace", refuse)
        assert shown(saved, folder) == plain                    # the last step fails: nothing kept, nothing left over
    assert list(folder.iterdir()) == []
    assert "summary not written" in caplog.text
    assert shown(saved, folder) == plain and len(files(folder)) == LIVES
    assert shown(saved, saved.dp.root / "no" / "such" / "folder" / "yet") == plain   # made when first needed


def test_writing_leaves_the_events_in_memory_as_they_were(tmp_path):
    u = {"id": "7001", "handle": "viewer1.demo", "nickname": "Viewer 1"}
    half = "\ud83d"                                             # half an emoji, as a cut-off name arrives
    ev = [{"t": "comment", "user": u, "text": "hello " + half, "ts": 1.5},
          {"t": "likes", "ts": 2, "by": [{"user": u, "count": 3}, {"count": 1}, "odd"]},
          {"t": "people", "ts": 3, "rows": [{"user": u, "comments": 1}, {"user": {"id": "7002", "nickname": half}, "comments": 0}]},
          {"t": "gift", "user": None, "diamonds": 5, "ts": 4, "mid": "m1"}, {"t": "follow", "user": True, "ts": 5},
          {"t": "stats", "ts": 6, "viewers": 10 ** 30, "likes": -0.0, "odd": float("inf")}, {"t": 7, "ts": 7, "user": u}]
    copy = json.loads(json.dumps(ev))
    log = write_log(tmp_path / "ChatLogs" / "nova.demo" / "one.jsonl", [{"t": "connect", "ts": 1}])
    st = summaries.stamp([log])
    assert summaries.write(tmp_path / "s", st, ev, 1, 9, {"comments": 1})
    assert ev == copy and ev[0]["user"] is u and ev[1]["by"][0]["user"] is u    # the caller's events were not touched
    got = summaries.read(tmp_path / "s", st)
    back = got["events"]
    assert back == ev and json.dumps(back) == json.dumps(ev)    # to the letter, the order of the fields too
    assert back[0]["user"] is back[1]["by"][0]["user"] is back[2]["rows"][0]["user"] is back[6]["user"]
    assert (got["a"], got["start"], got["end"]) == ({"comments": 1}, 1, 9)
    assert not summaries.write(tmp_path / "s2", st, [{"t": "comment", "user": 3, "ts": 1}], 1, 9, None)   # a number for a viewer: not kept
    assert not summaries.write(tmp_path / "s2", st, [{"t": "likes", "by": [{"user": 0}], "ts": 1}], 1, 9, None)
    assert summaries.write(tmp_path / "s3", st, ev, 1, 9, {"odd": float("nan")})          # an analysis that would not read back the same
    assert summaries.read(tmp_path / "s3", st)["a"] is None and summaries.read(tmp_path / "s3", st)["events"] == ev
    assert summaries.stamp([]) is None and summaries.stamp([log, str(tmp_path / "missing.jsonl")]) is None
    assert summaries.read(tmp_path / "nowhere", st) is None


# -- 6. what no chat log stands behind is cleared away ---------------------------------------------------------------
def test_summaries_are_disposable_cache_and_orphans_are_pruned(saved):
    assert "summaries" in cleanup.CACHE_DISPOSABLE
    plain = shown(saved)
    folder = folder_of(saved)
    shown(saved, folder)
    listed = cleanup._kind_files(cleanup._roots(saved.dp), "cache", None)
    assert sorted(listed) == files(folder)                      # cleanup counts them, and may remove them
    assert summaries.prune(folder) == 0 and len(files(folder)) == LIVES    # every one still has its log behind it
    used, idle = summaries.path_for(folder, [log_of(saved, 6)]), summaries.path_for(folder, [log_of(saved, 5)])
    for f in (used, idle):
        os.utime(f, (NOW - 20 * DAY, NOW - 20 * DAY))
    assert summaries.read(folder, summaries.stamp([log_of(saved, 6)])) is not None
    assert used.stat().st_mtime > NOW - DAY and idle.stat().st_mtime < NOW - 19 * DAY   # one in use is kept young for clean-up
    gone, changed = log_of(saved, 0), log_of(saved, 1)
    os.unlink(gone)
    with open(changed, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"t": "marker", "ts": NOW - 40 * DAY, "note": "added later"}) + "\n")
    old_tmp, new_tmp, other = folder / ("x" + summaries.TMP_SUFFIX), folder / ("y" + summaries.TMP_SUFFIX), folder / "notes.txt"
    for f in (old_tmp, new_tmp, other):
        f.write_text("x")
    os.utime(old_tmp, (NOW - 7200, NOW - 7200))
    stray = folder / ("0" * 40 + summaries.SUFFIX)              # a summary under a name that is not its own
    stray.write_bytes(summaries.path_for(folder, [log_of(saved, 2)]).read_bytes())
    assert summaries.prune(folder) == 4
    assert len(files(folder)) == LIVES - 2 and not old_tmp.exists() and new_tmp.exists() and other.exists()
    assert not summaries.path_for(folder, [gone]).exists() and not summaries.path_for(folder, [changed]).exists()
    summaries.drop(folder, [log_of(saved, 3)])
    summaries.drop(folder, [log_of(saved, 3)])                  # twice is fine
    assert len(files(folder)) == LIVES - 3
    for f in files(folder):
        f.unlink()                                              # cleanup emptied the cache
    assert summaries.prune(saved.dp.root / "never there") == 0
    write_log(saved.dp.chatlogs / "nova" / "live0.jsonl", saved_live(0, NOW - 41 * DAY - 7200, random.Random(7)))
    plain = shown(saved)
    assert shown(saved, folder) == plain and len(files(folder)) == LIVES   # and they are simply made again


def test_keep_summaries_tidies_on_a_helper_thread(tmp_path):
    folder = tmp_path / "Cache" / "summaries"
    folder.mkdir(parents=True)
    orphan = folder / ("1" * 40 + summaries.SUFFIX)
    orphan.write_bytes(b'{"v": 1, "logs": [["' + b"gone.jsonl" + b'", 1, 2]]}\n')
    hostdata.keep_summaries(folder, tidy=True)
    for _ in range(200):
        if not orphan.exists():
            break
        time.sleep(0.02)
    assert not orphan.exists() and hostdata._SUMMARIES == folder
