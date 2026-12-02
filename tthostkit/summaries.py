"""A small file per finished live, so its chat log is not parsed again the next time the app starts.

Reading a busy live's log means parsing tens of megabytes of JSON, most of it pictures' links that no
analytics reads. What hostdata keeps of a live after that (its events without those links, each viewer
held once, and the analysis) is a fraction of the size, so it is written here once and read back instead.

A summary is only a speed-up. It is used when its format, the code that made it and every source log's
size and modified time are what they were when it was written; anything else (a log rewritten, a file cut
short, a newer app) means the log is read again and the summary replaced. Nothing here raises: a summary
that cannot be read or written is logged and the caller carries on from the log.

The files are plain JSON (a header line, then the rest compressed with zlib), never pickle: reading one
cannot run anything. They live under Cache/summaries, which cleanup may empty at any time. No Qt here."""
from __future__ import annotations

import hashlib
import json
import logging
import os
import sys
import threading
import time
import zlib
from pathlib import Path
from typing import Any, Iterable

from . import __version__

log = logging.getLogger(__name__)

VERSION = 1          # the layout of a summary file; one written with another number is made again
SUFFIX = ".sum"
TMP_SUFFIX = ".tmp"
TMP_OLD = 3600.0     # a temporary file this old was left by a write that never finished
RENEW = 86400.0      # a summary read when it is older than this gets today's date (see read)
HEADER_MAX = 1 << 20  # a first line longer than this is not a header
_NESTED = {"likes": "by", "people": "rows"}  # the kinds of line that list viewers, and the field they are in

_code: list | None = None


def code_stamp() -> list:
    """What says which code made a summary: the app's version and insights.py as it is on disk (the module
    that reads the logs and works out the analysis). A summary made by other code is made again, so a
    change to how a log is read never shows old answers."""
    global _code
    if _code is None:
        stamp: list[Any] = [__version__]
        try:
            from . import insights
            st = os.stat(insights.__file__)
            stamp += [st.st_size, st.st_mtime_ns]
        except (OSError, AttributeError, TypeError):  # packed into an archive: the version alone tells
            pass
        _code = stamp
    return _code


def stamp(logs: Iterable[str | Path]) -> list[list] | None:
    """[[path, size, modified time in ns], ...] of a broadcast's logs as they are now, or None when there
    is nothing to hold a summary against (no logs, or one that is missing or cannot be looked at)."""
    out: list[list] = []
    for p in logs:
        try:
            st = os.stat(p)
        except (OSError, ValueError):
            return None
        out.append([str(p), st.st_size, st.st_mtime_ns])
    return out or None


def path_for(folder: str | Path, logs: Iterable[str | Path]) -> Path:
    """Where the summary of the broadcast with these logs is kept: named after the logs' paths, so the
    same live is found again and two lives never share a file."""
    name = hashlib.sha256("\n".join(str(p) for p in logs).encode("utf-8", "surrogatepass")).hexdigest()[:40]
    return Path(folder) / (name + SUFFIX)


# -- events <-> what is written ------------------------------------------------------------------
def _pack(events: list[dict]) -> dict | None:
    """The events with each viewer written once: where a line had its viewer's dict it has that viewer's
    number in `users`. insights.load_events (slim) already holds one dict per viewer, so this is found by
    identity and costs nothing to compare. None when a line has a number where a viewer belongs (never
    written by this app): reading it back could not tell that number from a viewer's."""
    users: list[dict] = []
    index: dict[int, int] = {}

    def ref(u: dict) -> int:
        i = index.get(id(u))
        if i is None:
            i = index[id(u)] = len(users)
            users.append(u)
        return i

    out: list[dict] = []
    for r in events:
        u = r.get("user")
        if type(u) is dict:
            r = dict(r)             # the caller's events are shared: never change them
            r["user"] = ref(u)
        elif type(u) is int:
            return None
        field = _NESTED.get(r.get("t")) if type(r.get("t")) is str else None
        rows = r.get(field) if field else None
        if type(rows) is list:
            packed = []
            for x in rows:
                xu = x.get("user") if type(x) is dict else None
                if type(xu) is dict:
                    x = dict(x)
                    x["user"] = ref(xu)
                elif type(xu) is int:
                    return None
                packed.append(x)
            r = dict(r)
            r[field] = packed
        out.append(r)
    return {"users": users, "events": out}


def _unpack(data: dict) -> list[dict]:
    """The events as insights.load_events (slim) gives them: every line of one viewer holds the same dict,
    and the kinds of line and the viewers' words are kept once for the whole app."""
    intern = sys.intern
    users = [{intern(k): (intern(v) if type(v) is str else v) for k, v in u.items()} for u in data["users"]]
    events = data["events"]
    for r in events:
        t = r["t"]
        if type(t) is str:
            t = r["t"] = intern(t)
            field = _NESTED.get(t)
            if field:
                rows = r.get(field)
                if type(rows) is list:
                    for x in rows:
                        if type(x) is dict and type(x.get("user")) is int:
                            x["user"] = users[x["user"]]
        if type(r.get("user")) is int:
            r["user"] = users[r["user"]]
    return events


def _dumps(obj: Any) -> bytes:
    # surrogatepass: half of an emoji cut off by TikTok is a lone surrogate, which plain UTF-8 refuses
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8", "surrogatepass")


def _loads(raw: bytes) -> Any:
    return json.loads(raw.decode("utf-8", "surrogatepass"))


