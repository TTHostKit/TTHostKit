"""The phone companion: a web app this PC serves to phones on the same network.

A phone that has been paired (by scanning the code in Settings, which carries a secret key) can
see what the app has saved: who is live, alerts, lives with their chat and gifts, recordings to
play back, gifters, analytics. If control is allowed in the settings it can also pause checking,
check now, start or stop a recording, mark a moment, add an account and switch an account's
watching, alerts and auto-recording on or off. It cannot delete anything.

Who is on the other end: the key in Settings is the owner's, with full access. The owner can add people
(team.py), each with a name, a key of their own and an access level: "full", or "view" which may read and
change nothing. A change is refused here, on the PC, whatever the page on the phone shows.

Safety, in the order a request meets it:
- off unless switched on in the settings;
- every address except the pairing page and the app's icon needs a key, held in a cookie the
  page's own scripts cannot read; ten wrong keys from one address lock that address out for a while;
- the key is looked up again on every request, so a person who was removed, or whose link was made anew,
  is cut off at once;
- a change needs full access (POSTS says which address needs what; one that is not listed needs full access);
- changes need a header that only the companion's own page sends, so another website open on the
  phone cannot make them;
- files are never asked for by path: the phone names a live, a post or a person, and the path
  comes from this PC's own database.

Nothing leaves the local network: the phone talks to this PC only. No Qt in this file."""
from __future__ import annotations

import gzip
import hashlib
import hmac
import html
import ipaddress
import json
import logging
import math
import queue
import re
import secrets
import shutil
import os
import socket
import threading
import time
import urllib.parse
import weakref
from dataclasses import asdict, is_dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from . import APP_NAME, __version__, cells, hostdata, i18n, notes, paths, postintel, replay, team as teams, views
from . import insights as _ins
from .db import SEARCH_NEWEST, normalize_handle
from .i18n import N_, tr

log = logging.getLogger("tthostkit.companion")

WEB = Path(__file__).resolve().parent / "companion_web"
STORAGE_KEEP = 60.0  # seconds the storage page's totals are reused
COOKIE = "tthk"
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
VIDEO_EXT = {".mp4", ".mov", ".webm", ".m4v", ".mkv", ".ts"}
PLAYS_ON_A_PHONE = {".mp4", ".mov", ".webm", ".m4v"}
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".json": "application/json", ".webmanifest": "application/manifest+json", ".png": "image/png", ".jpg": "image/jpeg",
         ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml", ".mp4": "video/mp4",
         ".m4v": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm", ".mkv": "video/x-matroska", ".ts": "video/mp2t"}
HANDLE_OK = re.compile(r"^[a-z0-9_][a-z0-9._]{0,28}[a-z0-9_]$")   # what TikTok allows: no dot at either end
# the names are shown by the phone: translated when they are sent (Api.meta), the keys never
INSIGHTS = [("overview", N_("Overview")), ("goals", N_("Goals")), ("gifting", N_("Gifting")), ("lifecycle", N_("Supporters")),
            ("winback", N_("Win back")),
            ("timing", N_("Gift timing")), ("battles", N_("Battles")), ("repeat", N_("What works")), ("length", N_("Best length")),
            ("funnel", N_("Funnel")), ("cohorts", N_("Returning")), ("quality", N_("Followers")), ("topics", N_("Chat topics")),
            ("postscore", N_("Posts")), ("postgrowth", N_("Post growth")), ("posttimes", N_("Best time to post")),
            ("thanks", N_("Thank-you list")), ("income", N_("Income by month")), ("studio", N_("From TikTok Studio"))]
PERIODS = [(k, v) for k, v in views.PERIODS if k != "custom"]
KIND_CODE = {"comment": "c", "gift": "g", "follow": "f", "guest": "u", "battle": "b"}
# Everything a phone can ask to be changed. Each POST address, and who may send it: "full" = people with full
# access; "notes" = those, and view-only people when the setting allows it; "any" = anyone paired (forgetting
# your own phone changes nothing on the PC). An address that is not here is treated as a change: full access.
ACTIONS = ("pause", "dnd", "check", "record", "mark", "add", "set", "download")
POSTS = {"/api/do": "full", "/api/note": "notes", "/api/handover": "notes", "/api/forget": "any"}
NOTE_KEY_OK = re.compile(r"^[A-Za-z0-9._@-]{1,80}$")   # a viewer's id, or their username when there is no id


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


def local_peer(address: str) -> bool:
    """True for an address on this PC or on a home or office network. The server listens on every network card,
    so this is what keeps it to the local network: a caller from the internet, or from the far side of a VPN, is
    refused whatever key it holds."""
    try:
        ip = ipaddress.ip_address(address.split("%")[0])
    except ValueError:
        return False
    if getattr(ip, "ipv4_mapped", None):
        ip = ip.ipv4_mapped
    return ip.is_loopback or ip.is_link_local or (ip.is_private and not ip.is_unspecified)


TOKEN_OK = re.compile(r"^[A-Za-z0-9_-]{24,128}$")


def good_token(token: str) -> bool:
    """A pairing key long enough that it cannot be guessed, in characters that are safe in a link and a cookie."""
    return bool(TOKEN_OK.match(token or ""))


def pair_url(port: int, token: str, host: str = "") -> str:
    return f"http://{host or lan_address()}:{int(port)}/pair?k={urllib.parse.quote(token)}"


HOME_TTL = 6.0   # seconds the phone's home sections are remembered
_LOCAL_PATH = re.compile(r"""\s*\((?:[A-Za-z]:[\\/]|\\\\|/)[^)]*\)|(?:[A-Za-z]:\\|\\\\)[^\s,;]+""")


def _no_paths(text: Any) -> str:
    """A sentence written for the PC's screen, without the folder on the PC it names."""
    return _LOCAL_PATH.sub("", str(text or "")).replace("  ", " ").strip()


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
            "more": [{"kind": c.kind, "label": c.label, "points": [[plain(p[0]), plain(p[1])] for p in c.points if len(p) >= 2]}
                     for c in getattr(v, "more", None) or [] if c.points],
            "tables": [{"title": s.title, "headers": list(s.headers), "rows": [[("" if c is None else str(c)) for c in r] for r in s.rows[:200]],
                        "more": max(0, len(s.rows) - 200), "kinds": _kinds(s)} for s in v.tables if s.rows],
            "tones": dict(cells.TONES),
            "actions": _phone_actions(v)}


