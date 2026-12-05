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
from . import i18n
from .i18n import N_, ntr, tr

DAY = 86400.0
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


@dataclass
class Tile:
    label: str
    value: str
    note: str = ""
    icon: str = "chart"
    tone: str = "accent"
    # how the number stands: "success" (good), "warning", "danger" (bad), "info", "live" or "" (no judgement). The
    # card shows it as a coloured edge and number. Left empty, a note like "+12% on the period before" decides it.
    status: str = ""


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
    more: list[Chart] = field(default_factory=list)   # further charts, drawn after the first (a curve per post)
    # buttons a view brings, drawn under its answer: {"label", "tip", "copy": text to put on the clipboard} or
    # {"label", "tip", "run": name of one of ui/studio.py's actions, plus what it needs}
    actions: list[dict] = field(default_factory=list)

    @property
    def empty(self) -> bool:
        return not self.tiles and not any(t.rows for t in self.tables)


# -- periods ----------------------------------------------------------------------------------
# the names are marked for translation here and translated by whoever shows them: tr(name)
PERIODS = [("all", N_("All time")), ("7", N_("Last 7 days")), ("30", N_("Last 30 days")), ("90", N_("Last 90 days")),
           ("month", N_("This month")), ("last_month", N_("Last month")), ("year", N_("This year")), ("custom", N_("Custom dates…"))]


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


def _change(cur: float, prev: float | None) -> str:
    """change() before it is put into words: '+12%', 'new', 'no change' or '' (never translated: it is compared)."""
    if prev is None:
        return ""
    if not prev:
        return "new" if cur else ""
    d = (cur - prev) / prev * 100
    return f"{d:+.0f}%" if abs(d) >= 0.5 else "no change"


def change(cur: float, prev: float | None) -> str:
    """'+12%' against the earlier period, '' when there is nothing to compare with."""
    c = _change(cur, prev)
    if c == "new":
        return tr("new")  # i18n: in place of a percentage, when the period before had nothing
    return tr("no change") if c == "no change" else c


def _on_before(c: str) -> str:
    """A _change() as the small line under a number: '+12% on the period before'."""
    if c == "new":
        return tr("new on the period before")
    if c == "no change":
        return tr("no change")
    return tr("{c} on the period before", c=c) if c else c  # i18n: {c} is a percentage, "+12%"


def _date(ts: float) -> str:
    return i18n.strftime("%a %d %b", ts)


