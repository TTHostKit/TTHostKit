"""Analytics for hosts and for their gifters, over many lives. No Qt here.

- audience(): everyone seen in one live and what they did.
- host_scorecard(): how a host's lives are going: reach, engagement, money, growth, loyalty, battles.
- gifter_board(): every gifter with segment and trend, who is rising or slipping away, and how
  many come back.

Broadcasts are the dicts from hostdata.broadcasts(): oldest first, each with start, end, key,
events and "a" (the per-live analysis from insights.analyse)."""
from __future__ import annotations

import statistics
import time
from collections import Counter

from . import gifters
from .battle import battles_from_events

FIELDS = ("comments", "gifts", "diamonds", "likes", "follows", "shares", "joins")


def _key(u: dict | None) -> str:
    u = u if isinstance(u, dict) else {}
    return str(u.get("id") or "") or ("@" + str(u.get("handle") or "").lower() if u.get("handle") else "")


def role_of(r: dict) -> str:
    if r["diamonds"] > 0 or r["gifts"] > 0:
        return "Gifter"
    if r["comments"] > 0:
        return "Chatter"
    if r["follows"] or r["shares"]:
        return "Supporter"
    if r["likes"] > 0:
        return "Liker"
    return "Watcher"


def audience(events: list[dict]) -> list[dict]:
    """Everyone seen in a live: {id, handle, nickname, comments, gifts, diamonds, likes, follows, shares,
    joins, first, last, role}, biggest contributors first.

    Counts come from the saved events. People who only watched (and how often each person joined)
    come from the audience summary the app writes when a connection closes; lives saved by older
    versions have no summary, so their silent viewers are not known."""
    rows: dict[str, dict] = {}

    def rec(u: dict | None, ts: float) -> dict | None:
        k = _key(u)
        if not k:
            return None
        r = rows.get(k)
        if r is None:
            r = rows[k] = {"id": str((u or {}).get("id") or ""), "handle": (u or {}).get("handle") or "",
                           "nickname": (u or {}).get("nickname") or "", "first": ts, "last": ts, **{f: 0 for f in FIELDS}}
        else:
            r["handle"] = r["handle"] or (u or {}).get("handle") or ""
            r["nickname"] = r["nickname"] or (u or {}).get("nickname") or ""
            if ts:
                r["first"] = min(r["first"] or ts, ts)
                r["last"] = max(r["last"], ts)
        return r

    summaries: list[dict] = []
    for e in events:
        t, ts = e.get("t"), e.get("ts") or 0
        if t == "comment":
            r = rec(e.get("user"), ts)
            if r:
                r["comments"] += 1
        elif t == "gift":
            r = rec(e.get("user"), ts)
            if r:
                r["gifts"] += int(e.get("count") or 1)
                r["diamonds"] += int(e.get("diamonds") or 0)
        elif t in ("follow", "share", "join"):
            r = rec(e.get("user"), ts)
            if r:
                r[t + "s"] += 1
        elif t == "likes":
            for x in e.get("by") or []:
                r = rec(x.get("user"), ts)
                if r:
                    r["likes"] += int(x.get("count") or 0)
        elif t == "people":
            summaries.append(e)
    for s in summaries:  # silent viewers, and joins and likes the events alone do not carry
        seen_here: dict[str, dict] = {}
        for x in s.get("rows") or []:
            k = _key(x.get("user"))
            if k:
                seen_here[k] = x
        for k, x in seen_here.items():
            r = rec(x.get("user"), x.get("first") or s.get("ts") or 0)
            if r is None:
                continue
            r["last"] = max(r["last"], x.get("last") or 0)
            r["_joins"] = r.get("_joins", 0) + int(x.get("joins") or 0)
            r["_likes"] = r.get("_likes", 0) + int(x.get("likes") or 0)
    out = []
    for r in rows.values():
        r["joins"] = max(r["joins"], r.pop("_joins", 0))
        r["likes"] = max(r["likes"], r.pop("_likes", 0))
        r["role"] = role_of(r)
        out.append(r)
    out.sort(key=lambda r: (-r["diamonds"], -r["comments"], -r["likes"], -r["joins"]))
    return out


