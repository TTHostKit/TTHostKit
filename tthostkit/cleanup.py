"""Data management: see what the app has stored, and remove what is older than a rule.
Used by the clean-up window (by hand) and by the timer (automatic). No Qt here.

Nothing is removed unless a rule says so: a rule of 0 days means "keep for ever". Files that are
still being written (a live being recorded, its chat log) are always left alone.

Three things no rule can do, whatever its numbers:
- remove a recording marked "Keep for ever", the chat log of the live it came from, or a picture made
  from it (recstatus.protected). If that list cannot be read, no file is removed at all;
- remove a file that is still being put together (name.part.mp4 while a recording is finished,
  name.shrinking.mp4 while it is made smaller) or the file it is being made from;
- act on a kind of data whose folders could not be read to the end: a list that stops half way is not
  a list to delete from. That kind is left for the next run (plan(...).incomplete says which)."""
from __future__ import annotations

import logging
import os
import time
from pathlib import Path
from typing import Callable

from . import i18n
from .i18n import tr, N_
from .paths import walk

log = logging.getLogger("tthostkit.cleanup")
HALF_MADE = (".part.", ".shrinking.")   # in the name of a file that is still being put together

GB = 1024 ** 3
VIDEO = (".mp4", ".mkv", ".ts", ".mov", ".webm")

# key, name, what it is, setting that holds its rule, where it lives
KINDS = [
    ("recordings", N_("Recordings of lives"), N_("The video files. Replay then shows chat and gifts without video."), "storage.keep_recordings_days", "files"),
    ("downloads", N_("Saved posts and stories"), N_("Videos and photos saved from profiles."), "storage.keep_downloads_days", "files"),
    ("chatlogs", N_("Chat, gifts and battles of lives"), N_("Removing these removes those lives from Replay, Search and Insights."), "storage.keep_chatlogs_days", "files"),
    ("clips", N_("Clips and highlight reels"), N_("Videos you cut from recordings."), "storage.keep_clips_days", "files"),
    ("exports", N_("Exports and reports"), N_("CSV files, reports and digests you exported."), "storage.keep_exports_days", "files"),
    ("captures", N_("Screenshots, app recordings and cards"), N_("Pictures and videos of the app you captured to post."), "storage.keep_captures_days", "files"),
    ("activity", N_("Activity entries"), N_("The timeline on the Activity page."), "storage.activity_keep_days", "db"),
    ("history", N_("Follower history"), N_("The points behind the follower charts."), "storage.keep_history_days", "db"),
    ("samples", N_("Post view samples"), N_("The readings behind post performance."), "storage.keep_samples_days", "db"),
    ("gone", N_("Followers no longer listed"), N_("People who left a follower or following list."), "storage.keep_gone_days", "db"),
    ("viewers", N_("Remembered viewers"), N_("Names of people seen in lives, used to name guests."), "storage.keep_viewers_days", "db"),
    ("cache", N_("Temporary pictures and previews"), N_("Fetched again when needed."), "storage.cache_keep_days", "files"),
    ("logs", N_("App logs"), N_("Old log files."), "storage.log_keep_days", "files"),
]
NAME = {k: n for k, n, _a, _s, _w in KINDS}
SETTING = {k: s for k, _n, _a, s, _w in KINDS}
PERMANENT = {"cache", "logs"}  # not worth a trip to the Recycle Bin


def _safe(handle: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in handle).strip("._")[:80]


def _can_list(folder) -> bool:
    try:
        with os.scandir(folder):
            return True
    except OSError:
        return False


