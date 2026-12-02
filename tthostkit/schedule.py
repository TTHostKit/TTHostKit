"""Before you go live: a checklist for each account, and a weekly plan of live slots.

The checklist is the user's own list (sensible defaults to start with): add, remove, reorder, tick.
Ticks belong to one live: they are cleared when that live is over, ready for the next one.
The plan is a list of weekly slots (a day, a time, a length). From it come the next slot, whether the
last planned slot really happened, and a reminder a few minutes before a slot starts.

No Qt here. The plan and the ticks are small JSON values in the database's `meta` table, one of each
per account, so nothing new is added to the database's layout."""
from __future__ import annotations

import asyncio
import json
import logging
import secrets
import time
from typing import Any, Iterable
from . import i18n
from .i18n import N_, ntr, tr

log = logging.getLogger("tthostkit.schedule")

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY = 86400
MAX_ITEMS = 40
MAX_SLOTS = 28
MAX_TEXT = 120
MIN_LIVES_FOR_BEST = 3      # fewer saved lives than this is no basis for naming a best time
REMIND_EVERY = 30.0         # how often the reminder loop looks, in seconds

# marked here; new_plan() writes them into a new plan in the language in use, and from then on they are the user's own lines
DEFAULT_CHECKLIST = [
    N_("Lighting is on and my face is clear"),
    N_("Sound checked: microphone works, no echo"),
    N_("Phone is charged or on its charger"),
    N_("Do Not Disturb is on, so no calls or pop-ups"),
    N_("Title and topic are ready"),
    N_("Goal for this live is set"),
    N_("Recording is switched on"),
    N_("Wi-Fi or mobile signal is strong"),
    N_("Water and anything I want to show are within reach"),
]


def _id() -> str:
    return secrets.token_hex(4)


def _clean(text: Any) -> str:
    return " ".join(str(text or "").split())[:MAX_TEXT]


def new_plan() -> dict:
    """A plan nobody has touched: the default checklist and no slots."""
    return {"items": [{"id": _id(), "text": tr(t)} for t in DEFAULT_CHECKLIST], "slots": []}


def valid_time(hhmm: Any) -> str | None:
    """'HH:MM' as written, tidied to two digits each; None when it is not a time of day."""
    try:
        h, m = (int(x) for x in str(hhmm).strip().split(":")[:2])
    except (ValueError, TypeError):
        return None
    return f"{h:02d}:{m:02d}" if 0 <= h <= 23 and 0 <= m <= 59 else None


def tidy(plan: Any) -> dict:
    """Whatever was stored, as a well-formed plan: bad rows dropped, texts trimmed, ids present."""
    src = plan if isinstance(plan, dict) else {}
    items, seen = [], set()
    for it in src.get("items") if isinstance(src.get("items"), list) else []:
        if not isinstance(it, dict):
            continue
        text = _clean(it.get("text"))
        iid = str(it.get("id") or _id())
        if text and iid not in seen and len(items) < MAX_ITEMS:
            seen.add(iid)
            items.append({"id": iid, "text": text})
    slots = []
    for s in src.get("slots") if isinstance(src.get("slots"), list) else []:
        if not isinstance(s, dict):
            continue
        hhmm = valid_time(s.get("time"))
        try:
            wd, mins = int(s.get("weekday")), int(s.get("minutes") or 60)
        except (TypeError, ValueError):
            continue
        if hhmm is None or not 0 <= wd <= 6 or len(slots) >= MAX_SLOTS:
            continue
        slots.append({"id": str(s.get("id") or _id()), "weekday": wd, "time": hhmm,
                      "minutes": max(5, min(24 * 60, mins)), "note": _clean(s.get("note"))})
    slots.sort(key=lambda s: (s["weekday"], s["time"]))
    return {"items": items, "slots": slots}


