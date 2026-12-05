"""Explore: slice and dice what the saved lives hold. No Qt here.

The lives the Analytics page already loaded are turned into one flat list of facts, one per gift, comment,
follow or share, and one per live. Each fact knows its time, its live, its person, its gift and diamonds,
the minute into the live it happened at, and whether a battle or a guest was on at that moment. A slice
groups those facts by up to two dimensions (rows, and optionally columns) and adds them up with one
measure; every cell remembers the facts behind it, so a click on it lists them (drill).

Nothing is guessed: a fact without the thing a dimension asks for (a comment has no gift) falls under "–".
Definitions, in one place:
  per live    the cell's total divided by the number of lives that have at least one fact in that cell
  share       the cell's total as a part of the whole slice's total
  people      different people in the cell (a person is their TikTok id, else their @username)
  time of day the hour of the fact on this computer's clock, in bands of four hours from 06:00
  minute      minutes since the live started, in steps of ten
  gift size   the diamonds of one gift event (a combo of 5 Roses is 5), in bands 1, 2-9, 10-99, 100-999, 1000+
  segment     the gifter's segment over the lives in the period (gifters.segments: whale, regular, new...)
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

from . import i18n
from .i18n import N_, tr

KINDS = {"gift": N_("Gifts"), "comment": N_("Comments"), "follow": N_("Follows"), "share": N_("Shares"), "live": N_("Lives")}
SUBJECTS = ["gift", "comment", "follow", "share", "live"]

MEASURES = {"count": N_("Count"), "diamonds": N_("Diamonds"), "value": N_("Value"), "people": N_("People"),
            "per_live": N_("Per live"), "share": N_("Share of total"), "hours": N_("Hours live")}
MEASURES_OF = {"gift": ["diamonds", "count", "value", "people", "per_live", "share"],
               "comment": ["count", "people", "per_live", "share"],
               "follow": ["count", "people", "per_live", "share"],
               "share": ["count", "people", "per_live", "share"],
               "live": ["count", "diamonds", "value", "hours", "share"]}

DIMS = {"weekday": N_("Weekday"), "timeofday": N_("Time of day"), "hour": N_("Hour"), "day": N_("Day"), "week": N_("Week"),
        "month": N_("Month"), "live": N_("Live"), "minute": N_("Minute into the live"), "person": N_("Person"),
        "segment": N_("Gifter segment"), "gift": N_("Gift"), "giftsize": N_("Gift size"), "battle": N_("During a battle"),
        "guest": N_("Guest on screen"), "account": N_("Account")}
DIMS_OF = {"gift": ["weekday", "timeofday", "hour", "day", "week", "month", "live", "minute", "person", "segment", "gift", "giftsize",
                    "battle", "guest"],
           "comment": ["weekday", "timeofday", "hour", "day", "week", "month", "live", "minute", "person", "segment", "battle", "guest"],
           "follow": ["weekday", "timeofday", "hour", "day", "week", "month", "live", "minute", "person", "battle", "guest"],
           "share": ["weekday", "timeofday", "hour", "day", "week", "month", "live", "minute", "person", "battle", "guest"],
           "live": ["weekday", "timeofday", "hour", "day", "week", "month", "battle", "guest"]}
MEMO = "explore_facts"   # what one live's facts are kept under with the cached live (views._memo)


def facts_of(b: dict) -> list:
    """One live's facts, worked out once and kept with the cached live (also ahead of time, see views.prepare)."""
    from .views import _memo
    return _memo(b, MEMO, lambda: tuple(facts([b])))
ORDERED = {"weekday", "timeofday", "hour", "day", "week", "month", "live", "minute", "giftsize", "battle", "guest"}  # kept in their own order
TOP_ROWS, TOP_COLS = 25, 12   # a dimension of names (people, gifts) shows this many, the rest as "Other"
NONE = "–"
BANDS = [(6, "06–10"), (10, "10–14"), (14, "14–18"), (18, "18–22"), (22, "22–02"), (2, "02–06")]
SIZES = [(1, "1"), (2, "2–9"), (10, "10–99"), (100, "100–999"), (1000, "1,000+")]
MINUTE_STEP = 10

