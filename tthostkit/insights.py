"""Broadcast analytics for hosts and editors. Pure functions over saved chat logs
and live-session rows: no network, no Qt. Unit tested.

A *broadcast* is one live as the host ran it. The app may connect to the same
room several times (reconnects, restarts), which leaves several session rows and
chat logs; they are grouped back into one broadcast here.
"""
from __future__ import annotations

import csv
import html
import io
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable
from . import i18n
from .i18n import N_, ntr, tr

BIN = 60  # seconds per timeline bin
REPLAY_WINDOW = 5.0  # seconds after joining a room in which repeated chat lines are treated as a replay
REPLAY_LOOKBACK = 120.0  # a replayed line was first seen no longer than this before the connection dropped
OPEN_FRESH = 300.0  # a chat log written this recently means its live is still in progress
# A highlight's label and detail are kept in English with the live's analysis (on disk, in summaries, and in
# hostdata's memory), so they are never translated where they are made: label_of() and detail_of() put them in
# the language in use where they are shown.
KIND_LABEL = {"chat": N_("Chat spike"), "gift": N_("Gift burst"), "viewers": N_("Viewer peak"), "follow": N_("Follow burst"),
              "marker": N_("Marked moment")}
MARKED = N_("Marked by you")   # the detail of a marker that has no note
_DETAIL = {"chat": re.compile(r"^(\d+) comments in (\d+) min$"), "gift": re.compile(r"^([\d,]+) diamonds from (\d+) gifts?$"),
           "follow": re.compile(r"^(\d+) new followers$"), "viewers": re.compile(r"^([\d,]+) watching$")}


def label_of(h: dict) -> str:
    """The name of a highlight's kind ("Chat spike") in the language in use."""
    label = KIND_LABEL.get(h.get("kind"))
    return tr(label) if label else str(h.get("label") or "")


def detail_of(h: dict) -> str:
    """A highlight's detail ("120 comments in 3 min") in the language in use. The analysis keeps it in English;
    it is read back here. A note the user typed, or anything not recognised, is given back as it is."""
    text = str(h.get("detail") or "")
    kind = h.get("kind")
    if kind == "marker":
        return tr(MARKED) if text == MARKED else text
    m = _DETAIL[kind].match(text) if kind in _DETAIL else None
    if not m:
        return text
    if kind == "chat":
        return tr("{comments} comments in {minutes} min", comments=m.group(1), minutes=m.group(2))
    if kind == "gift":
        return ntr("{diamonds} diamonds from {n} gift", "{diamonds} diamonds from {n} gifts", int(m.group(2)), n=m.group(2),
                   diamonds=i18n.fmt_int(int(m.group(1).replace(",", ""))))
    if kind == "follow":
        return tr("{n} new followers", n=m.group(1))
    return tr("{n} watching", n=i18n.fmt_int(int(m.group(1).replace(",", ""))))  # i18n: viewers at the busiest moment: 1,234 watching


# -- loading -----------------------------------------------------------------
_intern = sys.intern


def _slim_user(u: dict, users: dict) -> dict:
    """A viewer as the analytics need them: without the link to their picture (about 300 bytes, on every line),
    and as ONE dict for every line of theirs in a broadcast instead of a copy per line. Two lines share a dict
    only when everything else in it is the same (a nickname changed mid-live stays two dicts). Read only:
    nothing may change a viewer's dict afterwards."""
    u.pop("avatar", None)
    try:
        key = tuple(u.items())
        hit = users.get(key)
    except TypeError:  # a value that cannot be compared (never written by this app): keep the dict as it is
        return u
    if hit is None:
        hit = users[key] = {_intern(k): (_intern(v) if type(v) is str else v) for k, v in u.items()}
    return hit


def _slim(out: dict, users: dict) -> dict:
    """One log line without what no analytics reads: pictures' links (`avatar`), a gift's `icon`, a comment's
    `emotes`; its viewer as the one dict the broadcast holds for them. Changes and returns the line."""
    t = out["t"]
    if type(t) is str:
        t = out["t"] = _intern(t)
    u = out.get("user")
    if type(u) is dict:
        out["user"] = _slim_user(u, users)
    if t == "comment":
        out.pop("emotes", None)
    elif t == "gift":
        out.pop("icon", None)
    elif t == "likes":
        for x in out.get("by") or []:
            if type(x) is dict and type(x.get("user")) is dict:
                x["user"] = _slim_user(x["user"], users)
    elif t == "people":
        for x in out.get("rows") or []:
            if type(x) is dict and type(x.get("user")) is dict:
                x["user"] = _slim_user(x["user"], users)
    elif t == "guests":
        for x in out.get("guests") or []:
            if type(x) is dict:
                x.pop("avatar", None)
    elif t == "rank":
        for x in out.get("top") or []:
            if type(x) is dict:
                x.pop("avatar", None)
    return out


