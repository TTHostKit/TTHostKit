"""Data access for the host and editor tools: turns stored sessions, chat logs, posts and the
follower cache into the plain structures that `hostkit` and `insights` analyse. No Qt here."""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Any, Callable

from . import i18n
from . import insights as ins
from . import summaries
from .i18n import N_, tr

ALL_LIVES = 400  # the most lives "all time" covers, the same on the PC and on the phone
MAX_EVENTS = 1_200_000  # chat lines, gifts and the rest held in memory at once, over every broadcast (a few hundred MB)
MAX_KEPT = 1200         # broadcasts whose analysis is kept; the events of the older ones are read again when asked for


class _Entry:
    """One broadcast as it is held: its analysis, its events (None once they were let go to stay within
    MAX_EVENTS) and `memo`, what the views have worked out from those events so far."""
    __slots__ = ("sig", "a", "ev", "n", "memo", "start", "tick")

    def __init__(self, sig: tuple, a: dict, ev: list[dict], start: float, tick: int):
        self.sig, self.a, self.ev, self.n, self.memo, self.start, self.tick = sig, a, ev, len(ev), {}, start, tick


class _Cache(dict):
    """Broadcast key -> _Entry. Used from the window's thread, the search worker and the phone's request
    threads, so everything that looks at it or changes it holds `lock`."""

    def __init__(self) -> None:
        super().__init__()
        self.lock = threading.RLock()
        self.loading: dict[str, threading.Lock] = {}
        self.events = 0   # how many events the entries hold now
        self.tick = 0     # goes up with every request; what was used longest ago goes first

    def clear(self) -> None:
        with self.lock:
            super().clear()
            self.events = 0

    def _trim(self) -> None:
        """Let events go until the total fits: those used longest ago first, and of those used in the same
        request (one view over hundreds of lives) the oldest lives first, so the newest stay ready."""
        if self.events > MAX_EVENTS:
            held = sorted((e.tick, e.start, k) for k, e in self.items() if e.ev is not None)
            for _tick, _start, k in held[:-1]:      # the last one stays whatever its size
                if self.events <= MAX_EVENTS:
                    break
                e = self[k]
                self.events -= e.n
                e.ev, e.memo = None, {}
        if len(self) > MAX_KEPT:
            for _tick, _start, k in sorted((e.tick, e.start, k) for k, e in self.items())[:len(self) - MAX_KEPT]:
                e = self.pop(k)
                if e.ev is not None:
                    self.events -= e.n


_CACHE = _Cache()
_SUMMARIES: Path | None = None  # where finished lives' summaries are kept (see keep_summaries); None: nowhere
WHOLE_LIST = 0.9  # a stored follower list this close to the account's follower count is taken as whole
LIST_CAP = 20000  # where reading a follower list stops unless the account says otherwise (relations.cap)
# marked here, translated where it is shown: tr(GAINS_NOTE)
GAINS_NOTE = N_("New followers cannot be named for an account this large: TikTok gives a different part of the "
                "follower list each time it is read.")


def _key(b: dict) -> str:
    """Where a broadcast is kept. A live in progress is held apart from the same live once it has ended, so
    two callers that disagree for a moment about whether it is over do not undo each other's reading."""
    return b["key"] + "|open" if b["open"] else b["key"]


def _sig(b: dict) -> tuple:
    """What a cached broadcast is checked against. Only a live in progress can change, so only then are its
    log files looked at; a finished one is found without touching the disk at all. (A log edited by hand
    after its live ended is therefore not noticed until the app is started again.)"""
    if not b["open"]:
        return (tuple(b["logs"]), b["end"], False)
    return tuple((p, os.path.getmtime(p) if os.path.exists(p) else 0) for p in b["logs"]) + (b["end"], True)


def keep_summaries(folder: str | Path | None, tidy: bool = False) -> None:
    """Keep a summary file per finished live in this folder (the app's Cache/summaries), so a live read once
    is not parsed from its chat log again after the app is started anew. None: keep none and use none.
    tidy: also remove, on a helper thread, the summaries no chat log stands behind any more."""
    global _SUMMARIES
    _SUMMARIES = Path(folder) if folder else None
    if tidy and _SUMMARIES is not None:
        threading.Thread(target=summaries.prune, args=(_SUMMARIES,), name="summaries-tidy", daemon=True).start()


