"""Recording status: is recording armed, which lives were missed and why, which recordings are kept
for ever, and the link that plays one recording on a paired phone. No Qt here.

For someone who records the lives of friends and family, a live that was not recorded, or a recording
that was removed, is the worst thing the app can do. So this module answers four questions plainly:

- health(): will a live be recorded by itself right now, and if not, what is in the way?
- missed(): which lives were not recorded, were recorded only in part, or may not have been seen at all?
- is_kept() / set_kept() / kept(): which recordings must never be removed by a clean-up?
- phone_link(): the address at which a paired phone plays or saves one recording or clip.

The engine tells this module what happens (the on_... functions, one line each in engine.py). None of
them may ever disturb monitoring: each catches everything and writes the fault to the log."""
from __future__ import annotations

import base64
import collections
import logging
import os
import shutil
import threading
import time
from pathlib import Path
from typing import Any, Iterable

from . import paths
from . import i18n
from .i18n import tr, N_

log = logging.getLogger("tthostkit.recstatus")

GB = 1024 ** 3

# A stretch without a single successful live check has to be this long before it is noted as "a live may have
# been missed". Lives shorter than twenty minutes are rare, so a shorter stretch can only have clipped the start
# or the end of a live (which is noted as "recorded in part" when it happens), not hidden a whole one; and a
# restart of the app or of the PC, an update or a short loss of Wi-Fi stays well under it.
UNSEEN_GAP = 20 * 60.0
BEAT = 60.0                # the app notes "still running" this often (meta: recstatus_alive)
ASLEEP = 3 * BEAT          # a pause between two notes this long means the PC slept (or the app was frozen)
ALIVE_KEY = "recstatus_alive"
LATE = 120.0               # a recording that began this long after the live did has lost its beginning
GAP = 60.0                 # this much lost between the parts of one recording is worth telling
SHORT_LIVE = 60.0          # a "live" shorter than this was a blip, not something that could have been recorded
KEEP_ROWS_DAYS = 180       # missed lives older than this are forgotten

KINDS = {"not_recorded": N_("Not recorded"), "partial": N_("Recorded in part"), "unseen": N_("May have been missed")}
EARLIER = "Earlier: "      # how the reasons of a merged note are kept in the database: a key, put into words by missed()


# ---------------------------------------------------------------------------------------------------
# Kept for ever
# ---------------------------------------------------------------------------------------------------
def data_root(db) -> str:
    """The data folder this database lives in."""
    return os.path.dirname(os.path.abspath(str(db.path)))


def _stored(db, path: str | os.PathLike) -> str:
    """How a path is written in kept_files: relative to the data folder when it is inside it (so the mark
    survives the data folder being moved), else in full. Always with forward slashes."""
    p = os.path.abspath(str(path))
    try:
        rel = os.path.relpath(p, data_root(db))
    except ValueError:  # another drive
        rel = ""
    if rel and rel != "." and not rel.startswith("..") and not os.path.isabs(rel):
        return rel.replace("\\", "/")
    return p.replace("\\", "/")


def _absolute(db, stored: str) -> str:
    s = str(stored or "")
    looks_full = s.startswith("/") or (len(s) > 1 and s[1] == ":") or os.path.isabs(s)
    return os.path.normpath(s if looks_full else os.path.join(data_root(db), s))


def norm(path: str | os.PathLike) -> str:
    """A path as two spellings of the same file compare equal (case and slashes, as this system treats them)."""
    return os.path.normcase(os.path.normpath(os.path.abspath(str(path))))


class KeptSet(set):
    """Full paths of the kept files. `in` does not care about upper and lower case or which way the
    slashes lean, so `str(path) in kept(db)` is right however the path was written."""

    def __init__(self, items: Iterable[str] = ()):
        super().__init__(items)
        self._norm = {norm(p) for p in self}

    def __contains__(self, item) -> bool:
        try:
            return norm(item) in self._norm
        except (TypeError, ValueError):
            return False


def kept_strict(db) -> KeptSet:
    """The kept files. Raises when the list cannot be read: a clean-up must then remove nothing."""
    return KeptSet(_absolute(db, r["path"]) for r in db.q("SELECT path FROM kept_files"))


def kept(db) -> KeptSet:
    """Full paths of every file marked "Keep for ever" (empty when the list cannot be read)."""
    try:
        return kept_strict(db)
    except Exception:  # noqa: BLE001 - a list for the screen; the clean-up uses kept_strict
        log.exception("reading the list of kept files")
        return KeptSet()


def is_kept(db, path: str | os.PathLike) -> bool:
    """True when this file is marked "Keep for ever"."""
    try:
        return db.one("SELECT 1 FROM kept_files WHERE path=? COLLATE NOCASE", (_stored(db, path),)) is not None
    except Exception:  # noqa: BLE001
        log.exception("looking up a kept file")
        return False


def set_kept(db, path: str | os.PathLike, on: bool) -> None:
    """Mark a file "Keep for ever", or take the mark away."""
    stored = _stored(db, path)

    def work(c) -> None:
        c.execute("DELETE FROM kept_files WHERE path=? COLLATE NOCASE", (stored,))
        if on:
            c.execute("INSERT INTO kept_files(path, ts) VALUES(?, ?)", (stored, time.time()))
    db.write(work)