def audience_summary(rows: list[dict]) -> dict:
    roles = Counter(r["role"] for r in rows)
    return {"people": len(rows), "roles": dict(roles), **{f: sum(r[f] for r in rows) for f in FIELDS}}


# -- host -------------------------------------------------------------------------------------
def _safe_div(a: float, b: float) -> float:
    return a / b if b else 0.0


def _change(values: list[float]) -> float | None:
    """Recent half against the earlier half, as a ratio - 1. None when there are too few lives."""
    if len(values) < 4:
        return None
    half = len(values) // 2
    early, late = statistics.fmean(values[:-half]), statistics.fmean(values[-half:])
    if early <= 0:
        return None
    return late / early - 1


def host_scorecard(broadcasts: list[dict], rate: float = 0.005) -> dict:
    """How a host's lives are going.

    Returns {"lives": [per live], "totals": {...}, "averages": {...}, "changes": {metric: ratio or None},
             "best": {metric: live}, "loyalty": [{label, people, share}], "returning_share",
             "battles": {played, won, lost, draw, diamonds_in, share_in}, "weeks", "lives_per_week"}.
    Per live: start, key, minutes, peak, avg_viewers, comments, chatters, diamonds, value, gifts, gifters, follows,
    likes, shares, people, new_people, returning, diamonds_per_hour, comments_per_viewer_hour, gift_conversion,
    follows_per_hour, battles, battles_won."""
    lives: list[dict] = []
    seen_before: set[str] = set()
    attended: Counter = Counter()
    played = won = lost = draw = 0
    d_battle = 0
    for b in broadcasts:
        a = b.get("a") or {}
        ev = b["events"]
        hours = max(1 / 60, (b["end"] - b["start"]) / 3600)
        people = set()
        chatters, gifter_set = set(), set()
        likes = shares = 0
        for e in ev:
            t = e.get("t")
            if t in ("comment", "gift", "follow", "share", "join"):
                k = _key(e.get("user"))
                if k:
                    people.add(k)
                    if t == "comment":
                        chatters.add(k)
                    elif t == "gift":
                        gifter_set.add(k)
                if t == "share":
                    shares += 1
            elif t == "stats":
                likes = max(likes, int(e.get("likes") or 0))
            elif t == "likes":
                people.update(k for k in (_key(x.get("user")) for x in e.get("by") or []) if k)
            elif t == "people":
                people.update(k for k in (_key(x.get("user")) for x in e.get("rows") or []) if k)
        bts = battles_from_events(ev)
        in_battle = 0
        if bts:
            for e in ev:
                if e.get("t") == "gift" and any(x["start"] <= e["ts"] <= x["end"] + 5 for x in bts):
                    in_battle += int(e.get("diamonds") or 0)
        diamonds = int(a.get("diamonds") or sum(int(e.get("diamonds") or 0) for e in ev if e.get("t") == "gift"))
        comments = int(a.get("comments") or sum(1 for e in ev if e.get("t") == "comment"))
        avg_v = float(a.get("avg_viewers") or 0)
        new = people - seen_before
        active = chatters | gifter_set
        lives.append({
            "start": b["start"], "end": b["end"], "key": b["key"], "title": b.get("title") or "", "minutes": hours * 60,
            "peak": int(a.get("peak_viewers") or 0), "avg_viewers": avg_v, "comments": comments, "chatters": len(chatters),
            "diamonds": diamonds, "value": diamonds * rate, "gifts": int(a.get("gifts") or 0), "gifters": len(gifter_set),
            "follows": int(a.get("follows") or sum(1 for e in ev if e.get("t") == "follow")), "likes": likes, "shares": shares,
            "people": len(people), "new_people": len(new), "returning": len(people) - len(new),
            "diamonds_per_hour": diamonds / hours, "follows_per_hour": _safe_div(int(a.get("follows") or 0), hours),
            "comments_per_viewer_hour": _safe_div(comments, avg_v * hours),
            "gift_conversion": _safe_div(len(gifter_set), len(active)),
            "battles": len(bts), "battles_won": sum(1 for x in bts if x["result"] == "won"), "diamonds_in_battles": in_battle})
        for k in people:
            attended[k] += 1
        seen_before |= people
        played += len(bts)
        won += sum(1 for x in bts if x["result"] == "won")
        lost += sum(1 for x in bts if x["result"] == "lost")
        draw += sum(1 for x in bts if x["result"] == "draw")
        d_battle += in_battle
    n = len(lives)
    tot = {k: sum(x[k] for x in lives) for k in ("minutes", "comments", "diamonds", "value", "gifts", "follows", "likes",
                                                 "shares")}
    tot["lives"] = n
    tot["people"] = len(attended)
    tot["hours"] = tot["minutes"] / 60
    avg = {k: (statistics.fmean(x[k] for x in lives) if lives else 0.0)
           for k in ("minutes", "peak", "avg_viewers", "comments", "diamonds", "follows", "people", "diamonds_per_hour",
                     "comments_per_viewer_hour", "gift_conversion")}
    changes = {k: _change([float(x[k]) for x in lives])
               for k in ("peak", "avg_viewers", "comments", "diamonds", "follows", "people", "diamonds_per_hour",
                         "comments_per_viewer_hour", "gift_conversion")}
    best = {k: max(lives, key=lambda x: x[k]) for k in ("peak", "diamonds", "comments", "follows")} if lives else {}
    buckets = [("Came once", 1, 1), ("2 to 3 lives", 2, 3), ("4 to 9 lives", 4, 9), ("10 or more lives", 10, 10 ** 9)]
    loyalty = []
    for label, lo, hi in buckets:
        c = sum(1 for v in attended.values() if lo <= v <= hi)
        loyalty.append({"label": label, "people": c, "share": _safe_div(c, len(attended))})
    span = (lives[-1]["end"] - lives[0]["start"]) if lives else 0
    weeks = max(1.0, span / (7 * 86400))
    return {"lives": lives, "totals": tot, "averages": avg, "changes": changes, "best": best, "loyalty": loyalty,
            "returning_share": _safe_div(sum(1 for v in attended.values() if v >= 2), len(attended)),
            "battles": {"played": played, "won": won, "lost": lost, "draw": draw, "diamonds_in": d_battle,
                        "share_in": _safe_div(d_battle, tot["diamonds"])},
            "weeks": weeks, "lives_per_week": n / weeks}


