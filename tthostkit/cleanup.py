"""Data management: see what the app has stored, and remove what is older than a rule.
Used by the clean-up window (by hand) and by the timer (automatic). No Qt here.

Nothing is removed unless a rule says so: a rule of 0 days means "keep for ever". Files that are
still being written (a live being recorded, its chat log) are always left alone."""
from __future__ import annotations

import time
from pathlib import Path
from typing import Callable

from .paths import walk

GB = 1024 ** 3
VIDEO = (".mp4", ".mkv", ".ts", ".mov", ".webm")

# key, name, what it is, setting that holds its rule, where it lives
KINDS = [
    ("recordings", "Recordings of lives", "The video files. Replay then shows chat and gifts without video.", "storage.keep_recordings_days", "files"),
    ("downloads", "Saved posts and stories", "Videos and photos saved from profiles.", "storage.keep_downloads_days", "files"),
    ("chatlogs", "Chat, gifts and battles of lives", "Removing these removes those lives from Replay, Search and Insights.", "storage.keep_chatlogs_days", "files"),
    ("clips", "Clips and highlight reels", "Videos you cut from recordings.", "storage.keep_clips_days", "files"),
    ("exports", "Exports and reports", "CSV files, reports and digests you exported.", "storage.keep_exports_days", "files"),
    ("captures", "Screenshots, app recordings and cards", "Pictures and videos of the app you captured to post.", "storage.keep_captures_days", "files"),
    ("activity", "Activity entries", "The timeline on the Activity page.", "storage.activity_keep_days", "db"),
    ("history", "Follower history", "The points behind the follower charts.", "storage.keep_history_days", "db"),
    ("samples", "Post view samples", "The readings behind post performance.", "storage.keep_samples_days", "db"),
    ("gone", "Followers no longer listed", "People who left a follower or following list.", "storage.keep_gone_days", "db"),
    ("viewers", "Remembered viewers", "Names of people seen in lives, used to name guests.", "storage.keep_viewers_days", "db"),
    ("cache", "Temporary pictures and previews", "Fetched again when needed.", "storage.cache_keep_days", "files"),
    ("logs", "App logs", "Old log files.", "storage.log_keep_days", "files"),
]
NAME = {k: n for k, n, _a, _s, _w in KINDS}
SETTING = {k: s for k, _n, _a, s, _w in KINDS}
PERMANENT = {"cache", "logs"}  # not worth a trip to the Recycle Bin


def _safe(handle: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in handle).strip("._")[:80]


def _files(root: Path, account: str | None, suffixes: tuple[str, ...] | None = None) -> list[Path]:
    if account and not _safe(account):
        return []  # a handle of only dots and underscores has no folder name: never fall back to every account's files
    base = root / _safe(account) if account else root
    if not base.is_dir():
        return []
    out = []
    for f, entry in walk(base):  # the folder's own listing says what is a file: no second look at each one
        try:
            if entry.is_file() and (suffixes is None or f.suffix.lower() in suffixes):
                out.append(f)
        except OSError:
            continue
    return out


# The only folders under Cache that hold things the app fetches again by itself. Everything else
# there is kept: the sign-in to TikTok and its cookies (Cache/web), the pictures of accounts and of
# gifters (Cache/avatars; TikTok's links to those expire, so they cannot be fetched again).
CACHE_DISPOSABLE = ("play", "emotes", "thumbs")


def _kind_files(roots: dict[str, Path], kind: str, account: str | None) -> list[Path]:
    """The files one rule looks at."""
    if kind == "cache":
        return [f for sub in CACHE_DISPOSABLE for f in _files(roots[kind] / sub, None)]
    return _files(roots[kind], account)


def _shared(db, account: dict | None) -> bool:
    """True when this account's folder is also the folder of another watched account."""
    if not account:
        return False
    from . import paths
    others = [r["handle"] for r in db.q("SELECT handle FROM accounts WHERE id!=?", (account["id"],))]
    return paths.shares_folder(account["handle"], others)


def _roots(dp) -> dict[str, Path]:
    return {"recordings": dp.recordings, "downloads": dp.downloads, "chatlogs": dp.chatlogs, "clips": dp.clips,
            "exports": dp.exports, "captures": dp.screenshots, "cache": dp.cache, "logs": dp.logs}


