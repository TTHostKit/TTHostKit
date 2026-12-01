"""The phone companion: a web app this PC serves to phones on the same network.

A phone that has been paired (by scanning the code in Settings, which carries a secret key) can
see what the app has saved: who is live, alerts, lives with their chat and gifts, recordings to
play back, gifters, analytics. If control is allowed in the settings it can also pause checking,
check now, start or stop a recording, mark a moment, add an account and switch an account's
watching, alerts and auto-recording on or off. It cannot delete anything.

Safety, in the order a request meets it:
- off unless switched on in the settings;
- every address except the pairing page and the app's icon needs the key, held in a cookie the
  page's own scripts cannot read; ten wrong keys from one address lock that address out for a while;
- changes need a header that only the companion's own page sends, so another website open on the
  phone cannot make them;
- files are never asked for by path: the phone names a live, a post or a person, and the path
  comes from this PC's own database.

Nothing leaves the local network: the phone talks to this PC only. No Qt in this file."""
from __future__ import annotations

import gzip
import hmac
import json
import logging
import queue
import re
import secrets
import shutil
import socket
import threading
import time
import urllib.parse
from dataclasses import asdict, is_dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from . import APP_NAME, __version__, hostdata, paths, replay, views
from . import insights as ins
from .db import normalize_handle

log = logging.getLogger("tthostkit.companion")

WEB = Path(__file__).resolve().parent / "companion_web"
COOKIE = "tthk"
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
VIDEO_EXT = {".mp4", ".mov", ".webm", ".m4v", ".mkv", ".ts"}
PLAYS_ON_A_PHONE = {".mp4", ".mov", ".webm", ".m4v"}
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".json": "application/json", ".webmanifest": "application/manifest+json", ".png": "image/png", ".jpg": "image/jpeg",
         ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml", ".mp4": "video/mp4",
         ".m4v": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm", ".mkv": "video/x-matroska", ".ts": "video/mp2t"}
HANDLE_OK = re.compile(r"^[a-z0-9_][a-z0-9._]{0,28}[a-z0-9_]$")   # what TikTok allows: no dot at either end
INSIGHTS = [("overview", "Overview"), ("goals", "Goals"), ("gifting", "Gifting"), ("lifecycle", "Supporters"), ("winback", "Win back"),
            ("timing", "Gift timing"), ("battles", "Battles"), ("repeat", "What works"), ("length", "Best length"),
            ("funnel", "Funnel"), ("cohorts", "Returning"), ("quality", "Followers"), ("topics", "Chat topics")]
PERIODS = [(k, v) for k, v in views.PERIODS if k != "custom"]
KIND_CODE = {"comment": "c", "gift": "g", "follow": "f", "guest": "u", "battle": "b"}


def new_token() -> str:
    return secrets.token_urlsafe(24)