def _read(b: dict, known: dict | None) -> tuple[dict, list[dict]]:
    """(analysis, events) of a broadcast from disk: from its summary when there is one that still matches
    its chat logs, else from the logs, leaving a summary behind for the next time. A live in progress is
    always read from its logs and never summarised: its log grows by the second.
    known: the analysis already held for this very state of the broadcast, when there is one."""
    folder = None if b["open"] else _SUMMARIES
    stamp = summaries.stamp(b["logs"]) if folder is not None else None
    got = summaries.read(folder, stamp) if folder is not None and stamp is not None else None
    a = known
    if got is not None:
        ev = got["events"]
        if a is None and got["a"] is not None and got["start"] == b["start"] and got["end"] == b["end"]:
            return got["a"], ev
    else:
        ev = ins.load_events(b["logs"], slim=True)
    fresh = a is None
    if fresh:
        a = ins.analyse(ev, b["start"], time.time() if b["open"] else b["end"])
    # written when there was none, and again when the one there held the analysis of other start and end times
    # (the live's rows were corrected since); not when its analysis could not be kept at all
    if folder is not None and stamp is not None and (got is None or (fresh and got["a"] is not None)):
        summaries.write(folder, stamp, ev, b["start"], b["end"], a)
    return a, ev


def _get(b: dict, events: bool = True, tick: int | None = None) -> tuple[dict, list[dict] | None, dict]:
    """(analysis, events, memo) of a broadcast, read from its logs when it is new, has changed, or
    (events=True) its events were let go. With events=False the events may be None."""
    key, sig, c = _key(b), _sig(b), _CACHE
    while True:
        with c.lock:
            if tick is None:
                c.tick += 1
                tick = c.tick
            e = c.get(key)
            if e is not None and e.sig == sig and (e.ev is not None or not events):
                e.tick = max(e.tick, tick)
                return e.a, e.ev, e.memo
            gate = c.loading.get(key)
            mine = gate is None
            if mine:
                gate = c.loading[key] = threading.Lock()
                gate.acquire()
        if not mine:      # another thread is reading this broadcast: wait for it, then look again
            with gate:
                pass
            continue
        try:
            a, ev = _read(b, e.a if e is not None and e.sig == sig else None)
            new = _Entry(sig, a, ev, b.get("start") or 0, tick)
            with c.lock:
                old = c.get(key)
                if old is not None and old.ev is not None:
                    c.events -= old.n
                c[key] = new
                c.events += new.n
                memo = new.memo        # taken before trimming: this caller keeps what it just read either way
                c._trim()
            return a, ev, memo
        finally:
            with c.lock:
                c.loading.pop(key, None)
            gate.release()


def load_broadcast(b: dict) -> tuple[dict, list[dict]]:
    """(analysis, events) for one broadcast from group_broadcasts, cached until its logs change.
    The events are without pictures' links (insights.load_events, slim) and are shared: read, never change."""
    a, ev, _memo = _get(b)
    return a, ev


def load_analysis(b: dict) -> dict:
    """The analysis alone: a broadcast whose events were let go is not read again for it."""
    return _get(b, events=False)[0]


def loaded(b: dict) -> dict:
    """{a, events, memo} of one broadcast from group_broadcasts: what `broadcasts` puts in each of its rows.
    memo is where views keep what they worked out from these events (see views._memo)."""
    a, ev, memo = _get(b)
    return {"a": a, "events": ev, "memo": memo}


def unread(bl: list[dict], need: str = "") -> int:
    """How many of these broadcasts (rows of `grouped`) would have to be read from disk to be shown, or
    (need) have not had that worked out from their events yet (a name views keep things under, see memo_of)."""
    n = 0
    with _CACHE.lock:
        for b in bl:
            e = _CACHE.get(_key(b))
            if e is None or e.ev is None or (need and need not in e.memo):
                n += 1
    return n