def kept_under(db, folders: Iterable[str | os.PathLike]) -> list[str]:
    """The kept files that are inside any of these folders (and still exist)."""
    roots = [norm(f) + os.sep for f in folders]
    return sorted(p for p in kept(db) if any(norm(p).startswith(r) for r in roots) and os.path.isfile(p))


class Protected:
    """What a clean-up must leave alone because of "Keep for ever": the kept files themselves, the chat
    logs of the lives they were recorded from, and any preview picture made from them."""

    def __init__(self, files: Iterable[str] = (), stems: Iterable[str] = ()):
        self.files = {norm(f) for f in files}
        self.stems = {s.lower() for s in stems if len(s) >= 8}

    def covers(self, path: str | os.PathLike, cache: bool = False) -> bool:
        if norm(path) in self.files:
            return True
        if cache and self.stems:
            name = os.path.basename(str(path)).lower()
            return any(name.startswith(s) for s in self.stems)
        return False

    def __len__(self) -> int:
        return len(self.files)


def protected(dp, db) -> Protected:
    """Everything "Keep for ever" protects. Raises when it cannot be worked out, so that the clean-up that
    asked removes nothing rather than guess."""
    from . import replay
    files = list(kept_strict(db))
    if not files:
        return Protected()
    out, stems = list(files), []
    accounts = [(r["id"], paths._folder_key(r["handle"])) for r in db.q("SELECT id, handle FROM accounts")]
    for f in files:
        p = Path(f)
        stems.append(p.stem)
        # the live it was linked to when it was saved
        for r in db.q("SELECT chatlog_path FROM live_sessions WHERE recording_path=? COLLATE NOCASE AND chatlog_path IS NOT NULL", (f,)):
            out.append(r["chatlog_path"])
        # and any live of that account that was on while this file was being recorded (a live recorded in
        # several parts is linked to its last part only)
        start = replay.recording_start(p)
        if start is None:
            continue
        end = start
        try:
            mt = p.stat().st_mtime
            if start < mt < start + 48 * 3600:
                end = mt
        except OSError:
            pass
        folder = p.parent.name.lower()
        for aid, key in accounts:
            if key != folder:
                continue
            for r in db.q("SELECT chatlog_path FROM live_sessions WHERE account_id=? AND chatlog_path IS NOT NULL "
                          "AND started_ts<=? AND COALESCE(ended_ts, started_ts)>=?", (aid, end + 120, start - 120)):
                out.append(r["chatlog_path"])
    return Protected([o for o in out if o], stems)


# ---------------------------------------------------------------------------------------------------
# Missed lives
# ---------------------------------------------------------------------------------------------------
def add_missed(db, account_id: int | None, handle: str, kind: str, reason: str, detail: str = "",
               ts: float | None = None, merge: bool = False) -> int:
    """Note a missed live. merge: an unread note of the same kind for the same account is brought up to
    date instead of a second one being added (so a PC that is switched off every night leaves one line per
    account, not one per night). Returns the row's id."""
    ts = ts or time.time()

    def work(c) -> int:
        c.execute("DELETE FROM missed_lives WHERE ts<?", (ts - KEEP_ROWS_DAYS * 86400,))
        if merge:
            old = c.execute("SELECT id, reason, detail FROM missed_lives WHERE account_id IS ? AND kind=? AND seen=0 "
                            "ORDER BY ts DESC LIMIT 1", (account_id, kind)).fetchone()
            if old is not None:
                earlier = [old["reason"]] + [x for x in str(old["detail"] or "").removeprefix(EARLIER).split("; ") if x]
                c.execute("UPDATE missed_lives SET ts=?, reason=?, detail=?, handle=? WHERE id=?",
                          (ts, reason, EARLIER + "; ".join(earlier[:3]), handle, old["id"]))
                return int(old["id"])
        return int(c.execute("INSERT INTO missed_lives(account_id, handle, ts, kind, reason, detail) VALUES(?,?,?,?,?,?)",
                             (account_id, handle, ts, kind, reason, detail)).lastrowid)
    return db.write(work)


def missed(db, limit: int = 50, unread_only: bool = False) -> list[dict]:
    """The lives that were missed, newest first: [{id, account_id, handle, ts, kind, reason, detail, seen}].
    kind: "not_recorded" (seen but not recorded), "partial" (recorded only in part) or "unseen" (nothing
    could be seen for a stretch, so a live may have been missed). reason is one plain sentence."""
    try:
        rows = db.q("SELECT id, account_id, handle, ts, kind, reason, detail, seen FROM missed_lives"
                    + (" WHERE seen=0" if unread_only else "") + " ORDER BY ts DESC, id DESC LIMIT ?", (max(0, int(limit)),))
        def detail(text: str) -> str:
            return tr("Earlier: {reasons}", reasons=text[len(EARLIER):]) if text.startswith(EARLIER) else text
        return [{**dict(r), "seen": bool(r["seen"]), "detail": detail(r["detail"] or ""), "reason": r["reason"] or ""} for r in rows]
    except Exception:  # noqa: BLE001 - a list for the screen
        log.exception("reading the missed lives")
        return []