def _kinds(s) -> dict:
    """{column: "person" | "chip" | "number" | "text"} for one table, worked out where the desktop works it out
    (cells.kinds_for), so the phone draws a column the way the PC does."""
    try:
        people = getattr(s, "people", None)
        return {str(k): v for k, v in cells.kinds_for(list(s.headers), list(s.rows), people, None, getattr(s, "kinds", None)).items()}
    except Exception:  # noqa: BLE001 - a table that cannot be read this way is drawn as plain text
        return {}


def _phone_actions(v) -> list[dict]:
    """The buttons of a view that make sense on a phone: the ones that copy a text. Saving a file to the PC and
    reading one from it (a view's "run" actions) stay on the PC."""
    out = []
    for a in getattr(v, "actions", None) or []:
        if isinstance(a, dict) and isinstance(a.get("copy"), str) and a["copy"].strip() and a.get("label"):
            out.append({"label": str(a["label"]), "tip": str(a.get("tip") or ""), "copy": a["copy"]})
    return out[:12]


APP_JS = "tthostkit/companion_web/app.js"      # as the English list names the phone page's script
_KEYS: tuple[tuple[int, int], list[str] | None] | None = None
_KEYS_LOCK = threading.Lock()


def web_keys() -> list[str] | None:
    """The catalog keys the phone's own page uses: the entries of the English list (locale/en.json) that name
    app.js among their files. Read once, and again only when that file changes. None when the list is missing,
    cannot be read or names none: the whole catalog is sent then, so the page is still translated."""
    global _KEYS
    path = i18n.LOCALE_DIR / f"{i18n.SOURCE}.json"
    try:
        st = path.stat()
    except OSError:
        return None
    sig = (st.st_mtime_ns, st.st_size)
    with _KEYS_LOCK:
        if _KEYS is not None and _KEYS[0] == sig:
            return _KEYS[1]
    keys: list[str] | None = None
    try:
        with open(path, encoding="utf-8-sig") as f:
            strings = json.load(f).get("strings")
        keys = [k for k, e in strings.items() if isinstance(e, dict) and APP_JS in (e.get("files") or ())] or None
    except (OSError, ValueError, AttributeError, TypeError, RecursionError):
        keys = None
    with _KEYS_LOCK:
        _KEYS = (sig, keys)
    return keys


def web_languages(pseudo: bool = False) -> list[dict | None]:
    """The languages a phone can choose, in the order the PC's own picker shows them (None = a line between two
    groups). English is first and is always written "English", whatever language the page is in."""
    out: list[dict | None] = []
    for lang in i18n.languages(pseudo=pseudo):
        out.append(None if lang is None else {"code": lang.code, "label": "English" if lang.code == i18n.SOURCE else lang.label})
    return out


_STATIC: dict[str, tuple[tuple[int, int], bytes, bytes, str]] = {}
_STATIC_LOCK = threading.Lock()


def static_file(p: Path) -> tuple[bytes, bytes, str]:
    """(bytes, the same gzipped, ETag) of one of the app's own files, read and packed once and again only
    when the file changes (an update of the app replaces it)."""
    st = p.stat()
    sig = (st.st_mtime_ns, st.st_size)
    with _STATIC_LOCK:
        hit = _STATIC.get(str(p))
    if hit is not None and hit[0] == sig:
        return hit[1], hit[2], hit[3]
    raw = p.read_bytes()
    out = (sig, raw, gzip.compress(raw, 5), '"' + hashlib.sha256(raw).hexdigest()[:20] + '"')
    with _STATIC_LOCK:
        _STATIC[str(p)] = out
    return out[1], out[2], out[3]


def _by_user(events: list[dict]) -> dict[str, list[dict]]:
    """user id -> that person's lines in one live, in order. Made once per live and kept with it, so a
    person's page does not go through every line of every live."""
    out: dict[str, list[dict]] = {}
    for e in events:
        u = e.get("user")
        if isinstance(u, dict):
            uid = str(u.get("id") or "")
            if uid:
                out.setdefault(uid, []).append(e)
    return out


def thin(points: list, keep: int = 240) -> list:
    """At most `keep` points, evenly taken, always with the last one."""
    if len(points) <= keep:
        return points
    step = len(points) / keep
    out = [points[int(i * step)] for i in range(keep)]
    out[-1] = points[-1]
    return out


