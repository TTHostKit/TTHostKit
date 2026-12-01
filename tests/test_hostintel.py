"""Host intelligence: every calculation, with the thresholds passed in the way the settings pass them."""
import time

from tiktokwatch import hostintel as hi
from tests.test_analytics import DAY, T0, U, chat, gift, live


def test_net_take_home():
    assert hi.net_money(10000, 0.005) == 50.0
    assert hi.net_money(10000, 0.005, 50, 0) == 25.0
    assert round(hi.net_money(10000, 0.005, 50, 20), 2) == 20.0     # the agency's fee comes off what the platform leaves
    t = hi.take_home(10000, 0.005, "$", 50, 20)
    assert (t["gross"], t["platform"], round(t["agency"], 2), round(t["net"], 2)) == (50.0, 25.0, 5.0, 20.0)
    assert t["text"] == "$20.00 after the platform's 50% and the agency's 20%" and hi.take_home(100, 0.005, "$", 0, 0)["text"] == ""


def test_drop_alerts_respect_share_window_and_cooldown():
    w = hi.DropWatch(share_pct=30, window_s=120, cooldown_s=300)
    assert w.viewers(0, 200) is None and w.viewers(60, 180) is None           # 10% down: under the share
    a = w.viewers(90, 130)
    assert a and a["measure"] == "viewers" and "200 to 130" in a["text"] and "35% down" in a["text"]
    assert w.viewers(100, 100) is None                                          # inside the cooldown
    assert w.viewers(500, 60) is None                                           # the old peak has left the window; 100 was never...
    w2 = hi.DropWatch(share_pct=30, window_s=120, cooldown_s=0)
    assert w2.viewers(0, 10) is None and w2.viewers(10, 3) is None              # a tiny room is noise, not a drop
    c = hi.DropWatch(share_pct=50, window_s=60, cooldown_s=0, measures=("chat",))
    for i in range(20):
        c.comment(i * 3)                                                        # 20 comments in the first minute
    assert c.tick(118) and "Chat slowed from 20 to 0" in c.tick(119)["text"]
    assert hi.DropWatch(measures=("chat",)).viewers(0, 500) is None             # viewers not asked for


def test_repeats_and_warn_words():
    f = hi.RepeatFilter(repeats=3, window_s=60)
    assert [f.is_repeat(t, "u1", "Follow me!!") for t in (0, 5, 10)] == [False, False, True]
    assert f.is_repeat(11, "u2", "follow  ME!!") is True                        # the same text from someone else still counts
    assert f.is_repeat(200, "u1", "follow me!!") is False                       # outside the window
    assert hi.warn_hit("please send your address now", ["Address", "phone"]) == "address"
    assert hi.warn_hit("addressing the crowd", ["address"]) == "" and hi.warn_hit("hello", []) == ""


def test_goal_raises_itself():
    assert hi.next_goal(1000, 400) == 1000 and hi.next_goal(0, 50) == 0
    assert hi.next_goal(1000, 1000, 25) == 1300                                 # 1,250 rounded up to a tidy number
    assert hi.next_goal(1000, 5000, 25) > 5000                                  # keeps rising past a big jump
    assert hi.next_goal(1000, 1000, 25, cap=1100) == 1100 and hi.next_goal(1100, 1200, 25, cap=1100) == 1100


def test_gift_tiers():
    assert hi.tiers("100, 1000 5000; x") == [100, 1000, 5000]
    assert [hi.tier_of(d, [100, 1000, 5000]) for d in (5, 100, 999, 1000, 20000)] == [0, 100, 100, 1000, 5000]


def test_battle_gap_and_final_window():
    series = [(0, 0, 0), (30, 100, 400), (60, 200, 900), (90, 800, 1000)]
    g = hi.battle_gap(series, now=90, ends=300, final_window=30, rate_window=30)
    assert g["gap"] == -200 and g["leading"] is False and g["final"] is False
    assert round(g["my_rate"]) == 1200 and round(g["their_rate"]) == 200          # the last 30 seconds: +600 and +100
    assert round(g["needed"]) == 257                                              # 200 behind with 210 s left, plus their pace
    f = hi.battle_gap(series, now=280, ends=300, final_window=30)
    assert f["final"] is True and round(f["left"]) == 20
    assert "Behind by 200" in hi.gap_text(g) and "need 257 a min to draw level" in hi.gap_text(g)
    assert hi.battle_gap([], 0, 0)["gap"] == 0 and hi.gap_text(hi.battle_gap([(0, 5, 5)], 1, 60)).startswith("Level")


