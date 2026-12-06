"""Post analytics: every number is worked out from saved readings, and says "unknown" rather than guess.
All names are made up; nothing here touches the network."""
import asyncio
import json
import time

from tthostkit import companion, hostjobs
from tthostkit import postintel as pi
from tthostkit.db import Database
from tthostkit.settings import FIELDS, Settings
from tthostkit.settings_schema import EVENT_HELP, EVENT_KINDS, HELP

HOUR, DAY = pi.HOUR, pi.DAY
NOW = 1_800_000_000.0


def post(i, age_h, kind="video", now=NOW, **more):
    return {"id": f"p{i}", "created_ts": now - age_h * HOUR, "title": f"Post {i} #demo", "url": f"https://example.invalid/p{i}",
            "kind": kind, "views": None, "likes": None, **more}


def readings(p, views_at, first_h=0.25, every_h=1.0, until_h=14 * 24, now=NOW, like=0.1):
    """Readings of one post from first_h after posting, every every_h, until until_h or now."""
    out, h = [], first_h
    while h <= until_h and p["created_ts"] + h * HOUR <= now:
        v = int(views_at(h))
        out.append({"post_id": p["id"], "ts": p["created_ts"] + h * HOUR, "views": v, "likes": int(v * like)})
        h += every_h
    return out


def steady(rate=100.0, flat_after_h=30.0):
    """Views that rise by `rate` an hour and stop after flat_after_h."""
    return lambda h: rate * min(h, flat_after_h)


def account(n_old=8, now=NOW):
    """n_old finished posts, 5 to 5+n_old days old, each with 100 views an hour for its first 30 hours."""
    posts = [post(i, (5 + i) * 24, now=now) for i in range(n_old)]
    return posts, [s for p in posts for s in readings(p, steady(), now=now)]


# -- a value at an age: between the readings on either side, or unknown ----------------------------------
def test_value_at_is_interpolated_and_unknown_outside_the_tolerance():
    assert pi.tolerance(HOUR) == HOUR and pi.tolerance(DAY) == 3 * HOUR and pi.tolerance(7 * DAY) == 21 * HOUR
    ages, vals = [0.5 * HOUR, 1.5 * HOUR], [100, 300]
    assert pi.value_at(ages, vals, HOUR) == 200                                    # half way between the two readings
    assert pi.value_at(ages, vals, 1.5 * HOUR) == 300                              # a reading exactly then
    assert pi.value_at(ages, vals, 2 * HOUR) is None                               # nothing at or after that age: not extended
    assert pi.value_at([1.5 * HOUR], [300], HOUR) == 200                           # the moment of posting is a reading of 0 views
    assert pi.value_at([0.2 * HOUR, 2.5 * HOUR], [50, 900], HOUR) is None          # the next reading is 1.5 hours on: too far
    assert pi.value_at([5 * HOUR], [900], HOUR) is None                            # first seen late: no guess from 0
    assert pi.value_at([22 * HOUR, 26 * HOUR], [1000, 2000], DAY) == 1500
    assert pi.value_at([20 * HOUR, 26 * HOUR], [1000, 2000], DAY) is None          # 4 hours before: outside 3
    assert pi.value_at([22 * HOUR, 28 * HOUR], [1000, 2000], DAY) is None          # 4 hours after
    assert pi.value_at([], [], HOUR) is None


def test_curves_leave_out_stories_and_bad_readings():
    a, story, undated = post(1, 10), post(2, 10, kind="story"), dict(post(3, 10), created_ts=None)
    t0 = a["created_ts"]
    samples = [{"post_id": "p1", "ts": t0 + 2 * HOUR, "views": 20, "likes": 2}, {"post_id": "p1", "ts": t0 + HOUR, "views": 10, "likes": None},
               {"post_id": "p1", "ts": t0 - 60, "views": 5, "likes": 0},           # before the post existed
               {"post_id": "p1", "ts": t0 + 3 * HOUR, "views": None, "likes": 1},  # no view count
               {"post_id": "p2", "ts": t0 + HOUR, "views": 99, "likes": 9}, {"post_id": "gone", "ts": t0, "views": 1, "likes": 0}]
    cs = pi.curves([a, story, undated], samples)
    assert [c["id"] for c in cs] == ["p1"]
    assert cs[0]["ages"] == [HOUR, 2 * HOUR] and cs[0]["views"] == [10, 20] and cs[0]["likes"] == [None, 2]   # put in order
    assert pi.curves([], samples) == [] and pi.analyse([], []) == []


