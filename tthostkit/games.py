"""Giveaways and chat polls, worked out from what the app reads of a live. No Qt, no network.

The app only READS a live. It cannot post in the chat, so nothing here announces anything: the host
says the rules out loud, viewers type, and the app counts what it saw.

Giveaway: everyone in a live who meets the user's rule is an entrant; winners are drawn with the
operating system's random source (`secrets`), and every draw is written to a log (who, when, the rule
in plain words, how many entered, whether it was a re-draw) so the result can be shown to viewers.

Poll: each option has a keyword or number; one vote per person from the chat lines inside a time
window; first or last vote counts.

People on the list of people who are not stored are never entrants, voters, winners or names in a log."""
from __future__ import annotations

import json
import re
import secrets
import time
from typing import Any, Callable, Iterable

from . import i18n
from .insights import _name, _uid
from .i18n import ntr, tr

KeptOut = Callable[[Any, Any], bool]
LOG_KEEP = 200            # draws kept per account
MAX_WINNERS = 50
MAX_OPTIONS = 8


def _norm(s: Any) -> str:
    return " ".join(str(s or "").casefold().split())


def _handle(s: Any) -> str:
    return str(s or "").strip().lstrip("@").casefold()


def _words(text: Any) -> list[str]:
    """The words of a chat line, lower case, punctuation and emoji dropped: "Pizza!!" -> ["pizza"]."""
    return re.findall(r"\w+", str(text or "").casefold(), flags=re.UNICODE)


def has_phrase(text: Any, phrase: Any) -> bool:
    """Whether a chat line contains a keyword as whole words: "1" is in "1 please" but not in "11"."""
    want = _words(phrase)
    if not want:
        return False
    have = _words(text)
    n = len(want)
    return any(have[i:i + n] == want for i in range(len(have) - n + 1))


def person(u: dict | None) -> dict:
    h, nick = _name(u)
    return {"id": str((u or {}).get("id") or ""), "handle": h, "nickname": nick}


def shown_name(p: dict | None) -> str:
    p = p or {}
    return (p.get("nickname") or "").strip() or (("@" + p["handle"]) if p.get("handle") else tr("A viewer"))


def _is_out(kept_out: KeptOut | None, u: dict | None) -> bool:
    if kept_out is None:
        return False
    u = u or {}
    try:
        return bool(kept_out(u.get("id"), u.get("handle")))
    except Exception:  # noqa: BLE001 - when the check itself fails, leave the person out
        return True


# -- giveaway ----------------------------------------------------------------------------------------
def make_rule(keyword: str = "", gifted: bool = False, min_diamonds: int = 0, followed: bool = False,
              match: str = "all", weight: str = "one", entry_cap: int = 0) -> dict:
    """A giveaway rule. A viewer must have commented `keyword` (when given), sent a gift (`gifted`) worth
    at least `min_diamonds` in total, and followed during the live (`followed`): all of the conditions
    that are switched on (`match` "all") or any one of them ("any"). With no condition, everyone who
    commented, gifted or followed is in. `weight` "one" = one entry each; "entries" = one entry per
    qualifying action (each keyword comment, each gift, the follow), at most `entry_cap` each (0 = no cap)."""
    md = max(0, int(min_diamonds or 0))
    return {"keyword": " ".join(str(keyword or "").split())[:60], "gifted": bool(gifted) or md > 0, "min_diamonds": md,
            "followed": bool(followed), "match": "any" if match == "any" else "all",
            "weight": "entries" if weight == "entries" else "one", "entry_cap": max(0, int(entry_cap or 0))}