def test_digest_after_a_live():
    before = [live(i, [gift(30, 1, 500), {"t": "stats", "ts": 50, "viewers": 100}]) for i in range(4)]
    b = live(5, [gift(30, 1, 100), gift(40, 4, 50), {"t": "stats", "ts": 50, "viewers": 200}, {"t": "stats", "ts": 130, "viewers": 90},
                 chat(10, 2)] + [chat(60 + i, 3) for i in range(30)])
    d = hi.live_digest(b, before, moments=3, drops=2, supporters=5, drop_pct=20)
    assert d["headline"].startswith("150 diamonds from 2 gifters · peak 200 viewers")
    assert d["drops"] and d["drops"][0]["from"] == 200 and d["drops"][0]["to"] == 90
    assert [r["nickname"] for r in d["new_top"]] == ["V4"]                         # V1 gave before; V4 is new
    text = " ".join(d["actions"])
    assert "Thank the new top gifters by name next live: V4" in text and "viewers fell from 200 to 90" in text
    assert "against your usual 500" in text
    out = hi.digest_text(d, "Nova")
    assert out.startswith("After the live · Nova") and "Biggest drop-offs" in out and "Suggested" in out
    assert hi.live_digest(b, before, drop_pct=80)["drops"] == []                   # the threshold is the caller's


def test_forecast():
    bl = [live(i, [gift(30, 1, 1000 * (i + 1))]) for i in range(5)]               # an hour each: 1,000 to 5,000 an hour
    v = hi.forecast(bl, 10, 0.005, "$", lookback=12, platform_pct=50)
    t = {x.label: x.value for x in v.tiles}
    assert t["Estimate"] == "30,000" and t["Likely range"] == "20,000 to 40,000" and t["Take-home"] == "$75.00"
    assert "based on your last 5 lives" in v.answer[1] and "estimate" in v.note.lower()
    assert "at least three" in hi.forecast(bl[:2], 10, 0.005, "$").answer[0]


def test_posts_and_the_live_after():
    bl = [live(i, [gift(30, 1, 1000)]) for i in range(4)] + [live(5, [gift(30, 1, 3000)]), live(6, [gift(30, 1, 500)])]
    posts = [{"created_ts": bl[4]["start"] - 2 * 3600, "title": "teaser"},          # 2 h before a strong live
             {"created_ts": bl[5]["start"] - 2.5 * 3600, "title": "another"},       # 2.5 h before a weak one
             {"created_ts": bl[5]["start"] + 30 * DAY, "title": "nothing after"}]
    v = hi.posts_to_lives(posts, bl, window_h=24, norm_lives=10, min_sample=2)
    gaps, each = v.tables
    assert gaps.rows == [["1 to 3 hours", 2, "+75%", "yes"]]                         # +200% and -50%
    assert [r[1] for r in each.rows] == ["another", "teaser"] and each.rows[1][-1] == "+200%"
    assert "Best gap so far: 1 to 3 hours" in v.answer[1]
    one = hi.posts_to_lives(posts[:1], bl, min_sample=2)
    assert "No gap has 2 or more posts yet" in one.answer[1] and one.tables[0].rows[0][3] == "no, only 1"
    assert "No post was followed" in hi.posts_to_lives([], bl).answer[0]


def test_rival_and_their_gifters():
    mine = [live(0, [gift(30, 1, 1000), chat(5, 2)])]
    theirs = [live(1, [gift(30, 1, 200), gift(31, 3, 700), gift(32, 2, 50)])]
    v = hi.rival("me.demo", mine, "them.demo", theirs, lambda _h: (0.005, "$"))
    t, only = v.tables
    assert t.headers == ["Measure", "@me.demo", "@them.demo", "Ahead"] and ["Diamonds", "1,000", "950", "@me.demo"] in t.rows
    assert [r[0] for r in only.rows] == ["V3  @v3.demo"]                            # V1 gifts in both; V2 chatted in mine
    assert "1 of their 3 gifters have never been seen in your lives." in v.answer[-1]
    short = hi.rival("me.demo", mine, "them.demo", theirs, lambda _h: (0.005, "$"), measures=["diamonds", "gifters"])
    assert [r[0] for r in short.tables[0].rows] == ["Diamonds", "Gifters"]
    assert "Both hosts need saved lives" in hi.rival("a", mine, "b", [], lambda _h: (0.005, "$")).answer[0]