# -- the usual: the middle of the other recent posts, and silence with too few -----------------------------
def test_usual_is_the_median_of_the_other_posts_and_needs_a_minimum():
    posts = [post(i, 48 + i * 24) for i in range(6)]                                # p0 newest ... p5 oldest
    at_24h = [900, 100, 200, 300, 400, 10_000]                                      # one runaway does not move the middle much
    samples = [s for p, v in zip(posts, at_24h) for s in readings(p, lambda h, v=v: v * min(h, 24) / 24, first_h=1.0)]
    rows = {c["id"]: c for c in pi.analyse(posts, samples, min_usual=5)}
    assert rows["p0"]["at"][DAY] == 900
    assert rows["p0"]["usual"][DAY] == (300, 5)                                     # the middle of 100, 200, 300, 400, 10,000: itself left out
    assert rows["p0"]["mark"][DAY] == "above" and rows["p1"]["mark"][DAY] == "below"
    assert rows["p3"]["usual"][DAY] == (400, 5) and rows["p3"]["mark"][DAY] == "below"   # 300 against 400 is 0.75
    assert rows["p4"]["usual"][DAY] == (300, 5) and rows["p4"]["mark"][DAY] == "above"   # 400 against 300 is 1.33
    few = {c["id"]: c for c in pi.analyse(posts, samples, min_usual=6)}
    assert few["p0"]["usual"][DAY] == (300, 5) and few["p0"]["mark"][DAY] == ""     # five others when six are asked for: not called
    assert pi.mark(None, 300, 9, 5) == "" and pi.mark(500, None, 9, 5) == "" and pi.mark(500, 0, 9, 5) == ""
    assert pi.mark(300, 300, 5, 5) == "usual" and pi.mark(375, 300, 5, 5) == "above" and pi.mark(240, 300, 5, 5) == "below"
    # only the 20 most recent other posts count
    many = [post(i, 48 + i * 24) for i in range(30)]
    ms = [s for i, p in enumerate(many) for s in readings(p, lambda h, i=i: (100 if i <= 20 else 9000) * min(h, 24) / 24, first_h=1.0, until_h=30)]
    assert {c["id"]: c for c in pi.analyse(many, ms)}["p0"]["usual"][DAY] == (100, 20)


def test_a_post_first_seen_late_shows_unknown_never_a_guess():
    posts, samples = account()
    late = post(50, 6 * 24)
    samples += readings(late, steady(), first_h=60)                                 # the app was closed for its first 60 hours
    v = pi.scoreboard(posts + [late], samples, NOW)
    row = next(r for r in v.tables[1].rows if r[1].startswith("Post 50 "))
    assert row[5] == "–" and row[6] == "–"                                          # after 1 hour, after 24 hours
    assert row[2] == "3,000" and row[8] == "finished"                               # what it has now is known
    c = next(c for c in pi.analyse(posts + [late], samples) if c["id"] == "p50")
    assert c["flat_age"] is None                                                    # it had flattened before the first reading: when is not known


# -- growing or finished ------------------------------------------------------------------------------
def test_growth_state_and_when_a_post_flattened():
    def state(age_h, fn, **k):
        p = post(1, age_h)
        return pi.growth_state(pi.curves([p], readings(p, fn, **k))[0])
    g = state(72, steady(100, 1000))
    assert g["state"] == "still growing" and g["gain_24"] == 2400 and g["flat_age"] is None
    f = state(100, steady(100, 30))
    assert f["state"] == "finished" and f["gain_24"] == 0
    assert abs(f["flat_age"] - 28.5 * HOUR) < 60                                    # 95% of 3,000 views, reached at 28.5 hours
    assert state(10, steady())["state"] == "too new to say"                         # under 24 hours of readings
    assert state(100, lambda h: 0)["state"] == "too new to say"                     # never any views: nothing to call finished
    assert pi.growth_state(pi.curves([post(1, 5)], [])[0])["state"] == "no readings"
    slow = state(200, lambda h: 5000 + 5 * h)                                       # 120 a day on about 6,000: just 2%
    assert slow["state"] == "still growing"
    assert state(200, lambda h: 50_000 + 5 * h)["state"] == "finished"              # the same gain on 50,000 is not growth


