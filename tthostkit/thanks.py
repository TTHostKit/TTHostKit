"""The thank-you list after a live: who to thank, and the words to paste. No Qt here.

`thank_you(live, history)` reads one live's saved events and the lives before it and gives back plain
lists: the top givers and what they sent, people who gave for the first time, supporters who came back
after missing lives, people on a run of lives in a row, new followers and guests. `as_text` turns that
into text ready to paste, with each name as the viewer wrote it and their @handle.

Everything comes from what the app saw while it was connected. "First time" means first among the saved
lives handed in as history, which is why the result says how many lives that was: with no history
nobody is called first-time or back, because the app cannot know.
"""
from __future__ import annotations

from collections import Counter

from .drill import Section, key_of, name_of
from .views import Tile, View, _date
from . import i18n
from .i18n import N_, ntr, tr

ABSENT = 3     # back after a gap: gave before, then no gift in this many lives in a row (the rule views.notable uses)
STREAK = 3     # in a row: gave in this live and the ones straight before it, this many or more
STYLES = [("short", N_("Short, for a caption")), ("long", N_("Longer, for a pinned comment")), ("handles", N_("Only the @handles"))]
_COPY = {"short": N_("Copy: short, for a caption"), "long": N_("Copy: longer, for a pinned comment"), "handles": N_("Copy: only the @handles")}  # the buttons
SHORT_TOP = 5  # the short text names this many top givers
LONG_LIST = 30  # the longer text names up to this many people in each of its lists, then says how many more


# -- reading the lives ----------------------------------------------------------------------------
def _events(x) -> list[dict]:
    if isinstance(x, dict):
        return x.get("events") or []
    return list(x or [])


def _user(e: dict) -> dict:
    return e.get("user") if isinstance(e.get("user"), dict) else {}


def _clean(s) -> str:
    return " ".join(str(s or "").split())


def person(u: dict | None) -> dict:
    """One person as the lists carry them: {name, handle, id, user}. `name` is the name as they wrote it,
    or their @handle when they have none; '' when the app has neither."""
    u = u if isinstance(u, dict) else {}
    nick, handle = _clean(u.get("nickname")), _clean(u.get("handle")).lstrip("@")
    return {"name": nick or (f"@{handle}" if handle else ""), "handle": handle, "id": str(u.get("id") or ""),
            "user": {"id": str(u.get("id") or ""), "handle": handle, "nickname": nick}}


def _gave(events: list[dict]) -> dict[str, int]:
    """key -> diamonds given in one live (a gift worth nothing still counts as giving)."""
    out: dict[str, int] = {}
    for e in events:
        if e.get("t") == "gift":
            k = key_of(_user(e))
            if k:
                out[k] = out.get(k, 0) + int(e.get("diamonds") or 0)
    return out


def _history(live, history) -> list[list[dict]]:
    """The earlier lives' events, oldest first. Lives given as dicts are put in order of their start, and the
    live itself (the same key or start) and anything that began after it are left out, so a caller may hand
    in every live it has."""
    rows = list(history or [])
    if rows and all(isinstance(h, dict) for h in rows):
        if isinstance(live, dict):
            start, key = live.get("start") or 0, live.get("key")
            rows = [h for h in rows if h is not live and (key is None or h.get("key") != key)
                    and (not start or (h.get("start") or 0) < start)]
        rows.sort(key=lambda h: h.get("start") or 0)
    return [_events(h) for h in rows]


