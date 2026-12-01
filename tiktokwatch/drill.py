"""Drill-down: the detail behind a number in a list. No Qt here.

"5 gifts" -> which gifts, when, worth what. "Rose, sent 40 times" -> who sent them. "Gift burst at
12:00" -> everything that happened in that minute. Each function takes the lives in scope
(broadcast dicts with start, end, events) and returns a Detail: a title, one summary line and
sections, each section a table (headers, rows) with, per row, who it is about and when it happened
so the screen can offer the person menu and 'play this moment'."""
from __future__ import annotations

import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field


@dataclass
class Section:
    title: str
    headers: list[str]
    rows: list[list] = field(default_factory=list)
    people: list[dict | None] = field(default_factory=list)  # who each row is about
    when: list[float | None] = field(default_factory=list)   # when each row happened (epoch seconds)


@dataclass
class Detail:
    title: str
    summary: str
    sections: list[Section]

    @property
    def empty(self) -> bool:
        return not any(s.rows for s in self.sections)


def key_of(u: dict | None) -> str:
    u = u if isinstance(u, dict) else {}
    return str(u.get("id") or "") or ("@" + str(u.get("handle") or "").lower() if u.get("handle") else "")


def same(u: dict | None, who: dict) -> bool:
    """Is event user u the person `who`? By id when both have one, else by username."""
    if not isinstance(u, dict):
        return False
    a, b = str(u.get("id") or ""), str(who.get("id") or "")
    if a and b:
        return a == b
    ha, hb = str(u.get("handle") or "").lower().lstrip("@"), str(who.get("handle") or "").lower().lstrip("@")
    return bool(ha) and ha == hb


def name_of(u: dict | None) -> str:
    u = u if isinstance(u, dict) else {}
    nick, h = str(u.get("nickname") or "").strip(), str(u.get("handle") or "").strip()
    return f"{nick}  @{h}" if nick and h else (nick or (f"@{h}" if h else "viewer"))


def clock(seconds: float) -> str:
    s = max(0, int(seconds))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def _when(ts: float, start: float, many: bool) -> str:
    """A moment as text: time into the live, with the date in front when several lives are in scope."""
    into = clock(ts - start)
    return f"{time.strftime('%d %b %H:%M', time.localtime(ts))} · {into}" if many else into


def _pct(part: float, whole: float) -> str:
    return f"{part / whole * 100:.0f}%" if whole else "0%"


def _events(broadcasts: list[dict]):
    """(event, start of its live) for every timed event in scope, oldest first."""
    for b in sorted(broadcasts, key=lambda x: x.get("start") or 0):
        start = b.get("start") or 0
        for e in b.get("events") or []:
            if isinstance(e.get("ts"), (int, float)):
                yield e, start


def scope_text(broadcasts: list[dict]) -> str:
    n = len(broadcasts)
    return "in this live" if n == 1 else f"across {n} lives"


# -- one person ------------------------------------------------------------------------------
def person(broadcasts: list[dict], who: dict) -> Detail:
    """Everything one person did in the lives in scope."""
    many = len(broadcasts) > 1
    by_gift: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])  # times, items, diamonds
    gifts = Section("Every gift", ["When", "Gift", "Diamonds"])
    comments = Section("Comments", ["When", "Comment"])
    other = Section("Follows, shares, joins", ["When", "What"])
    likes = diamonds = items = 0
    lives: set[float] = set()
    first = last = 0.0
    for e, start in _events(broadcasts):
        t, ts = e.get("t"), e["ts"]
        if t == "likes":
            for x in e.get("by") or []:
                if same(x.get("user"), who):
                    likes += int(x.get("count") or 0)
                    lives.add(start)
            continue
        if t == "guests":
            for g in e.get("guests") or []:
                if isinstance(g, dict) and not g.get("left") and same(g, who) and (not other.rows or other.rows[-1][1] != "on screen as a guest"
                                                                                  or ts - (other.when[-1] or 0) > 600):
                    other.rows.append([_when(ts, start, many), "on screen as a guest"])
                    other.people.append(who)
                    other.when.append(ts)
                    lives.add(start)
            continue
        if not same(e.get("user"), who):
            continue
        lives.add(start)
        first = first or ts
        last = max(last, ts)
        if t == "gift":
            d, n = int(e.get("diamonds") or 0), int(e.get("count") or 1)
            name = str(e.get("gift") or "Gift")
            g = by_gift[name]
            g[0] += 1
            g[1] += n
            g[2] += d
            diamonds += d
            items += n
            gifts.rows.append([_when(ts, start, many), f"{name} ×{n}", f"{d:,}"])
            gifts.people.append(who)
            gifts.when.append(ts)
        elif t == "comment":
            comments.rows.append([_when(ts, start, many), " ".join(str(e.get("text") or "").split())])
            comments.people.append(who)
            comments.when.append(ts)
        elif t in ("follow", "share", "join"):
            other.rows.append([_when(ts, start, many), {"follow": "followed", "share": "shared the live", "join": "joined"}[t]])
            other.people.append(who)
            other.when.append(ts)
    types = Section("Gifts by type", ["Gift", "Times", "Items", "Diamonds", "Share of their giving"])
    for name, (times, n, d) in sorted(by_gift.items(), key=lambda kv: (-kv[1][2], -kv[1][1], kv[0])):
        types.rows.append([name, times, n, f"{d:,}", _pct(d, diamonds)])
    bits = [f"{items:,} gift{'s' if items != 1 else ''} worth {diamonds:,} diamonds" if items else "no gifts",
            f"{len(comments.rows):,} comment{'s' if len(comments.rows) != 1 else ''}"]
    if likes:
        bits.append(f"{likes:,} likes")
    if many and lives:
        bits.append(f"seen in {len(lives)} of {len(broadcasts)} lives")
    if first:
        bits.append(f"first seen {_when(first, min(lives) if lives else first, many)}")
    return Detail(name_of(who), " · ".join(bits) + f" {scope_text(broadcasts)}.", [types, gifts, comments, other])