def rule_text(rule: dict) -> str:
    """The rule in plain words, as it can be read to viewers."""
    parts = []
    if rule.get("keyword"):
        parts.append(tr('commented "{keyword}"', keyword=rule['keyword']))  # i18n: goes into "Everyone who {a}"
    if rule.get("gifted"):
        md = int(rule.get("min_diamonds") or 0)
        # i18n: goes into "Everyone who {a}"
        parts.append(tr("sent gifts worth at least {md} diamonds", md=i18n.fmt_int(md)) if md > 0 else tr("sent a gift"))
    if rule.get("followed"):
        parts.append(tr("followed during the live"))  # i18n: goes into "Everyone who {a}"
    either = rule.get("match") == "any"
    # i18n: in these, {a} {b} {c} are what a viewer did: commented "word" / sent a gift / followed during the live
    if not parts:
        who = tr("Everyone who commented, sent a gift or followed during the live")
    elif len(parts) == 1:
        who = tr("Everyone who {a}", a=parts[0])
    elif len(parts) == 2:
        who = tr("Everyone who {a} or {b}", a=parts[0], b=parts[1]) if either else tr("Everyone who {a} and {b}", a=parts[0], b=parts[1])
    else:
        who = (tr("Everyone who {a} or {b} or {c}", a=parts[0], b=parts[1], c=parts[2]) if either else
               tr("Everyone who {a} and {b} and {c}", a=parts[0], b=parts[1], c=parts[2]))
    if rule.get("weight") == "entries":
        cap = int(rule.get("entry_cap") or 0)
        how = tr("one entry for each time, at most {cap} each", cap=cap) if cap else tr("one entry for each time")
    else:
        how = tr("one entry each")
    # i18n: the rule of a giveaway: {who} is "Everyone who sent a gift", {how} is "one entry each"
    return tr("{who}: {how}.", who=who, how=how)


def entrants(events: Iterable[dict], rule: dict, host: str = "", exclude: Iterable[Any] = (),
             kept_out: KeptOut | None = None) -> list[dict]:
    """Who is in the draw. `events` are a live's records ({"t": "comment"|"gift"|"follow", "user", ...}).
    `exclude` holds user ids and usernames to leave out (earlier winners, people the user chose); the host
    and anyone on the list of people who are not stored are always left out.
    Returns [{id, handle, nickname, entries, keyword_comments, gifts, diamonds, followed}], most entries
    first then by name, so the list reads the same every time."""
    host_h = _handle(host)
    out_ids = {str(x).strip() for x in exclude if str(x or "").strip()}
    out_handles = {_handle(x) for x in exclude if str(x or "").strip()}
    kw = rule.get("keyword") or ""
    people: dict[str, dict] = {}
    for e in events:
        t = e.get("t")
        if t not in ("comment", "gift", "follow"):
            continue
        u = e.get("user") if isinstance(e.get("user"), dict) else None
        uid = _uid(u)
        if not uid:
            continue
        p = people.get(uid)
        if p is None:
            p = people[uid] = {**person(u), "key": uid, "keyword_comments": 0, "comments": 0, "gifts": 0, "diamonds": 0,
                               "followed": False}
        else:
            h, nick = _name(u)
            p["handle"], p["nickname"] = h or p["handle"], nick or p["nickname"]
        if t == "comment":
            p["comments"] += 1
            if kw and has_phrase(e.get("text"), kw):
                p["keyword_comments"] += 1
        elif t == "gift":
            p["gifts"] += 1
            p["diamonds"] += int(e.get("diamonds") or 0)
        else:
            p["followed"] = True
    rows = []
    md = int(rule.get("min_diamonds") or 0)
    cap = int(rule.get("entry_cap") or 0)
    for p in people.values():
        if (host_h and _handle(p["handle"]) == host_h) or p["id"] in out_ids or p["key"] in out_ids \
                or (p["handle"] and _handle(p["handle"]) in out_handles) or _is_out(kept_out, p):
            continue
        checks, acts = [], 0
        if kw:
            checks.append(p["keyword_comments"] > 0)
            acts += p["keyword_comments"]
        if rule.get("gifted"):
            ok = p["gifts"] > 0 and p["diamonds"] >= md
            checks.append(ok)
            acts += p["gifts"] if ok else 0
        if rule.get("followed"):
            checks.append(p["followed"])
            acts += 1 if p["followed"] else 0
        if not checks:                                   # no condition: taking part at all is enough
            ok, acts = True, p["comments"] + p["gifts"] + (1 if p["followed"] else 0)
        else:
            ok = any(checks) if rule.get("match") == "any" else all(checks)
        if not ok:
            continue
        n = max(1, acts) if rule.get("weight") == "entries" else 1
        if cap and rule.get("weight") == "entries":
            n = min(n, cap)
        rows.append({"id": p["id"], "handle": p["handle"], "nickname": p["nickname"], "entries": n,
                     "keyword_comments": p["keyword_comments"], "gifts": p["gifts"], "diamonds": p["diamonds"],
                     "followed": p["followed"]})
    rows.sort(key=lambda r: (-r["entries"], _norm(r["nickname"] or r["handle"]), r["id"]))
    return rows