# -- the checklist ------------------------------------------------------------------------------
def add_item(plan: dict, text: str) -> str | None:
    """Add a line at the end. Returns its id, or None when the text is empty or the list is full."""
    text = _clean(text)
    if not text or len(plan["items"]) >= MAX_ITEMS:
        return None
    it = {"id": _id(), "text": text}
    plan["items"].append(it)
    return it["id"]


def remove_item(plan: dict, item_id: str) -> bool:
    n = len(plan["items"])
    plan["items"] = [it for it in plan["items"] if it["id"] != item_id]
    return len(plan["items"]) != n


def rename_item(plan: dict, item_id: str, text: str) -> bool:
    text = _clean(text)
    for it in plan["items"]:
        if it["id"] == item_id and text:
            it["text"] = text
            return True
    return False


def move_item(plan: dict, item_id: str, by: int) -> bool:
    """Move a line up (by < 0) or down. Returns False at either end of the list."""
    idx = next((i for i, it in enumerate(plan["items"]) if it["id"] == item_id), -1)
    to = idx + by
    if idx < 0 or not 0 <= to < len(plan["items"]) or to == idx:
        return False
    plan["items"].insert(to, plan["items"].pop(idx))
    return True


def roll_ticks(ticks: Any, is_live: bool, live_since: float | None) -> tuple[dict, bool]:
    """The ticks as they stand now: {"ids": [...], "live": the live they were used for or None}.

    Ticks made before a live belong to that live once it starts, stay through it, and are cleared when
    it is over (or when another live has started since). Returns (ticks, whether anything changed)."""
    src = ticks if isinstance(ticks, dict) else {}
    ids = [str(i) for i in src.get("ids") or [] if i]
    used = src.get("live")
    cur = {"ids": ids, "live": used}
    now_live = float(live_since or 0) if is_live else 0.0
    if is_live:
        if used and now_live and abs(float(used) - now_live) > 1:     # a new live: the old ticks are spent
            cur = {"ids": [], "live": now_live}
        elif not used and now_live:
            cur["live"] = now_live
    elif used:                                                           # that live is over
        cur = {"ids": [], "live": None}
    return cur, cur != {"ids": [str(i) for i in src.get("ids") or [] if i], "live": src.get("live")}


def set_tick(ticks: dict, item_id: str, on: bool) -> dict:
    ids = [i for i in ticks.get("ids") or [] if i != item_id]
    if on:
        ids.append(item_id)
    return {"ids": ids, "live": ticks.get("live")}


def progress(plan: dict, ticks: dict) -> tuple[int, int]:
    """(lines ticked, lines in the list)."""
    have = {it["id"] for it in plan["items"]}
    return len(have & set(ticks.get("ids") or [])), len(have)


# -- the weekly plan -----------------------------------------------------------------------------
def add_slot(plan: dict, weekday: int, hhmm: str, minutes: int = 60, note: str = "") -> str | None:
    """Add a weekly slot. Returns its id, or None when the time is not valid, the slot is already there
    or the plan is full."""
    t = valid_time(hhmm)
    if t is None or not 0 <= int(weekday) <= 6 or len(plan["slots"]) >= MAX_SLOTS:
        return None
    if any(s["weekday"] == int(weekday) and s["time"] == t for s in plan["slots"]):
        return None
    s = {"id": _id(), "weekday": int(weekday), "time": t, "minutes": max(5, min(24 * 60, int(minutes or 60))),
         "note": _clean(note)}
    plan["slots"].append(s)
    plan["slots"].sort(key=lambda x: (x["weekday"], x["time"]))
    return s["id"]


def remove_slot(plan: dict, slot_id: str) -> bool:
    n = len(plan["slots"])
    plan["slots"] = [s for s in plan["slots"] if s["id"] != slot_id]
    return len(plan["slots"]) != n


def _start_on(slot: dict, day: time.struct_time, add_days: int) -> float:
    h, m = (int(x) for x in slot["time"].split(":"))
    return time.mktime((day.tm_year, day.tm_mon, day.tm_mday + add_days, h, m, 0, 0, 0, -1))


