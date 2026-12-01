"""Pure decision logic (no I/O) - pacing, change detection, baselines. Unit tested."""
from __future__ import annotations

import random
from typing import Any


def who(nickname: str | None, handle: str, limit: int = 28) -> str:
    """'Nickname (@handle)' everywhere a person is named; '@handle' when there is no nickname."""
    nick = " ".join((nickname or "").split())
    if len(nick) > limit:
        nick = nick[: limit - 1] + "…"
    if not nick or nick.lower() == (handle or "").lower():
        return f"@{handle}"
    return f"{nick} (@{handle})"


def next_delay(interval: float, jitter_pct: float, fails: int, backoff_base: float, backoff_max: float,
               rng: random.Random | None = None) -> float:
    """Seconds until the next check. Healthy: interval +/- jitter.
    After failures: exponential backoff from backoff_base, capped, never below interval."""
    rng = rng or random
    if fails > 0:
        d = min(backoff_max, backoff_base * (2 ** (fails - 1)))
        d = max(d, min(interval, backoff_max))
    else:
        d = interval
    j = d * (jitter_pct / 100.0)
    return max(5.0, d + rng.uniform(-j, j))


def profile_changes(old: dict, new: Any, milestone: int) -> list[dict]:
    """Compare a stored account row with a fresh Profile. Returns event dicts.
    No events on the first fetch (old has no user_id yet) - that is the baseline."""
    if not old.get("user_id"):
        return []
    ev: list[dict] = []
    if new.nickname and old.get("nickname") and new.nickname != old["nickname"]:
        ev.append({"kind": "profile_nickname", "title": f"{who(old.get('nickname'), new.handle)} changed nickname",
                   "body": f"{old['nickname']} → {new.nickname}", "data": {"old": old["nickname"], "new": new.nickname}})
    if (old.get("signature") or "") != (new.signature or "") and old.get("signature") is not None:
        ev.append({"kind": "profile_bio", "title": f"{who(old.get('nickname'), new.handle)} changed bio",
                   "body": (new.signature or "(empty)")[:200], "data": {"old": old.get("signature"), "new": new.signature}})
    if old.get("avatar_key") and new.avatar_key and new.avatar_key != old["avatar_key"]:
        ev.append({"kind": "profile_avatar", "title": f"{who(old.get('nickname'), new.handle)} changed profile picture", "body": "",
                   "data": {"old": old["avatar_key"], "new": new.avatar_key}})
    if milestone and old.get("followers") is not None and new.followers is not None:
        a, b = old["followers"] // milestone, new.followers // milestone
        if b > a:
            ev.append({"kind": "followers_milestone", "title": f"{who(new.nickname, new.handle)} passed {b * milestone:,} followers",
                       "body": f"{old['followers']:,} → {new.followers:,}", "data": {"followers": new.followers}})
    return ev


def new_posts(known: set[str], listed: list[dict], baselined: bool) -> tuple[list[dict], bool]:
    """Split a listing into (posts to record, is_baseline).
    First run records everything silently as baseline."""
    fresh = [p for p in listed if p["id"] not in known]
    return fresh, not baselined


def split_new(fresh: list[dict], newest_known_ts: float | None) -> tuple[list[dict], list[dict]]:
    """Split posts whose id was not known into (really new, older ones that slid into the listing).
    When a post near the top of a profile is deleted, an old post moves up into the listing; it is
    not new. A post counts as new when its date is missing, or is not older than the newest post
    already known (nothing known yet: everything counts as new)."""
    if not newest_known_ts:
        return list(fresh), []
    new, old = [], []
    for p in fresh:
        ts = p.get("created_ts")
        (new if not ts or ts >= newest_known_ts else old).append(p)
    return new, old


def parse_handles(text: str) -> list[str]:
    out = []
    for part in (text or "").replace("\n", ",").replace(" ", ",").split(","):
        h = part.strip().lstrip("@").lower()
        if "tiktok.com/" in h:
            h = h.split("tiktok.com/", 1)[1].lstrip("@").split("/")[0].split("?")[0]
        if h and h not in out:
            out.append(h)
    return out


def human_count(n: int | None) -> str:
    if n is None:
        return "–"
    for div, suf in ((1_000_000_000, "B"), (1_000_000, "M"), (1_000, "K")):
        if abs(n) >= div:
            v = n / div
            return f"{v:.1f}".rstrip("0").rstrip(".") + suf
    return str(n)


def human_ago(seconds: float) -> str:
    s = int(max(0, seconds))
    if s < 45:
        return "just now"
    if s < 3600:
        return f"{max(1, s // 60)} min ago"
    if s < 86400:
        return f"{s // 3600} h ago"
    d = s // 86400
    return f"{d} day{'s' if d != 1 else ''} ago"


def human_duration(seconds: float) -> str:
    s = int(max(0, seconds))
    h, r = divmod(s, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


NETWORK_ERROR_NAMES = ("ConnectTimeout", "ConnectError", "ConnectionError", "ReadTimeout", "TimeoutError",
                       "ProxyError", "NetworkError", "ConnectionResetError", "gaierror", "DNSError")


def is_network_error(e: BaseException) -> bool:
    """True for 'cannot reach the server' errors (as opposed to TikTok answering with a problem)."""
    seen = set()
    while e is not None and id(e) not in seen:
        seen.add(id(e))
        if type(e).__name__ in NETWORK_ERROR_NAMES or isinstance(e, (TimeoutError, ConnectionError)):
            return True
        text = str(e).lower()
        if any(k in text for k in ("failed to connect", "could not connect", "timed out", "name or service not known",
                                   "getaddrinfo failed", "connection refused")):
            return True
        e = e.__cause__ or e.__context__
    return False


def items(value) -> list[str]:
    """A list setting as its items: 'a, b; c' (or a real list) -> ['a', 'b', 'c'], blanks dropped."""
    if isinstance(value, (list, tuple, set)):
        parts = [str(x) for x in value]
    else:
        parts = str(value or "").replace(";", ",").replace(chr(10), ",").split(",")
    return [x.strip() for x in parts if x.strip()]