DEFAULT = {"subject": "gift", "measure": "diamonds", "rows": "weekday", "cols": "timeofday", "battle": "", "guest": "", "min_diamonds": 0,
           "person": "", "gift": ""}


@dataclass
class Fact:
    kind: str
    ts: float
    live: str                    # the live's key
    live_start: float
    account: str = ""
    user: dict = field(default_factory=dict)
    gift: str = ""
    diamonds: int = 0
    items: int = 0
    battle: bool = False
    guest: bool = False
    hours: float = 0.0           # a live only: how long it lasted
    text: str = ""               # a comment's words
    lt: tuple = ()               # time.localtime(ts), worked out once: every time dimension reads it

    def __post_init__(self) -> None:
        if not self.lt:
            self.lt = tuple(time.localtime(self.ts))[:8]


def _ukey(u: dict) -> str:
    return str(u.get("id") or "") or ("@" + str(u.get("handle") or "").lower() if u.get("handle") else "")


def _uname(u: dict) -> str:
    n, h = " ".join(str(u.get("nickname") or "").split()), str(u.get("handle") or "")
    return f"{n} (@{h})" if n and h and n.lower() != h.lower() else (f"@{h}" if h else (n or NONE))


def _spans(events: list[dict], start: float, end: float) -> tuple[list, list]:
    """(battle spans, spans with any guest on screen) of one live."""
    from . import battle, hostkit
    bt = [(b["start"], b["end"] + battle.BATTLE_GRACE) for b in battle.battles_from_events(events)]
    _info, per = hostkit._guest_intervals(events, start, end)   # noqa: SLF001 - the one rule for guest time, shared
    gs = sorted(iv for v in per.values() for iv in v)
    return bt, gs


def _inside(ts: float, spans: list) -> bool:
    return any(a <= ts <= b for a, b in spans)


def facts(broadcasts: list[dict], account: str = "") -> list[Fact]:
    """Every gift, comment, follow and share of these lives, and one fact per live. `broadcasts` are the
    Analytics page's lives (hostdata rows: key, start, end, events); `account` is their @username."""
    out: list[Fact] = []
    for b in broadcasts:
        ev = b.get("events") or []
        start = float(b.get("start") or 0)
        end = float(b.get("end") or start)
        key = str(b.get("key") or start)
        acc = account or str(b.get("handle") or "")
        bt, gs = _spans(ev, start, end)
        total = 0
        for e in ev:
            t, ts = e.get("t"), e.get("ts")
            if t not in ("gift", "comment", "follow", "share") or not isinstance(ts, (int, float)):
                continue
            u = e.get("user") if isinstance(e.get("user"), dict) else {}
            f = Fact(t, float(ts), key, start, acc, u, battle=_inside(ts, bt), guest=_inside(ts, gs))
            if t == "gift":
                f.gift = str(e.get("gift") or "")
                f.diamonds = int(e.get("diamonds") or 0)
                f.items = int(e.get("count") or 1)
                total += f.diamonds
            elif t == "comment":
                f.text = str(e.get("text") or "")
            out.append(f)
        out.append(Fact("live", start, key, start, acc, diamonds=total, hours=max(0.0, end - start) / 3600.0,
                        battle=bool(bt), guest=bool(gs)))
    return out


# -- what a fact is under each dimension ---------------------------------------------------------------
def _band(hour: int) -> int:
    for i, (h, _n) in enumerate(BANDS):
        lo, hi = h, h + 4
        if lo <= hour < hi or (lo == 22 and (hour >= 22 or hour < 2)):
            return i
    return len(BANDS) - 1


def _size(d: int) -> int:
    k = 0
    for i, (lo, _n) in enumerate(SIZES):
        if d >= lo:
            k = i
    return k


_LABELS: dict = {}


def _label(dim: str, key, ts: float) -> str:
    """A date label, worked out once per date (and language): many facts share one day."""
    k = (dim, key, i18n.language())
    got = _LABELS.get(k)
    if got is None:
        if len(_LABELS) > 20000:
            _LABELS.clear()
        got = _LABELS[k] = (i18n.strftime("%a %d %b", ts) if dim == "day" else
                            tr("Week of {date}", date=i18n.strftime("%d %b", ts)) if dim == "week" else i18n.strftime("%b %Y", ts))
    return got


