"""Data access for the host and editor tools: turns stored sessions, chat logs, posts and the
follower cache into the plain structures that `hostkit` and `insights` analyse. No Qt here."""
from __future__ import annotations

import os
import time
from typing import Any

from . import insights as ins

_CACHE: dict[str, tuple] = {}


def load_broadcast(b: dict) -> tuple[dict, list[dict]]:
    """(analysis, events) for one broadcast from group_broadcasts, cached until its logs change."""
    sig = tuple((p, os.path.getmtime(p) if os.path.exists(p) else 0) for p in b["logs"]) + (b["end"], b["open"])
    hit = _CACHE.get(b["key"])
    if hit and hit[0] == sig:
        return hit[1], hit[2]
    ev = ins.load_events(b["logs"])
    a = ins.analyse(ev, b["start"], time.time() if b["open"] else b["end"])
    _CACHE[b["key"]] = (sig, a, ev)
    if len(_CACHE) > 400:
        _CACHE.pop(next(iter(_CACHE)))
    return a, ev


def grouped(db, account_id: int | None = None) -> list[dict]:
    """Broadcasts newest first, for one account or all."""
    rows = db.sessions(2000)
    if account_id:
        rows = [r for r in rows if r["account_id"] == account_id]
    return ins.group_broadcasts(rows)


def broadcasts(db, account_id: int, limit: int = 120) -> list[dict]:
    """Oldest first: [{start, end, title, key, open, events, a, recordings, handle}] for hostkit."""
    out = []
    for b in reversed(grouped(db, account_id)[:limit]):
        a, ev = load_broadcast(b)
        out.append({"start": b["start"], "end": time.time() if b["open"] else b["end"], "title": b.get("title") or "",
                    "key": b["key"], "open": b["open"], "events": ev, "a": a, "recordings": b.get("recordings", []),
                    "handle": b.get("handle") or ""})
    return out


def follower_changes(db, account_id: int) -> list[dict]:
    """Gains (first_seen) and losses (gone_ts) from the follower cache.
    People present at the very first read are not gains: that read only shows who was already there."""
    rows = db.q("SELECT user_id, first_seen, gone_ts FROM relations WHERE account_id=? AND kind='followers'",
                (account_id,))
    firsts = [r["first_seen"] for r in rows if r["first_seen"]]
    baseline = min(firsts) + 600 if firsts else 0  # first full read (pages arrive over a few minutes)
    out: list[dict] = []
    for r in rows:
        if r["first_seen"] and r["first_seen"] > baseline:
            out.append({"ts": r["first_seen"], "kind": "gain", "id": r["user_id"]})
        if r["gone_ts"]:
            out.append({"ts": r["gone_ts"], "kind": "loss", "id": r["user_id"]})
    return out


def anchors(db, account_id: int, bl: list[dict]) -> list[dict]:
    """Lives (at their end) and posts (at publication) that a follower change can be attributed to."""
    out: list[dict[str, Any]] = [{"kind": "live", "key": b["key"], "ts": b["end"],
                                  "title": b["title"] or time.strftime("Live %d %b %H:%M", time.localtime(b["start"]))}
                                 for b in bl]
    for p in db.q("SELECT id, title, created_ts, kind FROM posts WHERE account_id=? AND created_ts IS NOT NULL "
                  "AND COALESCE(kind,'')!='story'", (account_id,)):
        out.append({"kind": "post", "key": p["id"], "ts": p["created_ts"], "title": (p["title"] or "Post")[:80]})
    return out


def known_supporters(bl: list[dict]) -> dict:
    """user id -> {diamonds, lives, nickname} from earlier broadcasts, for the live co-pilot."""
    known: dict[str, dict] = {}
    for row in ins.supporters([b["events"] for b in bl]):
        uid = str(row.get("id") or row.get("handle") or "")
        if uid:
            known[uid] = {"diamonds": row.get("diamonds", 0), "lives": row.get("lives", 0),
                          "nickname": row.get("nickname") or row.get("handle") or ""}
    return known
