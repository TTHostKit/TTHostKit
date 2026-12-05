import json
import time

from tthostkit import insights as ins
from tthostkit.settings_schema import EVENT_KINDS, _EVENT_DEFAULTS
from tthostkit.tiktok import parse_stories
from tthostkit.ui.rows import EVENT_STYLE

T0 = time.mktime((2026, 3, 2, 20, 0, 0, 0, 0, -1))  # a Monday, 20:00 local


def u(n):
    return {"id": str(n), "handle": f"user{n}", "nickname": f"User {n}"}


def comment(t, n, text="hi"):
    return {"t": "comment", "ts": T0 + t, "user": u(n), "text": text}


def gift(t, n, diamonds, count=1, name="Rose"):
    return {"t": "gift", "ts": T0 + t, "user": u(n), "gift": name, "count": count, "diamonds": diamonds}


def write_log(path, recs):
    path.write_text("\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")
    return str(path)


def test_sessions_of_one_room_become_one_broadcast():
    rows = [
        {"id": 1, "account_id": 1, "handle": "a", "room_id": "R1", "started_ts": 100, "ended_ts": 200, "peak_viewers": 5,
         "comments": 10, "diamonds": 50, "gifts": 2, "chatlog_path": "one.jsonl"},
        {"id": 2, "account_id": 1, "handle": "a", "room_id": "R1", "started_ts": 300, "ended_ts": 400, "peak_viewers": 9,
         "comments": 4, "diamonds": 0, "gifts": 0, "chatlog_path": "two.jsonl"},
        # same connection object reconnecting: cumulative counters, same log
        {"id": 3, "account_id": 1, "handle": "a", "room_id": "R1", "started_ts": 500, "ended_ts": 900, "peak_viewers": 7,
         "comments": 9, "diamonds": 20, "gifts": 1, "chatlog_path": "two.jsonl"},
        {"id": 4, "account_id": 1, "handle": "a", "room_id": "R2", "started_ts": 5000, "ended_ts": None, "peak_viewers": 3,
         "comments": 1, "diamonds": 0, "gifts": 0, "chatlog_path": "three.jsonl", "recording_path": "rec.mp4"},
    ]
    bl = ins.group_broadcasts(rows, now=6000, live={1: "R2"})  # the account is live in room R2 now
    assert not ins.group_broadcasts(rows, now=6000)[0]["open"]  # no end time alone does not mean still running
    assert [b["room_id"] for b in bl] == ["R2", "R1"]  # newest first
    old = bl[1]
    assert (old["start"], old["end"], old["peak_viewers"]) == (100, 900, 9)
    assert old["logs"] == ["one.jsonl", "two.jsonl"] and old["session_ids"] == [1, 2, 3]
    assert (old["comments"], old["diamonds"], old["gifts"]) == (19, 70, 3)  # 10 + max(4, 9), 50 + max(0, 20)
    assert bl[0]["open"] and bl[0]["recordings"] == ["rec.mp4"] and not old["open"]


def test_replayed_chat_after_a_reconnect_is_dropped(tmp_path):
    a = write_log(tmp_path / "a.jsonl", [{"t": "connect", "room_id": "R"}, comment(0, 1, "hello"), comment(30, 2, "nice")])
    b = write_log(tmp_path / "b.jsonl", [{"t": "connect", "room_id": "R"}, comment(100, 1, "hello"), comment(101, 2, "nice"),
                                         comment(102, 3, "new"), comment(200, 1, "hello")])
    (tmp_path / "broken.jsonl").write_text('{"t": "comment", "ts": 1}\n{"t": "comm', encoding="utf-8")
    ev = ins.load_events([b, a])
    assert [(e["user"]["id"], e["text"]) for e in ev] == [("1", "hello"), ("2", "nice"), ("3", "new"), ("1", "hello")]
    assert len(ins.read_log(tmp_path / "broken.jsonl")) == 1
    assert ins.read_log(tmp_path / "missing.jsonl") == []


