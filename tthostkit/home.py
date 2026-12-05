"""What the home screen says, as plain data. No Qt here: the desktop Dashboard draws it and the phone
app can draw the very same thing.

    overview(db, dp, settings, engine) -> {"tiles": [...], "attention": [...], "sections": [...], ...}
    sections(db, dp, settings, engine) -> the "sections" of that alone

A section is in the answer only when it has something to say and the user has not hidden it, and the
sections come in the order the user chose (see layout / set_layout / reset_layout). Everything returned
is made of dicts, lists, strings, numbers, booleans and None, so it can go out as JSON unchanged.

The reads here can be slow (chat logs of past lives, a walk over the recordings folder, the disk), so the
callers run this off the thread that draws the screen."""
from __future__ import annotations

import json
import logging
import os
import shutil
import statistics
import time
from pathlib import Path
from typing import Any

from . import hostdata, hostintel, i18n, logic, paths, replay, views
from .recorder import safe_name
from .i18n import N_, ntr, tr

log = logging.getLogger("home")

# id, title, icon: every section there is, in the order they come until the user changes it.
# The titles are marked here and translated where they are shown: tr(TITLES[id]) (overview() does it for its answer)
CATALOG: list[tuple[str, str, str]] = [
    ("live", N_("Live now"), "radio"),
    ("recorded", N_("Recorded and missed"), "video"),
    ("usual", N_("Last live against usual"), "trending-up"),
    ("week", N_("This week"), "gift"),
    ("thanks", N_("Supporters to thank"), "heart"),
    ("disk", N_("Space left"), "hard-drive"),
    ("trend", N_("Follower trend"), "chart"),
    ("activity", N_("Recent activity"), "activity"),
]
IDS = [c[0] for c in CATALOG]
TITLES = {c[0]: c[1] for c in CATALOG}
ICONS = {c[0]: c[2] for c in CATALOG}
LAYOUT_KEY = "home.layout"   # in the database's `meta` table, so the phone sees the same choice

DAY = 86400.0
WEEK = 7 * DAY
# "Usual" is the one the rest of the app uses (views.notable, hostintel.live_digest): the middle value of the
# ten lives before, and a live counts as above or below it from 40% over or under.
USUAL_LIVES = 10
USUAL_ABOVE, USUAL_BELOW = 1.4, 0.6
USUAL_MIN = 3            # with fewer earlier lives than this there is no usual to speak of (views.notable asks the same)
THANK_WITHIN = 14 * DAY  # a live older than this is no longer "recent" for thanking people
THANK_TOP = 5
THANK_LIVES = 3
RECORDINGS_SHOWN = 6
MISSED_SHOWN = 5
ACTIVITY_SHOWN = 12
TREND_POINTS = 240       # the most points a trend carries: more than a chart this size can show anyway


# -- the user's own arrangement ------------------------------------------------------------------
def layout(db) -> dict:
    """{"order": [every section id, in the user's order], "hidden": [ids the user switched off]}."""
    raw: Any = None
    try:
        row = db.one("SELECT value FROM meta WHERE key=?", (LAYOUT_KEY,))
        raw = json.loads(row["value"]) if row and row["value"] else None
    except Exception:  # noqa: BLE001 - an unreadable choice is no choice: the usual arrangement is shown
        raw = None
    return clean_layout(raw.get("order") if isinstance(raw, dict) else None,
                        raw.get("hidden") if isinstance(raw, dict) else None)


def clean_layout(order, hidden) -> dict:
    """An arrangement that names every section exactly once, whatever was stored: unknown names are dropped
    and sections added since the choice was made go to the end."""
    seen: list[str] = []
    for i in order if isinstance(order, (list, tuple)) else []:
        if i in IDS and i not in seen:
            seen.append(i)
    seen += [i for i in IDS if i not in seen]
    hid = [i for i in IDS if isinstance(hidden, (list, tuple, set)) and i in hidden]
    return {"order": seen, "hidden": hid}


def set_layout(db, order, hidden) -> dict:
    lay = clean_layout(order, hidden)
    db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (LAYOUT_KEY, json.dumps(lay)))
    return lay


