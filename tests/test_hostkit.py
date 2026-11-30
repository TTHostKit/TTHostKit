import json
import time

import pytest

from tiktokwatch import hostkit as hk
from tiktokwatch import insights as ins

T0 = time.mktime((2026, 3, 2, 20, 0, 0, 0, 0, -1))  # a Monday, 20:00 local
DAY = 86400


def u(n):
    return {"id": str(n), "handle": f"user{n}", "nickname": f"User {n}"}


def comment(t, n, text="hi", day=0):
    return {"t": "comment", "ts": T0 + day * DAY + t, "user": u(n), "text": text}


def gift(t, n, diamonds, count=1, name="Rose", day=0):
    return {"t": "gift", "ts": T0 + day * DAY + t, "user": u(n), "gift": name, "count": count, "diamonds": diamonds}


def follow(t, n, day=0):
    return {"t": "follow", "ts": T0 + day * DAY + t, "user": u(n)}


def stats(t, viewers, day=0):
    return {"t": "stats", "ts": T0 + day * DAY + t, "viewers": viewers, "likes": 0}


def bc(day, events, length=3600):
    return {"start": T0 + day * DAY, "end": T0 + day * DAY + length, "title": f"Live {day}",
            "events": sorted(events, key=lambda e: e["ts"])}


# -- A. supporter relationship -----------------------------------------------
def history_set():
    return [
        bc(0, [comment(10, 1, "first"), gift(20, 1, 100, 2, "Rose"), comment(30, 2), comment(40, 1, "again")]),
        bc(1, [comment(10, 2, day=1), follow(15, 3, day=1)]),
        bc(2, [gift(50, 1, 900, 1, "Lion", day=2), comment(60, 1, "back", day=2),
               {"t": "guests", "ts": T0 + 2 * DAY + 100, "guests": [dict(u(1), key="user:1", joined=T0 + 2 * DAY + 100)]},
               {"t": "guests", "ts": T0 + 2 * DAY + 200,
                "guests": [dict(u(1), key="user:1", joined=T0 + 2 * DAY + 100, left=T0 + 2 * DAY + 200)]}]),
    ]


def test_supporter_history_matches_the_log():
    bl = history_set()
    h = hk.supporter_history("USER1", bl)
    mine = [e for b in bl for e in b["events"] if e.get("user", {}).get("id") == "1"]
    assert h["user"] == u(1)
    assert h["total_comments"] == sum(1 for e in mine if e["t"] == "comment") == 3
    assert h["total_diamonds"] == sum(e["diamonds"] for e in mine if e["t"] == "gift") == 1000
    assert h["total_gifts"] == 3 and h["lives_attended"] == 2
    assert (h["first_seen"], h["last_seen"]) == (T0 + 10, T0 + 2 * DAY + 100)
    assert [c["text"] for c in h["comments"]] == ["first", "again", "back"]
    assert h["comments"][2]["broadcast_start"] == T0 + 2 * DAY
    assert h["gifts"][1] == {"ts": T0 + 2 * DAY + 50, "gift": "Lion", "count": 1, "diamonds": 900,
                             "broadcast_start": T0 + 2 * DAY}
    assert h["guest_appearances"] == [{"ts": T0 + 2 * DAY + 100, "broadcast_start": T0 + 2 * DAY}]
    assert [(r["comments"], r["diamonds"], r["present"]) for r in h["per_broadcast"]] == [
        (2, 100, True), (0, 0, False), (1, 900, True)]
    assert hk.supporter_history("1", bl) == h and hk.supporter_history("@user1", bl) == h
    json.dumps(h)


def test_supporter_history_of_a_follower_and_a_stranger():
    bl = history_set()
    f = hk.supporter_history("user3", bl)
    assert f["lives_attended"] == 1 and f["total_comments"] == 0 and f["first_seen"] == T0 + DAY + 15
    none = hk.supporter_history("nobody.demo", bl)
    assert none["first_seen"] is None and none["lives_attended"] == 0 and len(none["per_broadcast"]) == 3
    assert none["comments"] == [] and none["user"] == {"id": "", "handle": "", "nickname": ""}


def quiet_set():
    days = []
    for d in range(5):
        ev = [comment(5, 5, day=d)]  # user 5 is always there
        if d in (0, 1):
            ev += [gift(100, 1, 500, day=d)]  # top gifter who then stops
        if d in (0, 1, 2):
            ev += [comment(200 + i, 2, day=d) for i in range(10)]  # regular chatter, gone for two
        if d in (0, 4):
            ev += [gift(300, 3, 100, day=d)]  # still around
        if d == 0:
            ev += [gift(400, 4, 2000, day=d)]  # one big night only
        days.append(bc(d, ev))
    return days


