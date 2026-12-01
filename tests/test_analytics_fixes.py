"""Numbers a host decides on: each test is one wrong total that was found, with the right one."""
import json
import os
import time
import types

from tthostkit import analytics, battle, gifters, hostdata, hostjobs, live as live_mod, views
from tthostkit import hostintel as hi
from tthostkit import hostkit as hk
from tthostkit import insights as ins
from tthostkit.db import Database
from tests.test_analytics import DAY, U, gift, live

HOUR = 3600.0


def write_log(path, recs):
    path.write_text("\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")
    return str(path)


def add_session(db, aid, room, start, end, log=""):
    return db.x("INSERT INTO live_sessions(account_id, room_id, started_ts, ended_ts, chatlog_path) VALUES(?,?,?,?,?)",
                (aid, room, start, end, log))


def fresh_db(tmp_path):
    hostdata._CACHE.clear()
    return Database(tmp_path / "t.db")


# -- 1. a live that never got an end time ----------------------------------------------------------
def test_a_live_cut_off_months_ago_is_one_hour_long_not_thousands(tmp_path):
    db = fresh_db(tmp_path)
    aid = db.add_account("nova")
    t0 = time.time() - 90 * DAY
    log = tmp_path / "cut.jsonl"
    write_log(log, [{"t": "connect", "ts": t0, "room_id": "R1"}, {"t": "gift", "ts": t0 + 60, "user": U[1], "gift": "Rose", "count": 1, "diamonds": 600},
                    {"t": "comment", "ts": t0 + HOUR, "user": U[2], "text": "bye"}])
    os.utime(log, (t0 + HOUR, t0 + HOUR))
    add_session(db, aid, "R1", t0, None, str(log))             # the app crashed: no ended_ts was ever written
    b = hostdata.broadcasts(db, aid)[0]
    assert not b["open"] and b["end"] == t0 + HOUR              # it ended at the last line of its chat log
    h = views.headline([b])
    assert h["seconds"] == HOUR and round(h["diamonds_per_hour"]) == 600   # was about 0.28 an hour over 2,160 hours

    # the same row counts as in progress only while the account is live now, or its log is still being written
    db.update_account(aid, is_live=1, room_id="R1")
    assert hostdata.broadcasts(db, aid)[0]["open"]
    db.update_account(aid, is_live=1, room_id="R9")             # live now, but in another room: that old row is not it
    assert not hostdata.broadcasts(db, aid)[0]["open"]
    db.update_account(aid, is_live=0)
    os.utime(log, None)                                         # written a moment ago
    assert hostdata.broadcasts(db, aid)[0]["open"]


def test_only_the_newest_live_of_an_account_can_be_in_progress(tmp_path):
    rows = [{"id": 1, "account_id": 1, "room_id": "", "started_ts": 1000, "ended_ts": None, "chatlog_path": ""},
            {"id": 2, "account_id": 1, "room_id": "", "started_ts": 90000, "ended_ts": None, "chatlog_path": ""}]
    bl = ins.group_broadcasts(rows, now=90500, live={1: ""})
    assert [(b["start"], b["open"]) for b in bl] == [(90000, True), (1000, False)]
    assert bl[1]["end"] == 1000                                 # no log at all: its start is the last resort
    empty = tmp_path / "none.jsonl"
    empty.write_text("", encoding="utf-8")
    os.utime(empty, (5000, 5000))
    assert ins.log_end(empty) == 5000 and ins.log_end(tmp_path / "missing.jsonl") == 0.0   # no timed line: the file's own time