def _hours(seconds: float) -> str:
    s = int(seconds)
    if s >= 3600:
        return tr("{h}h {m}m", h=s // 3600, m=f"{s % 3600 // 60:02d}")  # i18n: a length of time, hours and minutes: 2h 05m
    return tr("{m}m", m=s // 60)  # i18n: a length of time in minutes: 45m


def money(diamonds: float, rate: float, sym: str) -> str:
    v = diamonds * rate
    return f"{sym}{i18n.fmt_num(v, 2)}" if abs(v) < 1000 else f"{sym}{i18n.fmt_num(v, 0)}"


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


KEPT = {"topics": "topics", "funnel": "people", "cohorts": "people", "followers_back": "people", "explore": "explore_facts"}  # view -> what it keeps per live


def prepare(b: dict, tab: str) -> None:
    """Work out now what the view `tab` keeps per live. For a helper thread, ahead of the view being shown:
    counting the words of every comment of a long live takes a moment, and that moment is the window's otherwise."""
    if tab == "topics":
        _memo(b, "topics", lambda: _live_topics(b))
    elif tab == "explore":
        from . import explore
        explore.facts_of(b)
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
    for field_, title in (("diamonds", N_("A record live: {cur} diamonds")), ("peak_viewers", N_("A record live: {cur} viewers at once"))):
        best = max(int((b.get("a") or {}).get(field_) or 0) for b in before)
        cur = int(a.get(field_) or 0)
        if cur > best > 0:
            out.append({"kind": "record_live", "title": tr(title, cur=i18n.fmt_int(cur)),
                        "body": tr("The best before was {best}.", best=i18n.fmt_int(best))})
    typical = statistics.median(int((b.get("a") or {}).get("diamonds") or 0) for b in before[-10:])
    cur = int(a.get("diamonds") or 0)
    if typical >= 100 and cur < typical * 0.4:
        out.append({"kind": "low_live", "title": tr("A quiet live: {cur} diamonds", cur=i18n.fmt_int(cur)),
                    "body": tr("Your usual is about {typical}.", typical=i18n.fmt_int(int(typical)))})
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
        out.append({"kind": "gifter_back", "title": tr("{name_of} is back", name_of=name_of(users[k])), "user": users[k],
                    "body": tr("Gave again after missing {missed} lives. {totals} diamonds before.", missed=missed, totals=i18n.fmt_int(totals[k]))})
    return out


# -- overview ---------------------------------------------------------------------------------
def overview(broadcasts: list[dict], previous: list[dict] | None, rate: float, sym: str) -> View:
    bl = _ordered(broadcasts)
    h = headline(bl)
    p = headline(previous) if previous is not None else None

    def ch(k: str) -> str:
        return _on_before(_change(h[k], p[k] if p else None))

    v = View("overview", tr("How are the lives going?"))
    if not bl:
        v.answer = [tr("No lives were saved in this period.")]
        return v
    v.tiles = [Tile(tr("Lives"), i18n.fmt_int(h['lives']), tr("{hours} live", hours=_hours(h['seconds'])), "radio", "live"),
               Tile(tr("Diamonds"), i18n.fmt_int(h['diamonds']), ch("diamonds"), "sparkles", "warning"),
               Tile(tr("Estimated value"), money(h["diamonds"], rate, sym), tr("at {sym}{rate:g} a diamond", sym=sym, rate=rate), "trending-up", "success"),
               Tile(tr("Gifters"), i18n.fmt_int(h['gifters']), ch("gifters"), "crown", "warning"),
               Tile(tr("Peak viewers"), i18n.fmt_int(h['peak']), tr("avg {avg_viewers}", avg_viewers=i18n.fmt_int(h['avg_viewers'])) if h["avg_viewers"] else "", "eye", "info"),
               Tile(tr("New follows"), i18n.fmt_int(h['follows']), ch("follows"), "user-plus", "live"),
               Tile(tr("Comments"), i18n.fmt_int(h['comments']), tr("{chatters} people", chatters=i18n.fmt_int(h['chatters'])), "message", "accent"),
               Tile(tr("Diamonds an hour"), i18n.fmt_num(h['diamonds_per_hour'], 0), change(h["diamonds_per_hour"], p["diamonds_per_hour"] if p else None),
                    "clock", "accent")]
    best = max(bl, key=lambda b: (b.get("a") or {}).get("diamonds") or 0)
    ba = best.get("a") or {}
    if ba.get("diamonds"):
        v.answer.append(tr("Best live: {date}, with {diamonds} diamonds from {gifters} gifters.", date=_date(best['start']), diamonds=i18n.fmt_int(ba['diamonds']), gifters=i18n.fmt_int(ba.get('gifters', 0))))
    tot: Counter = Counter()
    users: dict[str, dict] = {}
    for b in bl:
        for r in (b.get("a") or {}).get("top_gifters") or []:
            k = key_of(r)
            tot[k] += r["diamonds"]
            users[k] = r
    if tot:
        k, d = tot.most_common(1)[0]
        v.answer.append(tr("Top gifter: {name_of}, {d} diamonds ({pct} of the period).", name_of=name_of(users[k]), d=i18n.fmt_int(d), pct=_pct(d, h['diamonds'])))
        top5 = sum(x for _k, x in tot.most_common(5))
        if len(tot) >= 5:
            v.answer.append(tr("The top 5 gifters gave {pct} of all diamonds.", pct=_pct(top5, h['diamonds'])))
    if p and p["lives"]:
        c = _change(h["diamonds"], p["diamonds"])
        if c == "new":
            v.answer.append(tr("Diamonds are new against the period before ({diamonds} then, over {lives} lives).", diamonds=i18n.fmt_int(p['diamonds']), lives=p['lives']))
        elif c and c != "no change":
            # i18n: {c} is a percentage, "+12%"
            v.answer.append(tr("Diamonds are {c} against the period before ({diamonds} then, over {lives} lives).", c=c, diamonds=i18n.fmt_int(p['diamonds']), lives=p['lives']))
    for n in notable(bl):
        v.answer.append(tr("{title}. {body}", title=n['title'], body=n['body']))  # i18n: two sentences one after the other
    v.chart = Chart("bars", [(i18n.strftime("%d %b", b["start"]), (b.get("a") or {}).get("diamonds") or 0) for b in bl[-40:]],
                    tr("Diamonds per live"))
    t = Section(tr("Every live in the period"), [tr("Live"), tr("Length"), tr("Peak viewers"), tr("Diamonds"), tr("Gifters"), tr("Comments"), tr("New follows")])
    for b in reversed(bl):
        a = b.get("a") or {}
        t.rows.append([i18n.strftime("%a %d %b %Y, %H:%M", b["start"]), _hours(_dur(b)),
                       i18n.fmt_int(int(a.get('peak_viewers') or 0)) if a.get("peak_viewers") else "–", i18n.fmt_int(int(a.get('diamonds') or 0)),
                       a.get("gifters") or 0, i18n.fmt_int(int(a.get('comments') or 0)), a.get("follows") or 0])
        t.people.append(None)
        t.when.append(b["start"] + 1)
    v.tables = [t]
    return v


# -- goals ------------------------------------------------------------------------------------
_PACE = {  # one whole sentence for each goal and each state of it
    "diamonds": {
        "early": N_("Diamonds: {done} of {target} so far. It is too early in the month to say where it will end."),
        "reached": N_("Diamonds: goal reached, {done} of {target}."),
        "ahead": N_("Diamonds: {done} of {target} ({pct}), with {gone} of the month gone. At this rate the month ends near {proj}: on pace."),
        "behind": N_("Diamonds: {done} of {target} ({pct}), with {gone} of the month gone. At this rate the month ends near {proj}: behind.")},
    "followers": {
        "early": N_("Followers: {done} of {target} so far. It is too early in the month to say where it will end."),
        "reached": N_("Followers: goal reached, {done} of {target}."),
        "ahead": N_("Followers: {done} of {target} ({pct}), with {gone} of the month gone. At this rate the month ends near {proj}: on pace."),
        "behind": N_("Followers: {done} of {target} ({pct}), with {gone} of the month gone. At this rate the month ends near {proj}: behind.")},
}


def goals(month_lives: list[dict], target_diamonds: int, target_followers: int, followers_gained: int | None,
          now: float, rate: float, sym: str) -> View:
    """Pace against this month's targets."""
    start, end = month_start(now), month_start(now, 1)
    frac = min(1.0, max(0.001, (now - start) / (end - start)))
    days_left = max(0, int((end - now) // DAY))
    v = View("goals", tr("Am I on pace for this month's goal?"))
    done_d = sum(int((b.get("a") or {}).get("diamonds") or 0) for b in month_lives)
    lives = len(month_lives)
    if not target_diamonds and not target_followers:
        v.answer = [tr("No goal is set. Set a monthly diamond or follower target with the Goal button to see your pace here.")]
    per_live = done_d / lives if lives else 0.0

    def pace(done: float, target: int, unit: str) -> None:
        proj = done / frac
        text = _PACE[unit]
        if done < target and frac < 0.1:
            v.answer.append(tr(text["early"], done=i18n.fmt_num(done, 0), target=i18n.fmt_int(target)))
        elif done >= target:
            v.answer.append(tr(text["reached"], done=i18n.fmt_num(done, 0), target=i18n.fmt_int(target)))
        else:
            ahead = proj >= target
            v.answer.append(tr(text["ahead" if ahead else "behind"], done=i18n.fmt_num(done, 0), target=i18n.fmt_int(target),
                               pct=_pct(done, target), gone=_pct(frac, 1), proj=i18n.fmt_num(proj, 0)))
            if unit == "diamonds" and per_live > 0 and not ahead:
                need = (target - done) / per_live
                v.answer.append(tr("At your average of {per_live} diamonds a live, that is about {need} more lives in {days_left} days.", per_live=i18n.fmt_num(per_live, 0), need=i18n.fmt_num(need, 0), days_left=days_left))

    if target_diamonds:
        pace(done_d, target_diamonds, "diamonds")
        v.tiles += [Tile(tr("Diamonds this month"), i18n.fmt_int(done_d), tr("goal {target_diamonds}", target_diamonds=i18n.fmt_int(target_diamonds)), "sparkles", "warning"),
                    Tile(tr("Projected"), i18n.fmt_num(done_d / frac, 0), money(done_d / frac, rate, sym), "trending-up", "success")]
    if target_followers and followers_gained is not None:
        pace(max(0, followers_gained), target_followers, "followers")
        v.tiles += [Tile(tr("Followers gained"), ("+" if followers_gained >= 0 else "") + i18n.fmt_int(followers_gained), tr("goal {target_followers}", target_followers=i18n.fmt_int(target_followers)), "user-plus", "live")]
    v.tiles += [Tile(tr("Lives this month"), i18n.fmt_int(lives), ntr("{n} day left", "{n} days left", int(days_left)), "radio", "live"),
                Tile(tr("Average a live"), i18n.fmt_num(per_live, 0), tr("diamonds"), "gift", "warning")]
    run, pts = 0, []
    for b in _ordered(month_lives):
        run += int((b.get("a") or {}).get("diamonds") or 0)
        pts.append((b["start"], run))
    if len(pts) > 1:
        v.chart = Chart("line", pts, tr("Diamonds this month, running total"))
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
    v = View("lifecycle", tr("How long do gifters stay?"))
    if not lives:
        v.answer = [tr("No gifts were saved in this period.")]
        return v
    n = len(bl)
    t = Section(tr("Every gifter"), [tr("Gifter"), tr("Status"), tr("First gift"), tr("Last gift"), tr("Lives gifted"), tr("Days active"), tr("Diamonds"), tr("Best live")])
    spans, counts, active, stopped_after = [], [], 0, Counter()
    for k, rows in sorted(lives.items(), key=lambda kv: -sum(d for _i, d in kv[1])):
        first, last = bl[rows[0][0]]["start"], bl[rows[-1][0]]["start"]
        gone = n - 1 - rows[-1][0] >= absent
        new = len(rows) == 1 and not gone
        # i18n: what a gifter is now: gave for the first time lately / has stopped giving / still gives
        status = tr("New") if new else (tr("Stopped") if gone else tr("Active"))
        active += not gone
        if gone:
            stopped_after[min(len(rows), 6)] += 1
        spans.append((last - first) / DAY)
        counts.append(len(rows))
        t.rows.append([name_of(users[k]), status, _date(first), _date(last), len(rows), i18n.fmt_num((last - first) / DAY, 0),
                       i18n.fmt_int(sum(d for _i, d in rows)), i18n.fmt_int(max(d for _i, d in rows))])
        t.people.append(users[k])
        t.when.append(None)
    once = sum(1 for c in counts if c == 1)
    v.tiles = [Tile(tr("Gifters"), i18n.fmt_int(len(lives)), tr("{active} still active", active=i18n.fmt_int(active)), "crown", "warning"),
               Tile(tr("Gave in one live only"), _pct(once, len(counts)), ntr("{n} person", "{n} people", int(once)), "gift", "accent"),
               Tile(tr("Typical gifter"), tr("{median} lives", median=i18n.fmt_num(statistics.median(counts), 0)), tr("{median} days first to last", median=i18n.fmt_num(statistics.median(spans), 0)), "clock", "info"),
               Tile(tr("Longest"), ntr("{n} live", "{n} lives", int(max(counts))), ntr("{n} day", "{n} days", int(round(max(spans)))), "trending-up", "success")]
    med = statistics.median(counts)
    v.answer.append(ntr("{pct} of gifters gave in one live and not again; the typical gifter gives in {n} live.",
                        "{pct} of gifters gave in one live and not again; the typical gifter gives in {n} lives.",
                        med, n=i18n.fmt_num(med, 0), pct=_pct(once, len(counts))))
    if stopped_after:
        k, c = stopped_after.most_common(1)[0]
        if k == 6:
            v.answer.append(tr("Of those who stopped, most ({c}) stopped after 6 or more lives.", c=i18n.fmt_int(c)))
        else:
            v.answer.append(ntr("Of those who stopped, most ({c}) stopped after {n} live.",
                                "Of those who stopped, most ({c}) stopped after {n} lives.", k, c=i18n.fmt_int(c)))
    v.chart = Chart("bars", [(f"{i}" if i < 6 else "6+", sum(1 for c in counts if (c == i if i < 6 else c >= 6))) for i in range(1, 7)],
                    tr("Gifters by number of lives they gave in"))
    v.tables = [t]
    v.note = tr("'Stopped' means no gift in the last {absent} lives of the period.", absent=absent)
    return v


def win_back(broadcasts: list[dict], absent: int = 3) -> View:
    """Regular gifters who have gone missing, ranked by what they used to give."""
    bl = _ordered(broadcasts)
    lives, users = _gifter_lives(bl)
    n = len(bl)
    v = View("winback", tr("Who should I win back?"))
    t = Section(tr("Win-back list"), [tr("Gifter"), tr("Used to give"), tr("A live"), tr("Lives gifted"), tr("Last gift"), tr("Lives missed")])
    lost = 0
    for k, rows in sorted(lives.items(), key=lambda kv: -sum(d for _i, d in kv[1])):
        missed = n - 1 - rows[-1][0]
        if len(rows) < 2 or missed < absent:
            continue
        total = sum(d for _i, d in rows)
        lost += total / len(rows)
        t.rows.append([name_of(users[k]), i18n.fmt_int(total), i18n.fmt_num(total / len(rows), 0), len(rows), _date(bl[rows[-1][0]]["start"]), missed])
        t.people.append(users[k])
        t.when.append(None)
    if not t.rows:
        v.answer = [tr("Nobody who gave in two or more lives has missed the last {absent}.", absent=absent) if lives else tr("No gifts were saved in this period.")]
        return v
    v.tiles = [Tile(tr("To win back"), i18n.fmt_int(len(t.rows)), tr("regular gifters gone quiet"), "heart", "live"),
               Tile(tr("They gave, a live"), i18n.fmt_num(lost, 0), tr("diamonds, together"), "sparkles", "warning")]
    v.answer = [ntr("{n} regular gifter has missed the last {absent} lives or more. Together they used to give about {lost} diamonds a live.",
                    "{n} regular gifters have missed the last {absent} lives or more. Together they used to give about {lost} diamonds a live.",
                    len(t.rows), absent=absent, lost=i18n.fmt_num(lost, 0)),
                tr("First to greet by name when they return: {rows00}.", rows00=t.rows[0][0])]
    v.tables = [t]
    v.note = tr("Regular means they gave in two or more lives. On the computer, the three dots at the end of a row open that person's Gifter profile and more.")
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
    return " + ".join(f"{sym}{i18n.fmt_num(v, 0)}" if whole_over is not None and v >= whole_over else f"{sym}{i18n.fmt_num(v, 2)}"
                      for sym, v in by.items()) or "–"


def gift_timing(broadcasts: list[dict], bucket_min: int = 10) -> View:
    """Which part of a live earns most, and what was happening then."""
    bl = _ordered(broadcasts)
    v = View("timing", tr("When do the gifts come?"))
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
            # i18n: what was on at that minute of the live, in a table: a battle / a guest on screen
            minutes.append((d, ts, tr("battle") if _in(ts + 30, battles) else (tr("guest on screen") if _in(ts + 30, guests) else "")))
    if not total:
        v.answer = [tr("No gifts were saved in this period.")]
        return v
    avg = {i: statistics.fmean(vals) for i, vals in per_bucket.items() if len(vals) >= max(1, len(bl) // 4)}
    best = max(avg, key=lambda i: avg[i])
    v.tiles = [Tile(tr("Best part of a live"), tr("{best}-{best2} min", best=best * bucket_min, best2=(best + 1) * bucket_min), tr("{avg} diamonds on average", avg=i18n.fmt_num(avg[best], 0)), "clock", "accent"),
               Tile(tr("During battles"), _pct(ctx["battle"], total), tr("{battle} diamonds", battle=i18n.fmt_int(ctx['battle'])), "sparkles", "warning"),
               Tile(tr("With a guest on screen"), _pct(ctx["guest"], total), tr("{guest} diamonds", guest=i18n.fmt_int(ctx['guest'])), "user-plus", "info"),
               Tile(tr("Otherwise"), _pct(ctx["plain"], total), tr("{plain} diamonds", plain=i18n.fmt_int(ctx['plain'])), "gift", "accent")]
    v.answer = [tr("Gifts peak {best} to {best2} minutes into a live, at {avg} diamonds on average.", best=best * bucket_min, best2=(best + 1) * bucket_min, avg=i18n.fmt_num(avg[best], 0)),
                tr("{pct} of diamonds came during battles and {pct2} with a guest on screen.", pct=_pct(ctx['battle'], total), pct2=_pct(ctx['guest'], total))]
    v.chart = Chart("bars", [(f"{i * bucket_min}", round(avg[i])) for i in sorted(avg)][:36], tr("Average diamonds by minutes into the live ({bucket_min}-minute steps)", bucket_min=bucket_min))
    t = Section(tr("The biggest minutes"), [tr("When"), tr("Into the live"), tr("Diamonds"), tr("What was on")])
    lookup = {b["start"]: b for b in bl}
    for d, ts, what in sorted(minutes, reverse=True)[:40]:
        start = max(s for s in lookup if s <= ts)
        t.rows.append([i18n.strftime("%a %d %b %H:%M", ts), clock(ts - start), i18n.fmt_int(d), what])
        t.people.append(None)
        t.when.append(ts)
    v.tables = [t]
    return v


def battle_economics(broadcasts: list[dict]) -> View:
    """What battles are worth: diamonds a minute in and out of them, by opponent, and who only gives in battles."""
    bl = _ordered(broadcasts)
    v = View("battles", tr("What are battles worth?"))
    in_d = out_d = 0
    in_s = out_s = 0.0
    opp: dict[str, dict] = {}
    g_in: Counter = Counter()
    g_out: Counter = Counter()
    users: dict[str, dict] = {}
    n_battles = won = lost = 0
    nobody = tr("another host")  # an opponent whose name was not seen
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
            r = opp.setdefault(x.get("opponent") or nobody, {"n": 0, "won": 0, "diamonds": 0, "seconds": 0.0, "start": x["start"]})
            r["n"] += 1
            r["won"] += x.get("result") == "won"
            r["seconds"] += max(0.0, x["end"] - x["start"])
        for e, k, d in _gifts(b):
            hit = next((x for x in bts if in_battle(e["ts"], [x])), None)
            if hit:
                in_d += d
                opp[hit.get("opponent") or nobody]["diamonds"] += d
                g_in[k] += d
            else:
                out_d += d
                g_out[k] += d
            if k:
                users[k] = _user(e)
    if not n_battles:
        v.answer = [tr("No battles were saved in this period.")]
        return v
    rin, rout = (in_d / (in_s / 60) if in_s else 0.0), (out_d / (out_s / 60) if out_s else 0.0)
    v.tiles = [Tile(tr("Battles"), i18n.fmt_int(n_battles), tr("{won} won · {lost} lost", won=won, lost=lost), "sparkles", "warning"),
               Tile(tr("In a battle"), i18n.fmt_num(rin, 0), tr("diamonds a minute"), "trending-up", "success"),
               Tile(tr("Outside battles"), i18n.fmt_num(rout, 0), tr("diamonds a minute"), "clock", "accent"),
               Tile(tr("Share of diamonds"), _pct(in_d, in_d + out_d), tr("in {pct} of the time", pct=_pct(in_s, in_s + out_s)), "gift", "warning")]
    if rout > 0:
        v.answer.append(tr("A battle minute brings {rin} times the diamonds of an ordinary minute ({rin2} against {rout}).", rin=i18n.fmt_num(rin / rout, 1), rin2=i18n.fmt_num(rin, 0), rout=i18n.fmt_num(rout, 0)))
    v.answer.append(tr("{pct} of diamonds came in battles, which took {pct2} of the time live.", pct=_pct(in_d, in_d + out_d), pct2=_pct(in_s, in_s + out_s)))
    t = Section(tr("By opponent"), [tr("Against"), tr("Battles"), tr("Won"), tr("Diamonds in this room"), tr("A battle"), tr("A minute")])
    for name, r in sorted(opp.items(), key=lambda kv: -kv[1]["diamonds"]):
        t.rows.append([name, r["n"], r["won"], i18n.fmt_int(r['diamonds']), i18n.fmt_num(r['diamonds'] / r['n'], 0),
                       i18n.fmt_num(r['diamonds'] / (r['seconds'] / 60), 0) if r["seconds"] else "–"])
        t.people.append(None)
        t.when.append(r["start"] + 5)
    only = Section(tr("Gifters who give only in battles"), [tr("Gifter"), tr("In battles"), tr("Outside")])
    for k, d in g_in.most_common():
        if k and g_out.get(k, 0) == 0 and d > 0:
            only.rows.append([name_of(users[k]), i18n.fmt_int(d), "0"])
            only.people.append(users[k])
    if t.rows:
        v.answer.append(ntr("Most gifting came against {name}: {diamonds} diamonds over {n} battle.",
                            "Most gifting came against {name}: {diamonds} diamonds over {n} battles.",
                            t.rows[0][1], name=t.rows[0][0], diamonds=t.rows[0][3]))
    if only.rows:
        v.answer.append(ntr("{n} gifter gave only during battles.", "{n} gifters gave only during battles.", len(only.rows)))
    v.chart = Chart("bars", [(tr("In battles"), round(rin)), (tr("Outside"), round(rout))], tr("Diamonds a minute"))
    v.tables = [t, only]
    v.note = tr("Diamonds are those given in this room. The other host's room is not seen.")
    return v


# -- audience ---------------------------------------------------------------------------------
def cohorts(broadcasts: list[dict], weeks: int = 4) -> View:
    """Of the people first seen in a week, how many came back in the weeks after."""
    bl = _ordered(broadcasts)
    v = View("cohorts", tr("Do people come back?"))
    if not bl:
        v.answer = [tr("No lives were saved in this period.")]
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
    t = Section(tr("By the week people were first seen"), [tr("First seen in the week of"), tr("People")] + [tr("Back week +{i}", i=i) for i in range(1, weeks + 1)])  # i18n: a heading: how many came back 1, 2, 3 weeks later
    rates = defaultdict(list)
    for w in sorted(by_first):
        group = by_first[w]
        row = [i18n.strftime("%d %b %Y", origin + w * 7 * DAY), len(group)]
        for i in range(1, weeks + 1):
            if w + i > last_week:
                row.append("")
            else:
                back = sum(1 for ws in group if w + i in ws)
                row.append(_pct(back, len(group)))
                rates[i].append(back / len(group))
        t.rows.append(row)
    if not rates:
        v.answer = [tr("This needs lives in at least two different weeks. Come back after next week's lives.")]
        v.tables = [t]
        return v
    r1 = statistics.fmean(rates[1])
    regulars = sum(1 for ws in seen.values() if len(ws) >= 3)
    v.tiles = [Tile(tr("People seen"), i18n.fmt_int(len(seen)), tr("by name, in the period"), "users", "info"),
               Tile(tr("Back the next week"), _pct(r1, 1), tr("on average"), "trending-up", "success"),
               Tile(tr("Seen in 3 or more weeks"), i18n.fmt_int(regulars), tr("{pct} of everyone", pct=_pct(regulars, len(seen))), "heart", "live")]
    v.answer = [tr("On average {pct} of the people first seen in a week are back the week after.", pct=_pct(r1, 1))]
    if len(rates[1]) >= 4:
        early, late = statistics.fmean(rates[1][: len(rates[1]) // 2]), statistics.fmean(rates[1][len(rates[1]) // 2:])
        if late > early * 1.1:
            v.answer.append(tr("That is rising: {early} in the earlier weeks, {late} in the later ones.", early=_pct(early, 1), late=_pct(late, 1)))
        elif late < early * 0.9:
            v.answer.append(tr("That is falling: {early} in the earlier weeks, {late} in the later ones.", early=_pct(early, 1), late=_pct(late, 1)))
        else:
            v.answer.append(tr("That is steady: {early} in the earlier weeks, {late} in the later ones.", early=_pct(early, 1), late=_pct(late, 1)))
    v.chart = Chart("bars", [(f"+{i}", round(statistics.fmean(rates[i]) * 100)) for i in sorted(rates)], tr("People back, % by weeks after they were first seen"))
    v.tables = [t]
    v.note = tr("Counts people seen by name: chatters, gifters, followers, likers, and silent viewers where the app saved them.")
    return v


def funnel(broadcasts: list[dict]) -> View:
    """Seen, chatted, followed, gifted: per live and on average."""
    bl = _ordered(broadcasts)
    v = View("funnel", tr("How many viewers take part?"))
    t = Section(tr("Every live"), [tr("Live"), tr("Seen by name"), tr("Chatted"), tr("Followed"), tr("Gifted"), tr("Chat rate"), tr("Gift rate")])
    rows = []
    for b in bl:
        a = b.get("a") or {}
        seen = len(_people(b))
        if not seen:
            continue
        rows.append((b, seen, int(a.get("chatters") or 0), int(a.get("follows") or 0), int(a.get("gifters") or 0)))
    if not rows:
        v.answer = [tr("No lives with named viewers were saved in this period.")]
        return v
    for b, seen, chat, fol, gift in reversed(rows):
        t.rows.append([i18n.strftime("%a %d %b %Y, %H:%M", b["start"]), i18n.fmt_int(seen), i18n.fmt_int(chat), i18n.fmt_int(fol), i18n.fmt_int(gift),
                       _pct(chat, seen), _pct(gift, seen)])
        t.people.append(None)
        t.when.append(b["start"] + 1)
    S, C, F, G = (sum(r[i] for r in rows) for i in (1, 2, 3, 4))
    last = rows[-1]
    v.tiles = [Tile(tr("Seen by name"), i18n.fmt_int(S), tr("over {count} lives", count=len(rows)), "users", "info"),
               Tile(tr("Chatted"), _pct(C, S), i18n.fmt_int(C), "message", "accent"),
               Tile(tr("Followed"), _pct(F, S), i18n.fmt_int(F), "user-plus", "live"),
               Tile(tr("Gifted"), _pct(G, S), i18n.fmt_int(G), "gift", "warning")]
    v.answer = [tr("Of every 100 people seen, {c} chat, {f} follow and {g} gift.", c=i18n.fmt_num(C / S * 100, 0), f=i18n.fmt_num(F / S * 100, 0), g=i18n.fmt_num(G / S * 100, 0))]
    lg, avg_g = last[4] / last[1], G / S
    if len(rows) >= 3:
        v.answer.append(tr("The latest live turned {pct} of viewers into gifters, against your average of {pct2}.", pct=_pct(lg, 1), pct2=_pct(avg_g, 1)))
    v.chart = Chart("bars", [(tr("Seen"), S), (tr("Chatted"), C), (tr("Followed"), F), (tr("Gifted"), G)], tr("People at each step"))
    v.tables = [t]
    v.note = tr("Seen by name covers people TikTok named to the app. Silent viewers are counted only in lives saved since version 1.5.0.")
    return v


def follower_quality(broadcasts: list[dict]) -> View:
    """Of the people who followed during a live, how many were seen in a later live."""
    bl = _ordered(broadcasts)
    v = View("followers_back", tr("Do new followers come back?"))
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
    t = Section(tr("By live"), [tr("Live"), tr("Followed during it"), tr("Seen in a later live"), tr("Came back")])
    tot = back = 0
    for i, b in enumerate(bl[:-1]):
        new = _follow_keys(b)
        if not new:
            continue
        r = came_back[i]
        tot += len(new)
        back += r
        t.rows.append([i18n.strftime("%a %d %b %Y, %H:%M", b["start"]), len(new), r, _pct(r, len(new))])
        t.people.append(None)
        t.when.append(b["start"] + 1)
    if not tot:
        v.answer = [tr("No follows during a live were saved in this period, or there is no later live to compare with yet.")]
        return v
    t.rows.reverse()
    t.when.reverse()
    v.tiles = [Tile(tr("Followed during a live"), i18n.fmt_int(tot), "", "user-plus", "live"),
               Tile(tr("Seen again later"), _pct(back, tot), ntr("{n} person", "{n} people", int(back)), "trending-up", "success")]
    v.answer = [tr("{pct} of the people who followed during a live were seen in a later one.", pct=_pct(back, tot))]
    v.tables = [t]
    v.note = tr("The newest live is left out: nobody has had the chance to come back after it yet.")
    return v


def shared_audience(overlap: list[dict], me: str = "") -> View:
    """Which other watched hosts your people also turn up for. overlap: hostkit.audience_overlap()."""
    v = View("shared", tr("Who else do my viewers watch?"))
    t = Section(tr("Shared audience between watched hosts"), [tr("Host"), tr("Also seen with"), tr("Shared chatters"), tr("Shared gifters"), tr("Overlap")])
    for r in overlap:
        a, b = r.get("a") or r.get("host_a") or "", r.get("b") or r.get("host_b") or ""
        if me and me.lower() not in (a.lower(), b.lower()):
            continue
        if me and b.lower() == me.lower():
            a, b = b, a
        t.rows.append(["@" + a, "@" + b, r.get("shared_chatters", 0), r.get("shared_gifters", 0),
                       f"{r.get('overlap_pct', 0):.0f}%"])
    if not t.rows:
        v.answer = [tr("No shared viewers were found. This compares the hosts you watch, so it needs saved lives from at least two of them.")]
        return v
    v.answer = [tr("The biggest overlap is with {rows01}: {rows02} shared chatters and {rows03} shared gifters.", rows01=t.rows[0][1], rows02=t.rows[0][2], rows03=t.rows[0][3])]
    v.tables = [t]
    v.note = tr("Only hosts watched in this app can be compared.")
    return v


# -- content and schedule -----------------------------------------------------------------------
def repeat(broadcasts: list[dict]) -> View:
    """Which kind of live pays: by day, hour, length, and whether there was a battle or a guest."""
    bl = [b for b in _ordered(broadcasts) if _dur(b) >= 300]
    v = View("repeat", tr("What should I repeat?"))
    if len(bl) < 3:
        v.answer = [tr("This needs at least three saved lives of five minutes or more.")]
        return v

    def band_len(b: dict) -> str:
        m = _dur(b) / 60
        return tr("Under 30 min") if m < 30 else (tr("30 to 60 min") if m < 60 else (tr("1 to 2 hours") if m < 120 else tr("Over 2 hours")))

    def band_hour(b: dict) -> str:
        h = time.localtime(b["start"]).tm_hour
        return tr("Morning (06-12)") if 6 <= h < 12 else (tr("Afternoon (12-18)") if 12 <= h < 18 else (tr("Evening (18-24)") if h >= 18 else tr("Night (00-06)")))

    days, days_short, day_name = i18n.weekday_names(), i18n.weekday_names(True), tr("Day")
    # i18n: Day, Time of day, Length, Battle, Guest: what a kind of live is sorted by, in the column "What"
    factors = [(day_name, lambda b: days[time.localtime(b["start"]).tm_wday]), (tr("Time of day"), band_hour), (tr("Length"), band_len),
               (tr("Battle"), lambda b: tr("With a battle") if battles_from_events(b.get("events") or []) else tr("No battle")),
               (tr("Guest"), lambda b: tr("With a guest on screen") if _spans(b)[1] else tr("No guest"))]
    t = Section(tr("Kinds of live, best first"), [tr("What"), tr("Kind"), tr("Lives"), tr("Diamonds an hour"), tr("New follows an hour"), tr("Peak viewers")])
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
        t.rows.append([name, kind, n, i18n.fmt_num(dph, 0), i18n.fmt_num(fph, 1), i18n.fmt_num(pk, 0)])
    solid = [r for r in all_rows if r[3] >= 2]
    if solid:
        best = solid[0]
        v.answer.append(tr("Your strongest pattern: {best2} ({best1}), at {best0} diamonds an hour over {best3} lives. Your overall rate is {overall}.", best2=best[2].lower(), best1=best[1].lower(), best0=i18n.fmt_num(best[0], 0), best3=best[3], overall=i18n.fmt_num(overall, 0)))
        worst = solid[-1]
        if worst is not best and worst[0] < overall * 0.7:
            v.answer.append(tr("Weakest: {worst2}, at {worst0} an hour over {worst3} lives.", worst2=worst[2].lower(), worst0=i18n.fmt_num(worst[0], 0), worst3=worst[3]))
    v.tiles = [Tile(tr("Lives compared"), i18n.fmt_int(len(bl)), "", "radio", "live"), Tile(tr("Overall"), i18n.fmt_num(overall, 0), tr("diamonds an hour"), "sparkles", "warning")]
    day = [(days_short[i], round(next((r[0] for r in all_rows if r[1] == day_name and r[2] == d), 0))) for i, d in enumerate(days)]
    v.chart = Chart("bars", day, tr("Diamonds an hour by day of the week"))
    v.tables = [t]
    v.note = tr("A kind seen in only one live is listed but not used for the advice above. These are patterns in your past lives, not causes.")
    return v


def length_curve(broadcasts: list[dict], bucket_min: int = 10, min_lives: int = 2, tail_pct: float = 40.0) -> View:
    """How diamonds and viewers hold up as a live goes on, and where it stops paying.
    min_lives: a stretch is judged once this many lives lasted that long. tail_pct: 'tailed off'
    means the rate stays under this share of the best stretch."""
    bl = _ordered(broadcasts)
    v = View("length", tr("How long should a live be?"))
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
        v.answer = [tr("This needs several lives of half an hour or more.")]
        return v
    rate = {i: statistics.fmean(d_at[i]) for i in keys}
    peak_i = max(rate, key=lambda i: rate[i])
    tail = max(0.01, min(0.95, tail_pct / 100.0))
    cut = next((i for i in keys if i > peak_i and rate[i] < rate[peak_i] * tail
                and all(rate[j] < rate[peak_i] * min(0.99, tail + 0.1) for j in keys if j >= i)), None)
    typical = statistics.median(_dur(b) for b in bl) / 60
    v.tiles = [Tile(tr("Typical live"), tr("{typical} min", typical=i18n.fmt_num(typical, 0)), tr("over {count} lives", count=len(bl)), "clock", "accent"),
               Tile(tr("Best stretch"), tr("{peak_i}-{peak_i2} min", peak_i=peak_i * bucket_min, peak_i2=(peak_i + 1) * bucket_min), tr("{rate} diamonds a minute", rate=i18n.fmt_num(rate[peak_i], 1)), "sparkles", "warning")]
    v.answer = [tr("Diamonds a minute are highest {peak_i} to {peak_i2} minutes in, at {rate}.", peak_i=peak_i * bucket_min, peak_i2=(peak_i + 1) * bucket_min, rate=i18n.fmt_num(rate[peak_i], 1))]
    if cut is not None:
        v.answer.append(tr("After about {cut} minutes the rate stays under {tail_pct:g}% of that. Lives longer than this have earned little in the extra time.", cut=cut * bucket_min, tail_pct=tail_pct))
        v.tiles.append(Tile(tr("Pays until about"), tr("{cut} min", cut=cut * bucket_min), tr("then under {tail_pct:g}% of the best rate", tail_pct=tail_pct), "trending-up", "success"))
    else:
        v.answer.append(tr("The rate does not fall away within the lengths you usually go live for: longer lives have kept paying."))
    v.chart = Chart("bars", [(f"{i * bucket_min}", round(rate[i], 1)) for i in keys][:40], tr("Diamonds a minute by minutes into the live ({bucket_min}-minute steps)", bucket_min=bucket_min))
    t = Section(tr("Through a live"), [tr("Minutes in"), tr("Diamonds a minute"), tr("Viewers"), tr("Lives that got this far")])
    for i in keys:
        t.rows.append([f"{i * bucket_min}-{(i + 1) * bucket_min}", i18n.fmt_num(rate[i], 1), i18n.fmt_num(statistics.fmean(v_at[i]), 0) if v_at.get(i) else "–", len(d_at[i])])
    v.tables = [t]
    v.note = tr("A stretch is shown when at least {need} lives lasted that long.", need=need)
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
    v = View("topics", tr("What do people talk about?"))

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
        v.answer = [tr("No chat was saved in this period.")]
        return v
    before = count(previous)[0] if previous else Counter()
    t = Section(tr("Words used most"), [tr("Word"), tr("Comments with it"), tr("Share of chat"), tr("Against the period before")])
    for w, c in most(words, top):
        t.rows.append([w, c, _pct(c, n), change(c, before.get(w)) if previous else ""])
    q = Section(tr("Questions asked"), [tr("Question"), tr("Times asked"), tr("First asked by"), tr("When")])
    for text, c in most(qs, top):
        ts, u = where[text]
        q.rows.append([text + "?", c, name_of(u), i18n.strftime("%a %d %b %H:%M", ts)])
        q.people.append(u)
        q.when.append(ts)
    v.tiles = [Tile(tr("Comments read"), i18n.fmt_int(n), "", "message", "accent"), Tile(tr("Questions"), i18n.fmt_int(sum(qs.values())), tr("{count} different", count=i18n.fmt_int(len(qs))), "search", "info")]
    if words:
        tops = ", ".join(w for w, _c in most(words, 5))
        v.answer.append(tr("Most used words: {tops}.", tops=tops))
    if qs:
        text, c = most(qs, 1)[0]
        v.answer.append(ntr('Most asked: "{text}?" ({n} time).', 'Most asked: "{text}?" ({n} times).', c, text=text))
    rising = [(w, c) for w, c in most(words, 200) if previous and c >= 5 and c > before.get(w, 0) * 2]
    if rising:
        v.answer.append(tr("New or rising against the period before: {words}.", words=", ".join(w for w, _c in rising[:5])))
    v.chart = Chart("bars", [(w, c) for w, c in most(words, 12)], tr("Comments containing each word"))
    v.tables = [t, q]
    v.note = tr("Plain word counts in any language, leaving out a short list of common words. Emoji and numbers are not counted.")
    return v


# -- several hosts side by side ------------------------------------------------------------------
HOST_MEASURES = {"lives": 1, "hours": 2, "diamonds": 3, "value": 4, "rate": 5, "gifters": 6, "peak": 7, "follows": 8}


def compare_hosts(by_host: dict[str, list[dict]], rate_of, previous: dict[str, list[dict]] | None = None,
                  measures: list[str] | None = None) -> View:
    """One row per host on the same measures. rate_of(handle) -> (rate, symbol).
    measures: which columns to keep (keys of HOST_MEASURES); None or empty keeps them all."""
    v = View("hosts", tr("How do my hosts compare?"))
    t = Section(tr("Hosts side by side"), [tr("Host"), tr("Lives"), tr("Hours live"), tr("Diamonds"), tr("Estimated value"), tr("Diamonds an hour"), tr("Gifters"),
                                       tr("Peak viewers"), tr("New follows"), tr("Diamonds against the period before")])
    rows = []
    per_hour: dict[str, float] = {}
    for handle, bl in by_host.items():
        if not bl:
            continue
        h = headline(bl)
        p = headline(previous[handle]) if previous and previous.get(handle) else None
        rate, sym = rate_of(handle)
        per_hour["@" + handle] = float(f"{h['diamonds_per_hour']:.0f}")  # the number the table shows, kept as a number
        rows.append((h["diamonds"], ["@" + handle, h["lives"], i18n.fmt_num(h['seconds'] / 3600, 1), i18n.fmt_int(h['diamonds']), money(h["diamonds"], rate, sym),
                                     i18n.fmt_num(h['diamonds_per_hour'], 0), i18n.fmt_int(h['gifters']), i18n.fmt_int(h['peak']), i18n.fmt_int(h['follows']),
                                     change(h["diamonds"], p["diamonds"] if p else None)]))
    rows.sort(key=lambda r: -r[0])
    t.rows = [r for _d, r in rows]
    if not rows:
        v.answer = [tr("No lives were saved for any host in this period.")]
        return v
    total = sum(d for d, _r in rows)
    v.tiles = [Tile(tr("Hosts"), i18n.fmt_int(len(rows)), tr("with saved lives"), "users", "info"), Tile(tr("Diamonds, all hosts"), i18n.fmt_int(total), "", "sparkles", "warning")]
    v.answer = [tr("{rows010} leads with {rows013} diamonds ({pct} of all hosts).", rows010=rows[0][1][0], rows013=rows[0][1][3], pct=_pct(rows[0][0], total))]
    if len(rows) > 1:
        best_rate = max(rows, key=lambda r: per_hour[r[1][0]])
        v.answer.append(tr("Best rate: {best_rate10}, at {best_rate15} diamonds an hour.", best_rate10=best_rate[1][0], best_rate15=best_rate[1][5]))
    v.chart = Chart("bars", [(r[0], d) for d, r in rows[:20]], tr("Diamonds by host"))
    keep = [HOST_MEASURES[m] for m in (measures or []) if m in HOST_MEASURES]
    if keep:  # only the measures asked for, in the usual order, with the host and the change kept
        cols = [0] + sorted(set(keep)) + [9]
        t.headers = [t.headers[i] for i in cols]
        t.rows = [[r[i] for i in cols] for r in t.rows]
    v.tables = [t]
    return v


# -- gifting over a period, for one account and for all of them ---------------------------------
STEPS = {"day": N_("Day"), "week": N_("Week"), "month": N_("Month")}   # names: tr() where shown
_STEP_TEXT = {  # every text that names the step, as a whole text for each step
    "day": {"best": N_("Best day"), "usual": N_("A usual day"),
            "over": N_("{total} diamonds over {count} days; the best was {said} with {best} ({pct})."),
            "rising": N_("Gifting is rising: {now} diamonds a day lately against {then} earlier in the period."),
            "falling": N_("Gifting is falling: {now} diamonds a day lately against {then} earlier in the period."),
            "chart": N_("Diamonds by day, {whose}"), "table": N_("Day by day, {whose}"), "gave_in": N_("Days they gave in"),
            "with_gifts": N_("Days with gifts"), "every": N_("Every account, day by day (diamonds)")},
    "week": {"best": N_("Best week"), "usual": N_("A usual week"),
             "over": N_("{total} diamonds over {count} weeks; the best was the week of {said} with {best} ({pct})."),
             "rising": N_("Gifting is rising: {now} diamonds a week lately against {then} earlier in the period."),
             "falling": N_("Gifting is falling: {now} diamonds a week lately against {then} earlier in the period."),
             "chart": N_("Diamonds by week, {whose}"), "table": N_("Week by week, {whose}"), "gave_in": N_("Weeks they gave in"),
             "with_gifts": N_("Weeks with gifts"), "every": N_("Every account, week by week (diamonds)")},
    "month": {"best": N_("Best month"), "usual": N_("A usual month"),
              "over": N_("{total} diamonds over {count} months; the best was {said} with {best} ({pct})."),
              "rising": N_("Gifting is rising: {now} diamonds a month lately against {then} earlier in the period."),
              "falling": N_("Gifting is falling: {now} diamonds a month lately against {then} earlier in the period."),
              "chart": N_("Diamonds by month, {whose}"), "table": N_("Month by month, {whose}"), "gave_in": N_("Months they gave in"),
              "with_gifts": N_("Months with gifts"), "every": N_("Every account, month by month (diamonds)")},
}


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
        return i18n.strftime("%b %Y", lt)
    if step == "week":
        return tr("Week of {date}", date=i18n.strftime("%d %b %Y", lt))
    return i18n.strftime("%a %d %b %Y", lt)


def _next_bucket(ts: float, step: str) -> float:
    return month_start(ts, 1) if step == "month" else bucket_of(ts + (7 if step == "week" else 1) * DAY + 7200, step)


def gifting(by_host: dict[str, list[dict]], me: str, start: float, end: float, rate_of,
            previous: dict[str, list[dict]] | None = None, step: str = "") -> View:
    """Gifting over the period: step by step for the account on the bar (me, or '' for all accounts
    together), the same steps with one column per account, each account's total, and who gave.
    by_host: handle -> its lives in the period. rate_of(handle) -> (rate, symbol)."""
    hosts = [h for h in by_host if by_host[h]]
    mine = [me] if me else hosts
    whose = "@" + me if me else tr("all accounts")
    # i18n: {whose} is a @username or the words "all accounts"
    v = View("giving", tr("How has gifting gone over the period, for {whose}?", whose=whose))
    # only gifts that arrived inside the period: a live that runs past midnight on the last day (or began
    # before the first) is split at the edge, so the steps and totals here match the period on the bar
    gifts = [(e["ts"], h, k, d, e) for h in hosts for b in by_host[h] for e, k, d in _gifts(b)
             if (not start or e["ts"] >= start) and (not end or e["ts"] < end)]
    if not any(d for _t, h, _k, d, _e in gifts if h in mine):
        v.answer = [tr("No gifts were saved in this period.")]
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
        text = _STEP_TEXT[step]
        best_when = (i18n.strftime("%a %d %b", best) if step == "day" else
                     tr("from {date}", date=i18n.strftime("%d %b", best)) if step == "week" else i18n.strftime("%b %Y", best))
        v.tiles = [Tile(tr("Diamonds"), i18n.fmt_int(total), _on_before(_change(total, prev_d)), "sparkles", "warning"),
                   Tile(tr("Estimated value"), value,
                        tr("{gifts} gifts from {gifters} gifters", gifts=i18n.fmt_int(sum(per[k]['gifts'] for k in per)), gifters=i18n.fmt_int(len(who))),
                        "trending-up", "success"),
                   Tile(tr(text["best"]), best_when,
                        tr("{mine_d} diamonds", mine_d=i18n.fmt_int(mine_d[best])), "star", "warning"),
                   Tile(tr(text["usual"]), i18n.fmt_num(statistics.median(mine_d[k] for k in active), 0), tr("{count} of {count2} had gifts", count=len(active), count2=len(keys)), "clock", "info")]
        said = i18n.strftime("%d %b %Y", best) if step == "week" else bucket_name(best, step)
        v.answer = [tr(text["over"], total=i18n.fmt_int(total), count=len(keys), said=said, best=i18n.fmt_int(mine_d[best]), pct=_pct(mine_d[best], total))]
        half = len(active) // 2
        if half >= 2:
            a_, b_ = sum(mine_d[k] for k in active[:half]) / half, sum(mine_d[k] for k in active[-half:]) / half
            if a_ and abs(b_ - a_) / a_ >= 0.15:
                v.answer.append(tr(text["rising" if b_ > a_ else "falling"], now=i18n.fmt_num(b_, 0), then=i18n.fmt_num(a_, 0)))
        if who:
            k0, d0 = who.most_common(1)[0]
            v.answer.append(tr("Top gifter: {name_of}, {d0} diamonds ({pct} of the period).", name_of=name_of(users[k0]), d0=i18n.fmt_int(d0), pct=_pct(d0, total)))
        v.chart = Chart("bars", [(i18n.strftime("%b %y" if step == "month" else ("%d %b" if step == "week" or i == 0 or time.localtime(k).tm_mday == 1 else "%d"),
                                                k), mine_d[k]) for i, k in enumerate(keys[-60:])],
                        tr(text["chart"], whose=whose))
        t = Section(tr(text["table"], whose=whose), [tr(STEPS[step]), tr("Lives"), tr("Gifts"), tr("Diamonds"), tr("Estimated value"), tr("Gifters"), tr("Top gifter"), tr("Their diamonds")])
        for k in reversed(keys):
            r = per.get(k)
            top = r["who"].most_common(1)[0] if r and r["who"] else None
            dv = money_by_currency([(val(h, r["host"][h]), rate_of(h)[1]) for h in mine if r["host"][h]]) if r and mine_d[k] else (f"{sym}{i18n.fmt_num(0.0, 2)}" if one_sym else "–")
            t.rows.append([bucket_name(k, step), lives.get(k, 0), i18n.fmt_int(r['gifts']) if r else "0", i18n.fmt_int(mine_d[k]), dv,
                           len(r["who"]) if r else 0, name_of(r["users"][top[0]]) if top else "–", i18n.fmt_int(top[1]) if top else "–"])
            t.people.append(r["users"][top[0]] if top else None)
            t.when.append(None)
        v.tables.append(t)
        g = Section(tr("Who gave, {whose}", whose=whose), [tr("Gifter"), tr("Diamonds"), tr("Share", ctx="part"), tr(text["gave_in"]), tr(text["best"]), tr("Diamonds then")])
        for k0, d0 in who.most_common(100):
            mine_steps = [(per[k]["who"][k0], k) for k in per if per[k]["who"].get(k0)]
            bd, bk = max(mine_steps)
            g.rows.append([name_of(users[k0]), i18n.fmt_int(d0), _pct(d0, total), tr("{n} of {total}", n=len(mine_steps), total=len(active)), bucket_name(bk, step), i18n.fmt_int(bd)])
            g.people.append(users[k0])
            g.when.append(None)
        v.tables.append(g)
    if len(hosts) > 1 or not total:  # every configured account, step by step and in total
        order = sorted(hosts, key=lambda h: -sum(per[k]["host"][h] for k in per))
        a = Section(tr(_STEP_TEXT[step]["every"]), [tr(STEPS[step])] + ["@" + h for h in order] + [tr("All accounts")])
        for k in reversed(keys):
            r = per.get(k)
            a.rows.append([bucket_name(k, step)] + [i18n.fmt_int(r['host'][h]) if r else "0" for h in order] + [i18n.fmt_int(sum(r['host'].values())) if r else "0"])
            a.people.append(None)
            a.when.append(None)
        v.tables.append(a)
        every = sum(per[k]["host"][h] for k in per for h in hosts)
        s = Section(tr("Every account, the whole period"), [tr("Account"), tr("Diamonds"), tr("Estimated value"), tr("Share of all accounts"), tr("Gifts"), tr("Gifters"),
                                                        tr(_STEP_TEXT[step]["with_gifts"]), tr("Against the period before")])
        for h in order:
            d = sum(per[k]["host"][h] for k in per)
            hg = [(k_, e) for t0, hh, k_, _d, e in gifts if hh == h]
            pd_ = sum(dd for b in (previous or {}).get(h) or [] for _e, _k, dd in _gifts(b)) if previous is not None else None
            r_, s_ = rate_of(h)
            s.rows.append(["@" + h, i18n.fmt_int(d), money(d, r_, s_), _pct(d, every), i18n.fmt_int(sum(int(e.get('count') or 1) for _k, e in hg)),
                           len({k_ for k_, _e in hg if k_}), sum(1 for k in per if per[k]["host"][h]), change(d, pd_)])
            s.people.append(None)
            s.when.append(None)
        v.tables.append(s)
    v.note = (tr("Counted from the gifts this app saw while it was connected to each live, at the time each gift arrived. "
              "Money is the diamonds times each account's own value of a diamond."))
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
                out += ["<div class='note'>", e(tr("and {n} more rows in the app", n=i18n.fmt_int(len(sec.rows) - 25))), "</div>"]
        if v.note:
            out += [f"<div class='note'>{e(v.note)}</div>"]
    out += ["<p class='note'>", e(tr("Numbers cover what the app saw while it was connected; money is an estimate from diamonds.")), "</p>",
            "</body></html>"]
    return "".join(out)


def year_cards(broadcasts: list[dict], year: int) -> list[dict]:
    """The year in a few share cards (card dicts for cards/ui): the numbers, the top gifters, the best live."""
    from . import cards
    bl = [b for b in _ordered(broadcasts) if time.localtime(b["start"]).tm_year == year]
    if not bl:
        return []
    h = headline(bl)
    out = [{"kind": "recap", "kicker": tr("{year} IN REVIEW", year=year), "title": tr("What a year!"), "sub": tr("{lives} lives · {hours} live", lives=i18n.fmt_int(h['lives']), hours=_hours(h['seconds'])),
            "tiles": [(tr("Lives"), i18n.fmt_int(h['lives'])), (tr("Hours live"), i18n.fmt_num(h['seconds'] / 3600, 0)), (tr("Diamonds"), cards.short(h["diamonds"])),
                      (tr("Gifters"), cards.short(h["gifters"])), (tr("Comments"), cards.short(h["comments"])), (tr("New followers"), cards.short(h["follows"]))],
            "count": h["diamonds"], "date": str(year)}]
    tot: Counter = Counter()
    users: dict[str, dict] = {}
    for b in bl:
        for r in (b.get("a") or {}).get("top_gifters") or []:
            tot[key_of(r)] += r["diamonds"]
            users[key_of(r)] = r
    if tot:
        out.append({"kind": "gifters", "kicker": tr("TOP GIFTERS OF {year}", year=year), "title": tr("Thank you!"), "sub": tr("{count} gifters · {diamonds} diamonds", count=i18n.fmt_int(len(tot)), diamonds=i18n.fmt_int(h['diamonds'])),
                    "rows": [{"name": (users[k].get("nickname") or "").strip() or "@" + (users[k].get("handle") or "viewer"),
                              "handle": users[k].get("handle") or "", "value": int(d), "id": users[k].get("id") or ""}
                             for k, d in tot.most_common(5)], "unit": tr("diamonds"), "date": str(year)})
    best = max(bl, key=lambda b: (b.get("a") or {}).get("peak_viewers") or 0)
    if (best.get("a") or {}).get("peak_viewers"):
        out.append({"kind": "milestone", "kicker": tr("BIGGEST LIVE OF {year}", year=year), "title": tr("Biggest live!"), "value": int(best["a"]["peak_viewers"]),
                    "unit": tr("watching at once"), "sub": _date(best["start"]), "date": str(year)})
    return out
