"""Share cards: what is on them, their captions, brand colours and what the animations show."""
from tiktokwatch import analytics, cards
from tests.test_analytics import U, chat, gift, live


def summary():
    b = live(0, [chat(10, 1), gift(30, 1, 600), gift(700, 2, 300), gift(710, 3, 100, n=5),
                 {"t": "follow", "ts": 40, "user": U[3]}, {"t": "stats", "ts": 50, "viewers": 1400, "likes": 500}], minutes=75)
    return analytics.live_summary(b), b


BR = {"handle": "nova.demo", "nickname": "Nova", "hashtags": ["#live", "#demo"], "credit": "Edit by KIT"}


def test_gifters_card_and_caption():
    s, b = summary()
    c = cards.gifters_card(s, b["start"])
    assert c["title"] == "Thank you!" and [(r["name"], r["value"]) for r in c["rows"]] == [("V1", 600), ("V2", 300), ("V3", 100)]
    assert c["sub"] == "3 gifters · 1,000 diamonds"
    cap = cards.caption(c, BR)
    assert cap.split("\n\n") == ["Thank you to tonight's top gifters on @nova.demo's live!", "@v1.demo @v2.demo @v3.demo",
                                 "#live #demo", "Edit by KIT"]
    assert cards.gifters_card({"gifters": [], "totals": s["totals"]}) is None


def test_recap_card():
    s, b = summary()
    c = cards.recap_card(s, b["start"])
    assert dict(c["tiles"]) == {"Time live": "1h 15m", "Peak viewers": "1,400", "Diamonds": "1,000", "Gifts": "7",
                                "Comments": "1", "New followers": "1"}
    assert c["sub"] == "Top gifter: V1 · 600 diamonds" and c["count"] == 1000
    assert cards.caption(c, BR).startswith("@nova.demo's live in numbers: 1,400 peak viewers, 1,000 diamonds, 7 gifts.")


def test_battle_card_and_caption():
    bt = {"sides": [{"mine": True, "score": 900, "top": [{"nickname": "V1", "score": 500}]}, {"score": 400}],
          "mine": 900, "theirs": 400, "result": "won", "opponent": "Remy", "start": 1000.0,
          "series": [(1000, 0, 0), (1060, 300, 400), (1120, 900, 400)]}
    c = cards.battle_card(bt, "Nova")
    assert (c["title"], c["result"], c["left"], c["right"]) == ("Victory!", "WON", {"name": "Nova", "score": 900}, {"name": "Remy", "score": 400})
    assert c["sub"] == "Top supporter: V1 · 500"
    assert cards.caption(c, BR).startswith("@nova.demo won the battle 900 to 400 against Remy!")
    assert cards.battle_at(c["series"], 0.0) == (0, 0, False) and cards.battle_at(c["series"], 1.0) == (900, 400, True)
    mid = cards.battle_at(c["series"], 0.375)  # half way through the replay part
    assert mid == (300, 400, False)


def test_milestones():
    f = [(1.0, 22900), (2.0, 22980), (3.0, 23150)]
    c = cards.milestone_card(f, [])
    assert (c["value"], c["unit"], c["sub"]) == (23000, "followers", "Now 23,150 and growing")
    assert cards.milestone_card([(1.0, 23010), (2.0, 23150)], []) is None  # nothing was passed in what we saw
    r = cards.milestone_card([], [(10.0, 300), (20.0, 280), (30.0, 420)])
    assert (r["kicker"], r["value"], r["sub"]) == ("NEW RECORD", 420, "Previous best 300")
    assert cards.milestone_card([], [(10.0, 500), (20.0, 420)]) is None
    assert "just hit 23,000 followers" in cards.caption(c, BR)


def test_brand_colours_and_hashtags():
    assert cards.colour("ff0080", "#000000") == "#FF0080" and cards.colour("#abc", "#000000") == "#AABBCC"
    assert cards.colour("purple", "#7C6CFF") == "#7C6CFF"
    assert cards.text_on("#FFE600") == "#101014" and cards.text_on("#3A0CA3") == "#FFFFFF"
    assert cards.readable("#22D3EE") == "#22D3EE"  # already clear on the dark card
    dark = cards.readable("#1A1040")
    assert dark != "#1A1040" and cards.contrast(dark, "#0E0F16") >= 3.0
    assert cards.hashtags("#live tiktok, #Battle  #LIVE") == ["#live", "#tiktok", "#Battle"]
    b = cards.brand({"handle": "nova.demo", "nickname": "Nova"}, {"brand.accent": "nope", "brand.accent2": "#0f0", "brand.credit": " Edit  by KIT ",
                                                                  "brand.hashtags": "live", "brand.stamp": True}.get)
    assert (b["accent"], b["accent2"], b["credit"], b["hashtags"], b["stamp"]) == ("#7C6CFF", "#00FF00", "Edit by KIT", ["#live"], True)


def test_animation_states():
    assert cards.count_at(1000, 0.0) == 0 and cards.count_at(1000, 0.8) == 1000 and cards.count_at(1000, 1.0) == 1000
    assert 0 < cards.count_at(1000, 0.2) < 1000
    gifts = [(0.0, "a", 100), (50.0, "b", 300), (100.0, "a", 500)]
    names = {"a": "Ana", "b": "Bo"}
    start = cards.race_at(gifts, names, 0.0)
    assert [(r["name"], r["value"]) for r in start] == [("Ana", 100)]
    mid = cards.race_at(gifts, names, 0.5)   # 62% of the way through the live: Bo has overtaken
    assert [(r["name"], r["value"]) for r in mid] == [("Bo", 300), ("Ana", 100)]
    end = cards.race_at(gifts, names, 1.0)
    assert [(r["name"], r["value"], r["rank"]) for r in end] == [("Ana", 600, 0.0), ("Bo", 300, 1.0)]
    assert cards.short(12345) == "12.3K" and cards.short(999) == "999" and cards.short(2500000) == "2.5M" and cards.short(1500) == "1,500"
    assert cards.SIZES["9x16"] == (1080, 1920) and cards.SIZES["1x1"] == (1080, 1080) and cards.SIZES["16x9"] == (1920, 1080)