def occurrences(plan: dict, start: float, end: float) -> list[tuple[float, dict]]:
    """Every (start time, slot) of the plan that begins in [start, end), oldest first. Local time; a
    clock change is handled by the system's calendar, so a 19:00 slot is always at 19:00."""
    out = []
    if end <= start:
        return out
    day0 = time.localtime(start)
    days = int((end - start) // DAY) + 3
    for d in range(-1, days):
        probe = time.localtime(time.mktime((day0.tm_year, day0.tm_mon, day0.tm_mday + d, 12, 0, 0, 0, 0, -1)))
        for s in plan.get("slots") or []:
            if s["weekday"] == probe.tm_wday:
                t = _start_on(s, probe, 0)
                if start <= t < end:
                    out.append((t, s))
    out.sort(key=lambda x: x[0])
    return out


def next_slot(plan: dict, now: float) -> tuple[float, dict] | None:
    """The next slot that has not started yet: (start time, slot), or None when nothing is planned."""
    occ = occurrences(plan, now, now + 8 * DAY)
    occ = [o for o in occ if o[0] > now]
    return occ[0] if occ else None


def last_slot(plan: dict, now: float) -> tuple[float, dict] | None:
    """The latest slot that has already started (it may still be running)."""
    occ = occurrences(plan, now - 8 * DAY, now + 1)
    occ = [o for o in occ if o[0] <= now]
    return occ[-1] if occ else None


def slot_happened(slot_start: float, minutes: int, lives: Iterable[tuple[float, float]], early: float = 1800) -> tuple[float, float] | None:
    """The live that covered a planned slot: one that was on at any time during the slot, or that began
    up to `early` seconds before it. lives: (start, end) of the account's lives. Returns that live, or None."""
    slot_end = slot_start + minutes * 60
    for a, b in sorted(lives):
        if (a < slot_end and b > slot_start) or slot_start - early <= a < slot_end:
            return a, b
    return None


def last_slot_report(plan: dict, lives: Iterable[tuple[float, float]], now: float) -> dict | None:
    """What became of the last planned slot: {"start", "slot", "state", "live"}.
    state is "happened", "missed" or "running" (the slot is on now and no live has covered it yet)."""
    hit = last_slot(plan, now)
    if hit is None:
        return None
    start, slot = hit
    live = slot_happened(start, slot["minutes"], lives)
    if live is not None:
        state = "happened"
    elif now < start + slot["minutes"] * 60:
        state = "running"
    else:
        state = "missed"
    return {"start": start, "slot": slot, "state": state, "live": live}


def when_text(ts: float, now: float) -> str:
    """'today at 19:00', 'tomorrow at 19:00' or 'Friday 12 June at 19:00', in local time."""
    lt, ln = time.localtime(ts), time.localtime(now)
    clock = time.strftime("%H:%M", lt)
    d0 = time.mktime((ln.tm_year, ln.tm_mon, ln.tm_mday, 0, 0, 0, 0, 0, -1))
    d1 = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1))
    days = round((d1 - d0) / DAY)
    if days == 0:
        return tr("today at {clock}", clock=clock)
    if days == 1:
        return tr("tomorrow at {clock}", clock=clock)
    if days == -1:
        return tr("yesterday at {clock}", clock=clock)
    return tr("{date} at {clock}", date=i18n.strftime("%A %-d %B", lt), clock=clock)  # i18n: {date} is "Friday 12 June"


def slot_text(slot: dict) -> str:
    h, m = divmod(int(slot["minutes"]), 60)
    length = tr("{h} h {m} min", h=h, m=m) if h and m else (tr("{h} h", h=h) if h else (tr("{m} min", m=m) if m else ""))
    # i18n: a planned live: "Friday 19:00 for 1 h 30 min"
    return tr("{weekday} {time} for {length}", weekday=i18n.weekday_names()[slot['weekday']], time=slot['time'], length=length)


