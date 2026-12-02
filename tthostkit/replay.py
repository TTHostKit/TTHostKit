"""Replay: one timeline of a broadcast's chat, gifts, follows and guests, lined up with its
recording so the video and the chat can be played back together. No Qt here."""
from __future__ import annotations

import bisect
import os
import re
import stat
import threading
import time
from pathlib import Path
from typing import Any, Iterable
from . import i18n
from .i18n import tr, ntr

VIDEO_EXT = (".mp4", ".mkv", ".ts")
_STAMP = re.compile(r"_(\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2})$")


def recording_start(path: str | Path) -> float | None:
    """When a recording began, read from its file name (handle_YYYY-MM-DD_HH-MM-SS.ext)."""
    m = _STAMP.search(Path(path).stem)
    if not m:
        return None
    try:
        return time.mktime(time.strptime(m.group(1), "%Y-%m-%d_%H-%M-%S"))
    except (ValueError, OverflowError):
        return None


SCAN_KEEP = 5.0  # seconds a folder's list of recordings is reused, as long as the folder itself has not changed
_SCANS: dict[str, tuple[float, int, list[tuple[str, float]]]] = {}
_SCANS_LOCK = threading.Lock()


def _videos(folder: Path) -> list[tuple[str, float]]:
    """(path, start time) of every recording in a folder whose name carries a start time, in the folder's
    own order. A list of lives asks this once per live for the same folder, so the folder is read once and
    the answer reused for a few seconds, unless a file was added, removed or renamed meanwhile."""
    key = str(folder)
    try:
        st = os.stat(folder)
    except OSError:
        return []
    if not stat.S_ISDIR(st.st_mode):
        return []
    now = time.monotonic()
    with _SCANS_LOCK:
        hit = _SCANS.get(key)
        if hit is not None and hit[1] == st.st_mtime_ns and 0 <= now - hit[0] < SCAN_KEEP:
            return hit[2]
    out: list[tuple[str, float]] = []
    with os.scandir(folder) as it:
        for entry in it:  # the directory read already says what is a file: no second look at each one
            f = folder / entry.name
            if f.suffix.lower() not in VIDEO_EXT or not entry.is_file():
                continue
            t = recording_start(f)
            if t is not None:
                out.append((str(f), t))
    # A folder that changed in the last two seconds is not remembered: a second change inside the same tick of
    # the file system's clock would leave its modified time as it is, and the remembered list would be wrong.
    quiet = abs(time.time() - st.st_mtime) > 2.0
    with _SCANS_LOCK:
        if len(_SCANS) > 200:
            _SCANS.clear()
        if quiet:
            _SCANS[key] = (now, st.st_mtime_ns, out)
        else:
            _SCANS.pop(key, None)
    return out


def find_recordings(folder: str | Path, start: float, end: float, known: Iterable[str] = (),
                    slack: float = 120) -> list[dict]:
    """Recordings that belong to a broadcast: the ones the app linked to it plus any file in the
    account's recordings folder that began while the broadcast was on. Oldest first.
    Each: {path, start}. A .ts is skipped when the finished .mp4/.mkv of the same name exists."""
    found: dict[str, dict] = {}
    for p in known:
        if p and Path(p).exists():
            found[str(Path(p))] = {"path": str(Path(p)), "start": recording_start(p) or start}
    for path, t in _videos(Path(folder)):
        if start - slack <= t <= max(end, start) + slack:
            found.setdefault(path, {"path": path, "start": t})
    out = []
    for p, r in found.items():
        f = Path(p)
        if f.suffix.lower() == ".ts" and any(str(f.with_suffix(e)) in found for e in (".mp4", ".mkv")):
            continue
        out.append(r)
    out.sort(key=lambda r: r["start"])
    return out


def _user(e: dict) -> dict:
    u = e.get("user") if isinstance(e.get("user"), dict) else {}
    return {"id": str(u.get("id") or ""), "handle": u.get("handle") or "", "nickname": u.get("nickname") or ""}