def host_takeaways(sc: dict) -> list[str]:
    """Plain sentences for the host. Only what the numbers support."""
    out: list[str] = []
    n = sc["totals"]["lives"]
    if n == 0:
        return ["No saved lives yet for this account."]
    ch = sc["changes"]

    def moved(key: str, what: str) -> None:
        v = ch.get(key)
        if v is not None and abs(v) >= 0.15:
            out.append(f"{what} {'up' if v > 0 else 'down'} {abs(v):.0%} in your recent lives against the earlier ones.")

    moved("diamonds", "Diamonds per live are")
    moved("avg_viewers", "Average viewers are")
    moved("comments_per_viewer_hour", "Chat per viewer is")
    moved("follows", "New followers per live are")
    if n < 4:
        out.append(f"Only {n} saved live{'s' if n != 1 else ''} so far: trends appear from four lives on.")
    if sc["totals"]["people"]:
        out.append(f"{sc['returning_share']:.0%} of the {sc['totals']['people']:,} people seen came to more than one live.")
    conv = sc["averages"]["gift_conversion"]
    if conv:
        out.append(f"On average {conv:.0%} of the people who take part in a live send a gift.")
    bt = sc["battles"]
    if bt["played"]:
        out.append(f"Battles: {bt['won']} won, {bt['lost']} lost" + (f", {bt['draw']} drawn" if bt["draw"] else "") +
                   f"; {bt['share_in']:.0%} of all diamonds arrived during battles.")
    best = sc["best"].get("diamonds")
    if best and n > 1:
        out.append("Best live for diamonds: " + time.strftime("%a %d %b", time.localtime(best["start"])) +
                   f" with {best['diamonds']:,}.")
    return out


