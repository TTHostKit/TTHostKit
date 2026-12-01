"""Analytics views. No Qt here.

Every view has the same shape, so the screen draws them all the same way and a reader always
knows where to look: a question as the title, the answer in plain sentences, a few headline
numbers, one chart, then the tables behind it. Each function takes the lives in scope (broadcast
dicts with start, end, events and "a", the per-live analysis) and returns a View.

Numbers cover what the app saw while it was connected; nothing here guesses beyond that."""
from __future__ import annotations

import re
import statistics
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from types import MappingProxyType

from .battle import battles_from_events, in_battle
from .drill import Section, clock, key_of, name_of

DAY = 86400.0
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


@dataclass
class Tile:
    label: str
    value: str
    note: str = ""
    icon: str = "chart"
    tone: str = "accent"


@dataclass
class Chart:
    kind: str                      # "line" (points are (time, value)) or "bars" (points are (label, value))
    points: list[tuple]
    label: str = ""


@dataclass
class View:
    key: str
    title: str                     # the question this view answers
    answer: list[str] = field(default_factory=list)
    tiles: list[Tile] = field(default_factory=list)
    chart: Chart | None = None
    tables: list[Section] = field(default_factory=list)
    note: str = ""                 # what the view cannot know, said plainly

    @property
    def empty(self) -> bool:
        return not self.tiles and not any(t.rows for t in self.tables)


# -- periods ----------------------------------------------------------------------------------
PERIODS = [("all", "All time"), ("7", "Last 7 days"), ("30", "Last 30 days"), ("90", "Last 90 days"),
           ("month", "This month"), ("last_month", "Last month"), ("year", "This year"), ("custom", "Custom dates…")]


def month_start(ts: float, shift: int = 0) -> float:
    """Midnight on the first of the month `shift` months from the one ts is in."""
    lt = time.localtime(ts)
    y, m = lt.tm_year, lt.tm_mon + shift
    y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    return time.mktime((y, m, 1, 0, 0, 0, 0, 0, -1))


def period_range(key: str, now: float) -> tuple[float, float]:
    """(start, end) of a period; start 0 means 'from the beginning'.
    'custom:<start>:<end>' is a range of dates the user picked."""
    if key.startswith("custom:"):
        try:
            _c, s, e = key.split(":")
            return float(s), float(e)
        except ValueError:
            return 0.0, now
    if key in ("7", "30", "90"):
        return now - int(key) * DAY, now
    if key == "month":
        return month_start(now), now
    if key == "last_month":
        return month_start(now, -1), month_start(now)
    if key == "year":
        lt = time.localtime(now)
        return time.mktime((lt.tm_year, 1, 1, 0, 0, 0, 0, 0, -1)), now
    return 0.0, now


def previous_range(key: str, now: float) -> tuple[float, float] | None:
    """The period just before, of the same length, to compare with. None for 'All time'."""
    start, end = period_range(key, now)
    if not start:
        return None
    if key == "month":  # the same stretch of last month: the 1st up to this day and time
        prev = month_start(now, -1)
        return prev, min(start, prev + (now - start))
    if key == "last_month":
        return month_start(now, -2), start
    if key == "year":  # the same stretch of last year
        lt = time.localtime(now)
        prev = time.mktime((lt.tm_year - 1, 1, 1, 0, 0, 0, 0, 0, -1))
        return prev, min(start, prev + (now - start))
    return start - (end - start), start


def within(broadcasts: list[dict], start: float, end: float) -> list[dict]:
    return [b for b in broadcasts if start <= (b.get("start") or 0) < end]


def overlapping(broadcasts: list[dict], start: float, end: float) -> list[dict]:
    """The lives that were running at any time in the range, not only those that began in it."""
    return [b for b in broadcasts if (b.get("start") or 0) < end and max(b.get("end") or 0, b.get("start") or 0) >= start]


# -- small helpers ----------------------------------------------------------------------------
def _pct(part: float, whole: float) -> str:
    return f"{part / whole * 100:.0f}%" if whole else "0%"


def change(cur: float, prev: float | None) -> str:
    """'+12%' against the earlier period, '' when there is nothing to compare with."""
    if prev is None:
        return ""
    if not prev:
        return "new" if cur else ""
    d = (cur - prev) / prev * 100
    return f"{d:+.0f}%" if abs(d) >= 0.5 else "no change"


def _date(ts: float) -> str:
    return time.strftime("%a %d %b", time.localtime(ts))