def _scan(root: Path, account: str | None, suffixes: tuple[str, ...] | None = None) -> tuple[list[Path], bool]:
    """(the files, whether every folder could be read). A folder that is not there is simply empty; a
    folder that is there but cannot be listed (no access, a drive that dropped out) makes the list incomplete."""
    if account and not _safe(account):
        return [], True  # a handle of only dots and underscores has no folder name: never fall back to every account's files
    base = root / _safe(account) if account else root
    if not base.is_dir():
        return [], not os.path.lexists(base)   # there, but not a folder that can be read: not "empty"
    out, complete = [], _can_list(base)
    folders, parents = [], set()
    for f, entry in walk(base):  # the folder's own listing says what is a file: no second look at each one
        parents.add(f.parent)
        try:
            if entry.is_file():
                if suffixes is None or f.suffix.lower() in suffixes:
                    out.append(f)
            elif entry.is_dir(follow_symlinks=False):
                folders.append(f)
        except OSError:
            complete = False
    for d in folders:   # a folder nothing was listed from: empty, or could it not be read?
        if d not in parents and not _can_list(d):
            complete = False
    return out, complete


def _files(root: Path, account: str | None, suffixes: tuple[str, ...] | None = None) -> list[Path]:
    return _scan(root, account, suffixes)[0]


def half_made(name: str) -> bool:
    """True for a file that is still being put together (name.part.mp4, name.shrinking.mp4)."""
    low = name.lower()
    return any(m in low for m in HALF_MADE)


def _in_the_making(files: list[Path]) -> set[str]:
    """The half-made files among these, and the files they are being made from (same folder, same name
    up to the mark): none of them may be touched until the work on them is over."""
    marks: set[tuple[str, str]] = set()
    for f in files:
        low = f.name.lower()
        for m in HALF_MADE:
            i = low.find(m)
            if i > 0:
                marks.add((str(f.parent), low[:i]))
    if not marks:
        return set()
    return {str(f) for f in files if half_made(f.name) or (str(f.parent), f.stem.lower()) in marks}