def read_log(path: str | Path, slim: bool = False, users: dict | None = None) -> list[dict]:
    """Read one JSON-lines chat log. Broken lines (a crash mid-write) are skipped.
    slim: leave out what only the live window draws (see _slim); `users` is shared between the logs of
    one broadcast so a viewer is held once."""
    out: list[dict] = []
    if slim and users is None:
        users = {}
    if slim:
        whole = _read_whole(path)
        if whole is not None:
            return [_slim(r, users) for r in whole if isinstance(r, dict) and r.get("t")]
    loads = json.loads
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("t"):
                    out.append(_slim({_intern(k): v for k, v in r.items()}, users) if slim else r)
    except OSError:
        pass
    return out


def _read_whole(path: str | Path) -> list | None:
    """Every line of a log parsed in one go, or None when that cannot stand for reading it line by line (a
    line cut off by a crash, a file that cannot be read): the caller then reads it line by line.
    One parse over the whole file is quicker than one per line, and it stores each field name once for the
    file instead of once per line, which is a good part of what a log takes in memory."""
    try:
        with open(path, encoding="utf-8") as fh:
            lines = [x for x in fh.read().split("\n") if x.strip()]
    except OSError:
        return None
    try:
        rows = json.loads("[" + ",".join(lines) + "]")
    except (ValueError, RecursionError):
        return None
    return rows if len(rows) == len(lines) else None  # one record per line, or the lines are not what they seem


