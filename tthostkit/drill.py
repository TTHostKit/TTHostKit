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
from . import i18n
from .i18n import N_, ntr, tr


@dataclass
class Section:
    title: str
    headers: list[str]
    rows: list[list] = field(default_factory=list)
    people: list[dict | None] = field(default_factory=list)  # who each row is about
    when: list[float | None] = field(default_factory=list)   # when each row happened (epoch seconds)
    kinds: dict[int, str] = field(default_factory=dict)      # optional: {column: "person" | "chip" | "number" | "text"} (see cells.py)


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
    return f"{nick}  @{h}" if nick and h else (nick or (f"@{h}" if h else tr("viewer")))  # i18n: in place of a name nobody knows


def clock(seconds: float) -> str:
    s = max(0, int(seconds))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def _when(ts: float, start: float, many: bool) -> str:
    """A moment as text: time into the live, with the date in front when several lives are in scope."""
    into = clock(ts - start)
    return f"{i18n.strftime('%d %b %H:%M', ts)} · {into}" if many else into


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
    return tr("in this live") if n == 1 else tr("across {n} lives", n=n)


# -- one person ------------------------------------------------------------------------------
def person(broadcasts: list[dict], who: dict) -> Detail:
    """Everything one person did in the lives in scope."""
    many = len(broadcasts) > 1
    by_gift: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])  # times, items, diamonds
    gifts = Section(tr("Every gift"), [tr("When"), tr("Gift"), tr("Diamonds")])
    comments = Section(tr("Comments"), [tr("When"), tr("Comment")])
    other = Section(tr("Follows, shares, joins"), [tr("When"), tr("What")])
    likes = diamonds = items = 0
    lives: set[float] = set()
    first = last = 0.0
    as_guest = tr("on screen as a guest")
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
                if isinstance(g, dict) and not g.get("left") and same(g, who) and (not other.rows or other.rows[-1][1] != as_guest
                                                                                  or ts - (other.when[-1] or 0) > 600):
                    other.rows.append([_when(ts, start, many), as_guest])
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
            gifts.rows.append([_when(ts, start, many), f"{name} ×{n}", i18n.fmt_int(d)])
            gifts.people.append(who)
            gifts.when.append(ts)
        elif t == "comment":
            comments.rows.append([_when(ts, start, many), " ".join(str(e.get("text") or "").split())])
            comments.people.append(who)
            comments.when.append(ts)
        elif t in ("follow", "share", "join"):
            other.rows.append([_when(ts, start, many), tr(DID[t])])
            other.people.append(who)
            other.when.append(ts)
    types = Section(tr("Gifts by type"), [tr("Gift"), tr("Times"), tr("Items"), tr("Diamonds"), tr("Share of their giving")])
    for name, (times, n, d) in sorted(by_gift.items(), key=lambda kv: (-kv[1][2], -kv[1][1], kv[0])):
        types.rows.append([name, times, n, i18n.fmt_int(d), _pct(d, diamonds)])
    bits = [ntr("{n} gift worth {diamonds} diamonds", "{n} gifts worth {diamonds} diamonds", items, diamonds=i18n.fmt_int(diamonds)) if items else tr("no gifts"),
            ntr("{n} comment", "{n} comments", len(comments.rows))]
    if likes:
        bits.append(tr("{n} likes", n=i18n.fmt_int(likes)))
    if many and lives:
        bits.append(tr("seen in {count} of {count2} lives", count=len(lives), count2=len(broadcasts)))
    if first:
        bits.append(tr("first seen {when}", when=_when(first, min(lives) if lives else first, many)))
    # i18n: {facts} is a list of short facts about one person: "3 gifts worth 120 diamonds · 14 comments · 250 likes"
    summary = (tr("{facts} in this live.", facts=" · ".join(bits)) if len(broadcasts) == 1 else
               tr("{facts} across {lives} lives.", facts=" · ".join(bits), lives=len(broadcasts)))
    return Detail(name_of(who), summary, [types, gifts, comments, other])