def unread(db) -> int:
    """How many missed lives have not been marked as read."""
    try:
        return int(db.one("SELECT COUNT(*) n FROM missed_lives WHERE seen=0")["n"] or 0)
    except Exception:  # noqa: BLE001
        return 0


def mark_seen(db, ids: Iterable[int] | None = None) -> None:
    """Mark these missed lives as read (None: all of them). Nothing is deleted."""
    if ids is None:
        db.x("UPDATE missed_lives SET seen=1 WHERE seen=0")
        return
    ids = [int(i) for i in ids]
    for i in range(0, len(ids), 400):
        part = ids[i:i + 400]
        db.x(f"UPDATE missed_lives SET seen=1 WHERE id IN ({','.join('?' * len(part))})", tuple(part))


# ---------------------------------------------------------------------------------------------------
# Words
# ---------------------------------------------------------------------------------------------------
def clock(ts: float, other: float | None = None) -> str:
    """A time of day, with the date when the two ends of a span are not on the same day."""
    a = time.localtime(ts)
    if other is not None and time.localtime(other)[:3] != a[:3]:
        return i18n.strftime("%d %b %H:%M", a).lstrip("0")
    return time.strftime("%H:%M", a)


def span(a: float, b: float) -> str:
    return tr("from {start} to {end}", start=clock(a, b), end=clock(b, a))


def length(seconds: float) -> str:
    """A length of time in words: "45 s", "12 min", "2 h 5 min"."""
    s = int(max(0, seconds))
    if s < 90:
        return tr("{s} s", s=s)
    m = round(s / 60)
    if m < 60:
        return tr("{m} min", m=m)
    h, m = divmod(m, 60)
    return tr("{h} h {m} min", h=h, m=m) if m else tr("{h} h", h=h)


def size(n: float | None) -> str:
    if n is None:
        return tr("unknown")
    n = float(max(0, n))
    for unit, text in (("B", N_("{n} B")), ("KB", N_("{n} KB")), ("MB", N_("{n} MB")), ("GB", N_("{n} GB")), ("TB", N_("{n} TB"))):
        if n < 1024 or unit == "TB":
            return tr(text, n=i18n.fmt_num(n, 0 if unit in ("B", "KB", "MB") else 1))
        n /= 1024
    return tr("{n} TB", n=i18n.fmt_num(n, 1))


# ---------------------------------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------------------------------
class _Probe:
    """An answer that may be slow to get (a disk that has gone to sleep, a network drive that is not there),
    fetched on a thread of its own and reused for a few seconds. The caller never waits longer than
    `wait` seconds, and then only the first time; after that it gets the last answer at once."""

    def __init__(self, fn, ttl: float):
        self.fn, self.ttl = fn, ttl
        self._lock = threading.Lock()
        self._got: dict[Any, tuple[float, Any]] = {}
        self._busy: dict[Any, threading.Event] = {}

    def get(self, key, wait: float = 0.5):
        now = time.monotonic()
        with self._lock:
            hit = self._got.get(key)
            ev = self._busy.get(key)
            if (hit is None or now - hit[0] > self.ttl) and ev is None:
                ev = self._busy[key] = threading.Event()
                threading.Thread(target=self._run, args=(key, ev), name="recstatus-probe", daemon=True).start()
        if hit is None and ev is not None:
            ev.wait(wait)
            with self._lock:
                hit = self._got.get(key)
        return hit[1] if hit else None

    def _run(self, key, ev: threading.Event) -> None:
        try:
            val = self.fn(key)
        except Exception:  # noqa: BLE001 - "unknown" is an answer too
            val = None
        with self._lock:
            self._got[key] = (time.monotonic(), val)
            self._busy.pop(key, None)
        ev.set()

    def clear(self) -> None:
        with self._lock:
            self._got.clear()


def _disk(folder: str) -> dict | None:
    """Free and total bytes of the drive a folder is on, looked up on the nearest folder that exists."""
    p = Path(folder)
    exists = p.is_dir()
    probe = p
    while not probe.exists() and probe.parent != probe:
        probe = probe.parent
    if not probe.exists():
        return {"free": None, "total": None, "exists": False}
    du = shutil.disk_usage(probe)
    return {"free": int(du.free), "total": int(du.total), "exists": exists}


def _ffmpeg(configured: str) -> bool:
    p = paths.find_ffmpeg(configured or "")
    return bool(p) and Path(p).exists()


_disk_probe = _Probe(_disk, 5.0)
_ffmpeg_probe = _Probe(_ffmpeg, 30.0)