def test_analyse_totals_leaderboards_and_guests():
    ev = [comment(5, 1), comment(10, 1), comment(70, 2), gift(75, 2, 500, 5), gift(80, 3, 10),
          {"t": "follow", "ts": T0 + 90, "user": u(4)},
          {"t": "stats", "ts": T0 + 20, "viewers": 40, "likes": 100}, {"t": "stats", "ts": T0 + 95, "viewers": 60, "likes": 180},
          {"t": "guests", "ts": T0 + 30, "guests": [{"key": "user:9", "handle": "guest9", "nickname": "G"}]},
          {"t": "guests", "ts": T0 + 100, "guests": [{"key": "user:9", "handle": "guest9", "nickname": "G", "left": True}]},
          {"t": "marker", "ts": T0 + 110, "note": "funny"}]
    a = ins.analyse(sorted(ev, key=lambda e: e["ts"]), T0, T0 + 180)
    assert (a["comments"], a["chatters"], a["gifts"], a["diamonds"], a["gifters"], a["follows"]) == (3, 2, 6, 510, 2, 1)
    assert (a["peak_viewers"], a["avg_viewers"], a["likes"]) == (60, 50, 180)
    assert len(a["series"]) == 4 and a["series"][1]["diamonds"] == 510 and a["series"][0]["viewers"] == 40
    assert a["top_gifters"][0]["handle"] == "user2" and a["top_gifters"][0]["diamonds"] == 500
    assert a["top_chatters"][0] == {"id": "1", "handle": "user1", "nickname": "User 1", "comments": 2}
    assert a["guests"] == [{"handle": "guest9", "nickname": "G", "first": T0 + 30, "last": T0 + 30}]
    kinds = [h["kind"] for h in a["highlights"]]
    assert "gift" in kinds and "marker" in kinds and "viewers" in kinds
    assert [h["ts"] for h in a["highlights"]] == sorted(h["ts"] for h in a["highlights"])


def test_highlights_find_spikes_relative_to_the_room():
    bins = [{"t": T0 + i * 60, "comments": 2, "diamonds": 0, "gifts": 0, "follows": 0, "viewers": None} for i in range(30)]
    bins[10]["comments"] = bins[11]["comments"] = 20
    bins[20].update(diamonds=900, gifts=3)
    bins[25]["follows"] = 4
    hl = ins.highlights(bins)
    chat = [h for h in hl if h["kind"] == "chat"]
    assert len(chat) == 1 and chat[0]["ts"] == T0 + 600 and chat[0]["dur"] == 120 and "40 comments" in chat[0]["detail"]
    assert [h["kind"] for h in hl] == ["chat", "gift", "follow"]
    assert ins.highlights([dict(b, comments=2) for b in bins[:5]]) == []  # a flat, quiet room has no highlights
    assert ins.highlights([]) == []


def test_supporters_and_best_times():
    b1 = [comment(0, 1), gift(10, 1, 100), comment(20, 2)]
    b2 = [comment(86400, 1), {"t": "follow", "ts": T0 + 86500, "user": u(2)}]
    rows = ins.supporters([b1, b2])
    assert rows[0]["handle"] == "user1" and rows[0]["diamonds"] == 100 and rows[0]["lives"] == 2 and rows[0]["comments"] == 2
    assert rows[1]["followed"] and rows[1]["lives"] == 2
    assert "user1,User 1,100,1,2,2" in ins.supporters_csv(rows)
    ev = [comment(i * 60, 1) for i in range(15)] + [gift(120, 2, 300)]
    bt = ins.best_times([ins.analyse(sorted(ev, key=lambda e: e["ts"]), T0, T0 + 15 * 60)])
    cell = bt["grid"][0][20]
    assert cell["comments"] == 15 and cell["diamonds"] == 300 and cell["minutes"] >= 15
    assert bt["best"] == (0, 20)
    assert ins.best_times([])["best"] is None