def _size(files: list[Path]) -> int:
    n = 0
    for f in files:
        try:
            n += f.stat().st_size
        except OSError:
            pass
    return n


def _db_rule(kind: str, cut: float, account_id: int | None) -> tuple[str, tuple]:
    """(WHERE clause with its table, args) for the rows a rule would remove."""
    acc = " AND account_id=?" if account_id else ""
    a = (account_id,) if account_id else ()
    if kind == "activity":
        return "events WHERE ts<?" + acc, (cut, *a)
    if kind == "history":
        return "profile_history WHERE ts<?" + acc, (cut, *a)
    if kind == "samples":
        return "post_samples WHERE ts<?" + acc, (cut, *a)
    if kind == "gone":
        return "relations WHERE gone_ts IS NOT NULL AND gone_ts<?" + acc, (cut, *a)
    if kind == "viewers":
        return "users_cache WHERE last_seen<?", (cut,)
    raise KeyError(kind)


def _db_all(kind: str, account_id: int | None) -> tuple[str, tuple]:
    acc = " AND account_id=?" if account_id else ""
    a = (account_id,) if account_id else ()
    return {"activity": ("events WHERE 1=1" + acc, a), "history": ("profile_history WHERE 1=1" + acc, a),
            "samples": ("post_samples WHERE 1=1" + acc, a),
            "gone": ("relations WHERE gone_ts IS NOT NULL" + acc, a), "viewers": ("users_cache WHERE 1=1", ())}[kind]


def inventory(dp, db, account: dict | None = None) -> dict[str, dict]:
    """What is stored now: {kind: {count, bytes, oldest}} for everything, or for one account."""
    handle = account["handle"] if account else None
    aid = account["id"] if account else None
    out: dict[str, dict] = {}
    roots = _roots(dp)
    for kind, _n, _a, _s, where in KINDS:
        if where == "files":
            if handle and kind in ("cache", "logs"):
                out[kind] = {"count": 0, "bytes": 0, "oldest": None, "na": True}  # not kept per account
                continue
            files = _kind_files(roots, kind, handle)
            times = []
            for f in files:
                try:
                    times.append(f.stat().st_mtime)
                except OSError:
                    pass
            out[kind] = {"count": len(files), "bytes": _size(files), "oldest": min(times, default=None)}
        else:
            if handle and kind == "viewers":
                out[kind] = {"count": 0, "bytes": 0, "oldest": None, "na": True}
                continue
            clause, args = _db_all(kind, aid)
            col = {"gone": "gone_ts", "viewers": "last_seen"}.get(kind, "ts")
            r = db.one(f"SELECT COUNT(*) n, MIN({col}) o FROM {clause}", args)
            out[kind] = {"count": r["n"] or 0, "bytes": 0, "oldest": r["o"]}
    return out


def plan(dp, db, days: dict[str, int], account: dict | None = None, max_recordings_gb: float = 0.0,
         busy: set[str] | None = None, now: float | None = None) -> dict[str, dict]:
    """What the rules would remove: {kind: {files: [Path], bytes, rows, where, args}}.

    days: {kind: N} removes what is older than N days; 0 or missing keeps that kind.
    max_recordings_gb: when recordings add up to more, the oldest go until they fit.
    busy: paths being written right now; they and anything changed in the last hour are kept."""
    now = now or time.time()
    busy = {str(Path(p)) for p in (busy or set())}
    handle = account["handle"] if account else None
    aid = account["id"] if account else None
    roots = _roots(dp)
    shared = _shared(db, account)  # its folder also holds another account's files: no file of it is listed
    out: dict[str, dict] = {}
    for kind, _n, _a, _s, where in KINDS:
        d = int(days.get(kind) or 0)
        entry = {"files": [], "bytes": 0, "rows": 0, "where": "", "args": ()}
        if where == "files":
            if handle and (shared or kind in ("cache", "logs")):
                continue
            files = []
            if d > 0 or (kind == "recordings" and max_recordings_gb > 0):
                files = [f for f in _kind_files(roots, kind, handle) if str(f) not in busy]
            stamped = []
            for f in files:
                try:
                    st = f.stat()
                except OSError:
                    continue
                if now - st.st_mtime < 3600:
                    continue  # just written: may still be in use
                stamped.append((st.st_mtime, st.st_size, f))
            stamped.sort()
            pick: dict[str, tuple[int, Path]] = {}
            if d > 0:
                cut = now - d * 86400
                for mt, size, f in stamped:
                    if mt < cut:
                        pick[str(f)] = (size, f)
            if kind == "recordings" and max_recordings_gb > 0:
                total = sum(s for _m, s, _f in stamped) - sum(s for s, _f in pick.values())
                for _mt, size, f in stamped:  # oldest first
                    if total <= max_recordings_gb * GB:
                        break
                    if str(f) not in pick:
                        pick[str(f)] = (size, f)
                        total -= size
            entry["files"] = [f for _s, f in pick.values()]
            entry["bytes"] = sum(s for s, _f in pick.values())
        elif d > 0:
            if handle and kind == "viewers":
                continue
            clause, args = _db_rule(kind, now - d * 86400, aid)
            entry["where"], entry["args"] = clause, args
            entry["rows"] = db.one(f"SELECT COUNT(*) n FROM {clause}", args)["n"] or 0
        if entry["files"] or entry["rows"]:
            out[kind] = entry
    return out


