"""One gifter in depth, for a host: what they give, when, in which lives and how that is changing.
Works over all lives ("over time") or inside one live. No Qt here.

Broadcasts are the dicts from hostdata.broadcasts(): oldest first, each with start, end, key,
title and events (the timed records of that live)."""
from __future__ import annotations

import statistics
import time
from collections import Counter

from .battle import battles_from_events
from .battle import in_battle as during_battle
from . import i18n
from .i18n import N_, tr

# (key, name, what it means): the two texts are marked here and translated by whoever shows them, tr(name)
SEGMENTS = [("whale", N_("Whale"), N_("Gives a large share of all your diamonds")),   # i18n: a kind of gifter: one of the biggest
            ("regular", N_("Regular"), N_("Gives in live after live")),               # i18n: a kind of gifter
            ("new", N_("New"), N_("Started giving in your most recent lives")),       # i18n: a kind of gifter
            ("lapsed", N_("Lapsed"), N_("Used to give, missing from your recent lives")),   # i18n: a kind of gifter
            ("oneoff", N_("One-time"), N_("Gave in a single live only")),             # i18n: a kind of gifter
            ("occasional", N_("Occasional"), N_("Gives now and then"))]               # i18n: a kind of gifter
SEGMENT_NAME = {k: n for k, n, _d in SEGMENTS}


def _uid(u: dict | None) -> str:
    u = u if isinstance(u, dict) else {}
    return str(u.get("id") or "") or ("@" + str(u.get("handle") or "").lower() if u.get("handle") else "")


def _is(u: dict | None, who: dict) -> bool:
    u = u if isinstance(u, dict) else {}
    if who.get("id") and str(u.get("id") or "") == str(who["id"]):
        return True
    h = str(who.get("handle") or "").lstrip("@").lower()
    return bool(h) and str(u.get("handle") or "").lower() == h


def _gift_rows(b: dict, who: dict) -> list[dict]:
    return [e for e in b["events"] if e.get("t") == "gift" and _is(e.get("user"), who)]


def _totals(b: dict) -> Counter:
    c: Counter = Counter()
    for e in b["events"]:
        if e.get("t") == "gift":
            k = _uid(e.get("user"))
            if k:  # a gift with no sender is nobody: it is not a person to rank or sort into a segment
                c[k] += int(e.get("diamonds") or 0)
    return c


def in_scope(broadcasts: list[dict], days: float | None = None, key: str | None = None, now: float | None = None) -> list[dict]:
    """The lives a view covers: one live (by key), the last `days` days, or all of them."""
    if key:
        return [b for b in broadcasts if b["key"] == key]
    if days:
        cut = (now or time.time()) - days * 86400
        return [b for b in broadcasts if b["end"] >= cut]
    return list(broadcasts)


def live_detail(b: dict, who: dict) -> dict:
    """One person in one live: every gift with its minute, the running total, their rank and share
    in that live, and how much they gave while a battle or a guest was on."""
    gifts = _gift_rows(b, who)
    battles = battles_from_events(b["events"])
    guest_on: list[tuple[float, float]] = []
    on_since: float | None = None
    for e in b["events"]:
        if e.get("t") == "guests":
            live_now = any(isinstance(g, dict) and not g.get("left") for g in (e.get("guests") or []))
            if live_now and on_since is None:
                on_since = e["ts"]
            elif not live_now and on_since is not None:
                guest_on.append((on_since, e["ts"]))
                on_since = None
    if on_since is not None:
        guest_on.append((on_since, b["end"]))
    rows, total, in_battle, with_guest, series = [], 0, 0, 0, []
    for e in gifts:
        d = int(e.get("diamonds") or 0)
        total += d
        bt = during_battle(e["ts"], battles)
        gs = any(a <= e["ts"] <= z for a, z in guest_on)
        in_battle += d if bt else 0
        with_guest += d if gs else 0
        rows.append({"ts": e["ts"], "pos": e["ts"] - b["start"], "gift": e.get("gift") or "Gift",
                     "count": int(e.get("count") or 1), "diamonds": d, "battle": bt, "guest": gs})
        series.append((e["ts"], total))
    tot = _totals(b)
    ranked = [u for u, _v in tot.most_common()]
    me = next((u for u in ranked if (who.get("id") and u == str(who["id"])) or
               (who.get("handle") and u == "@" + str(who["handle"]).lstrip("@").lower())), None)
    live_total = sum(tot.values())
    comments = sum(1 for e in b["events"] if e.get("t") == "comment" and _is(e.get("user"), who))
    first = rows[0]["pos"] if rows else None
    return {"key": b["key"], "start": b["start"], "end": b["end"], "title": b.get("title") or "", "gifts": rows,
            "diamonds": total, "gift_events": len(rows), "items": sum(r["count"] for r in rows), "comments": comments,
            "rank": ranked.index(me) + 1 if me in ranked else None, "gifters": len(tot),
            "share": total / live_total if live_total else 0.0, "first_gift_min": first / 60 if first is not None else None,
            "in_battle": in_battle, "with_guest": with_guest, "series": series, "battles": len(battles),
            "present": bool(rows or comments)}


