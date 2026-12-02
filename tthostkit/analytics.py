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

from . import gifters, i18n
from .battle import battles_from_events
from .battle import in_battle as during_battle
from .i18n import N_, ntr, tr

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
                if e.get("t") == "gift" and during_battle(e["ts"], bts):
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
    buckets = [(tr("Came once"), 1, 1), (tr("2 to 3 lives"), 2, 3), (tr("4 to 9 lives"), 4, 9), (tr("10 or more lives"), 10, 10 ** 9)]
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
        return [tr("No saved lives yet for this account.")]
    ch = sc["changes"]

    def moved(key: str, up: str, down: str) -> None:
        v = ch.get(key)
        if v is not None and abs(v) >= 0.15:
            out.append(tr(up if v > 0 else down, pct=f"{abs(v):.0%}"))

    moved("diamonds", N_("Diamonds per live are up {pct} in your recent lives against the earlier ones."),
          N_("Diamonds per live are down {pct} in your recent lives against the earlier ones."))
    moved("avg_viewers", N_("Average viewers are up {pct} in your recent lives against the earlier ones."),
          N_("Average viewers are down {pct} in your recent lives against the earlier ones."))
    moved("comments_per_viewer_hour", N_("Chat per viewer is up {pct} in your recent lives against the earlier ones."),
          N_("Chat per viewer is down {pct} in your recent lives against the earlier ones."))
    moved("follows", N_("New followers per live are up {pct} in your recent lives against the earlier ones."),
          N_("New followers per live are down {pct} in your recent lives against the earlier ones."))
    if n < 4:
        out.append(ntr("Only {n} saved live so far: trends appear from four lives on.",
                       "Only {n} saved lives so far: trends appear from four lives on.", n))
    if sc["totals"]["people"]:
        out.append(tr("{returning_share:.0%} of the {people} people seen came to more than one live.", returning_share=sc['returning_share'], people=i18n.fmt_int(sc['totals']['people'])))
    conv = sc["averages"]["gift_conversion"]
    if conv:
        out.append(tr("On average {conv:.0%} of the people who take part in a live send a gift.", conv=conv))
    bt = sc["battles"]
    if bt["played"]:
        if bt["draw"]:
            out.append(tr("Battles: {won} won, {lost} lost, {drawn} drawn; {pct} of all diamonds arrived during battles.",
                          won=bt['won'], lost=bt['lost'], drawn=bt['draw'], pct=f"{bt['share_in']:.0%}"))
        else:
            out.append(tr("Battles: {won} won, {lost} lost; {pct} of all diamonds arrived during battles.",
                          won=bt['won'], lost=bt['lost'], pct=f"{bt['share_in']:.0%}"))
    best = sc["best"].get("diamonds")
    if best and n > 1:
        out.append(tr("Best live for diamonds: {date} with {diamonds}.", date=i18n.strftime("%a %d %b", best["start"]),
                      diamonds=i18n.fmt_int(best['diamonds'])))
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
        # the same number of lives on both sides, or a steady gifter looks like a riser: with fewer than
        # 2 x recent lives the two halves are compared (4 or 5 lives: the last 2 against the 2 before)
        w = recent if n >= 2 * recent or n <= recent else n // 2
        rec = sum(v[-w:])
        before = sum(v[-2 * w:-w]) if n >= 2 * w else 0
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


# -- one whole live ---------------------------------------------------------------------------
def _pct(x: float) -> str:
    return f"{x * 100:.0f}%"