def pick(rows: list[dict], winners: int = 1, rng: Any = None) -> list[dict]:
    """Draw `winners` different people. Each person's chance is their share of all entries. The draw uses
    the operating system's random source unless `rng` (anything with randbelow(n)) is given for a test."""
    rng = rng or secrets
    pool = [r for r in rows if int(r.get("entries") or 0) > 0]
    out = []
    for _ in range(max(0, min(int(winners), len(pool), MAX_WINNERS))):
        total = sum(int(r["entries"]) for r in pool)
        ticket = rng.randbelow(total)
        for i, r in enumerate(pool):
            ticket -= int(r["entries"])
            if ticket < 0:
                out.append(pool.pop(i))
                break
    return out


def draw(events: Iterable[dict], rule: dict, winners: int = 1, host: str = "", exclude: Iterable[Any] = (),
         kept_out: KeptOut | None = None, redraw_of: str = "", live: str = "", now: float | None = None,
         rng: Any = None) -> dict:
    """One draw, ready for the log: {"id", "ts", "live" (which live, in words), "rule", "rule_text",
    "entrants", "entries", "winners": [{id, handle, nickname, entries}], "redraw_of" (the id of the draw
    this one replaces, or "")}. No winners when nobody met the rule."""
    rows = entrants(events, rule, host, exclude, kept_out)
    won = pick(rows, winners, rng)
    return {"id": secrets.token_hex(6), "ts": time.time() if now is None else now, "live": str(live or ""),
            "rule": dict(rule), "rule_text": rule_text(rule), "entrants": len(rows),
            "entries": sum(r["entries"] for r in rows),
            "winners": [{"id": w["id"], "handle": w["handle"], "nickname": w["nickname"], "entries": w["entries"]} for w in won],
            "redraw_of": str(redraw_of or "")}


def draw_text(d: dict) -> str:
    """One draw in a few plain lines, to copy or read out as proof of a fair draw."""
    when = i18n.strftime("%d %B %Y, %H:%M:%S", d.get("ts") or 0)
    names = ", ".join(shown_name(w) for w in d.get("winners") or []) or tr("nobody (no one met the rule)")
    n, e = int(d.get("entrants") or 0), int(d.get("entries") or 0)
    if d.get("redraw_of"):
        head = tr("Re-draw on {when}, {live}", when=when, live=d['live']) if d.get("live") else tr("Re-draw on {when}", when=when)
    else:
        head = tr("Draw on {when}, {live}", when=when, live=d['live']) if d.get("live") else tr("Draw on {when}", when=when)
    lines = [head,
             tr("Rule: {rule}", rule=d.get('rule_text') or ''),
             (ntr("{n} person entered with {entries} entries", "{n} people entered with {entries} entries", n, entries=i18n.fmt_int(e)) if e != n else
              ntr("{n} person entered", "{n} people entered", n)),
             ntr("Winner: {names}", "Winners: {names}", len(d.get('winners') or []), names=names),
             tr("Drawn at random by this computer's secure random source.")]
    return "\n".join(lines)


def previous_winners(log: Iterable[dict]) -> set[str]:
    """Ids and usernames of everyone who has won before, for "exclude previous winners"."""
    out: set[str] = set()
    for d in log:
        for w in d.get("winners") or []:
            if w.get("id"):
                out.add(str(w["id"]))
            if w.get("handle"):
                out.add(_handle(w["handle"]))
    return out