def thank_you(broadcast_or_events, history, top: int = 10, absent: int = ABSENT, streak: int = STREAK) -> dict:
    """Who to thank after one live.

    broadcast_or_events: the live, as a broadcast dict (hostdata.broadcasts row: start, end, events) or as
    its list of events. history: the lives before it, the same way (dicts or lists of events), oldest first
    when they are lists.

    Returns a dict:
      top         [{name, handle, id, user, diamonds, gifts, sent}] the biggest givers, most diamonds first.
                  `sent` is text ("Rose ×12, Galaxy ×1"), `gifts` how many gifts.
      first_time  [{name, …, diamonds}] gave in this live and in none of the earlier ones.
      back        [{name, …, diamonds, missed, before}] gave before, then missed `absent` or more lives in a row.
      streak      [{name, …, diamonds, lives}] gave in this live and the `lives - 1` straight before it.
      followers   [{name, handle, id, user}] followed during the live.
      guests      [{name, handle, id, user}] joined the live as a guest.
      diamonds, gifters   totals of the live.   start   when it began (0 when only events were given).
      history_lives       how many earlier lives were looked at. 0: first_time, back and streak are empty.
      unnamed     how many givers the app has no name or handle for (they are counted but cannot be thanked).
    """
    events = _events(broadcast_or_events)
    past = _history(broadcast_or_events, history)
    total: Counter = Counter()
    count: Counter = Counter()
    sent: dict[str, Counter] = {}
    worth: dict[str, Counter] = {}
    users: dict[str, dict] = {}
    followers: dict[str, dict] = {}
    guests: dict[str, dict] = {}
    for e in events:
        t = e.get("t")
        if t == "gift":
            k = key_of(_user(e))
            if not k:
                continue
            d, n = int(e.get("diamonds") or 0), int(e.get("count") or 1)
            name = _clean(e.get("gift")) or "Gift"
            total[k] += d
            count[k] += n
            sent.setdefault(k, Counter())[name] += n
            worth.setdefault(k, Counter())[name] += d
            users[k] = _user(e)
        elif t == "follow":
            k = key_of(_user(e))
            if k:
                followers.setdefault(k, _user(e))
        elif t == "guests":
            for g in e.get("guests") or []:
                if isinstance(g, dict):
                    k = key_of(g) or str(g.get("key") or "")
                    if k and (g.get("handle") or g.get("nickname") or k not in guests):
                        guests[k] = g

    def row(k: str, **more) -> dict:
        return person(users[k]) | {"diamonds": int(total[k])} | more

    def what(k: str) -> str:
        names = sorted(sent[k], key=lambda g: (-worth[k][g], -sent[k][g], g))
        listed = ", ".join(f"{g} ×{i18n.fmt_int(sent[k][g])}" for g in names[:4])
        # i18n: {gifts} is a list of gifts, "Rose ×12, Galaxy ×1"
        return tr("{gifts} and {n} more kinds", gifts=listed, n=len(names) - 4) if len(names) > 4 else listed

    order = sorted(total, key=lambda k: (-total[k], -count[k], k))
    named = [k for k in order if person(users[k])["name"]]
    out = {"top": [row(k, gifts=int(count[k]), sent=what(k)) for k in named[:max(0, int(top))]],
           "first_time": [], "back": [], "streak": [],
           "followers": [p for p in (person(u) for u in followers.values()) if p["name"]],
           "guests": [p for p in (person(g) for g in guests.values()) if p["name"]],
           "diamonds": int(sum(total.values())), "gifters": len(total), "history_lives": len(past),
           "unnamed": len(order) - len(named),
           "start": float(broadcast_or_events.get("start") or 0) if isinstance(broadcast_or_events, dict) else 0.0}
    if not past:
        return out
    gave = [_gave(ev) for ev in past]
    last_gift: dict[str, int] = {}
    before: Counter = Counter()
    for i, g in enumerate(gave):
        for k, d in g.items():
            last_gift[k] = i
            before[k] += d
    n = len(gave)
    for k in named:
        if k not in last_gift:
            out["first_time"].append(row(k))
            continue
        missed = n - 1 - last_gift[k]
        if missed >= max(1, int(absent)):
            out["back"].append(row(k, missed=missed, before=int(before[k])))
        run = 1
        for g in reversed(gave):
            if k not in g:
                break
            run += 1
        if run >= max(2, int(streak)):
            out["streak"].append(row(k, lives=run))
    out["back"].sort(key=lambda r: -r["before"])
    out["streak"].sort(key=lambda r: (-r["lives"], -r["diamonds"]))
    return out