def reset_layout(db) -> dict:
    db.x("DELETE FROM meta WHERE key=?", (LAYOUT_KEY,))
    return clean_layout(None, None)


# -- small helpers -------------------------------------------------------------------------------
def size_text(n: float | None) -> str:
    if n is None:
        return tr("unknown")
    n = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{i18n.fmt_num(n, 0)} {unit}" if unit in ("B", "KB", "MB") else f"{i18n.fmt_num(n, 1)} {unit}"
        n /= 1024
    return f"{i18n.fmt_num(n, 1)} TB"


def length_text(seconds: float | None) -> str:
    return tr("unknown") if seconds is None else views._hours(max(0.0, seconds))


def day_text(ts: float, now: float | None = None) -> str:
    """'Today 14:05', 'Yesterday 21:30', 'Mon 30 Nov 19:00'."""
    now = now or time.time()
    lt, ln = time.localtime(ts), time.localtime(now)
    if lt[:3] == ln[:3]:
        return tr("Today {time}", time=time.strftime("%H:%M", lt))
    if time.localtime(now - DAY)[:3] == lt[:3]:
        return tr("Yesterday {time}", time=time.strftime("%H:%M", lt))
    return i18n.strftime("%a %d %b %H:%M", lt)


def _midnight(now: float) -> float:
    return time.mktime(time.localtime(now)[:3] + (0, 0, 0, 0, 0, -1))


def account_order(accounts: list[dict], db=None) -> list[dict]:
    """The accounts in the order every list of them uses: pinned ones first (`logic.account_order`) when the
    app has pinned accounts, else as they come."""
    fn, pins = getattr(logic, "account_order", None), getattr(logic, "pinned_ids", None)
    if fn is None or pins is None or db is None:
        return list(accounts)
    try:
        return list(fn(accounts, pins(db)))
    except Exception:  # noqa: BLE001 - an ordering that fails must not take the home screen with it
        return list(accounts)


def _who(a: dict) -> dict:
    return {"account_id": a["id"], "handle": a["handle"], "nickname": a.get("nickname") or ""}


def _user_key(r: dict) -> str:
    return str(r.get("id") or r.get("handle") or "")


def _person(r: dict) -> str:
    return logic.who(r.get("nickname"), r.get("handle") or "", 40) if r.get("handle") else (r.get("nickname") or tr("Someone"))  # i18n: in place of a name nobody knows


def verdict(value: float | None, before: list[float | None]) -> dict:
    """How a number of the newest live stands against the same number of the lives before it (oldest first).
    {"verdict": above | below | usual | not_enough | unknown, "usual": the middle value or None}."""
    if value is None:
        return {"verdict": "unknown", "usual": None}
    known = [float(v) for v in before if v is not None][-USUAL_LIVES:]
    if len(known) < USUAL_MIN:
        return {"verdict": "not_enough", "usual": None}
    usual = float(statistics.median(known))
    if usual <= 0:
        return {"verdict": "above" if value > 0 else "usual", "usual": usual}
    if value > usual * USUAL_ABOVE:
        v = "above"
    elif value < usual * USUAL_BELOW:
        v = "below"
    else:
        v = "usual"
    return {"verdict": v, "usual": usual}


# the words for a key, marked here and translated where they are put in an answer: tr(WORDS[key])
MISSED_WORDS = {"not_recorded": N_("not recorded"), "partial": N_("recorded only in part"), "unseen": N_("a live may have been missed")}
VERDICT_WORDS = {"above": N_("above usual"), "below": N_("below usual"), "usual": N_("as usual"),
                 "not_enough": N_("not enough lives yet"), "unknown": N_("unknown")}


