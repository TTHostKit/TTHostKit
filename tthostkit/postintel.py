"""Post analytics: how each post did against the account's usual, how it grew, whether one is
taking off, and when posts do best. No Qt here, and nothing is fetched: every number comes from what
the posts check already saved (the posts table and its view and like readings).

The readings are the public view and like counts as TikTok shows them, noted about once an hour while
a post is recent. They are irregular, so a number "after 24 hours" is worked out between the readings on
either side, and it is unknown (None, shown as –) when no reading is near enough. Nothing is guessed.

Definitions, in one place:
  usual        the middle (median) value, at the same age, of the account's 20 most recent other posts
               that have a value at that age. Nothing is called above or below with fewer than `min_usual`.
  tolerance    a value at age T needs a reading no more than max(1 hour, T / 8) before T and one no more
               than that after it. The moment of posting counts as a reading of 0 views.
  above/below  at least 1.25 times the usual / at most 0.8 times it.
  finished     in the latest 24 hours of readings the post gained under 2% of its views; else still growing.
               With under 24 hours of readings it is too new to say.
  flattened    the age at which it reached 95% of the views it has now (finished posts only).
  taking off   between 1 hour and 3 days old, read in the last 3 hours, at least 100 views, and at least
               `multiple` times the usual at exactly that age.
  best time    the day of the week or hour of posting (this computer's time) with the highest middle views
               at 24 hours, among slots with at least `min_slot` posts, and only when two slots have that many.
"""
from __future__ import annotations

import statistics
import time
from bisect import bisect_left, bisect_right

from .drill import Section
from . import i18n
from .views import Chart, Tile, View
from .i18n import N_, ntr, tr

HOUR = 3600.0
DAY = 86400.0
AGES = [(HOUR, "1 hour"), (DAY, "24 hours"), (7 * DAY, "7 days")]
RECENT = 20                 # the usual is the middle of this many of the most recent other posts
ABOVE, BELOW = 1.25, 0.8    # this many times the usual is called above / below
LIKE_FLOOR = 100            # a like rate is shown only from this many views
FLAT_PCT = 2.0              # finished: under this share of its views gained in the latest 24 hours of readings
FLAT_AT = 0.95              # flattened: when it reached this share of the views it has now
TAKEOFF_AGES = (HOUR, 3 * DAY)
TAKEOFF_MIN_VIEWS = 100
FRESH = 3 * HOUR            # a reading this recent says how the post is doing now
CLOSE = 0.9                 # a second-best slot within this share of the best is said to be close behind
_AFTER = {HOUR: N_("After 1 hour"), DAY: N_("After 24 hours"), 7 * DAY: N_("After 7 days")}   # the ages, as a row's name


# -- the maths ----------------------------------------------------------------------------------
def tolerance(age_s: float) -> float:
    """How far from an age a reading may be and still count for it."""
    return max(HOUR, age_s / 8.0)


def value_at(ages: list[float], values: list, age_s: float, tol: float | None = None) -> int | None:
    """The value at `age_s` after posting, in a straight line between the readings on either side.
    None when there is no reading at or after that age, or either neighbour is further than the tolerance.
    `ages` is ascending; the moment of posting is a reading of 0."""
    tol = tolerance(age_s) if tol is None else tol
    i = bisect_left(ages, age_s)
    if i >= len(ages):
        return None
    if ages[i] == age_s:
        return int(values[i])
    a0, v0 = (ages[i - 1], values[i - 1]) if i else (0.0, 0)
    a1, v1 = ages[i], values[i]
    if age_s - a0 > tol or a1 - age_s > tol:
        return None
    return int(round(v0 + (v1 - v0) * (age_s - a0) / (a1 - a0)))


