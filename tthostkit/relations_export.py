"""CSV export of cached follower / following lists (pure)."""
from __future__ import annotations

import csv
import io
import time


def _day(ts) -> str:
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts)) if ts else ""


def relations_csv(rows: list[dict]) -> str:
    """rows are `relations` table rows. One line per person, current people first."""
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["status", "name", "username", "profile", "followers", "verified", "first seen", "last seen",
                "no longer listed since", "user id"])
    for r in rows:
        handle = r.get("handle") or ""
        w.writerow(["no longer listed" if r.get("gone_ts") else "current", r.get("nickname") or "",
                    "@" + handle if handle else "", f"https://www.tiktok.com/@{handle}" if handle else "",
                    "" if r.get("followers") is None else r["followers"], "yes" if r.get("verified") else "",
                    _day(r.get("first_seen")), _day(r.get("last_seen")), _day(r.get("gone_ts")), r.get("user_id") or ""])
    return out.getvalue()