# -- the words --------------------------------------------------------------------------------------
def mention(p: dict) -> str:
    """'Maya (@maya.demo)', or just the @handle or the name when that is all there is."""
    name, handle = p.get("name") or "", p.get("handle") or ""
    if handle and name and name != f"@{handle}":
        return f"{name} (@{handle})"
    return f"@{handle}" if handle else name


def _listed(people: list[dict], limit: int, fn=mention) -> str:
    shown = [fn(p) for p in people[:limit]]
    more = len(people) - len(shown)
    if more > 0:
        return tr("{names} and {n} more", names=", ".join(shown), n=i18n.fmt_int(more))  # i18n: {names} is a list of people, "Maya, Leo, Sam"
    if len(shown) > 1:
        return tr("{names} and {last}", names=", ".join(shown[:-1]), last=shown[-1])  # i18n: a list of people: "Maya, Leo and Sam"
    return shown[-1] if shown else ""


def as_text(result: dict, style: str = "short") -> str:
    """Text ready to paste. style: 'short' (one or two sentences for a caption), 'long' (a list for a pinned
    comment) or 'handles' (only the @handles of the top givers, with a space between). '' when there is
    nobody to thank. Names are as each viewer wrote them; nothing is added to the text but the thanks."""
    top = result.get("top") or []
    first, back, run = result.get("first_time") or [], result.get("back") or [], result.get("streak") or []
    fol, guests = result.get("followers") or [], result.get("guests") or []
    if style == "handles":
        return " ".join(f"@{p['handle']}" for p in top if p.get("handle"))
    if style == "long":
        lines: list[str] = []
        if top:
            lines.append(tr("Thank you to the top supporters of this live:"))
            lines += [tr("{i}. {name}: {diamonds} diamonds", i=i, name=mention(p), diamonds=i18n.fmt_int(p['diamonds'])) for i, p in enumerate(top, 1)]
        # i18n: in each, {names} is a list of people
        for text, people, fn in (
                (N_("First gift here: {names}"), first, mention),
                (N_("Welcome back: {names}"), back, mention),
                (N_("Giving live after live: {names}"), run, lambda p: tr("{mention}, {lives} lives in a row", mention=mention(p), lives=p['lives'])),
                (N_("Thank you to the guests: {names}"), guests, mention),
                (N_("Welcome to the new followers: {names}"), fol, mention)):
            if people:
                lines += ["", tr(text, names=_listed(people, LONG_LIST, fn))]
        return "\n".join(lines).strip()
    parts = []
    if top:
        parts.append(tr("Thank you to the top supporters of this live: {listed}.", listed=_listed(top[:SHORT_TOP], SHORT_TOP)))
    extra = [x for x in (ntr("{n} first-time gifter", "{n} first-time gifters", len(first)) if first else "",
                         ntr("{n} new follower", "{n} new followers", len(fol)) if fol else "") if x]
    if len(extra) == 2:
        # i18n: {a} is "3 first-time gifters", {b} is "2 new followers"
        parts.append(tr("Welcome to {a} and {b}.", a=extra[0], b=extra[1]))
    elif extra:
        # i18n: {a} is "3 first-time gifters" or "2 new followers"
        parts.append(tr("Welcome to {a}.", a=extra[0]))
    if not top and guests:
        parts.append(tr("Thank you to the guests: {listed}.", listed=_listed(guests, SHORT_TOP)))
    return " ".join(parts)