def health(engine, settings, dp) -> dict:
    """Whether lives will be recorded by themselves right now, and what is in the way. Cheap (the disk and
    ffmpeg are looked at on another thread and the answer reused), never blocks, never raises.

    Keys: armed (bool: recording starts by itself for at least one account), accounts ([{account_id,
    handle, nickname, will_record, why_not}]), disk_free and disk_total (bytes on the recordings drive, None
    when unknown), disk_low (bool), disk_full (bool: below the point where recording stops), ffmpeg_ok
    (bool), limited_until (timestamp TikTok asked for a rest until, 0 when not), paused, offline,
    recording_now ([{handle, since, path, bytes}]), folder (the recordings folder), problems ([str]: most
    serious first, each saying what to do), fixes (one per problem: {"action", "arg", "label"} or None),
    notes ([str]: worth knowing, nothing to do), unread_missed (int)."""
    out: dict[str, Any] = {"armed": False, "accounts": [], "disk_free": None, "disk_total": None, "disk_low": False,
                           "disk_full": False, "ffmpeg_ok": True, "limited_until": 0.0, "paused": False, "offline": False,
                           "recording_now": [], "folder": "", "problems": [], "fixes": [], "notes": [], "unread_missed": 0}
    try:
        _health(engine, settings, dp, out)
    except Exception:  # noqa: BLE001 - the screen that asks must still be drawn
        log.exception("working out the recording status")
    return out


def _health(engine, settings, dp, out: dict) -> None:
    now = time.time()
    db = getattr(engine, "db", None)
    problems: list[tuple[int, str, dict | None]] = []   # (how serious: lower first, sentence, fix)

    folder = str(dp.recordings)
    out["folder"] = folder
    disk = _disk_probe.get(folder) or {}
    free, exists = disk.get("free"), disk.get("exists", True)
    out["disk_free"], out["disk_total"] = free, disk.get("total")
    stop_at = float(settings.get("live.min_free_gb") or 0) * GB
    warn_at = max(float(settings.get("live.disk_warn_gb") or 0) * GB, stop_at)
    out["disk_full"] = free is not None and free < stop_at
    out["disk_low"] = free is not None and free < warn_at

    ffmpeg_ok = _ffmpeg_probe.get(str(settings.get("live.ffmpeg_path") or ""))
    out["ffmpeg_ok"] = ffmpeg_ok is not False        # not known yet is not "missing"

    paused, offline = bool(getattr(engine, "paused", False)), bool(getattr(engine, "offline", False))
    out["paused"], out["offline"] = paused, offline
    limit = float(getattr(engine, "limit_until", 0) or 0)
    out["limited_until"] = limit if limit > now else 0.0

    for h, r in list((getattr(engine, "recorders", None) or {}).items()):
        out["recording_now"].append({"handle": h, "since": float(getattr(r, "started", 0) or 0),
                                     "path": str(getattr(r, "ts_path", "") or ""), "bytes": int(getattr(r, "size", 0) or 0)})

    accounts = db.accounts() if db is not None else []
    wanting = 0
    failing: list[dict] = []
    alert_after = int(settings.get("monitor.error_alert_after") or 3)
    for a in accounts:
        wants = bool(settings.get("live.auto_record", a.get("overrides")))
        why = ""
        if not a.get("enabled"):
            why = tr("Watching is switched off for this account")
        elif not wants:
            why = tr("Recording is off for this account")
        elif ffmpeg_ok is False:
            why = tr("ffmpeg was not found")
        elif not exists:
            why = tr("The Recordings folder cannot be reached")
        elif out["disk_full"]:
            why = tr("The disk is almost full")
        elif paused:
            why = tr("Checking is paused")
        if a.get("enabled") and wants:
            wanting += 1
            if int(a.get("fail_count") or 0) >= alert_after and not offline:
                failing.append(a)
        out["accounts"].append({"account_id": a["id"], "handle": a["handle"], "nickname": a.get("nickname") or "",
                                "will_record": not why, "why_not": why})
    out["armed"] = any(a["will_record"] for a in out["accounts"])
    records = wanting > 0 or bool(out["recording_now"])   # someone who never records is not told about recording

    if ffmpeg_ok is False and records:
        problems.append((0, tr("ffmpeg, the tool that records, was not found, so nothing can be recorded. Install ffmpeg, or choose "
                            "its file in Settings."), {"action": "setting", "arg": "live.ffmpeg_path", "label": tr("Open the setting")}))
    if not exists and records:
        problems.append((1, tr("The Recordings folder cannot be reached ({folder}). Connect its drive, or choose another folder in Settings.", folder=folder),
                         {"action": "setting", "arg": "storage.recordings", "label": tr("Open the setting")}))
    elif out["disk_full"] and records:
        problems.append((2, tr("Only {size} is free on the recordings drive, so recording has stopped. Free some space, or choose another Recordings folder.", size=size(free)), {"action": "folder", "arg": folder, "label": tr("Open the folder")}))
    if paused and records:
        problems.append((3, tr("Checking is paused, so no live is seen or recorded. Resume it to record again."),
                         {"action": "resume", "arg": "", "label": tr("Resume")}))
    if offline and records:
        problems.append((4, tr("TikTok cannot be reached, so lives are not seen. Check the internet connection or the VPN; the app "
                            "tries again by itself."), None))
    if out["limited_until"] and records:
        # Only the profile checks rest (engine_checks: kind "profile"); the live check uses TikTokLive's own route
        # and keeps running, so a live is still seen and recorded. The message says so.
        problems.append((5, tr("TikTok is limiting profile checks until {clock}, so followers, likes and bio changes update after that. Live checks and recording carry on. Nothing to do: the paused checks start again by themselves.", clock=clock(limit)), None))
    if out["disk_low"] and not out["disk_full"] and exists and records:
        problems.append((6, tr("{free} is free on the recordings drive. Recording stops below {stop_at}. Free some space, or choose another Recordings folder.", free=size(free), stop_at=size(stop_at)), {"action": "folder", "arg": folder, "label": tr("Open the folder")}))
    for a in failing[:3]:
        problems.append((7, tr("@{handle} cannot be checked at the moment, so its lives are not seen. Open the account to see why.", handle=a['handle']),
                         {"action": "account", "arg": str(a["id"]), "label": tr("Open the account")}))
    problems.sort(key=lambda p: p[0])
    out["problems"] = [p[1] for p in problems]
    out["fixes"] = [p[2] for p in problems]

    if records and settings.get("storage.auto_clean"):
        days, cap = int(settings.get("storage.keep_recordings_days") or 0), float(settings.get("storage.max_recordings_gb") or 0)
        if days and cap:
            out["notes"].append(tr("Automatic clean-up removes recordings older than {days} days, and the oldest when they take more than {cap} GB. Recordings marked Keep for ever are never removed.", days=days, cap=f"{cap:g}"))
        elif days:
            out["notes"].append(tr("Automatic clean-up removes recordings older than {days} days. Recordings marked Keep for ever are never removed.", days=days))
        elif cap:
            out["notes"].append(tr("Automatic clean-up removes the oldest recordings when they take more than {cap} GB. Recordings marked Keep for ever are never removed.", cap=f"{cap:g}"))
    if db is not None:
        out["unread_missed"] = unread(db)