def scrub_log(log: list[dict], kept_out: KeptOut | None) -> tuple[list[dict], bool]:
    """The log without anyone on the list of people who are not stored. Returns (log, whether it changed)."""
    if kept_out is None:
        return log, False
    changed, out = False, []
    for d in log:
        keep = [w for w in d.get("winners") or [] if not _is_out(kept_out, w)]
        if len(keep) != len(d.get("winners") or []):
            changed = True
            d = {**d, "winners": keep, "removed": int(d.get("removed") or 0) + len(d.get("winners") or []) - len(keep)}
        out.append(d)
    return out, changed


def _log_key(account_id: int) -> str:
    return f"giveaway_log:{int(account_id)}"


def load_log(db, account_id: int, kept_out: KeptOut | None = None) -> list[dict]:
    """The account's draws, oldest first. Anyone erased since is taken out of the stored log as it is read."""
    r = db.one("SELECT value FROM meta WHERE key=?", (_log_key(account_id),))
    try:
        log = json.loads(r["value"]) if r and r["value"] else []
    except (ValueError, TypeError):
        log = []
    log = [d for d in log if isinstance(d, dict)]
    log, changed = scrub_log(log, kept_out)
    if changed:
        db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (_log_key(account_id), json.dumps(log, ensure_ascii=False)))
    return log


def add_to_log(db, account_id: int, d: dict) -> list[dict]:
    """Append one draw (the newest `LOG_KEEP` are kept). One transaction. Returns the log."""
    key = _log_key(account_id)

    def work(c) -> list[dict]:
        r = c.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        try:
            log = json.loads(r["value"]) if r and r["value"] else []
        except (ValueError, TypeError):
            log = []
        log = [x for x in log if isinstance(x, dict)][-(LOG_KEEP - 1):] + [d]
        c.execute("INSERT OR REPLACE INTO meta VALUES(?, ?)", (key, json.dumps(log, ensure_ascii=False)))
        return log
    return db.write(work)


def forget(db, kept_out: KeptOut) -> int:
    """Take people who are now on the list out of every account's draw log. Returns the logs changed."""
    n = 0
    for r in db.q("SELECT key, value FROM meta WHERE key LIKE 'giveaway\\_log:%' ESCAPE '\\'"):
        try:
            log = [d for d in json.loads(r["value"] or "[]") if isinstance(d, dict)]
        except (ValueError, TypeError):
            continue
        log, changed = scrub_log(log, kept_out)
        if changed:
            db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (r["key"], json.dumps(log, ensure_ascii=False)))
            n += 1
    return n


# -- polls -------------------------------------------------------------------------------------------
def parse_options(text: str) -> list[dict]:
    """Options as the user typed them, one per line: "1 = Pizza", "2: Burgers" or just "pizza" (the word
    is then both what viewers type and the name). Returns [{key, label}], at most eight, keys unique."""
    out, seen = [], set()
    for line in str(text or "").splitlines():
        line = " ".join(line.split())
        if not line:
            continue
        m = re.match(r"^(.{1,30}?)\s*[=:]\s*(.+)$", line)
        key, label = (m.group(1), m.group(2)) if m else (line, line)
        key = " ".join(_words(key))
        if not key or key in seen or len(out) >= MAX_OPTIONS:
            continue
        seen.add(key)
        out.append({"key": key, "label": label.strip()[:60]})
    return out


def say_text(question: str, options: list[dict]) -> str:
    """What the host says to open the poll. The app cannot write in the chat, so the host says it."""
    # i18n: what to type in the chat to vote, and what it stands for: "1 for Pizza"
    bits = [tr("{key} for {label}", key=o['key'], label=o['label']) if _norm(o["key"]) != _norm(o["label"]) else str(o["key"]) for o in options]
    if not bits:
        return ""
    # i18n: said out loud by the host: "Type 1 for Pizza, 2 for Pasta or 3 for Salad."
    tail = tr("Type {list} or {last}.", list=", ".join(bits[:-1]), last=bits[-1]) if len(bits) > 1 else tr("Type {last}.", last=bits[-1])
    q = " ".join(str(question or "").split())
    if q and not q.endswith(("?", ".", "!")):
        q += "?"
    return f"{q} {tail}" if q else tail