# -- the facts every section draws on, each read once per answer -----------------------------------
class _Facts:
    def __init__(self, db, dp, settings, engine, now: float, focus: int | None = None):
        self.db, self.dp, self.settings, self.engine, self.now = db, dp, settings, engine, now
        self.focus = focus   # the account focus: one account id, or None for all of them
        self.accounts = account_order([dict(a) for a in db.accounts()], db)
        if focus is not None:
            self.accounts = [a for a in self.accounts if a["id"] == focus]
        self.enabled = [a for a in self.accounts if a.get("enabled")]
        self._lives: dict[int, list[dict]] = {}
        self._memo: dict[str, Any] = {}

    def once(self, name: str, make):
        if name not in self._memo:
            try:
                self._memo[name] = make()
            except Exception:  # noqa: BLE001 - one part that cannot be read leaves the rest of the screen standing
                log.exception("home: %s could not be read", name)
                self._memo[name] = None
        return self._memo[name]

    def get(self, acc: dict, key: str):
        return self.settings.get(key, acc.get("overrides"))

    # the finished lives of one account, newest first, each with its analysis: the newest eleven (one to
    # show and ten to compare it with) and whatever else started in the last seven days
    def lives(self, aid: int) -> list[dict]:
        if aid not in self._lives:
            out = []
            try:
                for i, b in enumerate(hostdata.grouped(self.db, aid)):
                    if i > USUAL_LIVES and b["start"] < self.now - WEEK:
                        break
                    row = dict(b)
                    if b["open"]:
                        row["a"] = None   # in progress: its chat log grows by the second and is not read here
                    else:
                        try:
                            row["a"] = hostdata.load_analysis(b)
                        except Exception:  # noqa: BLE001 - a chat log that cannot be read: the live is left out
                            log.warning("home: a live of account %s could not be read", aid, exc_info=True)
                            continue
                    out.append(row)
            except Exception:  # noqa: BLE001
                log.exception("home: the lives of account %s could not be listed", aid)
            self._lives[aid] = out
        return self._lives[aid]

    def closed(self, aid: int) -> list[dict]:
        return [b for b in self.lives(aid) if not b["open"]]

    # -- recording --------------------------------------------------------------------------------
    def recstatus(self):
        try:
            from . import recstatus  # written by another part of the app; the home screen works without it
            return recstatus
        except Exception:  # noqa: BLE001
            return None

    def health(self) -> dict | None:
        def make():
            rs = self.recstatus()
            if rs is None or not hasattr(rs, "health") or self.engine is None:
                return None
            h = rs.health(self.engine, self.settings, self.dp)
            return dict(h) if isinstance(h, dict) else None
        return self.once("health", make)

    def missed(self) -> list[dict]:
        def make():
            rs = self.recstatus()
            if rs is None or not hasattr(rs, "missed"):
                return []
            out = []
            for m in rs.missed(self.db, limit=50) or []:
                m = dict(m)
                ts = float(m.get("ts") or 0)
                kind = str(m.get("kind") or "not_recorded")
                out.append({"id": m.get("id"), "account_id": m.get("account_id"), "handle": str(m.get("handle") or ""), "ts": ts,
                            "when": day_text(ts, self.now) if ts else "", "kind": kind,
                            "what": tr(MISSED_WORDS.get(kind, MISSED_WORDS["not_recorded"])), "reason": str(m.get("reason") or "")})
            out.sort(key=lambda m: -m["ts"])
            return [m for m in out if m["account_id"] == self.focus] if self.focus is not None else out
        return self.once("missed", make) or []

    def recordings(self) -> list[dict]:
        """Every recording on disk, newest first: {path, name, handle, account_id, ts, seconds, bytes, now}."""
        def make():
            root = Path(self.dp.recordings)
            by_folder = {safe_name(a["handle"]).lower(): a for a in self.accounts}
            running: set[str] = set()
            if self.engine is not None:
                for r in list(getattr(self.engine, "recorders", {}).values()):
                    running.add(str(getattr(r, "ts_path", "")))
            out = []
            for f, e in paths.walk(root):
                if f.suffix.lower() not in replay.VIDEO_EXT or ".part." in f.name:
                    continue
                try:
                    if not e.is_file():
                        continue
                    st = e.stat()
                except OSError:
                    continue
                began = replay.recording_start(f)
                on = str(f) in running
                last = self.now if on else st.st_mtime
                seconds = last - began if began is not None and 0 <= last - began <= 2 * DAY else None
                acc = by_folder.get(f.parent.name.lower())
                out.append({"path": str(f), "name": f.name, "handle": acc["handle"] if acc else f.parent.name,
                            "account_id": acc["id"] if acc else None, "ts": began if began is not None else st.st_mtime,
                            "seconds": seconds, "bytes": int(st.st_size), "now": on})
            out.sort(key=lambda r: -r["ts"])
            return [r for r in out if r["account_id"] == self.focus] if self.focus is not None else out
        return self.once("recordings", make) or []

    # -- disk ---------------------------------------------------------------------------------------
    def disk(self) -> list[dict]:
        """Space on the disk of the data folder, and of the recordings folder when that is another disk."""
        def make():
            floor = float(self.settings.get("live.min_free_gb") or 0) * 1024 ** 3
            health = self.health() or {}
            rows: list[dict] = []
            seen: dict[Any, dict] = {}
            for which, label, folder in (("data", tr("Data folder"), self.dp.root), ("recordings", tr("Recordings"), self.dp.recordings)):
                p = Path(folder)
                while not p.exists() and p.parent != p:
                    p = p.parent
                try:
                    u = shutil.disk_usage(p)
                    dev = os.stat(p).st_dev
                except OSError:
                    continue
                if dev not in seen:   # two folders on one disk are one line
                    free = int(u.free)
                    stops = bool(floor) and free < floor          # recording stops below this (Settings, Live)
                    low = stops or (bool(floor) and free < 2 * floor)
                    seen[dev] = {"label": label, "free": free, "total": int(u.total), "low": low, "stops": stops,
                                 "text": tr("{free} free of {total}", free=size_text(free), total=size_text(u.total))}  # i18n: space on a disk: 120.5 GB free of 931.5 GB
                    rows.append(seen[dev])
                if which == "recordings" and health.get("disk_low"):
                    seen[dev]["low"] = True   # the recording check has its own view of what is too little
            return rows
        return self.once("disk", make) or []