def lan_address() -> str:
    """This PC's address on the local network (no packet is sent to find it)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def pair_url(port: int, token: str, host: str = "") -> str:
    return f"http://{host or lan_address()}:{int(port)}/pair?k={urllib.parse.quote(token)}"


def plain(v: Any) -> Any:
    """Anything a view holds, as JSON can carry it."""
    if is_dataclass(v) and not isinstance(v, type):
        return plain(asdict(v))
    if isinstance(v, dict):
        return {str(k): plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, set)):
        return [plain(x) for x in v]
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    return str(v)


def view_json(v) -> dict:
    """An analytics view as the phone draws it: the answer, tiles, one chart and tables."""
    chart = None
    if v.chart is not None and v.chart.points:
        chart = {"kind": v.chart.kind, "label": v.chart.label, "points": [[plain(p[0]), plain(p[1])] for p in v.chart.points if len(p) >= 2]}
    return {"key": v.key, "title": v.title, "answer": list(v.answer), "note": v.note,
            "tiles": [{"label": t.label, "value": t.value, "note": t.note, "tone": t.tone} for t in v.tiles],
            "chart": chart,
            "tables": [{"title": s.title, "headers": list(s.headers), "rows": [[("" if c is None else str(c)) for c in r] for r in s.rows[:200]],
                        "more": max(0, len(s.rows) - 200)} for s in v.tables if s.rows]}


def thin(points: list, keep: int = 240) -> list:
    """At most `keep` points, evenly taken, always with the last one."""
    if len(points) <= keep:
        return points
    step = len(points) / keep
    out = [points[int(i * step)] for i in range(keep)]
    out[-1] = points[-1]
    return out


class Lockout:
    """Wrong keys from one address: after `tries` of them inside `window` seconds, that address waits."""

    def __init__(self, tries: int = 10, window: float = 600):
        self.tries, self.window = tries, window
        self._bad: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def blocked(self, who: str, now: float | None = None) -> bool:
        now = now or time.time()
        with self._lock:
            hits = [t for t in self._bad.get(who, []) if now - t < self.window]
            self._bad[who] = hits
            return len(hits) >= self.tries

    def wrong(self, who: str, now: float | None = None) -> None:
        with self._lock:
            self._bad.setdefault(who, []).append(now or time.time())


class Api:
    """Everything the phone can read or ask for. `engine` may be None (tests, or the app without checking)."""

    def __init__(self, db, settings, dp, engine=None):
        self.db, self.settings, self.dp, self.engine = db, settings, dp, engine
        self._listeners: list[queue.Queue] = []
        self._lock = threading.Lock()
        self._tl: dict[str, tuple] = {}

    # ---- small helpers -------------------------------------------------------------------------
    def _get(self, acc: dict | None, key: str):
        return self.settings.get(key, (acc or {}).get("overrides") or None)

    def _money(self, acc: dict | None) -> tuple[float, str]:
        try:
            return float(self._get(acc, "insights.diamond_value")), str(self._get(acc, "insights.currency") or "$")
        except Exception:  # noqa: BLE001
            return 0.005, "$"

    @staticmethod
    def _stamp(path: str | None) -> str:
        try:
            return str(int(Path(path).stat().st_mtime)) if path else ""
        except OSError:
            return ""

    def _recording(self) -> set[str]:
        return set(getattr(self.engine, "recorders", {}) or {})

    def _connected(self) -> dict:
        return dict(getattr(self.engine, "sessions", {}) or {})

    def _account(self, a: dict, rec: set[str] | None = None) -> dict:
        rec = self._recording() if rec is None else rec
        pic = a.get("avatar_path") or ""
        return {"id": a["id"], "handle": a["handle"], "name": a.get("nickname") or a["handle"], "bio": a.get("signature") or "",
                "followers": a.get("followers"), "following": a.get("following"), "hearts": a.get("hearts"), "videos": a.get("videos"),
                "verified": bool(a.get("verified")), "private": bool(a.get("private")), "enabled": bool(a.get("enabled")),
                "live": bool(a.get("is_live")), "live_since": a.get("live_since"), "live_title": a.get("live_title") or "",
                "issue": (a.get("last_error") or "") if a.get("fail_count") else "", "recording": a["handle"] in rec,
                "avatar": f"/media/avatar/a/{a['id']}?v={self._stamp(pic)}" if pic and Path(pic).is_file() else ""}

    def _person(self, u: dict | None) -> dict:
        u = u or {}
        uid = str(u.get("id") or "")
        pic = self.dp.viewer_pic(uid) if uid else None
        return {"id": uid, "handle": u.get("handle") or "", "name": (u.get("nickname") or "").strip() or (("@" + u["handle"]) if u.get("handle") else "A viewer"),
                "avatar": f"/media/avatar/u/{urllib.parse.quote(uid)}" if pic is not None and pic.is_file() else ""}

    @staticmethod
    def _event(r) -> dict:
        r = dict(r)
        return {"id": r["id"], "ts": r["ts"], "kind": r["kind"], "title": r.get("title") or "", "body": r.get("body") or "",
                "handle": r.get("handle") or "", "account_id": r.get("account_id"), "url": r.get("url") or ""}

    def state(self) -> dict:
        e = self.engine
        return {"app": APP_NAME, "version": __version__, "pc": socket.gethostname(), "now": time.time(),
                "paused": bool(getattr(e, "paused", False)), "dnd": bool(self.settings.get("notify.dnd")),
                "control": bool(self.settings.get("companion.control")) and e is not None,
                "checking": e is not None, "recording": sorted(self._recording())}

    # ---- pages ---------------------------------------------------------------------------------
    def home(self) -> dict:
        now = time.time()
        accs = self.db.accounts()
        rec = self._recording()
        posts = self.db.one("SELECT COUNT(*) n FROM posts WHERE seen_ts>=? AND COALESCE(baseline,0)=0", (now - 7 * 86400,))["n"]
        return {"state": self.state(), "live": [self._account(a, rec) for a in accs if a.get("is_live")],
                "tiles": [{"label": "Accounts watched", "value": len([a for a in accs if a.get("enabled")]), "go": "accounts"},
                          {"label": "Live right now", "value": len([a for a in accs if a.get("is_live")]), "go": "home"},
                          {"label": "New posts · 7 days", "value": posts, "go": "activity"},
                          {"label": "Events · 24 hours", "value": self.db.count_events(now - 86400), "go": "activity"}],
                "recent": [self._event(r) for r in self.db.events(limit=25)]}

    def accounts(self) -> dict:
        rec = self._recording()
        rows = [self._account(a, rec) for a in self.db.accounts()]
        rows.sort(key=lambda a: (not a["live"], (a["name"] or "").lower()))
        return {"accounts": rows, "state": self.state()}

    def account(self, account_id: int, days: float = 30) -> dict | None:
        a = self.db.account(int(account_id))
        if not a:
            return None
        since = 0 if not days else time.time() - days * 86400
        hist = [[r["ts"], r["followers"]] for r in self.db.history(a["id"], since) if r["followers"] is not None]
        posts = []
        for p in self.db.posts(a["id"], limit=int(self._get(a, "posts.latest_count") or 12) * 4):
            p = dict(p)
            f = p.get("file_path") or ""
            posts.append({"id": p["id"], "title": p.get("title") or "", "ts": p.get("created_ts") or p.get("seen_ts"), "kind": p.get("kind") or "",
                          "views": p.get("views"), "likes": p.get("likes"), "url": p.get("url") or "", "duration": p.get("duration"),
                          "thumb": f"/media/thumb/{a['id']}/{urllib.parse.quote(str(p['id']))}" if p.get("thumb_path") and Path(p["thumb_path"]).is_file() else "",
                          "video": f"/media/post/{a['id']}/{urllib.parse.quote(str(p['id']))}" if f and Path(f).is_file() and Path(f).suffix.lower() in PLAYS_ON_A_PHONE else ""})
        return {"account": self._account(a), "history": thin(hist), "posts": posts, "lives": self.lives(a["id"], 12)["lives"],
                "switches": {"enabled": bool(a.get("enabled")), "notify.enabled": bool(self._get(a, "notify.enabled")),
                             "live.auto_record": bool(self._get(a, "live.auto_record"))},
                "state": self.state()}

    def _summary(self, b: dict, a: dict) -> dict:
        end = time.time() if b.get("open") else b["end"]
        return {"key": b["key"], "account_id": b.get("account_id"), "handle": b.get("handle") or "", "name": b.get("nickname") or b.get("handle") or "",
                "title": b.get("title") or "", "start": b["start"], "end": end, "open": bool(b.get("open")), "duration": max(0.0, end - b["start"]),
                "diamonds": a.get("diamonds", 0), "gifts": a.get("gifts", 0), "gifters": a.get("gifters", 0), "comments": a.get("comments", 0),
                "follows": a.get("follows", 0), "likes": a.get("likes", 0), "peak": a.get("peak_viewers"), "avg": a.get("avg_viewers"),
                "recorded": bool(self._parts(b))}

    def _parts(self, b: dict) -> list[dict]:
        from .recorder import safe_name
        try:
            return replay.find_recordings(self.dp.recordings / safe_name(b.get("handle") or ""), b["start"],
                                          time.time() if b.get("open") else b["end"], b.get("recordings") or [])
        except OSError:
            return []

    def lives(self, account_id: int | None = None, limit: int = 40) -> dict:
        out = []
        for b in hostdata.grouped(self.db, int(account_id) if account_id else None)[:max(1, int(limit))]:
            try:
                a, _ev = hostdata.load_broadcast(b)
            except Exception:  # noqa: BLE001 - one unreadable chat log must not hide the rest
                a = {}
            out.append(self._summary(b, a))
        return {"lives": out}

    def _find(self, key: str) -> dict | None:
        try:
            aid = int(str(key).split(":", 1)[0])
        except ValueError:
            return None
        return next((b for b in hostdata.grouped(self.db, aid) if b["key"] == key), None)

    def live(self, key: str) -> dict | None:
        b = self._find(key)
        if not b:
            return None
        a, _ev = hostdata.load_broadcast(b)
        acc = self.db.account(b.get("account_id")) or {}
        rate, sym = self._money(acc)
        parts = []
        for i, r in enumerate(self._parts(b)):
            p = Path(r["path"])
            try:
                size = p.stat().st_size
            except OSError:
                continue
            parts.append({"n": i, "at": max(0.0, r["start"] - b["start"]), "name": p.name, "size": size,
                          "plays": p.suffix.lower() in PLAYS_ON_A_PHONE, "url": f"/media/rec/{urllib.parse.quote(b['key'], safe='')}/{i}"})

        def board(rows: list[dict], n: int = 100) -> list[dict]:
            return [self._person(r) | {"diamonds": r.get("diamonds", 0), "gifts": r.get("gifts", 0), "comments": r.get("comments", 0)} for r in rows[:n]]
        series = thin([[s["t"] - b["start"], s.get("viewers"), s.get("diamonds", 0), s.get("comments", 0)] for s in a.get("series", [])], 200)
        return {"live": self._summary(b, a), "account": self._account(acc) if acc else None, "parts": parts,
                "money": views.money(a.get("diamonds", 0), rate, sym), "gifters": board(a.get("top_gifters", [])),
                "chatters": board(a.get("top_chatters", []), 30),
                "guests": [{"handle": g.get("handle") or "", "name": g.get("nickname") or g.get("handle") or "Guest",
                            "at": g["first"] - b["start"], "stayed": max(0.0, g["last"] - g["first"])} for g in a.get("guests", [])],
                "moments": [{"at": h["ts"] - b["start"], "kind": h["kind"], "label": h["label"], "detail": h.get("detail") or ""} for h in a.get("highlights", [])],
                "series": series}

    def timeline(self, key: str, start: int = 0, count: int = 3000) -> dict | None:
        """The live's chat, gifts, follows, guests and battles in time order, packed small:
        each row is [seconds from the start, kind letter, who, text, diamonds, user id]."""
        b = self._find(key)
        if not b:
            return None
        _a, ev = hostdata.load_broadcast(b)
        sig = (len(ev), b.get("end"), b.get("open"))
        hit = self._tl.get(key)
        if not hit or hit[0] != sig:
            items = replay.build_timeline(ev, b["start"])
            rows = [[round(it["pos"], 1), KIND_CODE.get(it["kind"], "c"), replay.name_of(it["user"]) if (it["user"].get("id") or it["user"].get("handle") or it["user"].get("nickname")) else "",
                     it["text"], it["diamonds"], it["user"].get("id") or ""] for it in items]
            self._tl = {key: (sig, rows)}                 # one live at a time is kept
            hit = self._tl[key]
        rows = hit[1]
        start, count = max(0, int(start)), max(1, min(5000, int(count)))
        return {"total": len(rows), "start": start, "rows": rows[start:start + count]}

    def now(self, handle: str) -> dict | None:
        """A live in progress: the numbers so far, the leaders and the latest chat."""
        handle = normalize_handle(handle)
        acc = self.db.account(handle=handle)
        if not acc:
            return None
        s = self._connected().get(handle)
        out: dict[str, Any] = {"account": self._account(acc), "connected": bool(s is not None and s.connected), "state": self.state()}
        if s is None:
            return out
        st = s.stats
        rate, sym = self._money(acc)
        lead = [self._person(st.gifter_info.get(uid) or {"id": uid}) | {"diamonds": int(d)} for uid, d in st.gifters.most_common(20)]
        out.update({"title": s.title or acc.get("live_title") or "", "started": st.started, "viewers": st.viewers, "peak": st.peak,
                    "likes": st.likes, "comments": st.comments, "gifts": st.gifts, "diamonds": st.diamonds, "follows": st.follows,
                    "shares": st.shares, "money": views.money(st.diamonds, rate, sym), "gifters": lead, "chat": self._tail(getattr(s, "chatlog", "") or "")})
        return out

    @staticmethod
    def _tail(path: str, size: int = 96_000, keep: int = 80) -> list[list]:
        """The last lines of a chat log, as timeline rows with the time of day in place of the position."""
        out: list[list] = []
        try:
            with open(path, "rb") as f:
                f.seek(0, 2)
                end = f.tell()
                f.seek(max(0, end - size))
                lines = f.read().decode("utf-8", "replace").splitlines()[1 if end > size else 0:]
        except OSError:
            return out
        for ln in lines:
            try:
                e = json.loads(ln)
            except ValueError:
                continue
            t = e.get("t")
            u = e.get("user") if isinstance(e.get("user"), dict) else {}
            who = (u.get("nickname") or "").strip() or (("@" + u["handle"]) if u.get("handle") else "")
            if t == "comment":
                out.append([e.get("ts"), "c", who, str(e.get("text") or ""), 0, str(u.get("id") or "")])
            elif t == "gift":
                out.append([e.get("ts"), "g", who, f"{e.get('gift') or 'Gift'} ×{int(e.get('count') or 1)}", int(e.get("diamonds") or 0), str(u.get("id") or "")])
            elif t == "follow":
                out.append([e.get("ts"), "f", who, "followed", 0, str(u.get("id") or "")])
        return out[-keep:]

    def insight(self, tab: str, account_id: int | None, period: str = "30") -> dict:
        acc = self.db.account(int(account_id)) if account_id else None
        if not acc:
            accs = self.db.accounts()
            acc = accs[0] if accs else None
        if not acc:
            return {"view": None, "empty": "Add an account on your PC first."}
        aid, now = acc["id"], time.time()
        rate, sym = self._money(acc)
        if period not in dict(PERIODS):
            period = "30"
        start, end = views.period_range(period, now)
        everything = hostdata.broadcasts(self.db, aid)
        hb = views.within(everything, start, end)
        pr = views.previous_range(period, now)
        prev = views.within(everything, *pr) if pr else None
        try:
            if tab == "goals":
                ms = views.month_start(now)
                hist = [r["followers"] for r in self.db.history(aid, ms) if r["followers"]]
                v = views.goals(views.within(everything, ms, now), int(self._get(acc, "goals.diamonds_month") or 0),
                                int(self._get(acc, "goals.followers_month") or 0), hist[-1] - hist[0] if len(hist) >= 2 else None, now, rate, sym)
            elif tab == "gifting":
                accs = {a["handle"]: a for a in self.db.accounts()}
                by = {h: views.within(hostdata.broadcasts(self.db, a["id"]), start, end) for h, a in accs.items()}
                v = views.gifting(by, acc["handle"], start, end, lambda h: self._money(accs.get(h)), None, "")
            elif tab == "topics":
                v = views.chat_topics(hb, prev)
            elif tab == "length":
                v = views.length_curve(hb, 10, int(self.settings.get("analytics.length_min_lives") or 2))
            else:
                fn = {"lifecycle": views.lifecycle, "winback": views.win_back, "timing": views.gift_timing, "battles": views.battle_economics,
                      "repeat": views.repeat, "funnel": views.funnel, "cohorts": views.cohorts, "quality": views.follower_quality}.get(tab)
                v = fn(hb) if fn else views.overview(hb, prev, rate, sym)
        except Exception as e:  # noqa: BLE001 - a view that cannot be worked out is said, not hidden
            log.exception("companion insight %s", tab)
            return {"view": None, "empty": f"This view could not be worked out ({type(e).__name__})."}
        return {"view": view_json(v), "account": self._account(acc), "lives": len(hb), "empty": "" if not v.empty else "No lives in this period yet."}

    def people(self, account_id: int, period: str = "all", limit: int = 200) -> dict | None:
        acc = self.db.account(int(account_id))
        if not acc:
            return None
        start, end = views.period_range(period if period in dict(PERIODS) else "all", time.time())
        hb = views.within(hostdata.broadcasts(self.db, acc["id"]), start, end)
        rate, sym = self._money(acc)
        rows = [self._person(r) | {"diamonds": r["diamonds"], "gifts": r["gifts"], "comments": r["comments"], "lives": r["lives"],
                                   "first": r["first"], "last": r["last"], "followed": bool(r.get("followed")),
                                   "money": views.money(r["diamonds"], rate, sym) if r["diamonds"] else ""}
                for r in ins.supporters([b["events"] for b in hb])[:max(1, int(limit))]]
        return {"people": rows, "lives": len(hb), "account": self._account(acc)}

    def person(self, account_id: int, user_id: str) -> dict | None:
        acc = self.db.account(int(account_id))
        if not acc or not user_id:
            return None
        rate, sym = self._money(acc)
        lives, said, who, total, gifts = [], [], None, 0, 0
        for b in hostdata.broadcasts(self.db, acc["id"]):
            d = c = g = 0
            for e in b["events"]:
                u = e.get("user") if isinstance(e.get("user"), dict) else {}
                if str(u.get("id") or "") != user_id:
                    continue
                who = u
                if e.get("t") == "gift":
                    d += int(e.get("diamonds") or 0)
                    g += int(e.get("count") or 1)
                    said.append([e["ts"], "g", f"{e.get('gift') or 'Gift'} ×{int(e.get('count') or 1)}", int(e.get("diamonds") or 0)])
                elif e.get("t") == "comment":
                    c += 1
                    said.append([e["ts"], "c", str(e.get("text") or ""), 0])
            if d or c:
                lives.append({"key": b["key"], "start": b["start"], "title": b["title"], "diamonds": d, "gifts": g, "comments": c})
                total += d
                gifts += g
        if who is None:
            return None
        return {"person": self._person(who), "diamonds": total, "gifts": gifts, "money": views.money(total, rate, sym) if total else "",
                "lives": lives[::-1], "said": said[-60:][::-1], "tiktok": f"https://www.tiktok.com/@{who['handle']}" if who.get("handle") else ""}

    def activity(self, kinds: str = "", q: str = "", before: float = 0, account_id: int | None = None, limit: int = 60) -> dict:
        ks = [k for k in (kinds or "").split(",") if k]
        rows = [self._event(r) for r in self.db.events(ks or None, int(account_id) if account_id else None, (q or "")[:80], 0, 2000)]
        if before:
            rows = [r for r in rows if r["ts"] < float(before)]
        kinds_seen = sorted({r["kind"] for r in rows}) if not ks and not before else []
        return {"events": rows[:max(1, min(200, int(limit)))], "more": len(rows) > limit, "kinds": kinds_seen}

    def search(self, q: str) -> dict:
        q = (q or "").strip()[:60]
        if len(q) < 2:
            return {"accounts": [], "people": [], "events": []}
        like = f"%{q}%"
        accs = [self._account(a) for a in self.db.accounts() if q.lower() in (a["handle"] + " " + (a.get("nickname") or "")).lower()]
        ppl = [self._person({"id": r["user_id"], "handle": r["handle"], "nickname": r["nickname"]})
               for r in self.db.q("SELECT user_id, handle, nickname FROM users_cache WHERE handle LIKE ? OR nickname LIKE ? ORDER BY last_seen DESC LIMIT 30", (like, like))]
        return {"accounts": accs, "people": ppl, "events": [self._event(r) for r in self.db.events(search=q, limit=30)]}

    def storage(self) -> dict:
        rows = []
        for label, folder in (("Recordings", self.dp.recordings), ("Saved posts", self.dp.downloads), ("Chat logs", self.dp.chatlogs),
                              ("Clips", self.dp.clips), ("Exports", self.dp.exports), ("Screenshots", self.dp.screenshots)):
            n, size = paths.folder_stats([folder]) if Path(folder).is_dir() else (0, 0)
            rows.append({"label": label, "files": n, "bytes": size})
        try:
            du = shutil.disk_usage(self.dp.root)
            disk = {"free": du.free, "total": du.total}
        except OSError:
            disk = None
        return {"folders": rows, "disk": disk}

    # ---- what the phone may change -------------------------------------------------------------
    def do(self, action: str, args: dict) -> dict:
        e = self.engine
        if not self.settings.get("companion.control"):
            return {"ok": False, "error": "Control from the phone is switched off in the app's settings."}
        if e is None:
            return {"ok": False, "error": "The app is not checking accounts right now."}
        try:
            if action == "pause":
                e.set_paused(bool(args.get("on")))
            elif action == "dnd":
                self.settings.set("notify.dnd", bool(args.get("on")))
                e.state_changed.emit()
            elif action == "check":
                e.check_now(int(args["account_id"]) if args.get("account_id") else None)
            elif action == "record":
                acc = self.db.account(handle=normalize_handle(str(args.get("handle") or "")))
                if not acc:
                    return {"ok": False, "error": "That account is not on the list."}
                e.toggle_recording(acc["handle"])
            elif action == "mark":
                at = e.mark_moment(normalize_handle(str(args.get("handle") or "")), str(args.get("note") or "")[:200])
                if at is None:
                    return {"ok": False, "error": "That live is not connected, so the moment could not be marked."}
                return {"ok": True, "at": at}
            elif action == "add":
                h = normalize_handle(str(args.get("handle") or ""))
                if not HANDLE_OK.match(h):
                    return {"ok": False, "error": "That does not look like a TikTok username."}
                if self.db.account(handle=h):
                    return {"ok": False, "error": f"@{h} is already on the list."}
                aid = self.db.add_account(h)
                e.accounts_changed.emit()
                return {"ok": True, "account_id": aid}
            elif action == "set":
                acc = self.db.account(int(args.get("account_id") or 0))
                key, on = str(args.get("key") or ""), bool(args.get("on"))
                if not acc or key not in ("enabled", "notify.enabled", "live.auto_record"):
                    return {"ok": False, "error": "That cannot be changed from the phone."}
                if key == "enabled":
                    self.db.update_account(acc["id"], enabled=1 if on else 0)
                else:
                    o = dict(acc.get("overrides") or {})
                    o[key] = on
                    self.db.update_account(acc["id"], overrides=o)
                e.accounts_changed.emit()
            elif action == "download":
                e.download_post(int(args["account_id"]), str(args["post_id"]))
            else:
                return {"ok": False, "error": "The app does not know that request."}
        except Exception as ex:  # noqa: BLE001
            log.exception("companion action %s", action)
            return {"ok": False, "error": f"{type(ex).__name__}: {ex}"[:200]}
        self.push({"type": "refresh"})
        return {"ok": True}

    # ---- files, found from the database and never from a path the phone sends -------------------
    def media(self, kind: str, a: str, b: str = "") -> Path | None:
        p: str | Path | None = None
        try:
            if kind == "avatar" and a == "a":
                acc = self.db.account(int(b))
                p = acc.get("avatar_path") if acc else None
                ok = IMAGE_EXT
            elif kind == "avatar" and a == "u":
                p = self.dp.viewer_pic(b)
                ok = IMAGE_EXT
            elif kind in ("thumb", "post"):
                row = self.db.one("SELECT thumb_path, file_path FROM posts WHERE account_id=? AND id=?", (int(a), b))
                p = (row["thumb_path"] if kind == "thumb" else row["file_path"]) if row else None
                ok = IMAGE_EXT if kind == "thumb" else VIDEO_EXT
            elif kind == "rec":
                live = self._find(a)
                parts = self._parts(live) if live else []
                p = parts[int(b)]["path"] if 0 <= int(b) < len(parts) else None
                ok = VIDEO_EXT
            else:
                return None
        except (ValueError, TypeError, IndexError):
            return None
        if not p:
            return None
        p = Path(p)
        return p if p.suffix.lower() in ok and p.is_file() else None

    # ---- telling open phones that something changed ---------------------------------------------
    def listen(self) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=100)
        with self._lock:
            self._listeners.append(q)
        return q

    def unlisten(self, q: queue.Queue) -> None:
        with self._lock:
            if q in self._listeners:
                self._listeners.remove(q)

    def push(self, ev: dict) -> None:
        with self._lock:
            for q in self._listeners:
                try:
                    q.put_nowait(ev)
                except queue.Full:
                    pass


UNPAIRED = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TT HostKit</title><style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0b0d12;color:#fff;
font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif}main{max-width:340px;padding:32px;text-align:center}
img{width:84px;height:84px;border-radius:22px}h1{font-size:24px;margin:20px 0 10px}p{color:#aab;line-height:1.5;font-size:16px}
b{color:#fff}</style></head><body><main><img src="/icon.png" alt=""><h1>Pair this phone</h1>
<p>__WHY__</p><p>On your PC open <b>TT HostKit</b>, go to <b>Settings</b>, then <b>Phone app</b>, and scan the code with this phone's camera.</p>
</main></body></html>"""


