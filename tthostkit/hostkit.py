"""Host and editor tools built on saved chat logs: supporter history, follower attribution,
gift analysis, post growth, guest impact, audience overlap, the live co-pilot state, the weekly
digest and highlight-reel planning.

Pure functions over plain dicts and lists: no Qt, no network, no database. Unit tested.
Timestamps are epoch seconds. A *broadcast* here is {"start", "end", "title", "events"} where
`events` is the output of insights.load_events for that broadcast.
"""
from __future__ import annotations

import csv
import html
import io
import math
import statistics
import time
from bisect import bisect_right
from collections import OrderedDict, defaultdict, deque
from pathlib import Path
from typing import Any, Iterable

from .insights import BIN, _name, _uid, best_times, clip_window
from . import i18n
from .i18n import tr, ntr

DAY = 86400
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
SIZE_BUCKETS = [("1-9", 0, 10), ("10-99", 10, 100), ("100-999", 100, 1000), ("1000+", 1000, None)]
QUICK_REPLY_S = 20  # a host comment this soon after a question counts as its answer


# -- small helpers -----------------------------------------------------------
def _num(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _key(s: Any) -> str:
    return str(s or "").strip().lstrip("@").lower()


def _matches(u: dict | None, key: str) -> bool:
    u = u or {}
    return bool(key) and (str(u.get("id") or "").lower() == key or str(u.get("handle") or "").lower() == key)


def _person(uid: str, u: dict | None) -> dict:
    h, nick = _name(u)
    return {"id": uid, "handle": h, "nickname": nick}


def _share(part: float, whole: float) -> float:
    return round(part / whole, 4) if whole else 0.0


def _ordered(broadcasts: Iterable[dict]) -> list[dict]:
    return sorted(broadcasts, key=lambda b: b.get("start") or 0)


def _present_kinds(e: dict) -> bool:
    return e.get("t") in ("comment", "gift", "follow")


# -- A. supporter relationship -----------------------------------------------
def supporter_history(user_key: str, broadcasts: list[dict]) -> dict:
    """Everything one viewer did across broadcasts (oldest first). `user_key` is a user id or handle, any case.

    Returns {"user": {id, handle, nickname}, "first_seen", "last_seen" (None when never seen), "lives_attended",
    "total_comments", "total_diamonds", "total_gifts" (items, counts summed),
    "comments": [{ts, text, broadcast_start}], "gifts": [{ts, gift, count, diamonds, broadcast_start}],
    "guest_appearances": [{ts, broadcast_start}] (one per time they came on screen),
    "per_broadcast": [{start, title, comments, diamonds, present}] (one row per broadcast given)}.
    Present means they commented, gifted, followed or were a guest in that broadcast."""
    key = _key(user_key)
    user = {"id": "", "handle": "", "nickname": ""}
    comments: list[dict] = []
    gifts: list[dict] = []
    guest: list[dict] = []
    per: list[dict] = []
    seen: list[float] = []
    total_gifts = 0

    def learn(u: dict) -> None:
        h, nick = _name(u)
        user["id"] = str(u.get("id") or "") or user["id"]
        user["handle"] = h or user["handle"]
        user["nickname"] = nick or user["nickname"]

    for b in _ordered(broadcasts):
        bs = b.get("start") or 0
        row = {"start": bs, "title": b.get("title") or "", "comments": 0, "diamonds": 0, "present": False}
        on_screen = False
        for e in b.get("events") or []:
            ts = e.get("ts")
            if not _num(ts):
                continue
            t = e.get("t")
            if t == "guests":
                found = next((gi for gi in e.get("guests") or [] if _matches(gi, key)), None)
                on = found is not None and not found.get("left")
                if on and not on_screen:
                    learn(found)
                    guest.append({"ts": ts, "broadcast_start": bs})
                    seen.append(ts)
                    row["present"] = True
                on_screen = on
                continue
            if not _present_kinds(e) or not _matches(e.get("user"), key):
                continue
            learn(e["user"])
            seen.append(ts)
            row["present"] = True
            if t == "comment":
                row["comments"] += 1
                comments.append({"ts": ts, "text": e.get("text") or "", "broadcast_start": bs})
            elif t == "gift":
                d, c = int(e.get("diamonds") or 0), int(e.get("count") or 1)
                row["diamonds"] += d
                total_gifts += c
                gifts.append({"ts": ts, "gift": e.get("gift") or "", "count": c, "diamonds": d, "broadcast_start": bs})
        per.append(row)
    return {"user": user, "first_seen": min(seen) if seen else None, "last_seen": max(seen) if seen else None,
            "lives_attended": sum(1 for r in per if r["present"]), "total_comments": len(comments),
            "total_diamonds": sum(g["diamonds"] for g in gifts), "total_gifts": total_gifts,
            "comments": comments, "gifts": gifts, "guest_appearances": guest, "per_broadcast": per}


def gone_quiet(broadcasts: list[dict], absent_n: int = 3, top_n: int = 20, min_lives: int = 2) -> list[dict]:
    """Top gifters and regular chatters who have stopped turning up.

    A person is listed when they rank in the top `top_n` by diamonds or by comments over all broadcasts, attended
    at least `min_lives`, and did nothing (comment, gift, follow) in each of the last `absent_n` broadcasts.
    Returns [{id, handle, nickname, diamonds, comments, lives, last_seen, missed, why}] sorted by diamonds then
    comments, highest first. `missed` counts the latest broadcasts in a row they were absent from; `why` is
    "top gifter" or "regular chatter". Empty when there are fewer than `absent_n` broadcasts."""
    bl = _ordered(broadcasts)
    n = len(bl)
    if absent_n <= 0 or n < absent_n:
        return []
    agg: dict[str, dict] = {}
    for idx, b in enumerate(bl):
        for e in b.get("events") or []:
            if not _present_kinds(e):
                continue
            uid = _uid(e.get("user"))
            if not uid:
                continue
            h, nick = _name(e.get("user"))
            a = agg.setdefault(uid, {"id": uid, "handle": h, "nickname": nick, "diamonds": 0, "comments": 0,
                                     "last_idx": idx, "lives_set": set(), "last_seen": 0.0})
            a["handle"], a["nickname"] = h or a["handle"], nick or a["nickname"]
            a["lives_set"].add(idx)
            a["last_idx"] = idx
            if _num(e.get("ts")):
                a["last_seen"] = max(a["last_seen"], e["ts"])
            if e["t"] == "comment":
                a["comments"] += 1
            elif e["t"] == "gift":
                a["diamonds"] += int(e.get("diamonds") or 0)

    def top(field: str) -> set[str]:
        rows = sorted((a for a in agg.values() if a[field] > 0), key=lambda a: a[field], reverse=True)
        return {a["id"] for a in rows[:max(0, top_n)]}

    gifters, chatters = top("diamonds"), top("comments")
    out = []
    for uid in gifters | chatters:
        a = agg[uid]
        missed = n - 1 - a["last_idx"]
        if len(a["lives_set"]) < min_lives or missed < absent_n:
            continue
        out.append({"id": uid, "handle": a["handle"], "nickname": a["nickname"], "diamonds": a["diamonds"],
                    "comments": a["comments"], "lives": len(a["lives_set"]), "last_seen": a["last_seen"],
                    "missed": missed, "why": tr("top gifter") if uid in gifters else tr("regular chatter")})
    out.sort(key=lambda r: (-r["diamonds"], -r["comments"], r["id"]))
    return out


# -- B. follower attribution -------------------------------------------------
def follower_attribution(changes: list[dict], anchors: list[dict], window_s: float = 172800) -> dict:
    """Credit each follower gain or loss to the live or post that came just before it.

    `changes` = [{"ts", "kind": "gain"|"loss", "id"}]; `anchors` = [{"kind": "live"|"post", "key", "ts", "title"}]
    where ts is when the live ended or the post was published. A change goes to the nearest anchor at or before
    its ts and no more than `window_s` earlier; when two anchors share that time the later one in the list wins.
    Returns {"anchors": [input fields + gained, lost, net], "unattributed": {"gained", "lost"}}, anchors newest first."""
    rows = [dict(a, gained=0, lost=0, net=0) for a in sorted(anchors, key=lambda a: a.get("ts") or 0)]
    times = [r.get("ts") or 0 for r in rows]
    un = {"gained": 0, "lost": 0}
    for c in changes:
        ts = c.get("ts")
        field = "gained" if c.get("kind") == "gain" else "lost" if c.get("kind") == "loss" else ""
        if not field or not _num(ts):
            continue
        i = bisect_right(times, ts) - 1
        if i >= 0 and ts - times[i] <= window_s:
            rows[i][field] += 1
        else:
            un[field] += 1
    for r in rows:
        r["net"] = r["gained"] - r["lost"]
    rows.reverse()  # newest first; of two anchors at the same time the later input comes first
    return {"anchors": rows, "unattributed": un}


# -- C. gift analysis --------------------------------------------------------
def gift_analysis(broadcasts: list[dict], rate: float = 0.005, top_n: int = 50) -> dict:
    """Everything about gifts over a set of broadcasts (oldest first).

    "gifts" always means items (the counts summed); "events" means gift records. Shares are fractions 0..1.
    Returns {
     "totals": {diamonds, gifts, events, gifters, value, avg_gift_diamonds, median_gift_diamonds (both per gift
                event), diamonds_per_hour_live, hours_live},
     "by_gift": [{gift, count, diamonds, senders, share}] by diamonds,
     "top_gifters": [{id, handle, nickname, diamonds, gifts, lives, biggest_gift: {gift, count, diamonds, ts},
                      first_ts, last_ts, share}] by diamonds, at most `top_n`,
     "concentration": {top1_share, top5_share, top10_share},
     "size_buckets": [{label, gifts (events of that size), diamonds, share}] for "1-9", "10-99", "100-999", "1000+"
                     diamonds per gift event (events worth under 1 diamond fall in "1-9"),
     "new_vs_returning": {new_gifters (gifted in one broadcast only), returning_gifters (gifted in two or more),
                          diamonds_from_new (given in each gifter's first gifting broadcast),
                          diamonds_from_returning (given in their later broadcasts)},
     "by_hour": [24 ints of diamonds, local time], "by_weekday": [7 ints, Monday first],
     "per_broadcast": [{start, title, diamonds, gifts, gifters, avg_gift, top_gifter_nickname, new_gifters,
                        returning_gifters}],
     "biggest_gifts": top 15 [{ts, nickname, handle, gift, count, diamonds, broadcast_start}],
     "timing": {median_minutes_into_live_of_first_gift (None without gifts), share_in_first_10_min,
                share_in_last_10_min},
     "streaks": [{id, handle, nickname, consecutive_lives}] for people who gifted in each of the 2+ latest broadcasts}."""
    bl = _ordered(broadcasts)
    who: dict[str, dict] = {}
    by_gift: dict[str, dict] = {}
    by_hour, by_weekday = [0] * 24, [0] * 7
    buckets = [{"label": lb, "gifts": 0, "diamonds": 0, "share": 0.0} for lb, _lo, _hi in SIZE_BUCKETS]
    per: list[dict] = []
    singles: list[dict] = []
    sizes: list[int] = []
    first_gift_min: list[float] = []
    total = items = d_new = d_ret = d_first10 = d_last10 = 0
    seconds = 0.0
    for idx, b in enumerate(bl):
        ev = [e for e in b.get("events") or [] if e.get("t") == "gift" and _num(e.get("ts"))]
        timed = [e["ts"] for e in b.get("events") or [] if _num(e.get("ts"))]
        start = b.get("start") or (min(timed) if timed else 0)
        end = max(b.get("end") or 0, start, max(timed) if timed else 0)
        seconds += end - start
        here: dict[str, int] = defaultdict(int)
        b_d = b_items = new_n = ret_n = 0
        for e in ev:
            uid = _uid(e.get("user"))
            d, c, ts = int(e.get("diamonds") or 0), int(e.get("count") or 1), e["ts"]
            h, nick = _name(e.get("user"))
            name = str(e.get("gift") or tr("Gift"))
            total += d
            items += c
            b_d += d
            b_items += c
            sizes.append(d)
            lt = time.localtime(ts)
            by_hour[lt.tm_hour] += d
            by_weekday[lt.tm_wday] += d
            if ts - start < 600:
                d_first10 += d
            if end - ts <= 600:
                d_last10 += d
            bi = next(i for i, (_lb, lo, hi) in enumerate(SIZE_BUCKETS) if hi is None or d < hi)
            buckets[bi]["gifts"] += 1
            buckets[bi]["diamonds"] += d
            g = by_gift.setdefault(name, {"gift": name, "count": 0, "diamonds": 0, "senders": set()})
            g["count"] += c
            g["diamonds"] += d
            singles.append({"ts": ts, "nickname": nick, "handle": h, "gift": name, "count": c, "diamonds": d,
                            "broadcast_start": start})
            if not uid:
                continue
            g["senders"].add(uid)
            p = who.setdefault(uid, {"id": uid, "handle": h, "nickname": nick, "diamonds": 0, "gifts": 0, "lives": [],
                                     "biggest_gift": None, "first_ts": ts, "last_ts": ts})
            p["handle"], p["nickname"] = h or p["handle"], nick or p["nickname"]
            returning = bool(p["lives"]) and p["lives"][0] != idx
            if not p["lives"] or p["lives"][-1] != idx:
                p["lives"].append(idx)
                if returning:
                    ret_n += 1
                else:
                    new_n += 1
            if returning:
                d_ret += d
            else:
                d_new += d
            p["diamonds"] += d
            p["gifts"] += c
            p["first_ts"], p["last_ts"] = min(p["first_ts"], ts), max(p["last_ts"], ts)
            if p["biggest_gift"] is None or d > p["biggest_gift"]["diamonds"]:
                p["biggest_gift"] = {"gift": name, "count": c, "diamonds": d, "ts": ts}
            here[uid] += d
        if ev:
            first_gift_min.append((min(e["ts"] for e in ev) - start) / 60.0)
        best = max(here, key=lambda k: here[k]) if here else ""
        per.append({"start": start, "title": b.get("title") or "", "diamonds": b_d, "gifts": b_items,
                    "gifters": len(here), "avg_gift": round(b_d / len(ev), 2) if ev else 0.0,
                    "top_gifter_nickname": (who[best]["nickname"] or who[best]["handle"]) if best else "",
                    "new_gifters": new_n, "returning_gifters": ret_n})

    people = sorted(who.values(), key=lambda p: (-p["diamonds"], -p["gifts"], p["id"]))
    n = len(bl)
    streaks = []
    for p in people:
        run, want = 0, n - 1
        for i in reversed(p["lives"]):
            if i != want:
                break
            run, want = run + 1, want - 1
        if run >= 2:
            streaks.append({"id": p["id"], "handle": p["handle"], "nickname": p["nickname"], "consecutive_lives": run})
    streaks.sort(key=lambda s: -s["consecutive_lives"])
    ranked = [p["diamonds"] for p in people]
    hours = seconds / 3600.0
    for bk in buckets:
        bk["share"] = _share(bk["diamonds"], total)
    gifts_rows = sorted(by_gift.values(), key=lambda g: (-g["diamonds"], -g["count"], g["gift"]))
    return {
        "totals": {"diamonds": total, "gifts": items, "events": len(sizes), "gifters": len(people),
                   "value": round(total * rate, 2),
                   "avg_gift_diamonds": round(total / len(sizes), 2) if sizes else 0.0,
                   "median_gift_diamonds": float(statistics.median(sizes)) if sizes else 0.0,
                   "diamonds_per_hour_live": round(total / hours, 1) if hours > 0 else 0.0,
                   "hours_live": round(hours, 2)},
        "by_gift": [{"gift": g["gift"], "count": g["count"], "diamonds": g["diamonds"], "senders": len(g["senders"]),
                     "share": _share(g["diamonds"], total)} for g in gifts_rows],
        "top_gifters": [{"id": p["id"], "handle": p["handle"], "nickname": p["nickname"], "diamonds": p["diamonds"],
                         "gifts": p["gifts"], "lives": len(p["lives"]), "biggest_gift": p["biggest_gift"],
                         "first_ts": p["first_ts"], "last_ts": p["last_ts"], "share": _share(p["diamonds"], total)}
                        for p in people[:top_n]],
        "concentration": {"top1_share": _share(sum(ranked[:1]), total), "top5_share": _share(sum(ranked[:5]), total),
                          "top10_share": _share(sum(ranked[:10]), total)},
        "size_buckets": buckets,
        "new_vs_returning": {"new_gifters": sum(1 for p in people if len(p["lives"]) == 1),
                             "returning_gifters": sum(1 for p in people if len(p["lives"]) > 1),
                             "diamonds_from_new": d_new, "diamonds_from_returning": d_ret},
        "by_hour": by_hour, "by_weekday": by_weekday, "per_broadcast": per,
        "biggest_gifts": sorted(singles, key=lambda s: (-s["diamonds"], s["ts"]))[:500],
        "timing": {"median_minutes_into_live_of_first_gift":
                       round(statistics.median(first_gift_min), 1) if first_gift_min else None,
                   "share_in_first_10_min": _share(d_first10, total), "share_in_last_10_min": _share(d_last10, total)},
        "streaks": streaks,
    }


def gift_analysis_csv(analysis: dict) -> str:
    """CSV text of a gift_analysis result: the top gifters table, a blank line, then the per-gift table. Returns str."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([tr("Handle"), tr("Nickname"), tr("Diamonds"), tr("Gifts"), tr("Lives"), tr("Share %"), tr("Biggest gift"), tr("Biggest gift diamonds"),
                tr("First gift"), tr("Last gift")])

    def stamp(ts: float) -> str:
        return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))

    for r in analysis.get("top_gifters", []):
        bg = r.get("biggest_gift") or {}
        w.writerow([r["handle"], r["nickname"], r["diamonds"], r["gifts"], r["lives"], f"{r['share'] * 100:.1f}",
                    bg.get("gift", ""), bg.get("diamonds", ""), stamp(r["first_ts"]), stamp(r["last_ts"])])
    w.writerow([])
    w.writerow([tr("Gift"), tr("Count"), tr("Diamonds"), tr("Senders"), tr("Share %")])
    for g in analysis.get("by_gift", []):
        w.writerow([g["gift"], g["count"], g["diamonds"], g["senders"], f"{g['share'] * 100:.1f}"])
    return buf.getvalue()


# -- D. post performance -----------------------------------------------------
def _value_at(pts: list[tuple[float, int]], created: float, age_s: float, now: float) -> int | None:
    """Value at `age_s` after publishing, interpolated between the samples around it (a post starts at 0)."""
    target = created + age_s
    if not created or now < target:
        return None
    prev = (created, 0)
    for ts, v in pts:
        if ts >= target:
            if ts <= prev[0] or ts == target:
                return v
            return int(round(prev[1] + (v - prev[1]) * (target - prev[0]) / (ts - prev[0])))
        prev = (ts, v)
    return None


def post_growth(samples: list[dict], posts: dict, now: float | None = None) -> list[dict]:
    """Growth of each sampled post. `samples` = [{"post_id", "ts", "views", "likes"}];
    `posts` = {post_id: {"created_ts", "title", "url"}}.

    Returns one row per post that has a sample: {post_id, title, url, created_ts, views, likes (latest sample),
    first_day_views, first_week_views, views_per_hour_last, curve: [[ts, views]], like_curve: [[ts, likes]],
    samples (count)}. first_day_views / first_week_views are None until the post is that old and a sample exists at
    or after that age; the value is interpolated in a straight line between the samples either side (from 0 views at
    publishing when there is no earlier sample). views_per_hour_last is the rate between the last two samples (None
    with fewer than two). Sorted by first_day_views, highest first with None last, then by views."""
    now = time.time() if now is None else now
    grouped: dict[Any, list[dict]] = defaultdict(list)
    for s in samples:
        if s.get("post_id") is not None and _num(s.get("ts")):
            grouped[s["post_id"]].append(s)
    rows = []
    for pid, ss in grouped.items():
        ss.sort(key=lambda s: s["ts"])
        meta = posts.get(pid) or posts.get(str(pid)) or {}
        created = meta.get("created_ts") or 0
        curve = [[s["ts"], int(s.get("views") or 0)] for s in ss]
        likes = [[s["ts"], int(s.get("likes") or 0)] for s in ss]
        pts = [(t, v) for t, v in curve]
        rate = None
        if len(curve) >= 2 and curve[-1][0] > curve[-2][0]:
            rate = round((curve[-1][1] - curve[-2][1]) / ((curve[-1][0] - curve[-2][0]) / 3600.0), 2)
        rows.append({"post_id": pid, "title": meta.get("title") or "", "url": meta.get("url") or "",
                     "created_ts": created, "views": curve[-1][1], "likes": likes[-1][1],
                     "first_day_views": _value_at(pts, created, DAY, now),
                     "first_week_views": _value_at(pts, created, 7 * DAY, now),
                     "views_per_hour_last": rate, "curve": curve, "like_curve": likes, "samples": len(ss)})
    rows.sort(key=lambda r: (r["first_day_views"] is None, -(r["first_day_views"] or 0), -r["views"]))
    return rows


def should_sample(last_sample_ts: float | None, created_ts: float | None, now: float, recent_days: float,
                  interval_s: float) -> bool:
    """True when a post is due for a views/likes sample: published less than `recent_days` ago and not sampled
    within the last `interval_s`. A post with no known publishing time is never sampled. Returns bool."""
    if not created_ts or now - created_ts >= recent_days * DAY:
        return False
    return not last_sample_ts or now - last_sample_ts >= interval_s


# -- E. guests and collaboration ---------------------------------------------
def _merge(ivs: list[tuple[float, float]]) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for a, b in sorted(ivs):
        if b <= a:
            continue
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def _guest_intervals(events: list[dict], start: float, end: float) -> tuple[dict, dict]:
    """On-screen intervals per guest from `guests` records. Each record is a snapshot of everyone who has been a
    guest on this connection: `joined` and `left` are times when present; someone missing from a later snapshot
    (a reconnect starts a new list) is taken to have left at that record."""
    info: dict[str, dict] = {}
    ivs: dict[str, list] = defaultdict(list)
    open_: dict[str, float] = {}
    for e in events:
        ts = e.get("ts")
        if e.get("t") != "guests" or not _num(ts):
            continue
        listed = set()
        for gi in e.get("guests") or []:
            k = str(gi.get("key") or gi.get("id") or gi.get("handle") or "")
            if not k:
                continue
            listed.add(k)
            cur = info.setdefault(k, {"id": "", "handle": "", "nickname": ""})
            cur["id"] = str(gi.get("id") or "") or cur["id"]
            cur["handle"] = gi.get("handle") or cur["handle"]
            cur["nickname"] = " ".join(str(gi.get("nickname") or "").split()) or cur["nickname"]
            joined = gi["joined"] if _num(gi.get("joined")) and 0 < gi["joined"] <= ts else ts
            left = gi.get("left")
            if left:
                ivs[k].append((open_.pop(k, joined), left if _num(left) and joined <= left <= ts else ts))
            elif k not in open_:
                open_[k] = joined
        for k in [k for k in open_ if k not in listed]:
            ivs[k].append((open_.pop(k), ts))
    for k, a in open_.items():
        ivs[k].append((a, end))
    return info, {k: _merge([(max(a, start), min(b, end)) for a, b in v]) for k, v in ivs.items()}


def _lift(with_: float | None, without: float | None) -> float | None:
    if with_ is None or without is None:
        return None
    if without <= 0:
        return 1.0 if with_ > 0 else 0.0
    return max(-1.0, min(3.0, (with_ - without) / without))


def guest_impact(events: list[dict], start: float, end: float, bin_s: int = BIN) -> dict:
    """What happened while each guest was on screen, against the rest of the same broadcast.

    The broadcast is cut into `bin_s` slices; a slice counts as "with" a guest when they were on screen for at
    least half of it, and every other slice of the same broadcast is "without".
    Returns {"guests": [{id, handle, nickname, on_minutes, viewers_with, viewers_without, viewers_change_pct,
    cpm_with, cpm_without, dpm_with, dpm_without, score}], "baseline": {minutes, viewers, cpm, dpm},
    "explain": str}. viewers are the mean of the stats records, cpm comments per minute, dpm diamonds per minute;
    a figure is None when there is nothing to measure it from.
    score = 100 x (0.4 x viewer lift + 0.3 x comment lift + 0.3 x diamond lift), where a lift is
    (with - without) / without held between -1 and +3 (1 when there was nothing without them and something with
    them); a missing viewer figure drops out and the other weights are scaled up. Guests on screen for under
    2 minutes, or for the whole broadcast, get score None. Sorted by score, highest first, None last."""
    timed = sorted((e for e in events if _num(e.get("ts"))), key=lambda e: e["ts"])
    if timed:
        start = min(start, timed[0]["ts"]) if start else timed[0]["ts"]
        end = max(end, timed[-1]["ts"])
    end = max(end, start)
    bin_s = max(1, int(bin_s))
    n = max(1, int(math.ceil((end - start) / bin_s)))
    length = [max(0.0, min(bin_s, end - (start + i * bin_s))) for i in range(n)]
    com, dia, vs, vn = [0] * n, [0] * n, [0] * n, [0] * n
    for e in timed:
        i = min(n - 1, max(0, int((e["ts"] - start) // bin_s)))
        if e.get("t") == "comment":
            com[i] += 1
        elif e.get("t") == "gift":
            dia[i] += int(e.get("diamonds") or 0)
        elif e.get("t") == "stats":
            vs[i] += int(e.get("viewers") or 0)
            vn[i] += 1

    def measure(idx: Iterable[int]) -> dict:
        idx = list(idx)
        minutes = sum(length[i] for i in idx) / 60.0
        seen = sum(vn[i] for i in idx)
        return {"minutes": round(minutes, 2),
                "viewers": round(sum(vs[i] for i in idx) / seen, 1) if seen else None,
                "cpm": round(sum(com[i] for i in idx) / minutes, 2) if minutes > 0 else None,
                "dpm": round(sum(dia[i] for i in idx) / minutes, 2) if minutes > 0 else None}

    info, ivs = _guest_intervals(timed, start, end)
    rows = []
    for k, spans in ivs.items():
        on = [0.0] * n
        for a, b in spans:
            for i in range(max(0, int((a - start) // bin_s)), min(n - 1, int((b - start) // bin_s)) + 1):
                t0 = start + i * bin_s
                on[i] += max(0.0, min(b, t0 + length[i]) - max(a, t0))
        with_idx = [i for i in range(n) if on[i] > 0 and on[i] >= length[i] / 2.0]
        chosen = set(with_idx)
        w, wo = measure(with_idx), measure(i for i in range(n) if i not in chosen)
        change = None
        if w["viewers"] is not None and wo["viewers"]:
            change = round((w["viewers"] - wo["viewers"]) / wo["viewers"] * 100, 1)
        score = None
        if w["minutes"] >= 2 and wo["minutes"] > 0:
            parts = [(0.4, _lift(w["viewers"], wo["viewers"])), (0.3, _lift(w["cpm"], wo["cpm"])),
                     (0.3, _lift(w["dpm"], wo["dpm"]))]
            parts = [(wt, v) for wt, v in parts if v is not None]
            if parts:
                score = round(100 * sum(wt * v for wt, v in parts) / sum(wt for wt, _v in parts), 1)
        rows.append({**info[k], "on_minutes": w["minutes"], "viewers_with": w["viewers"],
                     "viewers_without": wo["viewers"], "viewers_change_pct": change, "cpm_with": w["cpm"],
                     "cpm_without": wo["cpm"], "dpm_with": w["dpm"], "dpm_without": wo["dpm"], "score": score})
    rows.sort(key=lambda r: (r["score"] is None, -(r["score"] or 0), -r["on_minutes"]))
    return {"guests": rows, "baseline": measure(range(n)),
            "explain": tr("Each guest is judged on the minutes they were on screen, compared with the other minutes "
                          "of the same live: average viewers, comments per minute and diamonds per minute.") if bin_s == 60 else
                       tr("Each guest is judged on the {seconds}-second slices they were on screen, compared with the other {seconds}-second slices "
                          "of the same live: average viewers, comments per minute and diamonds per minute.", seconds=bin_s)}


def audience_overlap(host_events: dict[str, list[dict]]) -> list[dict]:
    """Shared audience between every pair of hosts. `host_events` = {host_handle: [events over that host's lives]}.

    A host's audience is everyone who commented or gifted in their lives; the hosts themselves are left out.
    Returns [{a, b, shared (people in both audiences), shared_chatters (commented in both), shared_gifters (gifted
    in both), a_audience, b_audience, overlap_pct (shared / smaller audience x 100),
    top_shared: up to 10 [{handle, nickname, diamonds_a, diamonds_b, comments_a, comments_b}]}], most shared first."""
    hosts = {_key(h) for h in host_events}
    aud: dict[str, dict[str, dict]] = {}
    for host, events in host_events.items():
        people: dict[str, dict] = {}
        for e in events:
            if e.get("t") not in ("comment", "gift"):
                continue
            u = e.get("user") or {}
            uid = _uid(u)
            if not uid or _key(u.get("handle")) in hosts or uid.lower() in hosts:
                continue
            h, nick = _name(u)
            p = people.setdefault(uid, {"handle": h, "nickname": nick, "comments": 0, "diamonds": 0, "gifted": False})
            p["handle"], p["nickname"] = h or p["handle"], nick or p["nickname"]
            if e["t"] == "comment":
                p["comments"] += 1
            else:
                p["diamonds"] += int(e.get("diamonds") or 0)
                p["gifted"] = True
        aud[host] = people
    names = list(host_events)
    out = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            pa, pb = aud[a], aud[b]
            both = [u for u in pa if u in pb]
            top = sorted(both, key=lambda u: (-(pa[u]["diamonds"] + pb[u]["diamonds"]),
                                              -(pa[u]["comments"] + pb[u]["comments"]), u))[:10]
            small = min(len(pa), len(pb))
            out.append({"a": a, "b": b, "shared": len(both),
                        "shared_chatters": sum(1 for u in both if pa[u]["comments"] and pb[u]["comments"]),
                        "shared_gifters": sum(1 for u in both if pa[u]["gifted"] and pb[u]["gifted"]),
                        "a_audience": len(pa), "b_audience": len(pb),
                        "overlap_pct": round(len(both) / small * 100, 1) if small else 0.0,
                        "top_shared": [{"handle": pa[u]["handle"] or pb[u]["handle"],
                                        "nickname": pa[u]["nickname"] or pb[u]["nickname"],
                                        "diamonds_a": pa[u]["diamonds"], "diamonds_b": pb[u]["diamonds"],
                                        "comments_a": pa[u]["comments"], "comments_b": pb[u]["comments"]} for u in top]})
    out.sort(key=lambda r: (-r["shared"], -r["overlap_pct"]))
    return out


# -- F. live co-pilot --------------------------------------------------------
class CoPilot:
    """Running state for the host's overlay during one live. Feed it log records as they arrive.

    `known` maps user id -> {"diamonds", "lives", "nickname"} from earlier broadcasts. `goal_kind` is "diamonds" or
    "followers" (follows seen during this live); `goal_target` 0 means no goal. Each record costs constant time,
    apart from a host comment, which looks through the open questions (at most a few hundred)."""

    KEEP = 20
    MAX_QUESTIONS = 300
    FEED = ("drop", "vip_join", "warn_word", "goal_reached", "goal_raised")  # what the alerts panel lists

    def __init__(self, known: dict | None = None, goal_kind: str = "diamonds", goal_target: int = 0,
                 question_window_s: int = 180, host_handle: str = "", vip: dict | None = None, drop=None, spam=None,
                 warn_words: list[str] | None = None, auto_goal: tuple[float, int] | None = None) -> None:
        """vip: user id -> segment, for 'a top supporter has arrived'. drop: a hostintel.DropWatch.
        spam: a hostintel.RepeatFilter. warn_words: the user's own list. auto_goal: (step %, cap) to
        raise the goal each time it is reached. Each is optional; leave it out to switch that helper off."""
        self.vip = {str(k): v for k, v in (vip or {}).items()}
        self.drop, self.spam = drop, spam
        self.warn_words = [w for w in (warn_words or []) if str(w).strip()]
        self.auto_goal = auto_goal
        self._vip_seen: set[str] = set()
        self._alerts: deque = deque(maxlen=40)   # drops, arrivals, warn words, goal raised: newest last
        self.spam_hidden = 0
        self.known = {str(k): v for k, v in (known or {}).items()}
        self.goal_kind = goal_kind
        self.goal_target = int(goal_target or 0)
        self.window = question_window_s
        self.host = _key(host_handle)
        self.counts = {"comments": 0, "gifts": 0, "diamonds": 0, "follows": 0}
        self._chatted: set[str] = set()
        self._first: deque = deque(maxlen=self.KEEP)
        self._returning: dict[str, dict] = {}
        self._questions: OrderedDict[int, dict] = OrderedDict()
        self._next_q = 1
        self._goal_done = False
        self._now = 0.0

    def _goal_value(self) -> int:
        return self.counts["diamonds"] if self.goal_kind == "diamonds" else self.counts["follows"]

    def _expire(self, now: float) -> None:
        limit = now - self.window * 3
        while self._questions:
            qid, q = next(iter(self._questions.items()))
            if q["ts"] >= limit and len(self._questions) <= self.MAX_QUESTIONS:
                break
            del self._questions[qid]

    def feed(self, record: dict) -> list[dict]:
        """Consume one log record (comment, gift or follow; others are ignored).
        Returns the alerts it caused: [{"type": "first_time_chatter"|"returning_gifter"|"question"|"goal_reached",
        "user": {id, handle, nickname}, "text", "ts"}]; a question alert also carries "id"."""
        t, ts = record.get("t"), record.get("ts")
        if t not in ("comment", "gift", "follow", "join", "stats") or not _num(ts):
            return []
        self._now = max(self._now, ts)
        alerts: list[dict] = []
        if t == "stats":  # the viewer count: only the drop watch uses it
            if self.drop is not None:
                for a in (self.drop.viewers(ts, int(record.get("viewers") or 0)), self.drop.tick(ts)):
                    if a:
                        alerts.append({"type": "drop", "user": {}, "ts": ts, "text": a["text"]})
            self._alerts.extend(alerts)
            return alerts
        u = record.get("user") or {}
        uid = _uid(u)
        user = _person(uid, u)
        name = user["nickname"] or (("@" + user["handle"]) if user["handle"] else tr("Someone"))
        is_host = bool(self.host) and _key(u.get("handle")) == self.host
        if uid and not is_host and uid in self.vip and uid not in self._vip_seen:
            # a top supporter is in the room: said once, at their join or at their first sign of life
            self._vip_seen.add(uid)
            before = self.known.get(uid) or {}
            alerts.append({"type": "vip_join", "user": user, "ts": ts, "segment": self.vip[uid],
                           "text": tr("{name} is here ({segment}, {diamonds} diamonds before)", name=name, segment=tr(self.vip[uid]),
                                      diamonds=i18n.fmt_int(int(before.get('diamonds') or 0))) if before.get("diamonds") else
                                   tr("{name} is here ({segment})", name=name, segment=tr(self.vip[uid])),
                           "plain": tr("{name} is here ({segment})", name=name, segment=tr(self.vip[uid]))})
        if t == "join":
            self._alerts.extend(a for a in alerts if a["type"] in self.FEED)
            return alerts
        if t == "follow":
            self.counts["follows"] += 1
        elif t == "gift":
            self.counts["gifts"] += int(record.get("count") or 1)
            self.counts["diamonds"] += int(record.get("diamonds") or 0)
        else:
            self.counts["comments"] += 1
        if uid and not is_host and t in ("comment", "gift"):
            before = self.known.get(uid)
            if before and int(before.get("diamonds") or 0) > 0:
                entry = self._returning.get(uid)
                if entry is None:
                    lives = int(before.get("lives") or 0)
                    entry = self._returning[uid] = {"user": user, "ts": ts, "diamonds_before": int(before["diamonds"]),
                                                    "lives_before": lives, "diamonds_now": 0}
                    alerts.append({"type": "returning_gifter", "user": user, "ts": ts,
                                   "text": ntr("{name} is back - {diamonds} diamonds over {n} live", "{name} is back - {diamonds} diamonds over {n} lives",
                                               lives, name=name, diamonds=i18n.fmt_int(entry['diamonds_before']))})
                if t == "gift":
                    entry["diamonds_now"] += int(record.get("diamonds") or 0)
        if t == "comment":
            text = " ".join(str(record.get("text") or "").split())
            if self.drop is not None:
                a = self.drop.comment(ts)
                if a:
                    alerts.append({"type": "drop", "user": {}, "ts": ts, "text": a["text"]})
            if not is_host and self.warn_words:
                from .hostintel import warn_hit
                w = warn_hit(text, self.warn_words)
                if w:
                    alerts.append({"type": "warn_word", "user": user, "ts": ts, "word": w, "text": tr("\"{word}\" from {name}: {text}", word=w, name=name, text=text[:80])})
            if not is_host and self.spam is not None and self.spam.is_repeat(ts, uid, text):
                self.spam_hidden += 1  # counted as a comment, kept out of the lists
                self._alerts.extend(a for a in alerts if a["type"] in self.FEED)
                self._expire(self._now)
                return alerts
            if is_host:
                low = text.lower()
                for qid, q in list(self._questions.items()):
                    age = ts - q["ts"]
                    if age < 0 or age > self.window:
                        continue
                    tags = [x for x in ("@" + q["user"]["handle"].lower() if q["user"]["handle"] else "",
                                        "@" + q["user"]["nickname"].lower() if q["user"]["nickname"] else "") if x]
                    if age <= QUICK_REPLY_S or any(tag in low for tag in tags):
                        del self._questions[qid]
            elif uid:
                if uid not in self._chatted:
                    self._chatted.add(uid)
                    if uid not in self.known:
                        self._first.append({"user": user, "ts": ts, "text": text})
                        alerts.append({"type": "first_time_chatter", "user": user, "ts": ts,
                                       "text": tr("First time in chat: {name}", name=name)})
                if text.endswith(("?", "？")):
                    qid, self._next_q = self._next_q, self._next_q + 1
                    self._questions[qid] = {"id": qid, "ts": ts, "user": user, "text": text}
                    alerts.append({"type": "question", "id": qid, "user": user, "ts": ts, "text": text})
        if self.goal_target > 0 and not self._goal_done and self._goal_value() >= self.goal_target:
            reached = self.goal_target
            alerts.append({"type": "goal_reached", "user": user, "ts": ts,
                           "text": tr("Goal reached: {n} diamonds", n=i18n.fmt_int(reached)) if self.goal_kind == "diamonds" else
                                   tr("Goal reached: {n} follows", n=i18n.fmt_int(reached)) if self.goal_kind == "follows" else
                                   tr("Goal reached: {n} {kind}", n=i18n.fmt_int(reached), kind=self.goal_kind)})
            new = reached
            if self.auto_goal:
                from .hostintel import next_goal
                new = next_goal(reached, self._goal_value(), self.auto_goal[0], int(self.auto_goal[1] or 0))
            if new > reached:  # the goal raises itself and the bar starts again
                self.goal_target = new
                alerts.append({"type": "goal_raised", "user": {}, "ts": ts, "text": tr("New goal: {n} diamonds", n=i18n.fmt_int(new)) if self.goal_kind == "diamonds" else
                               tr("New goal: {n} follows", n=i18n.fmt_int(new)) if self.goal_kind == "follows" else
                               tr("New goal: {n} {kind}", n=i18n.fmt_int(new), kind=self.goal_kind)})
            else:
                self._goal_done = True
        self._alerts.extend(a for a in alerts if a["type"] in self.FEED)
        self._expire(self._now)
        return alerts

    def mark_answered(self, question_id: int) -> bool:
        """Drop a question from the unanswered list. Returns True when it was there."""
        return self._questions.pop(question_id, None) is not None

    def state(self, now: float | None = None) -> dict:
        """What the overlay shows right now. Returns {"first_timers": [{user, ts, text}] latest 20, newest first,
        "returning_gifters": [{user, ts, diamonds_before, lives_before, diamonds_now}] latest 20, newest first,
        "questions": [{id, ts, user, text}] unanswered, oldest first, "goal": {kind, target, value, pct (0-100)},
        "counts": {comments, gifts, diamonds, follows}}. Pass `now` to drop questions that have aged out since the
        last record."""
        if now is not None:
            self._now = max(self._now, now)
            self._expire(self._now)
        value = self._goal_value()
        pct = round(min(100.0, value / self.goal_target * 100), 1) if self.goal_target > 0 else 0.0
        return {"first_timers": [dict(x) for x in reversed(self._first)],
                "returning_gifters": [dict(x) for x in list(self._returning.values())[-self.KEEP:][::-1]],
                "questions": [dict(q) for q in self._questions.values()],
                "goal": {"kind": self.goal_kind, "target": self.goal_target, "value": value, "pct": pct},
                "counts": dict(self.counts), "alerts": [dict(a) for a in reversed(self._alerts)],
                "spam_hidden": self.spam_hidden}


def replay(records: Iterable[dict], **kwargs: Any) -> dict:
    """Feed a saved log through a CoPilot built with `kwargs`. Returns its final state() dict."""
    cp = CoPilot(**kwargs)
    for r in records:
        cp.feed(r)
    return cp.state()


# -- G. weekly digest --------------------------------------------------------
def _signed(n: int) -> str:
    return ("+" if n >= 0 else "") + i18n.fmt_int(n)


def digest(broadcast_analyses: list[dict], follower_points: list, supporters_rows: list[dict], now: float,
           days: int = 7) -> dict:
    """The week in numbers. `broadcast_analyses` = [{"start", "end", "title", "a": insights.analyse output}];
    `follower_points` = [[ts, followers]]; `supporters_rows` = insights.supporters output for the same period.
    Only broadcasts that started inside the last `days` days count.

    Returns {"period": {start, end}, "lives", "hours_live", "followers": {start, end, change} (each None when
    unknown), "diamonds", "comments", "peak_viewers" (None when unknown), "best_live": {start, title, why} or None,
    "top_supporters": up to 5 [{id, handle, nickname, diamonds, comments, lives}],
    "best_hour": {weekday (0=Monday), hour, label} or None, "repeat": [2-4 plain suggestions], "headline": str}."""
    p0, p1 = now - days * DAY, now
    week = sorted((b for b in broadcast_analyses if p0 <= (b.get("start") or 0) <= p1), key=lambda b: b["start"])
    stats = [b.get("a") or {} for b in week]
    diamonds = sum(int(a.get("diamonds") or 0) for a in stats)
    comments = sum(int(a.get("comments") or 0) for a in stats)
    peaks = [a["peak_viewers"] for a in stats if a.get("peak_viewers")]
    seconds = sum(float(a.get("duration") or max(0, (b.get("end") or 0) - (b.get("start") or 0)))
                  for a, b in zip(stats, week))
    pts = sorted((p[0], p[1]) for p in follower_points if len(p) >= 2 and _num(p[0]) and _num(p[1]) and p[0] <= p1)
    fol: dict[str, Any] = {"start": None, "end": None, "change": None}
    if pts:
        before = [p for p in pts if p[0] <= p0]
        inside = [p for p in pts if p[0] > p0]
        fol["start"] = int(before[-1][1] if before else inside[0][1])
        fol["end"] = int(pts[-1][1])
        fol["change"] = fol["end"] - fol["start"]

    def when(ts: float) -> str:
        lt = time.localtime(ts)
        return f"{i18n.weekday_names()[lt.tm_wday]} {lt.tm_hour:02d}:{lt.tm_min:02d}"

    best_live = None
    repeat: list[str] = []
    if week:
        i = max(range(len(week)), key=lambda j: (int(stats[j].get("diamonds") or 0), int(stats[j].get("comments") or 0),
                                                 stats[j].get("peak_viewers") or 0))
        a, b = stats[i], week[i]
        d, c, pk = int(a.get("diamonds") or 0), int(a.get("comments") or 0), a.get("peak_viewers") or 0
        if len(week) == 1:
            why = tr("Your only live this week")
        elif d:
            why = tr("Most diamonds this week ({diamonds})", diamonds=i18n.fmt_int(d))
        elif c:
            why = tr("Busiest chat this week ({comments} comments)", comments=i18n.fmt_int(c))
        elif pk:
            why = tr("Biggest audience this week ({viewers} watching at peak)", viewers=i18n.fmt_int(pk))
        else:
            why = tr("Your longest stretch live this week")
        best_live = {"start": b["start"], "title": b.get("title") or "", "why": why}
        avg = diamonds / len(week)
        if len(week) >= 2 and d and d >= 1.5 * avg:
            repeat.append(tr("Your {when} live earned {ratio} times the weekly average - do another.", when=when(b['start']), ratio=i18n.fmt_num(d / avg, 1)))
        else:
            repeat.append(tr("Your {when} live was the best of the week - keep that slot.", when=when(b['start'])))
    bt = best_times(stats)["best"] if stats else None
    best_hour = None
    if bt:
        best_hour = {"weekday": bt[0], "hour": bt[1], "label": f"{i18n.weekday_names()[bt[0]]} {bt[1]:02d}:00"}
        repeat.append(tr("{weekday} around {hour}:00 was your strongest hour - be live then next week.", weekday=i18n.weekday_names()[bt[0]], hour=f"{bt[1]:02d}"))
    top = [{"id": r.get("id", ""), "handle": r.get("handle", ""), "nickname": r.get("nickname", ""),
            "diamonds": int(r.get("diamonds") or 0), "comments": int(r.get("comments") or 0),
            "lives": int(r.get("lives") or 0)} for r in supporters_rows[:5]]
    if top and week:
        s = top[0]
        who = s["nickname"] or (("@" + s["handle"]) if s["handle"] else tr("your top supporter"))
        repeat.append(tr("{who} sent {diamonds} diamonds - thank them by name in your next live.", who=who, diamonds=i18n.fmt_int(s['diamonds']))
                      if s["diamonds"] else
                      tr("{who} wrote {comments} comments - thank them by name in your next live.", who=who, comments=i18n.fmt_int(s['comments'])))
    if fol["change"]:
        if fol["change"] > 0:
            repeat.append(tr("You gained {change} followers - keep the same rhythm of lives and posts.", change=i18n.fmt_int(fol['change'])))
        else:
            repeat.append(tr("You lost {change} followers - post between lives so people keep seeing you.", change=i18n.fmt_int(-fol['change'])))
    if not week:
        repeat.insert(0, tr("You did not go live this week - one live is enough to get the numbers moving again."))
    if len(repeat) < 2:
        repeat.append(tr("Go live at the same day and time next week so regulars know when to find you."))
    if len(repeat) < 2:
        repeat.append(tr("Tell your followers in a post when your next live is."))
    hours = round(seconds / 3600.0, 2)
    said = dict(hours=i18n.fmt_num(hours, 1), diamonds=i18n.fmt_int(diamonds),
                followers=_signed(fol["change"]) if fol["change"] is not None else "")
    if week and fol["change"] is not None:
        headline = ntr("This week: {n} live, {hours} h, {diamonds} diamonds, {followers} followers",
                       "This week: {n} lives, {hours} h, {diamonds} diamonds, {followers} followers", len(week), **said)
    elif week:
        headline = ntr("This week: {n} live, {hours} h, {diamonds} diamonds", "This week: {n} lives, {hours} h, {diamonds} diamonds", len(week), **said)
    elif fol["change"] is not None:
        headline = tr("No lives this week: {followers} followers", **said)
    else:
        headline = tr("No lives this week")
    return {"period": {"start": p0, "end": p1}, "lives": len(week), "hours_live": hours, "followers": fol,
            "diamonds": diamonds, "comments": comments, "peak_viewers": max(peaks) if peaks else None,
            "best_live": best_live, "top_supporters": top, "best_hour": best_hour, "repeat": repeat[:4],
            "headline": headline}


def digest_html(d: dict, title: str = "", symbol: str = "$", rate: float = 0.005) -> str:
    """One self-contained HTML page for a digest() result: inline CSS, no external assets, light and dark by the
    reader's system setting. Returns str."""
    esc = html.escape
    title = title or tr("Weekly digest")

    def day(ts: float) -> str:
        return i18n.strftime("%d %B %Y", ts)

    def kpi(label: str, value: str) -> str:
        return f'<div class="k"><b>{esc(value)}</b><span>{esc(label)}</span></div>'

    fol = d.get("followers") or {}
    kp = [kpi(tr("Lives"), i18n.fmt_int(d.get('lives', 0))), kpi(tr("Hours live"), i18n.fmt_num(d.get('hours_live', 0), 1)),
          kpi(tr("Diamonds"), i18n.fmt_int(d.get('diamonds', 0))),
          kpi(tr("Estimated earnings"), f"{symbol}{i18n.fmt_num(d.get('diamonds', 0) * rate, 2)}"),
          kpi(tr("Comments"), i18n.fmt_int(d.get('comments', 0)))]
    if d.get("peak_viewers"):
        kp.append(kpi(tr("Peak viewers"), i18n.fmt_int(d['peak_viewers'])))
    if fol.get("change") is not None:
        kp.append(kpi(tr("Followers (now {end})", end=i18n.fmt_int(fol['end'])), _signed(fol["change"])))
    parts = []
    bl = d.get("best_live")
    if bl:
        when = i18n.strftime("%A %d %B, %H:%M", bl["start"])
        parts.append(f"<h2>{esc(tr('Best live'))}</h2><p><b>{esc(when)}</b>{' - ' + esc(bl['title']) if bl.get('title') else ''}"
                     f"<br><span class=\"sub\">{esc(bl['why'])}</span></p>")
    if d.get("best_hour"):
        bh = d["best_hour"]
        label = bh.get("label") or f"{i18n.weekday_names()[bh['weekday']]} {bh['hour']:02d}:00"
        parts.append(f"<h2>{esc(tr('Best hour'))}</h2><p>{esc(label)}</p>")
    if d.get("top_supporters"):
        rows = "".join(
            f"<tr><td>{i}</td><td>{esc((r['nickname'] + ' ') if r['nickname'] else '')}"
            f"{esc('@' + r['handle']) if r['handle'] else ''}</td><td>{i18n.fmt_int(r['diamonds'])}</td><td>{i18n.fmt_int(r['comments'])}</td>"
            f"<td>{r['lives']}</td></tr>" for i, r in enumerate(d["top_supporters"], 1))
        parts.append(f"<h2>{esc(tr('Top supporters'))}</h2><table><tr><th>#</th><th>{esc(tr('Viewer'))}</th><th>{esc(tr('Diamonds'))}</th>"
                     f"<th>{esc(tr('Comments'))}</th><th>{esc(tr('Lives'))}</th></tr>{rows}</table>")
    if d.get("repeat"):
        parts.append(f"<h2>{esc(tr('What to repeat'))}</h2><ul>" + "".join(f"<li>{esc(x)}</li>" for x in d["repeat"]) + "</ul>")
    period = d.get("period") or {}
    span = tr("{start} to {end}", start=day(period['start']), end=day(period['end'])) if period else ""
    foot = tr("Earnings are an estimate at {value} per diamond; TikTok's actual payout differs. Counts cover the "
              "time TT HostKit was connected to each live.", value=f"{symbol}{rate:g}")
    return f"""<!doctype html><html lang="{esc(i18n.language())}"{' dir="rtl"' if i18n.is_rtl() else ''}><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark"><title>{esc(title)}</title>
<style>:root{{--bg:#ffffff;--fg:#1a1c24;--mute:#667085;--line:#e3e5ee;--card:#f6f7fb}}
@media (prefers-color-scheme: dark){{:root{{--bg:#14151b;--fg:#eceef5;--mute:#9aa1b5;--line:#2a2d3a;--card:#1c1e27}}}}
body{{font:15px/1.5 Segoe UI,system-ui,sans-serif;max-width:760px;margin:32px auto;padding:0 20px;background:var(--bg);color:var(--fg)}}
h1{{margin:0 0 2px;font-size:26px}}h2{{font-size:17px;margin:28px 0 8px}}.sub{{color:var(--mute)}}
.lead{{font-size:17px;margin:14px 0}}.ks{{display:flex;flex-wrap:wrap;gap:10px;margin:20px 0}}
.k{{flex:1 1 120px;border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--card)}}
.k b{{display:block;font-size:22px}}.k span{{color:var(--mute);font-size:12px}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line)}}
th{{font-size:11px;text-transform:uppercase;color:var(--mute)}}li{{margin:6px 0}}
footer{{color:var(--mute);font-size:12px;margin:28px 0}}</style>
<h1>{esc(title)}</h1><div class="sub">{esc(span)}</div>
<p class="lead">{esc(d.get('headline') or '')}</p>
<div class="ks">{''.join(kp)}</div>
{''.join(parts)}
<footer>{esc(foot, quote=False)}</footer></html>
"""


def next_digest_time(now: float, weekday: int, hhmm: str) -> float:
    """Epoch seconds of the next local `weekday` (0=Monday) at "HH:MM" strictly after `now`. An unreadable time
    is taken as 09:00. Returns float."""
    try:
        hh, mm = (int(x) for x in str(hhmm).strip().split(":")[:2])
        if not (0 <= hh <= 23 and 0 <= mm <= 59):
            raise ValueError
    except ValueError:
        hh, mm = 9, 0
    lt = time.localtime(now)
    ahead = (int(weekday) - lt.tm_wday) % 7
    for extra in (0, 7):
        t = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday + ahead + extra, hh, mm, 0, 0, 0, -1))
        if t > now:
            return t
    return now + 7 * DAY  # unreachable


# -- H. highlight reel -------------------------------------------------------
def _merge_clips(clips: list[dict], min_gap: float) -> list[dict]:
    out: list[dict] = []
    for c in sorted(clips, key=lambda c: (c["_rec"], c["offset"])):
        last = out[-1] if out else None
        if last and last["src"] == c["src"] and c["offset"] <= last["offset"] + last["length"] + min_gap:
            end = max(last["offset"] + last["length"], c["offset"] + c["length"])
            last["length"] = end - last["offset"]
            if c["label"] not in last["label"].split(" + "):
                last["label"] += " + " + c["label"]
            last["score"] = max(last["score"], c["score"])
            last["ts"] = min(last["ts"], c["ts"])
        else:
            out.append(dict(c))
    return out


def reel_plan(hl: list[dict], recordings: list[tuple], target_s: float = 60, before: float = 6, after: float = 10,
              min_gap: float = 2, max_clip: float = 20.0) -> list[dict]:
    """Choose the cuts for a highlight reel. `hl` = insights.highlights output; `recordings` =
    [(path, rec_start_ts, duration_s or None)].

    Highlights are taken best score first until the reel is at least `target_s` long (it can run over by less
    than one clip, and stays shorter when there is not enough material). Each is mapped to the recording that
    contains it with insights.clip_window and trimmed to `max_clip` seconds (0 for no limit) and to the end of the
    file; moments no recording covers are dropped. Clips from the same recording that overlap or sit within
    `min_gap` seconds are merged. Returns [{"src", "offset", "length", "label", "score", "ts"}] in the order they
    happened: offset and length are seconds into `src`, label joins merged labels with " + ", score is the best
    of the merged moments and ts the earliest."""
    recs = sorted(((str(p), float(s), d) for p, s, d in recordings), key=lambda r: r[1])
    clips: list[dict] = []
    for h in sorted(hl, key=lambda h: (-h.get("score", 0), h["ts"])):
        if sum(c["length"] for c in _merge_clips(clips, min_gap)) >= target_s:
            break
        ts, dur = h["ts"], h.get("dur") or 0
        rec = None
        for r in recs:
            if r[1] <= ts + dur and (r[2] is None or ts < r[1] + r[2]):
                rec = r
        if rec is None:
            continue
        off, length = clip_window(ts, dur, rec[1], before, after)
        if max_clip and length > max_clip:
            length = float(max_clip)
        if rec[2] is not None:
            length = min(length, rec[2] - off)
        if length < 1.0:
            continue
        clips.append({"src": rec[0], "offset": off, "length": length, "label": h.get("label") or "",
                      "score": h.get("score", 0), "ts": ts, "_rec": rec[1]})
    out = _merge_clips(clips, min_gap)
    for c in out:
        del c["_rec"]
    return out


def _drawtext_escape(text: str) -> str:
    """Make text safe as an unquoted drawtext option value inside a filtergraph (used with expansion=none)."""
    text = " ".join(str(text).split())
    text = "".join(ch for ch in text if ch.isprintable())
    for ch in ("\\", "'", ":"):  # option level
        text = text.replace(ch, "\\" + ch)
    text = text.replace("%", "\\%")
    out = []
    for ch in text:  # filtergraph level
        out.append("\\" + ch if ch in "\\'[],;" else ch)
    return "".join(out)


def reel_cut_args(ffmpeg: str, src: str | Path, offset: float, length: float, out: str | Path, vertical: bool = True,
                  caption: str = "", fontfile: str = "") -> list[str]:
    """ffmpeg arguments that re-encode one segment into the reel's uniform format, so segments join with a stream
    copy: h264 + stereo 48 kHz aac, 30 fps, yuv420p, 1080x1920 when `vertical` (1920x1080 otherwise), scaled to fit
    and padded so the picture keeps its shape. A non-empty `caption` is drawn near the bottom; it is escaped for
    drawtext and passed as one argument, so no shell is involved. `fontfile` names a font for builds of ffmpeg that
    cannot find one themselves. Returns list[str]."""
    w, h = (1080, 1920) if vertical else (1920, 1080)
    vf = [f"scale={w}:{h}:force_original_aspect_ratio=decrease", f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black", "setsar=1",
          "fps=30"]
    if caption and " ".join(str(caption).split()):
        font = f"fontfile={_drawtext_escape(str(fontfile).replace(chr(92), '/'))}:" if fontfile else ""
        vf.append(f"drawtext={font}expansion=none:text={_drawtext_escape(caption)}:fontcolor=white:fontsize={w // 24}"
                  f":box=1:boxcolor=black@0.55:boxborderw={w // 60}:x=(w-text_w)/2:y=h-text_h-{h // 10}")
    vf.append("format=yuv420p")
    return [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{offset:.3f}", "-i", str(src),
            "-t", f"{length:.3f}", "-vf", ",".join(vf), "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
            "-video_track_timescale", "90000", "-movflags", "+faststart", str(out)]


def reel_concat_list(paths: Iterable[str | Path]) -> str:
    """Contents of an ffmpeg concat-demuxer list file: one `file '<path>'` line per segment, forward slashes, with
    any single quote in a path written as '\\''. Returns str."""
    lines = []
    for p in paths:
        s = str(p).replace("\\", "/").replace("'", "'\\''")
        lines.append(f"file '{s}'")
    return "\n".join(lines) + ("\n" if lines else "")


def reel_concat_args(ffmpeg: str, list_file: str | Path, out: str | Path) -> list[str]:
    """ffmpeg arguments that join the segments named in a concat list without re-encoding. Returns list[str]."""
    return [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(list_file),
            "-c", "copy", "-movflags", "+faststart", str(out)]
