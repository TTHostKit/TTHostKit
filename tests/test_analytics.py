"""Host scorecard, gifter leaderboard and the audience of one live."""
from tiktokwatch import analytics
from tiktokwatch import insights as ins

DAY = 86400.0
T0 = 1_700_000_000.0
U = {i: {"id": str(i), "handle": f"v{i}.demo", "nickname": f"V{i}"} for i in range(1, 9)}


def live(i, events, minutes=60):
    start = T0 + i * DAY
    ev = [dict(e, ts=start + e["ts"]) for e in events]
    b = {"start": start, "end": start + minutes * 60, "key": f"1:{i}", "title": "", "open": False, "events": ev}
    b["a"] = ins.analyse(ev, b["start"], b["end"])
    return b


def gift(ts, u, d, n=1):
    return {"t": "gift", "ts": ts, "user": U[u], "gift": "Rose", "count": n, "diamonds": d}


def chat(ts, u):
    return {"t": "comment", "ts": ts, "user": U[u], "text": "hi"}


def lives():
    return [
        live(0, [chat(10, 1), chat(20, 2), gift(30, 1, 100), {"t": "follow", "ts": 40, "user": U[3]},
                 {"t": "stats", "ts": 50, "viewers": 100, "likes": 500}]),
        live(1, [chat(10, 1), gift(30, 1, 200), gift(40, 4, 50), {"t": "stats", "ts": 50, "viewers": 120, "likes": 900}]),
        live(2, [chat(10, 1), chat(11, 5), gift(30, 1, 300), gift(40, 4, 60), {"t": "stats", "ts": 50, "viewers": 150, "likes": 10}]),
        live(3, [chat(10, 5), chat(12, 6), gift(30, 1, 600), gift(35, 6, 20), {"t": "share", "ts": 60, "user": U[7]},
                 {"t": "likes", "ts": 70, "by": [{"user": U[8], "count": 40}, {"user": U[5], "count": 5}]},
                 {"t": "people", "ts": 3000, "rows": [{"user": U[8], "joins": 3, "likes": 40, "comments": 0, "first": T0, "last": T0},
                                                       {"user": {"id": "99", "handle": "quiet.demo", "nickname": "Quiet"},
                                                        "joins": 1, "likes": 0, "comments": 0}]},
                 {"t": "stats", "ts": 50, "viewers": 200, "likes": 50}]),
    ]


def test_audience_includes_silent_viewers_and_roles():
    rows = analytics.audience(lives()[3]["events"])
    by = {r["handle"]: r for r in rows}
    assert set(by) == {"v1.demo", "v5.demo", "v6.demo", "v7.demo", "v8.demo", "quiet.demo"}
    assert rows[0]["handle"] == "v1.demo" and rows[0]["role"] == "Gifter" and rows[0]["diamonds"] == 600
    assert by["v8.demo"]["likes"] == 40 and by["v8.demo"]["joins"] == 3 and by["v8.demo"]["role"] == "Liker"
    assert by["quiet.demo"]["role"] == "Watcher" and by["v7.demo"]["role"] == "Supporter"
    assert by["v6.demo"]["comments"] == 1 and by["v6.demo"]["diamonds"] == 20
    s = analytics.audience_summary(rows)
    assert s["people"] == 6 and s["diamonds"] == 620 and s["roles"]["Watcher"] == 1


def test_host_scorecard_totals_trends_and_loyalty():
    bl = lives()
    sc = analytics.host_scorecard(bl, rate=0.01)
    assert sc["totals"]["lives"] == 4 and sc["totals"]["diamonds"] == 100 + 250 + 360 + 620
    assert sc["totals"]["diamonds"] == sum(x["diamonds"] for x in sc["lives"])
    assert abs(sc["totals"]["value"] - 13.30) < 1e-9
    first, last = sc["lives"][0], sc["lives"][3]
    assert (first["people"], first["new_people"], first["returning"]) == (3, 3, 0)
    assert last["people"] == 6 and last["new_people"] == 4 and last["returning"] == 2   # V1 and V5 were seen before
    assert first["gift_conversion"] == 0.5 and round(first["diamonds_per_hour"]) == 100
    assert first["likes"] == 500 and last["shares"] == 1
    assert sc["changes"]["diamonds"] > 1.5                       # recent lives earn far more than the earlier ones
    assert sc["best"]["diamonds"]["key"] == "1:3"
    assert sum(b["people"] for b in sc["loyalty"]) == sc["totals"]["people"] == 9
    assert abs(sum(b["share"] for b in sc["loyalty"]) - 1) < 1e-9
    assert 0 < sc["returning_share"] < 1
    text = " ".join(analytics.host_takeaways(sc))
    assert "Diamonds per live are up" in text and "came to more than one live" in text
    assert analytics.host_takeaways(analytics.host_scorecard([])) == ["No saved lives yet for this account."]