def log_end(path: str | Path) -> float:
    """When a chat log was last written: the time of its last timed line, else the file's own
    modification time, else 0. Reads only the tail of the file."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            size = fh.tell()
            fh.seek(max(0, size - 65536))
            lines = fh.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return 0.0
    for line in reversed(lines):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if isinstance(r, dict) and isinstance(r.get("ts"), (int, float)) and not isinstance(r.get("ts"), bool):
            return float(r["ts"])
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


def _log_mtime(path: str | Path) -> float:
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


def group_broadcasts(sessions: Iterable[Any], gap: float = 900, now: float | None = None,
                     live: dict | None = None, fresh: float = OPEN_FRESH) -> list[dict]:
    """Group live_sessions rows into broadcasts, newest first.
    Rows join a broadcast when they share account and room id, or (no room id) start within `gap` of its end.

    A broadcast is "open" (in progress) only when its last row has no end time, it is the newest broadcast of
    its account, and either the account is live now (`live`: account id -> its current room id, for the accounts
    whose is_live flag is set) or its chat log was written in the last `fresh` seconds. A row that never got an
    end time (a crash, a power cut) otherwise ends at the last line of its chat log."""
    now = now or time.time()
    rows = sorted((dict(s) for s in sessions), key=lambda r: (r.get("account_id") or 0, r.get("started_ts") or 0))
    out: list[dict] = []
    cur: dict | None = None
    for r in rows:
        start = r.get("started_ts") or 0
        end = r.get("ended_ts") or 0
        same = (cur is not None and cur["account_id"] == r.get("account_id") and (
            (r.get("room_id") and r.get("room_id") == cur["room_id"]) or
            (not r.get("room_id") and start - cur["end"] <= gap)))
        if not same:
            cur = {"account_id": r.get("account_id"), "handle": r.get("handle") or "", "nickname": r.get("nickname") or "",
                   "room_id": r.get("room_id") or "", "title": r.get("title") or "", "start": start, "end": end or start,
                   "open": False, "peak_viewers": 0, "logs": [], "recordings": [], "session_ids": [], "_per_log": {}}
            out.append(cur)
        cur["session_ids"].append(r.get("id"))
        cur["title"] = cur["title"] or (r.get("title") or "")
        cur["open"] = not end  # the last row decides
        cur["end"] = max(cur["end"], end or start)
        cur["peak_viewers"] = max(cur["peak_viewers"], r.get("peak_viewers") or 0)
        log = r.get("chatlog_path") or ""
        if log and log not in cur["logs"]:
            cur["logs"].append(log)
        rec = r.get("recording_path") or ""
        if rec and rec not in cur["recordings"]:
            cur["recordings"].append(rec)
        # counters are cumulative per connection object, and one object keeps one log
        k = log or f"row{r.get('id')}"
        c, d, g = cur["_per_log"].get(k, (0, 0, 0))
        cur["_per_log"][k] = (max(c, r.get("comments") or 0), max(d, r.get("diamonds") or 0), max(g, r.get("gifts") or 0))
    newest: dict[Any, dict] = {}
    for b in out:
        if b["account_id"] not in newest or b["start"] >= newest[b["account_id"]]["start"]:
            newest[b["account_id"]] = b
    for b in out:
        per = b.pop("_per_log")
        b["comments"] = sum(v[0] for v in per.values())
        b["diamonds"] = sum(v[1] for v in per.values())
        b["gifts"] = sum(v[2] for v in per.values())
        b["key"] = f"{b['account_id']}:{b['room_id'] or int(b['start'])}"
        if not b["open"]:
            continue
        # the last row has no end time: still running, or cut off without one
        running = False
        if newest[b["account_id"]] is b:
            if live is not None and b["account_id"] in live:
                room = str(live[b["account_id"]] or "")
                running = not room or not b["room_id"] or room == str(b["room_id"])
            if not running:
                running = any(abs(now - _log_mtime(p)) <= fresh for p in b["logs"])
        if not running:
            b["open"] = False
            b["end"] = max(b["end"], max((log_end(p) for p in b["logs"]), default=0.0))
    out.sort(key=lambda b: b["start"], reverse=True)
    return out


def load_events(logs: Iterable[str | Path], slim: bool = False) -> list[dict]:
    """All timed records of a broadcast in time order.
    TikTok replays the last few chat lines every time a room is joined, so comments that arrive in the first
    seconds after a (re)connect and were already seen are dropped; otherwise each reconnect looks like a chat spike.
    slim: without the pictures' links, gift icons and emotes (hostdata loads every broadcast this way: a
    comment line is mostly its sender's picture link, and no analytics reads it)."""
    users: dict = {}
    files = [read_log(p, slim, users) for p in logs]
    files.sort(key=lambda recs: next((r["ts"] for r in recs if isinstance(r.get("ts"), (int, float))), 0))
    ev: list[dict] = []
    seen: dict[tuple[str, str], float] = {}  # comment -> when it was last kept
    mids: set[str] = set()                   # gift message ids already kept
    last = 0.0                               # time of the latest line read so far
    for recs in files:
        pending, until, cut = False, 0.0, 0.0
        for r in recs:
            if r["t"] == "connect":
                pending = True
                continue
            if not isinstance(r.get("ts"), (int, float)):
                continue
            if pending:
                # a replay repeats the last lines from before the connection dropped, so only a comment
                # first seen shortly before the last line read then can be one
                pending, until, cut = False, r["ts"] + REPLAY_WINDOW, (last or r["ts"]) - REPLAY_LOOKBACK
            if r["t"] == "comment":
                key = (_uid(r.get("user")), r.get("text") or "")
                if r["ts"] <= until and key in seen and seen[key] >= cut:
                    continue
                seen[key] = r["ts"]
            elif r["t"] == "gift" and r.get("mid"):
                mid = str(r["mid"])
                if mid in mids:  # the same gift message delivered twice (TikTok repeats messages after a reconnect)
                    continue
                mids.add(mid)
            last = max(last, r["ts"])
            ev.append(r)
    ev.sort(key=lambda r: r["ts"])
    return ev


# -- analysis ----------------------------------------------------------------
def _uid(u: dict | None) -> str:
    u = u or {}
    return str(u.get("id") or u.get("handle") or "")


def _name(u: dict | None) -> tuple[str, str]:
    u = u or {}
    return (u.get("handle") or "", " ".join(str(u.get("nickname") or "").split()))