def curves(posts: list, samples: list) -> list[dict]:
    """One curve per post, newest post first: {id, post, created, ages, views, likes} with the readings as
    seconds since posting. Stories and posts with no known posting time are left out; so is a reading with no
    view count or from before the post existed. One pass over the readings."""
    by: dict[str, dict] = {}
    for p in posts:
        p = dict(p)
        if p.get("kind") == "story" or not p.get("created_ts"):
            continue
        by[str(p["id"])] = {"id": str(p["id"]), "post": p, "created": float(p["created_ts"]), "ages": [], "views": [], "likes": [], "comments": [], "shares": [], "_sorted": True}
    for s in samples:
        c = by.get(str(s["post_id"]))
        if c is None or s["views"] is None or s["ts"] is None:
            continue
        age = float(s["ts"]) - c["created"]
        if age < 0:
            continue
        if c["ages"] and age < c["ages"][-1]:
            c["_sorted"] = False
        c["ages"].append(age)
        c["views"].append(int(s["views"]))
        c["likes"].append(None if s["likes"] is None else int(s["likes"]))
        for k in ("comments", "shares"):    # noted since database version 4; older readings have none
            x = s.get(k) if hasattr(s, "get") else (s[k] if k in s.keys() else None)
            c[k].append(None if x is None else int(x))
    out = sorted(by.values(), key=lambda c: -c["created"])
    for c in out:
        if not c.pop("_sorted"):
            order = sorted(range(len(c["ages"])), key=c["ages"].__getitem__)
            for k in ("ages", "views", "likes", "comments", "shares"):
                c[k] = [c[k][i] for i in order]
    return out


def usual(known: list[tuple[float, str, int]], post_id: str, recent: int = RECENT) -> tuple[float | None, int]:
    """(the usual, how many posts it is the middle of) for one post. `known` is (posted, id, value) of every post
    with a value at that age, newest first; the post itself is left out of its own usual."""
    others = [v for _t, pid, v in known[:recent + 1] if pid != post_id][:recent]
    return (statistics.median(others) if others else None), len(others)


def mark(value: int | None, usual_value: float | None, n: int, min_usual: int) -> str:
    """'above', 'below' or 'usual'; '' when there is no value or too few posts to say."""
    if value is None or not usual_value or n < max(1, min_usual):
        return ""
    r = value / usual_value
    # i18n: above / below / usual: a post's views against the account's usual, shown in brackets after the number
    return N_("above") if r >= ABOVE else N_("below") if r <= BELOW else N_("usual")


def growth_state(c: dict, flat_pct: float = FLAT_PCT) -> dict:
    """{state, flat_age, gain_24, last_age}: 'still growing', 'finished', 'too new to say' or 'no readings'.
    gain_24 is the views gained per 24 hours over the latest day or more of readings; flat_age the age at which
    a finished post reached 95% of its views (None when that was before its first reading)."""
    ages, vs = c["ages"], c["views"]
    # the state is a key (it is compared and counted): tr(state) where it is shown
    out = {"state": N_("no readings"), "flat_age": None, "gain_24": None, "last_age": ages[-1] if ages else None}
    if not ages:
        return out
    j = bisect_right(ages, ages[-1] - DAY) - 1
    if j < 0 or vs[-1] <= 0:
        out["state"] = N_("too new to say")
        return out
    gain = (vs[-1] - vs[j]) / (ages[-1] - ages[j]) * DAY
    out["gain_24"] = int(round(gain))
    if gain >= vs[-1] * flat_pct / 100.0:
        out["state"] = N_("still growing")
        return out
    out["state"] = N_("finished")
    goal = vs[-1] * FLAT_AT
    i = next(k for k, v in enumerate(vs) if v >= goal)
    if i > 0 and vs[i] > vs[i - 1]:
        out["flat_age"] = ages[i - 1] + (ages[i] - ages[i - 1]) * (goal - vs[i - 1]) / (vs[i] - vs[i - 1])
    elif i == 0 and ages[0] <= HOUR:
        out["flat_age"] = ages[0]
    return out