# -- taking off -------------------------------------------------------------------------------------------
def test_takeoff_needs_a_fresh_reading_the_right_age_enough_views_and_enough_other_posts():
    posts, samples = account()                                                      # the usual is 100 views an hour

    def hot(age_h, rate, first_h=0.25, n_old=8, multiple=3.0, min_usual=5, now=NOW):
        new = post(99, age_h)
        s = samples + readings(new, lambda h: rate * h, first_h=first_h)
        return pi.taking_off(posts[:n_old] + [new], s, now, multiple, min_usual)

    got = hot(5.25, 400)
    assert len(got) == 1 and got[0]["post"]["id"] == "p99"
    assert got[0]["views"] == 2100 and got[0]["usual"] == 525 and got[0]["n"] == 8 and round(got[0]["ratio"], 2) == 4.0
    assert hot(5.25, 260) == []                                                     # 2.6 times the usual: under 3
    assert len(hot(5.25, 260, multiple=2.5)) == 1                                   # ... but it is taking off at 2.5
    assert hot(5.25, 400, n_old=4) == []                                            # four other posts: no usual to go by
    assert len(hot(5.25, 400, n_old=4, min_usual=4)) == 1
    assert hot(0.75, 4000, first_h=0.5) == []                                       # under an hour old
    assert hot(80.25, 400) == []                                                    # over three days old
    assert hot(5.25, 15, multiple=0.1) == []                                        # under 100 views is not a take-off
    assert hot(5.25, 400, now=NOW + 4 * HOUR) == []                                 # the newest reading is 4 hours old
    assert pi.taking_off(posts, samples, NOW) == [] and pi.taking_off([], [], NOW) == []


def test_takeoff_is_told_once_per_post():
    posts, samples = account()
    new = post(99, 5.25)
    samples += readings(new, lambda h: 400 * h)
    assert [t["post_id"] for t in pi.taking_off(posts + [new], samples, NOW)] == ["p99"]
    assert pi.taking_off(posts + [new], samples, NOW, already={"p99"}) == []


class Seen:
    """Stands in for the notifier: remembers what would have been shown."""

    def __init__(self):
        self.kinds = []

    def __call__(self, kind, title, body, **_k):
        self.kinds.append((kind, title, body))
        return "toast"


def test_the_posts_check_raises_one_alert_through_the_usual_path(tmp_path, monkeypatch):
    from tests.test_engine_fixes import make_engine
    eng, s, db, dp, (aid,) = make_engine(tmp_path, monkeypatch)
    seen = Seen()
    monkeypatch.setattr(eng.notifier, "notify", seen)
    s.set("posts.auto_download", False)
    now = time.time()
    posts, samples = account(now=now)
    new = post(99, 5.25, now=now)
    for p in posts + [new]:
        db.add_post(aid, p, False)
    for x in samples:
        db.add_post_sample(aid, x["post_id"], x["ts"], x["views"], x["likes"])
    db.update_account(aid, posts_baselined=1)
    listed = [dict(new, views=2100, likes=210), dict(post(7, 100, kind="story", now=now), id="s1", views=99999)]

    class Client:
        async def list_posts(self, _handle, _limit):
            return listed

    monkeypatch.setattr(eng, "client", lambda acc=None: Client())
    acc = db.account(aid)
    asyncio.run(eng.check_posts(acc))                                               # notes 2,100 views at 5.25 hours: 4 times the usual
    ev = db.events(["post_takeoff"])
    assert len(ev) == 1 and json.loads(ev[0]["data"])["post_id"] == "p99" and ev[0]["notified"] == "toast"
    assert "2,100 views 5 hours after posting, 4.0 times the usual 525" in ev[0]["body"] and ev[0]["url"] == new["url"]
    assert [k for k, _t, _b in seen.kinds] == ["post_takeoff"]                      # the same notifier a new post or a live goes through
    asyncio.run(eng.check_posts(acc))
    db.add_post_sample(aid, "p99", now + 60, 2600, 260)                             # still far above an hour later
    assert hostjobs.post_takeoff(eng, acc, listed, now + 60) == 0
    assert len(db.events(["post_takeoff"])) == 1 and len(seen.kinds) == 1           # once per post
    # switched off for the account: nothing is read and nothing is said
    db.x("DELETE FROM events")
    db.update_account(aid, overrides={"posts.track_performance": False})
    assert hostjobs.post_takeoff(eng, db.account(aid), listed, now + 60) == 0 and db.events(["post_takeoff"]) == []
    # an account's own multiple
    db.update_account(aid, overrides={"analytics.takeoff_multiple": 6.0})
    assert hostjobs.post_takeoff(eng, db.account(aid), listed, now + 60) == 0
    db.update_account(aid, overrides={"analytics.takeoff_multiple": 4.5})
    assert hostjobs.post_takeoff(eng, db.account(aid), listed, now + 60) == 1
    # no listed post young enough: the database is not asked at all
    monkeypatch.setattr(db, "q", lambda *a, **k: (_ for _ in ()).throw(AssertionError("read")))
    assert hostjobs.post_takeoff(eng, db.account(aid), [post(1, 200, now=now)], now) == 0