# -- one kind of gift ------------------------------------------------------------------------
def gift_type(broadcasts: list[dict], gift: str) -> Detail:
    """Who sent one kind of gift, and every time it was sent."""
    many = len(broadcasts) > 1
    who: dict[str, dict] = {}
    each = Section(tr("Every time"), [tr("When"), tr("From"), tr("Items"), tr("Diamonds")])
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
        each.rows.append([_when(e["ts"], start, many), name_of(u), n, i18n.fmt_int(d)])
        each.people.append(u)
        each.when.append(e["ts"])
    senders = Section(tr("Who sent it"), ["#", tr("From"), tr("Times"), tr("Items"), tr("Diamonds"), tr("Share", ctx="part")])
    for i, r in enumerate(sorted(who.values(), key=lambda r: (-r["diamonds"], -r["items"])), 1):
        senders.rows.append([i, name_of(r["user"]), r["times"], r["items"], i18n.fmt_int(r['diamonds']), _pct(r["diamonds"], total)])
        senders.people.append(r["user"])
    said = {"items": i18n.fmt_int(items), "total": i18n.fmt_int(total)}
    if len(broadcasts) == 1:
        summary = ntr("Sent {items} times by {n} person, {total} diamonds in this live.",
                      "Sent {items} times by {n} people, {total} diamonds in this live.", len(who), **said)
    else:
        summary = ntr("Sent {items} times by {n} person, {total} diamonds across {lives} lives.",
                      "Sent {items} times by {n} people, {total} diamonds across {lives} lives.", len(who), lives=len(broadcasts), **said)
    return Detail(gift, summary, [senders, each])


# -- gifts of one size -----------------------------------------------------------------------
def gift_size(broadcasts: list[dict], low: int, high: int | None, label: str = "") -> Detail:
    """Every gift worth from `low` up to (not including) `high` diamonds; high=None for no upper limit."""
    many = len(broadcasts) > 1
    each = Section(tr("Every gift"), [tr("When"), tr("From"), tr("Gift"), tr("Diamonds")])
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
        each.rows.append([_when(e["ts"], start, many), name_of(u), f"{e.get('gift') or 'Gift'} ×{int(e.get('count') or 1)}", i18n.fmt_int(d)])
        each.people.append(u)
        each.when.append(e["ts"])
    senders = Section(tr("By person"), ["#", tr("From"), tr("Gifts"), tr("Diamonds"), tr("Share", ctx="part")])
    for i, r in enumerate(sorted(who.values(), key=lambda r: -r["diamonds"]), 1):
        senders.rows.append([i, name_of(r["user"]), r["times"], i18n.fmt_int(r['diamonds']), _pct(r["diamonds"], total)])
        senders.people.append(r["user"])
    label = label or (f"{low}+" if high is None else f"{low}-{high - 1}")
    said = {"count": i18n.fmt_int(len(each.rows)), "people": i18n.fmt_int(len(who)), "total": i18n.fmt_int(total)}
    summary = (tr("{count} gifts from {people} people, {total} diamonds in this live.", **said) if len(broadcasts) == 1 else
               tr("{count} gifts from {people} people, {total} diamonds across {lives} lives.", lives=len(broadcasts), **said))
    return Detail(tr("Gifts of {label} diamonds", label=label), summary, [each, senders])  # i18n: {label} is a range, "100-499" or "1000+"


# -- a stretch of time -----------------------------------------------------------------------
# what a line of a moment is, and what someone did: marked here, tr() where a row is made
KIND_TEXT = {"comment": N_("comment"), "gift": N_("gift"), "follow": N_("follow"), "share": N_("share"), "join": N_("joined")}  # i18n: nouns: a comment, a gift, a follow, a share
DID = {"follow": N_("followed"), "share": N_("shared the live"), "join": N_("joined")}  # i18n: what a viewer did