# -- 2. "all time" means all, and the same on the phone and the PC ----------------------------------
def test_all_time_is_not_cut_by_other_accounts_and_the_cap_is_said(tmp_path):
    db = fresh_db(tmp_path)
    nova, orion = db.add_account("nova"), db.add_account("orion")
    old = time.time() - 400 * DAY
    for i in range(3):
        add_session(db, nova, f"N{i}", old + i * DAY, old + i * DAY + HOUR)
    c = db.conn()
    c.executemany("INSERT INTO live_sessions(account_id, room_id, started_ts, ended_ts) VALUES(?,?,?,?)",
                  [(orion, f"O{i}", old + 10 * DAY + i * 7200, old + 10 * DAY + i * 7200 + HOUR) for i in range(2001)])
    c.commit()
    assert all(r["account_id"] == orion for r in db.sessions(2000))      # the newest 2,000 rows are all orion's
    assert len(hostdata.grouped(db, nova)) == 3                          # was 0: nova's lives fell off the end
    assert len(db.sessions_for(orion)) == 2001
    assert hostdata.ALL_LIVES == 400 and len(hostdata.broadcasts(db, orion)) == 400    # one cap for phone and PC
    assert hostdata.capped(db, orion) and not hostdata.capped(db, nova)
    assert hostdata.cap_note(db, orion, 0.0) == "Showing the newest 400 lives."
    assert hostdata.cap_note(db, orion, time.time() - 30 * DAY) == "" and hostdata.cap_note(db, nova, 0.0) == ""


def test_the_phone_says_when_all_time_was_capped(tmp_path):
    from tthostkit import companion
    from tthostkit.settings import Settings
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    dp = s.data_paths().ensure()
    hostdata._CACHE.clear()
    db = Database(dp.db)
    aid = db.add_account("orion")
    t0 = time.time() - 30 * DAY
    c = db.conn()
    c.executemany("INSERT INTO live_sessions(account_id, room_id, started_ts, ended_ts) VALUES(?,?,?,?)",
                  [(aid, f"O{i}", t0 + i * 600, t0 + i * 600 + 300) for i in range(3)])
    c.commit()
    api = companion.Api(db, s, dp, None)
    old, hostdata.ALL_LIVES = hostdata.ALL_LIVES, 2
    try:
        hostdata.broadcasts.__defaults__ = (2,)
        hostdata.capped.__defaults__ = (2,)
        hostdata.cap_note.__defaults__ = (2,)
        allv = api.insight("overview", aid, "all")
        week = api.insight("overview", aid, "7")
    finally:
        hostdata.ALL_LIVES = old
        hostdata.broadcasts.__defaults__ = (old,)
        hostdata.capped.__defaults__ = (old,)
        hostdata.cap_note.__defaults__ = (old,)
    assert allv["lives"] == 2 and allv["view"]["note"].endswith("Showing the newest 2 lives.")
    assert "Showing the newest" not in (week["view"]["note"] or "")


# -- 3. follower gains for an account too large to list -----------------------------------------------
def _followers(db, aid, n, ts, first=0):
    c = db.conn()
    c.executemany("INSERT INTO relations(account_id, kind, user_id, first_seen, last_seen) VALUES(?,?,?,?,?)",
                  [(aid, "followers", f"{aid}-{i}", ts, ts) for i in range(first, first + n)])
    c.commit()


def test_people_first_seen_later_are_not_gains_when_the_list_is_not_whole(tmp_path):
    db = fresh_db(tmp_path)
    big, small = db.add_account("nova"), db.add_account("orion")
    db.update_account(big, followers=50_000)
    _followers(db, big, 5000, 1000.0)                 # the first read: 5,000 of 50,000
    _followers(db, big, 1000, 90_000.0, first=5000)   # a later read hands out another part of the same old list
    db.x("UPDATE relations SET gone_ts=95000 WHERE user_id=?", (f"{big}-1",))
    assert not hostdata.follower_list_whole(db, big)                   # 5,999 stored of 50,000
    ch = hostdata.follower_changes(db, big)
    assert [c["kind"] for c in ch] == ["loss"]                         # was 1,000 "gains" and 1 loss
    db.update_account(small, followers=100)
    _followers(db, small, 95, 1000.0)
    _followers(db, small, 3, 90_000.0, first=95)
    assert hostdata.follower_list_whole(db, small)                     # 98 stored of 100
    assert sum(1 for c in hostdata.follower_changes(db, small) if c["kind"] == "gain") == 3
    assert not hostdata.follower_list_whole(db, small, cap=50)         # more followers than a read ever fetches
    assert hostdata.follower_changes(db, small, cap=50) == []
    assert "cannot be named" in hostdata.GAINS_NOTE and "—" not in hostdata.GAINS_NOTE