# -- best time to post ------------------------------------------------------------------------------------
def local(day, hour):
    """A time in November 2026 on this computer's clock; the 2nd is a Monday."""
    return time.mktime((2026, 11, day, hour, 10, 0, 0, 0, -1))


def test_best_time_needs_enough_posts_in_two_slots_and_uses_local_time():
    now = local(30, 12)
    plan = [(2, 9, 100), (9, 9, 300), (16, 9, 200),          # three Mondays at 09:00: middle 200
            (3, 19, 900), (10, 19, 700), (17, 19, 800),      # three Tuesdays at 19:00: middle 800
            (4, 19, 5000), (11, 9, 6000)]                    # two Wednesdays: too few to be named, however high
    posts = [{"id": f"t{i}", "created_ts": local(d, h), "title": f"T{i} #demo", "url": "", "kind": "video"} for i, (d, h, _v) in enumerate(plan)]
    samples = [s for p, (_d, _h, v) in zip(posts, plan) for s in readings(p, lambda x, v=v: v * min(x, 24) / 24, first_h=1.0, until_h=30, now=now)]
    v = pi.best_time(posts, samples, now, min_slot=3)
    days = {r[0]: r for r in v.tables[0].rows}
    assert days["Monday"][1:3] == [3, "200"] and days["Tuesday"][1:3] == [3, "800"] and days["Wednesday"][5] == "no, only 2"
    assert any("Best day so far: Tuesday, with a middle of 800 views at 24 hours from 3 posts." == a for a in v.answer)   # Monday is far behind
    near = pi.best_time(posts, [dict(x, views=int(x["views"] * 4.25)) if x["post_id"] in ("t0", "t1", "t2") else x for x in samples], now, min_slot=3)
    assert any(a.endswith("Tuesday is close behind (800), so the difference may be chance.") and "Best day so far: Monday" in a for a in near.answer)
    hours = {r[0]: r for r in v.tables[1].rows}
    assert hours["09:00"][1] == 4 and hours["19:00"][1] == 4
    assert any("Best hour so far: posts made from 19:00 to 19:59" in a for a in v.answer)   # middle of 700, 800, 900, 5,000 against 100, 200, 300, 6,000
    assert dict(v.chart.points) == {"Mon": 200, "Tue": 800, "Wed": 0, "Thu": 0, "Fri": 0, "Sat": 0, "Sun": 0}
    strict = pi.best_time(posts, samples, now, min_slot=4)                          # no day has four posts
    assert strict.chart is None and any("Not enough posts yet to name a best day" in a for a in strict.answer)
    assert any("Best hour so far" in a for a in strict.answer) and strict.tiles[1].value == "–"
    one = pi.best_time(posts[:3], samples, now, min_slot=3)                         # one day with enough is not a comparison
    assert any("Not enough posts yet to name a best day" in a for a in one.answer)
    none = pi.best_time(posts, [], now)
    assert none.empty and "nothing to compare yet" in none.answer[0] and "Not enough posts yet" in none.answer[1]