def test_editor_exports():
    hl = [{"ts": T0 + 65, "dur": 60, "kind": "chat", "label": "Chat spike", "detail": "40 comments in 1 min", "score": 3},
          {"ts": T0 + 3700, "dur": 0, "kind": "marker", "label": "Marked moment", "detail": "funny | bit", "score": 99}]
    assert ins.chapters_text(hl, T0).splitlines() == ["00:00 Start", "01:05 Chat spike: 40 comments in 1 min",
                                                      "01:01:40 Marked moment: funny | bit"]
    rows = ins.markers_csv(hl, T0).splitlines()
    assert rows[0].startswith("Name,Start,Duration") and rows[1].startswith("Chat spike,00:01:05,00:01:00,chat")
    edl = ins.markers_edl(hl, T0, "t")
    assert "001  001      V     C        01:01:05:00 01:01:05:01 01:01:05:00 01:01:05:01" in edl
    assert "|C:ResolveColorBlue |M:Chat spike - 40 comments in 1 min |D:1800" in edl
    assert "02:01:40:00" in edl and "funny   bit" in edl  # '|' would break the EDL field
    srt = ins.chat_srt([comment(-5, 1, "early"), comment(1.5, 1, " hello\nthere "), gift(3, 2, 10, 3)], T0, hold=4)
    assert srt.startswith("1\n00:00:01,500 --> 00:00:05,500\nUser 1: hello there\n")
    assert "2\n00:00:03,000 --> 00:00:07,000\nUser 2 sent Rose x3\n" in srt and "early" not in srt
    assert ins.chat_csv([comment(61, 1, "a,b")], T0).splitlines()[1].startswith('00:01:01,')
    assert ins.money(2000, 0.005, "$") == "$10.00"


def test_report_escapes_and_summarises():
    ev = [comment(5, 1, "<script>"), gift(30, 2, 400)]
    ev[0]["user"]["nickname"] = "<b>Bad</b>"
    a = ins.analyse(ev, T0, T0 + 600)
    page = ins.report_html({"handle": "host", "nickname": "Host <x>", "title": "", "peak_viewers": 12}, a, 0.005, "$")
    assert "<b>Bad</b>" not in page and "&lt;b&gt;Bad&lt;/b&gt;" in page and "Host &lt;x&gt;" in page
    assert "$2.00" in page and "Peak viewers" in page and "<svg" in page


def test_recordings_and_clip_maths(tmp_path):
    stamp = time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(T0 + 30))
    rec = tmp_path / f"host_{stamp}.mp4"
    rec.write_bytes(b"x")
    (tmp_path / "host_2020-01-01_00-00-00.mp4").write_bytes(b"x")
    (tmp_path / "notes.txt").write_text("x")
    assert ins.recording_start(rec) == T0 + 30 and ins.recording_start("clip.mp4") is None
    assert ins.recordings_for(tmp_path, T0, T0 + 3600) == [(rec, T0 + 30)]
    assert ins.recordings_for(tmp_path / "none", T0, T0 + 3600) == []
    assert ins.clip_window(T0 + 630, 60, T0 + 30, 15, 20) == (585.0, 95.0)
    assert ins.clip_window(T0 + 35, 0, T0 + 30, 15, 20) == (0.0, 25.0)  # clamped at the start of the file
    args = ins.clip_args("ffmpeg", rec, 585, 95, "out.mp4")
    assert args[args.index("-ss") + 1] == "585.000" and args.index("-ss") < args.index("-i") and "copy" in args
    assert "libx264" in ins.clip_args("ffmpeg", rec, 0, 5, "o.mp4", "exact")
    assert "-vn" in ins.clip_args("ffmpeg", rec, 0, 5, "o.m4a", "audio")


def test_stories_are_parsed_like_posts():
    meta = {"id": "7700000000000000001", "createTime": "1795000000", "desc": "", "video": {"duration": 10, "cover": "c.jpg"},
            "stats": {"playCount": 14, "diggCount": 2}}
    photo = {"id": "7700000000000000002", "createTime": "1795000100", "desc": " hi "}
    data = [[2, meta], [3, "https://v/x.mp4", dict(meta, type="video")], [2, photo],
            [3, "https://p/1.jpg", dict(photo, type="image")], [3, "https://p/2.jpg", dict(photo, type="image")], ["junk"]]
    st = parse_stories(data, "host")
    assert [s["id"] for s in st] == ["7700000000000000001", "7700000000000000002"]
    assert st[0] == {"id": "7700000000000000001", "kind": "story", "media": "video", "created_ts": 1795000000.0,
                     "title": "Story", "duration": 10, "views": 14, "likes": 2, "comments": None, "shares": None, "thumb_url": "c.jpg",
                     "url": "https://www.tiktok.com/@host/video/7700000000000000001"}
    assert st[1]["media"] == "photo" and st[1]["title"] == "hi" and "/photo/" in st[1]["url"]
    assert parse_stories([], "host") == []


def test_every_notifying_event_has_defaults_and_a_style():
    for kind, _label in EVENT_KINDS:
        assert kind in _EVENT_DEFAULTS
        assert kind in EVENT_STYLE