def _WEEKDAYS() -> list:   # noqa: N802 - the names of the days, in the language in use
    return i18n.weekday_names()


def value_of(f: Fact, dim: str, seg: dict | None = None) -> tuple:
    """(sort key, label) of a fact under a dimension."""
    year, mon, mday, hour, _mi, _s, wday, yday = f.lt
    if dim == "weekday":
        return wday, _WEEKDAYS()[wday]
    if dim == "timeofday":
        i = _band(hour)
        return i, BANDS[i][1]
    if dim == "hour":
        return hour, f"{hour:02d}:00"
    if dim == "day":
        return (year, yday), _label("day", (year, yday), f.ts)
    if dim == "week":
        import datetime as dt
        y, w, d = dt.date(year, mon, mday).isocalendar()
        return (y, w), _label("week", (y, w), f.ts - (d - 1) * 86400)
    if dim == "month":
        return (year, mon), _label("month", (year, mon), f.ts)
    if dim == "live":
        return f.live_start, i18n.strftime("%a %d %b %H:%M", f.live_start)
    if dim == "minute":
        m = int(max(0.0, f.ts - f.live_start) // 60 // MINUTE_STEP) * MINUTE_STEP
        return m, f"{m}–{m + MINUTE_STEP}"
    if dim == "person":
        k = _ukey(f.user)
        return (k or "~"), (_uname(f.user) if k else NONE)
    if dim == "segment":
        from .gifters import SEGMENT_NAME
        s = (seg or {}).get(_ukey(f.user), "")
        return s or "~", (tr(SEGMENT_NAME[s]) if s in SEGMENT_NAME else NONE)
    if dim == "gift":
        return f.gift or "~", f.gift or NONE
    if dim == "giftsize":
        if f.kind != "gift":
            return 99, NONE
        i = _size(f.diamonds)
        return i, SIZES[i][1]
    if dim == "battle":
        return (0, tr("yes")) if f.battle else (1, tr("no"))
    if dim == "guest":
        return (0, tr("yes")) if f.guest else (1, tr("no"))
    if dim == "account":
        return f.account or "~", ("@" + f.account) if f.account else NONE
    raise KeyError(dim)


# -- a slice -----------------------------------------------------------------------------------------------
@dataclass
class Slice:
    spec: dict
    rows: list[str]              # labels, in order
    cols: list[str]              # labels; [""] when there is no column dimension
    cells: dict                  # (row label, col label) -> value
    row_totals: dict
    col_totals: dict
    total: float
    facts: dict                  # (row label, col label) -> the facts behind it
    lives: int                   # lives the slice is made from
    count: int                   # facts it is made from
    measure: str

    def cell(self, r: str, c: str = "") -> float:
        return self.cells.get((r, c), 0)


def keep(fs: list[Fact], spec: dict) -> list[Fact]:
    """The facts of the subject that pass the filters."""
    subj = spec.get("subject") or "gift"
    out = [f for f in fs if f.kind == subj]
    if spec.get("battle") in ("yes", "no"):
        out = [f for f in out if f.battle == (spec["battle"] == "yes")]
    if spec.get("guest") in ("yes", "no"):
        out = [f for f in out if f.guest == (spec["guest"] == "yes")]
    md = int(spec.get("min_diamonds") or 0)
    if md and subj in ("gift", "live"):
        out = [f for f in out if f.diamonds >= md]
    who = " ".join(str(spec.get("person") or "").lower().lstrip("@").split())
    if who:
        out = [f for f in out if who in (str(f.user.get("handle") or "") + " " + str(f.user.get("nickname") or "")).lower()]
    g = str(spec.get("gift") or "").strip().lower()
    if g and subj == "gift":
        out = [f for f in out if f.gift.lower() == g]
    return out


def _measure(fs: list[Fact], m: str, rate: float) -> float:
    if m == "count":
        return len(fs)
    if m == "diamonds":
        return sum(f.diamonds for f in fs)
    if m == "value":
        return sum(f.diamonds for f in fs) * rate
    if m == "people":
        return len({_ukey(f.user) for f in fs if _ukey(f.user)})
    if m == "hours":
        return sum(f.hours for f in fs)
    raise KeyError(m)


def _base(subject: str) -> str:
    """What 'per live' and 'share' are of: diamonds for gifts and lives, the count for the rest."""
    return "diamonds" if subject in ("gift", "live") else "count"


def slice_(fs: list[Fact], spec: dict, rate: float = 0.005, seg: dict | None = None) -> Slice:
    """Group the kept facts by spec['rows'] (and spec['cols'] when set) and add them up with spec['measure']."""
    # a spec that names no columns has none (the default heat map is for a spec that names nothing at all)
    spec = dict(DEFAULT, **({"cols": ""} if spec and "cols" not in spec else {}), **{k: v for k, v in (spec or {}).items() if v is not None})
    subj = spec["subject"]
    m = spec["measure"] if spec["measure"] in MEASURES_OF[subj] else MEASURES_OF[subj][0]
    rd = spec["rows"] if spec["rows"] in DIMS_OF[subj] else DIMS_OF[subj][0]
    cd = spec["cols"] if spec.get("cols") in DIMS_OF[subj] and spec.get("cols") != rd else ""
    spec.update(measure=m, rows=rd, cols=cd)
    kept = keep(fs, spec)
    groups: dict[tuple, list[Fact]] = {}
    rk: dict[str, object] = {}
    ck: dict[str, object] = {}
    for f in kept:
        a, ra = value_of(f, rd, seg)
        b, cb = value_of(f, cd, seg) if cd else (0, "")
        rk.setdefault(ra, a)
        ck.setdefault(cb, b)
        groups.setdefault((ra, cb), []).append(f)
    base = _base(subj) if m in ("per_live", "share") else m

    def amount(xs: list[Fact]) -> float:
        return _measure(xs, base, rate)

    def order(keys: dict, dim: str, top: int, side: int) -> list[str]:
        if dim in ORDERED:
            return sorted(keys, key=lambda lab: (keys[lab] == "~", keys[lab]))
        by: dict[str, list[Fact]] = {}
        for k_, xs in groups.items():          # one pass: every label's facts
            by.setdefault(k_[side], []).extend(xs)
        size = {lab: amount(by.get(lab, [])) for lab in keys}
        ranked = sorted(keys, key=lambda lab: (keys[lab] == "~", -size[lab], lab))
        return ranked if len(ranked) <= top else ranked[:top - 1] + [tr("Other")]

    rows = order(rk, rd, TOP_ROWS, 0)
    cols = order(ck, cd, TOP_COLS, 1) if cd else [""]
    other = tr("Other")
    merged: dict[tuple, list[Fact]] = {}
    for (r, c), xs in groups.items():
        r2 = r if r in rows else other
        c2 = c if c in cols else other
        merged.setdefault((r2, c2), []).extend(xs)
    grand = amount(kept)

    def val(xs: list[Fact]) -> float:
        if m == "per_live":
            n = len({f.live for f in xs})
            return amount(xs) / n if n else 0
        if m == "share":
            return amount(xs) / grand if grand else 0
        return amount(xs)

    cells = {k: val(xs) for k, xs in merged.items()}
    by_r: dict[str, list[Fact]] = {}
    by_c: dict[str, list[Fact]] = {}
    for (r_, c_), xs in merged.items():
        by_r.setdefault(r_, []).extend(xs)
        by_c.setdefault(c_, []).extend(xs)
    rows = [r for r in rows if r in by_r] + ([other] if other in by_r and other not in rows else [])
    cols = ([c for c in cols if c in by_c] + ([other] if other in by_c and other not in cols else [])) if cd else [""]
    row_t = {r: val(by_r.get(r, [])) for r in rows}
    col_t = {c: val(by_c.get(c, [])) for c in cols}
    return Slice(spec, rows, cols, cells, row_t, col_t, val(kept), merged, len({f.live for f in kept}), len(kept), m)


def drill(s: Slice, r: str, c: str = "") -> list[Fact]:
    """The facts behind one cell, newest first. r or c of None means the whole row or column."""
    xs = [f for (r_, c_), fs in s.facts.items() if (r is None or r_ == r) and (c is None or c_ == c) for f in fs]
    return sorted(xs, key=lambda f: -f.ts)


def fmt(v: float, measure: str, sym: str = "$") -> str:
    """A cell's value as the table shows it."""
    if measure == "share":
        return f"{v * 100:.1f}%"
    if measure == "value":
        return f"{sym}{i18n.fmt_num(v, 2)}" if abs(v) < 1000 else f"{sym}{i18n.fmt_num(v, 0)}"
    if measure == "hours":
        return i18n.fmt_num(v, 1)
    if measure == "per_live":
        return i18n.fmt_num(v, 1) if v < 100 else i18n.fmt_int(int(round(v)))
    return i18n.fmt_int(int(round(v)))


def title_of(spec: dict) -> str:
    """'Diamonds by weekday and time of day' in the language in use."""
    r, c = tr(DIMS[spec["rows"]]).lower(), (tr(DIMS[spec["cols"]]).lower() if spec.get("cols") else "")
    base = tr("Diamonds") if _base(spec["subject"]) == "diamonds" else tr(KINDS[spec["subject"]])
    m = {"count": tr(KINDS[spec["subject"]]),
         # i18n: {what} is "Diamonds" or "Comments": "Diamonds per live"
         "per_live": tr("{what} per live", what=base),
         # i18n: {what} is "diamonds" or "comments": "Share of diamonds"
         "share": tr("Share of {what}", what=base.lower())}.get(spec["measure"]) or tr(MEASURES[spec["measure"]])
    # i18n: {measure} is "Diamonds", {rows} and {cols} are dimensions: "weekday", "time of day"
    return tr("{measure} by {rows} and {cols}", measure=m, rows=r, cols=c) if c else tr("{measure} by {rows}", measure=m, rows=r)


def standout(s: Slice) -> tuple[str, str, float] | None:
    """(row, col, how many times the middle cell) of the biggest cell, when the slice has at least four cells
    with a value: the one thing worth looking at first. None otherwise."""
    vals = [(v, k) for k, v in s.cells.items() if v]
    if len(vals) < 4 or s.measure == "share":
        return None
    import statistics
    mid = statistics.median(v for v, _k in vals)
    v, (r, c) = max(vals)
    return (r, c, v / mid) if mid else None


def check(spec: dict) -> dict:
    """A saved or typed spec with every value one this version knows (an old saved view never breaks the page)."""
    out = dict(DEFAULT, **({"cols": ""} if spec and "cols" not in spec else {}))
    for k in DEFAULT:
        if k in (spec or {}):
            out[k] = spec[k]
    if out["subject"] not in SUBJECTS:
        out["subject"] = "gift"
    if out["measure"] not in MEASURES_OF[out["subject"]]:
        out["measure"] = MEASURES_OF[out["subject"]][0]
    if out["rows"] not in DIMS_OF[out["subject"]]:
        out["rows"] = DIMS_OF[out["subject"]][0]
    if out["cols"] and (out["cols"] not in DIMS_OF[out["subject"]] or out["cols"] == out["rows"]):
        out["cols"] = ""
    if out["battle"] not in ("", "yes", "no"):
        out["battle"] = ""
    if out["guest"] not in ("", "yes", "no"):
        out["guest"] = ""
    try:
        out["min_diamonds"] = max(0, int(out["min_diamonds"] or 0))
    except (TypeError, ValueError):
        out["min_diamonds"] = 0
    out["person"], out["gift"] = str(out["person"] or ""), str(out["gift"] or "")
    return out


# starter views for a new user: the questions hosts ask most, one click each
STARTERS = [
    (N_("When do diamonds come in"), {"subject": "gift", "measure": "diamonds", "rows": "weekday", "cols": "timeofday"}),
    (N_("Gifts through a live"), {"subject": "gift", "measure": "diamonds", "rows": "minute", "cols": "battle"}),
    (N_("Who gives in battles"), {"subject": "gift", "measure": "diamonds", "rows": "person", "cols": "battle"}),
    (N_("Gift types by month"), {"subject": "gift", "measure": "count", "rows": "gift", "cols": "month"}),
    (N_("Chat by time of day"), {"subject": "comment", "measure": "count", "rows": "weekday", "cols": "timeofday"}),
    (N_("Segments and guests"), {"subject": "gift", "measure": "per_live", "rows": "segment", "cols": "guest"}),
]