def test_the_stated_number_of_other_posts_is_the_number_used_everywhere():
    """The setting, the help and the note under the table all say "N other posts". The verdict on a post, the
    "Enough to go on?" column and the taking-off check must all turn at exactly that number."""
    def board(n_posts, min_usual):
        posts, samples = account(n_posts)
        v = pi.scoreboard(posts, samples, NOW, min_usual=min_usual)
        day = next(r for r in v.tables[0].rows if r[0] == "After 24 hours")
        verdicts = [r[6] for r in v.tables[1].rows]
        return day[2], day[3], verdicts
    n, enough, verdicts = board(6, 5)                                               # six posts: each has exactly five others
    assert n == 6 and enough == "yes" and all(x == "2,400 (usual)" for x in verdicts)
    n, enough, verdicts = board(5, 5)                                               # five posts: each has four others
    assert n == 5 and enough.startswith("no") and "5 others" in enough and all(x == "2,400" for x in verdicts)
    # at the most a usual is made of (20): 21 posts give each of them 20 others, and the column must say so too
    n, enough, verdicts = board(21, pi.RECENT)
    assert n == pi.RECENT and enough == "yes" and all(x.endswith("(usual)") for x in verdicts if x != "–") and "2,400 (usual)" in verdicts
    n, enough, verdicts = board(20, pi.RECENT)
    assert enough.startswith("no") and all("(" not in x for x in verdicts)


# -- the views ------------------------------------------------------------------------------------------
def test_scoreboard_says_what_the_numbers_are_and_marks_each_age():
    posts, samples = account()
    star, tiny, story = post(20, 60), post(21, 3), post(22, 60, kind="story")
    samples += readings(star, steady(300, 1000)) + readings(tiny, lambda h: 20 * h) + readings(story, steady(999))
    tiny["views"], tiny["likes"] = 7, 1
    v = pi.scoreboard(posts + [star, tiny, story], samples, NOW, min_usual=5, sample_s=1800, sample_days=10)
    assert v.key == "postscore" and len(v.tables[1].rows) == 10                     # the story is not a post
    rows = {r[1]: r for r in v.tables[1].rows}
    assert rows["Post 20 #demo"][5:9] == ["300 (above)", "7,200 (above)", "–", "still growing"]
    assert rows["Post 0 #demo"][5:8] == ["100 (usual)", "2,400 (usual)", "–"]
    assert rows["Post 7 #demo"][7] == "3,000"                                       # only four other posts have reached 7 days: a number, no verdict
    assert rows["Post 21 #demo"][2:9] == ["45", "4", "–", "20 (below)", "–", "–", "too new to say"]   # under 100 views: no like rate
    assert rows["Post 0 #demo"][4] == "10.0%"
    assert any("public view and like counts as TikTok shows them, noted about every 30 minutes for a post's first 10 days" in a for a in v.answer)
    assert any("Furthest above: \"Post 20 #demo\"" in a and "3.0 times your usual" in a for a in v.answer)
    assert v.chart.kind == "bars" and len(v.chart.points) == 9 and v.chart.points[-1][1] == 7200
    week = pi.scoreboard(posts + [star], samples, NOW, start=NOW - 4 * DAY)         # the period on the bar: the usual still uses every post
    assert [r[1] for r in week.tables[1].rows] == ["Post 20 #demo"] and week.tables[1].rows[0][6] == "7,200 (above)"
    few = pi.scoreboard(posts[:3], samples, NOW)
    assert any("Not enough posts yet" in a for a in few.answer) and few.tables[1].rows[0][6] == "2,400"   # a number, but no verdict
    empty = pi.scoreboard([], [], NOW)
    assert empty.empty and empty.answer == ["No posts are saved for this account yet."]
    assert pi.scoreboard(posts, samples, NOW, start=NOW - HOUR).answer == ["No post was published in this period."]


def test_growth_view_draws_a_curve_per_post_true_to_time():
    posts, samples = account()
    new = post(99, 5.25)
    samples += readings(new, lambda h: 400 * h)
    v = pi.growth(posts + [new], samples, NOW)
    assert v.key == "postgrowth" and v.tiles[0].value == "0" and v.tiles[1].value == "8" and v.tiles[2].value == "1"
    assert v.tables[0].rows[0][3:5] == ["too new to say", "4.0 times, taking off"] and v.tables[0].rows[1][3:6] == ["finished", "–", "28 hours"]
    slow = pi.growth(posts + [new], samples, NOW, multiple=5.0)                     # the same post under a stricter multiple
    assert slow.tables[0].rows[0][4] == "4.0 times" and not any("Taking off" in a for a in slow.answer)
    assert any(a.startswith("Taking off now: \"Post 99 #demo\" has 2,100 views 5 hours after posting") for a in v.answer)
    assert "Post 99" in v.chart.label and len(v.more) == 5                          # the one taking off first, then the newest
    pts = v.more[0].points
    steps = {round(b[0] - a[0], 3) for a, b in zip(pts, pts[1:])}
    assert len(pts) == 96 and len(steps) == 1                                       # even steps in time, whatever the readings were
    assert pts[0] == (posts[0]["created_ts"], 0) and pts[-1][1] == 3000             # from the moment of posting
    gap = dict(post(5, 100), id="g")
    c = pi.curves([gap], [{"post_id": "g", "ts": gap["created_ts"] + h * HOUR, "views": v_, "likes": 0} for h, v_ in ((10, 100), (11, 200), (71, 800))])[0]
    r = pi.resample(c, 7)
    assert r[0] == (gap["created_ts"] + 10 * HOUR, 100) and r[-1][1] == 800 and r[3][1] == 495   # a straight line across the gap; not from 0
    assert pi.growth([], [], NOW).empty