def test_gone_quiet_lists_absent_top_supporters_only():
    bl = quiet_set()
    rows = hk.gone_quiet(bl)
    assert [r["handle"] for r in rows] == ["user1"]
    assert rows[0] == {"id": "1", "handle": "user1", "nickname": "User 1", "diamonds": 1000, "comments": 0, "lives": 2,
                       "last_seen": T0 + DAY + 100, "missed": 3, "why": "top gifter"}
    two = hk.gone_quiet(bl, absent_n=2)
    assert [(r["handle"], r["why"], r["missed"]) for r in two] == [("user1", "top gifter", 3),
                                                                   ("user2", "regular chatter", 2)]
    assert "user3" not in [r["handle"] for r in two] and "user5" not in [r["handle"] for r in two]


def test_gone_quiet_respects_min_lives_top_n_and_short_history():
    bl = quiet_set()
    assert [r["handle"] for r in hk.gone_quiet(bl, min_lives=1)] == ["user4", "user1"]
    assert [r["handle"] for r in hk.gone_quiet(bl, absent_n=2, top_n=1)] == ["user2"]  # user4 leads on diamonds
    assert hk.gone_quiet(bl[:2]) == [] and hk.gone_quiet([]) == []


# -- B. follower attribution -------------------------------------------------
def test_follower_attribution_window_and_tie():
    anchors = [{"kind": "live", "key": "A", "ts": 1000, "title": "Live A"},
               {"kind": "post", "key": "B", "ts": 5000, "title": "Post B"},
               {"kind": "post", "key": "C", "ts": 5000, "title": "Post C"}]
    changes = [{"ts": 1500, "kind": "gain", "id": "1"}, {"ts": 2999, "kind": "loss", "id": "2"},
               {"ts": 3001, "kind": "gain", "id": "3"},  # one second past the window
               {"ts": 5000, "kind": "gain", "id": "4"}, {"ts": 900, "kind": "gain", "id": "5"},
               {"ts": 6000, "kind": "loss", "id": "6"}, {"ts": 6500, "kind": "loss", "id": "7"}]
    res = hk.follower_attribution(changes, anchors, window_s=2000)
    assert [a["key"] for a in res["anchors"]] == ["C", "B", "A"]
    by = {a["key"]: (a["gained"], a["lost"], a["net"]) for a in res["anchors"]}
    assert by == {"A": (1, 1, 0), "B": (0, 0, 0), "C": (1, 2, -1)}
    assert res["unattributed"] == {"gained": 2, "lost": 0}
    assert res["anchors"][2]["title"] == "Live A" and res["anchors"][2]["kind"] == "live"
    assert hk.follower_attribution(changes, []) == {"anchors": [], "unattributed": {"gained": 4, "lost": 3}}


# -- C. gift analysis --------------------------------------------------------
def gift_set():
    return [
        bc(0, [gift(120, 1, 1000, 1, "Lion"), gift(300, 2, 5, 5, "Rose"), gift(3500, 3, 50, 1, "Rose"), comment(1, 9)]),
        bc(1, [gift(900, 1, 100, 1, "Rose", day=1), gift(1200, 4, 99, 1, "Hat", day=1)]),
        bc(2, [gift(30, 1, 10, 1, "Rose", day=2), gift(2000, 2, 500, 1, "Hat", day=2)]),
    ]


def test_gift_analysis_totals_and_shares():
    g = hk.gift_analysis(gift_set())
    assert g["totals"] == {"diamonds": 1764, "gifts": 11, "events": 7, "gifters": 4, "value": 8.82,
                           "avg_gift_diamonds": 252.0, "median_gift_diamonds": 99.0, "diamonds_per_hour_live": 588.0,
                           "hours_live": 3.0}
    assert [(r["gift"], r["count"], r["diamonds"], r["senders"]) for r in g["by_gift"]] == [
        ("Lion", 1, 1000, 1), ("Hat", 2, 599, 2), ("Rose", 8, 165, 3)]
    for table in (g["by_gift"], g["top_gifters"], g["size_buckets"]):
        assert sum(r["share"] for r in table) == pytest.approx(1.0, abs=0.001)
    assert [(b["label"], b["gifts"], b["diamonds"]) for b in g["size_buckets"]] == [
        ("1-9", 1, 5), ("10-99", 3, 159), ("100-999", 2, 600), ("1000+", 1, 1000)]
    json.dumps(g)