# -- reminders ------------------------------------------------------------------------------------
def due_reminder(plan: dict, now: float, lead_minutes: float, already: float = 0.0) -> tuple[float, dict] | None:
    """The slot to remind about now: one that starts within `lead_minutes` and has not been reminded
    about (`already` is the start time of the slot last reminded about). 0 minutes means no reminders."""
    if lead_minutes <= 0:
        return None
    for start, slot in occurrences(plan, now, now + lead_minutes * 60 + 1):
        if start > now and start - already > 1:
            return start, slot
    return None


def reminder_text(who: str, start: float, slot: dict, now: float, ticked: int, total: int) -> tuple[str, str]:
    """(title, body) of the reminder alert."""
    mins = max(1, round((start - now) / 60))
    title = ntr("{who} goes live in {n} minute", "{who} goes live in {n} minutes", mins, n=mins, who=who)
    at, note = time.strftime('%H:%M', time.localtime(start)), slot.get("note")
    if note and total:
        body = tr("Planned for {time}: {note}. Checklist: {ticked} of {total} ticked.", time=at, note=note, ticked=ticked, total=total)
    elif total:
        body = tr("Planned for {time}. Checklist: {ticked} of {total} ticked.", time=at, ticked=ticked, total=total)
    elif note:
        body = tr("Planned for {time}: {note}", time=at, note=note)
    else:
        body = tr("Planned for {time}", time=at)
    return title, body


# -- best time, from the same analysis as Analytics -> Best times ----------------------------------
def best_time(analyses: list[dict]) -> dict:
    """The account's strongest hour, from insights.best_times (the "Best times" heatmap).

    Returns {"ok": True, "weekday", "hour", "lives", "hours", "text"} or {"ok": False, "lives", "text"}
    when there is no basis: fewer than three saved lives, or no hour with ten minutes of live time."""
    from .insights import best_times
    used = [a for a in analyses if a and a.get("series")]
    n = len(used)
    if n < MIN_LIVES_FOR_BEST:
        return {"ok": False, "lives": n,
                "text": tr("Not enough lives yet to suggest a best time ({n} saved, at least {min_lives_for_best} needed).", n=n, min_lives_for_best=MIN_LIVES_FOR_BEST)}
    bt = best_times(used)
    if not bt.get("best"):
        return {"ok": False, "lives": n, "text": tr("Not enough live time yet to suggest a best time.")}
    wd, hour = bt["best"]
    hours = sum(c["minutes"] for row in bt["grid"] for c in row) / 60.0
    return {"ok": True, "weekday": wd, "hour": hour, "lives": n, "hours": round(hours, 1),
            "text": tr("Your strongest hour so far is {weekdays} at {hour:02d}:00, from {n} saved lives ({hours} hours live).", weekdays=i18n.weekday_names()[wd], hour=hour, n=n, hours=i18n.fmt_num(hours, 1))}


# -- storage --------------------------------------------------------------------------------------
def _key(kind: str, account_id: int) -> str:
    return f"schedule_{kind}:{int(account_id)}"


def _read(db, key: str) -> Any:
    r = db.one("SELECT value FROM meta WHERE key=?", (key,))
    if not r or not r["value"]:
        return None
    try:
        return json.loads(r["value"])
    except (ValueError, TypeError):
        return None


def _write(db, key: str, value: Any) -> None:
    db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (key, json.dumps(value, ensure_ascii=False)))


def load(db, account_id: int) -> dict:
    """The account's plan; the default checklist when it has never been saved."""
    raw = _read(db, _key("plan", account_id))
    return tidy(raw) if isinstance(raw, dict) else new_plan()


def save(db, account_id: int, plan: dict) -> None:
    _write(db, _key("plan", account_id), tidy(plan))