class CompanionServer:
    """The web server. One thread per request; the app's own work is never held up by a phone."""

    def __init__(self, port: int, api: Api, token: str, host: str = "0.0.0.0"):  # noqa: S104 - the local network is the point
        self.port, self.api, self.token, self.host = int(port), api, token, host
        self.lock = Lockout()
        self.httpd: ThreadingHTTPServer | None = None
        self.error = ""

    def start(self) -> bool:
        outer = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_a):
                pass

            # -- answers --------------------------------------------------------------------
            def _send(self, code: int, kind: str, body: bytes, extra: dict | None = None, cache: str = "no-store") -> None:
                if len(body) > 1200 and "gzip" in (self.headers.get("Accept-Encoding") or "") and kind.split(";")[0] in (
                        "application/json", "text/html", "text/css", "text/javascript"):
                    body = gzip.compress(body, 5)
                    extra = {**(extra or {}), "Content-Encoding": "gzip"}
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", cache)
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Referrer-Policy", "no-referrer")
                self.send_header("X-Frame-Options", "DENY")
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(body)

            def _json(self, data, code: int = 200) -> None:
                if data is None:
                    code, data = 404, {"error": "Not found"}
                self._send(code, "application/json", json.dumps(data, separators=(",", ":")).encode())

            def _paired(self) -> bool:
                for part in (self.headers.get("Cookie") or "").split(";"):
                    k, _, v = part.strip().partition("=")
                    if k == COOKIE and outer.token and hmac.compare_digest(v.encode(), outer.token.encode()):
                        return True
                return False

            def _unpaired(self, why: str, code: int = 401) -> None:
                if self.path.startswith("/api/"):
                    self._json({"error": "unpaired"}, code)
                else:
                    self._send(code, "text/html; charset=utf-8", UNPAIRED.replace("__WHY__", why).encode())

            def _file(self, p: Path, cache: str = "private, max-age=86400") -> None:
                """A file, whole or the part a player asks for."""
                size = p.stat().st_size
                kind = TYPES.get(p.suffix.lower(), "application/octet-stream")
                start, end, code = 0, size - 1, 200
                m = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range") or "")
                if m and (m.group(1) or m.group(2)):
                    if m.group(1):
                        start = int(m.group(1))
                        end = min(size - 1, int(m.group(2))) if m.group(2) else size - 1
                    else:
                        start = max(0, size - int(m.group(2)))
                    if start > end or start >= size:
                        self.send_response(416)
                        self.send_header("Content-Range", f"bytes */{size}")
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return
                    code = 206
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(end - start + 1))
                self.send_header("Cache-Control", cache)
                self.send_header("X-Content-Type-Options", "nosniff")
                if code == 206:
                    self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                self.end_headers()
                if self.command == "HEAD":
                    return
                with open(p, "rb") as f:
                    f.seek(start)
                    left = end - start + 1
                    while left > 0:
                        chunk = f.read(min(262144, left))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        left -= len(chunk)

            # -- requests -------------------------------------------------------------------
            def do_HEAD(self):  # noqa: N802
                self.do_GET()

            def do_GET(self):  # noqa: N802
                try:
                    self._get()
                except (BrokenPipeError, ConnectionError, TimeoutError):
                    pass
                except Exception:  # noqa: BLE001 - one bad request must not stop the server
                    log.exception("companion request %s", self.path.split("?")[0])
                    try:
                        self._json({"error": "The app could not answer that."}, 500)
                    except Exception:  # noqa: BLE001
                        pass

            def _get(self) -> None:
                url = urllib.parse.urlsplit(self.path)
                path = urllib.parse.unquote(url.path)
                q = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
                who = self.client_address[0]
                if path == "/icon.png":
                    return self._file(paths.ASSETS_DIR / "app_512.png")
                if path == "/manifest.webmanifest":
                    return self._send(200, TYPES[".webmanifest"], (WEB / "manifest.webmanifest").read_bytes(), cache="max-age=3600")
                if path == "/pair":
                    if outer.lock.blocked(who):
                        return self._unpaired("Too many wrong tries from this phone. Wait ten minutes, then scan the code again.", 429)
                    if outer.token and hmac.compare_digest((q.get("k") or "").encode(), outer.token.encode()):
                        self.send_response(302)
                        self.send_header("Location", "/")
                        self.send_header("Set-Cookie", f"{COOKIE}={outer.token}; Path=/; Max-Age=31536000; HttpOnly; SameSite=Strict")
                        self.send_header("Content-Length", "0")
                        self.send_header("Cache-Control", "no-store")
                        self.end_headers()
                        return None
                    outer.lock.wrong(who)
                    return self._unpaired("That code is no longer valid.")
                if not self._paired():
                    return self._unpaired("This phone is not paired with the app yet.")
                api = outer.api
                seg = [s for s in path.split("/") if s]
                if not seg or path == "/index.html":
                    return self._send(200, TYPES[".html"], (WEB / "index.html").read_bytes())
                if len(seg) == 1 and seg[0] in ("app.js", "app.css"):
                    return self._send(200, TYPES[Path(seg[0]).suffix], (WEB / seg[0]).read_bytes(), cache="no-cache")
                if seg[0] == "media" and len(seg) in (3, 4):
                    p = api.media(seg[1], seg[2], seg[3] if len(seg) == 4 else "")
                    return self._file(p) if p else self._send(404, "text/plain", b"not found")
                if seg[0] != "api" or len(seg) < 2:
                    return self._send(404, "text/plain", b"not found")
                name, rest = seg[1], seg[2:]
                num = lambda k, d=0: float(q.get(k) or d)  # noqa: E731
                if name == "stream":
                    return self._stream()
                if name == "meta":
                    return self._json({"state": api.state(), "insights": INSIGHTS, "periods": PERIODS})
                if name == "home":
                    return self._json(api.home())
                if name == "accounts":
                    return self._json(api.accounts())
                if name == "account" and rest:
                    return self._json(api.account(int(rest[0]), num("days", 30)))
                if name == "lives":
                    return self._json(api.lives(int(q["account"]) if q.get("account") else None, int(num("limit", 40))))
                if name == "live" and len(rest) == 1:
                    return self._json(api.live(rest[0]))
                if name == "live" and len(rest) == 2 and rest[1] == "timeline":
                    return self._json(api.timeline(rest[0], int(num("start")), int(num("count", 3000))))
                if name == "now" and rest:
                    return self._json(api.now(rest[0]))
                if name == "insight" and rest:
                    return self._json(api.insight(rest[0], int(q["account"]) if q.get("account") else None, q.get("period") or "30"))
                if name == "people" and rest:
                    return self._json(api.people(int(rest[0]), q.get("period") or "all"))
                if name == "person" and len(rest) == 2:
                    return self._json(api.person(int(rest[0]), rest[1]))
                if name == "activity":
                    return self._json(api.activity(q.get("kinds") or "", q.get("q") or "", num("before"), int(q["account"]) if q.get("account") else None))
                if name == "search":
                    return self._json(api.search(q.get("q") or ""))
                if name == "storage":
                    return self._json(api.storage())
                return self._json(None)

            def do_POST(self):  # noqa: N802
                try:
                    n = int(self.headers.get("Content-Length") or 0)
                    if n > 20000:
                        self.close_connection = True
                        return self._json({"error": "too long"}, 413)
                    raw = self.rfile.read(n)                    # read even when refusing, so the connection stays usable
                    if not self._paired():
                        return self._json({"error": "unpaired"}, 401)
                    # a header another website cannot add to a request it sends from the phone's browser
                    if self.headers.get("X-TTHK") != "1" or "application/json" not in (self.headers.get("Content-Type") or ""):
                        return self._json({"error": "refused"}, 403)
                    body = json.loads(raw or b"{}")
                    path = self.path.split("?")[0]
                    if path == "/api/do" and isinstance(body, dict):
                        return self._json(outer.api.do(str(body.get("action") or ""), body))
                    if path == "/api/forget":
                        self.send_response(200)
                        self.send_header("Set-Cookie", f"{COOKIE}=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict")
                        self.send_header("Content-Type", "application/json")
                        self.send_header("Content-Length", "11")
                        self.end_headers()
                        self.wfile.write(b'{"ok":true}')
                        return None
                    return self._json(None)
                except (BrokenPipeError, ConnectionError, TimeoutError):
                    return None
                except (ValueError, TypeError):
                    return self._json({"error": "That request could not be read."}, 400)
                except Exception:  # noqa: BLE001
                    log.exception("companion post")
                    return self._json({"error": "The app could not do that."}, 500)

            def _stream(self) -> None:
                q = outer.api.listen()
                try:
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream")
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.close_connection = True
                    while True:
                        try:
                            ev = q.get(timeout=20)
                            self.wfile.write(f"data: {json.dumps(ev)}\n\n".encode())
                        except queue.Empty:
                            self.wfile.write(b": still here\n\n")
                        self.wfile.flush()
                except (BrokenPipeError, ConnectionError, OSError):
                    pass
                finally:
                    outer.api.unlisten(q)

        try:
            self.httpd = ThreadingHTTPServer((self.host, self.port), H)
        except OSError as e:
            self.error = str(e)
            log.warning("the phone companion could not start on port %s: %s", self.port, e)
            return False
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, name="companion", daemon=True).start()
        log.info("phone companion on port %s", self.port)
        return True

    def stop(self) -> None:
        if self.httpd is not None:
            try:
                self.httpd.shutdown()
                self.httpd.server_close()
            except Exception:  # noqa: BLE001
                pass
            self.httpd = None