def test_gift_analysis_gifters_concentration_and_streaks():
    g = hk.gift_analysis(gift_set())
    top = g["top_gifters"]
    assert [(r["handle"], r["diamonds"], r["gifts"], r["lives"]) for r in top] == [
        ("user1", 1110, 3, 3), ("user2", 505, 6, 2), ("user4", 99, 1, 1), ("user3", 50, 1, 1)]
    assert top[0]["biggest_gift"] == {"gift": "Lion", "count": 1, "diamonds": 1000, "ts": T0 + 120}
    assert (top[0]["first_ts"], top[0]["last_ts"]) == (T0 + 120, T0 + 2 * DAY + 30)
    c = g["concentration"]
    assert c["top1_share"] == pytest.approx(1110 / 1764, abs=0.0001)
    assert c["top5_share"] == c["top10_share"] == 1.0
    assert g["streaks"] == [{"id": "1", "handle": "user1", "nickname": "User 1", "consecutive_lives": 3}]
    assert g["biggest_gifts"][0] == {"ts": T0 + 120, "nickname": "User 1", "handle": "user1", "gift": "Lion", "count": 1,
                                     "diamonds": 1000, "broadcast_start": T0}
    assert [b["diamonds"] for b in g["biggest_gifts"]] == [1000, 500, 100, 99, 50, 10, 5]


def test_gift_analysis_new_returning_time_and_broadcasts():
    g = hk.gift_analysis(gift_set())
    assert g["new_vs_returning"] == {"new_gifters": 2, "returning_gifters": 2, "diamonds_from_new": 1154,
                                     "diamonds_from_returning": 610}
    assert g["by_weekday"] == [1055, 199, 510, 0, 0, 0, 0]
    assert g["by_hour"][20] == 1764 and sum(g["by_hour"]) == 1764
    assert g["per_broadcast"][0] == {"start": T0, "title": "Live 0", "diamonds": 1055, "gifts": 7, "gifters": 3,
                                     "avg_gift": 351.67, "top_gifter_nickname": "User 1", "new_gifters": 3,
                                     "returning_gifters": 0}
    assert (g["per_broadcast"][2]["new_gifters"], g["per_broadcast"][2]["returning_gifters"]) == (0, 2)
    assert g["timing"] == {"median_minutes_into_live_of_first_gift": 2.0,
                           "share_in_first_10_min": round(1015 / 1764, 4), "share_in_last_10_min": round(50 / 1764, 4)}


def test_gift_analysis_empty_and_csv():
    e = hk.gift_analysis([])
    assert e["totals"]["diamonds"] == 0 and e["top_gifters"] == [] and e["concentration"]["top1_share"] == 0.0
    assert e["timing"]["median_minutes_into_live_of_first_gift"] is None and len(e["size_buckets"]) == 4
    assert hk.gift_analysis([bc(0, [comment(1, 1)])])["totals"]["gifters"] == 0
    text = hk.gift_analysis_csv(hk.gift_analysis(gift_set()))
    lines = text.splitlines()
    assert lines[0].startswith("Handle,Nickname,Diamonds,Gifts,Lives,Share %")
    assert lines[1].startswith("user1,User 1,1110,3,3,62.9,Lion,1000,")
    assert "Gift,Count,Diamonds,Senders,Share %" in lines and "Lion,1,1000,1,56.7" in lines


# -- D. post performance -----------------------------------------------------
def test_post_growth_interpolates_and_ranks():
    h = 3600
    posts = {"p1": {"created_ts": T0, "title": "One", "url": "https://example.invalid/p1"},
             "p2": {"created_ts": T0, "title": "Two", "url": ""},
             "p3": {"created_ts": T0 + 8.5 * DAY, "title": "Three", "url": ""},
             "p4": {"created_ts": T0, "title": "Four", "url": ""}}
    samples = [{"post_id": "p1", "ts": T0 + 36 * h, "views": 300, "likes": 30},
               {"post_id": "p1", "ts": T0 + 12 * h, "views": 100, "likes": 10},
               {"post_id": "p1", "ts": T0 + 6 * DAY, "views": 900, "likes": 60},
               {"post_id": "p1", "ts": T0 + 8 * DAY, "views": 1100, "likes": 70},
               {"post_id": "p2", "ts": T0 + 2 * h, "views": 50, "likes": 1},
               {"post_id": "p3", "ts": T0 + 8.6 * DAY, "views": 999, "likes": 5},
               {"post_id": "p4", "ts": T0 + 48 * h, "views": 800, "likes": 8}]
    rows = hk.post_growth(samples, posts, now=T0 + 9 * DAY)
    assert [r["post_id"] for r in rows] == ["p4", "p1", "p3", "p2"]
    p1 = rows[1]
    assert (p1["first_day_views"], p1["first_week_views"], p1["views"], p1["likes"], p1["samples"]) == (200, 1000, 1100, 70, 4)
    assert p1["curve"] == [[T0 + 12 * h, 100], [T0 + 36 * h, 300], [T0 + 6 * DAY, 900], [T0 + 8 * DAY, 1100]]
    assert p1["like_curve"][0] == [T0 + 12 * h, 10] and p1["views_per_hour_last"] == round(200 / 48, 2)
    assert (p1["title"], p1["url"], p1["created_ts"]) == ("One", "https://example.invalid/p1", T0)
    assert rows[0]["first_day_views"] == 400 and rows[0]["first_week_views"] is None  # from 0 at publishing
    assert rows[2]["first_day_views"] is None and rows[3]["first_day_views"] is None
    assert rows[3]["views_per_hour_last"] is None
    # a week is not known until the post is a week old, even with a later-looking curve
    early = hk.post_growth(samples, posts, now=T0 + 6.5 * DAY)
    assert next(r for r in early if r["post_id"] == "p1")["first_week_views"] is None
    assert hk.post_growth([], posts) == []