class Plan(dict):
    """What plan() returns: {kind: entry}, as before, and beside it what the rules were not allowed to do.

    kept: {kind: (files, bytes)} that a rule looked at and left because they are marked "Keep for ever"
    (or belong to a live that is); incomplete: the kinds whose folders could not be read to the end, of
    which nothing is removed this time; protected: the list the first was decided with."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.kept: dict[str, tuple[int, int]] = {}
        self.incomplete: list[str] = []
        self.protected = None

    def kept_total(self) -> tuple[int, int]:
        return sum(n for n, _b in self.kept.values()), sum(b for _n, b in self.kept.values())


# The only folders under Cache that hold things the app fetches again by itself. Everything else
# there is kept: the sign-in to TikTok and its cookies (Cache/web), the pictures of accounts and of
# gifters (Cache/avatars; TikTok's links to those expire, so they cannot be fetched again).
# "summaries" is what was worked out from finished lives' chat logs (see summaries.py): made again from the logs.
CACHE_DISPOSABLE = ("play", "emotes", "thumbs", "summaries")


def _kind_scan(roots: dict[str, Path], kind: str, account: str | None) -> tuple[list[Path], bool]:
    """The files one rule looks at, and whether all of them could be listed."""
    if kind == "cache":
        got = [_scan(roots[kind] / sub, None) for sub in CACHE_DISPOSABLE]
        return [f for files, _ok in got for f in files], all(ok for _files_, ok in got)
    return _scan(roots[kind], account)


def _kind_files(roots: dict[str, Path], kind: str, account: str | None) -> list[Path]:
    """The files one rule looks at."""
    return _kind_scan(roots, kind, account)[0]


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
    max_recordings_gb: when recordings add up to more, the oldest go until they fit. Recordings marked
    "Keep for ever" are not counted in that total: keeping one must not push another one out.
    busy: paths being written right now; they and anything changed in the last hour are kept.

    The answer is a Plan: a dict as described, which also says what was left alone (see Plan)."""
    now = now or time.time()
    busy = {str(Path(p)) for p in (busy or set())}
    handle = account["handle"] if account else None
    aid = account["id"] if account else None
    roots = _roots(dp)
    shared = _shared(db, account)  # its folder also holds another account's files: no file of it is listed
    out = Plan()
    guard = None   # what "Keep for ever" protects; read once, and only when a rule looks at files at all
    for kind, _n, _a, _s, where in KINDS:
        d = int(days.get(kind) or 0)
        entry = {"files": [], "bytes": 0, "rows": 0, "where": "", "args": ()}
        if where == "files":
            if handle and (shared or kind in ("cache", "logs")):
                continue
            files = []
            if d > 0 or (kind == "recordings" and max_recordings_gb > 0):
                found, complete = _kind_scan(roots, kind, handle)
                if not complete:
                    out.incomplete.append(kind)   # a list that stops half way is not a list to delete from
                    log.warning("clean-up: the %s could not be read to the end, so none are removed this time", NAME[kind].lower())
                    continue
                if guard is None:
                    from . import recstatus
                    guard = out.protected = recstatus.protected(dp, db)   # raises when it cannot be read: then nothing goes
                making = _in_the_making(found)
                files = [f for f in found if str(f) not in busy and str(f) not in making]
            stamped = []
            kept_n = kept_b = 0
            for f in files:
                try:
                    st = f.stat()
                except OSError:
                    continue
                if guard is not None and len(guard) and guard.covers(f, cache=kind == "cache"):
                    kept_n, kept_b = kept_n + 1, kept_b + st.st_size
                    continue  # marked "Keep for ever", or part of a live that is
                if now - st.st_mtime < 3600:
                    continue  # just written: may still be in use
                stamped.append((st.st_mtime, st.st_size, f))
            if kept_n:
                out.kept[kind] = (kept_n, kept_b)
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
    deleted outright. Returns {files, bytes, rows, failed: [paths], kept: files left because they are
    marked "Keep for ever" or are being worked on}.

    What is kept for ever is read again here, at the moment of removing: a recording marked after the
    preview was made is still safe. If that list cannot be read, this raises before anything is removed."""
    from . import recstatus
    done = {"files": 0, "bytes": 0, "rows": 0, "failed": [], "kept": 0}
    gone: dict[str, list[str]] = {}
    guard = getattr(pl, "protected", None)
    kept_now = recstatus.kept_strict(db) if any(e["files"] for e in pl.values()) else set()
    making: dict[str, set[str]] = {}   # folder -> names in it that are being worked on, looked up once

    def worked_on(f: Path) -> bool:
        folder = str(f.parent)
        if folder not in making:
            try:
                making[folder] = {Path(p).name for p in _in_the_making([f.parent / n for n in os.listdir(folder)])}
            except OSError:
                making[folder] = set()
        return f.name in making[folder]

    for kind, e in pl.items():
        for f in e["files"]:
            if f in kept_now or (guard is not None and guard.covers(f, cache=kind == "cache")) or half_made(f.name) or worked_on(f):
                done["kept"] += 1
                continue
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
    if pl:   # one line in the log for every clean-up that had something to do, by hand or automatic
        log.info("clean-up: %d file(s) removed (%s)%s, %d database row(s) removed, %d could not be moved, %d left alone "
                 "(kept for ever or still being written)", done["files"], fmt_size(done["bytes"]),
                 " [" + ", ".join(f"{NAME[k].lower()}: {len(v)}" for k, v in gone.items()) + "]" if gone else "",
                 done["rows"], len(done["failed"]), done["kept"])
    return done


def rules_from_settings(settings) -> tuple[dict[str, int], float]:
    """The automatic rules: ({kind: days}, max recordings GB)."""
    days = {k: int(settings.get(SETTING[k]) or 0) for k, *_ in KINDS}
    return days, float(settings.get("storage.max_recordings_gb") or 0)


def fmt_size(n: float) -> str:
    for unit, text in (("B", N_("{n} B")), ("KB", N_("{n} KB")), ("MB", N_("{n} MB")), ("GB", N_("{n} GB")), ("TB", N_("{n} TB"))):
        if n < 1024 or unit == "TB":
            return tr(text, n=i18n.fmt_num(n, 0 if unit in ("B", "KB") else 1))
        n /= 1024
    return tr("{n} TB", n=i18n.fmt_num(n, 1))