def totals(pl: dict[str, dict]) -> dict:
    return {"files": sum(len(e["files"]) for e in pl.values()), "bytes": sum(e["bytes"] for e in pl.values()),
            "rows": sum(e["rows"] for e in pl.values())}


def apply(pl: dict[str, dict], db, trash: Callable[[str], bool]) -> dict:
    """Carry out a plan. Files go through `trash` (the Recycle Bin); temporary files and logs are
    deleted outright. Returns {files, bytes, rows, failed: [paths]}."""
    done = {"files": 0, "bytes": 0, "rows": 0, "failed": []}
    gone: dict[str, list[str]] = {}
    for kind, e in pl.items():
        for f in e["files"]:
            try:
                size = f.stat().st_size
            except OSError:
                continue  # already gone
            ok = False
            try:
                if kind in PERMANENT:
                    f.unlink()
                    ok = True
                else:
                    ok = bool(trash(str(f)))
            except OSError:
                ok = False
            if ok:
                done["files"] += 1
                done["bytes"] += size
                gone.setdefault(kind, []).append(str(f))
            else:
                done["failed"].append(str(f))
        if e["rows"] and e["where"]:
            db.x(f"DELETE FROM {e['where']}", e["args"])
            done["rows"] += e["rows"]
    # the database must not point at files that are no longer there
    for kind, col in (("recordings", "recording_path"), ("chatlogs", "chatlog_path")):
        for i in range(0, len(gone.get(kind, [])), 400):
            part = gone[kind][i:i + 400]
            db.x(f"UPDATE live_sessions SET {col}=NULL WHERE {col} IN ({','.join('?' * len(part))})", tuple(part))
    for i in range(0, len(gone.get("downloads", [])), 400):
        part = gone["downloads"][i:i + 400]
        db.x(f"UPDATE posts SET downloaded=0, file_path=NULL WHERE file_path IN ({','.join('?' * len(part))})", tuple(part))
    for i in range(0, len(gone.get("cache", [])), 400):  # a removed preview picture is fetched again at the next check
        part = gone["cache"][i:i + 400]
        db.x(f"UPDATE posts SET thumb_path=NULL WHERE thumb_path IN ({','.join('?' * len(part))})", tuple(part))
    for kind in ("recordings", "downloads", "chatlogs", "clips", "exports", "captures"):
        for p in {str(Path(f).parent) for f in gone.get(kind, [])}:
            try:
                Path(p).rmdir()  # only succeeds when the folder is now empty
            except OSError:
                pass
    return done


def rules_from_settings(settings) -> tuple[dict[str, int], float]:
    """The automatic rules: ({kind: days}, max recordings GB)."""
    days = {k: int(settings.get(SETTING[k]) or 0) for k, *_ in KINDS}
    return days, float(settings.get("storage.max_recordings_gb") or 0)


def fmt_size(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.0f} {unit}" if unit in ("B", "KB") else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"