def test_should_sample_only_recent_posts_at_the_interval():
    now = T0 + 3 * DAY
    assert hk.should_sample(None, T0, now, recent_days=7, interval_s=3600)
    assert not hk.should_sample(now - 600, T0, now, recent_days=7, interval_s=3600)
    assert hk.should_sample(now - 3600, T0, now, recent_days=7, interval_s=3600)
    assert not hk.should_sample(None, T0, now, recent_days=3, interval_s=3600)  # too old
    assert not hk.should_sample(None, None, now, recent_days=7, interval_s=3600)


# -- E. guests and collaboration ---------------------------------------------
def guest_broadcast():
    ev = []
    for m in range(20):
        on = 5 <= m < 10
        ev.append(stats(m * 60 + 30, 200 if on else 100))
        ev += [comment(m * 60 + 10 + k, 1) for k in range(6 if on else 2)]
    ev += [gift(400, 2, 300), gift(900, 2, 150)]
    g9 = {"key": "user:9", "id": "9", "handle": "guest.demo", "nickname": "Guest", "joined": T0 + 300}
    g8 = {"key": "user:8", "id": "8", "handle": "brief.demo", "nickname": "Brief", "joined": T0 + 1100}
    ev += [{"t": "guests", "ts": T0 + 300, "guests": [g9]},
           {"t": "guests", "ts": T0 + 600, "guests": [dict(g9, left=T0 + 600)]},
           {"t": "guests", "ts": T0 + 1100, "guests": [dict(g9, left=T0 + 600), g8]},
           {"t": "guests", "ts": T0 + 1150, "guests": [dict(g9, left=T0 + 600), dict(g8, left=T0 + 1150)]}]
    return sorted(ev, key=lambda e: e["ts"])


def test_guest_impact_compares_with_and_without():
    res = hk.guest_impact(guest_broadcast(), T0, T0 + 1200)
    assert [g["handle"] for g in res["guests"]] == ["guest.demo", "brief.demo"]
    g = res["guests"][0]
    assert g == {"id": "9", "handle": "guest.demo", "nickname": "Guest", "on_minutes": 5.0, "viewers_with": 200.0,
                 "viewers_without": 100.0, "viewers_change_pct": 100.0, "cpm_with": 6.0, "cpm_without": 2.0,
                 "dpm_with": 60.0, "dpm_without": 10.0, "score": 190.0}  # lifts 1, 2 and 3 (capped)
    assert res["baseline"] == {"minutes": 20.0, "viewers": 125.0, "cpm": 3.0, "dpm": 22.5}
    assert "same live" in res["explain"] and "minute" in res["explain"]
    json.dumps(res)


def test_guest_impact_short_and_whole_broadcast_guests_have_no_score():
    res = hk.guest_impact(guest_broadcast(), T0, T0 + 1200)
    brief = res["guests"][1]
    assert brief["on_minutes"] == 1.0 and brief["score"] is None
    # never marked as left: on screen until the end; on for everything means nothing to compare with
    ev = [{"t": "guests", "ts": T0, "guests": [{"id": "7", "handle": "stay.demo", "nickname": "Stay"}]},
          comment(30, 1), comment(500, 1)]
    whole = hk.guest_impact(ev, T0, T0 + 600)["guests"][0]
    assert whole["on_minutes"] == 10.0 and whole["cpm_without"] is None and whole["score"] is None
    # a later snapshot without them (a reconnect) ends their time on screen
    ev = [{"t": "guests", "ts": T0, "guests": [{"id": "7", "handle": "stay.demo"}]},
          {"t": "guests", "ts": T0 + 180, "guests": [{"id": "6", "handle": "next.demo"}]}, comment(590, 1)]
    by = {g["handle"]: g["on_minutes"] for g in hk.guest_impact(ev, T0, T0 + 600)["guests"]}
    assert by == {"stay.demo": 3.0, "next.demo": 7.0}
    assert hk.guest_impact([], T0, T0 + 600)["guests"] == []