def test_the_phone_and_the_desktop_build_the_same_views(tmp_path):
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    aid, bare = db.add_account("nova.demo"), db.add_account("orion.demo")
    now = time.time()
    posts, samples = account(now=now)
    new = post(99, 5.25, now=now)
    for p in posts + [new, post(60, 30, kind="story", now=now)]:
        db.add_post(aid, p, False)
    for x in samples + readings(new, lambda h: 400 * h, now=now):
        db.add_post_sample(aid, x["post_id"], x["ts"], x["views"], x["likes"])
    api = companion.Api(db, s, dp, None)
    tabs = dict(companion.INSIGHTS)
    assert (tabs["postscore"], tabs["postgrowth"], tabs["posttimes"]) == ("Posts", "Post growth", "Best time to post")
    for tab in pi.VIEWS:
        r = api.insight(tab, aid, "all")
        json.dumps(r)                                                               # what goes to the phone
        assert r["view"]["key"] == tab and r["empty"] == "" and r["lives"] is None and r["view"]["tables"][0]["rows"]
        none = api.insight(tab, bare, "all")
        assert none["view"]["answer"] and none["empty"] == "No posts to show for this period yet."
    g = api.insight("postgrowth", aid, "all")["view"]
    assert g["chart"]["kind"] == "line" and len(g["more"]) == 5 and len(g["more"][0]["points"]) == 96
    assert len(api.insight("postscore", aid, "all")["view"]["tables"][1]["rows"]) == 9          # the story is left out
    assert len(api.insight("postscore", aid, "7")["view"]["tables"][1]["rows"]) == 3            # the period is obeyed
    assert api.insight("overview", aid, "all")["view"]["more"] == []                # the other views are as they were
    # the desktop page builds them with the same call
    v = pi.build("postscore", db.posts(aid, limit=5000), db.post_samples(aid), now, 0.0, now, s.get)
    assert companion.view_json(v)["tables"] == api.insight("postscore", aid, "all")["view"]["tables"]
    js = (companion.WEB / "app.js").read_text(encoding="utf-8")
    assert "v.more" in js and "post_takeoff" in js


def test_one_pass_is_enough_for_a_long_history():
    posts = [post(i, 6 + i * 12) for i in range(400)]
    samples = [s for p in posts for s in readings(p, steady(), until_h=14 * 24)]
    assert len(samples) > 90_000
    t0 = time.perf_counter()
    v = pi.scoreboard(posts, samples, NOW)
    pi.taking_off(posts, samples, NOW)
    assert len(v.tables[1].rows) == 400 and time.perf_counter() - t0 < 5.0           # about a third of a second on an ordinary PC


def test_the_new_settings_and_the_alert_are_explained():
    for key, default in (("analytics.takeoff_multiple", 3.0), ("analytics.post_usual_min", 5), ("analytics.post_slot_min", 3)):
        assert FIELDS[key].default == default and 0 < len(HELP[key]) <= 140
    assert FIELDS["analytics.takeoff_multiple"].per_account
    assert "post_takeoff" in dict(EVENT_KINDS) and 0 < len(EVENT_HELP["post_takeoff"]) <= 140
    assert FIELDS["notify.ev.post_takeoff.toast"].per_account and FIELDS["notify.ev.post_takeoff.ntfy"].per_account   # on or off per account
    from tthostkit.notifier import TAGS
    from tthostkit.ui.rows import EVENT_STYLE
    assert EVENT_STYLE["post_takeoff"][2] == "posts" and "post_takeoff" in TAGS