# -- 4. this month against the same stretch of last month ------------------------------------------------
def test_this_month_is_compared_with_the_same_days_of_last_month():
    now = time.mktime((2026, 12, 2, 12, 0, 0, 0, 0, -1))               # 2 December, midday: 1.5 days in
    ps, pe = views.previous_range("month", now)
    assert time.localtime(ps)[:5] == (2026, 11, 1, 0, 0) and time.localtime(pe)[:5] == (2026, 11, 2, 12, 0)   # was all of November
    nov = [{"start": time.mktime((2026, 11, d, 20, 0, 0, 0, 0, -1)), "a": {"diamonds": 1000}} for d in range(1, 31)]
    before = views.within(nov, ps, pe)
    assert len(before) == 1                                            # 1,000 diamonds to compare with, not 30,000
    assert views.change(1000, sum(b["a"]["diamonds"] for b in before)) == "no change"      # was -97%
    ys, ye = views.previous_range("year", now)
    assert time.localtime(ys)[:3] == (2025, 1, 1) and ye - ys == now - views.period_range("year", now)[0]
    ls, le = views.previous_range("last_month", now)
    assert time.localtime(ls)[:3] == (2026, 10, 1) and time.localtime(le)[:3] == (2026, 11, 1)   # whole months: unchanged


# -- 5. two currencies are never added under one symbol ---------------------------------------------------
def test_all_accounts_gifting_keeps_each_currency_apart():
    by = {"nova": [live(0, [gift(60, 1, 1000)])], "orion": [live(0, [gift(90, 2, 500)])]}
    start, end = by["nova"][0]["start"], by["nova"][0]["start"] + DAY
    mixed = lambda h: (0.004, "£") if h == "orion" else (0.005, "$")  # noqa: E731
    v = views.gifting(by, "", start, end, mixed, None, "day")
    t = {x.label: x for x in v.tiles}
    assert t["Diamonds"].value == "1,500" and t["Estimated value"].value == "$5.00 + £2.00"     # was "$7.00"
    day = lambda view: next(r for r in view.tables[0].rows if r[3] == "1,500")  # noqa: E731
    assert day(v)[4] == "$5.00 + £2.00" and all(r[4] == "–" for r in v.tables[0].rows if r[3] == "0")
    same = lambda h: (0.004, "$") if h == "orion" else (0.005, "$")  # noqa: E731
    v2 = views.gifting(by, "", start, end, same, None, "day")
    assert {x.label: x for x in v2.tiles}["Estimated value"].value == "$7.00" and day(v2)[4] == "$7.00"
    one = views.gifting(by, "orion", start, end, mixed, None, "day")
    assert {x.label: x for x in one.tiles}["Estimated value"].value == "£2.00"
    assert views.money_by_currency([(1200.0, "$"), (3.5, "£")], 1000) == "$1,200 + £3.50"


def test_a_rival_in_another_currency_is_ranked_on_diamonds():
    mine, theirs = [live(0, [gift(60, 1, 1000)])], [live(0, [gift(60, 2, 900)])]
    rate = lambda h: (0.01, "£") if h == "orion" else (0.005, "$")  # noqa: E731
    row = next(r for r in hi.rival("nova", mine, "orion", theirs, rate).tables[0].rows if r[0] == "Estimated value")
    assert row == ["Estimated value", "$5.00", "£9.00", "@nova"]       # 1,000 diamonds against 900; was "@orion" (5 < 9)
    same = lambda h: (0.01, "$") if h == "orion" else (0.005, "$")  # noqa: E731
    row = next(r for r in hi.rival("nova", mine, "orion", theirs, same).tables[0].rows if r[0] == "Estimated value")
    assert row[3] == "@orion"                                          # one currency: the money decides, $9.00 beats $5.00