def test_audience_overlap_counts_shared_people():
    host = {"id": "77", "handle": "ben.demo", "nickname": "Ben"}
    events = {
        "ana.demo": [comment(1, 1), gift(2, 1, 100), comment(3, 2), gift(4, 3, 50),
                     {"t": "comment", "ts": T0 + 5, "user": host, "text": "hello"}],
        "ben.demo": [comment(1, 1), gift(2, 1, 20), gift(3, 2, 5), comment(4, 4),
                     {"t": "comment", "ts": T0 + 6, "user": host, "text": "welcome"}],
        "cy.demo": [comment(1, 9)],
    }
    rows = hk.audience_overlap(events)
    assert len(rows) == 3 and (rows[0]["a"], rows[0]["b"]) == ("ana.demo", "ben.demo")
    top = rows[0].pop("top_shared")
    assert rows[0] == {"a": "ana.demo", "b": "ben.demo", "shared": 2, "shared_chatters": 1, "shared_gifters": 1,
                       "a_audience": 3, "b_audience": 3, "overlap_pct": 66.7}
    assert top == [{"handle": "user1", "nickname": "User 1", "diamonds_a": 100, "diamonds_b": 20, "comments_a": 1,
                    "comments_b": 1},
                   {"handle": "user2", "nickname": "User 2", "diamonds_a": 0, "diamonds_b": 5, "comments_a": 1,
                    "comments_b": 0}]
    assert all(r["shared"] == 0 and r["overlap_pct"] == 0.0 for r in rows[1:])
    assert hk.audience_overlap({"ana.demo": []}) == []


# -- F. live co-pilot --------------------------------------------------------
HOST = {"id": "500", "handle": "host.demo", "nickname": "Host"}


def host_says(t, text):
    return {"t": "comment", "ts": T0 + t, "user": HOST, "text": text}


def pilot(**kw):
    known = {"1": {"diamonds": 500, "lives": 3, "nickname": "User 1"}, "2": {"diamonds": 0, "lives": 1, "nickname": "User 2"}}
    return hk.CoPilot(known=known, host_handle="@Host.Demo", **kw)


def test_copilot_first_timers_and_returning_gifters():
    cp = pilot()
    a = cp.feed(comment(1, 3, "hello"))
    assert [x["type"] for x in a] == ["first_time_chatter"] and a[0]["user"] == u(3) and a[0]["ts"] == T0 + 1
    assert cp.feed(comment(2, 3, "again")) == []
    assert cp.feed(comment(3, 2)) == []  # seen before, never gifted
    assert cp.feed(host_says(4, "welcome")) == []  # the host is nobody's first-timer
    back = cp.feed(gift(5, 1, 40))
    assert [x["type"] for x in back] == ["returning_gifter"] and "500 diamonds over 3 lives" in back[0]["text"]
    assert cp.feed(comment(6, 1)) == [] and cp.feed(gift(7, 1, 10)) == []  # once per live
    assert cp.feed(gift(8, 6, 5)) == []  # a new gifter who has not chatted
    st = cp.state()
    assert [f["user"]["handle"] for f in st["first_timers"]] == ["user3"]
    assert st["returning_gifters"] == [{"user": u(1), "ts": T0 + 5, "diamonds_before": 500, "lives_before": 3,
                                        "diamonds_now": 50}]
    assert st["counts"] == {"comments": 5, "gifts": 3, "diamonds": 55, "follows": 0}
    assert cp.feed({"t": "stats", "ts": T0 + 9, "viewers": 5}) == []


def test_copilot_keeps_the_latest_twenty_first_timers():
    cp = pilot()
    for i in range(25):
        cp.feed(comment(i, 100 + i))
    first = cp.state()["first_timers"]
    assert len(first) == 20 and first[0]["user"]["handle"] == "user124" and first[-1]["user"]["handle"] == "user105"


def test_copilot_questions_and_answers():
    cp = pilot(question_window_s=180)
    q = [x for x in cp.feed(comment(100, 3, " what time? ")) if x["type"] == "question"]
    assert len(q) == 1 and q[0]["text"] == "what time?" and q[0]["id"] == 1
    cp.feed(host_says(110, "at eight"))  # any host reply within 20 s
    assert cp.state()["questions"] == []
    cp.feed(comment(200, 4, "where are you from?"))
    cp.feed(host_says(260, "hello everyone"))  # too late for a plain reply, and no mention
    assert [x["user"]["handle"] for x in cp.state()["questions"]] == ["user4"]
    cp.feed(host_says(300, "@USER4 from the coast"))
    assert cp.state()["questions"] == []
    cp.feed(comment(400, 5, "is this live?"))
    cp.feed(comment(401, 4, "second one?"))
    cp.feed(host_says(450, "yes @user 5 it is"))  # by nickname
    assert [x["text"] for x in cp.state()["questions"]] == ["second one?"]
    cp.feed(host_says(401 + 181, "@user4 sorry"))  # outside the window
    left = cp.state()["questions"]
    assert len(left) == 1 and cp.mark_answered(left[0]["id"]) and not cp.mark_answered(left[0]["id"])
    assert cp.feed(host_says(700, "anyone there?")) == []  # the host's own questions do not count