# ---------------------------------------------------------------------------------------------------
# What the engine tells this module
# ---------------------------------------------------------------------------------------------------
class _Live:
    """What happened to the recording of one live, as far as this run of the app saw it."""

    def __init__(self, seen_at: float, at_start: bool = False):
        self.seen_at = seen_at
        self.at_start = at_start          # the live was already on at this account's first check after the app started
        self.parts: list[list] = []       # [start, end or None, why it stopped, a file came out of it]
        self.fails: list[str] = []        # what the recording said when it could not start
        self.broke = 0                    # times ffmpeg ended by itself and left a file
        self.empty = 0                    # times a recording ended with nothing usable
        self.manual = False               # the user stopped the recording
        self.auto = False                 # recording was meant to start by itself when the live was first seen
        self.no_ffmpeg = False            # a recording could not start because ffmpeg was not there


class _Tracker:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.lives: dict[str, _Live] = {}
        self.last_ok: dict[int, float] = {}                 # account -> its last live check that worked, this run
        self.causes: collections.deque = collections.deque(maxlen=3000)   # (when, why checks could not run)
        self.sleeps: collections.deque = collections.deque(maxlen=50)     # (from, to) the PC was asleep
        self.last_beat = 0.0
        self.stop = threading.Event()
        self.thread: threading.Thread | None = None


def _tracker(engine) -> _Tracker:
    t = getattr(engine, "_recstatus", None)
    if t is None:
        t = _Tracker()
        try:
            engine._recstatus = t
        except Exception:  # noqa: BLE001
            pass
    return t


def _safe(fn):
    """An engine hook must never disturb monitoring: whatever goes wrong is logged, nothing is raised."""
    def run(*a, **k):
        try:
            return fn(*a, **k)
        except Exception:  # noqa: BLE001
            log.exception("recording status: %s", fn.__name__)
            return None
    run.__name__, run.__doc__ = fn.__name__, fn.__doc__
    return run


def _wants(engine, acc: dict | None) -> bool:
    return bool(acc) and bool(acc.get("enabled", 1)) and bool(engine.settings.get("live.auto_record", acc.get("overrides")))


def _meta_float(db, key: str) -> float:
    try:
        row = db.one("SELECT value FROM meta WHERE key=?", (key,))
        return float(row["value"]) if row and row["value"] else 0.0
    except Exception:  # noqa: BLE001
        return 0.0


@_safe
def on_start(engine, now: float | None = None) -> None:
    """The app has started: note the stretch since it last ran for every account that is recorded, and
    begin the once-a-minute note that it is running."""
    now = now or time.time()
    t = _tracker(engine)
    db = engine.db
    alive = _meta_float(db, ALIVE_KEY)
    for acc in db.accounts(enabled_only=True):
        last = float(acc.get("last_live_ts") or 0)
        if not last or last > now or not _wants(engine, acc):
            continue
        if alive >= last and alive - last < UNSEEN_GAP:
            since, reason = alive, tr("The app was closed from {start} to {end}", start=clock(alive, now), end=clock(now, alive))
        elif alive >= last:   # the app went on running, but this account's checks had stopped working before it closed
            since, reason = last, tr(UNSEEN_WORDS[""], start=clock(last, now), end=clock(now, last))
        else:                 # no note of when the app last ran (the first start of this version)
            since, reason = last, tr("No checks were made from {start} to {end} (the app was closed or the PC was off)",
                                     start=clock(last, now), end=clock(now, last))
        if now - since >= UNSEEN_GAP:
            add_missed(db, acc["id"], acc["handle"], "unseen", reason, ts=now, merge=True)
    db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (ALIVE_KEY, str(now)))
    t.last_beat = now
    if t.thread is None:
        t.stop.clear()
        t.thread = threading.Thread(target=_beat_loop, args=(engine, t), name="recstatus", daemon=True)
        t.thread.start()