# -- reading and writing --------------------------------------------------------------------------
def _header(fh) -> dict | None:
    """The first line of an open summary, or None when it is not one."""
    line = fh.readline(HEADER_MAX)
    if not line.endswith(b"\n"):
        return None
    try:
        head = _loads(line)
    except ValueError:
        return None
    return head if isinstance(head, dict) else None


def _current(head: dict | None, logs: list[list] | None) -> bool:
    return (head is not None and logs is not None and head.get("v") == VERSION
            and head.get("code") == code_stamp() and head.get("logs") == logs)


def read(folder: str | Path, logs: list[list]) -> dict | None:
    """{events, start, end, a} from the summary of the broadcast whose logs have this `stamp`, or None when
    there is none that can be trusted: missing, made by another version, written for logs that have
    changed since, cut short or damaged. `a` is the analysis worked out for a live from `start` to `end`
    (None when it was not kept). The events are the caller's own."""
    path = path_for(folder, (x[0] for x in logs))
    try:
        with open(path, "rb") as fh:
            head = _header(fh)
            if not _current(head, logs):
                return None
            age = time.time() - os.fstat(fh.fileno()).st_mtime
            body = _loads(zlib.decompress(fh.read()))
        events = _unpack(body["events"])
        if len(events) != head.get("n"):
            raise ValueError("not as many events as its header says")
        kept = body.get("analysis")
        a = kept["a"] if isinstance(kept, dict) and isinstance(kept.get("a"), dict) else None
        if age > RENEW:
            # clean-up clears cache files by their age: one still in use is kept young, so the lives that
            # are looked at are not all parsed again the day their summaries turn a month old
            try:
                os.utime(path)
            except OSError:
                pass
        return {"events": events, "a": a, "start": kept.get("start") if a is not None else None,
                "end": kept.get("end") if a is not None else None}
    except FileNotFoundError:
        return None
    except Exception as e:  # noqa: BLE001 - a damaged summary is the same as none: the log is read instead
        log.warning("summary %s could not be read (%s: %s); reading the chat log instead", path.name, type(e).__name__, e)
        return None


def write(folder: str | Path, logs: list[list], events: list[dict], start: float, end: float, a: dict | None) -> bool:
    """Keep the summary of a finished live. logs: the `stamp` taken BEFORE its logs were read; nothing is
    written when they have changed since, so a summary never says it matches a log it was not made from.
    a: the analysis for start..end; left out when it would not read back exactly as it is.
    True when written. Never raises."""
    tmp = None
    try:
        if stamp([x[0] for x in logs]) != logs:
            return False
        packed = _pack(events)
        if packed is None:
            return False
        analysis = None
        if a is not None:
            kept = {"start": start, "end": end, "a": a}
            try:
                if _loads(_dumps(kept)) == kept:   # e.g. a number that is not one would not come back equal
                    analysis = kept
            except (TypeError, ValueError):
                pass
        head = {"v": VERSION, "code": code_stamp(), "logs": logs, "n": len(events)}
        blob = _dumps(head) + b"\n" + zlib.compress(_dumps({"analysis": analysis, "events": packed}), 1)
        path = path_for(folder, (x[0] for x in logs))
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}{TMP_SUFFIX}")
        with open(tmp, "wb") as fh:
            fh.write(blob)
        os.replace(tmp, path)   # whole or not at all: a reader never sees half a summary
        return True
    except Exception as e:  # noqa: BLE001 - a summary is only a speed-up
        log.warning("summary not written (%s: %s)", type(e).__name__, e)
        if tmp is not None:
            try:
                os.unlink(tmp)
            except OSError:
                pass
        return False


def drop(folder: str | Path, logs: Iterable[str | Path]) -> None:
    """Remove the summary of the broadcast with these logs, if there is one. For whatever rewrites or
    removes a chat log and wants no copy of its lines left behind until the live is next opened."""
    try:
        os.unlink(path_for(folder, logs))
    except OSError:
        pass


def prune(folder: str | Path) -> int:
    """Remove every summary that will never be used again: one whose chat log is gone or has changed, one
    made by another version, one that is damaged, and temporary files left by a write that never finished.
    So lines of a chat log that was deleted or rewritten do not stay behind in the cache. Returns how many
    files were removed. Never raises."""
    removed = 0
    try:
        with os.scandir(folder) as it:
            entries = [e for e in it if e.is_file()]
    except OSError:
        return 0
    for e in entries:
        try:
            if e.name.endswith(TMP_SUFFIX):
                if time.time() - e.stat().st_mtime < TMP_OLD:
                    continue
            elif e.name.endswith(SUFFIX):
                with open(e.path, "rb") as fh:
                    head = _header(fh)
                logs = head.get("logs") if head else None
                paths = [x[0] for x in logs] if isinstance(logs, list) and all(
                    isinstance(x, list) and len(x) == 3 and isinstance(x[0], str) for x in logs) else None
                if paths and _current(head, stamp(paths)) and e.name == path_for(folder, paths).name:
                    continue
            else:
                continue
            os.unlink(e.path)
            removed += 1
        except Exception as err:  # noqa: BLE001 - in use, gone meanwhile: the next start looks again
            log.debug("summary %s not looked at (%s)", e.name, err)
    if removed:
        log.info("summaries: removed %d that no chat log stands behind any more", removed)
    return removed