# -- sections ------------------------------------------------------------------------------------
def _live(f: _Facts) -> dict | None:
    rows = []
    for a in f.enabled:
        if not a.get("is_live"):
            continue
        viewers = None
        rec = False
        if f.engine is not None:
            sess = getattr(f.engine, "sessions", {}).get(a["handle"])
            if sess is not None and getattr(sess, "connected", False):
                viewers = int(getattr(getattr(sess, "stats", None), "viewers", 0) or 0)
            rec = a["handle"] in getattr(f.engine, "recorders", {})
        since = a.get("live_since") or None
        rows.append({**_who(a), "since": since, "minutes": int((f.now - since) // 60) if since else None,
                     "title": " ".join(str(a.get("live_title") or "").split())[:120], "viewers": viewers, "recording": rec})
    if not rows:
        return None
    n = len(rows)
    return {"summary": tr("1 account is live") if n == 1 else tr("{n} accounts are live", n=n), "rows": rows}


def _recorded(f: _Facts) -> dict | None:
    recs = f.recordings()
    missed = [m for m in f.missed() if m["ts"] >= f.now - WEEK][:MISSED_SHOWN]
    health = f.health() or {}
    problems = [str(p) for p in health.get("problems") or [] if p]
    if not recs and not missed and not problems:
        return None
    rows = []
    for r in recs[:RECORDINGS_SHOWN]:
        length = length_text(r["seconds"])
        rows.append({**r, "when": day_text(r["ts"], f.now), "size_text": size_text(r["bytes"]),
                     "length_text": tr("recording now") if r["now"] else (tr("length unknown") if r["seconds"] is None else tr("about {length}", length=length))})  # i18n: {length} is "2h 05m" or "45m"
    week = [r for r in recs if r["ts"] >= f.now - WEEK]
    summary = (ntr("{n} recording in the last 7 days, {size}", "{n} recordings in the last 7 days, {size}", len(week),
                   n=len(week), size=size_text(sum(r['bytes'] for r in week)))
               if week else tr("No recordings in the last 7 days"))
    return {"summary": summary, "rows": rows, "total": len(recs), "missed": missed, "problems": problems,
            "tone": "warning" if (missed or problems) else "normal"}


def _measure(mid: str, label: str, value, text: str, before: list, fmt) -> dict:
    v = verdict(value, before)
    usual = v["usual"]
    return {"id": mid, "label": label, "value": value, "value_text": text if value is not None else tr("unknown"),
            "usual": usual, "usual_text": fmt(usual) if usual is not None else "", "verdict": v["verdict"],
            "words": tr(VERDICT_WORDS[v["verdict"]])}


def _peak(b: dict) -> int | None:
    p = (b.get("a") or {}).get("peak_viewers")
    if p is None:
        p = b.get("peak_viewers") or None   # the count noted while it ran, when the chat log holds none
    return int(p) if p else None


def _usual(f: _Facts) -> dict | None:
    rows = []
    for a in f.accounts:
        bl = f.closed(a["id"])
        if not bl:
            continue
        last, before = bl[0], list(reversed(bl[1:1 + USUAL_LIVES]))   # before: oldest first
        an = last.get("a") or {}
        d = int(an.get("diamonds") or 0)
        secs = views._dur(last)
        measures = [
            _measure("diamonds", tr("Diamonds"), d, i18n.fmt_int(d), [int((b.get("a") or {}).get("diamonds") or 0) for b in before],
                     lambda u: i18n.fmt_num(u, 0)),
            _measure("peak_viewers", tr("Peak viewers"), _peak(last), i18n.fmt_int(_peak(last) or 0), [_peak(b) for b in before],
                     lambda u: i18n.fmt_num(u, 0)),
            _measure("length", tr("Length"), secs, length_text(secs), [views._dur(b) for b in before], length_text),
        ]
        rows.append({**_who(a), "key": last["key"], "start": last["start"], "end": last["end"],
                     "when": day_text(last["start"], f.now), "title": last.get("title") or "",
                     "compared_with": len(before), "measures": measures})
    if not rows:
        return None
    return {"summary": tr("Each account's newest finished live against the middle of its {usual_lives} lives before", usual_lives=USUAL_LIVES), "rows": rows}


def _week(f: _Facts) -> dict | None:
    rows, money_parts, home_parts = [], [], []
    all_home = True
    for a in f.accounts:
        lives = [b for b in f.lives(a["id"]) if b["start"] >= f.now - WEEK]
        d = sum(int((b.get("a") or {}).get("diamonds") or 0) if not b["open"] else int(b.get("diamonds") or 0) for b in lives)
        if d <= 0:
            continue   # an account nobody gave to has nothing to show here
        rate, sym = float(f.get(a, "insights.diamond_value") or 0), str(f.get(a, "insights.currency") or "$")
        row = {**_who(a), "diamonds": d, "lives": len(lives), "value": d * rate, "value_text": views.money(d, rate, sym),
               "take_home": None, "take_home_text": "", "take_home_note": ""}
        money_parts.append((d * rate, sym))
        if f.get(a, "money.take_home"):
            th = hostintel.take_home(d, rate, sym, float(f.get(a, "money.platform_pct") or 0), float(f.get(a, "money.agency_pct") or 0))
            row.update(take_home=th["net"], take_home_text=views.money(1, th["net"], sym), take_home_note=th["text"])
            home_parts.append((th["net"], sym))
        else:
            all_home = False
        rows.append(row)
    if not rows:
        return None
    total = sum(r["diamonds"] for r in rows)
    return {"summary": tr("Gifts in lives that started in the last 7 days"), "rows": rows, "diamonds": total,
            "value_text": views.money_by_currency(money_parts),
            "take_home_text": views.money_by_currency(home_parts) if home_parts and all_home else ""}


def thank_you_text(lives: list[dict]) -> str:
    """The thank-you list as plain text, ready to paste anywhere."""
    out = []
    for lv in lives:
        if out:
            out.append("")
        out.append(tr("Thank you from the live of {day} (@{handle}):", day=i18n.strftime('%a %d %b', lv['start']), handle=lv['handle']))
        for p in lv["people"]:
            if p["returning"]:
                out.append(tr("{name}: {diamonds} diamonds (back again)", name=p['name'], diamonds=i18n.fmt_int(p['diamonds'])))
            else:
                out.append(tr("{name}: {diamonds} diamonds", name=p['name'], diamonds=i18n.fmt_int(p['diamonds'])))
        if lv.get("returning"):
            out.append(tr("Back again: {names}", names=", ".join(p["name"] for p in lv["returning"])))
    return "\n".join(out)


def _thanks_module(f: _Facts, a: dict, last: dict) -> dict | None:
    """The fuller list from `thanks.thank_you` (it reads the gifts themselves, so it also knows who came back
    after missing lives). None, to use the simple list instead, when that part of the app is not there or
    cannot answer."""
    try:
        from . import thanks
    except ImportError:
        return None
    try:
        fn = thanks.thank_you
        bl = [b for b in hostdata.broadcasts(f.db, a["id"], USUAL_LIVES + 2) if not b["open"]]
        live = next((b for b in bl if b["key"] == last["key"]), None)
        if live is None:
            return None
        res = fn(live, bl, top=THANK_TOP)
        mention = getattr(thanks, "mention", None) or (lambda p: p.get("name") or "")

        def row(p: dict, back: bool) -> dict:
            u = p.get("user") or {}
            return {"id": str(p.get("id") or ""), "handle": str(p.get("handle") or ""), "nickname": str(u.get("nickname") or ""),
                    "name": mention(p) or tr("Someone"), "diamonds": int(p.get("diamonds") or 0), "returning": back}

        ok = [p for p in res.get("top") or [] if not _kept_out(f.db, p)]
        back = [p for p in res.get("back") or [] if not _kept_out(f.db, p)]
        back_keys = {_user_key(p) for p in back}
        top_keys = {_user_key(p) for p in ok}
        if not ok:
            return None
        text = thanks.as_text(res, "long") if hasattr(thanks, "as_text") else ""
        return {"people": [row(p, _user_key(p) in back_keys) for p in ok[:THANK_TOP]],
                "returning": [row(p, True) for p in back if _user_key(p) not in top_keys][:THANK_TOP], "text": text}
    except Exception:  # noqa: BLE001
        log.warning("home: the thank-you list could not be read, a simple one is shown", exc_info=True)
        return None


def _thanks(f: _Facts) -> dict | None:
    lives = []
    for a in f.accounts:
        bl = f.closed(a["id"])
        if not bl or bl[0]["end"] < f.now - THANK_WITHIN:
            continue
        last, before = bl[0], bl[1:1 + USUAL_LIVES]
        gave = [r for r in (last.get("a") or {}).get("top_gifters") or [] if int(r.get("diamonds") or 0) > 0
                and not _kept_out(f.db, r)]
        if not gave:
            continue
        full = _thanks_module(f, a, last)
        if full is None:   # the simple list: the top givers, and who among the givers also gave in an earlier live
            known = {_user_key(r) for b in before for r in (b.get("a") or {}).get("top_gifters") or []}

            def row(r: dict) -> dict:
                return {"id": str(r.get("id") or ""), "handle": r.get("handle") or "", "nickname": r.get("nickname") or "",
                        "name": _person(r), "diamonds": int(r.get("diamonds") or 0), "returning": _user_key(r) in known}

            full = {"people": [row(r) for r in gave[:THANK_TOP]], "text": "",
                    "returning": [row(r) for r in gave[THANK_TOP:] if _user_key(r) in known][:THANK_TOP]}
        lv = {**_who(a), "key": last["key"], "start": last["start"], "when": day_text(last["start"], f.now),
              "people": full["people"], "returning": full["returning"]}
        lv["text"] = full["text"] or thank_you_text([lv])
        lives.append(lv)
    if not lives:
        return None
    lives.sort(key=lambda lv: -lv["start"])
    lives = lives[:THANK_LIVES]
    n = sum(len(lv["people"]) + len(lv["returning"]) for lv in lives)
    return {"summary": (ntr("{n} person from the newest lives", "{n} people from the newest lives", n, n=n) if len(lives) > 1 else
                        ntr("{n} person from the newest live", "{n} people from the newest live", n, n=n)),
            "lives": lives,
            "text": "\n\n".join(_headed(lv, len(lives) > 1) for lv in lives)}


def _headed(lv: dict, head: bool) -> str:
    day = i18n.strftime("%a %d %b", lv["start"])
    return (tr("@{handle}, live of {day}", handle=lv['handle'], day=day) + "\n" if head else "") + lv["text"]


def _kept_out(db, r: dict) -> bool:
    try:
        return bool(db.keeps_out(r.get("id"), r.get("handle") or ""))
    except Exception:  # noqa: BLE001
        return False


def _disk(f: _Facts) -> dict | None:
    rows = f.disk()
    if not rows:
        return None
    low = [r for r in rows if r["low"]]
    if any(r["stops"] for r in rows):
        note = tr("Recording stops while the disk is this full. Free some space, or lower the limit in Settings, Live.")
    elif low:
        note = tr("Space is getting low: recording stops when it falls below the limit set in Settings, Live.")
    else:
        note = ""
    return {"summary": rows[0]["text"], "rows": rows, "low": bool(low), "note": note, "tone": "warning" if low else "normal"}


def trend(db, account_id: int | None, days: int = 7, now: float | None = None) -> dict:
    """The follower counts of one account over the last `days` (0: all there is):
    {"account_id", "days", "points": [[ts, followers]], "followers", "change", "text"}."""
    now = now or time.time()
    pts: list[list[float]] = []
    if account_id:
        since = now - days * DAY if days else 0
        pts = [[float(r["ts"]), int(r["followers"])] for r in db.history(account_id, since) if r["followers"] is not None]
        if len(pts) > TREND_POINTS:   # every n-th reading, and always the newest
            step = -(-len(pts) // TREND_POINTS)
            pts = pts[:-1][::step] + [pts[-1]]
    out = {"account_id": account_id, "days": days, "points": pts, "followers": None, "change": None, "text": ""}
    if pts:
        out["followers"] = int(pts[-1][1])
        out["text"] = tr("{count} followers", count=logic.human_count(out['followers']))
    if len(pts) >= 2:
        out["change"] = int(pts[-1][1] - pts[0][1])
        # i18n: {change} is how many followers were gained or lost, with its sign: +120
        out["text"] += " · " + tr("{change} in this range", change=("+" if out['change'] >= 0 else "") + i18n.fmt_int(out['change']))
    return out


def _trend(f: _Facts, account_id: int | None, days: int) -> dict | None:
    if not f.accounts:
        return None
    ids = [a["id"] for a in f.accounts]
    aid = account_id if account_id in ids else ids[0]
    t = trend(f.db, aid, days, f.now)
    return {"summary": t["text"], "accounts": [_who(a) for a in f.accounts], **t}


def _activity(f: _Facts) -> dict | None:
    evs = [dict(e) for e in f.db.events(account_id=f.focus, limit=ACTIVITY_SHOWN)]
    if not evs:
        return None
    rows = [{"id": e["id"], "ts": e["ts"], "kind": e["kind"], "title": e.get("title") or "", "body": e.get("body") or "",
             "account_id": e.get("account_id"), "handle": e.get("handle") or "", "url": e.get("url") or "",
             "data": e.get("data") or "{}", "notified": e.get("notified") or ""} for e in evs]
    return {"summary": "", "rows": rows}


# -- the strip of numbers at the top -----------------------------------------------------------------
def _attention(f: _Facts) -> list[str]:
    """What needs the user's attention, one plain sentence each."""
    out = []
    for a in f.enabled:
        if a.get("last_error"):
            out.append(tr("@{handle} could not be checked: {error}", handle=a['handle'], error=' '.join(str(a['last_error']).split())[:140]))
    health = f.health()
    problems = [str(p) for p in (health or {}).get("problems") or [] if p]
    out += problems
    if not problems:   # the recording check says so itself when it is there
        for r in f.disk():
            if r["low"]:
                out.append(tr("{label}: only {size} left on the disk.", label=r['label'], size=size_text(r['free'])))  # i18n: {label} is "Data folder" or "Recordings"
    recent = [m for m in f.missed() if m["ts"] >= f.now - DAY]
    if recent:
        n = len(recent)
        out.append(tr("1 live was missed or not fully recorded in the last 24 hours.") if n == 1 else tr("{n} lives were missed or not fully recorded in the last 24 hours.", n=n))
    return out


def _tiles(f: _Facts, attention: list[str]) -> list[dict]:
    live = [a for a in f.enabled if a.get("is_live")]
    recs = f.recordings()
    today, week = _midnight(f.now), f.now - WEEK
    n_today = sum(1 for r in recs if r["ts"] >= today)
    n_week = sum(1 for r in recs if r["ts"] >= week)
    try:
        if f.focus is None:
            posts = int(f.db.one("SELECT COUNT(*) n FROM posts WHERE baseline=0 AND seen_ts>=?", (week,))["n"])
        else:
            posts = int(f.db.one("SELECT COUNT(*) n FROM posts WHERE baseline=0 AND seen_ts>=? AND account_id=?", (week, f.focus))["n"])
    except Exception:  # noqa: BLE001
        posts = 0
    n_rec = len(getattr(f.engine, "recorders", {}) or {}) if f.engine is not None else 0
    return [
        {"id": "live", "label": tr("Live right now"), "icon": "radio", "tone": "live", "value": len(live),
         "status": "live" if live else "",
         "note": tr("recording {n}", n=n_rec) if n_rec else ""},  # i18n: how many lives are being recorded now: "recording 2"
        {"id": "recorded", "label": tr("Recorded · 7 days"), "icon": "video", "tone": "accent", "value": n_week,
         "status": "success" if n_week else "",
         "note": tr("{n} today", n=n_today) if n_today else ""},  # i18n: how many recordings were made today: "3 today"
        {"id": "posts", "label": tr("New posts · 7 days"), "icon": "film", "tone": "info", "value": posts, "note": "",
         "status": "info" if posts else ""},
        {"id": "attention", "label": tr("Needs attention"), "icon": "alert", "tone": "warning" if attention else "success",
         # i18n: the Needs attention counter when nothing needs attention
         "value": len(attention) if attention else tr("All good"), "note": "",
         # an account that cannot be checked, or a live missed, is red; anything else to look at is amber
         "status": ("danger" if any(a.get("last_error") for a in f.enabled) or any(m["ts"] >= f.now - DAY for m in f.missed())
                    else "warning") if attention else "success"},
    ]


BUILDERS = {"live": _live, "recorded": _recorded, "usual": _usual, "week": _week, "thanks": _thanks, "disk": _disk,
            "activity": _activity}


def overview(db, dp, settings, engine=None, *, now: float | None = None, trend_account: int | None = None,
             trend_days: int = 7, focus: int | None = None) -> dict:
    """Everything the home screen shows:
    {"now", "accounts": how many are watched, "enabled", "tiles": [...], "attention": [sentences],
     "layout": {"order", "hidden"}, "sections": [{"id", "title", "icon", "tone", "summary", ...}]}.
    trend_account / trend_days: which account and range the follower trend is for (the first account and
    seven days unless said). focus: the account focus, one account id (every section shows only it) or None."""
    now = now or time.time()
    f = _Facts(db, dp, settings, engine, now, focus)
    lay = layout(db)
    out = []
    for sid in lay["order"]:
        if sid in lay["hidden"]:
            continue
        try:
            s = _trend(f, trend_account, trend_days) if sid == "trend" else BUILDERS[sid](f)
        except Exception:  # noqa: BLE001 - one section failing must not blank the others
            log.exception("home: section %s failed", sid)
            s = None
        if s:
            out.append({"id": sid, "title": tr(TITLES[sid]), "icon": ICONS[sid], "tone": s.pop("tone", "normal"), **s})
    try:
        attention = _attention(f)
    except Exception:  # noqa: BLE001
        log.exception("home: attention failed")
        attention = []
    return {"now": now, "accounts": len(f.accounts), "enabled": len(f.enabled), "tiles": _tiles(f, attention),
            "attention": attention, "layout": lay, "sections": out}


def sections(db, dp, settings, engine=None) -> list[dict]:
    """The home screen's sections, in the user's order, hidden and empty ones left out. Pure data."""
    return overview(db, dp, settings, engine)["sections"]