@_safe
def on_stop(engine) -> None:
    """The app is closing: note the moment, so the next start knows exactly how long it was closed."""
    t = _tracker(engine)
    t.stop.set()
    if t.thread is not None:
        engine.db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (ALIVE_KEY, str(time.time())))


def _beat_loop(engine, t: _Tracker) -> None:
    while not t.stop.wait(BEAT):
        if getattr(engine, "_stopping", False):
            break
        beat(engine)
    try:
        engine.db.close()   # this thread's own connection
    except Exception:  # noqa: BLE001
        pass


@_safe
def beat(engine, now: float | None = None) -> None:
    """Once a minute: note that the app is running, why checks cannot run at this moment (if they cannot),
    and whether the PC has been asleep since the last note."""
    now = now or time.time()
    t = _tracker(engine)
    with t.lock:
        if t.last_beat and now - t.last_beat >= ASLEEP:
            t.sleeps.append((t.last_beat, now))
        t.last_beat = now
        cause = ("paused" if getattr(engine, "paused", False) else "offline" if getattr(engine, "offline", False)
                 else "limited" if now < float(getattr(engine, "limit_until", 0) or 0) else "")
        t.causes.append((now, cause))
    db = engine.db
    try:
        db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (ALIVE_KEY, str(now)))
        # an account that is switched off, or no longer recorded, is not "unseen" while it is: forget its last check
        recorded = {a["id"] for a in db.accounts(enabled_only=True) if _wants(engine, a)}
        with t.lock:
            for aid in [a for a in t.last_ok if a not in recorded]:
                del t.last_ok[aid]
    finally:
        if threading.current_thread() is t.thread:
            db.close()   # nothing of this thread's keeps the database file open between two notes


def _cause(t: _Tracker, a: float, b: float) -> str:
    """Why no check worked between a and b: "asleep", "paused", "offline", "limited" or ""."""
    with t.lock:
        slept = sum(max(0.0, min(b, e) - max(a, s)) for s, e in t.sleeps)
        marks = [c for ts, c in t.causes if a <= ts <= b]
    if slept >= (b - a) / 2:
        return "asleep"
    counts = collections.Counter(c for c in marks if c)
    if counts:
        top, n = counts.most_common(1)[0]
        if n >= len(marks) / 2:
            return top
    return ""


UNSEEN_WORDS = {"asleep": N_("The PC was asleep from {start} to {end}"), "paused": N_("Checking was paused from {start} to {end}"),
                "offline": N_("TikTok could not be reached from {start} to {end}"),
                "limited": N_("TikTok was limiting checks from {start} to {end}"),
                "": N_("This account could not be checked from {start} to {end}")}


@_safe
def on_check(engine, acc: dict, live: bool, now: float | None = None) -> None:
    """A live check of this account worked (it said live or not live)."""
    now = now or time.time()
    t = _tracker(engine)
    aid, handle = acc["id"], acc["handle"]
    with t.lock:
        prev = t.last_ok.get(aid)
        t.last_ok[aid] = now
        if live and handle not in t.lives:
            lv = t.lives[handle] = _Live(now, at_start=prev is None)
            lv.auto = _wants(engine, acc)
    if prev and now - prev >= UNSEEN_GAP and _wants(engine, acc):
        reason = tr(UNSEEN_WORDS[_cause(t, prev, now)], start=clock(prev, now), end=clock(now, prev))
        add_missed(engine.db, aid, handle, "unseen", reason, ts=now, merge=True)


def _live(engine, handle: str, now: float) -> _Live:
    t = _tracker(engine)
    with t.lock:
        lv = t.lives.get(handle)
        if lv is None:
            lv = t.lives[handle] = _Live(now)
            lv.auto = _wants(engine, engine.db.account(handle=handle))
        return lv


@_safe
def on_record_start(engine, handle: str, recorder) -> None:
    """A recording of this live has started."""
    now = float(getattr(recorder, "started", 0) or time.time())
    _live(engine, handle, now).parts.append([now, None, "", True])


@_safe
def on_record_failed(engine, handle: str, error: str) -> None:
    """A recording of this live could not start. error: the words for the person."""
    _live(engine, handle, time.time()).fails.append(str(error or "")[:200])


@_safe
def on_ffmpeg_missing(engine, handle: str) -> None:
    """The recording that could not start had no ffmpeg to run (said apart from the words, which are translated)."""
    _live(engine, handle, time.time()).no_ffmpeg = True