def test_gifter_board_ranks_movers_and_retention():
    bl = lives()
    g = analytics.gifter_board(bl, recent=2)
    assert g["gifters"] == 3 and g["diamonds"] == 1330 == sum(r["diamonds"] for r in g["rows"])
    top = g["rows"][0]
    assert (top["handle"], top["diamonds"], top["lives"], top["rank"]) == ("v1.demo", 1200, 4, 1)
    assert top["recent"] == 900 and top["before"] == 300 and top["trend"] == "rising"
    assert abs(sum(r["share"] for r in g["rows"]) - 1) < 1e-9
    assert [r["handle"] for r in g["movers_up"]] == ["v1.demo", "v4.demo"]   # biggest rise first
    assert g["repeat_rate"] == 2 / 3                              # V1 and V4 gave in more than one live
    r0 = g["retention"][0]
    assert (r0["new_gifters"], r0["came_back"], r0["rate"]) == (1, 1, 1.0)
    assert {r["segment"] for r in g["rows"]} <= {k for k, _n, _d in __import__("tiktokwatch.gifters", fromlist=["x"]).SEGMENTS}
    assert analytics.gifter_board([])["rows"] == []


def test_live_summary_covers_the_whole_live():
    b = live(0, [chat(10, 1), chat(20, 1), chat(25, 2), gift(30, 1, 600), gift(700, 2, 300), gift(710, 3, 100, n=5),
                 {"t": "follow", "ts": 40, "user": U[3]}, {"t": "share", "ts": 60, "user": U[4]},
                 {"t": "stats", "ts": 50, "viewers": 100, "likes": 500, "total_viewers": 900},
                 {"t": "stats", "ts": 800, "viewers": 140, "likes": 700, "total_viewers": 1500}])
    s = analytics.live_summary(b, rate=0.005)
    t = s["totals"]
    assert (t["diamonds"], t["gifters"], t["gifts"], t["gift_events"]) == (1000, 3, 7, 3)
    assert (t["comments"], t["chatters"], t["follows"], t["shares"]) == (3, 2, 1, 1)
    assert (t["peak_viewers"], t["total_viewers"], t["likes"], t["value"]) == (140, 1500, 700, 5.0)
    assert t["people"] == 4 and t["gifter_rate"] == 0.75 and t["median_per_gifter"] == 300
    g = s["gifters"]
    assert [(r["rank"], r["nickname"], r["diamonds"]) for r in g] == [(1, "V1", 600), (2, "V2", 300), (3, "V3", 100)]
    assert g[0]["share"] == 0.6 and round(g[1]["cum_share"], 2) == 0.9 and g[0]["comments"] == 2
    assert g[1]["first"] == 700 and g[0]["biggest_gift"]["diamonds"] == 600
    assert s["biggest_gifts"][0]["pos"] == 30 and s["timing"]["first_gift"] == 30
    assert s["timing"]["busiest"] == {"pos": 0, "diamonds": 600} and s["timing"]["battle_share"] is None
    assert s["chatters"][0]["comments"] == 2
    text = " ".join(s["takeaways"])
    assert "Top gifter: V1 with 600 diamonds, 60% of the live." in text
    assert "Half of the diamonds came from 1 person." in text


def test_live_summary_without_gifts():
    s = analytics.live_summary(live(0, [chat(10, 1)]))
    assert s["gifters"] == [] and s["totals"]["diamonds"] == 0
    assert s["takeaways"][0] == "No gifts were seen in this live."


def test_drill_down_behind_the_numbers():
    from tiktokwatch import drill
    b = live(0, [chat(10, 1), chat(20, 1), chat(25, 2), gift(30, 1, 600), gift(65, 1, 5, n=5), gift(700, 2, 300),
                 {"t": "gift", "ts": 705, "user": U[3], "gift": "Galaxy", "count": 1, "diamonds": 1000},
                 {"t": "follow", "ts": 40, "user": U[1]}])
    b2 = live(1, [gift(30, 1, 50), chat(31, 1)])
    # one person, one live: "3 gifts" -> which gifts
    d = drill.person([b], U[1])
    types, every, comments, other = d.sections
    assert d.title == "V1  @v1.demo" and "6 gifts worth 605 diamonds" in d.summary and "in this live" in d.summary
    assert types.rows == [["Rose", 2, 6, "605", "100%"]]
    assert [r[1:] for r in every.rows] == [["Rose ×1", "600"], ["Rose ×5", "5"]] and every.rows[0][0] == "0:30"
    assert every.when[0] == b["start"] + 30 and len(comments.rows) == 2 and other.rows == [["0:40", "followed"]]
    # the same person across two lives: dated, and counted per live
    d2 = drill.person([b, b2], U[1])
    assert "across 2 lives" in d2.summary and "seen in 2 of 2 lives" in d2.summary and len(d2.sections[1].rows) == 3
    # one kind of gift -> who sent it
    g = drill.gift_type([b], "Rose")
    assert [r[1] for r in g.sections[0].rows] == ["V1  @v1.demo", "V2  @v2.demo"] and g.sections[0].rows[0][4] == "605"
    assert len(g.sections[1].rows) == 3 and "by 2 people" in g.summary
    # a size band -> the gifts in it
    s = drill.gift_size([b], 100, 1000, "100-999")
    assert [r[3] for r in s.sections[0].rows] == ["600", "300"] and s.title == "Gifts of 100-999 diamonds"
    assert len(drill.gift_size([b], 1000, None).sections[0].rows) == 1
    # a minute -> everything in it
    m = drill.moment([b], b["start"], 60)
    assert [r[1] for r in m.sections[0].rows] == ["comment", "comment", "comment", "gift", "follow"]
    assert "3 comments, 1 gifts worth 600 diamonds, 1 follows" in m.summary and m.sections[2].rows[0][1:] == ["V1  @v1.demo", 2]
    # someone who did nothing
    assert drill.person([b], U[8]).empty