def test_usual_hours_message_and_heatmap_measure():
    b = live(0, [gift(30, 1, 300), gift(40, 1, 100), gift(7200, 1, 50)])
    hrs = hi.usual_hours([b], U[1])
    h0 = time.localtime(b["start"] + 30).tm_hour
    assert hrs[0] == (h0, 400) and hi.hours_text(hrs).startswith(f"Usually gives around {h0:02d}:00")
    assert hi.usual_hours([b], U[5]) == [] and hi.hours_text([]) == ""
    msg = hi.winback_message("Hi {name}, we missed you at {host}'s lives! {unknown}", {"nickname": "Ana", "handle": "ana.demo"}, "Nova", 12)
    assert msg == "Hi Ana, we missed you at Nova's lives! {unknown}"
    grid = [[{"minutes": 60.0, "diamonds": 500, "avg_viewers": 100}, {"minutes": 30.0, "diamonds": 50, "avg_viewers": 0}]]
    hi.add_per_viewer_hour(grid)
    assert grid[0][0]["diamonds_per_viewer_hour"] == 5.0 and grid[0][1]["diamonds_per_viewer_hour"] == 0.0


def test_copilot_helpers_are_each_optional_and_configurable():
    from tiktokwatch.hostkit import CoPilot
    plain = CoPilot(known={}, goal_target=0)
    assert plain.feed({"t": "join", "user": U[1], "ts": 1.0}) == [] and plain.state()["alerts"] == []
    assert plain.feed({"t": "stats", "viewers": 500, "ts": 2.0}) == []

    cp = CoPilot(known={"1": {"diamonds": 5000, "lives": 4}}, goal_kind="diamonds", goal_target=1000, host_handle="host.demo",
                 vip={"1": "Whale"}, drop=hi.DropWatch(30, 120, 0), spam=hi.RepeatFilter(3, 60), warn_words=["address"],
                 auto_goal=(25, 0))
    a = cp.feed({"t": "join", "user": U[1], "ts": 10.0})
    assert [x["type"] for x in a] == ["vip_join"] and a[0]["text"] == "V1 is here (Whale, 5,000 diamonds before)" and a[0]["plain"] == "V1 is here (Whale)"
    assert not [x for x in cp.feed({"t": "comment", "user": U[1], "text": "hi", "ts": 11.0}) if x["type"] == "vip_join"]   # said once
    cp.feed({"t": "stats", "viewers": 300, "ts": 20.0})
    d = cp.feed({"t": "stats", "viewers": 150, "ts": 60.0})
    assert [x["type"] for x in d] == ["drop"] and "300 to 150" in d[0]["text"]
    w = cp.feed({"t": "comment", "user": U[2], "text": "send me your address", "ts": 61.0})
    assert [x["word"] for x in w if x["type"] == "warn_word"] == ["address"]
    for i in range(3):
        cp.feed({"t": "comment", "user": U[3], "text": "follow me?", "ts": 70.0 + i})
    st = cp.state()
    assert st["spam_hidden"] == 1 and len([q for q in st["questions"] if q["text"] == "follow me?"]) == 2      # the third repeat is hidden
    g = cp.feed({"t": "gift", "user": U[4], "diamonds": 1200, "count": 1, "ts": 80.0})
    assert [x["type"] for x in g][-2:] == ["goal_reached", "goal_raised"] and cp.goal_target == 1300
    assert cp.state()["goal"]["target"] == 1300 and cp.state()["alerts"][0]["type"] == "goal_raised"
    fixed = CoPilot(goal_target=100)
    assert [x["type"] for x in fixed.feed({"t": "gift", "user": U[4], "diamonds": 500, "count": 1, "ts": 1.0})] == ["goal_reached"] and fixed.goal_target == 100