@_safe
def on_record_stop(engine, handle: str, recorder, out) -> None:
    """A recording of this live has ended. out: the file it left, or None when nothing usable came of it."""
    now = time.time()
    lv = _live(engine, handle, now)
    end = float(getattr(recorder, "ended_at", 0) or now)
    started = float(getattr(recorder, "started", 0) or 0)
    part = next((p for p in reversed(lv.parts) if p[1] is None and abs(p[0] - started) < 1.0), None)
    if part is None:
        part = [started or end, None, "", True]
        lv.parts.append(part)
    part[1], part[2], part[3] = end, str(getattr(recorder, "stop_reason", "") or ""), out is not None
    if out is None:
        lv.empty += 1
    elif getattr(recorder, "ended_alone", False) and not part[2]:
        lv.broke += 1


@_safe
def on_manual_stop(engine, handle: str) -> None:
    """The user stopped the recording: what is missing after this is their choice, not a miss."""
    t = _tracker(engine)
    with t.lock:
        lv = t.lives.get(handle)
    if lv is not None:
        lv.manual = True


def verdict(lv: _Live, start: float, end: float, *, start_known: bool, wanted: bool, others_record: bool,
            joined: bool, had_address: bool, ffmpeg_ok: bool, disk_full: bool, early_slack: float,
            max_hours: float) -> dict | None:
    """What to say about the recording of a live that has ended: None when there is nothing to say, else
    {kind, reason, detail, alert}. Kept apart from the engine so it can be tested with plain numbers."""
    lasted = end - start
    if lasted < SHORT_LIVE:
        return None
    parts = sorted([p for p in lv.parts if p[3] and p[1] is not None and p[1] > p[0]], key=lambda p: p[0])
    about = tr("The live lasted about {length}.", length=length(lasted)) if start_known else tr("The live was seen for {length}.", length=length(lasted))
    if not parts:
        if lv.manual:
            return None
        if not wanted:
            if not others_record:
                return None       # someone who records nothing is not told that nothing was recorded
            return {"kind": "not_recorded", "reason": tr("Recording was off for this account"), "detail": about, "alert": False}
        low = disk_full or any(p[2] == "low disk space" for p in lv.parts)
        if lv.no_ffmpeg or any("ffmpeg not found" in f for f in lv.fails) or (not ffmpeg_ok and not lv.parts):
            reason = tr("ffmpeg was not found")
        elif low:
            reason = tr("The disk was full")
        elif lv.fails:
            reason = tr("The recording could not start: {error}", error=lv.fails[-1][:120])
        elif lv.empty:
            reason = tr("ffmpeg stopped {count} times without saving anything", count=lv.empty) if lv.empty > 1 else tr("ffmpeg stopped without saving anything")
        elif not joined:
            reason = tr("The app could not join the live")
        elif not had_address:
            reason = tr("TikTok gave no video address for this live")
        else:
            reason = tr("The recording did not start")
        return {"kind": "not_recorded", "reason": reason, "detail": about, "alert": True}

    recorded = sum(p[1] - p[0] for p in parts)
    late = parts[0][0] - start
    early = end - parts[-1][1]
    holes = [(b[0] - a[1]) for a, b in zip(parts, parts[1:]) if b[0] - a[1] > 5]
    lost = sum(holes)
    last_why = parts[-1][2]
    bits, reason = [], ""
    if early > early_slack and not lv.manual:
        if last_why == "low disk space" or (disk_full and not last_why):
            reason = tr("The disk was full")
        elif last_why == "maximum length reached":
            reason = tr("The recording reached its maximum length of {hours} hours", hours=f"{max_hours:g}")
        elif lv.broke or lv.empty:
            n = lv.broke + lv.empty
            reason = tr("ffmpeg stopped {count} times", count=n) if n > 1 else tr("ffmpeg stopped and the recording could not be started again")
        else:
            reason = tr("The recording stopped before the live ended")
        bits.append(tr("the last {length} are missing", length=length(early)))
    if late > LATE:
        if not reason:
            if start_known and lv.at_start:
                reason = tr("The live had already begun when the app started")
            elif start_known and lv.seen_at - start > LATE:
                reason = tr("The live was noticed {length} after it began", length=length(lv.seen_at - start))
            elif lv.fails:
                reason = tr("The recording could not start at first: {error}", error=lv.fails[0][:120])
            else:
                reason = tr("The recording started {length} after the live began", length=length(late))
        bits.append(tr("the first {length} are missing", length=length(late)))
    if lost > GAP:
        if not reason:
            reason = tr("The recording broke off {count} times", count=len(holes)) if len(holes) > 1 else tr("The recording broke off once")
        bits.append(tr("{length} lost between its {count} parts", length=length(lost), count=len(parts)))
    if not reason:
        return None
    said = dict(recorded=length(recorded), whole=length(lasted), missing=", ".join(bits))
    detail = (tr("Recorded {recorded} of about {whole}: {missing}.", **said) if start_known else
              tr("Recorded {recorded} of the {whole} the live was seen for: {missing}.", **said))
    return {"kind": "partial", "reason": reason, "detail": detail, "alert": True}