# -- 6. movers compare the same number of lives --------------------------------------------------------
def test_a_steady_gifter_is_not_a_riser_with_four_or_five_lives():
    four = [live(i, [gift(30, 1, 100)]) for i in range(4)]
    g = analytics.gifter_board(four)                                   # recent = 3
    r = g["rows"][0]
    assert (r["recent"], r["before"]) == (200, 200) and g["movers_up"] == [] and g["movers_down"] == []   # was 300 against 100: "+200"
    five = [live(i, [gift(30, 1, 100)] + ([gift(40, 2, 50 if i < 3 else 400)] if i else [])) for i in range(5)]
    g = analytics.gifter_board(five)
    assert [(x["handle"], x["recent"], x["before"]) for x in g["movers_up"]] == [("v2.demo", 800, 100)]   # lives 4-5 against 2-3
    six = [live(i, [gift(30, 1, 100)]) for i in range(6)]
    r = analytics.gifter_board(six)["rows"][0]
    assert (r["recent"], r["before"]) == (300, 300)                    # enough lives: three against three, as before


# -- 7. a gift delivered twice is counted once ---------------------------------------------------------
def test_a_gift_with_the_same_message_id_is_kept_once(tmp_path):
    def g(ts, mid=None):
        r = {"t": "gift", "ts": ts, "user": U[1], "gift": "Lion", "count": 1, "diamonds": 500}
        return dict(r, mid=mid) if mid else r
    a = write_log(tmp_path / "a.jsonl", [{"t": "connect", "ts": 100.0}, g(110.0, "777"), g(120.0), g(121.0)])
    b = write_log(tmp_path / "b.jsonl", [{"t": "connect", "ts": 200.0}, g(201.0, "777"), g(205.0, "778")])
    ev = ins.load_events([a, b])
    assert sum(e["diamonds"] for e in ev if e["t"] == "gift") == 2000   # 777 once, 778, and the two with no id; was 2,500
    assert [e.get("mid") for e in ev] == ["777", None, None, "778"]
    ev_ns = types.SimpleNamespace
    assert live_mod.message_id(ev_ns(common=ev_ns(msg_id=7391234567890123456))) == "7391234567890123456"
    assert live_mod.message_id(ev_ns(common=ev_ns(msg_id=0))) == "" and live_mod.message_id(ev_ns()) == ""


# -- 9. a live across midnight on the last day of a month ------------------------------------------------
def test_gifting_splits_a_live_that_crosses_the_month_end():
    dec1 = time.mktime((2026, 12, 1, 0, 0, 0, 0, 0, -1))
    nov1 = time.mktime((2026, 11, 1, 0, 0, 0, 0, 0, -1))
    start = dec1 - 1800                                                # 30 Nov 23:30 to 1 Dec 00:30
    ev = [dict(gift(0, 1, 100), ts=start + 600), dict(gift(0, 1, 250), ts=dec1 + 600)]
    b = {"start": start, "end": dec1 + 1800, "key": "1:x", "title": "", "open": False, "events": ev}
    b["a"] = ins.analyse(ev, b["start"], b["end"])
    rate = lambda h: (0.005, "$")  # noqa: E731
    nov = views.gifting({"nova": views.overlapping([b], nov1, dec1)}, "nova", nov1, dec1, rate, None, "day")
    assert {x.label: x for x in nov.tiles}["Diamonds"].value == "100"   # was 350, with a "Tue 01 Dec 2026" row
    assert not any("Dec" in r[0] for r in nov.tables[0].rows) and len(nov.tables[0].rows) == 30
    now = dec1 + DAY
    dec = views.gifting({"nova": views.overlapping([b], dec1, now)}, "nova", dec1, now, rate, None, "day")
    assert {x.label: x for x in dec.tiles}["Diamonds"].value == "250"   # the two months add up to the live's 350
    assert dec.tables[0].rows[-1][:4] == ["Tue 01 Dec 2026", 1, "1", "250"]
    assert views.within([b], dec1, now) == [] and views.overlapping([b], dec1, now) == [b]
    assert views.overlapping([b], dec1 + 3600, now) == []               # over before the range began