def _pc_name() -> str:
    """This PC's name as the phone shows it. A demo run (screenshots) gives a made-up one, so no picture
    for the documents ever carries the name of a real machine."""
    if os.environ.get("TTHOSTKIT_DEMO") or os.environ.get("TIKTOKWATCH_DEMO"):
        return "STUDIO-PC"
    return socket.gethostname()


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
        self._storage: tuple[float, dict] | None = None
        self._storage_lang = ""
        self._home: tuple[float, str, dict | None] | None = None
        self.team = teams.Team(db)
        # When the PC's language changes, what is remembered here in the old language is dropped and open phones
        # are told. The listener holds this object weakly, so it does not keep it alive.
        me = weakref.WeakMethod(self._language_changed)

        def heard(code: str) -> None:
            fn = me()
            if fn is None:
                stop()
            else:
                fn(code)
        stop = i18n.on_change(heard)

    def _language_changed(self, code: str) -> None:
        with self._lock:
            self._home = None
            self._storage = None
            self._tl = {}
        self.push({"type": "lang", "lang": code})

    # ---- the texts of the phone's own page ---------------------------------------------------------
    def meta(self) -> dict:
        """What the page asks for first: the state, and the names of the insight views and of the periods."""
        return {"state": self.state(), "insights": [[k, tr(v)] for k, v in INSIGHTS], "periods": [[k, tr(v)] for k, v in PERIODS]}

    def texts(self, lang: str = "") -> dict:
        """The phone page's own texts (i18n.web_catalog), in the PC's language, or in the one this phone asked for
        when that is a language the app has ("qps", the testing language, too). Anything else means the PC's.
        Nothing here changes the PC's language: the code is passed along, never set."""
        pc = i18n.language()
        code = pc
        want = (lang or "").strip()[:20]
        if want:
            got = i18n.normalize(want)
            if got != i18n.SOURCE or want.lower().replace("_", "-").split("-")[0] == i18n.SOURCE:
                code = got
        out = i18n.web_catalog(code, web_keys())
        out["pc"] = pc
        out["languages"] = web_languages(pseudo=i18n.PSEUDO in (code, pc))
        return out

    # ---- who is asking, and what they may do ------------------------------------------------------
    def allowed(self, who: dict | None, need: str) -> bool:
        """May this person send a POST that needs `need` (see POSTS)? Decided here, never by the page."""
        if not who:
            return False
        if need == "any" or who.get("access") == "full":
            return True
        return need == "notes" and bool(self.settings.get("companion.view_notes"))

    def state_for(self, state: dict, who: dict | None) -> dict:
        """The app's state as this person should see it: who they are, and what their access lets them do."""
        who = who or {}
        on = bool(state.get("control"))
        return {**state, "control": on and who.get("access") == "full",
                "notes": on and self.allowed(who, "notes"), "show_notes": bool(self.settings.get("companion.notes")),
                "me": {"name": who.get("name") or "", "access": who.get("access") or "view", "owner": bool(who.get("owner"))}}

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
        return {"id": uid, "handle": u.get("handle") or "", "name": (u.get("nickname") or "").strip() or (("@" + u["handle"]) if u.get("handle") else tr("A viewer")),
                "avatar": f"/media/avatar/u/{urllib.parse.quote(uid)}" if pic is not None and pic.is_file() else ""}

    @staticmethod
    def _event(r) -> dict:
        r = dict(r)
        return {"id": r["id"], "ts": r["ts"], "kind": r["kind"], "title": r.get("title") or "", "body": r.get("body") or "",
                "handle": r.get("handle") or "", "account_id": r.get("account_id"), "url": r.get("url") or ""}

    def state(self) -> dict:
        e = self.engine
        return {"app": APP_NAME, "version": __version__, "pc": _pc_name(), "now": time.time(), "lang": i18n.language(),
                "paused": bool(getattr(e, "paused", False)), "dnd": bool(self.settings.get("notify.dnd")),
                "control": bool(self.settings.get("companion.control")) and e is not None,
                "checking": e is not None, "recording": sorted(self._recording())}

    # ---- pages ---------------------------------------------------------------------------------
    def home(self) -> dict:
        """The phone's home: the same sections as the home screen on the PC (home.overview), in the order chosen
        there, with nothing that only makes sense on the PC (a local path is never sent)."""
        now = time.time()
        accs = self.db.accounts()
        rec = self._recording()
        out = {"state": self.state(), "live": [self._account(a, rec) for a in accs if a.get("is_live")],
               "recent": [self._event(r) for r in self.db.events(limit=25)], "attention": [], "sections": None}
        ov = self._overview(now)
        if ov is None:   # the home sections could not be worked out: the plain home the phone always had
            posts = self.db.one("SELECT COUNT(*) n FROM posts WHERE seen_ts>=? AND COALESCE(baseline,0)=0", (now - 7 * 86400,))["n"]
            out["tiles"] = [{"label": tr("Live right now"), "value": len(out["live"]), "go": "home"},
                            {"label": tr("New posts · 7 days"), "value": posts, "go": "activity"},
                            {"label": tr("Events · 24 hours"), "value": self.db.count_events(now - 86400), "go": "activity"}]
            return out
        where = {"live": "home", "recorded": "lives", "posts": "activity"}
        out["tiles"] = [{"label": t["label"], "value": t["value"], "note": t.get("note") or "", "go": where.get(t["id"], ""),
                         "tone": {"live": "live", "warning": "warn", "success": "good"}.get(t.get("tone"), "")} for t in ov["tiles"]]
        out["attention"] = [_no_paths(x) for x in ov["attention"]]
        by_id = {a["id"]: a for a in accs}
        out["sections"] = [sec for sec in (self._home_section(s, by_id, rec) for s in ov["sections"]) if sec]
        return out

    def _overview(self, now: float) -> dict | None:
        """home.overview, remembered for a few seconds: several phones asking at once read the folders once."""
        lang = i18n.language()                 # the sections hold text: one language's are never given out in another
        with self._lock:
            got = self._home
            if got is not None and got[1] == lang and now - got[0] < HOME_TTL:
                return got[2]
        try:
            from . import home as home_mod
            ov = home_mod.overview(self.db, self.dp, self.settings, self.engine, now=now)
        except Exception:  # noqa: BLE001 - the phone's home must open whatever happens in there
            log.exception("the home sections for the phone")
            ov = None
        with self._lock:
            self._home = (now, lang, ov)
        return ov

    def _home_section(self, s: dict, by_id: dict, rec: set[str]) -> dict | None:
        """One section of the home screen as the phone gets it. Only named fields go out: what a section holds
        for the PC alone (a file's path, an event's raw data) is not copied."""
        sid = s.get("id")
        out = {"id": sid, "title": s.get("title") or "", "summary": s.get("summary") or "", "tone": s.get("tone") or "normal"}

        def who(r: dict) -> dict:
            a = by_id.get(r.get("account_id"))
            if a is not None:
                me = self._account(a, rec)
                return {"account_id": a["id"], "handle": a["handle"], "name": me["name"], "avatar": me["avatar"]}
            h = str(r.get("handle") or "")
            return {"account_id": None, "handle": h, "name": (r.get("nickname") or "") or h, "avatar": ""}
        if sid == "live":
            return out                                   # the live cards themselves are in "live"
        if sid == "recorded":
            out["rows"] = [{**who(r), "name_of_file": str(r.get("name") or ""), "when": r.get("when") or "", "ts": r.get("ts"),
                            "size": r.get("size_text") or "", "length": r.get("length_text") or "", "now": bool(r.get("now")),
                            **self._rec_link(r)} for r in s.get("rows") or []]
            out["total"] = int(s.get("total") or 0)
            out["missed"] = [{**who(m), "when": m.get("when") or "", "ts": m.get("ts"), "kind": m.get("kind") or "",
                              "what": m.get("what") or "", "reason": _no_paths(m.get("reason") or "")} for m in s.get("missed") or []]
            out["problems"] = [_no_paths(x) for x in s.get("problems") or []]
        elif sid == "usual":
            out["rows"] = [{**who(r), "key": r.get("key") or "", "when": r.get("when") or "", "title": r.get("title") or "",
                            "compared_with": int(r.get("compared_with") or 0), "measures": plain(r.get("measures") or [])}
                           for r in s.get("rows") or []]
        elif sid == "week":
            out["rows"] = [{**who(r), "diamonds": int(r.get("diamonds") or 0), "lives": int(r.get("lives") or 0),
                            "value": r.get("value_text") or "", "take_home": r.get("take_home_text") or ""} for r in s.get("rows") or []]
            out.update(diamonds=int(s.get("diamonds") or 0), value=s.get("value_text") or "", take_home=s.get("take_home_text") or "")
        elif sid == "thanks":
            def person(x: dict) -> dict:
                return {"id": str(x.get("id") or ""), "name": x.get("name") or x.get("nickname") or "", "diamonds": int(x.get("diamonds") or 0),
                        "returning": bool(x.get("returning"))}
            out["lives"] = [{**who(lv), "key": lv.get("key") or "", "when": lv.get("when") or "", "text": lv.get("text") or "",
                             "people": [person(x) for x in lv.get("people") or []],
                             "returning": [person(x) for x in lv.get("returning") or []]} for lv in s.get("lives") or []]
            out["text"] = s.get("text") or ""
        elif sid == "disk":
            out["rows"] = [{"label": r.get("label") or "", "text": r.get("text") or "", "free": r.get("free"), "total": r.get("total"),
                            "low": bool(r.get("low")), "stops": bool(r.get("stops"))} for r in s.get("rows") or []]
            out["note"] = s.get("note") or ""
        elif sid == "trend":
            a = by_id.get(s.get("account_id"))
            out.update(points=thin([[p[0], p[1]] for p in s.get("points") or []]), followers=s.get("followers"), change=s.get("change"),
                       account=who({"account_id": a["id"]}) if a else None)
        elif sid == "activity":
            pass                                         # the rows are in "recent", as the phone draws them
        else:
            return None
        return out

    def _rec_link(self, r: dict) -> dict:
        """Where the phone plays one recording: its own address for the file, never the path on the PC."""
        try:
            from . import recstatus
            f = Path(str(r.get("path") or ""))
            if r.get("now") or f.suffix.lower() not in VIDEO_EXT:
                return {"url": "", "plays": False}
            rel = f.resolve().relative_to(Path(self.dp.recordings).resolve()).as_posix()
            token = recstatus._token(rel)
            if recstatus.shared_file(self.dp, "r", token) is None:
                return {"url": "", "plays": False}
            return {"url": f"/media/file/r/{token}", "plays": f.suffix.lower() in PLAYS_ON_A_PHONE}
        except (ValueError, OSError, RuntimeError):
            return {"url": "", "plays": False}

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
                "handover": notes.handover(self.db, a["id"]), "state": self.state()}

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
                a = hostdata.load_analysis(b)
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
        a = hostdata.load_analysis(b)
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
                "guests": [{"handle": g.get("handle") or "", "name": g.get("nickname") or g.get("handle") or tr("Guest"),
                            "at": g["first"] - b["start"], "stayed": max(0.0, g["last"] - g["first"])} for g in a.get("guests", [])],
                "moments": [{"at": h["ts"] - b["start"], "kind": h["kind"], "label": _ins.label_of(h), "detail": _ins.detail_of(h)} for h in a.get("highlights", [])],
                "series": series}

    def timeline(self, key: str, start: int = 0, count: int = 3000) -> dict | None:
        """The live's chat, gifts, follows, guests and battles in time order, packed small:
        each row is [seconds from the start, kind letter, who, text, diamonds, user id]."""
        b = self._find(key)
        if not b:
            return None
        _a, ev = hostdata.load_broadcast(b)
        sig = (len(ev), b.get("end"), b.get("open"), i18n.language())   # the rows hold text the app wrote ("followed"…)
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
                out.append([e.get("ts"), "g", who, f"{e.get('gift') or tr('Gift')} ×{int(e.get('count') or 1)}", int(e.get("diamonds") or 0), str(u.get("id") or "")])
            elif t == "follow":
                out.append([e.get("ts"), "f", who, tr("followed"), 0, str(u.get("id") or "")])   # i18n: a chat line, after the person's name: "Nova followed"
        return out[-keep:]

    def insight(self, tab: str, account_id: int | None, period: str = "30") -> dict:
        acc = self.db.account(int(account_id)) if account_id else None
        if not acc:
            accs = self.db.accounts()
            acc = accs[0] if accs else None
        if not acc:
            return {"view": None, "empty": tr("Add an account on your PC first.")}
        aid, now = acc["id"], time.time()
        rate, sym = self._money(acc)
        if period not in dict(PERIODS):
            period = "30"
        start, end = views.period_range(period, now)
        pr = views.previous_range(period, now)
        ms = views.month_start(now)
        if tab in ("thanks", "income", "studio"):  # the thank-you list, income by month, numbers imported from TikTok Studio
            from . import income
            try:
                v = income.build(tab, self.db, self.dp, self.settings, acc, now, start, end)
            except Exception as e:  # noqa: BLE001 - a view that cannot be worked out is said, not hidden
                log.exception("companion insight %s", tab)
                return {"view": None, "empty": tr("This view could not be worked out ({error}).", error=type(e).__name__)}
            return {"view": view_json(v), "account": self._account(acc), "lives": None, "empty": "" if (v.answer or not v.empty) else tr("Nothing to show yet.")}
        if tab in postintel.VIEWS:  # made from the saved posts and their view readings: no live is read
            try:
                v = postintel.build(tab, self.db.posts(aid, limit=5000), self.db.post_samples(aid), now, start, end, lambda k: self._get(acc, k))
            except Exception as e:  # noqa: BLE001 - a view that cannot be worked out is said, not hidden
                log.exception("companion insight %s", tab)
                return {"view": None, "empty": tr("This view could not be worked out ({error}).", error=type(e).__name__)}
            return {"view": view_json(v), "account": self._account(acc), "lives": None, "empty": "" if not v.empty else tr("No posts to show for this period yet.")}
        named = ("gifting", "length", "lifecycle", "winback", "timing", "battles", "repeat", "funnel", "cohorts", "quality")
        # only the lives the view looks at are read: the period's, plus the period before for the two views
        # that compare with it, or this month's for the goal. (The chat of every other live stays on disk.)
        if tab == "goals":
            spans = [(start, end), (ms, now)]
        elif tab == "gifting":
            spans = []
        else:
            spans = [(start, end)] + ([pr] if pr and tab not in named else [])
        everything = hostdata.broadcasts(self.db, aid, keep=views.in_range(*spans)) if spans else []
        hb = views.within(everything, start, end)
        prev = views.within(everything, *pr) if pr else None
        try:
            if tab == "goals":
                v = views.goals(views.within(everything, ms, now), int(self._get(acc, "goals.diamonds_month") or 0),
                                int(self._get(acc, "goals.followers_month") or 0), hostdata.followers_gained(self.db, aid, ms), now, rate, sym)
            elif tab == "gifting":
                accs = {a["handle"]: a for a in self.db.accounts()}
                # lives running at any time in the period: the view keeps only the gifts that arrived inside it
                by = {h: hostdata.broadcasts(self.db, a["id"], keep=views.touching(start, end)) for h, a in accs.items()}
                hb = views.within(by.get(acc["handle"]) or [], start, end)
                v = views.gifting(by, acc["handle"], start, end, lambda h: self._money(accs.get(h)), None, "")
            elif tab == "topics":
                v = views.chat_topics(hb, prev)
            elif tab == "length":
                v = views.length_curve(hb, 10, int(self.settings.get("analytics.length_min_lives") or 2))
            else:
                fn = {"lifecycle": views.lifecycle, "winback": views.win_back, "timing": views.gift_timing, "battles": views.battle_economics,
                      "repeat": views.repeat, "funnel": views.funnel, "cohorts": views.cohorts, "quality": views.follower_quality}.get(tab)
                v = fn(hb) if fn else views.overview(hb, prev, rate, sym)
            if tab != "goals":  # a period that reaches further back than the lives that are loaded says so
                cap = hostdata.cap_note(self.db, aid, start)
                if cap:
                    v.note = f"{v.note} {cap}".strip()
        except Exception as e:  # noqa: BLE001 - a view that cannot be worked out is said, not hidden
            log.exception("companion insight %s", tab)
            return {"view": None, "empty": tr("This view could not be worked out ({error}).", error=type(e).__name__)}
        return {"view": view_json(v), "account": self._account(acc), "lives": len(hb), "empty": "" if not v.empty else tr("No lives in this period yet.")}

    def people(self, account_id: int, period: str = "all", limit: int = 200) -> dict | None:
        acc = self.db.account(int(account_id))
        if not acc:
            return None
        start, end = views.period_range(period if period in dict(PERIODS) else "all", time.time())
        hb = hostdata.broadcasts(self.db, acc["id"], keep=views.in_range((start, end)))
        rate, sym = self._money(acc)
        noted = notes.noted(self.db) if self.settings.get("companion.notes") else set()
        rows = [self._person(r) | {"diamonds": r["diamonds"], "gifts": r["gifts"], "comments": r["comments"], "lives": r["lives"],
                                   "first": r["first"], "last": r["last"], "followed": bool(r.get("followed")),
                                   "noted": str(r.get("id") or r.get("handle") or "") in noted,
                                   "money": views.money(r["diamonds"], rate, sym) if r["diamonds"] else ""}
                for r in hostdata.supporters(hb)[:max(1, int(limit))]]
        return {"people": rows, "lives": len(hb), "account": self._account(acc)}

    def person(self, account_id: int, user_id: str) -> dict | None:
        acc = self.db.account(int(account_id))
        if not acc or not user_id:
            return None
        rate, sym = self._money(acc)
        lives, said, who, total, gifts = [], [], None, 0, 0
        for b in hostdata.broadcasts(self.db, acc["id"]):
            d = c = g = 0
            for e in hostdata.memo_of(b, "by_user", lambda b=b: _by_user(b["events"])).get(user_id, ()):
                u = e["user"]
                who = u
                if e.get("t") == "gift":
                    d += int(e.get("diamonds") or 0)
                    g += int(e.get("count") or 1)
                    said.append([e["ts"], "g", f"{e.get('gift') or tr('Gift')} ×{int(e.get('count') or 1)}", int(e.get("diamonds") or 0)])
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
                "note": notes.viewer_note(self.db, user_id) if self.settings.get("companion.notes") else None, "state": self.state(),
                "lives": lives[::-1], "said": said[-60:][::-1], "tiktok": f"https://www.tiktok.com/@{who['handle']}" if who.get("handle") else ""}

    def activity(self, kinds: str = "", q: str = "", before: float = 0, account_id: int | None = None, limit: int = 60) -> dict:
        ks = [k for k in (kinds or "").split(",") if k]
        limit = max(1, min(200, int(limit)))
        first = not ks and not before                    # the first page also says which kinds exist, for the filter chips
        aid = int(account_id) if account_id else None
        # one page is read (it used to be 2,000 rows, only to learn the kinds); a first page with search text still
        # takes its chips from what the search found, so that one reads its newest matches as before
        rows = [self._event(r) for r in self.db.events(ks or None, aid, (q or "")[:80], 0, 2000 if first and q else limit + 1,
                                                       before=float(before or 0), search_newest=SEARCH_NEWEST)]
        if not first:
            kinds_seen = []
        elif q:
            kinds_seen = sorted({r["kind"] for r in rows})
        else:
            kinds_seen = self.db.event_kinds(aid)
        return {"events": rows[:limit], "more": len(rows) > limit, "kinds": kinds_seen}

    def search(self, q: str) -> dict:
        q = (q or "").strip()[:60]
        if len(q) < 2:
            return {"accounts": [], "people": [], "events": []}
        like = f"%{q}%"
        accs = [self._account(a) for a in self.db.accounts() if q.lower() in (a["handle"] + " " + (a.get("nickname") or "")).lower()]
        ppl = [self._person({"id": r["user_id"], "handle": r["handle"], "nickname": r["nickname"]})
               for r in self.db.q("SELECT user_id, handle, nickname FROM users_cache WHERE handle LIKE ? OR nickname LIKE ? ORDER BY last_seen DESC LIMIT 30", (like, like))]
        return {"accounts": accs, "people": ppl,
                "events": [self._event(r) for r in self.db.events(search=q, limit=30, search_newest=SEARCH_NEWEST)]}

    def storage(self) -> dict:
        """How much each kind of file takes. Counting means walking every folder, so the answer is kept a minute."""
        now = time.monotonic()
        lang = i18n.language()                 # the folder names are text
        with self._lock:
            hit = self._storage
        if hit is not None and self._storage_lang == lang and 0 <= now - hit[0] < STORAGE_KEEP:
            return hit[1]
        out = self._storage_now()
        with self._lock:
            self._storage, self._storage_lang = (now, out), lang
        return out

    def _storage_now(self) -> dict:
        rows = []
        for label, folder in ((tr("Recordings"), self.dp.recordings), (tr("Saved posts"), self.dp.downloads), (tr("Chat logs"), self.dp.chatlogs),
                              (tr("Clips"), self.dp.clips), (tr("Exports"), self.dp.exports), (tr("Screenshots"), self.dp.screenshots)):
            n, size = paths.folder_stats([folder]) if Path(folder).is_dir() else (0, 0)
            rows.append({"label": label, "files": n, "bytes": size})
        try:
            du = shutil.disk_usage(self.dp.root)
            disk = {"free": du.free, "total": du.total}
        except OSError:
            disk = None
        return {"folders": rows, "disk": disk}

    # ---- notes people share (notes.py): who may write is settled before these are reached ---------
    def note_history(self, user_id: str) -> dict | None:
        if not self.settings.get("companion.notes") or not NOTE_KEY_OK.match(user_id or ""):
            return None
        return {"note": notes.viewer_note(self.db, user_id), "history": notes.viewer_history(self.db, user_id)}

    def handover_history(self, account_id: int) -> dict | None:
        if not self.db.account(int(account_id)):
            return None
        return {"note": notes.handover(self.db, account_id), "history": notes.handover_history(self.db, account_id)}

    @staticmethod
    def _base(args: dict) -> float | None:
        b = args.get("base")
        return float(b) if isinstance(b, (int, float)) and not isinstance(b, bool) and math.isfinite(b) else None

    def note(self, who: dict, args: dict) -> dict:
        """Save the note about one viewer, in the name of the person who is paired."""
        key = str(args.get("user") or "")
        if not self.settings.get("companion.control"):
            return {"ok": False, "error": tr("Control from the phone is switched off in the app's settings.")}
        if not self.settings.get("companion.notes"):
            return {"ok": False, "error": tr("Notes are kept on the PC only. That is a setting in the app.")}
        if not NOTE_KEY_OK.match(key) or not isinstance(args.get("note", ""), str):
            return {"ok": False, "error": tr("That note could not be saved.")}
        out = notes.save_viewer_note(self.db, key, args.get("note") or "", who.get("name") or "", self._base(args))
        self.push({"type": "note", "user": key, "by": who.get("name") or ""})
        return out

    def handover(self, who: dict, args: dict) -> dict:
        """Save an account's handover note, in the name of the person who is paired."""
        if not self.settings.get("companion.control"):
            return {"ok": False, "error": tr("Control from the phone is switched off in the app's settings.")}
        try:
            acc = self.db.account(int(args.get("account_id") or 0))
        except (TypeError, ValueError):
            acc = None
        if not acc or not isinstance(args.get("note", ""), str):
            return {"ok": False, "error": tr("That note could not be saved.")}
        out = notes.save_handover(self.db, acc["id"], args.get("note") or "", who.get("name") or "", self._base(args))
        self.push({"type": "handover", "account_id": acc["id"], "by": who.get("name") or ""})
        return out

    # ---- what the phone may change -------------------------------------------------------------
    def do(self, action: str, args: dict) -> dict:
        e = self.engine
        if not self.settings.get("companion.control"):
            return {"ok": False, "error": tr("Control from the phone is switched off in the app's settings.")}
        if e is None:
            return {"ok": False, "error": tr("The app is not checking accounts right now.")}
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
                    return {"ok": False, "error": tr("That account is not on the list.")}
                e.toggle_recording(acc["handle"])
            elif action == "mark":
                at = e.mark_moment(normalize_handle(str(args.get("handle") or "")), str(args.get("note") or "")[:200])
                if at is None:
                    return {"ok": False, "error": tr("That live is not connected, so the moment could not be marked.")}
                return {"ok": True, "at": at}
            elif action == "add":
                h = normalize_handle(str(args.get("handle") or ""))
                if not HANDLE_OK.match(h):
                    return {"ok": False, "error": tr("That does not look like a TikTok username.")}
                if self.db.account(handle=h):
                    return {"ok": False, "error": tr("{handle} is already on the list.", handle="@" + h)}
                aid = self.db.add_account(h)
                e.accounts_changed.emit()
                return {"ok": True, "account_id": aid}
            elif action == "set":
                acc = self.db.account(int(args.get("account_id") or 0))
                key, on = str(args.get("key") or ""), bool(args.get("on"))
                if not acc or key not in ("enabled", "notify.enabled", "live.auto_record"):
                    return {"ok": False, "error": tr("That cannot be changed from the phone.")}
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
                return {"ok": False, "error": tr("The app does not know that request.")}
        except Exception as ex:  # noqa: BLE001
            log.exception("companion action %s: %s", action, type(ex).__name__)   # the detail stays in the log, not on the phone
            return {"ok": False, "error": tr("The app could not do that. The reason is in the app's Logs page.")}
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
            elif kind == "file":   # one recording or clip sent to the phone from the PC ("Send to phone"): only ever a
                from . import recstatus   # video inside the Recordings or Clips folder, checked piece by piece there
                p = recstatus.shared_file(self.dp, a, b)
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