# -- gifters ----------------------------------------------------------------------------------
def gifter_board(broadcasts: list[dict], recent: int = 3) -> dict:
    """Every gifter of a host.

    Returns {"rows": [{id, handle, nickname, diamonds, gifts, lives, first, last, avg_per_live, share, rank,
                      segment, trend, change, recent, before}] by diamonds,
             "movers_up", "movers_down": rows by change in their latest `recent` lives against the `recent` before,
             "at_risk": lapsed or fading gifters by lifetime diamonds, "newcomers": new gifters by diamonds,
             "repeat_rate": share of gifters who gave in 2+ lives,
             "retention": [{live start, new_gifters, came_back, rate}] for each live's first-time gifters,
             "gifters", "diamonds"}."""
    n = len(broadcasts)
    per: dict[str, list[int]] = {}
    items: Counter = Counter()
    info: dict[str, dict] = {}
    first: dict[str, float] = {}
    last: dict[str, float] = {}
    for i, b in enumerate(broadcasts):
        for e in b["events"]:
            if e.get("t") != "gift":
                continue
            u = e.get("user") if isinstance(e.get("user"), dict) else {}
            k = _key(u)
            if not k:
                continue
            per.setdefault(k, [0] * n)[i] += int(e.get("diamonds") or 0)
            items[k] += int(e.get("count") or 1)
            cur = info.setdefault(k, {"id": str(u.get("id") or ""), "handle": "", "nickname": ""})
            cur["handle"] = cur["handle"] or u.get("handle") or ""
            cur["nickname"] = cur["nickname"] or u.get("nickname") or ""
            first[k] = min(first.get(k, e["ts"]), e["ts"])
            last[k] = max(last.get(k, e["ts"]), e["ts"])
    grand = sum(sum(v) for v in per.values())
    ranked = sorted(per, key=lambda k: -sum(per[k]))
    rows = []
    for rank, k in enumerate(ranked, 1):
        v = per[k]
        total = sum(v)
        gave = [x for x in v if x > 0]
        lives = [{"diamonds": d} for d in v]
        trend, change = gifters.trend_of(lives)
        rec = sum(v[-recent:])
        before = sum(v[-2 * recent:-recent]) if n >= 2 * recent else sum(v[:-recent]) if n > recent else 0
        rows.append({**info[k], "key": k, "diamonds": total, "gifts": items[k], "lives": len(gave), "first": first[k],
                     "last": last[k], "avg_per_live": total / len(gave) if gave else 0.0,
                     "share": total / grand if grand else 0.0, "rank": rank,
                     "segment": gifters.segment_of(lives, total / grand if grand else 0.0, rank),
                     "trend": trend, "change": change, "recent": rec, "before": before})
    up = sorted((r for r in rows if r["recent"] > r["before"] and r["before"] > 0), key=lambda r: -(r["recent"] - r["before"]))
    down = sorted((r for r in rows if r["recent"] < r["before"]), key=lambda r: r["recent"] - r["before"])
    risk = sorted((r for r in rows if r["segment"] == "lapsed" or r["trend"] == "fading"), key=lambda r: -r["diamonds"])
    new = sorted((r for r in rows if r["segment"] == "new"), key=lambda r: -r["diamonds"])
    retention = []
    for i, b in enumerate(broadcasts):
        firsts = [k for k, v in per.items() if v[i] > 0 and not any(v[:i])]
        back = sum(1 for k in firsts if any(per[k][i + 1:]))
        if firsts and i < n - 1:
            retention.append({"start": b["start"], "key": b["key"], "new_gifters": len(firsts), "came_back": back,
                              "rate": back / len(firsts)})
    return {"rows": rows, "movers_up": up[:50], "movers_down": down[:50], "at_risk": risk[:100], "newcomers": new[:100],
            "repeat_rate": _safe_div(sum(1 for r in rows if r["lives"] >= 2), len(rows)), "retention": retention,
            "gifters": len(rows), "diamonds": grand}