def moment(broadcasts: list[dict], start_ts: float, seconds: float = 60, title: str = "") -> Detail:
    """Everything that happened between start_ts and start_ts + seconds."""
    end_ts = start_ts + max(1.0, seconds)
    many = len(broadcasts) > 1
    all_ = Section(tr("Everything"), [tr("When"), tr("Kind"), tr("Who"), tr("What"), tr("Diamonds")])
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
            what = tr(DID[t])
            n_follow += t == "follow"
        all_.rows.append([_when(ts, start, many), tr(KIND_TEXT[t]), name_of(u), what, i18n.fmt_int(d) if d else ""])
        all_.people.append(u)
        all_.when.append(ts)
    top = Section(tr("Who gave"), ["#", tr("From"), tr("Gifts"), tr("Diamonds"), tr("Share", ctx="part")])
    for i, r in enumerate(sorted(gifts.values(), key=lambda r: -r["diamonds"]), 1):
        top.rows.append([i, name_of(r["user"]), r["gifts"], i18n.fmt_int(r['diamonds']), _pct(r["diamonds"], diamonds)])
        top.people.append(r["user"])
    talk = Section(tr("Who chatted"), ["#", tr("Viewer"), tr("Comments")])
    for i, (k, n) in enumerate(chat.most_common(), 1):
        talk.rows.append([i, name_of(users[k]), n])
        talk.people.append(users[k])
    span = tr("{start} to {end}", start=clock(start_ts - live_start), end=clock(end_ts - live_start)) if live_start else ""  # i18n: two times into a live: 12:00 to 13:00
    return Detail(title or tr("What happened at {clock}", clock=clock(start_ts - live_start)),
                  tr("{span}: {n_chat} comments, {n_gifts} gifts worth {diamonds} diamonds, {n_follow} follows, {count} people.", span=span, n_chat=i18n.fmt_int(n_chat), n_gifts=i18n.fmt_int(n_gifts), diamonds=i18n.fmt_int(diamonds), n_follow=i18n.fmt_int(n_follow), count=i18n.fmt_int(len(users))), [all_, top, talk])


# -- one battle ------------------------------------------------------------------------------
def battle(broadcasts: list[dict], bt: dict) -> Detail:
    """One battle: the sides and their scores, each side's supporters, and the gifts sent while it ran."""
    def side_name(s: dict) -> str:
        if s.get("members"):
            return " + ".join(m.get("nickname") or ("@" + m["handle"] if m.get("handle") else tr("Host")) for m in s["members"])
        return s.get("nickname") or ("@" + s["handle"] if s.get("handle") else (tr("This host") if s.get("mine") else tr("Host")))

    sides = Section(tr("Sides"), [tr("Side"), tr("Score"), ""])
    best = max((s.get("score") or 0 for s in bt.get("sides") or []), default=0)
    for s in sorted(bt.get("sides") or [], key=lambda s: -(s.get("score") or 0)):
        tags = ([tr("this host")] if s.get("mine") else []) + ([tr("winner")] if best and (s.get("score") or 0) == best and bt.get("result") != "draw" else [])
        sides.rows.append([side_name(s), i18n.fmt_int(int(s.get('score') or 0)), " · ".join(tags)])
        sides.people.append(s if s.get("handle") else None)
        for m in s.get("members") or []:
            if m.get("score") is not None:
                sides.rows.append(["    " + (m.get("nickname") or "@" + (m.get("handle") or "host")), i18n.fmt_int(int(m.get('score') or 0)), tr("own points")])
                sides.people.append(m if m.get("handle") else None)
    sup = Section(tr("Top supporters"), [tr("Side"), tr("Supporter"), tr("Points")])
    for s in bt.get("sides") or []:
        for u in s.get("top") or []:
            sup.rows.append([side_name(s), name_of(u), i18n.fmt_int(int(u.get('score') or 0))])
            sup.people.append(u)
    during = moment(broadcasts, bt["start"], max(1.0, bt["end"] - bt["start"]))
    gifts = Section(tr("Gifts in this room during the battle"), [tr("When"), tr("From"), tr("Gift"), tr("Diamonds")])
    for row, u, ts in zip(during.sections[0].rows, during.sections[0].people, during.sections[0].when):
        if row[1] == tr(KIND_TEXT["gift"]):   # the rows moment() just made, in the same language
            gifts.rows.append([row[0], row[2], row[3], row[4]])
            gifts.people.append(u)
            gifts.when.append(ts)
    text = {"won": N_("Won {mine} to {theirs} · lasted {length} · {count} gifts in this room while it ran."),
            "lost": N_("Lost {mine} to {theirs} · lasted {length} · {count} gifts in this room while it ran."),
            "draw": N_("Draw {mine} to {theirs} · lasted {length} · {count} gifts in this room while it ran.")
            }.get(bt.get("result") or "", N_("Not finished {mine} to {theirs} · lasted {length} · {count} gifts in this room while it ran."))
    return Detail(tr("Battle against {opponent}", opponent=bt['opponent']) if bt.get("opponent") else tr("Battle against another host"),
                  tr(text, mine=i18n.fmt_int(int(bt.get('mine') or 0)), theirs=i18n.fmt_int(int(bt.get('theirs') or 0)),
                     length=clock(bt['end'] - bt['start']), count=i18n.fmt_int(len(gifts.rows))), [sides, sup, gifts, during.sections[2]])