# -- one kind of gift ------------------------------------------------------------------------
def gift_type(broadcasts: list[dict], gift: str) -> Detail:
    """Who sent one kind of gift, and every time it was sent."""
    many = len(broadcasts) > 1
    who: dict[str, dict] = {}
    each = Section("Every time", ["When", "From", "Items", "Diamonds"])
    total = items = 0
    for e, start in _events(broadcasts):
        if e.get("t") != "gift" or str(e.get("gift") or "Gift") != gift:
            continue
        u = e.get("user") if isinstance(e.get("user"), dict) else {}
        d, n = int(e.get("diamonds") or 0), int(e.get("count") or 1)
        total += d
        items += n
        r = who.setdefault(key_of(u) or "?", {"user": u, "times": 0, "items": 0, "diamonds": 0})
        r["times"] += 1
        r["items"] += n
        r["diamonds"] += d
        each.rows.append([_when(e["ts"], start, many), name_of(u), n, f"{d:,}"])
        each.people.append(u)
        each.when.append(e["ts"])
    senders = Section("Who sent it", ["#", "From", "Times", "Items", "Diamonds", "Share"])
    for i, r in enumerate(sorted(who.values(), key=lambda r: (-r["diamonds"], -r["items"])), 1):
        senders.rows.append([i, name_of(r["user"]), r["times"], r["items"], f"{r['diamonds']:,}", _pct(r["diamonds"], total)])
        senders.people.append(r["user"])
    return Detail(gift, f"Sent {items:,} times by {len(who):,} {'person' if len(who) == 1 else 'people'}, "
                        f"{total:,} diamonds {scope_text(broadcasts)}.", [senders, each])


# -- gifts of one size -----------------------------------------------------------------------
def gift_size(broadcasts: list[dict], low: int, high: int | None, label: str = "") -> Detail:
    """Every gift worth from `low` up to (not including) `high` diamonds; high=None for no upper limit."""
    many = len(broadcasts) > 1
    each = Section("Every gift", ["When", "From", "Gift", "Diamonds"])
    who: dict[str, dict] = {}
    total = 0
    for e, start in _events(broadcasts):
        if e.get("t") != "gift":
            continue
        d = int(e.get("diamonds") or 0)
        if d < low or (high is not None and d >= high):
            continue
        u = e.get("user") if isinstance(e.get("user"), dict) else {}
        total += d
        r = who.setdefault(key_of(u) or "?", {"user": u, "times": 0, "diamonds": 0})
        r["times"] += 1
        r["diamonds"] += d
        each.rows.append([_when(e["ts"], start, many), name_of(u), f"{e.get('gift') or 'Gift'} ×{int(e.get('count') or 1)}", f"{d:,}"])
        each.people.append(u)
        each.when.append(e["ts"])
    senders = Section("By person", ["#", "From", "Gifts", "Diamonds", "Share"])
    for i, r in enumerate(sorted(who.values(), key=lambda r: -r["diamonds"]), 1):
        senders.rows.append([i, name_of(r["user"]), r["times"], f"{r['diamonds']:,}", _pct(r["diamonds"], total)])
        senders.people.append(r["user"])
    label = label or (f"{low}+" if high is None else f"{low}-{high - 1}")
    return Detail(f"Gifts of {label} diamonds", f"{len(each.rows):,} gifts from {len(who):,} people, "
                                                 f"{total:,} diamonds {scope_text(broadcasts)}.", [each, senders])


# -- a stretch of time -----------------------------------------------------------------------
KIND_TEXT = {"comment": "comment", "gift": "gift", "follow": "follow", "share": "share", "join": "joined"}