def load_ticks(db, account: dict) -> dict:
    """The ticks for the account's coming (or running) live, with spent ticks cleared."""
    key = _key("ticks", account["id"])
    cur, changed = roll_ticks(_read(db, key), bool(account.get("is_live")), account.get("live_since"))
    if changed:
        _write(db, key, cur)
    return cur


def save_tick(db, account: dict, item_id: str, on: bool) -> dict:
    """Tick or untick one line. One transaction, so a tick from the screen and the reminder loop's
    clearing never overwrite each other."""
    key = _key("ticks", account["id"])

    def work(c) -> dict:
        r = c.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        try:
            raw = json.loads(r["value"]) if r and r["value"] else None
        except (ValueError, TypeError):
            raw = None
        cur, _ch = roll_ticks(raw, bool(account.get("is_live")), account.get("live_since"))
        cur = set_tick(cur, item_id, on)
        c.execute("INSERT OR REPLACE INTO meta VALUES(?, ?)", (key, json.dumps(cur)))
        return cur
    return db.write(work)


def clear_ticks(db, account: dict) -> dict:
    cur = {"ids": [], "live": float(account["live_since"]) if account.get("is_live") and account.get("live_since") else None}
    _write(db, _key("ticks", account["id"]), cur)
    return cur


def live_spans(db, account_id: int, since: float) -> list[tuple[float, float]]:
    """(start, end) of the account's lives since a time: the lives the app connected to, and the lives it
    only noticed starting and ending (Activity). A live still running ends now."""
    now = time.time()
    rows = db.q("SELECT started_ts, ended_ts FROM live_sessions WHERE account_id=? AND started_ts>=? ORDER BY started_ts",
                (account_id, since))
    out = [(float(r["started_ts"]), float(r["ended_ts"] or now)) for r in rows if r["started_ts"]]
    start = None
    for r in db.q("SELECT ts, kind FROM events WHERE account_id=? AND kind IN ('live_start','live_end') AND ts>=? ORDER BY ts",
                  (account_id, since)):
        if r["kind"] == "live_start":
            if start is not None:
                out.append((start, start + 60))
            start = float(r["ts"])
        elif start is not None:
            out.append((start, float(r["ts"])))
            start = None
    if start is not None:
        acc = db.account(account_id)
        out.append((start, now if acc and acc.get("is_live") else start + 60))
    return sorted(out)


def check_reminders(engine, now: float | None = None) -> int:
    """Send the reminder for every account whose planned slot is close, once per slot, and clear the
    ticks of lives that are over. Returns how many reminders were sent."""
    now = time.time() if now is None else now
    db = engine.db
    lead = float(engine.settings.get("schedule.remind_minutes") or 0)
    keys = {r["key"] for r in db.q("SELECT key FROM meta WHERE key LIKE 'schedule\\_%' ESCAPE '\\'")}
    sent = 0
    for acc in db.accounts():
        aid = acc["id"]
        if _key("ticks", aid) in keys:
            load_ticks(db, acc)                              # clears the ticks of a live that has ended
        if lead <= 0 or _key("plan", aid) not in keys or acc.get("is_live"):
            continue
        plan = load(db, aid)
        already = float(_read(db, _key("reminded", aid)) or 0)
        due = due_reminder(plan, now, lead, already)
        if due is None:
            continue
        start, slot = due
        _write(db, _key("reminded", aid), start)             # first, so a fault below cannot repeat the alert
        done, total = progress(plan, load_ticks(db, acc))
        title, body = reminder_text(engine.who(acc), start, slot, now, done, total)
        engine.emit_event("live_reminder", title, body, acc, data={"slot": slot, "start": start})
        sent += 1
    return sent


async def reminder_loop(engine) -> None:
    """Runs for as long as the app does: looks at the plans twice a minute."""
    await asyncio.sleep(20)
    while True:
        try:
            check_reminders(engine)
        except Exception:  # noqa: BLE001 - a fault in one round must not end the reminders
            log.exception("live reminders")
        await asyncio.sleep(REMIND_EVERY)