def pace(c: dict, others: list[dict], now: float, min_usual: int = 5, recent: int = RECENT) -> dict | None:
    """How a recent post is doing right now against the usual at exactly its age: {post_id, age, views, usual, n, ratio}.
    None unless its newest reading is fresh, the post is between 1 hour and 3 days old, and at least `min_usual`
    of the account's other recent posts have a value at that age."""
    if not c["ages"]:
        return None
    age, v = c["ages"][-1], c["views"][-1]
    if not (TAKEOFF_AGES[0] <= age <= TAKEOFF_AGES[1]) or now - (c["created"] + age) > FRESH:
        return None
    known = []
    for o in others:                       # newest first, as curves() gives them
        if o["id"] == c["id"]:
            continue
        x = value_at(o["ages"], o["views"], age)
        if x is not None:
            known.append(x)
            if len(known) >= recent:
                break
    if len(known) < max(1, min_usual):
        return None
    u = statistics.median(known)
    if u <= 0:
        return None
    return {"post_id": c["id"], "age": age, "views": v, "usual": int(round(u)), "usual_exact": u, "n": len(known), "ratio": v / u}


def takeoff(c: dict, others: list[dict], now: float, multiple: float = 3.0, min_usual: int = 5, recent: int = RECENT) -> dict | None:
    """Is this post taking off? pace()'s row when the post has at least 100 views and at least `multiple` times the
    middle views that the account's other recent posts had at exactly that age. None otherwise."""
    p = pace(c, others, now, min_usual, recent)
    return p if p and p["views"] >= TAKEOFF_MIN_VIEWS and p["views"] >= p["usual_exact"] * multiple else None


def taking_off(posts: list, samples: list, now: float, multiple: float = 3.0, min_usual: int = 5, already: set | tuple = ()) -> list[dict]:
    """Every post that is taking off now and has not been told about before (`already`: their ids). Each row is
    takeoff()'s, with the post itself under 'post'."""
    cs = curves(posts, samples)
    out = []
    for c in cs:
        if now - c["created"] > TAKEOFF_AGES[1] + FRESH:
            break                          # newest first: the rest are older still
        if c["id"] in already:
            continue
        t = takeoff(c, cs, now, multiple, min_usual)
        if t:
            out.append(dict(t, post=c["post"]))
    return out


def analyse(posts: list, samples: list, min_usual: int = 5) -> list[dict]:
    """Every post with what the views need, newest first: the curve plus views, likes (the newest reading, or the
    counts when the post was first seen), like_rate, at {age: value or None}, usual {age: (usual, n)},
    mark {age: 'above' | 'below' | 'usual' | ''} and the growth state."""
    cs = curves(posts, samples)
    for c in cs:
        c["at"] = {a: value_at(c["ages"], c["views"], a) for a, _n in AGES}
    for a, _n in AGES:
        known = [(c["created"], c["id"], c["at"][a]) for c in cs if c["at"][a] is not None]   # newest first already
        for c in cs:
            u, n = usual(known, c["id"])
            c.setdefault("usual", {})[a] = (u, n)
            c.setdefault("mark", {})[a] = mark(c["at"][a], u, n, min_usual)
    for c in cs:
        p = c["post"]
        c["now_views"] = c["views"][-1] if c["views"] else p.get("views")
        c["now_likes"] = next((x for x in reversed(c["likes"]) if x is not None), None) if c["views"] else p.get("likes")
        for k in ("comments", "shares"):
            c["now_" + k] = next((x for x in reversed(c[k]) if x is not None), p.get(k)) if c["views"] else p.get(k)
        v, k = c["now_views"], c["now_likes"]
        c["like_rate"] = (k / v) if (v is not None and k is not None and v >= LIKE_FLOOR) else None
        # engagement: likes, comments and shares together, per view; needs all three
        parts = (k, c["now_comments"], c["now_shares"])
        c["engagement"] = (sum(parts) / v) if (v is not None and v >= LIKE_FLOOR and None not in parts) else None
        c.update(growth_state(c))
    return cs


def account_usual(rows: list[dict], age_s: float, recent: int = RECENT) -> tuple[float | None, int]:
    """The account's usual at one age: the middle of its most recent posts that have a value there."""
    vals = [c["at"][age_s] for c in rows if c["at"][age_s] is not None][:recent]
    return (statistics.median(vals) if vals else None), len(vals)


# -- words --------------------------------------------------------------------------------------
def _n(v) -> str:
    return "–" if v is None else i18n.fmt_int(int(round(v)))