def _room_start(session, now: float) -> float:
    """When TikTok says the live began, if it says so believably (0 when it does not)."""
    try:
        v = float((getattr(session, "room_info", None) or {}).get("create_time") or 0)
    except (TypeError, ValueError):
        return 0.0
    return v if now - 48 * 3600 < v <= now else 0.0


@_safe
def on_live_end(engine, acc: dict, session=None, joined: bool = False, now: float | None = None) -> dict | None:
    """A live has ended (its recording, if any, has been stopped): work out whether it was recorded
    whole, note it when it was not, and tell the user once. Returns what was noted, or None."""
    now = now or time.time()
    t = _tracker(engine)
    handle = acc["handle"]
    with t.lock:
        lv = t.lives.pop(handle, None)
    if lv is None or getattr(engine, "_stopping", False):
        return None
    s = engine.settings
    room = _room_start(session, now)
    start = room if room and room <= lv.seen_at else lv.seen_at
    others = any(_wants(engine, a) for a in engine.db.accounts(enabled_only=True) if a["id"] != acc["id"])
    disk = _disk_probe.get(str(engine.dp.recordings)) or {}
    free = disk.get("free")
    # The end of a live is noticed late: the room is asked again only every five minutes while the chat is
    # connected, and then the grace period runs. A recording that ended within that time ended with the live.
    slack = max(600.0, float(s.get("live.end_grace") or 0) + 300.0 + 180.0)
    v = verdict(lv, start, now, start_known=bool(room), wanted=_wants(engine, acc) or lv.auto, others_record=others,
                joined=joined, had_address=bool(getattr(session, "stream_url", "")),
                ffmpeg_ok=_ffmpeg_probe.get(str(s.get("live.ffmpeg_path") or "")) is not False,
                disk_full=free is not None and free < float(s.get("live.min_free_gb") or 0) * GB,
                early_slack=slack, max_hours=float(s.get("live.record_max_hours", acc.get("overrides")) or 0))
    if v is None:
        return None
    v["id"] = add_missed(engine.db, acc["id"], handle, v["kind"], v["reason"], v["detail"], ts=now)
    if v["alert"]:
        who = engine.who(acc, handle) if hasattr(engine, "who") else f"@{handle}"
        title = tr("{who}'s live was not recorded", who=who) if v["kind"] == "not_recorded" else tr("Part of {who}'s live was not recorded", who=who)
        engine.emit_event("missed_live", title, tr("{reason}. {detail}", reason=v['reason'], detail=v['detail']), acc, data={"missed": v["id"], "kind": v["kind"]})
    return v


# ---------------------------------------------------------------------------------------------------
# One recording or clip, on a paired phone
# ---------------------------------------------------------------------------------------------------
SHARE_ROOTS = {"r": "recordings", "c": "clips"}
HALF_MADE = (".part.", ".shrinking.")


def _token(rel: str) -> str:
    return base64.urlsafe_b64encode(rel.encode("utf-8")).decode("ascii").rstrip("=")


def shared_file(dp, where: str, token: str) -> Path | None:
    """The file a phone asked for with a link from phone_link, or None. Only a file inside the Recordings or
    the Clips folder is ever answered: the name is taken apart and checked piece by piece, then the place it
    really points at (links followed) must still be inside that folder. The companion checks the kind of file
    and that the phone is paired, as it does for every recording."""
    attr = SHARE_ROOTS.get(where)
    if attr is None or not token or len(token) > 2000:
        return None
    try:
        rel = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)).decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return None
    if not rel or "\x00" in rel or "\\" in rel or ":" in rel or rel.startswith("/"):
        return None
    pieces = rel.split("/")
    if any(p in ("", ".", "..") for p in pieces):
        return None
    root = Path(getattr(dp, attr))
    p = root.joinpath(*pieces)
    if any(mark in p.name.lower() for mark in HALF_MADE):
        return None   # a file still being put together is not a recording yet
    try:
        real, real_root = p.resolve(strict=True), root.resolve(strict=True)
    except (OSError, RuntimeError):
        return None
    if real == real_root or real_root not in real.parents or not real.is_file():
        return None
    return real


def phone_link(engine, path: str | os.PathLike) -> str | None:
    """The address at which a paired phone on the same network plays or saves this one recording or clip,
    or None when there is none to give: the phone app is switched off, or the file is not inside the
    Recordings or Clips folder. There is no key in the link: a phone that is not paired is asked to pair."""
    try:
        srv = getattr(engine, "companion", None)
        if srv is None or not getattr(srv, "port", 0):
            return None
        from . import companion
        p = Path(path)
        if p.suffix.lower() not in companion.VIDEO_EXT:
            return None
        for where, attr in SHARE_ROOTS.items():
            root = Path(getattr(engine.dp, attr))
            try:
                rel = p.resolve().relative_to(root.resolve())
            except (ValueError, OSError, RuntimeError):
                continue
            token = _token(rel.as_posix())
            if shared_file(engine.dp, where, token) is None:
                return None
            return f"http://{companion.lan_address()}:{int(srv.port)}/media/file/{where}/{token}"
        return None
    except Exception:  # noqa: BLE001 - a link for the screen
        log.exception("making the phone link")
        return None