def segment_of(lives: list[dict], share: float, rank: int | None) -> str:
    """lives: one live_detail-like dict per broadcast (oldest first) with 'diamonds'."""
    gave = [i for i, x in enumerate(lives) if x["diamonds"] > 0]
    n = len(lives)
    if not gave:
        return "occasional"
    recent = max(1, min(3, n))
    in_recent = any(i >= n - recent for i in gave)
    if share >= 0.10 or (rank is not None and rank <= 3 and sum(x["diamonds"] for x in lives) >= 1000):
        return "whale" if in_recent or n <= recent else "lapsed"
    if len(gave) == 1:
        return "new" if n > 1 and gave[0] >= n - recent and n > recent else "oneoff"
    if not in_recent:
        return "lapsed"
    if gave[0] >= n - recent and n > recent:
        return "new"
    if len(gave) >= 3 and len(gave) >= 0.5 * (n - gave[0]):
        return "regular"
    return "occasional"


def trend_of(lives: list[dict]) -> tuple[str, float]:
    """('rising' | 'steady' | 'fading' | 'new', change) comparing their recent lives with the ones before,
    counted from the first live they gave in. change is the ratio recent / earlier - 1."""
    gave = [i for i, x in enumerate(lives) if x["diamonds"] > 0]
    if not gave:
        return "steady", 0.0
    span = lives[gave[0]:]
    if len(span) < 4:
        return "new", 0.0
    half = max(2, len(span) // 2)
    early = statistics.fmean(x["diamonds"] for x in span[:-half])
    late = statistics.fmean(x["diamonds"] for x in span[-half:])
    if early <= 0:
        return ("rising", 1.0) if late > 0 else ("steady", 0.0)
    ch = late / early - 1
    return ("rising" if ch >= 0.25 else "fading" if ch <= -0.25 else "steady"), ch


def profile(broadcasts: list[dict], who: dict, days: float | None = None, key: str | None = None,
            rate: float = 0.005, now: float | None = None) -> dict:
    """Everything about one gifter over the chosen lives.

    The segment and trend always look at all lives (they describe the person, not the view);
    every number, table and pattern covers the chosen scope only."""
    now = now or time.time()
    scope = in_scope(broadcasts, days, key, now)
    all_lives = [live_detail(b, who) for b in broadcasts]
    by_key = {x["key"]: x for x in all_lives}
    lives = [by_key[b["key"]] for b in scope]
    tot: Counter = Counter()
    for b in scope:
        tot.update(_totals(b))
    ranked = [u for u, _v in tot.most_common()]
    ids = {str(who.get("id") or ""), "@" + str(who.get("handle") or "").lstrip("@").lower()} - {"", "@"}
    me = next((u for u in ranked if u in ids), None)
    diamonds = sum(x["diamonds"] for x in lives)
    grand = sum(tot.values())
    gifts = [g for x in lives for g in x["gifts"]]
    by_gift: Counter = Counter()
    by_gift_d: Counter = Counter()
    for g in gifts:
        by_gift[g["gift"]] += g["count"]
        by_gift_d[g["gift"]] += g["diamonds"]
    gave = [x for x in lives if x["diamonds"] > 0]
    firsts = [x["first_gift_min"] for x in gave if x["first_gift_min"] is not None]
    sizes = sorted(g["diamonds"] for g in gifts)
    # where in a live their diamonds fall: thirds of each live's length
    thirds = [0, 0, 0]
    for x in gave:
        length = max(60.0, x["end"] - x["start"])
        for g in x["gifts"]:
            thirds[min(2, int(3 * max(0.0, g["pos"]) / length))] += g["diamonds"]
    all_tot: Counter = Counter()
    for b in broadcasts:
        all_tot.update(_totals(b))
    all_d = sum(x["diamonds"] for x in all_lives)
    all_rank_list = [u for u, _v in all_tot.most_common()]
    all_me = next((u for u in all_rank_list if u in ids), None)
    all_share = all_d / sum(all_tot.values()) if all_tot else 0.0
    seg = segment_of(all_lives, all_share, all_rank_list.index(all_me) + 1 if all_me in all_rank_list else None)
    trend, change = trend_of(all_lives)
    big = max(gifts, key=lambda g: g["diamonds"], default=None)
    seen = [x for x in lives if x["present"]]
    out = {
        "diamonds": diamonds, "value": diamonds * rate, "gift_events": len(gifts), "items": sum(g["count"] for g in gifts),
        "comments": sum(x["comments"] for x in lives), "lives_total": len(scope), "lives_gave": len(gave),
        "lives_seen": len(seen), "rank": ranked.index(me) + 1 if me in ranked else None, "gifters": len(tot),
        "share": diamonds / grand if grand else 0.0, "avg_per_live": diamonds / len(gave) if gave else 0.0,
        "biggest": big, "usual_gift": statistics.median(sizes) if sizes else 0,
        "first_seen": min((x["start"] for x in seen), default=None), "last_seen": max((x["start"] for x in seen), default=None),
        "first_gift_min": statistics.median(firsts) if firsts else None,
        "thirds": [t / diamonds if diamonds else 0.0 for t in thirds],
        "in_battle": sum(x["in_battle"] for x in lives), "with_guest": sum(x["with_guest"] for x in lives),
        "favourites": [{"gift": g, "count": by_gift[g], "diamonds": d, "share": d / diamonds if diamonds else 0.0}
                       for g, d in by_gift_d.most_common()],
        "lives": lives, "segment": seg, "trend": trend, "trend_change": change,
        "series": [(x["start"], x["diamonds"]) for x in lives] if not key else (lives[0]["series"] if lives else []),
    }
    out["patterns"] = patterns(out, bool(key))
    return out


def patterns(p: dict, one_live: bool) -> list[str]:
    """Plain sentences a host can act on. Only what the numbers support; nothing when there is too little."""
    out: list[str] = []
    d = p["diamonds"]
    if d <= 0:
        return [tr("No gifts from this person in the lives covered here.")]
    if not one_live and p["lives_total"] > 1:
        if p["lives_seen"] > p["lives_gave"]:
            out.append(tr("Gave in {gave} of {total} lives, and was in the room for {seen}.", gave=p['lives_gave'], total=p['lives_total'], seen=p['lives_seen']))
        else:
            out.append(tr("Gave in {gave} of {total} lives.", gave=p['lives_gave'], total=p['lives_total']))
        change = f"{p['trend_change']:+.0%}"
        out.append({"rising": tr("Giving more lately ({change} against their earlier lives).", change=change),
                    "fading": tr("Giving less lately ({change} against their earlier lives).", change=change),
                    "steady": tr("Giving about the same as before."),
                    "new": tr("Too few lives yet to call a trend.")}[p["trend"]])
    if p["first_gift_min"] is not None:
        out.append(tr("First gift usually comes about {first_gift_min} minutes into the live.", first_gift_min=i18n.fmt_num(p['first_gift_min'], 0)))
    a, b, c = p["thirds"]
    if max(a, b, c) >= 0.55 and p["gift_events"] >= 4:
        text = [N_("{share} of their diamonds come in the first third of a live."), N_("{share} of their diamonds come in the middle of a live."),
                N_("{share} of their diamonds come in the last third of a live.")][[a, b, c].index(max(a, b, c))]
        out.append(tr(text, share=f"{max(a, b, c):.0%}"))
    if p["in_battle"] and d:
        out.append(tr("{in_battle:.0%} of their diamonds were sent during battles.", in_battle=p['in_battle'] / d))
    if p["with_guest"] and d:
        out.append(tr("{with_guest:.0%} were sent while a guest was on screen.", with_guest=p['with_guest'] / d))
    fav = p["favourites"]
    if fav:
        out.append(tr("Favourite gift: {gift} ({count} sent, {share:.0%} of their diamonds).", gift=fav[0]['gift'], count=i18n.fmt_int(fav[0]['count']), share=fav[0]['share']))
    if p["biggest"] and p["usual_gift"] and p["biggest"]["diamonds"] >= 5 * p["usual_gift"] and p["gift_events"] >= 5:
        out.append(tr("Usually sends about {usual_gift} diamonds at a time; the biggest single gift was {diamonds}.", usual_gift=i18n.fmt_num(p['usual_gift'], 0), diamonds=i18n.fmt_int(p['biggest']['diamonds'])))
    return out


def segments(broadcasts: list[dict]) -> dict:
    """Every gifter sorted into a segment. Returns {"rows": [{key, name, about, people, diamonds, share}],
    "people": {user key: segment}} over all the given lives."""
    per: dict[str, list[int]] = {}
    for i, b in enumerate(broadcasts):
        for u, d in _totals(b).items():
            per.setdefault(u, [0] * len(broadcasts))[i] = d
    grand = sum(sum(v) for v in per.values())
    ranked = sorted(per, key=lambda u: -sum(per[u]))
    who: dict[str, str] = {}
    agg: dict[str, list[int]] = {k: [0, 0] for k, _n, _d in SEGMENTS}
    for rank, u in enumerate(ranked, 1):
        lives = [{"diamonds": d} for d in per[u]]
        total = sum(per[u])
        seg = segment_of(lives, total / grand if grand else 0.0, rank)
        who[u] = seg
        agg[seg][0] += 1
        agg[seg][1] += total
    rows = [{"key": k, "name": n, "about": d, "people": agg[k][0], "diamonds": agg[k][1],
             "share": agg[k][1] / grand if grand else 0.0} for k, n, d in SEGMENTS]
    return {"rows": rows, "people": who, "gifters": len(per), "diamonds": grand}