UNPAIRED = """<!doctype html><html lang="__LANG__"__DIR__><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TT HostKit</title><style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0b0d12;color:#fff;
font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif}main{max-width:340px;padding:32px;text-align:center}
img{width:84px;height:84px;border-radius:22px}h1{font-size:24px;margin:20px 0 10px}p{color:#aab;line-height:1.5;font-size:16px}
b{color:#fff}</style></head><body><main><img src="/icon.png" alt=""><h1>__TITLE__</h1>
<p>__WHY__</p><p>__HOW__</p>
</main></body></html>"""


def unpaired_page(why: str) -> str:
    """The page a phone gets when it is not paired, in the PC's language. `why` is a sentence of ours, shown as text."""
    how = tr("On your PC open <b>TT HostKit</b>, go to <b>Settings</b>, then <b>Phone app</b>, and scan the code with this phone's camera.")
    return (UNPAIRED.replace("__LANG__", html.escape(i18n.language(), quote=True)).replace("__DIR__", ' dir="rtl"' if i18n.is_rtl() else "")
            .replace("__TITLE__", html.escape(tr("Pair this phone"), quote=False)).replace("__HOW__", how)
            .replace("__WHY__", html.escape(why, quote=False)))


class CompanionServer:
    """The web server. One thread per request; the app's own work is never held up by a phone."""

    def __init__(self, port: int, api: Api, token: str, host: str = "0.0.0.0"):  # noqa: S104 - the local network is the point
        self.port, self.api, self.token, self.host = int(port), api, token, host
        self.lock = Lockout()
        self.httpd: ThreadingHTTPServer | None = None
        self.error = ""
        self.closing = False                                 # set by stop(): connections that are still open get nothing more

    def start(self) -> bool:
        outer = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            timeout = 30          # a caller that connects and then says nothing is dropped; the live stream writes more often than this

            def log_message(self, *_a):
                pass

            def _local(self) -> bool:
                """Refuse a caller that is not on this PC or the local network, before anything else is looked at."""
                if local_peer(self.client_address[0]):
                    return True
                self.close_connection = True
                self._send(403, "text/plain; charset=utf-8", tr("TT HostKit's phone app answers on its own network only.").encode())
                return False

            # -- answers --------------------------------------------------------------------
            def _send(self, code: int, kind: str, body: bytes, extra: dict | None = None, cache: str = "no-store") -> None:
                if len(body) > 1200 and "gzip" in (self.headers.get("Accept-Encoding") or "") and kind.split(";")[0] in (
                        "application/json", "text/html", "text/css", "text/javascript"):
                    body = gzip.compress(body, 5)
                    extra = {**(extra or {}), "Content-Encoding": "gzip"}
                self._emit(code, kind, body, extra, cache)

            def _static(self, p: Path, cache: str) -> None:
                """One of the app's own pages or scripts: read and packed once (static_file), and not sent
                again to a browser that already holds this very version (it says which with If-None-Match)."""
                raw, packed, etag = static_file(p)
                extra = {"ETag": etag, "Vary": "Accept-Encoding"}
                asked = [x.strip().removeprefix("W/") for x in (self.headers.get("If-None-Match") or "").split(",")]
                if etag in asked:
                    return self._emit(304, TYPES[p.suffix.lower()], b"", extra, cache)
                if len(raw) > 1200 and "gzip" in (self.headers.get("Accept-Encoding") or ""):
                    return self._emit(200, TYPES[p.suffix.lower()], packed, {**extra, "Content-Encoding": "gzip"}, cache)
                return self._emit(200, TYPES[p.suffix.lower()], raw, extra, cache)

            def _emit(self, code: int, kind: str, body: bytes, extra: dict | None = None, cache: str = "no-store") -> None:
                if outer.closing:
                    self.close_connection = True
                self.send_response(code)
                self.send_header("Content-Type", kind)
                if code != 304:               # "you already have it" has no body, and says nothing about one
                    self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", cache)
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Referrer-Policy", "no-referrer")
                self.send_header("X-Frame-Options", "DENY")
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                if self.command != "HEAD" and code != 304:
                    self.wfile.write(body)

            def _json(self, data, code: int = 200) -> None:
                if data is None:
                    code, data = 404, {"error": "Not found"}
                elif isinstance(data, dict) and isinstance(data.get("state"), dict):   # the state, as this person may see it
                    data = {**data, "state": outer.api.state_for(data["state"], getattr(self, "who", None))}
                self._send(code, "application/json", json.dumps(data, separators=(",", ":")).encode())

            def _who(self) -> dict | None:
                """The paired person this request comes from: the owner, someone on the list, or None. Looked up
                on every request, so a person who was removed, or given a new link, is nobody from then on."""
                if outer.closing:                # switched off, or a new key was made: a connection still open is no longer paired
                    return None
                for part in (self.headers.get("Cookie") or "").split(";"):
                    k, _, v = part.strip().partition("=")
                    if k != COOKIE:
                        continue
                    if outer.token and hmac.compare_digest(v.encode(), outer.token.encode()):
                        return dict(teams.OWNER)
                    p = outer.api.team.verify(v)
                    if p is not None:
                        outer.api.team.seen(p["id"], self.client_address[0])
                        return p
                return None

            def _paired(self) -> bool:
                self.who = self._who()
                return self.who is not None

            def _still(self) -> bool:
                """During a long answer (a video, the live stream): is the one it goes to still paired?"""
                return not outer.closing and (getattr(self, "who", None) is None or self._who() is not None)

            def _unpaired(self, why: str, code: int = 401) -> None:
                if self.path.startswith("/api/"):
                    self._json({"error": "unpaired"}, code)
                else:
                    self._send(code, "text/html; charset=utf-8", unpaired_page(why).encode())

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
                self._begun = True                 # from here an error cannot be answered: the file's bytes are already going out
                if self.command == "HEAD":
                    return
                with open(p, "rb") as f:
                    f.seek(start)
                    left, sent = end - start + 1, 0
                    while left > 0:
                        chunk = f.read(min(262144, left))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        left -= len(chunk)
                        sent += 1
                        if sent % 16 == 0 and not self._still():     # every 4 MB of a video: was this person removed meanwhile?
                            self.close_connection = True
                            break

            # -- requests -------------------------------------------------------------------
            def do_HEAD(self):  # noqa: N802
                self.do_GET()

            def do_GET(self):  # noqa: N802
                self._begun, self.who = False, None
                try:
                    if self._local():
                        self._get()
                except (BrokenPipeError, ConnectionError, TimeoutError):
                    self.close_connection = True
                except (ValueError, OverflowError, KeyError, IndexError) as e:   # a number or an address that makes no sense
                    log.info("companion: a request could not be read (%s)", type(e).__name__)
                    self._fail(400, tr("That request could not be read."))
                except Exception:  # noqa: BLE001 - one bad request must not stop the server
                    log.exception("companion request %s", self.path.split("?")[0][:80])
                    self._fail(500, tr("The app could not answer that."))

            def _fail(self, code: int, text: str) -> None:
                self.close_connection = True
                if self._begun:                      # part of a file has gone out: a second answer would corrupt it
                    return
                try:
                    self._json({"error": text}, code)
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
                    key = q.get("k") or ""
                    if not key:                       # no key offered: say how to pair, and do not count it as a wrong try
                        return self._unpaired(tr("This phone is not paired with the app yet."))
                    # The right key always pairs, so nobody can lock the owner out by sending wrong ones. The key is far
                    # too long to guess; the count below is what stops a device that keeps trying.
                    # A person's own key pairs in the same way, and is kept in the cookie as the owner's is. The count of
                    # wrong tries is per caller, so one person's old link never locks anybody else out.
                    right = bool(outer.token) and not outer.closing and hmac.compare_digest(key.encode(), outer.token.encode())
                    if not right and not outer.closing and outer.api.team.verify(key) is not None:
                        right = True
                    if not right and outer.lock.blocked(who):
                        return self._unpaired(tr("Too many wrong tries from this phone. Wait ten minutes, then scan the code again."), 429)
                    if right:
                        self.send_response(302)
                        self.send_header("Location", "/")
                        self.send_header("Set-Cookie", f"{COOKIE}={key}; Path=/; Max-Age=31536000; HttpOnly; SameSite=Strict")
                        self.send_header("Content-Length", "0")
                        self.send_header("Cache-Control", "no-store")
                        self.end_headers()
                        return None
                    outer.lock.wrong(who)
                    return self._unpaired(tr("That code is no longer valid."))
                if not self._paired():
                    return self._unpaired(tr("This phone is not paired with the app yet."))
                api = outer.api
                seg = [s for s in path.split("/") if s]
                if not seg or path == "/index.html":
                    return self._static(WEB / "index.html", "no-store")
                if len(seg) == 1 and seg[0] in ("app.js", "app.css"):
                    return self._static(WEB / seg[0], "no-cache")
                if seg[0] == "media" and len(seg) in (3, 4):
                    p = api.media(seg[1], seg[2], seg[3] if len(seg) == 4 else "")
                    return self._file(p) if p else self._send(404, "text/plain", b"not found")
                if seg[0] != "api" or len(seg) < 2:
                    return self._send(404, "text/plain", b"not found")
                name, rest = seg[1], seg[2:]
                def num(k: str, d: float = 0) -> float:
                    v = float(q.get(k) or d)
                    if not math.isfinite(v):
                        raise ValueError(k)
                    return v

                if name == "stream":
                    return self._stream()
                if name == "meta":
                    return self._json(api.meta())
                if name == "i18n":                   # the texts of the phone's own page, in the PC's language or the one this phone chose
                    return self._json(api.texts(q.get("lang") or ""))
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
                if name == "notes" and len(rest) == 1:
                    return self._json(api.note_history(rest[0]))
                if name == "handover" and len(rest) == 1:
                    return self._json(api.handover_history(int(rest[0])))
                return self._json(None)

            def do_POST(self):  # noqa: N802
                self._begun, self.who = False, None
                try:
                    if not self._local():
                        return None
                    n = int(self.headers.get("Content-Length") or 0)
                    if n < 0 or n > 20000:                       # a negative length would mean "read until the caller hangs up"
                        self.close_connection = True
                        return self._json({"error": "too long"}, 413)
                    if not self._paired():                       # nothing is read from a caller that is not paired
                        self.close_connection = True
                        return self._json({"error": "unpaired"}, 401)
                    raw = self.rfile.read(n)                    # read even when refusing below, so the connection stays usable
                    # a header another website cannot add to a request it sends from the phone's browser
                    if self.headers.get("X-TTHK") != "1" or "application/json" not in (self.headers.get("Content-Type") or ""):
                        return self._json({"error": "refused"}, 403)
                    path = self.path.split("?")[0]
                    # view-only people change nothing: refused here whatever the page shows, and before the request is looked at
                    if not outer.api.allowed(self.who, POSTS.get(path, "full")):
                        return self._json({"error": "view only"}, 403)
                    body = json.loads(raw or b"{}")
                    if path == "/api/do" and isinstance(body, dict):
                        return self._json(outer.api.do(str(body.get("action") or ""), body))
                    if path == "/api/note" and isinstance(body, dict):
                        return self._json(outer.api.note(self.who, body))
                    if path == "/api/handover" and isinstance(body, dict):
                        return self._json(outer.api.handover(self.who, body))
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
                    return self._json({"error": tr("That request could not be read.")}, 400)
                except Exception:  # noqa: BLE001
                    log.exception("companion post")
                    return self._json({"error": tr("The app could not do that.")}, 500)

            def _stream(self) -> None:
                q = outer.api.listen()
                try:
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream")
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.close_connection = True
                    self._begun = True
                    quiet = 0
                    while self._still():                  # checked every two seconds, so "New key", or removing this person, cuts a listening phone off at once
                        try:
                            ev = q.get(timeout=2)
                            self.wfile.write(f"data: {json.dumps(ev)}\n\n".encode())
                            quiet = 0
                        except queue.Empty:
                            quiet += 1
                            if quiet < 10:
                                continue
                            quiet = 0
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
        # Closing the door does not end conversations already going on, so those are told the key is gone:
        # a phone that still holds an open connection gets "not paired" on its next request.
        self.closing = True
        self.token = ""
        if self.httpd is not None:
            try:
                self.httpd.shutdown()
                self.httpd.server_close()
            except Exception:  # noqa: BLE001
                pass
            self.httpd = None