def test_copilot_questions_age_out_oldest_first():
    cp = pilot(question_window_s=180)
    cp.feed(comment(1000, 3, "one?"))
    cp.feed(comment(1300, 4, "two?"))
    assert [x["text"] for x in cp.state()["questions"]] == ["one?", "two?"]
    cp.feed(comment(1541, 5, "no question"))  # 541 s after the first: past 3 x 180
    assert [x["text"] for x in cp.state()["questions"]] == ["two?"]
    assert cp.state(now=T0 + 1300 + 541)["questions"] == []


def test_copilot_goal_bar():
    cp = pilot(goal_target=100)
    assert cp.feed(gift(1, 7, 60)) == [] and cp.state()["goal"] == {"kind": "diamonds", "target": 100, "value": 60, "pct": 60.0}
    hit = cp.feed(gift(2, 7, 50))
    assert [x["type"] for x in hit] == ["goal_reached"] and hit[0]["user"] == u(7)
    assert cp.feed(gift(3, 7, 500)) == [] and cp.state()["goal"]["pct"] == 100.0
    fol = pilot(goal_kind="followers", goal_target=2)
    assert fol.feed(follow(1, 8)) == [] and [x["type"] for x in fol.feed(follow(2, 9))] == ["goal_reached"]
    assert fol.state()["goal"]["value"] == 2 and pilot().state()["goal"]["pct"] == 0.0


def test_replay_matches_feeding_by_hand_and_keeps_up():
    recs = [comment(1, 3, "hi"), gift(2, 1, 40), comment(3, 4, "you there?"), follow(4, 5)]
    known = {"1": {"diamonds": 500, "lives": 3, "nickname": "User 1"}}
    cp = hk.CoPilot(known=known, goal_target=40)
    for r in recs:
        cp.feed(r)
    final = hk.replay(recs, known=known, goal_target=40)
    assert final == cp.state() and final["goal"]["pct"] == 100.0 and len(final["questions"]) == 1
    assert final["counts"] == {"comments": 2, "gifts": 1, "diamonds": 40, "follows": 1}
    json.dumps(final)
    # a long busy log goes through quickly (every 50th line the host talks, every 7th line is a question)
    big = [host_says(i, "ok") if i % 50 == 0 else comment(i, i % 900, "why?" if i % 7 == 0 else "hi")
           for i in range(40000)]
    t = time.perf_counter()
    out = hk.replay(big, host_handle="host.demo")
    assert time.perf_counter() - t < 5 and out["counts"]["comments"] == 40000


# -- G. weekly digest --------------------------------------------------------
def week_set():
    ev_a = [comment(i * 60, 1) for i in range(15)] + [gift(120, 2, 100)]
    ev_b = ([comment(i * 30, 3, day=4) for i in range(30)] + [gift(200, 3, 600, day=4), gift(260, 2, 300, day=4)]
            + [stats(100, 80, day=4), stats(400, 60, day=4)])
    ev_old = [gift(10, 4, 9999, day=-3)]
    out = []
    for day, ev in ((0, ev_a), (4, ev_b), (-3, ev_old)):
        ev.sort(key=lambda e: e["ts"])
        start = T0 + day * DAY
        out.append({"start": start, "end": start + 3600, "title": f"Live {day}", "a": ins.analyse(ev, start, start + 3600)})
    return out, ins.supporters([ev_a, ev_b])


def test_digest_numbers_for_a_seeded_week():
    bas, sup = week_set()
    now = T0 + 6 * DAY
    points = [[T0 - 2 * DAY, 1000], [T0 + DAY, 1040], [T0 + 5 * DAY, 1100], [T0 + 8 * DAY, 5000]]
    d = hk.digest(bas, points, sup, now)
    assert d["period"] == {"start": now - 7 * DAY, "end": now}
    assert (d["lives"], d["hours_live"], d["diamonds"], d["comments"], d["peak_viewers"]) == (2, 2.0, 1000, 45, 80)
    assert d["followers"] == {"start": 1000, "end": 1100, "change": 100}
    assert d["best_live"] == {"start": T0 + 4 * DAY, "title": "Live 4", "why": "Most diamonds this week (900)"}
    assert d["best_hour"] == {"weekday": 4, "hour": 20, "label": "Friday 20:00"}
    assert d["top_supporters"][0] == {"id": "3", "handle": "user3", "nickname": "User 3", "diamonds": 600,
                                      "comments": 30, "lives": 1}
    assert 2 <= len(d["repeat"]) <= 4
    assert d["repeat"][0] == "Your Friday 20:00 live earned 1.8 times the weekly average - do another."
    assert d["headline"] == "This week: 2 lives, 2.0 h, 1,000 diamonds, +100 followers"
    # the totals are the same numbers Insights shows for those broadcasts
    assert d["diamonds"] == sum(b["a"]["diamonds"] for b in bas[:2])
    json.dumps(d)


