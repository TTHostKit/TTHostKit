"""Search everything said and sent in saved lives: comments, gifts, follows, guests and battles,
by words, by person, by host, by date and by gift size. No Qt here."""
from __future__ import annotations

import csv
import io
import time

from . import replay

KINDS = [("comment", "Chat"), ("gift", "Gifts"), ("follow", "Follows"), ("guest", "Guests"), ("battle", "Battles")]


def _hay(it: dict) -> str:
    u = it["user"]
    return f"{it['text']} {u.get('nickname', '')} @{u.get('handle', '')}".lower()


def find(broadcasts: list[dict], text: str = "", kinds: set[str] | None = None, person: str = "",
         min_diamonds: int = 0, since: float = 0.0, until: float | None = None) -> dict:
    """Search the given lives. Each broadcast: {account_id, handle, key, start, events}.

    text: every word must appear (in the message, the gift name or the person's name).
    person: part of a name or @username; only that person's lines.
    Returns {"rows": newest first [{ts, pos, account_id, host, key, kind, user, text, diamonds}],
             "diamonds", "people", "lives", "by_kind": {kind: count}}."""
    words = [w for w in text.lower().split() if w]
    who = person.strip().lower().lstrip("@")
    rows: list[dict] = []
    for b in broadcasts:
        if until is not None and b["start"] > until:
            continue
        for it in replay.build_timeline(b["events"], b["start"]):
            if kinds and it["kind"] not in kinds:
                continue
            if it["ts"] < since or (until is not None and it["ts"] > until):
                continue
            if min_diamonds and it["diamonds"] < min_diamonds:
                continue
            u = it["user"]
            if who and who not in (u.get("handle") or "").lower() and who not in (u.get("nickname") or "").lower():
                continue
            if words:
                hay = _hay(it)
                if not all(w in hay for w in words):
                    continue
            rows.append({"ts": it["ts"], "pos": it["pos"], "account_id": b.get("account_id"), "host": b.get("handle") or "",
                         "key": b["key"], "kind": it["kind"], "user": u, "text": it["text"], "diamonds": it["diamonds"]})
    rows.sort(key=lambda r: r["ts"], reverse=True)
    by_kind: dict[str, int] = {}
    for r in rows:
        by_kind[r["kind"]] = by_kind.get(r["kind"], 0) + 1
    people = {r["user"].get("id") or r["user"].get("handle") for r in rows} - {"", None}
    return {"rows": rows, "diamonds": sum(r["diamonds"] for r in rows), "people": len(people),
            "lives": len({r["key"] for r in rows}), "by_kind": by_kind}


def what(row: dict) -> str:
    """The 'what happened' text of a result row."""
    k = row["kind"]
    if k == "comment":
        return row["text"]
    if k == "gift":
        return f"sent {row['text']}"
    if k == "follow":
        return "followed"
    if k == "guest":
        return "joined on screen"
    return row["text"]


def to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["When", "Host", "Type", "Username", "Name", "What", "Diamonds", "Minutes into live"])
    for r in rows:
        u = r["user"]
        w.writerow([time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(r["ts"])), r["host"], r["kind"],
                    u.get("handle", ""), u.get("nickname", ""), what(r), r["diamonds"] or "", f"{r['pos'] / 60:.1f}"])
    return buf.getvalue()
