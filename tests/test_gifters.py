"""Gifter profile: one person's giving by live and over time."""
from tiktokwatch import gifters

DAY = 86400.0
T0 = 1_700_000_000.0
A = {"id": "1", "handle": "anna.demo", "nickname": "Anna"}
B = {"id": "2", "handle": "ben.demo", "nickname": "Ben"}
C = {"id": "3", "handle": "cy.demo", "nickname": "Cy"}


def gift(ts, u, name, count, diamonds):
    return {"t": "gift", "ts": ts, "user": u, "gift": name, "count": count, "diamonds": diamonds}


def live(i, events):
    start = T0 + i * DAY
    return {"start": start, "end": start + 3600, "key": f"1:{i}", "title": f"Live {i}", "open": False,
            "events": [dict(e, ts=start + e["ts"]) for e in events]}


def lives():
    battle = [{"t": "battle", "ts": 600, "id": "b1", "status": "running", "start": T0 + 4 * DAY + 600, "duration": 300,
               "sides": [{"id": "h", "handle": "", "nickname": "Host", "score": 0, "top": [], "mine": True},
                         {"id": "r", "handle": "", "nickname": "Rival", "score": 0, "top": [], "mine": False}]},
              {"t": "battle", "ts": 900, "id": "b1", "status": "ended", "start": T0 + 4 * DAY + 600, "duration": 300,
               "sides": [{"id": "h", "handle": "", "nickname": "Host", "score": 500, "top": [], "mine": True},
                         {"id": "r", "handle": "", "nickname": "Rival", "score": 100, "top": [], "mine": False}]}]
    return [
        live(0, [gift(120, A, "Rose", 10, 10), gift(300, B, "Lion", 1, 500), {"t": "comment", "ts": 60, "user": A, "text": "hi"}]),
        live(1, [gift(100, A, "Rose", 20, 20), gift(200, B, "Rose", 5, 5)]),
        live(2, [gift(90, A, "Rose", 30, 30), {"t": "comment", "ts": 30, "user": B, "text": "here"}]),
        live(3, [gift(60, A, "Rose", 40, 40), gift(3000, C, "Galaxy", 1, 1000)]),
        live(4, battle + [gift(650, A, "Rose", 100, 100), gift(700, A, "Lion", 1, 500), gift(2000, A, "Rose", 20, 20)]),
    ]


def test_profile_over_time_conserves_and_ranks():
    bl = lives()
    p = gifters.profile(bl, A, now=T0 + 5 * DAY)
    assert p["diamonds"] == 10 + 20 + 30 + 40 + 620 == sum(x["diamonds"] for x in p["lives"])
    assert (p["lives_gave"], p["lives_total"], p["comments"]) == (5, 5, 1)
    everyone = sum(e["diamonds"] for b in bl for e in b["events"] if e["t"] == "gift")
    assert abs(p["share"] - p["diamonds"] / everyone) < 1e-9
    assert p["rank"] == 2 and p["gifters"] == 3          # Cy 1000, Anna 720, Ben 505
    assert p["favourites"][0]["gift"] == "Lion" and p["favourites"][1] == {"gift": "Rose", "count": 220, "diamonds": 220,
                                                                           "share": 220 / 720}
    assert p["biggest"]["diamonds"] == 500 and p["trend"] == "rising"
    assert p["in_battle"] == 600                          # the two gifts sent while the battle was on
    assert any("battles" in s for s in p["patterns"]) and any("Favourite gift: Lion" in s for s in p["patterns"])
    assert [round(d) for _t, d in p["series"]] == [10, 20, 30, 40, 620]
    by_handle = gifters.profile(bl, {"handle": "@Anna.Demo"}, now=T0 + 5 * DAY)
    assert by_handle["diamonds"] == p["diamonds"]         # found by username when the id is not known


def test_one_live_and_recent_scope():
    bl = lives()
    one = gifters.profile(bl, A, key="1:4")
    assert one["diamonds"] == 620 and one["lives_total"] == 1 and one["rank"] == 1
    d = one["lives"][0]
    assert [g["battle"] for g in d["gifts"]] == [True, True, False] and round(d["first_gift_min"], 1) == 10.8
    assert [v for _t, v in one["series"]] == [100, 600, 620]   # running total inside the live
    assert one["segment"] == gifters.profile(bl, A)["segment"]  # the segment describes the person, not the view
    recent = gifters.profile(bl, B, days=2.5, now=T0 + 5 * DAY)
    assert recent["diamonds"] == 0 and recent["patterns"] == ["No gifts from this person in the lives covered here."]
    assert gifters.profile(bl, B)["segment"] == "lapsed"       # big early, nothing in the last three lives


def test_segments_cover_everyone_once():
    bl = lives()
    s = gifters.segments(bl)
    assert s["gifters"] == 3 and sum(r["people"] for r in s["rows"]) == 3
    assert sum(r["diamonds"] for r in s["rows"]) == s["diamonds"] == 2225
    assert abs(sum(r["share"] for r in s["rows"]) - 1) < 1e-9
    assert s["people"]["1"] == "whale" and s["people"]["2"] == "lapsed"
    assert gifters.segment_of([{"diamonds": 0}, {"diamonds": 5}], 0.01, 9) == "oneoff"
    assert gifters.trend_of([{"diamonds": d} for d in (100, 100, 20, 10)])[0] == "fading"


def test_search_filters_and_csv():
    from tiktokwatch import search
    bl = [dict(b, account_id=1, handle="host.demo") for b in lives()]
    everything = search.find(bl)
    assert len(everything["rows"]) == 12 + 2 and everything["lives"] == 5   # 10 gifts, 2 comments, a battle start and end
    assert everything["rows"][0]["ts"] >= everything["rows"][-1]["ts"]      # newest first
    g = search.find(bl, kinds={"gift"})
    assert len(g["rows"]) == 10 and g["diamonds"] == 2225 and g["people"] == 3
    assert [r["text"] for r in search.find(bl, "lion")["rows"]] == ["Lion ×1", "Lion ×1"]
    assert len(search.find(bl, person="@anna")["rows"]) == 8               # 7 gifts and a comment
    assert len(search.find(bl, "rose anna")["rows"]) == 6                  # every word must match
    big = search.find(bl, min_diamonds=500)
    assert [r["diamonds"] for r in big["rows"]] == [500, 1000, 500]
    recent = search.find(bl, since=T0 + 3.5 * DAY)
    assert {r["key"] for r in recent["rows"]} == {"1:4"}
    assert search.find(bl, "zzz")["rows"] == [] and search.find([], "x")["people"] == 0
    csv_text = search.to_csv(g["rows"])
    assert csv_text.splitlines()[0].startswith("When,Host,Type,Username") and len(csv_text.splitlines()) == 11
    assert search.what(g["rows"][0]).startswith("sent ")