def read_ahead(bl: list[dict], prepare: Callable[[dict], Any] | None = None) -> None:
    """Read these broadcasts (rows of `grouped`) into the store as one request. For a helper thread: the
    page that wants them then finds them ready instead of holding up the window while they are read.
    prepare: called with each one's {a, events, memo}, to work out there what a view keeps per live."""
    c = _CACHE
    with c.lock:
        c.tick += 1
        tick = c.tick
        for b in bl:
            e = c.get(_key(b))
            if e is not None:
                e.tick = tick
    for b in sorted(bl, key=lambda b: b.get("start") or 0):
        try:
            a, ev, memo = _get(b, tick=tick)
            if prepare is not None:
                prepare({"a": a, "events": ev, "memo": memo})
        except Exception:  # noqa: BLE001 - the page reads it again itself and says what is wrong
            pass


def grouped(db, account_id: int | None = None) -> list[dict]:
    """Broadcasts newest first, for one account or all."""
    rows = db.sessions_for(account_id) if account_id else db.sessions(2000)
    return ins.group_broadcasts(rows, live=_live_now(db))


def _live_now(db) -> dict:
    """account id -> current room id, for the accounts that are live now."""
    try:
        return {r["id"]: r["room_id"] or "" for r in db.q("SELECT id, room_id FROM accounts WHERE is_live=1")}
    except Exception:  # noqa: BLE001 - without the flag, a chat log still being written says a live is running
        return {}


def capped(db, account_id: int, limit: int = ALL_LIVES) -> bool:
    """True when the account has more saved lives than `broadcasts` returns for this limit."""
    return len(grouped(db, account_id)) > limit


def cap_note(db, account_id: int, start: float, limit: int = ALL_LIVES) -> str:
    """A sentence for a view whose period reaches further back than the lives that were loaded, else ''."""
    bl = grouped(db, account_id)
    if len(bl) <= limit or start > bl[limit - 1]["start"]:
        return ""
    return tr("Showing the newest {limit} lives.", limit=i18n.fmt_int(limit))


def followers_gained(db, account_id: int, since: float) -> int | None:
    """Followers gained from `since` to now, from the profile history. The count at `since` is the last
    sample at or before it; without one, the first sample after it. None when there is nothing to compare
    (no sample since then, or a single one with nothing before it)."""
    hist = [r["followers"] for r in db.history(account_id, since) if r["followers"]]
    base = db.history_before(account_id, since)
    if hist and base is not None and base["followers"]:
        return hist[-1] - base["followers"]
    return hist[-1] - hist[0] if len(hist) >= 2 else None


def broadcasts(db, account_id: int, limit: int = ALL_LIVES, *,
               keep: Callable[[float, float], bool] | None = None) -> list[dict]:
    """Oldest first: [{start, end, title, key, open, events, a, memo, recordings, handle}] for hostkit.
    keep(start, end): of the newest `limit` lives, only those it says yes to are read (the same rows as
    filtering the whole list afterwards, without loading the chat of lives nobody asked about)."""
    picked = []
    for b in reversed(grouped(db, account_id)[:limit]):
        end = time.time() if b["open"] else b["end"]
        if keep is None or keep(b["start"], end):
            picked.append((b, end))
    c = _CACHE
    with c.lock:  # one request: what it uses is let go together, oldest lives first (see _Cache._trim)
        c.tick += 1
        tick = c.tick
        for b, _end in picked:
            e = c.get(_key(b))
            if e is not None:
                e.tick = tick
    out = []
    for b, end in picked:
        a, ev, memo = _get(b, tick=tick)
        out.append({"start": b["start"], "end": end, "title": b.get("title") or "",
                    "key": b["key"], "open": b["open"], "events": ev, "a": a, "memo": memo,
                    "recordings": b.get("recordings", []), "handle": b.get("handle") or ""})
    return out


def earlier_broadcasts(db, account_id: int, limit: int = ALL_LIVES) -> list[dict]:
    """`broadcasts` without the live in progress: the history a running live is compared with."""
    return [b for b in broadcasts(db, account_id, limit) if not b["open"]]


def follower_list_whole(db, account_id: int, cap: int | None = None) -> bool:
    """Whether the stored follower list covers (nearly) everyone who follows the account.
    Only then does 'first seen' mean 'started following': for a big account TikTok gives a different part of
    the list each read, so a long-time follower can turn up for the first time months later.
    cap: where reading the list stops (the account's relations.cap); the account's own override or the
    usual value when not given."""
    acc = db.account(account_id) or {}
    count = int(acc.get("followers") or 0)
    if cap is None:
        try:
            cap = int((acc.get("overrides") or {}).get("relations.cap") or LIST_CAP)
        except (TypeError, ValueError):
            cap = LIST_CAP
    if count <= 0:
        return True  # no count to hold the list against
    if count > cap:
        return False
    r = db.one("SELECT COUNT(*) n FROM relations WHERE account_id=? AND kind='followers' AND gone_ts IS NULL",
               (account_id,))
    return (r["n"] or 0) >= WHOLE_LIST * count


