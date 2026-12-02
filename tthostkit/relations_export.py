"""CSV export of cached follower / following lists (pure)."""
from __future__ import annotations

import csv
import io
import time
from .i18n import tr


def _day(ts) -> str:
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts)) if ts else ""


def relations_csv(rows: list[dict]) -> str:
    """rows are `relations` table rows. One line per person, current people first."""
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow([tr("status"), tr("name"), tr("username"), tr("profile"), tr("followers"), tr("verified"), tr("first seen"), tr("last seen"),
                tr("no longer listed since"), tr("user id")])
    for r in rows:
        handle = r.get("handle") or ""
        w.writerow([tr("no longer listed") if r.get("gone_ts") else tr("current"), r.get("nickname") or "",
                    "@" + handle if handle else "", f"https://www.tiktok.com/@{handle}" if handle else "",
                    "" if r.get("followers") is None else r["followers"], tr("yes") if r.get("verified") else "",
                    _day(r.get("first_seen")), _day(r.get("last_seen")), _day(r.get("gone_ts")), r.get("user_id") or ""])
    return out.getvalue()