class Poll:
    """One running poll. Feed it the live's comment records as they arrive.

    A chat line counts when it was written inside the window, by someone other than the host, and
    contains exactly one option's keyword as whole words (a line naming two options is ignored).
    One vote per person: their first one (`mode` "first") or their latest ("last")."""

    def __init__(self, options: list[dict], window_s: float = 60, mode: str = "first", question: str = "",
                 host: str = "", kept_out: KeptOut | None = None, now: float | None = None):
        self.options = [{"key": o["key"], "label": o.get("label") or o["key"]} for o in options][:MAX_OPTIONS]
        self.window = max(5.0, float(window_s))
        self.mode = "last" if mode == "last" else "first"
        self.question = " ".join(str(question or "").split())
        self.host = _handle(host)
        self.kept_out = kept_out
        self.started = time.time() if now is None else float(now)
        self.ended: float | None = None
        self._votes: dict[str, str] = {}   # person -> option key
        self.ignored = 0                     # lines that named more than one option

    def end_ts(self) -> float:
        return self.ended if self.ended is not None else self.started + self.window

    def open(self, now: float) -> bool:
        return self.ended is None and now < self.started + self.window

    def feed(self, record: dict) -> bool:
        """Count one record. Returns True when it changed the tally."""
        if record.get("t") != "comment":
            return False
        ts = record.get("ts")
        if not isinstance(ts, (int, float)) or ts < self.started or ts > self.end_ts():
            return False
        u = record.get("user") if isinstance(record.get("user"), dict) else None
        uid = _uid(u)
        if not uid or (self.host and _handle((u or {}).get("handle")) == self.host) or _is_out(self.kept_out, u):
            return False
        hits = [o["key"] for o in self.options if has_phrase(record.get("text"), o["key"])]
        if len(hits) != 1:
            self.ignored += len(hits) > 1
            return False
        if self.mode == "first" and uid in self._votes:
            return False
        changed = self._votes.get(uid) != hits[0]
        self._votes[uid] = hits[0]
        return changed

    def end(self, now: float | None = None) -> None:
        """Close the poll now (before its time is up)."""
        if self.ended is None:
            now = time.time() if now is None else float(now)
            self.ended = min(now, self.started + self.window)

    def state(self, now: float | None = None) -> dict:
        """{"question", "options": [{key, label, votes, pct}], "total", "open", "remaining" (seconds),
        "leaders": [keys with the most votes; empty with no votes], "tie", "mode"}."""
        now = time.time() if now is None else float(now)
        if self.kept_out is not None and self._votes:   # someone erased while the poll runs: their vote goes too
            self._votes = {k: v for k, v in self._votes.items() if not _is_out(self.kept_out, {"id": k, "handle": k})}
        tally = {o["key"]: 0 for o in self.options}
        for k in self._votes.values():
            if k in tally:
                tally[k] += 1
        total = sum(tally.values())
        top = max(tally.values(), default=0)
        leaders = [k for k, v in tally.items() if v == top and top > 0]
        return {"question": self.question,
                "options": [{"key": o["key"], "label": o["label"], "votes": tally[o["key"]],
                             "pct": round(tally[o["key"]] / total * 100, 1) if total else 0.0} for o in self.options],
                "total": total, "open": self.open(now), "remaining": max(0.0, self.started + self.window - now) if self.ended is None else 0.0,
                "leaders": leaders, "tie": len(leaders) > 1, "mode": self.mode}

    def result_text(self, now: float | None = None) -> str:
        """The outcome in one sentence."""
        st = self.state(now)
        if not st["total"]:
            return tr("Nobody voted.")
        by = {o["key"]: o for o in st["options"]}
        names = [by[k]["label"] for k in st["leaders"]]
        n = by[st["leaders"][0]]["votes"]
        if st["tie"]:
            return ntr("A tie between {names} and {last}, with {n} vote each out of {total}.",
                       "A tie between {names} and {last}, with {n} votes each out of {total}.", n,
                       names=', '.join(names[:-1]), last=names[-1], total=i18n.fmt_int(st['total']))
        return ntr("{name} wins with {n} vote out of {total} ({pct} %).", "{name} wins with {n} votes out of {total} ({pct} %).", n,
                   name=names[0], total=i18n.fmt_int(st['total']), pct=i18n.fmt_num(by[st['leaders'][0]]['pct'], 0))