def _age(seconds: float) -> str:
    s = max(0.0, float(seconds))
    if s < 90 * 60:
        return tr("{value} min", value=max(1, round(s / 60)))
    if s < 2 * DAY:
        return tr("{s} hours", s=i18n.fmt_num(s / HOUR, 0))
    return tr("{s} days", s=i18n.fmt_num(s / DAY, 1))


def _when(ts: float) -> str:
    return i18n.strftime("%a %d %b %H:%M", ts)


def _title(p: dict, width: int = 60) -> str:
    return " ".join(str(p.get("title") or tr("(no caption)")).split())[:width]


def _numbers(sample_s: float, sample_days: int) -> str:
    s, days = int(sample_s), int(sample_days)
    if s == 3600:
        return tr("The numbers are the public view and like counts as TikTok shows them, noted about every hour for a post's first {days} days.", days=days)
    if s % 3600 == 0 and s >= 7200:
        return tr("The numbers are the public view and like counts as TikTok shows them, noted about every {n} hours for a post's first {days} days.", n=s // 3600, days=days)
    return tr("The numbers are the public view and like counts as TikTok shows them, noted about every {n} minutes for a post's first {days} days.", n=max(1, s // 60), days=days)


def _in(rows: list[dict], start: float, end: float | None) -> list[dict]:
    return [c for c in rows if c["created"] >= start and (end is None or c["created"] < end)]


def _cell(c: dict, age_s: float) -> str:
    v = c["at"][age_s]
    m = c["mark"][age_s]
    return "–" if v is None else i18n.fmt_int(v) + (f" ({tr(m)})" if m else "")


# -- A. the scoreboard --------------------------------------------------------------------------
def scoreboard(posts: list, samples: list, now: float, start: float = 0.0, end: float | None = None, min_usual: int = 5,
               sample_s: float = 3600.0, sample_days: int = 14) -> View:
    """Every post of the period with its views, likes and like rate, and its views after 1 hour, 24 hours and
    7 days, each marked against the account's usual at that age."""
    v = View("postscore", tr("How did each post do against my usual?"))
    every = analyse(posts, samples, min_usual)
    rows = _in(every, start, end)
    if not rows:
        v.answer = [tr("No posts are saved for this account yet.") if not every else tr("No post was published in this period.")]
        return v
    # comments, shares and engagement come last, so every earlier column (and an exported list) keeps its place
    t = Section(tr("Every post"), [tr("Posted"), tr("Post"), tr("Views"), tr("Likes"), tr("Like rate"), tr("After 1 hour"), tr("After 24 hours"),
                                   tr("After 7 days"), tr("State"), tr("Comments"), tr("Shares"), tr("Engagement")])
    for c in rows:
        t.rows.append([_when(c["created"]), _title(c["post"]), _n(c["now_views"]), _n(c["now_likes"]),
                       "–" if c["like_rate"] is None else f"{c['like_rate'] * 100:.1f}%",
                       _cell(c, HOUR), _cell(c, DAY), _cell(c, 7 * DAY), tr(c["state"]),
                       _n(c["now_comments"]), _n(c["now_shares"]),
                       "–" if c["engagement"] is None else f"{c['engagement'] * 100:.1f}%"])

    u = Section(tr("Your usual"), [tr("Age of the post"), tr("Usual views"), tr("From posts"), tr("Enough to go on?")])
    for a, _name in AGES:
        med, n = account_usual(every, a)
        # the same count mark() goes by: the other posts with a value at this age, at most RECENT of them
        # (n itself stops at RECENT, so "n > min_usual" said "no" for ever once the setting was RECENT or more)
        others = min(sum(1 for c in every if c["at"][a] is not None) - 1, RECENT)
        u.rows.append([tr(_AFTER[a]), _n(med), n, tr("yes") if others >= max(1, min_usual) else tr("no, a post needs {min_usual} others", min_usual=min_usual)])
    med24, n24 = account_usual(every, DAY)
    judged = [c for c in rows if c["mark"][DAY]]
    above = [c for c in judged if c["mark"][DAY] == "above"]
    below = [c for c in judged if c["mark"][DAY] == "below"]
    rates = [c["like_rate"] for c in rows if c["like_rate"] is not None]
    coms = [c["now_comments"] for c in rows if c["now_comments"] is not None]
    shares = [c["now_shares"] for c in rows if c["now_shares"] is not None]
    engs = [c["engagement"] for c in rows if c["engagement"] is not None]
    known24 = [c for c in rows if c["at"][DAY] is not None]
    v.tiles = [Tile(tr("Posts"), i18n.fmt_int(len(rows)), tr("{count} with a reading at 24 hours", count=i18n.fmt_int(len(known24))), "film", "info"),
               Tile(tr("Usual at 24 hours"), _n(med24), tr("middle of {n24} posts", n24=n24) if n24 else tr("no readings yet"), "eye", "accent"),
               Tile(tr("Above usual"), i18n.fmt_int(len(above)) if judged else "–", tr("of {count} judged at 24 hours", count=len(judged)) if judged else tr("not enough posts yet"), "trending-up", "success"),
               Tile(tr("Like rate"), f"{statistics.median(rates) * 100:.1f}%" if rates else "–", tr("middle of these posts") if rates else tr("needs {like_floor} views", like_floor=LIKE_FLOOR), "heart", "live"),
               Tile(tr("Comments"), _n(sum(coms)) if coms else "–", tr("on {count} posts", count=len(coms)) if coms else tr("not noted yet"), "message", "info"),
               Tile(tr("Shares"), _n(sum(shares)) if shares else "–", tr("on {count} posts", count=len(shares)) if shares else tr("not noted yet"), "send", "accent"),
               Tile(tr("Engagement"), f"{statistics.median(engs) * 100:.1f}%" if engs else "–", tr("likes, comments and shares per view, middle") if engs else tr("needs {like_floor} views", like_floor=LIKE_FLOOR), "activity", "success")]
    v.answer = [ntr("{n} post in this period; {known} have a reading near enough to 24 hours after posting.",
                    "{n} posts in this period; {known} have a reading near enough to 24 hours after posting.", len(rows), known=len(known24))]
    if judged:
        v.answer.append(tr("At 24 hours, {count} ran above your usual, {count2} below, and {count3} about usual. Your usual then is about {med24} views.", count=len(above), count2=len(below), count3=len(judged) - len(above) - len(below), med24=_n(med24)))
        best = max(judged, key=lambda c: c["at"][DAY] / c["usual"][DAY][0])
        if best["mark"][DAY] == "above":
            v.answer.append(tr("Furthest above: \"{title}\" ({when}), {at} views at 24 hours, {at2} times your usual.", title=_title(best['post'], 50), when=_when(best['created']), at=i18n.fmt_int(best['at'][DAY]), at2=i18n.fmt_num(best['at'][DAY] / best['usual'][DAY][0], 1)))
    else:
        v.answer.append(tr("Not enough posts yet to call anything above or below your usual: a post is compared with at least {min_usual} others that have a reading at the same age.", min_usual=min_usual))
    v.answer.append(_numbers(sample_s, sample_days))
    v.answer.append(tr("Comments and shares are noted with the views from this version on; a post read only before that shows – for them. Engagement is likes, comments and shares added together, divided by views."))
    bars = [(i18n.strftime("%d %b", c["created"]), c["at"][DAY]) for c in reversed(known24[:14])]
    if len(bars) > 1:
        v.chart = Chart("bars", bars, tr("Views 24 hours after posting, post by post"))
    v.tables = [u, t]
    v.note = (tr("'Usual' is the middle value, at the same age, of the account's {recent} most recent other posts. Above is at least {above:g} times it, below at most {below:g} times. A value at an age is worked out between the readings on either side and is shown as – when none is near enough (within an hour for 1 hour, 3 hours for 24 hours, 21 hours for 7 days), as for a post first seen late or while the app was closed. Like rate is likes divided by views, from {like_floor} views. Stories are not counted. 'Views' for a post with no reading is the count when it was first seen.", recent=RECENT, above=ABOVE, below=BELOW, like_floor=LIKE_FLOOR))
    return v


# -- B. growth ----------------------------------------------------------------------------------
def resample(c: dict, n: int = 96) -> list[tuple[float, int]]:
    """A post's readings as (time, views) at even steps, so a chart that spaces its points evenly is true to time.
    It starts at the moment of posting when the first reading came within the hour, else at the first reading."""
    ages, vs = list(c["ages"]), list(c["views"])
    if not ages:
        return []
    if 0 < ages[0] <= HOUR:
        ages, vs = [0.0] + ages, [0] + vs
    if len(ages) < 2 or ages[-1] <= ages[0]:
        return [(c["created"] + ages[-1], vs[-1])]
    out, i = [], 0
    for k in range(n):
        a = ages[0] + (ages[-1] - ages[0]) * k / (n - 1)
        while i + 1 < len(ages) - 1 and ages[i + 1] <= a:
            i += 1
        a0, a1 = ages[i], ages[i + 1]
        x = vs[i] if a1 <= a0 else vs[i] + (vs[i + 1] - vs[i]) * min(1.0, max(0.0, (a - a0) / (a1 - a0)))
        out.append((c["created"] + a, int(round(x))))
    return out


def growth(posts: list, samples: list, now: float, start: float = 0.0, end: float | None = None, multiple: float = 3.0,
           min_usual: int = 5, sample_s: float = 3600.0, sample_days: int = 14, charts: int = 6) -> View:
    """Each post's views over time since posting, whether it is still growing or finished, and when it flattened."""
    v = View("postgrowth", tr("Is each post still growing, or finished?"))
    every = analyse(posts, samples, min_usual)
    rows = _in(every, start, end)
    if not rows:
        v.answer = [tr("No posts are saved for this account yet.") if not every else tr("No post was published in this period.")]
        return v
    paces = {c["id"]: p for c in rows if (p := pace(c, every, now, min_usual))}
    hot = {k: p for k, p in paces.items() if p["views"] >= TAKEOFF_MIN_VIEWS and p["views"] >= p["usual_exact"] * multiple}
    t = Section(tr("Every post"), [tr("Posted"), tr("Post"), tr("Views"), tr("State"), tr("Against usual now"), tr("Reached 95% after"), tr("Gained in the last day"),
                               tr("Views an hour now"), tr("Last reading"), tr("Readings")])
    for c in rows:
        n = len(c["ages"])
        fresh = n >= 2 and now - (c["created"] + c["ages"][-1]) <= FRESH and c["ages"][-1] > c["ages"][-2]
        rate = (c["views"][-1] - c["views"][-2]) / ((c["ages"][-1] - c["ages"][-2]) / HOUR) if fresh else None
        ratio = i18n.fmt_num(paces[c["id"]]["ratio"], 1) if c["id"] in paces else ""
        against = (tr("{ratio} times, taking off", ratio=ratio) if c["id"] in hot else tr("{ratio} times", ratio=ratio)) if c["id"] in paces else "–"
        t.rows.append([_when(c["created"]), _title(c["post"]), _n(c["now_views"]), tr(c["state"]), against,
                       _age(c["flat_age"]) if c["flat_age"] is not None else "–", _n(c["gain_24"]), _n(rate),
                       tr("{age} ago", age=_age(now - c['created'] - c['last_age'])) if n else "–", n])  # i18n: {age} is "5 min", "3 hours", "2.5 days"
    count = {s: sum(1 for c in rows if c["state"] == s) for s in ("still growing", "finished", "too new to say", "no readings")}
    flats = [c["flat_age"] for c in rows if c["flat_age"] is not None]
    v.tiles = [Tile(tr("Still growing"), i18n.fmt_int(count['still growing']), tr("gaining 2% or more a day"), "trending-up", "success"),
               Tile(tr("Finished"), i18n.fmt_int(count['finished']), tr("under 2% in the latest day"), "check", "info"),
               Tile(tr("Too new to say"), i18n.fmt_int(count['too new to say']), tr("under 24 hours of readings"), "clock", "accent"),
               Tile(tr("Time to flatten"), _age(statistics.median(flats)) if flats else "–", tr("middle of {count} finished posts", count=len(flats)) if flats else tr("no finished post yet"), "clock", "warning")]
    said = {"growing": count["still growing"], "finished": count["finished"], "new": count["too new to say"]}
    if count["no readings"]:
        v.answer = [ntr("Of {n} post: {growing} still growing, {finished} finished, {new} too new to say, {none} with no readings.",
                        "Of {n} posts: {growing} still growing, {finished} finished, {new} too new to say, {none} with no readings.",
                        len(rows), none=count["no readings"], **said)]
    else:
        v.answer = [ntr("Of {n} post: {growing} still growing, {finished} finished, {new} too new to say.",
                        "Of {n} posts: {growing} still growing, {finished} finished, {new} too new to say.", len(rows), **said)]
    if flats:
        v.answer.append(tr("A finished post reached 95% of its views after about {age} (the middle of {count}).", age=_age(statistics.median(flats)), count=len(flats)))
    for c in rows:
        if c["id"] in hot:
            h = hot[c["id"]]
            v.answer.append(tr("Taking off now: \"{title}\" has {views} views {age} after posting, {ratio} times your usual {usual} at that age.", title=_title(c['post'], 50), views=i18n.fmt_int(h['views']), age=_age(h['age']), ratio=i18n.fmt_num(h['ratio'], 1), usual=i18n.fmt_int(h['usual'])))
    v.answer.append(_numbers(sample_s, sample_days))
    drawn = sorted((c for c in rows if len(c["ages"]) >= 3), key=lambda c: (c["id"] not in hot, -c["created"]))[:max(1, charts)]
    made = [Chart("line", resample(c), tr("Views since posting: {title} ({strftime}, {state})", title=_title(c['post'], 44), strftime=i18n.strftime('%d %b', c['created']), state=tr(c['state'])))
            for c in drawn]
    if made:
        v.chart, v.more = made[0], made[1:]
    v.tables = [t]
    v.note = (tr("A post is finished when the latest 24 hours of its readings added under {flat_pct:g}% to its views, and still growing otherwise; with under 24 hours of readings it is too new to say. The state is as of the last reading, which stops when a post is older than the days it is tracked for. 'Reached 95% after' is how long a finished post took to get to 95% of the views it has now. 'Against usual now' compares a post up to 3 days old, read in the last 3 hours, with your usual at exactly its age; {multiple:g} times or more is taking off.", flat_pct=FLAT_PCT, multiple=multiple))
    return v


# -- D. best time to post ---------------------------------------------------------------------------
def best_time(posts: list, samples: list, now: float, start: float = 0.0, end: float | None = None, min_slot: int = 3,
              sample_s: float = 3600.0, sample_days: int = 14) -> View:
    """Day of the week and hour of posting (this computer's time) against views at 24 hours."""
    v = View("posttimes", tr("When do my posts do best?"))
    every = analyse(posts, samples)
    rows = _in(every, start, end)
    used = [c for c in rows if c["at"][DAY] is not None]
    if not used:
        v.answer = [tr("No posts are saved for this account yet.") if not every else
                    tr("No post in this period has a reading near enough to 24 hours after posting, so there is nothing to compare yet."),
                    tr("Not enough posts yet: a day or an hour needs at least {min_slot}.", min_slot=min_slot)]
        return v
    by_day: dict[int, list[int]] = {}
    by_hour: dict[int, list[int]] = {}
    for c in used:
        lt = time.localtime(c["created"])
        by_day.setdefault(lt.tm_wday, []).append(c["at"][DAY])
        by_hour.setdefault(lt.tm_hour, []).append(c["at"][DAY])

    def table(title: str, head: str, slots: dict[int, list[int]], name) -> tuple[Section, tuple | None]:
        sec = Section(title, [head, tr("Posts"), tr("Middle views at 24 hours"), tr("Lowest"), tr("Highest"), tr("Enough to go on?")])
        ok = []
        for k in sorted(slots):
            vals = slots[k]
            med = statistics.median(vals)
            enough = len(vals) >= min_slot
            sec.rows.append([name(k), len(vals), _n(med), _n(min(vals)), _n(max(vals)), tr("yes") if enough else tr("no, only {count}", count=len(vals))])
            if enough:
                ok.append((med, k, len(vals)))
        ok.sort(reverse=True)
        return sec, ((ok[0], ok[1]) if len(ok) >= 2 else None)

    weekdays, weekdays_short = i18n.weekday_names(), i18n.weekday_names(True)
    days, day_pair = table(tr("By day of the week"), tr("Day"), by_day, lambda k: weekdays[k])
    hours, hour_pair = table(tr("By hour of posting"), tr("Hour"), by_hour, lambda k: f"{k:02d}:00")
    best_day, best_hour = (day_pair[0] if day_pair else None), (hour_pair[0] if hour_pair else None)
    v.tiles = [Tile(tr("Posts counted"), i18n.fmt_int(len(used)), tr("of {count} in this period", count=i18n.fmt_int(len(rows))), "film", "info"),
               Tile(tr("Best day"), weekdays[best_day[1]] if best_day else "–", tr("middle {best_day0} views", best_day0=_n(best_day[0])) if best_day else tr("needs {min_slot} posts in two or more days", min_slot=min_slot), "star", "success"),
               Tile(tr("Best hour"), f"{best_hour[1]:02d}:00" if best_hour else "–", tr("middle {best_hour0} views", best_hour0=_n(best_hour[0])) if best_hour else tr("needs {min_slot} posts in two or more hours", min_slot=min_slot), "clock", "accent")]
    v.answer = [tr("{count} of {count2} posts in this period have a reading near enough to 24 hours after posting; the others are left out.", count=len(used), count2=len(rows))]
    for what, pair, name, short in (("day", day_pair, lambda k: weekdays[k], lambda k: weekdays[k]),
                                    ("hour", hour_pair, lambda k: tr("posts made from {k:02d}:00 to {k:02d}:59", k=k), lambda k: f"{k:02d}:00")):
        if pair:
            best, second = pair
            # i18n: {name} is a day of the week
            said = (tr("Best day so far: {name}, with a middle of {best0} views at 24 hours from {best2} posts.", name=name(best[1]), best0=_n(best[0]), best2=best[2])
                    if what == "day" else
                    # i18n: {name} is "posts made from 18:00 to 18:59"
                    tr("Best hour so far: {name}, with a middle of {best0} views at 24 hours from {best2} posts.", name=name(best[1]), best0=_n(best[0]), best2=best[2]))
            if second[0] >= best[0] * CLOSE:   # a second whole sentence after the first
                said += " " + tr("{name} is close behind ({views}), so the difference may be chance.", name=short(second[1]), views=_n(second[0]))
            v.answer.append(said)
        elif what == "day":
            v.answer.append(tr("Not enough posts yet to name a best day: at least two days need {min_slot} posts each.", min_slot=min_slot))
        else:
            v.answer.append(tr("Not enough posts yet to name a best hour: at least two hours need {min_slot} posts each.", min_slot=min_slot))
    v.answer.append(_numbers(sample_s, sample_days))
    if best_day:
        v.chart = Chart("bars", [(weekdays_short[k], statistics.median(by_day[k]) if len(by_day.get(k, [])) >= min_slot else 0) for k in range(7)],
                        tr("Middle views at 24 hours by day of posting (a day with under {min_slot} posts is left at 0)", min_slot=min_slot))
    v.tables = [days, hours]
    v.note = (tr("Day and hour are this computer's time. The middle value is used so that one runaway post does not decide a slot. A pattern in {count} posts shows when your posts have done well, not that the time caused it.", count=len(used)))
    return v


VIEWS = {"postscore": scoreboard, "postgrowth": growth, "posttimes": best_time}


def build(key: str, posts: list, samples: list, now: float, start: float, end: float | None, get) -> View:
    """One of the three views, with its settings read through `get` (a function: setting key -> value).
    The one place the desktop page and the phone both build them from."""
    every, days = float(get("posts.sample_interval") or 3600), int(get("posts.sample_days") or 14)
    min_usual = int(get("analytics.post_usual_min") or 5)
    if key == "posttimes":
        return best_time(posts, samples, now, start, end, int(get("analytics.post_slot_min") or 3), every, days)
    if key == "postgrowth":
        return growth(posts, samples, now, start, end, float(get("analytics.takeoff_multiple") or 3.0), min_usual, every, days)
    return scoreboard(posts, samples, now, start, end, min_usual, every, days)