def test_account_library_folders(tmp_path):
    from tthostkit.paths import DataPaths, folder_stats
    dp = DataPaths(tmp_path)
    for root in (dp.downloads, dp.chatlogs, dp.clips):
        (root / "some.one" / "Stories").mkdir(parents=True)
    (dp.downloads / "some.one" / "Stories" / "a.mp4").write_bytes(b"12345")
    (dp.chatlogs / "some.one" / "log.jsonl").write_bytes(b"123")
    (dp.downloads / "other").mkdir()
    folders = dp.account_folders("some.one")
    assert folders == [dp.downloads / "some.one", dp.chatlogs / "some.one", dp.clips / "some.one"]
    assert folder_stats(folders) == (2, 8)
    assert dp.account_folders("") == [] and dp.account_folders("nobody") == []


def test_relations_cache_tracks_who_joined_and_left(tmp_path):
    from tthostkit.db import Database
    from tthostkit.tiktok import parse_relations_page
    page = {"userList": [{"user": {"id": 1, "uniqueId": "one", "nickname": "One", "avatarThumb": "a", "verified": True},
                          "stats": {"followerCount": 50}}, {"user": {"id": 2, "uniqueId": "two"}}, {"user": {}}, None],
            "hasMore": True, "minCursor": 170, "maxCursor": 0}
    users, more, cur = parse_relations_page(page)
    assert [u["id"] for u in users] == ["1", "2"] and more and cur == {"minCursor": "170", "maxCursor": "0"}
    assert users[0] == {"id": "1", "handle": "one", "nickname": "One", "avatar": "a", "followers": 50, "verified": True}
    assert parse_relations_page({}) == ([], False, {"minCursor": "0", "maxCursor": "0"})

    db = Database(tmp_path / "t.sqlite3")
    aid = db.add_account("host")
    three = [{"id": "1", "handle": "one"}, {"id": "2", "handle": "two"}, {"id": "3", "handle": "three"}]
    assert db.merge_relations(aid, "followers", three, complete=True, now=100) == (3, 0)
    # a capped read sees fewer people but must not mark the rest as gone
    assert db.merge_relations(aid, "followers", three[:1], complete=False, now=200) == (0, 0)
    assert db.merge_relations(aid, "followers", three[:2] + [{"id": "4", "handle": "four"}], complete=True, now=300) == (1, 1)
    assert db.relation_counts(aid, "followers") == {"total": 4, "current": 3, "gone": 1, "synced": 300}
    assert [r["handle"] for r in db.relations(aid, "followers", gone=True)] == ["three"]
    assert [r["handle"] for r in db.relations(aid, "followers", search="fou")] == ["four"]
    assert db.merge_relations(aid, "followers", three, complete=True, now=400) == (1, 1)  # three is back, four left
    assert db.relation_counts(aid, "following")["total"] == 0  # lists are kept apart
    db.remove_account(aid)
    assert db.relation_counts(aid, "followers")["total"] == 0


def test_a_story_lookup_that_fails_is_an_error_not_no_stories(monkeypatch):
    """5 Dec 2026: TikTok answered with a JavaScript challenge, gallery-dl gave up (or ran out of time) with
    nothing on its output, and that was read as an empty list: two stories were missed and nothing said why."""
    import asyncio
    import pytest
    from tthostkit import tiktok

    def run(code, out, err):
        async def fake(*_a, **_k):
            return code, out, err
        monkeypatch.setattr(tiktok, "run_proc", fake)
        return asyncio.run(tiktok.TikTokClient().list_stories("bunusari"))

    challenge = "[tiktok][warning] @bunusari: Failed to retrieve rehydration data (4/4)"
    for code, err in ((-1, "timed out after 120s"), (4, challenge), (1, "")):
        with pytest.raises(tiktok.TikTokError, match="story list failed"):
            run(code, "", err)
    assert run(0, "[]", "") == []                                  # a lookup that worked and found none: no stories
    assert run(0, "", "") == []
    one = '[[2, {"id": "7700000000000000001", "createTime": 1795000000, "stats": {"playCount": 3}}]]'
    assert [s["id"] for s in run(0, one, "")] == ["7700000000000000001"]
    assert [s["id"] for s in run(4, one, challenge)] == ["7700000000000000001"]   # what it did find is kept
