"""Pure decision logic (no I/O) - pacing, change detection, baselines. Unit tested."""
from __future__ import annotations

import random
import re
from typing import Any
from . import i18n
from .i18n import tr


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


def near_usual_start(starts, now: float, before: float = 1800.0, after: float = 3600.0,
                     days: float = 28.0, need: int = 2) -> bool:
    """Whether now is close to the time of day at which this account usually goes live: from `before` seconds
    ahead of it to `after` seconds past it. `starts` are the moments its past lives began. Only the last
    `days` days count, and at least `need` of them must have begun around this time of day, on different days."""
    seen: set[int] = set()
    for s in starts or ():
        try:
            s = float(s)
        except (TypeError, ValueError):
            continue
        if not 0 < now - s <= days * 86400:
            continue
        ahead = (s - now) % 86400          # how far ahead of now that live's time of day is, 0 to a day
        if ahead > 43200:
            ahead -= 86400                 # nearer behind than ahead
        if -after <= ahead <= before:
            seen.add(int(s // 86400))
    return len(seen) >= need


def live_check_interval(interval: float, near_usual: bool, floor: float = 30.0) -> float:
    """Seconds between live checks: half the set interval near the account's usual time (never under `floor`,
    and never longer than what was set)."""
    return min(interval, max(floor, interval / 2.0)) if near_usual else interval


def profile_changes(old: dict, new: Any, milestone: int) -> list[dict]:
    """Compare a stored account row with a fresh Profile. Returns event dicts.
    No events on the first fetch (old has no user_id yet) - that is the baseline."""
    if not old.get("user_id"):
        return []
    ev: list[dict] = []
    if new.nickname and old.get("nickname") and new.nickname != old["nickname"]:
        ev.append({"kind": "profile_nickname", "title": tr("{who} changed nickname", who=who(old.get('nickname'), new.handle)),
                   "body": f"{old['nickname']} → {new.nickname}", "data": {"old": old["nickname"], "new": new.nickname}})
    if (old.get("signature") or "") != (new.signature or "") and old.get("signature") is not None:
        ev.append({"kind": "profile_bio", "title": tr("{who} changed bio", who=who(old.get('nickname'), new.handle)),
                   "body": (new.signature or tr("(empty)"))[:200], "data": {"old": old.get("signature"), "new": new.signature}})
    if old.get("avatar_key") and new.avatar_key and new.avatar_key != old["avatar_key"]:
        ev.append({"kind": "profile_avatar", "title": tr("{who} changed profile picture", who=who(old.get('nickname'), new.handle)), "body": "",
                   "data": {"old": old["avatar_key"], "new": new.avatar_key}})
    if milestone and old.get("followers") is not None and new.followers is not None:
        a, b = old["followers"] // milestone, new.followers // milestone
        if b > a:
            ev.append({"kind": "followers_milestone", "title": tr("{who} passed {b} followers", who=who(new.nickname, new.handle), b=i18n.fmt_int(b * milestone)),
                       "body": f"{i18n.fmt_int(old['followers'])} → {i18n.fmt_int(new.followers)}", "data": {"followers": new.followers}})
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


_USERNAME = r"[A-Za-z0-9_.]{2,24}"
_HANDLE = re.compile(rf"^@?({_USERNAME})$")
_PROFILE_LINK = re.compile(rf"^(?:https?://)?(?:[a-z0-9-]+\.)?tiktok\.com/@({_USERNAME})(?:[/?#]\S*)?$", re.IGNORECASE)


def split_handles(text: str) -> tuple[list[str], list[str]]:
    """What was typed into "Add accounts", as (usernames, what is not a username). The pieces are separated
    by spaces, commas or new lines. A piece is a username when it can be a TikTok username (letters, digits,
    underscore and full stop, 2 to 24 characters, not ending in a full stop, with or without a leading @) or
    a link to a profile (tiktok.com/@name, with or without anything after the name). Everything else is
    handed back as typed, to be shown to the person rather than added as an account."""
    good: list[str] = []
    bad: list[str] = []
    for part in re.split(r"[\s,;、，،؛；]+", text or ""):
        if not part:
            continue
        m = _PROFILE_LINK.match(part) or _HANDLE.match(part)
        name = m.group(1).lower() if m else ""
        if name and not name.endswith("."):
            if name not in good:
                good.append(name)
        elif part not in bad:
            bad.append(part)
    return good, bad


def parse_handles(text: str) -> list[str]:
    """The usernames in a typed or pasted list (see split_handles for the rule and for what was left out)."""
    return split_handles(text)[0]


def not_usernames_text(rejected: list[str], limit: int = 6) -> str:
    """One line for the person about the pieces that were not added: "Not a username: one, two and 3 more"."""
    if not rejected:
        return ""
    shown = ", ".join((r if len(r) <= 40 else r[:39] + "…") for r in rejected[:limit])
    more = len(rejected) - limit
    if more > 0:
        return tr("Not a username: {words} and {n} more", words=shown, n=more)
    return tr("Not a username: {words}", words=shown)


def human_count(n: int | None) -> str:
    if n is None:
        return "–"
    for div, suf in ((1_000_000_000, "B"), (1_000_000, "M"), (1_000, "K")):
        if abs(n) >= div:
            v = n / div
            return f"{v:.1f}".rstrip("0").rstrip(".") + suf
    return str(n)


def human_ago(seconds: float) -> str:
    return i18n.fmt_ago(seconds)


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
        text = str(value or "")
        for mark in (";", chr(10), "、", "，", "،", "؛", "；"):   # the commas of Japanese, Chinese, Arabic and Urdu keyboards
            text = text.replace(mark, ",")
        parts = text.split(",")
    return [x.strip() for x in parts if x.strip()]


# -- pinned accounts: one order for every list and picker of accounts --------------------------------
PINS_KEY = "pinned_accounts"  # the key in the database's meta table: a JSON list of account ids, in pin order


def account_order(accounts, pinned) -> list:
    """A new list of the accounts with the pinned ones first, in the order they were pinned; the others
    keep the order they came in. `pinned` is a list of account ids (an id that matches no account is ignored)."""
    rank: dict[int, int] = {}
    for p in pinned or ():
        try:
            rank.setdefault(int(p), len(rank))
        except (TypeError, ValueError):
            continue
    last = len(rank)

    def place(a) -> int:
        try:
            return rank.get(int(a["id"]), last)
        except (KeyError, IndexError, TypeError, ValueError):
            return last

    return sorted(accounts, key=place)  # a stable sort: equal places keep their order


def pinned_ids(db) -> list[int]:
    """The ids of the pinned accounts, in pin order (empty when none is pinned or the list cannot be read)."""
    cached = getattr(db, "_pinned_ids", None)
    if cached is not None:
        return list(cached)
    import json
    out: list[int] = []
    try:
        row = db.one("SELECT value FROM meta WHERE key=?", (PINS_KEY,))
        for x in (json.loads(row["value"]) if row and row["value"] else []):
            if isinstance(x, int) and not isinstance(x, bool) and x not in out:
                out.append(x)
    except Exception:  # noqa: BLE001 - a list that cannot be read pins nothing
        return []
    try:
        db._pinned_ids = list(out)
    except Exception:  # noqa: BLE001
        pass
    return out


def is_pinned(db, account_id) -> bool:
    return account_id in pinned_ids(db)


def set_pinned(db, account_id: int, on: bool) -> list[int]:
    """Pin an account (it goes after the ones already pinned) or unpin it. Returns the new list."""
    import json
    ids = [i for i in pinned_ids(db) if i != account_id]
    if on:
        ids.append(int(account_id))
    db.x("INSERT OR REPLACE INTO meta(key, value) VALUES(?, ?)", (PINS_KEY, json.dumps(ids)))
    try:
        db._pinned_ids = list(ids)
    except Exception:  # noqa: BLE001
        pass
    return ids