def analyse(events: list[dict], start: float = 0, end: float = 0, bin_s: int = BIN) -> dict:
    """Totals, per-minute series, leaderboards, guests and highlights for one broadcast."""
    timed = [e for e in events if isinstance(e.get("ts"), (int, float))]
    if timed:
        start = min(start, timed[0]["ts"]) if start else timed[0]["ts"]
        end = max(end, timed[-1]["ts"])
    end = max(end, start)
    n = max(1, int((end - start) // bin_s) + 1)
    bins = [{"t": start + i * bin_s, "comments": 0, "diamonds": 0, "gifts": 0, "follows": 0, "viewers": None}
            for i in range(n)]
    chat: Counter = Counter()
    gift: Counter = Counter()
    gift_n: Counter = Counter()
    who: dict[str, dict] = {}
    guests: dict[str, dict] = {}
    markers: list[dict] = []
    follows = 0
    viewers: list[int] = []
    likes = 0
    for e in timed:
        i = min(n - 1, max(0, int((e["ts"] - start) // bin_s)))
        t = e["t"]
        uid = _uid(e.get("user"))
        if uid and e.get("user"):
            who[uid] = e["user"]
        if t == "comment":
            bins[i]["comments"] += 1
            if uid:
                chat[uid] += 1
        elif t == "gift":
            d = int(e.get("diamonds") or 0)
            c = int(e.get("count") or 1)
            bins[i]["diamonds"] += d
            bins[i]["gifts"] += c
            if uid:
                gift[uid] += d
                gift_n[uid] += c
        elif t == "follow":
            bins[i]["follows"] += 1
            follows += 1
        elif t == "stats":
            v = int(e.get("viewers") or 0)
            viewers.append(v)
            bins[i]["viewers"] = max(bins[i]["viewers"] or 0, v)
            likes = max(likes, int(e.get("likes") or 0))
        elif t == "marker":
            markers.append({"ts": e["ts"], "note": str(e.get("note") or "")})
        elif t == "guests":
            for gi in e.get("guests") or []:
                k = str(gi.get("key") or gi.get("id") or gi.get("handle") or "")
                if not k:
                    continue
                cur = guests.setdefault(k, {"handle": gi.get("handle") or "", "nickname": gi.get("nickname") or "",
                                            "first": e["ts"], "last": e["ts"]})
                cur["handle"] = gi.get("handle") or cur["handle"]
                cur["nickname"] = gi.get("nickname") or cur["nickname"]
                if not gi.get("left"):
                    cur["last"] = e["ts"]

    def board(counter: Counter, extra: Counter | None = None, key: str = "value") -> list[dict]:
        rows = []
        for uid, v in counter.most_common(2000):  # the screen pages these 100 at a time
            h, nick = _name(who.get(uid))
            row = {"id": uid, "handle": h, "nickname": nick, key: v}
            if extra is not None:
                row["gifts"] = extra[uid]
            rows.append(row)
        return rows

    res = {
        "start": start, "end": end, "duration": end - start, "bin": bin_s,
        "comments": sum(b["comments"] for b in bins), "chatters": len(chat),
        "gifts": sum(b["gifts"] for b in bins), "diamonds": sum(b["diamonds"] for b in bins),
        "gifters": len(gift), "follows": follows, "likes": likes,
        "peak_viewers": max(viewers) if viewers else None,
        "avg_viewers": round(sum(viewers) / len(viewers)) if viewers else None,
        "series": bins, "markers": markers,
        "top_gifters": board(gift, gift_n, "diamonds"), "top_chatters": board(chat, None, "comments"),
        "guests": sorted(guests.values(), key=lambda g_: g_["first"]),
    }
    res["highlights"] = highlights(bins, markers, bin_s)
    return res


def highlights(bins: list[dict], markers: list[dict] | None = None, bin_s: int = BIN, limit: int = 25) -> list[dict]:
    """Moments worth clipping: chat spikes, gift bursts, follow bursts, the viewer peak and manual markers.
    A spike is a minute well above the broadcast's own average, so quiet and busy rooms both work."""
    out: list[dict] = []
    if bins:
        n = len(bins)
        mean_c = sum(b["comments"] for b in bins) / n
        mean_d = sum(b["diamonds"] for b in bins) / n
        thr_c = max(4.0, 2.0 * mean_c)
        thr_d = max(30.0, 3.0 * mean_d)

        def runs(test, kind, describe, score):
            i = 0
            while i < n:
                if not test(bins[i]):
                    i += 1
                    continue
                j = i
                while j + 1 < n and test(bins[j + 1]):
                    j += 1
                seg = bins[i:j + 1]
                out.append({"ts": seg[0]["t"], "dur": len(seg) * bin_s, "kind": kind, "label": KIND_LABEL[kind],
                            "detail": describe(seg), "score": score(seg)})
                i = j + 1

        runs(lambda b: b["comments"] >= thr_c, "chat",
             lambda s: f"{sum(b['comments'] for b in s)} comments in {len(s)} min",
             lambda s: max(b["comments"] for b in s) / max(1.0, mean_c or 1.0))
        runs(lambda b: b["diamonds"] >= thr_d, "gift",
             lambda s: f"{sum(b['diamonds'] for b in s):,} diamonds from {sum(b['gifts'] for b in s)} gift"
                       + ("" if sum(b['gifts'] for b in s) == 1 else "s"),
             lambda s: 2.0 + max(b["diamonds"] for b in s) / max(1.0, mean_d or 1.0))
        runs(lambda b: b["follows"] >= 3, "follow",
             lambda s: f"{sum(b['follows'] for b in s)} new followers",
             lambda s: 1.0 + sum(b["follows"] for b in s) / 3.0)
        seen = [b for b in bins if b["viewers"]]
        if seen:
            top = max(seen, key=lambda b: b["viewers"])
            out.append({"ts": top["t"], "dur": bin_s, "kind": "viewers", "label": KIND_LABEL["viewers"],
                        "detail": f"{top['viewers']:,} watching", "score": 2.5})
    out.sort(key=lambda h: h["score"], reverse=True)
    out = out[:limit]
    for m in markers or []:
        out.append({"ts": m["ts"], "dur": 0, "kind": "marker", "label": KIND_LABEL["marker"],
                    "detail": m.get("note") or MARKED, "score": 99.0})
    out.sort(key=lambda h: h["ts"])
    return out


def supporters(broadcast_events: list[list[dict]]) -> list[dict]:
    """Everyone who chatted or gifted across broadcasts, best supporters first."""
    agg: dict[str, dict] = {}
    for idx, events in enumerate(broadcast_events):
        for e in events:
            if e.get("t") not in ("comment", "gift", "follow"):
                continue
            uid = _uid(e.get("user"))
            if not uid:
                continue
            h, nick = _name(e.get("user"))
            a = agg.setdefault(uid, {"id": uid, "handle": h, "nickname": nick, "diamonds": 0, "gifts": 0,
                                     "comments": 0, "lives": set(), "first": e["ts"], "last": e["ts"], "followed": False})
            a["handle"] = h or a["handle"]
            a["nickname"] = nick or a["nickname"]
            a["lives"].add(idx)
            a["first"] = min(a["first"], e.get("ts") or a["first"])
            a["last"] = max(a["last"], e.get("ts") or a["last"])
            if e["t"] == "comment":
                a["comments"] += 1
            elif e["t"] == "gift":
                a["diamonds"] += int(e.get("diamonds") or 0)
                a["gifts"] += int(e.get("count") or 1)
            else:
                a["followed"] = True
    rows = []
    for a in agg.values():
        a["lives"] = len(a["lives"])
        rows.append(a)
    rows.sort(key=lambda a: (a["diamonds"], a["lives"], a["comments"]), reverse=True)
    return rows


def supporter_part(events: list[dict]) -> dict[str, list]:
    """What `supporters` needs from ONE broadcast, so it can be worked out once and kept with the broadcast:
    user id -> [handle, nickname, diamonds, gifts, comments, followed, time of their first line,
    earliest time, latest time]. `supporters_from` adds these up to exactly what `supporters` returns."""
    part: dict[str, list] = {}
    for e in events:
        t = e.get("t")
        if t not in ("comment", "gift", "follow"):
            continue
        uid = _uid(e.get("user"))
        if not uid:
            continue
        h, nick = _name(e.get("user"))
        p = part.get(uid)
        if p is None:
            p = part[uid] = [h, nick, 0, 0, 0, False, e["ts"], None, None]
        else:
            p[0] = h or p[0]
            p[1] = nick or p[1]
        ts = e.get("ts")
        if ts:
            p[7] = ts if p[7] is None else min(p[7], ts)
            p[8] = ts if p[8] is None else max(p[8], ts)
        if t == "comment":
            p[4] += 1
        elif t == "gift":
            p[2] += int(e.get("diamonds") or 0)
            p[3] += int(e.get("count") or 1)
        else:
            p[5] = True
    return part


def supporters_from(parts: Iterable[dict[str, list]]) -> list[dict]:
    """`supporters` for broadcasts whose `supporter_part` is already known (the same rows, in the same order)."""
    agg: dict[str, dict] = {}
    for part in parts:
        for uid, p in part.items():
            a = agg.get(uid)
            if a is None:
                a = agg[uid] = {"id": uid, "handle": p[0], "nickname": p[1], "diamonds": 0, "gifts": 0, "comments": 0,
                                "lives": 0, "first": p[6], "last": p[6], "followed": False}
            else:
                a["handle"] = p[0] or a["handle"]
                a["nickname"] = p[1] or a["nickname"]
            a["lives"] += 1
            if p[7] is not None:
                a["first"] = min(a["first"], p[7])
                a["last"] = max(a["last"], p[8])
            a["diamonds"] += p[2]
            a["gifts"] += p[3]
            a["comments"] += p[4]
            a["followed"] = a["followed"] or p[5]
    rows = list(agg.values())
    rows.sort(key=lambda a: (a["diamonds"], a["lives"], a["comments"]), reverse=True)
    return rows


def best_times(analyses: list[dict]) -> dict:
    """7x24 grid (Mon=0, local time) of minutes live, comments, diamonds and average viewers."""
    grid = [[{"minutes": 0.0, "comments": 0, "diamonds": 0, "viewers": 0, "vn": 0} for _ in range(24)] for _ in range(7)]
    for a in analyses:
        per = a.get("bin", BIN) / 60.0
        for b in a.get("series", []):
            lt = time.localtime(b["t"])
            c = grid[lt.tm_wday][lt.tm_hour]
            c["minutes"] += per
            c["comments"] += b["comments"]
            c["diamonds"] += b["diamonds"]
            if b.get("viewers"):
                c["viewers"] += b["viewers"]
                c["vn"] += 1
    best = None
    for d in range(7):
        for h in range(24):
            c = grid[d][h]
            c["avg_viewers"] = round(c["viewers"] / c["vn"]) if c["vn"] else 0
            c["comments_per_min"] = c["comments"] / c["minutes"] if c["minutes"] else 0.0
            c["diamonds_per_hour"] = c["diamonds"] / c["minutes"] * 60 if c["minutes"] else 0.0
            if c["minutes"] >= 10:
                score = (c["diamonds_per_hour"], c["comments_per_min"], c["avg_viewers"])
                if best is None or score > best[0]:
                    best = (score, d, h)
    return {"grid": grid, "best": (best[1], best[2]) if best else None}


# -- formatting and exports --------------------------------------------------
def clock(seconds: float) -> str:
    s = int(max(0, seconds))
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def _srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    return f"{ms // 3600000:02d}:{ms % 3600000 // 60000:02d}:{ms % 60000 // 1000:02d},{ms % 1000:03d}"


def chapters_text(hl: list[dict], start: float) -> str:
    """Chapter list for a video description: one 'MM:SS title' line per moment, starting at 00:00."""
    lines = ["00:00 " + tr("Start")]  # i18n: the first chapter of a video
    last = 0
    for h in hl:
        off = int(h["ts"] - start)
        if off - last < 10:
            continue
        last = off
        stamp = clock(off) if off >= 3600 else clock(off)[3:]
        lines.append(f"{stamp} {label_of(h)}: {detail_of(h)}")
    return "\n".join(lines) + "\n"


def markers_csv(hl: list[dict], start: float) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([tr("Name"), tr("Start"), tr("Duration"), tr("Type"), tr("Detail"), tr("Local time")])
    for h in hl:
        w.writerow([label_of(h), clock(h["ts"] - start), clock(h["dur"]), h["kind"], detail_of(h),
                    time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(h["ts"]))])
    return buf.getvalue()


def markers_edl(hl: list[dict], start: float, title: str = "TT HostKit markers", fps: int = 30) -> str:
    """Marker EDL in the layout DaVinci Resolve reads (Timelines > Import > Timeline Markers from EDL).
    Timecodes assume a timeline that starts at 01:00:00:00."""
    colors = {"chat": "Blue", "gift": "Yellow", "viewers": "Green", "follow": "Cyan", "marker": "Red"}

    def tc(sec: float, frames: int = 0) -> str:
        s = int(sec) + 3600
        return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}:{frames:02d}"

    lines = [f"TITLE: {title}", "FCM: NON-DROP FRAME", ""]
    for i, h in enumerate(hl, 1):
        off = max(0.0, h["ts"] - start)
        a, b = tc(off), tc(off, 1)
        name = re.sub(r"[|\r\n]", " ", f"{label_of(h)} - {detail_of(h)}")
        dur = max(1, int(h["dur"] * fps))
        lines.append(f"{i:03d}  001      V     C        {a} {b} {a} {b}  ")
        lines.append(f" |C:ResolveColor{colors.get(h['kind'], 'Blue')} |M:{name} |D:{dur}")
        lines.append("")
    return "\n".join(lines)


def chat_srt(events: list[dict], start: float, hold: float = 4.0, gifts: bool = True) -> str:
    """Chat as subtitles timed against a recording that began at `start`."""
    cues: list[tuple[float, str]] = []
    for e in events:
        if e.get("ts") is None or e["ts"] < start:
            continue
        h, nick = _name(e.get("user"))
        name = nick or (("@" + h) if h else tr("viewer"))  # i18n: in place of a name nobody knows, in subtitles
        if e["t"] == "comment" and (e.get("text") or "").strip():
            cues.append((e["ts"] - start, f"{name}: {' '.join(e['text'].split())}"))
        elif gifts and e["t"] == "gift":
            cnt = int(e.get("count") or 1)
            gift = e.get("gift")
            if gift and cnt > 1:
                said = tr("{name} sent {gift} x{n}", name=name, gift=gift, n=cnt)
            elif gift:
                said = tr("{name} sent {gift}", name=name, gift=gift)
            elif cnt > 1:
                said = tr("{name} sent a gift x{n}", name=name, n=cnt)
            else:
                said = tr("{name} sent a gift", name=name)
            cues.append((e["ts"] - start, said))
    out = []
    for i, (t0, text) in enumerate(cues, 1):
        out.append(f"{i}\n{_srt_time(t0)} --> {_srt_time(t0 + hold)}\n{text}\n")
    return "\n".join(out)


def chat_csv(events: list[dict], start: float) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([tr("Offset"), tr("Local time"), tr("Type"), tr("Handle"), tr("Nickname"), tr("Text"), tr("Gift"), tr("Count"), tr("Diamonds")])
    for e in events:
        if e.get("t") not in ("comment", "gift", "follow", "marker"):
            continue
        h, nick = _name(e.get("user"))
        w.writerow([clock(e["ts"] - start), time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(e["ts"])), e["t"], h, nick,
                    e.get("text") or e.get("note") or "", e.get("gift") or "", e.get("count") or "",
                    e.get("diamonds") or ""])
    return buf.getvalue()


def supporters_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([tr("Handle"), tr("Nickname"), tr("Diamonds"), tr("Gifts"), tr("Comments"), tr("Lives attended"), tr("Followed during a live"),
                tr("First seen"), tr("Last seen")])
    for r in rows:
        w.writerow([r["handle"], r["nickname"], r["diamonds"], r["gifts"], r["comments"], r["lives"],
                    tr("yes") if r["followed"] else "", time.strftime("%Y-%m-%d %H:%M", time.localtime(r["first"])),
                    time.strftime("%Y-%m-%d %H:%M", time.localtime(r["last"]))])
    return buf.getvalue()


def money(diamonds: int, rate: float, symbol: str = "$") -> str:
    return f"{symbol}{i18n.fmt_num(diamonds * rate, 2)}"


def report_html(b: dict, a: dict, rate: float = 0.005, symbol: str = "$") -> str:
    """Self-contained one-page report of a broadcast (no external assets)."""
    esc = html.escape
    host = esc(b.get("nickname") or b.get("handle") or "")
    title = esc(tr("Live report - {host}", host=b.get("nickname") or b.get("handle") or ""))
    when = i18n.strftime("%A %d %B %Y, %H:%M", a["start"])
    series = a["series"]
    w_, h_ = 900, 180
    mx = max([s["comments"] for s in series] + [1])
    step = w_ / max(1, len(series))
    bars = "".join(
        f'<rect x="{i * step:.1f}" y="{h_ - s["comments"] / mx * h_:.1f}" width="{max(1.0, step - 1):.1f}" '
        f'height="{s["comments"] / mx * h_:.1f}" fill="#7C6CFF"/>' for i, s in enumerate(series))
    dots = "".join(
        f'<circle cx="{i * step + step / 2:.1f}" cy="8" r="4" fill="#F5B83D"><title>{esc(tr("{n} diamonds", n=s["diamonds"]))}</title></circle>'
        for i, s in enumerate(series) if s["diamonds"])

    def kpi(label: str, value: str) -> str:
        return f'<div class="k"><b>{esc(str(value))}</b><span>{esc(label)}</span></div>'

    def table(title: str, head: list[str], rows: list[list[str]]) -> str:
        if not rows:
            return ""
        th = "".join(f"<th>{esc(x)}</th>" for x in head)
        body = "".join("<tr>" + "".join(f"<td>{esc(str(c))}</td>" for c in r) + "</tr>" for r in rows)
        return f"<h2>{esc(title)}</h2><table><tr>{th}</tr>{body}</table>"

    def person(r: dict) -> str:
        return (r["nickname"] + " " if r["nickname"] else "") + (f"@{r['handle']}" if r["handle"] else "")

    kp = [kpi(tr("Duration"), clock(a["duration"])), kpi(tr("Comments"), i18n.fmt_int(a['comments'])),
          kpi(tr("People chatting"), i18n.fmt_int(a['chatters'])), kpi(tr("Diamonds"), i18n.fmt_int(a['diamonds'])),
          kpi(tr("Estimated earnings"), money(a["diamonds"], rate, symbol)), kpi(tr("New followers"), i18n.fmt_int(a['follows']))]
    peak = a["peak_viewers"] or b.get("peak_viewers")
    if peak:
        kp.insert(1, kpi(tr("Peak viewers"), i18n.fmt_int(peak)))
    body = "".join([
        table(tr("Highlights"), [tr("Time"), tr("Moment"), tr("Detail")],
              [[clock(h["ts"] - a["start"]), label_of(h), detail_of(h)] for h in a["highlights"]]),
        table(tr("Top gifters"), ["#", tr("Viewer"), tr("Diamonds"), tr("Gifts")],
              [[i, person(r), i18n.fmt_int(r['diamonds']), r["gifts"]] for i, r in enumerate(a["top_gifters"][:15], 1)]),
        table(tr("Most active in chat"), ["#", tr("Viewer"), tr("Comments")],
              [[i, person(r), r["comments"]] for i, r in enumerate(a["top_chatters"][:15], 1)]),
        table(tr("Guests on screen"), [tr("Guest"), tr("From"), tr("Until")],  # i18n: From, Until: when a guest was on screen
              [[person(g_) or tr("Unnamed guest"), clock(g_["first"] - a["start"]), clock(g_["last"] - a["start"])]
               for g_ in a["guests"]]),
    ])
    foot = html.escape(tr("Earnings are an estimate at {price} per diamond; TikTok's actual payout differs. Counts cover the time "
                          "TT HostKit was connected to the room.", price=f"{symbol}{rate:g}"), quote=False)
    return f"""<!doctype html><html lang="{esc(i18n.language())}"><meta charset="utf-8"><title>{title}</title>
<style>body{{font:15px/1.5 Segoe UI,system-ui,sans-serif;max-width:940px;margin:32px auto;padding:0 20px;color:#1a1c24}}
h1{{margin:0 0 2px;font-size:26px}}h2{{font-size:17px;margin:28px 0 8px}}.sub{{color:#667}}
.ks{{display:flex;flex-wrap:wrap;gap:10px;margin:20px 0}}.k{{flex:1 1 120px;border:1px solid #e3e5ee;border-radius:12px;padding:12px 14px}}
.k b{{display:block;font-size:22px}}.k span{{color:#667;font-size:12px}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:6px 8px;border-bottom:1px solid #e9ebf2}}
th{{font-size:11px;text-transform:uppercase;color:#667}}svg{{width:100%;height:auto;background:#f6f7fb;border-radius:10px}}
footer{{color:#889;font-size:12px;margin:28px 0}}</style>
<h1>{host}</h1><div class="sub">@{esc(b.get('handle') or '')} · {esc(when)}{' · ' + esc(b['title']) if b.get('title') else ''}</div>
<div class="ks">{''.join(kp)}</div>
<h2>{esc(tr("Comments per minute"))} <span class="sub">{esc(tr("(dots mark minutes with gifts)"))}</span></h2>
<svg viewBox="0 0 {w_} {h_}" preserveAspectRatio="none">{bars}{dots}</svg>
{body}
<footer>{foot}</footer></html>
"""


# -- recordings and clips ----------------------------------------------------
_STAMP = re.compile(r"(\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2})")


def recording_start(path: str | Path) -> float | None:
    """Recordings are named <handle>_<YYYY-mm-dd_HH-MM-SS>; that stamp is when ffmpeg started."""
    m = _STAMP.search(Path(path).stem)
    if not m:
        return None
    try:
        return time.mktime(time.strptime(m.group(1), "%Y-%m-%d_%H-%M-%S"))
    except ValueError:
        return None


def recordings_for(folder: str | Path, start: float, end: float, known: Iterable[str] = ()) -> list[tuple[Path, float]]:
    """Recording files that overlap a broadcast: (path, start time), oldest first."""
    found: dict[str, tuple[Path, float]] = {}
    cands = [Path(k) for k in known]
    f = Path(folder)
    if f.is_dir():
        cands += [p for p in f.iterdir() if p.suffix.lower() in (".mp4", ".mkv", ".ts")]
    for p in cands:
        t0 = recording_start(p)
        if t0 is None or not p.exists():
            continue
        if start - 120 <= t0 <= end + 5:
            found[str(p).lower()] = (p, t0)
    return sorted(found.values(), key=lambda x: x[1])


def clip_window(moment_ts: float, moment_dur: float, rec_start: float, before: float, after: float) -> tuple[float, float]:
    """(offset into the recording, clip length) for a moment, padded and clamped at the start."""
    a = max(0.0, moment_ts - rec_start - before)
    b = max(a + 1.0, moment_ts - rec_start + moment_dur + after)
    return a, b - a


def clip_args(ffmpeg: str, src: str | Path, offset: float, length: float, out: str | Path, mode: str = "copy") -> list[str]:
    """ffmpeg arguments for one clip. 'copy' is instant and lossless but cuts on keyframes;
    'exact' re-encodes for frame-accurate cuts; 'audio' writes an .m4a of the sound only."""
    args = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{offset:.3f}", "-i", str(src), "-t", f"{length:.3f}"]
    if mode == "exact":
        args += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "160k",
                 "-movflags", "+faststart"]
    elif mode == "audio":
        args += ["-vn", "-c:a", "aac", "-b:a", "192k"]
    else:
        args += ["-c", "copy", "-avoid_negative_ts", "make_zero", "-movflags", "+faststart"]
    return args + [str(out)]