def live_summary(b: dict, rate: float = 0.005) -> dict:
    """Everything about one live from start to finish, for the 'Whole live' view.

    b: {start, end, events, a (insights.analyse of it)}. Returns {
     "totals": {duration, peak_viewers, avg_viewers, total_viewers, people, comments, chatters, gifts, gift_events,
                diamonds, value, gifters, follows, shares, likes, gifter_rate, chatter_rate, diamonds_per_hour,
                per_gifter, median_per_gifter, avg_gift},
     "gifters": [{rank, id, handle, nickname, diamonds, gifts, share, cum_share, biggest_gift, first, last
                  (seconds into the live), comments}] best first, everyone,
     "concentration": {top1_share, top5_share, top10_share}, "size_buckets", "by_gift",
     "biggest_gifts": [{pos, ts, nickname, handle, gift, count, diamonds}],
     "timing": {first_gift (seconds in, or None), busiest: {pos, diamonds} or None, first10_share, last10_share,
                battle_share (share of diamonds given while a battle ran; None without battles)},
     "chatters": [{id, handle, nickname, comments}], "roles": {role: people},
     "battles": [...], "games": [...], "takeaways": [plain sentences]}."""
    from . import hostkit
    from . import insights as ins
    from .battle import final_scores
    events = b.get("events") or []
    start = b.get("start") or 0
    a = b.get("a") or ins.analyse(events, start, b.get("end") or 0)
    start, end = a["start"], a["end"]
    one = {"start": start, "end": end, "title": "", "key": b.get("key") or "", "events": events}
    g = hostkit.gift_analysis([one], rate, 100000)
    people = audience(events)
    by_key = {_key(r): r for r in people}
    stats = [e for e in events if e.get("t") == "stats"]
    total_viewers = max((int(e.get("total_viewers") or 0) for e in stats), default=0)
    shares = sum(1 for e in events if e.get("t") == "share")
    likes = max(a.get("likes") or 0, sum(r["likes"] for r in people))
    d, n_g = a["diamonds"], len(g["top_gifters"])
    per = sorted(r["diamonds"] for r in g["top_gifters"])
    hours = (end - start) / 3600.0
    gifters_rows, cum = [], 0.0
    for i, r in enumerate(g["top_gifters"], 1):
        cum += r["share"]
        seen = by_key.get(_key(r)) or {}
        gifters_rows.append({"rank": i, "id": r["id"], "handle": r["handle"], "nickname": r["nickname"],
                             "diamonds": r["diamonds"], "gifts": r["gifts"], "share": r["share"], "cum_share": min(1.0, cum),
                             "biggest_gift": r["biggest_gift"], "first": r["first_ts"] - start, "last": r["last_ts"] - start,
                             "comments": seen.get("comments", 0)})
    bins = [s for s in a["series"] if s["diamonds"]]
    busiest = max(bins, key=lambda s: s["diamonds"]) if bins else None
    battles = battles_from_events(events)
    battle_share = None
    if battles and d:
        in_b = sum(int(e.get("diamonds") or 0) for e in events if e.get("t") == "gift" and during_battle(e["ts"], battles))
        battle_share = in_b / d
    gift_ts = [e["ts"] for e in events if e.get("t") == "gift"]
    totals = {"duration": end - start, "peak_viewers": a.get("peak_viewers"), "avg_viewers": a.get("avg_viewers"),
              "total_viewers": total_viewers, "people": len(people), "comments": a["comments"], "chatters": a["chatters"],
              "gifts": a["gifts"], "gift_events": g["totals"]["events"], "diamonds": d, "value": round(d * rate, 2),
              "gifters": n_g, "follows": a["follows"], "shares": shares, "likes": likes,
              "gifter_rate": _safe_div(n_g, len(people)), "chatter_rate": _safe_div(a["chatters"], len(people)),
              "diamonds_per_hour": round(_safe_div(d, hours), 1), "per_gifter": round(_safe_div(d, n_g), 1),
              "median_per_gifter": float(statistics.median(per)) if per else 0.0,
              "avg_gift": g["totals"]["avg_gift_diamonds"]}
    res = {"totals": totals, "gifters": gifters_rows, "concentration": g["concentration"], "size_buckets": g["size_buckets"],
           "by_gift": g["by_gift"],
           "biggest_gifts": [dict(x, pos=x["ts"] - start) for x in g["biggest_gifts"][:100]],
           "timing": {"first_gift": (min(gift_ts) - start) if gift_ts else None,
                      "busiest": {"pos": busiest["t"] - start, "diamonds": busiest["diamonds"]} if busiest else None,
                      "first10_share": g["timing"]["share_in_first_10_min"],
                      "last10_share": g["timing"]["share_in_last_10_min"], "battle_share": battle_share},
           "chatters": a["top_chatters"], "roles": audience_summary(people)["roles"],
           "battles": battles, "games": final_scores(events)}
    res["takeaways"] = live_takeaways(res)
    return res


def _mmss(seconds: float) -> str:
    s = int(max(0, seconds))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def live_takeaways(s: dict) -> list[str]:
    """What stands out in one live, as plain sentences. Only what the numbers support."""
    t, out = s["totals"], []
    gs = s["gifters"]
    if not gs:
        out.append(tr("No gifts were seen in this live."))
    else:
        top = gs[0]
        name = top["nickname"] or ("@" + top["handle"] if top["handle"] else tr("A viewer"))
        out.append(tr("Top gifter: {name} with {diamonds} diamonds, {pct} of the live.", name=name, diamonds=i18n.fmt_int(top['diamonds']), pct=_pct(top['share'])))
        c = s["concentration"]
        if len(gs) >= 5:
            out.append(tr("The top 5 gifters gave {pct} of all diamonds; {count} people gifted in all.", pct=_pct(c['top5_share']), count=i18n.fmt_int(len(gs))))
        half = next((r["rank"] for r in gs if r["cum_share"] >= 0.5), len(gs))
        if len(gs) >= 3:
            out.append(ntr("Half of the diamonds came from {n} person.", "Half of the diamonds came from {n} people.", half, n=half))
        if s["biggest_gifts"]:
            bg = s["biggest_gifts"][0]
            out.append(tr("Biggest single gift: {gift} ×{count} ({diamonds} diamonds) from {value} at {mmss}.", gift=bg['gift'], count=bg['count'], diamonds=i18n.fmt_int(bg['diamonds']), value=bg['nickname'] or '@' + bg['handle'], mmss=_mmss(bg['pos'])))
        tm = s["timing"]
        if tm["busiest"]:
            out.append(tr("Busiest minute for gifts: {mmss}, with {diamonds} diamonds.", mmss=_mmss(tm['busiest']['pos']), diamonds=i18n.fmt_int(tm['busiest']['diamonds'])))
        if tm["first_gift"] is not None:
            out.append(tr("The first gift came {mmss} into the live.", mmss=_mmss(tm['first_gift'])))
        if tm["battle_share"] is not None:
            out.append(tr("{pct} of the diamonds were given while a battle was running.", pct=_pct(tm['battle_share'])))
        if t["people"]:
            out.append(tr("{pct} of the {people} people seen sent a gift; a gifter gave {per_gifter} diamonds on average (middle gifter: {median_per_gifter}).", pct=_pct(t['gifter_rate']), people=i18n.fmt_int(t['people']), per_gifter=i18n.fmt_num(t['per_gifter'], 0), median_per_gifter=i18n.fmt_num(t['median_per_gifter'], 0)))
    if s["battles"]:
        won = sum(1 for x in s["battles"] if x["result"] == "won")
        lost = sum(1 for x in s["battles"] if x["result"] == "lost")
        out.append(ntr("{n} battle: {won} won, {lost} lost.", "{n} battles: {won} won, {lost} lost.", len(s['battles']), won=won, lost=lost))
    if s["chatters"]:
        ch = s["chatters"][0]
        out.append(tr("Most active in chat: {value} with {comments} comments.", value=ch['nickname'] or '@' + ch['handle'], comments=i18n.fmt_int(ch['comments'])))
    return out