def _hours(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 3600}h {s % 3600 // 60:02d}m" if s >= 3600 else f"{s // 60}m"


def money(diamonds: float, rate: float, sym: str) -> str:
    v = diamonds * rate
    return f"{sym}{v:,.2f}" if abs(v) < 1000 else f"{sym}{v:,.0f}"


def _ordered(broadcasts: list[dict]) -> list[dict]:
    return sorted(broadcasts, key=lambda b: b.get("start") or 0)


def _dur(b: dict) -> float:
    return max(1.0, (b.get("end") or 0) - (b.get("start") or 0))


def _user(e: dict) -> dict:
    return e.get("user") if isinstance(e.get("user"), dict) else {}


def in_range(*spans: tuple[float, float]):
    """For hostdata.broadcasts(keep=...): the lives `within` any of these (start, end) ranges would keep."""
    return lambda start, _end: any(s <= (start or 0) < e for s, e in spans)


def touching(start: float, end: float):
    """For hostdata.broadcasts(keep=...): the lives `overlapping` would keep."""
    return lambda b_start, b_end: (b_start or 0) < end and max(b_end or 0, b_start or 0) >= start


def _memo(b: dict, name: str, make):
    """What a view works out from ONE live's events, kept with the cached live (hostdata puts a `memo` dict
    in each of its rows) so the next view, or the next visit, does not go through every event again.
    A live without a memo (a test, a hand-made dict) is simply worked out. What is kept is never changed."""
    memo = b.get("memo")
    if memo is None:
        return make()
    v = memo.get(name)
    if v is None:
        v = memo[name] = make()
    return v


KEPT = {"topics": "topics", "funnel": "people", "cohorts": "people", "followers_back": "people"}  # view -> what it keeps per live


def prepare(b: dict, tab: str) -> None:
    """Work out now what the view `tab` keeps per live. For a helper thread, ahead of the view being shown:
    counting the words of every comment of a long live takes a moment, and that moment is the window's otherwise."""
    if tab == "topics":
        _memo(b, "topics", lambda: _live_topics(b))
    elif tab in KEPT:
        _people(b)
        if tab == "followers_back":
            _follow_keys(b)


def _people(b: dict):
    """Everyone with a name seen doing anything in one live: key -> user. Read only (kept with the live)."""
    return _memo(b, "people", lambda: MappingProxyType(_people_of(b)))


def _follow_keys(b: dict) -> frozenset:
    """The people who followed during one live."""
    return _memo(b, "follow_keys", lambda: frozenset(
        {key_of(_user(e)) for e in b.get("events") or [] if e.get("t") == "follow"} - {""}))


def _people_of(b: dict) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for e in b.get("events") or []:
        t = e.get("t")
        if t in ("comment", "gift", "follow", "share", "join"):
            k = key_of(_user(e))
            if k:
                out[k] = _user(e)
        elif t == "likes":
            for x in e.get("by") or []:
                k = key_of(x.get("user"))
                if k:
                    out[k] = x["user"]
        elif t == "people":
            for x in e.get("rows") or []:
                k = key_of(x.get("user"))
                if k:
                    out.setdefault(k, x["user"])
    return out


def _gifts(b: dict):
    for e in b.get("events") or []:
        if e.get("t") == "gift" and isinstance(e.get("ts"), (int, float)):
            yield e, key_of(_user(e)), int(e.get("diamonds") or 0)


def headline(broadcasts: list[dict]) -> dict:
    """The totals of a set of lives."""
    gifters, chatters = set(), set()
    out = {"lives": len(broadcasts), "seconds": 0.0, "diamonds": 0, "gifts": 0, "comments": 0, "follows": 0, "peak": 0}
    viewers = []
    for b in broadcasts:
        a = b.get("a") or {}
        out["seconds"] += _dur(b)
        for k in ("diamonds", "gifts", "comments", "follows"):
            out[k] += int(a.get(k) or 0)
        out["peak"] = max(out["peak"], int(a.get("peak_viewers") or 0))
        if a.get("avg_viewers"):
            viewers.append(a["avg_viewers"])
        gifters.update(r["id"] or r["handle"] for r in a.get("top_gifters") or [])
        chatters.update(r["id"] or r["handle"] for r in a.get("top_chatters") or [])
    out["gifters"], out["chatters"] = len(gifters), len(chatters)
    out["avg_viewers"] = round(statistics.fmean(viewers)) if viewers else 0
    out["diamonds_per_hour"] = out["diamonds"] / (out["seconds"] / 3600) if out["seconds"] else 0.0
    return out


# -- alerts on numbers ------------------------------------------------------------------------
def notable(broadcasts: list[dict], min_lives: int = 4) -> list[dict]:
    """What is unusual about the newest live against the ones before it:
    [{kind: record_live | gifter_back | low_live, title, body, user?}]."""
    bl = _ordered(broadcasts)
    if len(bl) < min_lives:
        return []
    last, before = bl[-1], bl[:-1]
    a = last.get("a") or {}
    out = []
    for field_, text in (("diamonds", "diamonds"), ("peak_viewers", "viewers at once")):
        best = max(int((b.get("a") or {}).get(field_) or 0) for b in before)
        cur = int(a.get(field_) or 0)
        if cur > best > 0:
            out.append({"kind": "record_live", "title": f"A record live: {cur:,} {text}",
                        "body": f"The best before was {best:,}."})
    typical = statistics.median(int((b.get("a") or {}).get("diamonds") or 0) for b in before[-10:])
    cur = int(a.get("diamonds") or 0)
    if typical >= 100 and cur < typical * 0.4:
        out.append({"kind": "low_live", "title": f"A quiet live: {cur:,} diamonds",
                    "body": f"Your usual is about {int(typical):,}."})
    # a top gifter who gave again after missing three or more lives in a row
    totals: Counter = Counter()
    last_seen: dict[str, int] = {}
    users: dict[str, dict] = {}
    for i, b in enumerate(before):
        for e, k, d in _gifts(b):
            if k:
                totals[k] += d
                last_seen[k] = i
                users[k] = _user(e)
    top = {k for k, _v in totals.most_common(20)}
    back = {k for _e, k, _d in _gifts(last) if k in top and len(before) - 1 - last_seen[k] >= 3}
    for k in sorted(back, key=lambda k: -totals[k])[:3]:
        missed = len(before) - 1 - last_seen[k]
        out.append({"kind": "gifter_back", "title": f"{name_of(users[k])} is back", "user": users[k],
                    "body": f"Gave again after missing {missed} lives. {totals[k]:,} diamonds before."})
    return out


# -- overview ---------------------------------------------------------------------------------
def overview(broadcasts: list[dict], previous: list[dict] | None, rate: float, sym: str) -> View:
    bl = _ordered(broadcasts)
    h = headline(bl)
    p = headline(previous) if previous is not None else None

    def ch(k: str) -> str:
        c = change(h[k], p[k] if p else None)
        return f"{c} on the period before" if c and c not in ("no change",) else c

    v = View("overview", "How are the lives going?")
    if not bl:
        v.answer = ["No lives were saved in this period."]
        return v
    v.tiles = [Tile("Lives", f"{h['lives']:,}", f"{_hours(h['seconds'])} live", "radio", "live"),
               Tile("Diamonds", f"{h['diamonds']:,}", ch("diamonds"), "sparkles", "warning"),
               Tile("Estimated value", money(h["diamonds"], rate, sym), f"at {sym}{rate:g} a diamond", "trending-up", "success"),
               Tile("Gifters", f"{h['gifters']:,}", ch("gifters"), "crown", "warning"),
               Tile("Peak viewers", f"{h['peak']:,}", f"avg {h['avg_viewers']:,}" if h["avg_viewers"] else "", "eye", "info"),
               Tile("New follows", f"{h['follows']:,}", ch("follows"), "user-plus", "live"),
               Tile("Comments", f"{h['comments']:,}", f"{h['chatters']:,} people", "message", "accent"),
               Tile("Diamonds an hour", f"{h['diamonds_per_hour']:,.0f}", change(h["diamonds_per_hour"], p["diamonds_per_hour"] if p else None),
                    "clock", "accent")]
    best = max(bl, key=lambda b: (b.get("a") or {}).get("diamonds") or 0)
    ba = best.get("a") or {}
    if ba.get("diamonds"):
        v.answer.append(f"Best live: {_date(best['start'])}, with {ba['diamonds']:,} diamonds from {ba.get('gifters', 0):,} gifters.")
    tot: Counter = Counter()
    users: dict[str, dict] = {}
    for b in bl:
        for r in (b.get("a") or {}).get("top_gifters") or []:
            k = key_of(r)
            tot[k] += r["diamonds"]
            users[k] = r
    if tot:
        k, d = tot.most_common(1)[0]
        v.answer.append(f"Top gifter: {name_of(users[k])}, {d:,} diamonds ({_pct(d, h['diamonds'])} of the period).")
        top5 = sum(x for _k, x in tot.most_common(5))
        if len(tot) >= 5:
            v.answer.append(f"The top 5 gifters gave {_pct(top5, h['diamonds'])} of all diamonds.")
    if p and p["lives"]:
        c = change(h["diamonds"], p["diamonds"])
        if c and c != "no change":
            v.answer.append(f"Diamonds are {c} against the period before ({p['diamonds']:,} then, over {p['lives']} lives).")
    for n in notable(bl):
        v.answer.append(f"{n['title']}. {n['body']}")
    v.chart = Chart("bars", [(time.strftime("%d %b", time.localtime(b["start"])), (b.get("a") or {}).get("diamonds") or 0) for b in bl[-40:]],
                    "Diamonds per live")
    t = Section("Every live in the period", ["Live", "Length", "Peak viewers", "Diamonds", "Gifters", "Comments", "New follows"])
    for b in reversed(bl):
        a = b.get("a") or {}
        t.rows.append([time.strftime("%a %d %b %Y, %H:%M", time.localtime(b["start"])), _hours(_dur(b)),
                       f"{int(a.get('peak_viewers') or 0):,}" if a.get("peak_viewers") else "–", f"{int(a.get('diamonds') or 0):,}",
                       a.get("gifters") or 0, f"{int(a.get('comments') or 0):,}", a.get("follows") or 0])
        t.people.append(None)
        t.when.append(b["start"] + 1)
    v.tables = [t]
    return v


# -- goals ------------------------------------------------------------------------------------
def goals(month_lives: list[dict], target_diamonds: int, target_followers: int, followers_gained: int | None,
          now: float, rate: float, sym: str) -> View:
    """Pace against this month's targets."""
    start, end = month_start(now), month_start(now, 1)
    frac = min(1.0, max(0.001, (now - start) / (end - start)))
    days_left = max(0, int((end - now) // DAY))
    v = View("goals", "Am I on pace for this month's goal?")
    done_d = sum(int((b.get("a") or {}).get("diamonds") or 0) for b in month_lives)
    lives = len(month_lives)
    if not target_diamonds and not target_followers:
        v.answer = ["No goal is set. Set a monthly diamond or follower target with the Goal button to see your pace here."]
    per_live = done_d / lives if lives else 0.0

    def pace(done: float, target: int, unit: str) -> None:
        proj = done / frac
        if done < target and frac < 0.1:
            v.answer.append(f"{unit.capitalize()}: {done:,.0f} of {target:,} so far. It is too early in the month to say where it will end.")
        elif done >= target:
            v.answer.append(f"{unit.capitalize()}: goal reached, {done:,.0f} of {target:,}.")
        else:
            ahead = proj >= target
            v.answer.append(f"{unit.capitalize()}: {done:,.0f} of {target:,} ({_pct(done, target)}), with {_pct(frac, 1)} of the month gone. "
                            f"At this rate the month ends near {proj:,.0f}: {'on pace' if ahead else 'behind'}.")
            if unit == "diamonds" and per_live > 0 and not ahead:
                need = (target - done) / per_live
                v.answer.append(f"At your average of {per_live:,.0f} diamonds a live, that is about {need:.0f} more lives in {days_left} days.")

    if target_diamonds:
        pace(done_d, target_diamonds, "diamonds")
        v.tiles += [Tile("Diamonds this month", f"{done_d:,}", f"goal {target_diamonds:,}", "sparkles", "warning"),
                    Tile("Projected", f"{done_d / frac:,.0f}", money(done_d / frac, rate, sym), "trending-up", "success")]
    if target_followers and followers_gained is not None:
        pace(max(0, followers_gained), target_followers, "followers")
        v.tiles += [Tile("Followers gained", f"{followers_gained:+,}", f"goal {target_followers:,}", "user-plus", "live")]
    v.tiles += [Tile("Lives this month", f"{lives:,}", f"{days_left} days left", "radio", "live"),
                Tile("Average a live", f"{per_live:,.0f}", "diamonds", "gift", "warning")]
    run, pts = 0, []
    for b in _ordered(month_lives):
        run += int((b.get("a") or {}).get("diamonds") or 0)
        pts.append((b["start"], run))
    if len(pts) > 1:
        v.chart = Chart("line", pts, "Diamonds this month, running total")
    return v


# -- gifters: lifecycle and win-back -----------------------------------------------------------
def _gifter_lives(bl: list[dict]) -> tuple[dict[str, list[tuple[int, int]]], dict[str, dict]]:
    """key -> [(index of live, diamonds in it)] for lives they gifted in; and key -> user."""
    lives: dict[str, list[tuple[int, int]]] = defaultdict(list)
    users: dict[str, dict] = {}
    for i, b in enumerate(bl):
        here: Counter = Counter()
        for e, k, d in _gifts(b):
            if k:
                here[k] += d
                users[k] = _user(e)
        for k, d in here.items():
            lives[k].append((i, d))
    return lives, users


def lifecycle(broadcasts: list[dict], absent: int = 3) -> View:
    """How long gifters stay, and when they stop."""
    bl = _ordered(broadcasts)
    lives, users = _gifter_lives(bl)
    v = View("lifecycle", "How long do gifters stay?")
    if not lives:
        v.answer = ["No gifts were saved in this period."]
        return v
    n = len(bl)
    t = Section("Every gifter", ["Gifter", "Status", "First gift", "Last gift", "Lives gifted", "Days active", "Diamonds", "Best live"])
    spans, counts, active, stopped_after = [], [], 0, Counter()
    for k, rows in sorted(lives.items(), key=lambda kv: -sum(d for _i, d in kv[1])):
        first, last = bl[rows[0][0]]["start"], bl[rows[-1][0]]["start"]
        gone = n - 1 - rows[-1][0] >= absent
        new = len(rows) == 1 and not gone
        status = "New" if new else ("Stopped" if gone else "Active")
        active += not gone
        if gone:
            stopped_after[min(len(rows), 6)] += 1
        spans.append((last - first) / DAY)
        counts.append(len(rows))
        t.rows.append([name_of(users[k]), status, _date(first), _date(last), len(rows), f"{(last - first) / DAY:.0f}",
                       f"{sum(d for _i, d in rows):,}", f"{max(d for _i, d in rows):,}"])
        t.people.append(users[k])
        t.when.append(None)
    once = sum(1 for c in counts if c == 1)
    v.tiles = [Tile("Gifters", f"{len(lives):,}", f"{active:,} still active", "crown", "warning"),
               Tile("Gave in one live only", _pct(once, len(counts)), f"{once:,} people", "gift", "accent"),
               Tile("Typical gifter", f"{statistics.median(counts):.0f} lives", f"{statistics.median(spans):.0f} days first to last", "clock", "info"),
               Tile("Longest", f"{max(counts)} lives", f"{max(spans):.0f} days", "trending-up", "success")]
    v.answer.append(f"{_pct(once, len(counts))} of gifters gave in one live and not again; the typical gifter gives in "
                    f"{statistics.median(counts):.0f} live{'s' if statistics.median(counts) != 1 else ''}.")
    if stopped_after:
        k, c = stopped_after.most_common(1)[0]
        v.answer.append(f"Of those who stopped, most ({c:,}) stopped after {'6 or more' if k == 6 else k} live{'s' if k != 1 else ''}.")
    v.chart = Chart("bars", [(f"{i}" if i < 6 else "6+", sum(1 for c in counts if (c == i if i < 6 else c >= 6))) for i in range(1, 7)],
                    "Gifters by number of lives they gave in")
    v.tables = [t]
    v.note = f"'Stopped' means no gift in the last {absent} lives of the period."
    return v


def win_back(broadcasts: list[dict], absent: int = 3) -> View:
    """Regular gifters who have gone missing, ranked by what they used to give."""
    bl = _ordered(broadcasts)
    lives, users = _gifter_lives(bl)
    n = len(bl)
    v = View("winback", "Who should I win back?")
    t = Section("Win-back list", ["Gifter", "Used to give", "A live", "Lives gifted", "Last gift", "Lives missed"])
    lost = 0
    for k, rows in sorted(lives.items(), key=lambda kv: -sum(d for _i, d in kv[1])):
        missed = n - 1 - rows[-1][0]
        if len(rows) < 2 or missed < absent:
            continue
        total = sum(d for _i, d in rows)
        lost += total / len(rows)
        t.rows.append([name_of(users[k]), f"{total:,}", f"{total / len(rows):,.0f}", len(rows), _date(bl[rows[-1][0]]["start"]), missed])
        t.people.append(users[k])
        t.when.append(None)
    if not t.rows:
        v.answer = [f"Nobody who gave in two or more lives has missed the last {absent}." if lives else "No gifts were saved in this period."]
        return v
    v.tiles = [Tile("To win back", f"{len(t.rows):,}", "regular gifters gone quiet", "heart", "live"),
               Tile("They gave, a live", f"{lost:,.0f}", "diamonds, together", "sparkles", "warning")]
    v.answer = [f"{len(t.rows)} regular gifter{'s have' if len(t.rows) != 1 else ' has'} missed the last {absent} lives or more. "
                f"Together they used to give about {lost:,.0f} diamonds a live.",
                f"First to greet by name when they return: {t.rows[0][0]}."]
    v.tables = [t]
    v.note = "Regular means they gave in two or more lives. Right-click anyone for their Gifter profile."
    return v


# -- gifts: when they come, and battles ----------------------------------------------------------
def _spans(b: dict) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """(battle spans, guest-on-screen spans) of one live."""
    battles = [(x["start"], x["end"]) for x in battles_from_events(b.get("events") or [])]
    guests, since = [], None
    for e in b.get("events") or []:
        if e.get("t") != "guests":
            continue
        on = any(isinstance(g, dict) and not g.get("left") for g in e.get("guests") or [])
        if on and since is None:
            since = e["ts"]
        elif not on and since is not None:
            guests.append((since, e["ts"]))
            since = None
    if since is not None:
        guests.append((since, b.get("end") or since))
    return battles, guests


def _in(ts: float, spans: list[tuple[float, float]]) -> bool:
    return any(s <= ts <= e for s, e in spans)


def money_by_currency(parts: list[tuple[float, str]], whole_over: float | None = None) -> str:
    """Amounts as text, one per currency symbol: '$7.50', or '$7.50 + £4.00' when the accounts do not
    share a currency (amounts in different currencies are never added together).
    parts: [(amount, symbol)]. whole_over: amounts from here up are shown without pence."""
    by: dict[str, float] = {}
    for amount, sym in parts:
        by[sym] = by.get(sym, 0.0) + amount
    return " + ".join(f"{sym}{v:,.0f}" if whole_over is not None and v >= whole_over else f"{sym}{v:,.2f}"
                      for sym, v in by.items()) or "–"


def gift_timing(broadcasts: list[dict], bucket_min: int = 10) -> View:
    """Which part of a live earns most, and what was happening then."""
    bl = _ordered(broadcasts)
    v = View("timing", "When do the gifts come?")
    per_bucket: dict[int, list[int]] = defaultdict(list)
    ctx = Counter()
    minutes: list[tuple[int, float, str]] = []
    total = 0
    for b in bl:
        battles, guests = _spans(b)
        here: Counter = Counter()
        mins: dict[int, int] = defaultdict(int)
        for e, _k, d in _gifts(b):
            m = int((e["ts"] - b["start"]) // 60)
            here[m // bucket_min] += d
            mins[m] += d
            total += d
            ctx["battle" if in_battle(e["ts"], battles) else ("guest" if _in(e["ts"], guests) else "plain")] += d
        for i in range(int(_dur(b) // 60 // bucket_min) + 1):
            per_bucket[i].append(here.get(i, 0))
        for m, d in mins.items():
            ts = b["start"] + m * 60
            minutes.append((d, ts, "battle" if _in(ts + 30, battles) else ("guest on screen" if _in(ts + 30, guests) else "")))
    if not total:
        v.answer = ["No gifts were saved in this period."]
        return v
    avg = {i: statistics.fmean(vals) for i, vals in per_bucket.items() if len(vals) >= max(1, len(bl) // 4)}
    best = max(avg, key=lambda i: avg[i])
    v.tiles = [Tile("Best part of a live", f"{best * bucket_min}-{(best + 1) * bucket_min} min", f"{avg[best]:,.0f} diamonds on average", "clock", "accent"),
               Tile("During battles", _pct(ctx["battle"], total), f"{ctx['battle']:,} diamonds", "sparkles", "warning"),
               Tile("With a guest on screen", _pct(ctx["guest"], total), f"{ctx['guest']:,} diamonds", "user-plus", "info"),
               Tile("Otherwise", _pct(ctx["plain"], total), f"{ctx['plain']:,} diamonds", "gift", "accent")]
    v.answer = [f"Gifts peak {best * bucket_min} to {(best + 1) * bucket_min} minutes into a live, at {avg[best]:,.0f} diamonds on average.",
                f"{_pct(ctx['battle'], total)} of diamonds came during battles and {_pct(ctx['guest'], total)} with a guest on screen."]
    v.chart = Chart("bars", [(f"{i * bucket_min}", round(avg[i])) for i in sorted(avg)][:36], f"Average diamonds by minutes into the live ({bucket_min}-minute steps)")
    t = Section("The biggest minutes", ["When", "Into the live", "Diamonds", "What was on"])
    lookup = {b["start"]: b for b in bl}
    for d, ts, what in sorted(minutes, reverse=True)[:40]:
        start = max(s for s in lookup if s <= ts)
        t.rows.append([time.strftime("%a %d %b %H:%M", time.localtime(ts)), clock(ts - start), f"{d:,}", what])
        t.people.append(None)
        t.when.append(ts)
    v.tables = [t]
    return v


def battle_economics(broadcasts: list[dict]) -> View:
    """What battles are worth: diamonds a minute in and out of them, by opponent, and who only gives in battles."""
    bl = _ordered(broadcasts)
    v = View("battles", "What are battles worth?")
    in_d = out_d = 0
    in_s = out_s = 0.0
    opp: dict[str, dict] = {}
    g_in: Counter = Counter()
    g_out: Counter = Counter()
    users: dict[str, dict] = {}
    n_battles = won = lost = 0
    for b in bl:
        bts = battles_from_events(b.get("events") or [])
        spans = [(x["start"], x["end"]) for x in bts]
        bs = sum(max(0.0, e - s) for s, e in spans)
        in_s += bs
        out_s += max(0.0, _dur(b) - bs)
        for x in bts:
            n_battles += 1
            won += x.get("result") == "won"
            lost += x.get("result") == "lost"
            r = opp.setdefault(x.get("opponent") or "another host", {"n": 0, "won": 0, "diamonds": 0, "seconds": 0.0, "start": x["start"]})
            r["n"] += 1
            r["won"] += x.get("result") == "won"
            r["seconds"] += max(0.0, x["end"] - x["start"])
        for e, k, d in _gifts(b):
            hit = next((x for x in bts if in_battle(e["ts"], [x])), None)
            if hit:
                in_d += d
                opp[hit.get("opponent") or "another host"]["diamonds"] += d
                g_in[k] += d
            else:
                out_d += d
                g_out[k] += d
            if k:
                users[k] = _user(e)
    if not n_battles:
        v.answer = ["No battles were saved in this period."]
        return v
    rin, rout = (in_d / (in_s / 60) if in_s else 0.0), (out_d / (out_s / 60) if out_s else 0.0)
    v.tiles = [Tile("Battles", f"{n_battles:,}", f"{won} won · {lost} lost", "sparkles", "warning"),
               Tile("In a battle", f"{rin:,.0f}", "diamonds a minute", "trending-up", "success"),
               Tile("Outside battles", f"{rout:,.0f}", "diamonds a minute", "clock", "accent"),
               Tile("Share of diamonds", _pct(in_d, in_d + out_d), f"in {_pct(in_s, in_s + out_s)} of the time", "gift", "warning")]
    if rout > 0:
        v.answer.append(f"A battle minute brings {rin / rout:.1f} times the diamonds of an ordinary minute ({rin:,.0f} against {rout:,.0f}).")
    v.answer.append(f"{_pct(in_d, in_d + out_d)} of diamonds came in battles, which took {_pct(in_s, in_s + out_s)} of the time live.")
    t = Section("By opponent", ["Against", "Battles", "Won", "Diamonds in this room", "A battle", "A minute"])
    for name, r in sorted(opp.items(), key=lambda kv: -kv[1]["diamonds"]):
        t.rows.append([name, r["n"], r["won"], f"{r['diamonds']:,}", f"{r['diamonds'] / r['n']:,.0f}",
                       f"{r['diamonds'] / (r['seconds'] / 60):,.0f}" if r["seconds"] else "–"])
        t.people.append(None)
        t.when.append(r["start"] + 5)
    only = Section("Gifters who give only in battles", ["Gifter", "In battles", "Outside"])
    for k, d in g_in.most_common():
        if k and g_out.get(k, 0) == 0 and d > 0:
            only.rows.append([name_of(users[k]), f"{d:,}", "0"])
            only.people.append(users[k])
    if t.rows:
        v.answer.append(f"Most gifting came against {t.rows[0][0]}: {t.rows[0][3]} diamonds over {t.rows[0][1]} battle{'s' if t.rows[0][1] != 1 else ''}.")
    if only.rows:
        v.answer.append(f"{len(only.rows)} gifter{'s' if len(only.rows) != 1 else ''} gave only during battles.")
    v.chart = Chart("bars", [("In battles", round(rin)), ("Outside", round(rout))], "Diamonds a minute")
    v.tables = [t, only]
    v.note = "Diamonds are those given in this room. The other host's room is not seen."
    return v


# -- audience ---------------------------------------------------------------------------------
def cohorts(broadcasts: list[dict], weeks: int = 4) -> View:
    """Of the people first seen in a week, how many came back in the weeks after."""
    bl = _ordered(broadcasts)
    v = View("cohorts", "Do people come back?")
    if not bl:
        v.answer = ["No lives were saved in this period."]
        return v
    origin = bl[0]["start"]
    week_of = lambda ts: int((ts - origin) // (7 * DAY))  # noqa: E731
    seen: dict[str, set[int]] = defaultdict(set)
    for b in bl:
        w = week_of(b["start"])
        for k in _people(b):
            seen[k].add(w)
    last_week = week_of(bl[-1]["start"])
    by_first: dict[int, list[set[int]]] = defaultdict(list)
    for ws in seen.values():
        by_first[min(ws)].append(ws)
    t = Section("By the week people were first seen", ["First seen in the week of", "People"] + [f"Back week +{i}" for i in range(1, weeks + 1)])
    rates = defaultdict(list)
    for w in sorted(by_first):
        group = by_first[w]
        row = [time.strftime("%d %b %Y", time.localtime(origin + w * 7 * DAY)), len(group)]
        for i in range(1, weeks + 1):
            if w + i > last_week:
                row.append("")
            else:
                back = sum(1 for ws in group if w + i in ws)
                row.append(_pct(back, len(group)))
                rates[i].append(back / len(group))
        t.rows.append(row)
    if not rates:
        v.answer = ["This needs lives in at least two different weeks. Come back after next week's lives."]
        v.tables = [t]
        return v
    r1 = statistics.fmean(rates[1])
    regulars = sum(1 for ws in seen.values() if len(ws) >= 3)
    v.tiles = [Tile("People seen", f"{len(seen):,}", "by name, in the period", "users", "info"),
               Tile("Back the next week", _pct(r1, 1), "on average", "trending-up", "success"),
               Tile("Seen in 3 or more weeks", f"{regulars:,}", _pct(regulars, len(seen)) + " of everyone", "heart", "live")]
    v.answer = [f"On average {_pct(r1, 1)} of the people first seen in a week are back the week after."]
    if len(rates[1]) >= 4:
        early, late = statistics.fmean(rates[1][: len(rates[1]) // 2]), statistics.fmean(rates[1][len(rates[1]) // 2:])
        v.answer.append(f"That is {'rising' if late > early * 1.1 else ('falling' if late < early * 0.9 else 'steady')}: "
                        f"{_pct(early, 1)} in the earlier weeks, {_pct(late, 1)} in the later ones.")
    v.chart = Chart("bars", [(f"+{i}", round(statistics.fmean(rates[i]) * 100)) for i in sorted(rates)], "People back, % by weeks after they were first seen")
    v.tables = [t]
    v.note = "Counts people seen by name: chatters, gifters, followers, likers, and silent viewers where the app saved them."
    return v


def funnel(broadcasts: list[dict]) -> View:
    """Seen, chatted, followed, gifted: per live and on average."""
    bl = _ordered(broadcasts)
    v = View("funnel", "How many viewers take part?")
    t = Section("Every live", ["Live", "Seen by name", "Chatted", "Followed", "Gifted", "Chat rate", "Gift rate"])
    rows = []
    for b in bl:
        a = b.get("a") or {}
        seen = len(_people(b))
        if not seen:
            continue
        rows.append((b, seen, int(a.get("chatters") or 0), int(a.get("follows") or 0), int(a.get("gifters") or 0)))
    if not rows:
        v.answer = ["No lives with named viewers were saved in this period."]
        return v
    for b, seen, chat, fol, gift in reversed(rows):
        t.rows.append([time.strftime("%a %d %b %Y, %H:%M", time.localtime(b["start"])), f"{seen:,}", f"{chat:,}", f"{fol:,}", f"{gift:,}",
                       _pct(chat, seen), _pct(gift, seen)])
        t.people.append(None)
        t.when.append(b["start"] + 1)
    S, C, F, G = (sum(r[i] for r in rows) for i in (1, 2, 3, 4))
    last = rows[-1]
    v.tiles = [Tile("Seen by name", f"{S:,}", f"over {len(rows)} lives", "users", "info"),
               Tile("Chatted", _pct(C, S), f"{C:,}", "message", "accent"),
               Tile("Followed", _pct(F, S), f"{F:,}", "user-plus", "live"),
               Tile("Gifted", _pct(G, S), f"{G:,}", "gift", "warning")]
    v.answer = [f"Of every 100 people seen, {C / S * 100:.0f} chat, {F / S * 100:.0f} follow and {G / S * 100:.0f} gift."]
    lg, avg_g = last[4] / last[1], G / S
    if len(rows) >= 3:
        v.answer.append(f"The latest live turned {_pct(lg, 1)} of viewers into gifters, against your average of {_pct(avg_g, 1)}.")
    v.chart = Chart("bars", [("Seen", S), ("Chatted", C), ("Followed", F), ("Gifted", G)], "People at each step")
    v.tables = [t]
    v.note = "Seen by name covers people TikTok named to the app. Silent viewers are counted only in lives saved since version 1.5.0."
    return v


def follower_quality(broadcasts: list[dict]) -> View:
    """Of the people who followed during a live, how many were seen in a later live."""
    bl = _ordered(broadcasts)
    v = View("followers_back", "Do new followers come back?")
    # who was seen in any later live: one walk from the newest live back, adding each live's people as it is
    # passed (building "everyone later" afresh for every live took time that grew with the square of the lives)
    came_back: dict[int, int] = {}
    later: set[str] = set()
    for i in range(len(bl) - 1, -1, -1):
        if i < len(bl) - 1:
            new = _follow_keys(bl[i])
            if new:
                came_back[i] = sum(1 for k in new if k in later)
        if i:
            later.update(_people(bl[i]))
    t = Section("By live", ["Live", "Followed during it", "Seen in a later live", "Came back"])
    tot = back = 0
    for i, b in enumerate(bl[:-1]):
        new = _follow_keys(b)
        if not new:
            continue
        r = came_back[i]
        tot += len(new)
        back += r
        t.rows.append([time.strftime("%a %d %b %Y, %H:%M", time.localtime(b["start"])), len(new), r, _pct(r, len(new))])
        t.people.append(None)
        t.when.append(b["start"] + 1)
    if not tot:
        v.answer = ["No follows during a live were saved in this period, or there is no later live to compare with yet."]
        return v
    t.rows.reverse()
    t.when.reverse()
    v.tiles = [Tile("Followed during a live", f"{tot:,}", "", "user-plus", "live"),
               Tile("Seen again later", _pct(back, tot), f"{back:,} people", "trending-up", "success")]
    v.answer = [f"{_pct(back, tot)} of the people who followed during a live were seen in a later one."]
    v.tables = [t]
    v.note = "The newest live is left out: nobody has had the chance to come back after it yet."
    return v


def shared_audience(overlap: list[dict], me: str = "") -> View:
    """Which other watched hosts your people also turn up for. overlap: hostkit.audience_overlap()."""
    v = View("shared", "Who else do my viewers watch?")
    t = Section("Shared audience between watched hosts", ["Host", "Also seen with", "Shared chatters", "Shared gifters", "Overlap"])
    for r in overlap:
        a, b = r.get("a") or r.get("host_a") or "", r.get("b") or r.get("host_b") or ""
        if me and me.lower() not in (a.lower(), b.lower()):
            continue
        if me and b.lower() == me.lower():
            a, b = b, a
        t.rows.append(["@" + a, "@" + b, r.get("shared_chatters", 0), r.get("shared_gifters", 0),
                       f"{r.get('overlap_pct', 0):.0f}%"])
    if not t.rows:
        v.answer = ["No shared viewers were found. This compares the hosts you watch, so it needs saved lives from at least two of them."]
        return v
    v.answer = [f"The biggest overlap is with {t.rows[0][1]}: {t.rows[0][2]} shared chatters and {t.rows[0][3]} shared gifters."]
    v.tables = [t]
    v.note = "Only hosts watched in this app can be compared."
    return v


# -- content and schedule -----------------------------------------------------------------------
def repeat(broadcasts: list[dict]) -> View:
    """Which kind of live pays: by day, hour, length, and whether there was a battle or a guest."""
    bl = [b for b in _ordered(broadcasts) if _dur(b) >= 300]
    v = View("repeat", "What should I repeat?")
    if len(bl) < 3:
        v.answer = ["This needs at least three saved lives of five minutes or more."]
        return v

    def band_len(b: dict) -> str:
        m = _dur(b) / 60
        return "Under 30 min" if m < 30 else ("30 to 60 min" if m < 60 else ("1 to 2 hours" if m < 120 else "Over 2 hours"))

    def band_hour(b: dict) -> str:
        h = time.localtime(b["start"]).tm_hour
        return "Morning (06-12)" if 6 <= h < 12 else ("Afternoon (12-18)" if 12 <= h < 18 else ("Evening (18-24)" if h >= 18 else "Night (00-06)"))

    factors = [("Day", lambda b: WEEKDAYS[time.localtime(b["start"]).tm_wday]), ("Time of day", band_hour), ("Length", band_len),
               ("Battle", lambda b: "With a battle" if battles_from_events(b.get("events") or []) else "No battle"),
               ("Guest", lambda b: "With a guest on screen" if _spans(b)[1] else "No guest")]
    t = Section("Kinds of live, best first", ["What", "Kind", "Lives", "Diamonds an hour", "New follows an hour", "Peak viewers"])
    all_rows = []
    overall = sum(int((b.get("a") or {}).get("diamonds") or 0) for b in bl) / (sum(_dur(b) for b in bl) / 3600)
    for name, fn in factors:
        groups: dict[str, list[dict]] = defaultdict(list)
        for b in bl:
            groups[fn(b)].append(b)
        for kind, g in groups.items():
            hrs = sum(_dur(b) for b in g) / 3600
            d = sum(int((b.get("a") or {}).get("diamonds") or 0) for b in g)
            f = sum(int((b.get("a") or {}).get("follows") or 0) for b in g)
            pk = statistics.fmean(int((b.get("a") or {}).get("peak_viewers") or 0) for b in g)
            all_rows.append((d / hrs, name, kind, len(g), f / hrs, pk))
    all_rows.sort(reverse=True)
    for dph, name, kind, n, fph, pk in all_rows:
        t.rows.append([name, kind, n, f"{dph:,.0f}", f"{fph:,.1f}", f"{pk:,.0f}"])
    solid = [r for r in all_rows if r[3] >= 2]
    if solid:
        best = solid[0]
        v.answer.append(f"Your strongest pattern: {best[2].lower()} ({best[1].lower()}), at {best[0]:,.0f} diamonds an hour over {best[3]} lives. "
                        f"Your overall rate is {overall:,.0f}.")
        worst = solid[-1]
        if worst is not best and worst[0] < overall * 0.7:
            v.answer.append(f"Weakest: {worst[2].lower()}, at {worst[0]:,.0f} an hour over {worst[3]} lives.")
    v.tiles = [Tile("Lives compared", f"{len(bl):,}", "", "radio", "live"), Tile("Overall", f"{overall:,.0f}", "diamonds an hour", "sparkles", "warning")]
    day = [(d[:3], round(next((r[0] for r in all_rows if r[1] == "Day" and r[2] == d), 0))) for d in WEEKDAYS]
    v.chart = Chart("bars", day, "Diamonds an hour by day of the week")
    v.tables = [t]
    v.note = "A kind seen in only one live is listed but not used for the advice above. These are patterns in your past lives, not causes."
    return v


def length_curve(broadcasts: list[dict], bucket_min: int = 10, min_lives: int = 2, tail_pct: float = 40.0) -> View:
    """How diamonds and viewers hold up as a live goes on, and where it stops paying.
    min_lives: a stretch is judged once this many lives lasted that long. tail_pct: 'tailed off'
    means the rate stays under this share of the best stretch."""
    bl = _ordered(broadcasts)
    v = View("length", "How long should a live be?")
    d_at: dict[int, list[float]] = defaultdict(list)
    v_at: dict[int, list[float]] = defaultdict(list)
    for b in bl:
        a = b.get("a") or {}
        step = int(a.get("bin") or 60)
        acc: dict[int, list] = defaultdict(lambda: [0, []])
        for s in a.get("series") or []:
            i = int((s["t"] - b["start"]) // 60 // bucket_min)
            acc[i][0] += s["diamonds"]
            if s.get("viewers"):
                acc[i][1].append(s["viewers"])
        full = int(_dur(b) // 60 // bucket_min)
        for i in range(full):
            d_at[i].append(acc[i][0] / bucket_min * (60 / step) if step != 60 else acc[i][0] / bucket_min)
            if acc[i][1]:
                v_at[i].append(statistics.fmean(acc[i][1]))
    need = max(1, int(min_lives), len(bl) // 4)
    keys = [i for i in sorted(d_at) if len(d_at[i]) >= need]
    if len(keys) < 3:
        v.answer = ["This needs several lives of half an hour or more."]
        return v
    rate = {i: statistics.fmean(d_at[i]) for i in keys}
    peak_i = max(rate, key=lambda i: rate[i])
    tail = max(0.01, min(0.95, tail_pct / 100.0))
    cut = next((i for i in keys if i > peak_i and rate[i] < rate[peak_i] * tail
                and all(rate[j] < rate[peak_i] * min(0.99, tail + 0.1) for j in keys if j >= i)), None)
    typical = statistics.median(_dur(b) for b in bl) / 60
    v.tiles = [Tile("Typical live", f"{typical:.0f} min", f"over {len(bl)} lives", "clock", "accent"),
               Tile("Best stretch", f"{peak_i * bucket_min}-{(peak_i + 1) * bucket_min} min", f"{rate[peak_i]:,.1f} diamonds a minute", "sparkles", "warning")]
    v.answer = [f"Diamonds a minute are highest {peak_i * bucket_min} to {(peak_i + 1) * bucket_min} minutes in, at {rate[peak_i]:,.1f}."]
    if cut is not None:
        v.answer.append(f"After about {cut * bucket_min} minutes the rate stays under {tail_pct:g}% of that. Lives longer than this have earned little in the extra time.")
        v.tiles.append(Tile("Pays until about", f"{cut * bucket_min} min", f"then under {tail_pct:g}% of the best rate", "trending-up", "success"))
    else:
        v.answer.append("The rate does not fall away within the lengths you usually go live for: longer lives have kept paying.")
    v.chart = Chart("bars", [(f"{i * bucket_min}", round(rate[i], 1)) for i in keys][:40], f"Diamonds a minute by minutes into the live ({bucket_min}-minute steps)")
    t = Section("Through a live", ["Minutes in", "Diamonds a minute", "Viewers", "Lives that got this far"])
    for i in keys:
        t.rows.append([f"{i * bucket_min}-{(i + 1) * bucket_min}", f"{rate[i]:,.1f}", f"{statistics.fmean(v_at[i]):,.0f}" if v_at.get(i) else "–", len(d_at[i])])
    v.tables = [t]
    v.note = f"A stretch is shown when at least {need} lives lasted that long."
    return v


STOP = set("""the and for you that this with have are was but not your all can from they what when how who why will just like get got out
about there their them then than too very has had his her she him its our one two been were did does dont im ive its thats
que los las por con para una del como pero mas esta este
hai nahi kya hain aur tha thi koi bhi mein
https http www com""".split())


_WORD = re.compile(r"[^\W\d_]{3,}", re.UNICODE)


def _live_topics(b: dict) -> tuple[dict[str, int], dict[str, tuple], dict[str, int], dict[str, tuple[float, dict]], int]:
    """The chat of one live, counted once and kept with it: (comments with each word, up to two of the
    people who used each word, times each question was asked, who asked each first, comments read).
    Two people are enough to know a word is not one person repeating themselves, whatever the period."""
    words: dict[str, int] = {}
    who: dict[str, tuple] = {}
    qs: dict[str, int] = {}
    where: dict[str, tuple[float, dict]] = {}
    n = 0
    find = _WORD.findall
    for e in b.get("events") or []:
        if e.get("t") != "comment":
            continue
        text = " ".join(str(e.get("text") or "").split())
        if not text:
            continue
        n += 1
        k = key_of(_user(e))
        for w in set(find(text.lower())):
            if w not in STOP:
                words[w] = words.get(w, 0) + 1
                seen = who.get(w)
                if seen is None:
                    who[w] = (k,)
                elif len(seen) == 1 and seen[0] != k:
                    who[w] = (seen[0], k)
        if "?" in text and len(text) >= 6:
            q = text.lower().strip(" ?!.")
            qs[q] = qs.get(q, 0) + 1
            where.setdefault(q, (e["ts"], _user(e)))
    return words, who, qs, where, n


def chat_topics(broadcasts: list[dict], previous: list[dict] | None = None, top: int = 40) -> View:
    """The words and questions that come up most in chat."""
    v = View("topics", "What do people talk about?")

    def count(bl: list[dict]) -> tuple[Counter, Counter, dict[str, tuple[float, dict]], int]:
        words: Counter = Counter()
        people_n: dict[str, set] = defaultdict(set)
        qs: Counter = Counter()
        where: dict[str, tuple[float, dict]] = {}
        n = 0
        for b in bl:
            w_, who_, q_, where_, n_ = _memo(b, "topics", lambda b=b: _live_topics(b))
            n += n_
            for w, c in w_.items():
                words[w] += c
                people_n[w].update(who_[w])
            for q, c in q_.items():
                qs[q] += c
                where.setdefault(q, where_[q])
        # a word one person repeats is not a topic: keep words at least two people used
        return Counter({w: c for w, c in words.items() if len(people_n[w]) >= 2}), qs, where, n

    def most(c: Counter, k: int) -> list[tuple[str, int]]:
        """The k most counted, and among equals in alphabetical order: the same list whatever order the lives were read in."""
        return sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:k]

    words, qs, where, n = count(broadcasts)
    if not n:
        v.answer = ["No chat was saved in this period."]
        return v
    before = count(previous)[0] if previous else Counter()
    t = Section("Words used most", ["Word", "Comments with it", "Share of chat", "Against the period before"])
    for w, c in most(words, top):
        t.rows.append([w, c, _pct(c, n), change(c, before.get(w)) if previous else ""])
    q = Section("Questions asked", ["Question", "Times asked", "First asked by", "When"])
    for text, c in most(qs, top):
        ts, u = where[text]
        q.rows.append([text + "?", c, name_of(u), time.strftime("%a %d %b %H:%M", time.localtime(ts))])
        q.people.append(u)
        q.when.append(ts)
    v.tiles = [Tile("Comments read", f"{n:,}", "", "message", "accent"), Tile("Questions", f"{sum(qs.values()):,}", f"{len(qs):,} different", "search", "info")]
    if words:
        tops = ", ".join(w for w, _c in most(words, 5))
        v.answer.append(f"Most used words: {tops}.")
    if qs:
        text, c = most(qs, 1)[0]
        v.answer.append(f"Most asked: \"{text}?\" ({c} time{'s' if c != 1 else ''}).")
    rising = [(w, c) for w, c in most(words, 200) if previous and c >= 5 and c > before.get(w, 0) * 2]
    if rising:
        v.answer.append("New or rising against the period before: " + ", ".join(w for w, _c in rising[:5]) + ".")
    v.chart = Chart("bars", [(w, c) for w, c in most(words, 12)], "Comments containing each word")
    v.tables = [t, q]
    v.note = "Plain word counts in any language, leaving out a short list of common words. Emoji and numbers are not counted."
    return v


# -- several hosts side by side ------------------------------------------------------------------
HOST_MEASURES = {"lives": 1, "hours": 2, "diamonds": 3, "value": 4, "rate": 5, "gifters": 6, "peak": 7, "follows": 8}


def compare_hosts(by_host: dict[str, list[dict]], rate_of, previous: dict[str, list[dict]] | None = None,
                  measures: list[str] | None = None) -> View:
    """One row per host on the same measures. rate_of(handle) -> (rate, symbol).
    measures: which columns to keep (keys of HOST_MEASURES); None or empty keeps them all."""
    v = View("hosts", "How do my hosts compare?")
    t = Section("Hosts side by side", ["Host", "Lives", "Hours live", "Diamonds", "Estimated value", "Diamonds an hour", "Gifters",
                                       "Peak viewers", "New follows", "Diamonds against the period before"])
    rows = []
    for handle, bl in by_host.items():
        if not bl:
            continue
        h = headline(bl)
        p = headline(previous[handle]) if previous and previous.get(handle) else None
        rate, sym = rate_of(handle)
        rows.append((h["diamonds"], ["@" + handle, h["lives"], f"{h['seconds'] / 3600:.1f}", f"{h['diamonds']:,}", money(h["diamonds"], rate, sym),
                                     f"{h['diamonds_per_hour']:,.0f}", f"{h['gifters']:,}", f"{h['peak']:,}", f"{h['follows']:,}",
                                     change(h["diamonds"], p["diamonds"] if p else None)]))
    rows.sort(key=lambda r: -r[0])
    t.rows = [r for _d, r in rows]
    if not rows:
        v.answer = ["No lives were saved for any host in this period."]
        return v
    total = sum(d for d, _r in rows)
    v.tiles = [Tile("Hosts", f"{len(rows):,}", "with saved lives", "users", "info"), Tile("Diamonds, all hosts", f"{total:,}", "", "sparkles", "warning")]
    v.answer = [f"{rows[0][1][0]} leads with {rows[0][1][3]} diamonds ({_pct(rows[0][0], total)} of all hosts)."]
    if len(rows) > 1:
        best_rate = max(rows, key=lambda r: float(r[1][5].replace(",", "")))
        v.answer.append(f"Best rate: {best_rate[1][0]}, at {best_rate[1][5]} diamonds an hour.")
    v.chart = Chart("bars", [(r[0], d) for d, r in rows[:20]], "Diamonds by host")
    keep = [HOST_MEASURES[m] for m in (measures or []) if m in HOST_MEASURES]
    if keep:  # only the measures asked for, in the usual order, with the host and the change kept
        cols = [0] + sorted(set(keep)) + [9]
        t.headers = [t.headers[i] for i in cols]
        t.rows = [[r[i] for i in cols] for r in t.rows]
    v.tables = [t]
    return v


# -- gifting over a period, for one account and for all of them ---------------------------------
STEPS = {"day": "Day", "week": "Week", "month": "Month"}


def step_for(start: float, end: float) -> str:
    """Days for up to five weeks, weeks for up to half a year, months beyond."""
    days = (end - start) / DAY
    return "day" if days <= 35 else ("week" if days <= 190 else "month")


def bucket_of(ts: float, step: str) -> float:
    """The start (local midnight) of the day, week (Monday) or month ts falls in."""
    lt = time.localtime(ts)
    if step == "month":
        return time.mktime((lt.tm_year, lt.tm_mon, 1, 0, 0, 0, 0, 0, -1))
    back = lt.tm_wday if step == "week" else 0
    return time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday - back, 0, 0, 0, 0, 0, -1))


def bucket_name(ts: float, step: str) -> str:
    lt = time.localtime(ts)
    if step == "month":
        return time.strftime("%b %Y", lt)
    return ("Week of " if step == "week" else "") + time.strftime("%a %d %b %Y" if step == "day" else "%d %b %Y", lt)


def _next_bucket(ts: float, step: str) -> float:
    return month_start(ts, 1) if step == "month" else bucket_of(ts + (7 if step == "week" else 1) * DAY + 7200, step)


def gifting(by_host: dict[str, list[dict]], me: str, start: float, end: float, rate_of,
            previous: dict[str, list[dict]] | None = None, step: str = "") -> View:
    """Gifting over the period: step by step for the account on the bar (me, or '' for all accounts
    together), the same steps with one column per account, each account's total, and who gave.
    by_host: handle -> its lives in the period. rate_of(handle) -> (rate, symbol)."""
    hosts = [h for h in by_host if by_host[h]]
    mine = [me] if me else hosts
    whose = "@" + me if me else "all accounts"
    v = View("giving", f"How has gifting gone over the period, for {whose}?")
    # only gifts that arrived inside the period: a live that runs past midnight on the last day (or began
    # before the first) is split at the edge, so the steps and totals here match the period on the bar
    gifts = [(e["ts"], h, k, d, e) for h in hosts for b in by_host[h] for e, k, d in _gifts(b)
             if (not start or e["ts"] >= start) and (not end or e["ts"] < end)]
    if not any(d for _t, h, _k, d, _e in gifts if h in mine):
        v.answer = ["No gifts were saved in this period."]
        if not any(d for *_x, d, _e in gifts):
            return v
    first = start or min((t for t, *_x in gifts), default=end)
    step = step if step in STEPS else step_for(first, end)
    per: dict[float, dict] = {}
    for ts, h, k, d, e in gifts:
        r = per.setdefault(bucket_of(ts, step), {"host": Counter(), "gifts": 0, "who": Counter(), "users": {}})
        r["host"][h] += d
        if h in mine:
            r["gifts"] += int(e.get("count") or 1)
            if k:
                r["who"][k] += d
                r["users"][k] = _user(e)
    lives: Counter = Counter(bucket_of(max(b["start"], start), step) for h in mine for b in by_host.get(h) or [])
    keys, t_ = [], bucket_of(first, step)
    while t_ < end and len(keys) < 400:  # every step of the period, the empty ones too
        keys.append(t_)
        t_ = _next_bucket(t_, step)
    keys = sorted(set(keys) | set(per))
    rate, sym = rate_of(me or (hosts[0] if hosts else ""))
    val = lambda h, d: d * rate_of(h)[0]  # noqa: E731
    one_sym = len({rate_of(h)[1] for h in mine}) <= 1  # currency is per account: mixed ones are never added up
    total = sum(per[k]["host"][h] for k in per for h in mine)
    if total:
        value = money_by_currency([(val(h, per[k]["host"][h]), rate_of(h)[1]) for k in per for h in mine if per[k]["host"][h]], 1000)
        who: Counter = Counter()
        users: dict[str, dict] = {}
        for k in per:
            who.update(per[k]["who"])
            users.update(per[k]["users"])
        mine_d = {k: sum(per[k]["host"][h] for h in mine) if k in per else 0 for k in keys}
        active = [k for k in keys if mine_d[k]]
        best = max(active, key=lambda k: mine_d[k])
        prev_d = sum(d for h in mine for b in (previous or {}).get(h) or [] for _e, _k, d in _gifts(b)) if previous is not None else None
        c = change(total, prev_d)
        low = STEPS[step].lower()
        v.tiles = [Tile("Diamonds", f"{total:,}", f"{c} on the period before" if c and c != "no change" else c, "sparkles", "warning"),
                   Tile("Estimated value", value,
                        f"{sum(per[k]['gifts'] for k in per):,} gifts from {len(who):,} gifters", "trending-up", "success"),
                   Tile(f"Best {low}", time.strftime({"day": "%a %d %b", "week": "from %d %b", "month": "%b %Y"}[step], time.localtime(best)),
                        f"{mine_d[best]:,} diamonds", "star", "warning"),
                   Tile(f"A usual {low}", f"{statistics.median(mine_d[k] for k in active):,.0f}", f"{len(active)} of {len(keys)} had gifts", "clock", "info")]
        said = bucket_name(best, step)
        said = "the w" + said[1:] if step == "week" else said
        v.answer = [f"{total:,} diamonds over {len(keys)} {low}s; the best was {said} with {mine_d[best]:,} ({_pct(mine_d[best], total)})."]
        half = len(active) // 2
        if half >= 2:
            a_, b_ = sum(mine_d[k] for k in active[:half]) / half, sum(mine_d[k] for k in active[-half:]) / half
            if a_ and abs(b_ - a_) / a_ >= 0.15:
                v.answer.append(f"Gifting is {'rising' if b_ > a_ else 'falling'}: {b_:,.0f} diamonds a {low} lately against {a_:,.0f} earlier in the period.")
        if who:
            k0, d0 = who.most_common(1)[0]
            v.answer.append(f"Top gifter: {name_of(users[k0])}, {d0:,} diamonds ({_pct(d0, total)} of the period).")
        v.chart = Chart("bars", [(time.strftime("%b %y" if step == "month" else ("%d %b" if step == "week" or i == 0 or time.localtime(k).tm_mday == 1 else "%d"),
                                        time.localtime(k)), mine_d[k]) for i, k in enumerate(keys[-60:])],
                        f"Diamonds by {low}, {whose}")
        t = Section(f"{STEPS[step]} by {low}, {whose}", [STEPS[step], "Lives", "Gifts", "Diamonds", "Estimated value", "Gifters", "Top gifter", "Their diamonds"])
        for k in reversed(keys):
            r = per.get(k)
            top = r["who"].most_common(1)[0] if r and r["who"] else None
            dv = money_by_currency([(val(h, r["host"][h]), rate_of(h)[1]) for h in mine if r["host"][h]]) if r and mine_d[k] else (f"{sym}{0.0:,.2f}" if one_sym else "–")
            t.rows.append([bucket_name(k, step), lives.get(k, 0), f"{r['gifts']:,}" if r else "0", f"{mine_d[k]:,}", dv,
                           len(r["who"]) if r else 0, name_of(r["users"][top[0]]) if top else "–", f"{top[1]:,}" if top else "–"])
            t.people.append(r["users"][top[0]] if top else None)
            t.when.append(None)
        v.tables.append(t)
        g = Section(f"Who gave, {whose}", ["Gifter", "Diamonds", "Share", f"{STEPS[step]}s they gave in", "Best " + low, "Diamonds then"])
        for k0, d0 in who.most_common(100):
            mine_steps = [(per[k]["who"][k0], k) for k in per if per[k]["who"].get(k0)]
            bd, bk = max(mine_steps)
            g.rows.append([name_of(users[k0]), f"{d0:,}", _pct(d0, total), f"{len(mine_steps)} of {len(active)}", bucket_name(bk, step), f"{bd:,}"])
            g.people.append(users[k0])
            g.when.append(None)
        v.tables.append(g)
    if len(hosts) > 1 or not total:  # every configured account, step by step and in total
        order = sorted(hosts, key=lambda h: -sum(per[k]["host"][h] for k in per))
        a = Section(f"Every account, {STEPS[step].lower()} by {STEPS[step].lower()} (diamonds)", [STEPS[step]] + ["@" + h for h in order] + ["All accounts"])
        for k in reversed(keys):
            r = per.get(k)
            a.rows.append([bucket_name(k, step)] + [f"{r['host'][h]:,}" if r else "0" for h in order] + [f"{sum(r['host'].values()):,}" if r else "0"])
            a.people.append(None)
            a.when.append(None)
        v.tables.append(a)
        every = sum(per[k]["host"][h] for k in per for h in hosts)
        s = Section("Every account, the whole period", ["Account", "Diamonds", "Estimated value", "Share of all accounts", "Gifts", "Gifters",
                                                        f"{STEPS[step]}s with gifts", "Against the period before"])
        for h in order:
            d = sum(per[k]["host"][h] for k in per)
            hg = [(k_, e) for t0, hh, k_, _d, e in gifts if hh == h]
            pd_ = sum(dd for b in (previous or {}).get(h) or [] for _e, _k, dd in _gifts(b)) if previous is not None else None
            r_, s_ = rate_of(h)
            s.rows.append(["@" + h, f"{d:,}", money(d, r_, s_), _pct(d, every), f"{sum(int(e.get('count') or 1) for _k, e in hg):,}",
                           len({k_ for k_, _e in hg if k_}), sum(1 for k in per if per[k]["host"][h]), change(d, pd_)])
            s.people.append(None)
            s.when.append(None)
        v.tables.append(s)
    v.note = ("Counted from the gifts this app saw while it was connected to each live, at the time each gift arrived. "
              "Money is the diamonds times each account's own value of a diamond.")
    return v


# -- reports ----------------------------------------------------------------------------------
def report_html(title: str, subtitle: str, views: list[View], sym: str = "$") -> str:
    """A one-page report: the given views, one after another, as a self-contained HTML page."""
    import html
    e = html.escape
    out = ["<!doctype html><html><head><meta charset='utf-8'><title>", e(title), "</title><style>",
           "body{font-family:Segoe UI,Arial,sans-serif;color:#1b1d26;margin:28px auto;max-width:860px;padding:0 18px;font-size:13px}",
           "h1{font-size:22px;margin:0}h2{font-size:15px;margin:22px 0 4px;border-top:1px solid #dde;padding-top:14px}",
           ".sub{color:#667;margin:2px 0 14px}.tiles{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}",
           ".tile{border:1px solid #dde;border-radius:8px;padding:8px 12px;min-width:120px}.tile b{font-size:17px;display:block}",
           ".tile span{color:#667;font-size:11px}ul{margin:6px 0 8px 18px;padding:0}",
           "table{border-collapse:collapse;width:100%;margin:6px 0 4px}th{font-size:10px;text-transform:uppercase;color:#667;text-align:left}",
           "td,th{padding:4px 8px;border-bottom:1px solid #e6e8f0}.note{color:#667;font-size:11px}",
           "</style></head><body><h1>", e(title), "</h1><div class='sub'>", e(subtitle), "</div>"]
    for v in views:
        if v.empty and not v.answer:
            continue
        out += ["<h2>", e(v.title), "</h2>"]
        if v.answer:
            out += ["<ul>"] + [f"<li>{e(a)}</li>" for a in v.answer] + ["</ul>"]
        if v.tiles:
            out += ["<div class='tiles'>"] + [f"<div class='tile'><span>{e(t.label)}</span><b>{e(t.value)}</b><span>{e(t.note)}</span></div>"
                                              for t in v.tiles] + ["</div>"]
        for sec in v.tables:
            if not sec.rows:
                continue
            out += [f"<div class='note'>{e(sec.title)}</div><table><tr>"] + [f"<th>{e(str(h))}</th>" for h in sec.headers] + ["</tr>"]
            for r in sec.rows[:25]:
                out += ["<tr>"] + [f"<td>{e(str(c))}</td>" for c in r] + ["</tr>"]
            out += ["</table>"]
            if len(sec.rows) > 25:
                out += [f"<div class='note'>and {len(sec.rows) - 25:,} more rows in the app</div>"]
        if v.note:
            out += [f"<div class='note'>{e(v.note)}</div>"]
    out += ["<p class='note'>Numbers cover what the app saw while it was connected; money is an estimate from diamonds.</p>",
            "</body></html>"]
    return "".join(out)


def year_cards(broadcasts: list[dict], year: int) -> list[dict]:
    """The year in a few share cards (card dicts for cards/ui): the numbers, the top gifters, the best live."""
    from . import cards
    bl = [b for b in _ordered(broadcasts) if time.localtime(b["start"]).tm_year == year]
    if not bl:
        return []
    h = headline(bl)
    out = [{"kind": "recap", "kicker": f"{year} IN REVIEW", "title": "What a year!", "sub": f"{h['lives']:,} lives · {_hours(h['seconds'])} live",
            "tiles": [("Lives", f"{h['lives']:,}"), ("Hours live", f"{h['seconds'] / 3600:,.0f}"), ("Diamonds", cards.short(h["diamonds"])),
                      ("Gifters", cards.short(h["gifters"])), ("Comments", cards.short(h["comments"])), ("New followers", cards.short(h["follows"]))],
            "count": h["diamonds"], "date": str(year)}]
    tot: Counter = Counter()
    users: dict[str, dict] = {}
    for b in bl:
        for r in (b.get("a") or {}).get("top_gifters") or []:
            tot[key_of(r)] += r["diamonds"]
            users[key_of(r)] = r
    if tot:
        out.append({"kind": "gifters", "kicker": f"TOP GIFTERS OF {year}", "title": "Thank you!", "sub": f"{len(tot):,} gifters · {h['diamonds']:,} diamonds",
                    "rows": [{"name": (users[k].get("nickname") or "").strip() or "@" + (users[k].get("handle") or "viewer"),
                              "handle": users[k].get("handle") or "", "value": int(d), "id": users[k].get("id") or ""}
                             for k, d in tot.most_common(5)], "unit": "diamonds", "date": str(year)})
    best = max(bl, key=lambda b: (b.get("a") or {}).get("peak_viewers") or 0)
    if (best.get("a") or {}).get("peak_viewers"):
        out.append({"kind": "milestone", "kicker": f"BIGGEST LIVE OF {year}", "title": "Biggest live!", "value": int(best["a"]["peak_viewers"]),
                    "unit": "watching at once", "sub": _date(best["start"]), "date": str(year)})
    return out