def follower_changes(db, account_id: int, cap: int | None = None) -> list[dict]:
    """Gains (first_seen) and losses (gone_ts) from the follower cache.
    People present at the very first read are not gains: that read only shows who was already there.
    No gains are given when the stored list is not whole (see follower_list_whole and GAINS_NOTE)."""
    rows = db.q("SELECT user_id, first_seen, gone_ts FROM relations WHERE account_id=? AND kind='followers'",
                (account_id,))
    firsts = [r["first_seen"] for r in rows if r["first_seen"]]
    baseline = min(firsts) + 600 if firsts else 0  # first full read (pages arrive over a few minutes)
    whole = follower_list_whole(db, account_id, cap)
    out: list[dict] = []
    for r in rows:
        if whole and r["first_seen"] and r["first_seen"] > baseline:
            out.append({"ts": r["first_seen"], "kind": "gain", "id": r["user_id"]})
        if r["gone_ts"]:
            out.append({"ts": r["gone_ts"], "kind": "loss", "id": r["user_id"]})
    return out


def anchors(db, account_id: int, bl: list[dict]) -> list[dict]:
    """Lives (at their end) and posts (at publication) that a follower change can be attributed to."""
    out: list[dict[str, Any]] = [{"kind": "live", "key": b["key"], "ts": b["end"],
                                  "title": b["title"] or tr("Live {when}", when=i18n.strftime("%d %b %H:%M", b["start"]))}  # i18n: a live with no title, named by when it began: Live 05 Mar 19:00
                                 for b in bl]
    for p in db.q("SELECT id, title, created_ts, kind FROM posts WHERE account_id=? AND created_ts IS NOT NULL "
                  "AND COALESCE(kind,'')!='story'", (account_id,)):
        out.append({"kind": "post", "key": p["id"], "ts": p["created_ts"], "title": (p["title"] or tr("Post"))[:80]})  # i18n: a post with no caption
    return out


def memo_of(b: dict, name: str, make: Callable[[], Any]) -> Any:
    """Something worked out from one broadcast's events, kept with the cached broadcast so the next view
    does not work it out again. b: a row of `broadcasts` (or any dict with events; without a memo it is
    simply worked out). What is kept is shared: read, never change."""
    memo = b.get("memo")
    if memo is None:
        return make()
    v = memo.get(name)
    if v is None:
        v = memo[name] = make()
    return v


_SUPPORTERS: list[tuple[list, list[dict]]] = []  # the last few answers of `supporters`: (the lives' parts, rows)


def supporters(bl: list[dict]) -> list[dict]:
    """insights.supporters over these broadcasts, each broadcast's share of it worked out once, and the whole
    answer kept for as long as it is asked about the very same lives again (the phone's People page asks
    every time it is opened). The rows are the caller's own: changing them changes nothing kept here."""
    parts = [memo_of(b, "supporters", lambda b=b: ins.supporter_part(b.get("events") or [])) for b in bl]
    with _CACHE.lock:
        hit = next((rows for held, rows in _SUPPORTERS if len(held) == len(parts) and all(x is y for x, y in zip(held, parts))), None)
    if hit is None:
        hit = ins.supporters_from(parts)
        with _CACHE.lock:
            _SUPPORTERS.insert(0, (parts, hit))
            del _SUPPORTERS[3:]
    return [dict(r) for r in hit]


def known_supporters(bl: list[dict]) -> dict:
    """user id -> {diamonds, lives, nickname} from earlier broadcasts, for the live co-pilot."""
    known: dict[str, dict] = {}
    for row in supporters(bl):
        uid = str(row.get("id") or row.get("handle") or "")
        if uid:
            known[uid] = {"diamonds": row.get("diamonds", 0), "lives": row.get("lives", 0),
                          "nickname": row.get("nickname") or row.get("handle") or ""}
    return known