def test_digest_of_an_empty_week():
    d = hk.digest([], [], [], T0)
    assert (d["lives"], d["hours_live"], d["diamonds"], d["comments"], d["peak_viewers"]) == (0, 0.0, 0, 0, None)
    assert d["best_live"] is None and d["best_hour"] is None and d["top_supporters"] == []
    assert d["followers"] == {"start": None, "end": None, "change": None}
    assert d["headline"] == "No lives this week" and 2 <= len(d["repeat"]) <= 4
    bas, _sup = week_set()
    quiet = hk.digest(bas, [[T0 + 19 * DAY, 500], [T0 + 21 * DAY, 480]], [], T0 + 22 * DAY)
    assert quiet["lives"] == 0 and quiet["headline"] == "No lives this week: -20 followers"
    assert "<h1>Weekly digest</h1>" in hk.digest_html(d)


def test_digest_html_is_self_contained_and_escaped():
    bas, sup = week_set()
    sup[0]["nickname"] = "<b>Bad</b>"
    d = hk.digest(bas, [[T0, 10], [T0 + DAY, 25]], sup, T0 + 6 * DAY)
    page = hk.digest_html(d, title="Week <1>", symbol="$", rate=0.005)
    assert "<b>Bad</b>" not in page and "&lt;b&gt;Bad&lt;/b&gt;" in page and "Week &lt;1&gt;" in page
    assert "prefers-color-scheme: dark" in page and "$5.00" in page and "Friday 20:00" in page
    assert "What to repeat" in page and "+15" in page
    for external in ("http://", "https://", "<link", "<script", "<img", "url("):
        assert external not in page


def test_next_digest_time_crosses_the_week():
    def at(day, hh, mm):
        return time.mktime((2026, 3, day, hh, mm, 0, 0, 0, -1))

    assert hk.next_digest_time(T0, 0, "20:00") == at(9, 20, 0)  # strictly after now
    assert hk.next_digest_time(T0, 0, "20:01") == at(2, 20, 1)
    assert hk.next_digest_time(T0, 6, "09:00") == at(8, 9, 0)
    assert hk.next_digest_time(at(8, 23, 0), 0, "08:00") == at(9, 8, 0)  # Sunday night to Monday morning
    assert hk.next_digest_time(at(8, 23, 0), 6, "07:30") == at(15, 7, 30)
    assert hk.next_digest_time(T0, 2, "nonsense") == at(4, 9, 0)
    lt = time.localtime(hk.next_digest_time(T0 + 12345, 3, "06:45"))
    assert (lt.tm_wday, lt.tm_hour, lt.tm_min) == (3, 6, 45)


# -- H. highlight reel -------------------------------------------------------
def moment(t, dur, score, label):
    return {"ts": T0 + t, "dur": dur, "kind": "chat", "label": label, "detail": "", "score": score}


RECS = [("rec_a.mp4", T0 + 30, 1800), ("rec_b.mp4", T0 + 4000, None)]
MOMENTS = [moment(600, 60, 5, "Chat spike"), moment(615, 0, 99, "Marked moment"), moment(1200, 60, 4, "Gift burst"),
           moment(3000, 60, 50, "Viewer peak"), moment(4100, 60, 3, "Follow burst"), moment(1500, 60, 1, "Chat spike")]


def test_reel_plan_reaches_the_target_merges_and_drops_uncovered():
    plan = hk.reel_plan(MOMENTS, RECS, target_s=60)
    assert plan == [
        {"src": "rec_a.mp4", "offset": 564.0, "length": 31.0, "label": "Chat spike + Marked moment", "score": 99,
         "ts": T0 + 600},
        {"src": "rec_a.mp4", "offset": 1164.0, "length": 20.0, "label": "Gift burst", "score": 4, "ts": T0 + 1200},
        {"src": "rec_b.mp4", "offset": 94.0, "length": 20.0, "label": "Follow burst", "score": 3, "ts": T0 + 4100},
    ]
    total = sum(c["length"] for c in plan)
    assert 60 <= total < 60 + 20
    assert "Viewer peak" not in " ".join(c["label"] for c in plan)  # nothing recorded that moment