def moment(broadcasts: list[dict], start_ts: float, seconds: float = 60, title: str = "") -> Detail:
    """Everything that happened between start_ts and start_ts + seconds."""
    end_ts = start_ts + max(1.0, seconds)
    many = len(broadcasts) > 1
    all_ = Section("Everything", ["When", "Kind", "Who", "What", "Diamonds"])
    gifts: dict[str, dict] = {}
    chat: Counter = Counter()
    users: dict[str, dict] = {}
    diamonds = n_gifts = n_chat = n_follow = 0
    live_start = 0.0
    for e, start in _events(broadcasts):
        ts, t = e["ts"], e.get("t")
        if not (start_ts <= ts < end_ts) or t not in KIND_TEXT:
            continue
        live_start = start
        u = e.get("user") if isinstance(e.get("user"), dict) else {}
        k = key_of(u) or "?"
        users[k] = u
        d = 0
        if t == "gift":
            d = int(e.get("diamonds") or 0)
            what = f"{e.get('gift') or 'Gift'} ×{int(e.get('count') or 1)}"
            diamonds += d
            n_gifts += 1
            r = gifts.setdefault(k, {"user": u, "gifts": 0, "diamonds": 0})
            r["gifts"] += 1
            r["diamonds"] += d
        elif t == "comment":
            what = " ".join(str(e.get("text") or "").split())
            n_chat += 1
            chat[k] += 1
        else:
            what = {"follow": "followed", "share": "shared the live", "join": "joined"}[t]
            n_follow += t == "follow"
        all_.rows.append([_when(ts, start, many), KIND_TEXT[t], name_of(u), what, f"{d:,}" if d else ""])
        all_.people.append(u)
        all_.when.append(ts)
    top = Section("Who gave", ["#", "From", "Gifts", "Diamonds", "Share"])
    for i, r in enumerate(sorted(gifts.values(), key=lambda r: -r["diamonds"]), 1):
        top.rows.append([i, name_of(r["user"]), r["gifts"], f"{r['diamonds']:,}", _pct(r["diamonds"], diamonds)])
        top.people.append(r["user"])
    talk = Section("Who chatted", ["#", "Viewer", "Comments"])
    for i, (k, n) in enumerate(chat.most_common(), 1):
        talk.rows.append([i, name_of(users[k]), n])
        talk.people.append(users[k])
    span = f"{clock(start_ts - live_start)} to {clock(end_ts - live_start)}" if live_start else ""
    return Detail(title or f"What happened at {clock(start_ts - live_start)}",
                  f"{span}: {n_chat:,} comments, {n_gifts:,} gifts worth {diamonds:,} diamonds, {n_follow:,} follows, "
                  f"{len(users):,} people.", [all_, top, talk])


# -- one battle ------------------------------------------------------------------------------
def battle(broadcasts: list[dict], bt: dict) -> Detail:
    """One battle: the sides and their scores, each side's supporters, and the gifts sent while it ran."""
    def side_name(s: dict) -> str:
        if s.get("members"):
            return " + ".join(m.get("nickname") or ("@" + m["handle"] if m.get("handle") else "Host") for m in s["members"])
        return s.get("nickname") or ("@" + s["handle"] if s.get("handle") else ("This host" if s.get("mine") else "Host"))

    sides = Section("Sides", ["Side", "Score", ""])
    best = max((s.get("score") or 0 for s in bt.get("sides") or []), default=0)
    for s in sorted(bt.get("sides") or [], key=lambda s: -(s.get("score") or 0)):
        tag = ("this host" if s.get("mine") else "") + (" · winner" if best and (s.get("score") or 0) == best and bt.get("result") != "draw" else "")
        sides.rows.append([side_name(s), f"{int(s.get('score') or 0):,}", tag.strip(" ·")])
        sides.people.append(s if s.get("handle") else None)
        for m in s.get("members") or []:
            if m.get("score") is not None:
                sides.rows.append(["    " + (m.get("nickname") or "@" + (m.get("handle") or "host")), f"{int(m.get('score') or 0):,}", "own points"])
                sides.people.append(m if m.get("handle") else None)
    sup = Section("Top supporters", ["Side", "Supporter", "Points"])
    for s in bt.get("sides") or []:
        for u in s.get("top") or []:
            sup.rows.append([side_name(s), name_of(u), f"{int(u.get('score') or 0):,}"])
            sup.people.append(u)
    during = moment(broadcasts, bt["start"], max(1.0, bt["end"] - bt["start"]))
    gifts = Section("Gifts in this room during the battle", ["When", "From", "Gift", "Diamonds"])
    for row, u, ts in zip(during.sections[0].rows, during.sections[0].people, during.sections[0].when):
        if row[1] == "gift":
            gifts.rows.append([row[0], row[2], row[3], row[4]])
            gifts.people.append(u)
            gifts.when.append(ts)
    res = {"won": "Won", "lost": "Lost", "draw": "Draw"}.get(bt.get("result") or "", "Not finished")
    return Detail(f"Battle against {bt.get('opponent') or 'another host'}",
                  f"{res} {int(bt.get('mine') or 0):,} to {int(bt.get('theirs') or 0):,} · lasted {clock(bt['end'] - bt['start'])} · "
                  f"{len(gifts.rows):,} gifts in this room while it ran.", [sides, sup, gifts, during.sections[2]])