# -- 10. one rule for "during a battle" ------------------------------------------------------------------
def test_every_screen_agrees_on_what_was_given_during_a_battle():
    bt = [{"t": "battle", "ts": 600 + s, "id": "b1", "start": None, "duration": 300, "status": "running" if s < 300 else "ended",
           "sides": [{"id": "1", "mine": True, "score": m, "nickname": "Me"}, {"id": "2", "score": th, "nickname": "Remy", "handle": "remy.demo"}]}
          for s, m, th in ((0, 0, 0), (300, 900, 400))]
    b = live(0, [gift(100, 1, 100), gift(903, 1, 300)] + bt)            # 300 diamonds 3 s after the last score line
    for e in b["events"]:
        if e.get("t") == "battle":
            e["start"] = b["start"] + 600
    s0 = b["start"]
    assert battle.in_battle(s0 + 905, [(s0 + 600, s0 + 900)]) and not battle.in_battle(s0 + 906, [(s0 + 600, s0 + 900)])
    assert battle.in_battle(s0 + 903, battle.battles_from_events(b["events"]))
    assert analytics.live_summary(b)["timing"]["battle_share"] == 0.75                   # was 0.0
    assert analytics.host_scorecard([b])["battles"]["share_in"] == 0.75
    assert gifters.live_detail(b, U[1])["in_battle"] == 300
    assert {x.label: x for x in views.gift_timing([b]).tiles}["During battles"].value == "75%"   # was 0%
    assert {x.label: x for x in views.battle_economics([b]).tiles}["Share of diamonds"].value == "75%"   # was 0%


# -- 11. the follower goal counts from the start of the month --------------------------------------------
def test_followers_gained_this_month_starts_from_the_count_before_it(tmp_path):
    db = fresh_db(tmp_path)
    aid, other = db.add_account("nova"), db.add_account("orion")
    ms = time.mktime((2026, 12, 1, 0, 0, 0, 0, 0, -1))
    for ts, n in ((ms - 6 * DAY, 1000), (ms + 2 * DAY, 1040), (ms + 9 * DAY, 1100)):
        db.add_history(aid, ts, n, 0, 0, 0)
    assert hostdata.followers_gained(db, aid, ms) == 100                # was 60: the 40 before the first sample were lost
    for ts, n in ((ms + 2 * DAY, 500), (ms + 9 * DAY, 560)):
        db.add_history(other, ts, n, 0, 0, 0)
    assert hostdata.followers_gained(db, other, ms) == 60               # nothing before the month: first sample in it
    third = db.add_account("vega")
    db.add_history(third, ms + DAY, 70, 0, 0, 0)
    assert hostdata.followers_gained(db, third, ms) is None             # one sample: nothing to compare
    db.add_history(third, ms - DAY, 0, 0, 0, 0)
    assert db.history_before(aid, ms)["followers"] == 1000 and db.history_before(third, ms - 2 * DAY) is None


# -- 13. a comment said again much later is not a replay ---------------------------------------------------
def test_a_repeated_comment_from_an_hour_ago_is_kept_after_a_reconnect(tmp_path):
    def c(ts, n, text):
        return {"t": "comment", "ts": ts, "user": U[n], "text": text}
    a = write_log(tmp_path / "a.jsonl", [{"t": "connect", "ts": 1000.0}, c(1010.0, 1, "hi"), c(4590.0, 2, "nice"), c(4600.0, 3, "wow")])
    b = write_log(tmp_path / "b.jsonl", [{"t": "connect", "ts": 4700.0}, c(4701.0, 2, "nice"), c(4701.5, 3, "wow"), c(4702.0, 1, "hi")])
    ev = ins.load_events([a, b])
    # "nice" and "wow" were said 10 s and 0 s before the connection dropped: replays. "hi" was 3,590 s before: a new comment
    assert [(e["user"]["id"], e["text"], e["ts"]) for e in ev] == [("1", "hi", 1010.0), ("2", "nice", 4590.0), ("3", "wow", 4600.0), ("1", "hi", 4702.0)]