def test_reel_plan_short_targets_and_edges():
    short = hk.reel_plan(MOMENTS, RECS, target_s=30)
    assert len(short) == 1 and short[0]["length"] == 31.0
    assert hk.reel_plan(MOMENTS, []) == [] and hk.reel_plan([], RECS) == []
    # everything there is, when the target is out of reach; still in the order it happened
    everything = hk.reel_plan(MOMENTS, RECS, target_s=9999)
    assert [c["offset"] for c in everything] == [564.0, 1164.0, 1464.0, 94.0]
    # a clip never runs past the end of its file
    tail = hk.reel_plan([moment(1825, 0, 9, "Marked moment")], RECS)
    assert tail == [{"src": "rec_a.mp4", "offset": 1789.0, "length": 11.0, "label": "Marked moment", "score": 9,
                     "ts": T0 + 1825}]
    # without a cap the whole padded moment is used; clips further apart than min_gap stay separate
    assert hk.reel_plan(MOMENTS[:1], RECS, max_clip=0)[0]["length"] == 76.0
    apart = hk.reel_plan([moment(600, 0, 9, "A"), moment(620, 0, 8, "B")], RECS, min_gap=2)
    assert [(c["offset"], c["length"]) for c in apart] == [(564.0, 16.0), (584.0, 16.0)]
    joined = hk.reel_plan([moment(600, 0, 9, "A"), moment(620, 0, 8, "B")], RECS, min_gap=5)
    assert [(c["offset"], c["length"], c["label"]) for c in joined] == [(564.0, 36.0, "A + B")]


def test_reel_cut_args_make_uniform_segments():
    args = hk.reel_cut_args("ffmpeg", "rec_a.mp4", 564, 31, "seg1.mp4")
    assert args[0] == "ffmpeg" and args[-1] == "seg1.mp4" and args.index("-ss") < args.index("-i")
    assert args[args.index("-ss") + 1] == "564.000" and args[args.index("-t") + 1] == "31.000"
    vf = args[args.index("-vf") + 1]
    assert "scale=1080:1920:force_original_aspect_ratio=decrease" in vf and "pad=1080:1920:(ow-iw)/2:(oh-ih)/2" in vf
    assert "fps=30" in vf and "drawtext" not in vf
    for flag, value in (("-c:v", "libx264"), ("-c:a", "aac"), ("-pix_fmt", "yuv420p"), ("-r", "30"),
                        ("-movflags", "+faststart")):
        assert args[args.index(flag) + 1] == value
    wide = hk.reel_cut_args("ffmpeg", "rec_a.mp4", 0, 5, "o.mp4", vertical=False)
    assert "scale=1920:1080:" in wide[wide.index("-vf") + 1]
    assert all(isinstance(a, str) for a in args)


def test_reel_caption_is_escaped_for_drawtext():
    def text_of(caption):
        vf = hk.reel_cut_args("ffmpeg", "a.mp4", 0, 5, "o.mp4", caption=caption)[12]
        return vf.split(":text=", 1)[1].split(":fontcolor", 1)[0]

    assert text_of("Gift burst") == "Gift burst"
    assert text_of("a:b") == "a\\\\:b"
    assert text_of("it's") == "it\\\\\\'s"
    assert text_of("50%") == "50\\\\%"
    assert text_of("x,y;[z]") == "x\\,y\\;\\[z\\]"
    assert text_of("back\\slash") == "back\\\\\\\\slash"
    assert text_of(" two\nlines ") == "two lines"
    vf = hk.reel_cut_args("ffmpeg", "a.mp4", 0, 5, "o.mp4", caption="hi", fontfile="C:\\Fonts\\demo.ttf")[12]
    assert "drawtext=fontfile=C\\\\:/Fonts/demo.ttf:expansion=none:text=hi:" in vf
    assert "drawtext" not in hk.reel_cut_args("ffmpeg", "a.mp4", 0, 5, "o.mp4", caption="   ")[12]


def test_reel_concat_list_and_args():
    text = hk.reel_concat_list(["C:\\clips\\it's one.mp4", "seg 2.mp4"])
    assert text == "file 'C:/clips/it'\\''s one.mp4'\nfile 'seg 2.mp4'\n"
    assert hk.reel_concat_list([]) == ""
    args = hk.reel_concat_args("ffmpeg", "list.txt", "reel.mp4")
    assert args[args.index("-f") + 1] == "concat" and args[args.index("-safe") + 1] == "0"
    assert args.index("-f") < args.index("-i") and args[args.index("-i") + 1] == "list.txt"
    assert args[args.index("-c") + 1] == "copy" and args[args.index("-movflags") + 1] == "+faststart"
    assert args[-1] == "reel.mp4"
