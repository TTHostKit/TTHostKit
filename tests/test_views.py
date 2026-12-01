"""Analytics views: every view answers its question from the saved lives."""
import time

from tiktokwatch import views
from tests.test_analytics import DAY, T0, U, chat, gift, live


def lives6():
    """Six lives a day apart. V1 gives in every live, V2 in the first three then stops, V3 once."""
    out = []
    for i in range(6):
        ev = [chat(10, 1), chat(15, 4), gift(120, 1, 100 * (i + 1)), {"t": "stats", "ts": 50, "viewers": 100 + 10 * i}]
        if i < 3:
            ev.append(gift(700, 2, 300))
        if i == 0:
            ev += [gift(800, 3, 50), {"t": "follow", "ts": 40, "user": U[5]}, {"t": "comment", "ts": 45, "user": U[2], "text": "what time tomorrow?"}]
        if i == 1:
            ev.append(chat(30, 5))
        out.append(live(i, ev))
    return out


def test_periods():
    now = time.mktime((2026, 12, 15, 12, 0, 0, 0, 0, -1))
    s, e = views.period_range("month", now)
    assert time.localtime(s)[:3] == (2026, 12, 1) and e == now
    ps, pe = views.previous_range("month", now)
    assert time.localtime(ps)[:3] == (2026, 11, 1) and pe == s
    assert views.period_range("all", now) == (0.0, now) and views.previous_range("all", now) is None
    s7, _ = views.period_range("7", now)
    assert views.previous_range("7", now) == (s7 - 7 * DAY, s7)
    assert time.localtime(views.month_start(now, 1))[:2] == (2027, 1)
    assert views.change(120, 100) == "+20%" and views.change(5, 0) == "new" and views.change(5, None) == "" and views.change(100, 100) == "no change"


def test_overview_totals_and_comparison():
    bl = lives6()
    v = views.overview(bl[3:], bl[:3], 0.005, "$")
    t = {x.label: x for x in v.tiles}
    assert t["Lives"].value == "3" and t["Diamonds"].value == "1,500"          # 400 + 500 + 600
    assert t["Diamonds"].note == "0% on the period before" or "on the period before" in t["Diamonds"].note or t["Diamonds"].note == "no change"
    assert t["Estimated value"].value == "$7.50" and t["Gifters"].value == "1"
    assert any(a.startswith("Best live:") and "600 diamonds" in a for a in v.answer)
    assert any("Top gifter: V1" in a for a in v.answer)
    assert len(v.tables[0].rows) == 3 and v.tables[0].when[0] == bl[5]["start"] + 1 and v.chart.kind == "bars"
    assert views.overview([], None, 0.005, "$").answer == ["No lives were saved in this period."]


def test_goals_pace():
    now = time.mktime((2026, 12, 16, 0, 0, 0, 0, 0, -1))  # 15 of 31 days gone
    month = [live(0, [gift(10, 1, 4000)]), live(1, [gift(10, 1, 6000)])]
    v = views.goals(month, 40000, 500, 120, now, 0.005, "$")
    text = " ".join(v.answer)
    assert "Diamonds: 10,000 of 40,000 (25%)" in text and "behind" in text and "6 more lives" in text
    assert "Followers: 120 of 500" in text
    assert "goal reached" in " ".join(views.goals(month, 5000, 0, None, now, 0.005, "$").answer)
    assert "No goal is set" in views.goals(month, 0, 0, None, now, 0.005, "$").answer[0]


def test_lifecycle_and_win_back():
    bl = lives6()
    v = views.lifecycle(bl)
    rows = {r[0]: r for r in v.tables[0].rows}
    assert rows["V1  @v1.demo"][1] == "Active" and rows["V1  @v1.demo"][4] == 6
    assert rows["V2  @v2.demo"][1] == "Stopped" and rows["V2  @v2.demo"][4] == 3 and rows["V3  @v3.demo"][1] == "Stopped"
    assert {x.label: x.value for x in v.tiles}["Gave in one live only"] == "33%"
    w = views.win_back(bl)
    assert [r[0] for r in w.tables[0].rows] == ["V2  @v2.demo"]            # V3 gave once: not a regular
    assert w.tables[0].rows[0][1:] == ["900", "300", 3, views._date(bl[2]["start"]), 3]
    assert "1 regular gifter has missed the last 3 lives" in w.answer[0]


def test_gift_timing_and_length():
    bl = lives6()
    v = views.gift_timing(bl)
    assert {x.label: x.value for x in v.tiles}["Best part of a live"] == "0-10 min"   # V1's growing gift at 2:00
    assert v.tables[0].rows[0][2] == "600" and v.tables[0].when[0] == bl[5]["start"] + 120
    assert {x.label: x.value for x in v.tiles}["Otherwise"] == "100%"
    lc = views.length_curve(bl)
    assert lc.tables and lc.tables[0].rows[0][0] == "0-10" and "Diamonds a minute are highest 0 to 10 minutes in" in lc.answer[0]