# -- 14. a gift with no sender is not a person ---------------------------------------------------------------
def test_gifts_with_no_user_are_not_a_gifter():
    nobody = {"t": "gift", "ts": 50, "user": None, "gift": "Rose", "count": 1, "diamonds": 900}
    bl = [live(i, [gift(30, 1, 100), nobody]) for i in range(3)]
    s = gifters.segments(bl)
    assert s["gifters"] == 1 and set(s["people"]) == {"1"} and s["diamonds"] == 300     # was 2 gifters, "" a whale with 2,700
    d = gifters.live_detail(bl[0], U[1])
    assert (d["rank"], d["gifters"], d["share"]) == (1, 1, 1.0)                          # was rank 2 of 2


# -- 15. the co-pilot's history leaves out the live in progress ----------------------------------------------
def test_someone_who_gifted_earlier_in_this_live_is_not_a_returning_supporter(tmp_path):
    db = fresh_db(tmp_path)
    aid = db.add_account("nova")
    now = time.time()
    past = write_log(tmp_path / "past.jsonl", [{"t": "connect", "ts": now - 3 * DAY},
                                                {"t": "gift", "ts": now - 3 * DAY + 60, "user": U[1], "gift": "Rose", "count": 1, "diamonds": 200}])
    cur = write_log(tmp_path / "now.jsonl", [{"t": "connect", "ts": now - 600},
                                              {"t": "gift", "ts": now - 300, "user": U[2], "gift": "Rose", "count": 1, "diamonds": 700}])
    add_session(db, aid, "R1", now - 3 * DAY, now - 3 * DAY + HOUR, past)
    add_session(db, aid, "R2", now - 600, None, cur)
    db.update_account(aid, is_live=1, room_id="R2")
    assert [b["open"] for b in hostdata.broadcasts(db, aid, 60)] == [False, True]
    known = hostdata.known_supporters(hostdata.earlier_broadcasts(db, aid, 60))
    assert set(known) == {"1"} and known["1"]["diamonds"] == 200          # was {"1", "2"}: V2 would be greeted as "back"
    import inspect
    from tthostkit.ui import copilot
    assert "hostdata.earlier_broadcasts(" in inspect.getsource(copilot.build_pilot)


# -- 16. a reel is cut only from what was recorded ------------------------------------------------------------
def test_reel_moments_after_the_recording_stopped_do_not_use_up_the_reel(tmp_path):
    t0 = time.mktime((2026, 3, 2, 20, 0, 0, 0, 0, -1))
    rec = tmp_path / "nova_2026-03-02_20-00-00.mp4"
    rec.write_bytes(b"x")
    os.utime(rec, (t0 + 600, t0 + 600))                                 # the recording stopped 10 minutes in
    assert ins.recording_start(rec) == t0
    spans = hostjobs.recording_spans([(rec, t0)])
    assert spans == [(str(rec), t0, 600.0)]

    def m(t, score, label):
        return {"ts": t0 + t, "dur": 0, "label": label, "score": score}
    hl = [m(900, 99, "After the recording"), m(100, 50, "A"), m(300, 40, "B"), m(500, 30, "C")]
    old = hk.reel_plan(hl, [(str(rec), t0, None)], target_s=30)
    assert [c["label"] for c in old] == ["A", "After the recording"] and old[1]["offset"] == 894.0   # 16 s that do not exist
    plan = hk.reel_plan(hl, spans, target_s=30)
    assert [(c["label"], c["offset"], c["length"]) for c in plan] == [("A", 94.0, 16.0), ("B", 294.0, 16.0)]   # 32 s, all in the file
    two = hostjobs.recording_spans([(rec, t0), (tmp_path / "gone.mp4", t0 + 400)])
    assert two[0][2] == 400.0 and two[1][2] is None                     # never past the start of the next recording