# -- the view ---------------------------------------------------------------------------------------
def view(live: dict | None, history: list[dict], top: int = 10) -> View:
    """The thank-you list of one live as a View, with the texts as its copy buttons (View.actions)."""
    v = View("thanks", tr("Who should I thank after this live?"))
    if not live:
        v.answer = [tr("No live was saved in this period. The list appears here after a live the app was connected to.")]
        return v
    r = thank_you(live, history, top)
    when = _date(live.get("start") or 0)
    if not (r["gifters"] or r["followers"] or r["guests"]):
        v.answer = [tr("The newest live in this period ({when}) has no gifts, new followers or guests saved, so there is nobody to list.", when=when)]
        return v
    n = r["history_lives"]
    v.answer = [tr("The newest live in this period: {when}. {gifters} people gave {diamonds} diamonds.", when=when, gifters=i18n.fmt_int(r['gifters']), diamonds=i18n.fmt_int(r['diamonds']))]
    if r["top"]:
        v.answer.append(tr("Biggest giver: {name_of}, {diamonds} diamonds ({sent}).", name_of=name_of(r['top'][0]['user']), diamonds=i18n.fmt_int(r['top'][0]['diamonds']), sent=r['top'][0]['sent']))
    if n:
        v.answer.append(ntr("Against the {n} saved live before it: {first} gave for the first time, "
                            "{back} came back after missing {absent} or more, and {streak} gave in {row} or more lives in a row.",
                            "Against the {n} saved lives before it: {first} gave for the first time, "
                            "{back} came back after missing {absent} or more, and {streak} gave in {row} or more lives in a row.",
                            n, first=i18n.fmt_int(len(r['first_time'])), back=i18n.fmt_int(len(r['back'])), absent=ABSENT,
                            streak=i18n.fmt_int(len(r['streak'])), row=STREAK))
    else:
        v.answer.append(tr("This is the first saved live, so nobody can be called first-time or back yet."))
    v.tiles = [Tile(tr("Diamonds"), i18n.fmt_int(r['diamonds']), tr("from {gifters} givers", gifters=i18n.fmt_int(r['gifters'])), "sparkles", "warning"),
               Tile(tr("First-time givers"), i18n.fmt_int(len(r['first_time'])) if n else "–", tr("against earlier saved lives") if n else tr("no earlier live to compare"), "gift", "accent"),
               Tile(tr("Back after a gap"), i18n.fmt_int(len(r['back'])) if n else "–", tr("missed {absent} lives or more", absent=ABSENT) if n else tr("no earlier live to compare"), "heart", "live"),
               Tile(tr("New followers"), i18n.fmt_int(len(r['followers'])), tr("followed during the live"), "user-plus", "info")]

    def table(title: str, heads: list[str], people: list[dict], cells) -> None:
        s = Section(title, [tr("Person")] + heads)
        for p in people:
            s.rows.append([name_of(p["user"])] + cells(p))
            s.people.append(p["user"])
            s.when.append(None)
        v.tables.append(s)

    table(tr("Top givers"), [tr("Diamonds"), tr("Gifts"), tr("What they sent")], r["top"], lambda p: [i18n.fmt_int(p['diamonds']), i18n.fmt_int(p['gifts']), p["sent"]])
    table(tr("First-time givers"), [tr("Diamonds")], r["first_time"], lambda p: [i18n.fmt_int(p['diamonds'])])
    table(tr("Back after a gap"), [tr("Diamonds"), tr("Lives missed"), tr("Diamonds before")], r["back"],
          lambda p: [i18n.fmt_int(p['diamonds']), p["missed"], i18n.fmt_int(p['before'])])
    table(tr("Giving live after live"), [tr("Diamonds"), tr("Lives in a row")], r["streak"], lambda p: [i18n.fmt_int(p['diamonds']), p["lives"]])
    table(tr("Guests"), [], r["guests"], lambda p: [])
    table(tr("New followers"), [], r["followers"], lambda p: [])
    for style, _label in STYLES:
        text = as_text(r, style)
        if text:
            v.actions.append({"label": tr(_COPY[style]), "copy": text,
                              "tip": tr("Copy this text to the clipboard, ready to paste into TikTok")})
    v.note = tr("Made from the gifts, follows and guests the app saw while it was connected to this live. First-time, back and in a row are "
                "judged against the saved lives before it, not against lives the app did not record.")
    if r["unnamed"]:   # a second whole sentence
        v.note += " " + ntr("{n} giver had no name the app could read and cannot be listed.",
                            "{n} givers had no name the app could read and cannot be listed.", r["unnamed"])
    return v