def build_timeline(events: list[dict], origin: float) -> list[dict]:
    """Every chat line, gift, follow and guest arrival as {pos, ts, kind, user, text, diamonds, viewers},
    in time order. `pos` is seconds from `origin` (the broadcast start); `viewers` is the audience then."""
    out: list[dict] = []
    on_screen: set[str] = set()
    viewers = 0
    for e in sorted((e for e in events if isinstance(e.get("ts"), (int, float))), key=lambda e: e["ts"]):
        t = e.get("t")
        row: dict[str, Any] | None = None
        if t == "stats":
            viewers = int(e.get("viewers") or 0) or viewers
            continue
        if t == "comment":
            row = {"kind": "comment", "user": _user(e), "text": str(e.get("text") or ""), "diamonds": 0}
        elif t == "gift":
            n = int(e.get("count") or 1)
            d = int(e.get("diamonds") or 0)
            row = {"kind": "gift", "user": _user(e), "text": f"{e.get('gift') or tr('Gift')} ×{n}", "diamonds": d}
        elif t == "follow":
            row = {"kind": "follow", "user": _user(e), "text": "followed", "diamonds": 0}
        elif t == "guests":
            now_on: set[str] = set()
            for g in e.get("guests") or []:
                if not isinstance(g, dict) or g.get("left"):
                    continue
                key = str(g.get("key") or g.get("id") or "")
                now_on.add(key)
                if key and key not in on_screen:
                    out.append({"pos": e["ts"] - origin, "ts": e["ts"], "kind": "guest", "viewers": viewers,
                                "user": {"id": str(g.get("id") or ""), "handle": g.get("handle") or "",
                                         "nickname": g.get("nickname") or ""},
                                "text": tr("joined on screen"), "diamonds": 0})
            on_screen = now_on
            continue
        if row:
            row.update(pos=e["ts"] - origin, ts=e["ts"], viewers=viewers)
            out.append(row)
    from .battle import battles_from_events
    nobody = {"id": "", "handle": "", "nickname": ""}
    for b in battles_from_events(events):  # a line where each battle starts and where it ends
        vs = b["opponent"] or tr("another host")
        out.append({"pos": b["start"] - origin, "ts": b["start"], "kind": "battle", "user": dict(nobody),
                    "text": tr("Battle against {vs} started", vs=vs), "diamonds": 0, "viewers": 0})
        said = dict(vs=vs, mine=i18n.fmt_int(b['mine']), theirs=i18n.fmt_int(b['theirs']))
        ended = (tr("Battle against {vs} ended {mine} to {theirs} · won", **said) if b["result"] == "won" else
                 tr("Battle against {vs} ended {mine} to {theirs} · lost", **said) if b["result"] == "lost" else
                 tr("Battle against {vs} ended {mine} to {theirs} · draw", **said) if b["result"] == "draw" else
                 tr("Battle against {vs} ended {mine} to {theirs}", **said))
        out.append({"pos": b["end"] - origin, "ts": b["end"], "kind": "battle", "user": dict(nobody),
                    "text": ended, "diamonds": 0, "viewers": 0, "ended": True})
    out.sort(key=lambda it: it["pos"])
    return out


def name_of(u: dict) -> str:
    return u.get("nickname") or (("@" + u["handle"]) if u.get("handle") else tr("Someone"))


def clock(seconds: float) -> str:
    s = max(0, int(seconds))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def line(item: dict) -> str:
    """One row of the replay list, e.g. '12:04  Maya: hello' or '12:10  Maya sent Rose ×5 · 5 diamonds'."""
    who = name_of(item["user"])
    k = item["kind"]
    if k == "comment":
        body = f"{who}: {item['text']}"
    elif k == "gift":
        d = item["diamonds"]
        body = ntr("{who} sent {gift} · {n} diamond", "{who} sent {gift} · {n} diamonds", d, who=who, gift=item['text'])
    elif k == "follow":
        body = tr("{who} followed", who=who)
    elif k == "battle":
        body = item["text"]
    else:
        body = tr("{who} joined on screen", who=who)
    return f"{clock(item['pos'])}  {body}"