def test_battle_economics():
    bt = [{"t": "battle", "ts": 600 + s, "id": "b1", "start": None, "duration": 300, "status": "running" if s < 300 else "ended",
           "sides": [{"id": "1", "mine": True, "score": m, "nickname": "Me"}, {"id": "2", "score": th, "nickname": "Remy", "handle": "remy.demo"}]}
          for s, m, th in ((0, 0, 0), (150, 500, 200), (300, 900, 400))]
    b = live(0, [gift(100, 1, 100), gift(700, 1, 600), gift(750, 2, 300), gift(2000, 1, 100)] + bt)
    for e in b["events"]:
        if e.get("t") == "battle":
            e["start"] = b["start"] + 600
    v = views.battle_economics([b])
    t = {x.label: x for x in v.tiles}
    assert t["Battles"].value == "1" and t["Share of diamonds"].value == "82%"     # 900 of 1,100
    assert v.tables[0].rows[0][0] == "Remy" and v.tables[0].rows[0][3] == "900"
    assert [r[0] for r in v.tables[1].rows] == ["V2  @v2.demo"]                   # V2 gave only during the battle
    assert views.battle_economics(lives6()).answer == ["No battles were saved in this period."]


def test_cohorts_funnel_and_followers():
    wk = 7 * DAY
    def at(week, events):
        b = live(0, events)
        shift = week * wk
        b["start"] += shift; b["end"] += shift
        for e in b["events"]:
            e["ts"] += shift
        b["a"]["start"] += shift
        return b
    bl = [at(0, [chat(10, 1), chat(11, 2), chat(12, 3), chat(13, 4), {"t": "follow", "ts": 20, "user": U[2]}, {"t": "follow", "ts": 21, "user": U[3]}]),
          at(1, [chat(10, 1), chat(11, 2), chat(12, 5)]), at(2, [chat(10, 1), chat(12, 6)])]
    c = views.cohorts(bl)
    assert c.tables[0].rows[0][1:4] == [4, "50%", "25%"]       # of week 0's four, two are back in week 1 and one in week 2
    assert {x.label: x.value for x in c.tiles}["Seen in 3 or more weeks"] == "1"
    f = views.funnel(bl)
    assert {x.label: x.value for x in f.tiles}["Seen by name"] == "9" and f.tables[0].rows[-1][1:3] == ["4", "4"]
    q = views.follower_quality(bl)
    assert q.tables[0].rows[-1][1:] == [2, 1, "50%"] and "50% of the people who followed" in q.answer[0]


def test_repeat_topics_and_hosts():
    bl = lives6()
    r = views.repeat(bl)
    assert r.tables[0].rows and r.tables[0].headers[1] == "Kind" and r.chart.kind == "bars"
    t = views.chat_topics([live(0, [{"t": "comment", "ts": 1, "user": U[1], "text": "love this song"},
                                    {"t": "comment", "ts": 2, "user": U[2], "text": "this SONG again please"},
                                    {"t": "comment", "ts": 3, "user": U[2], "text": "what time tomorrow?"},
                                    {"t": "comment", "ts": 4, "user": U[3], "text": "What time tomorrow?"},
                                    {"t": "comment", "ts": 5, "user": U[3], "text": "zzzz zzzz"}])])
    assert t.tables[0].rows[0][:2] == ["song", 2]             # 'this' is too common to count; 'zzzz' came from one person only
    assert all(r[0] != "zzzz" for r in t.tables[0].rows)
    assert t.tables[1].rows[0][:2] == ["what time tomorrow?", 2] and t.tables[1].people[0] == U[2]
    h = views.compare_hosts({"a.demo": bl[:3], "b.demo": bl[3:], "c.demo": []}, lambda _h: (0.01, "£"))
    assert [row[0] for row in h.tables[0].rows] == ["@a.demo", "@b.demo"] and h.tables[0].rows[0][4] == "£15.50"   # 1,550 diamonds
    assert "@a.demo leads" in h.answer[0]


def test_alerts_on_numbers():
    bl = lives6()
    kinds = {n["kind"] for n in views.notable(bl)}
    assert "record_live" in kinds                               # the newest live beat every one before it
    back = lives6() + [live(6, [gift(120, 1, 100), gift(900, 2, 50)])]   # V2 missed lives 3, 4 and 5, then gave again
    n = [x for x in views.notable(back) if x["kind"] == "gifter_back"]
    assert n and n[0]["user"]["handle"] == "v2.demo" and "missing 3 lives" in n[0]["body"]
    assert views.notable(bl[:2]) == []


def test_report_and_year_cards():
    bl = lives6()
    html = views.report_html("Monthly report", "@nova.demo · November 2026", [views.overview(bl, None, 0.005, "$"), views.win_back(bl)])
    assert html.startswith("<!doctype html>") and "How are the lives going?" in html and "Who should I win back?" in html and "<script" not in html
    year = time.localtime(T0).tm_year
    cs = views.year_cards(bl, year)
    assert [c["kind"] for c in cs] == ["recap", "gifters", "milestone"] and cs[1]["rows"][0]["name"] == "V1"
    assert views.year_cards(bl, year + 5) == []