def filtered(items: list[dict], kinds: set[str] | None = None, search: str = "", user_id: str = "") -> list[dict]:
    q = search.strip().lower().lstrip("@")
    out = []
    for it in items:
        if kinds and it["kind"] not in kinds:
            continue
        u = it["user"]
        if user_id and u.get("id") != user_id:
            continue
        if q and q not in it["text"].lower() and q not in u.get("handle", "").lower() and q not in u.get("nickname", "").lower():
            continue
        out.append(it)
    return out


def index_at(items: list[dict], pos: float) -> int:
    """Index of the last item at or before `pos`; -1 when the first item is still ahead."""
    return bisect.bisect_right([it["pos"] for it in items], pos) - 1


class Totals:
    """Running totals, so the header can show 'so far' numbers for any moment instantly."""
    # (positions and sums are built once; looking a moment up is a binary search)

    def __init__(self, items: list[dict]):
        self.pos = [it["pos"] for it in items]
        self.items = items
        self.diamonds, self.comments, self.gifts, self.follows = [0], [0], [0], [0]
        for it in items:
            self.diamonds.append(self.diamonds[-1] + it["diamonds"])
            self.comments.append(self.comments[-1] + (it["kind"] == "comment"))
            self.gifts.append(self.gifts[-1] + (it["kind"] == "gift"))
            self.follows.append(self.follows[-1] + (it["kind"] == "follow"))

    def at(self, pos: float) -> dict:
        i = bisect.bisect_right(self.pos, pos)
        return {"diamonds": self.diamonds[i], "comments": self.comments[i], "gifts": self.gifts[i],
                "follows": self.follows[i], "viewers": self.items[i - 1]["viewers"] if i else 0}


def markers(items: list[dict], top_gifts: int = 12) -> list[dict]:
    """Moments worth a tick on the timeline: the biggest gifts and every guest arrival.
    Each: {pos, kind ('gift' | 'guest'), label}."""
    gifts = sorted((it for it in items if it["kind"] == "gift" and it["diamonds"] > 0),
                   key=lambda it: it["diamonds"], reverse=True)[:top_gifts]
    out = [{"pos": it["pos"], "kind": "gift",
            "label": tr("{who} sent {gift} ({diamonds} diamonds)", who=name_of(it['user']), gift=it['text'], diamonds=i18n.fmt_int(it['diamonds']))} for it in gifts]
    out += [{"pos": it["pos"], "kind": "guest", "label": tr("{who} joined on screen", who=name_of(it['user']))}
            for it in items if it["kind"] == "guest"]
    out += [{"pos": it["pos"], "kind": "battle", "label": it["text"], "ended": bool(it.get("ended"))} for it in items if it["kind"] == "battle"]
    out.sort(key=lambda m: m["pos"])
    return out


def part_for(parts: list[dict], pos: float) -> tuple[int, float] | None:
    """Which recording covers broadcast second `pos`: (part index, seconds into that file).
    parts: [{offset, duration}] where offset is the file's start in broadcast seconds."""
    for i, p in enumerate(parts):
        if p["offset"] <= pos < p["offset"] + max(p.get("duration") or 0, 0.001):
            return i, pos - p["offset"]
    return None


def broadcast_for_recording(broadcasts: list[dict], path: str | Path, slack: float = 120) -> dict | None:
    """The broadcast a recording file belongs to: same account folder, and it began while the
    broadcast was on (or the app linked it)."""
    p = Path(path)
    t = recording_start(p)
    handle = p.parent.name.lower()
    best = None
    for b in broadcasts:
        if str(p) in [str(Path(r)) for r in b.get("recordings", [])]:
            return b
        if t is None or (b.get("handle") or "").lower() != handle:
            continue
        end = time.time() if b.get("open") else b.get("end") or b["start"]
        if b["start"] - slack <= t <= end + slack and (best is None or b["start"] > best["start"]):
            best = b
    return best
