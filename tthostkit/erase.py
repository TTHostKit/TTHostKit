"""Erasing one person on request: a viewer asks the host to remove what the app holds about them.

`preview` counts what there is, `erase` removes it, and a list of scrambled marks keeps the person from
being written down again at the next live. No Qt here.

Where a person is kept, and what happens to it:
  the database      remembered viewers, sightings, guests, follower lists, the private note and the activity
                    entries that name them: deleted in one transaction. The daily copies of the database
                    (Backups), the copies an import leaves there (before-import, replaced) and the copy made
                    before an upgrade are cleaned the same way.
  chat logs         their own lines (comments, gifts, follows, shares, joins) are dropped, and they are taken
                    out of the lists inside other lines (guests, rankings, likes, the audience, game scores).
                    A rival host in a battle keeps the score and loses the name. Every other line stays as it
                    was, byte for byte. The log of a live that is still on is left alone and reported.
  summaries         the small file kept per finished live so its log is not parsed again (Cache/summaries):
                    the one of every log that was rewritten is removed, and made again without them.
  pictures          their saved picture (Cache/avatars/viewers).
  Triggers          the gift lines written for other tools (Triggers/events.jsonl).
  settings          their username on the "Extra people to spot" list.
Not erased, and said so on screen: recordings, clips, screenshots and cards (a video or a picture cannot
have one person taken out of it), files that were exported, what other people typed about them, and the
totals of a live (plain numbers).

A person is matched by their user id. The username is used only where an id is missing: on a record that
carries none, or when the request itself names no id. The display name is never used: two people can
share one."""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import secrets
import sqlite3
import time
from pathlib import Path
from typing import Any, Callable, Iterable

from . import paths
from . import i18n
from .i18n import tr, ntr, N_

log = logging.getLogger("tthostkit.erase")

OWN = {"comment": "comments", "gift": "gifts", "follow": "follows", "share": "shares", "join": "joins"}
LISTS = ("guests", "top", "by", "rows")  # the lists of people inside a chat-log line
GONE = "erased"                          # stands where a battle host's id was
TEMP_SUFFIX = ".erasing"                 # a log being rewritten, beside the log, for a moment
EXPORT_TEXT = (".csv", ".txt", ".html", ".htm", ".json", ".md")
EXPORT_MAX = 20 * 1024 * 1024
TABLES = (("viewers", "users_cache"), ("sightings", "sightings"), ("guests", "guests"), ("relations", "relations"))
CHAT = ("comments", "gifts", "diamonds", "follows", "shares", "joins", "other", "mentions")
NOT_ERASED = N_("Not removed: recordings, clips, screenshots and cards. A video or a picture cannot have one person "
                "taken out of it, so delete the file itself if it shows them. Files you exported, what other people "
                "typed about them, and the totals of a live (plain numbers) also stay.")


def _handle(h: Any) -> str:
    return str(h or "").strip().lstrip("@").lower()


class Who:
    """One person as the stores know them: their user id, and the usernames they are found by where a
    record carries no id."""

    def __init__(self, ids: Iterable[Any] = (), handles: Iterable[Any] = (), nickname: str = ""):
        self.ids = frozenset(i for i in (str(x or "").strip() for x in ids) if i)
        self.handles = frozenset(h for h in (_handle(x) for x in handles) if h)
        self.nickname = str(nickname or "")

    def __bool__(self) -> bool:
        return bool(self.ids or self.handles)

    def hit(self, user_id: Any, handle: Any = "") -> bool:
        """Whether a stored record with this id and username is about this person."""
        uid = str(user_id or "").strip()
        if uid and self.ids:
            return uid in self.ids  # both have an id: the id alone decides, whatever the names say
        h = _handle(handle)
        return bool(h) and h in self.handles

    def needles(self) -> list[str]:
        return sorted(self.ids | self.handles)


def find(db, user: dict | None) -> Who:
    """The person a request means. user: {id and/or handle, nickname}. With an id, the usernames the app
    has seen them under are added (for records without an id). With a username alone, the id is taken up
    when the database knows exactly one for it."""
    u = user if isinstance(user, dict) else {}
    uid = str(u.get("id") or u.get("user_id") or "").strip()
    handle = _handle(u.get("handle"))
    ids, handles = ({uid} if uid else set()), ({handle} if handle else set())
    tables = [t for _n, t in TABLES]
    try:
        if uid:
            for t in tables:
                handles |= {_handle(r[0]) for r in db.q(f"SELECT DISTINCT handle FROM {t} WHERE user_id=?", (uid,))}
        elif handle:
            found: set[str] = set()
            for t in tables:
                found |= {str(r[0]) for r in db.q(f"SELECT DISTINCT user_id FROM {t} WHERE lower(handle)=? "
                                                  "AND COALESCE(user_id, '')!=''", (handle,))}
            if len(found) == 1:
                ids = found
    except sqlite3.Error:
        pass
    return Who(ids, handles, str(u.get("nickname") or ""))


def is_watched(db, who: Who) -> bool:
    """True when this person is one of the accounts the app watches: that is removed with Remove account."""
    for a in db.accounts():
        if (a.get("user_id") and str(a["user_id"]) in who.ids) or _handle(a.get("handle")) in who.handles:
            return True
    return False


# -- the list of people who are not stored again ---------------------------------------------------
def mark(salt: str, kind: str, value: str) -> str:
    """A scrambled user id ('i'), a username erased without an id ('h'), or a username that counts only on
    a record without an id ('f'). The list holds these, never the id or the name itself."""
    return hashlib.sha256(f"{salt}|{kind}:{value}".encode("utf-8")).hexdigest()[:32]


def _marks_of(salt: str, who: Who) -> set[str]:
    if who.ids:
        return {mark(salt, "i", i) for i in who.ids} | {mark(salt, "f", h) for h in who.handles}
    return {mark(salt, "h", h) for h in who.handles}


_MEMO: list = [None]  # (the marks the answers were worked out for, the answers); swapped whole, never mixed


def kept_out(db, user_id: Any, handle: Any = "") -> bool:
    """True for a person on the list: nothing about them is to be written."""
    salt, marks = db.erased_marks()
    if not marks:
        return False
    uid, h = str(user_id or "").strip(), _handle(handle)
    state = _MEMO[0]
    if state is None or state[0] is not marks or len(state[1]) > 50000:
        state = _MEMO[0] = (marks, {})
    memo = state[1]
    got = memo.get((uid, h))
    if got is None:
        got = bool((uid and mark(salt, "i", uid) in marks)
                   or (h and (mark(salt, "h", h) in marks or (not uid and mark(salt, "f", h) in marks))))
        memo[(uid, h)] = got
    return got


def _remember(c: sqlite3.Connection, who: Who) -> None:
    rows = {r[0]: r[1] for r in c.execute("SELECT key, value FROM meta WHERE key IN ('erase_salt', 'erased_people')")}
    salt = rows.get("erase_salt") or secrets.token_hex(16)
    try:
        marks = {str(m) for m in json.loads(rows.get("erased_people") or "[]")}
    except (ValueError, TypeError):
        marks = set()
    marks |= _marks_of(salt, who)
    c.execute("INSERT OR REPLACE INTO meta VALUES('erase_salt', ?)", (salt,))
    c.execute("INSERT OR REPLACE INTO meta VALUES('erased_people', ?)", (json.dumps(sorted(marks)),))


def allow_again(db, user: dict | None) -> bool:
    """Take a person off the list, so the app stores what they do again. True when they were on it."""
    who = find(db, user)

    def work(c: sqlite3.Connection) -> bool:
        rows = {r[0]: r[1] for r in c.execute("SELECT key, value FROM meta WHERE key IN ('erase_salt', 'erased_people')")}
        try:
            marks = {str(m) for m in json.loads(rows.get("erased_people") or "[]")}
        except (ValueError, TypeError):
            marks = set()
        salt = rows.get("erase_salt") or ""
        mine = {mark(salt, k, v) for k, vals in (("i", who.ids), ("f", who.handles), ("h", who.handles)) for v in vals}
        if not marks & mine:
            return False
        c.execute("INSERT OR REPLACE INTO meta VALUES('erased_people', ?)", (json.dumps(sorted(marks - mine)),))
        return True
    try:
        return bool(db.write(work))
    finally:
        db.erased_changed()


def on_list(db, user: dict | None) -> bool:
    """Whether this person is on the list of people who are not stored."""
    u = user if isinstance(user, dict) else {}
    return kept_out(db, u.get("id") or u.get("user_id"), u.get("handle"))


def guard(db) -> Callable[[dict], dict | None]:
    """For the writer of a chat log (LiveSession.keep_out): given a line, the line without the people on
    the list, or None when nothing of it is left."""
    def keep_out(rec: dict) -> dict | None:
        try:
            if not db.erased_marks()[1]:
                return rec
            return scrub(rec, lambda uid, h="": kept_out(db, uid, h))[0]
        except Exception:  # noqa: BLE001 - a fault here must not cost the live its chat log
            log.exception("checking a chat line against the erased people")
            return rec
    return keep_out


def holds_back(db, payload: Any) -> bool:
    """For the engine: True when what a live room just reported was done by, or is about, a person on the
    list, so no database row, activity entry, picture or trigger line is made from it."""
    try:
        if not isinstance(payload, dict) or not db.erased_marks()[1]:
            return False
        for key in ("user", "guest"):
            u = payload.get(key)
            if isinstance(u, dict) and kept_out(db, u.get("id"), u.get("handle")):
                return True
    except Exception:  # noqa: BLE001 - when in doubt the live carries on as before
        log.exception("checking a live event against the erased people")
    return False


# -- one line of a chat log ----------------------------------------------------------------------
def _listed(x: Any, hit: Callable[..., bool]) -> bool:
    if not isinstance(x, dict):
        return False
    u = x.get("user") if isinstance(x.get("user"), dict) else x
    return hit(u.get("id"), u.get("handle"))


def _side(s: Any, hit: Callable[..., bool]) -> Any:
    """One side of a battle without the person: a host keeps the score and loses id and names, a
    supporter is taken off the side's top list."""
    if not isinstance(s, dict):
        return s
    out = None
    if not str(s.get("id") or "").startswith("team:") and hit(s.get("id"), s.get("handle")):
        out = dict(s, id=GONE, handle="", nickname="")
    top = s.get("top")
    if isinstance(top, list):
        kept = [x for x in top if not (isinstance(x, dict) and hit(x.get("id"), x.get("handle")))]
        if len(kept) != len(top):
            out = dict(out or s, top=kept)
    members = s.get("members")
    if isinstance(members, list) and members:
        fixed = [dict(m, id=GONE, handle="", nickname="") if isinstance(m, dict) and hit(m.get("id"), m.get("handle")) else m
                 for m in members]
        if any(a is not b for a, b in zip(fixed, members)):
            out = dict(out or s, members=fixed)
            if out.get("team"):  # a team is called by its members' names
                from .battle import side_name
                out["nickname"] = side_name(out)
    return s if out is None else out


def scrub(rec: dict, hit: Callable[..., bool]) -> tuple[dict | None, str]:
    """One chat-log line without a person. hit(user id, username) says who they are.
    Returns (line, why): (None, "own") for a line that is theirs, (None or the changed line, "listed")
    when they were in a list inside it, and (the very same line, "") when it does not hold them.
    The line given is never changed; a changed one is a copy."""
    u = rec.get("user")
    if isinstance(u, dict) and hit(u.get("id"), u.get("handle")):
        return None, "own"
    new: dict | None = None
    for key in LISTS:
        lst = rec.get(key)
        if not isinstance(lst, list) or not lst:
            continue
        kept = [x for x in lst if not _listed(x, hit)]
        if len(kept) != len(lst):
            if not kept and key != "guests":  # an empty guest list still says "nobody on screen now"
                return None, "listed"
            new = dict(new or rec)
            new[key] = kept
    sides = rec.get("sides")
    if isinstance(sides, list):
        fixed = [_side(s, hit) for s in sides]
        if any(a is not b for a, b in zip(fixed, sides)):
            new = dict(new or rec)
            new["sides"] = fixed
    return (rec, "") if new is None else (new, "listed")


# -- files -----------------------------------------------------------------------------------------
def _norm(p: Any) -> str:
    return os.path.normcase(os.path.abspath(str(p)))


def _replace(path: Path, lines: list[bytes]) -> bool:
    """Put the new lines in the file's place in one step: written beside it first, then swapped in, so
    the log is whole at every moment. False when it could not be done (the file is in use)."""
    tmp = path.with_name(path.name + TEMP_SUFFIX)
    try:
        for attempt in range(4):
            try:
                with open(tmp, "wb") as fh:
                    fh.writelines(lines)
                    fh.flush()
                    os.fsync(fh.fileno())
                os.replace(tmp, path)
                return True
            except OSError:
                time.sleep(0.15 * (attempt + 1))  # a synced folder or a reader can hold the file for a moment
        return False
    finally:
        try:
            tmp.unlink()
        except OSError:
            pass


def _scan(path: Path, who: Who, apply: bool) -> tuple[dict[str, int] | None, str]:
    """Look through one JSON-lines file for the person and, with apply, rewrite it without them.
    Returns (counts, state): counts is None when the file does not hold them; state is "" or, when the
    file could not be rewritten, "failed" (in use) or "grew" (it was written to meanwhile)."""
    try:
        data = path.read_bytes()
    except OSError:
        return None, ""
    needles = [n.encode("utf-8") for n in who.needles()]
    if not any(n in data.lower() for n in needles):
        return None, ""
    counts = dict.fromkeys(CHAT, 0)
    out: list[bytes] = []
    for raw in data.splitlines(keepends=True):
        low = raw.lower()
        if not any(n in low for n in needles):
            out.append(raw)
            continue
        body = raw.rstrip(b"\r\n")
        try:
            rec = json.loads(body)
        except ValueError:
            rec = None
        if not isinstance(rec, dict):
            out.append(raw)  # a broken line (a crash in mid-write) is nobody's: left as it is
            continue
        new, why = scrub(rec, who.hit)
        if not why:
            out.append(raw)
            continue
        if why == "own":
            name = OWN.get(str(rec.get("t") or rec.get("type") or ""), "other")
            counts[name] += 1
            if name == "gifts":
                try:
                    counts["diamonds"] += int(rec.get("diamonds") or 0)
                except (TypeError, ValueError):
                    pass
        else:
            counts["mentions"] += 1
        if new is not None:
            out.append(json.dumps(new, ensure_ascii=False, default=str).encode("utf-8") + raw[len(body):])
    if not any(v for k, v in counts.items() if k != "diamonds"):
        return None, ""
    if apply:
        try:
            if path.stat().st_size != len(data):
                return counts, "grew"
        except OSError:
            return counts, "failed"
        if not _replace(path, out):
            return counts, "failed"
    return counts, ""


def _log_files(db, dp) -> list[Path]:
    """Every chat log: those in the chat folder, and those a saved live points at elsewhere (the folder
    setting may have been changed since)."""
    found: dict[str, Path] = {}
    for f, e in paths.walk(dp.chatlogs):
        try:
            if f.suffix.lower() == ".jsonl" and e.is_file():
                found[_norm(f)] = f
        except OSError:
            continue
    try:
        for r in db.q("SELECT DISTINCT chatlog_path FROM live_sessions WHERE COALESCE(chatlog_path, '')!=''"):
            p = Path(r[0])
            if _norm(p) not in found and p.suffix.lower() == ".jsonl" and p.is_file():
                found[_norm(p)] = p
    except sqlite3.Error:
        pass
    return [found[k] for k in sorted(found)]


def _open_logs(db, busy: Iterable[Any]) -> set[str]:
    """Logs of lives that are on now: what the engine says it is writing, and any live not yet ended."""
    out = {_norm(p) for p in busy or ()}
    try:
        out |= {_norm(r[0]) for r in db.q("SELECT chatlog_path FROM live_sessions WHERE ended_ts IS NULL "
                                          "AND COALESCE(chatlog_path, '')!=''")}
    except sqlite3.Error:
        pass
    return out


def _exports_naming(dp, who: Who) -> list[str]:
    """Exported text files (CSV, reports) in which the id or the username appears as a whole word."""
    pats = [re.compile(rb"(?<![a-z0-9._@])@?" + re.escape(n.encode("utf-8")) + rb"(?![a-z0-9_]|\.[a-z0-9_])")
            for n in who.needles()]
    out = []
    for f, e in paths.walk(dp.exports):
        try:
            if not e.is_file() or f.suffix.lower() not in EXPORT_TEXT or e.stat().st_size > EXPORT_MAX:
                continue
            data = f.read_bytes().lower()
        except OSError:
            continue
        if any(p.search(data) for p in pats):
            out.append(str(f))
    return sorted(out)


# -- the database ----------------------------------------------------------------------------------
def _where(who: Who, id_col: str = "user_id", handle_col: str = "handle") -> tuple[str, list[str]]:
    ids, hs = sorted(who.ids), sorted(who.handles)
    qi, qh = ",".join("?" * len(ids)), ",".join("?" * len(hs))
    if not ids:
        return f"lower({handle_col}) IN ({qh})", hs
    if not hs:
        return f"{id_col} IN ({qi})", ids
    return f"({id_col} IN ({qi}) OR (COALESCE({id_col}, '')='' AND lower({handle_col}) IN ({qh})))", ids + hs


def _event_ids(c: sqlite3.Connection, who: Who) -> list[int]:
    """Activity entries made about this person: a sighting, a keyword of theirs in chat, their arrival as
    a guest. They are found by the person saved with the entry, not by the words of its title."""
    cand: dict[int, str] = {}
    for n in who.needles():
        like = "%" + n.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        for r in c.execute("SELECT id, data FROM events WHERE data LIKE ? ESCAPE '\\'", (like,)):
            cand[r[0]] = r[1]
    hits = []
    for eid, data in cand.items():
        try:
            d = json.loads(data or "{}")
        except ValueError:
            continue
        if not isinstance(d, dict):
            continue
        u = d.get("user")
        if (isinstance(u, dict) and who.hit(u.get("id"), u.get("handle"))) or \
                (str(d.get("key") or "").startswith("user:") and who.hit(d.get("id"), d.get("handle"))):
            hits.append(eid)
    return hits


def _rows(c: sqlite3.Connection, who: Who, apply: bool) -> dict[str, int]:
    """Count, or with apply delete, the database rows about a person. The caller holds the transaction."""
    out: dict[str, int] = {}
    where, args = _where(who)
    for name, table in TABLES:
        if apply:
            out[name] = c.execute(f"DELETE FROM {table} WHERE {where}", args).rowcount
        else:
            out[name] = c.execute(f"SELECT COUNT(*) FROM {table} WHERE {where}", args).fetchone()[0]
    keys = sorted(who.ids | who.handles)
    note = f"lower(ltrim(user_key, '@')) IN ({','.join('?' * len(keys))})"
    if apply:
        out["notes"] = c.execute(f"DELETE FROM viewer_notes WHERE {note}", keys).rowcount
        c.execute(f"DELETE FROM viewer_note_log WHERE {note}", keys)       # every earlier version of the note goes too
    else:
        out["notes"] = c.execute(f"SELECT COUNT(*) FROM viewer_notes WHERE {note}", keys).fetchone()[0]
    ev = _event_ids(c, who)
    if apply:
        c.executemany("DELETE FROM events WHERE id=?", [(i,) for i in ev])
    out["activity"] = len(ev)
    return out


def _draws(db, who: Who, apply: bool) -> int:
    """Giveaway draws that name the person as a winner (the draw logs kept per account, see games.py).
    With apply the person is taken out of them; the draw itself stays, saying one winner was removed."""
    from . import games
    n = 0
    for r in db.q("SELECT value FROM meta WHERE key LIKE 'giveaway\\_log:%' ESCAPE '\\'"):
        try:
            log = json.loads(r["value"] or "[]")
        except (ValueError, TypeError):
            continue
        for d in log if isinstance(log, list) else []:
            if isinstance(d, dict):
                n += sum(1 for w in d.get("winners") or [] if isinstance(w, dict) and who.hit(w.get("id"), w.get("handle")))
    if apply and n:
        games.forget(db, who.hit)
    return n


def _copies(dp) -> list[Path]:
    """The other database files that hold the same people: the daily copies, the copies an import leaves
    (the one made before it and the database it replaced, see transfer.py), the copy made before an
    upgrade, and a damaged database that was moved aside."""
    from .paths import DB_STEMS
    db_file = Path(dp.db)
    out = []
    folder = Path(dp.root) / "Backups"
    for stem in dict.fromkeys((db_file.stem,) + DB_STEMS):   # the name of today and the name up to 2.1
        if folder.is_dir():
            out += sorted(folder.glob(f"{stem}-????-??-??.sqlite3"))
            out += sorted(folder.glob(f"{stem}.before-import-*.sqlite3"))
            out += sorted(folder.glob(f"{stem}.replaced-*{db_file.suffix}"))
        out += sorted(db_file.parent.glob(f"{stem}.before-v*.sqlite3"))
        out += sorted(db_file.parent.glob(f"{stem}.damaged-*.sqlite3"))
    return out


def _copy(path: Path, who: Who, apply: bool, remember: bool) -> int:
    """Rows about the person in one copy of the database; with apply they are deleted there too, and the
    copy is given the same do-not-store mark, so putting a copy back does not bring the person back."""
    c = sqlite3.connect(str(path), timeout=5)
    try:
        n = sum(_rows(c, who, False).values())
        if apply and (n or remember):
            c.execute("PRAGMA secure_delete=ON")
            _rows(c, who, True)
            if remember:
                _remember(c, who)
            c.commit()
        return n
    finally:
        c.close()


# -- the whole of it ---------------------------------------------------------------------------------
def _run(db, dp, user: dict | None, busy: Iterable[Any], settings, apply: bool, remember: bool) -> dict:
    who = find(db, user)
    u = user if isinstance(user, dict) else {}
    res: dict[str, Any] = {
        "person": {"id": next(iter(sorted(who.ids)), ""), "handle": _handle(u.get("handle")) or next(iter(sorted(who.handles)), ""),
                   "nickname": who.nickname},
        "watched": False, "kept_out": False, "chat": dict.fromkeys(CHAT, 0), "logs": 0, "open_logs": [], "failed": [],
        "db": {}, "draws": 0, "pictures": 0, "triggers": 0, "backups": 0, "backups_failed": [], "exports": [], "spot_list": False,
        "total": 0}
    if not who:
        raise ValueError(tr("Nobody to erase: a user id or a username is needed."))
    res["watched"] = is_watched(db, who)
    if res["watched"]:
        if apply:
            raise ValueError(tr("This is an account you watch. Remove the account instead."))
        return res
    # 1. the database, whole or not at all; the mark goes in with it, so nothing is written again meanwhile
    if apply:
        db.conn().execute("PRAGMA secure_delete=ON")  # what is deleted is wiped in the file, not only unlisted

        def work(c: sqlite3.Connection) -> dict[str, int]:
            rows = _rows(c, who, True)
            if remember:
                _remember(c, who)
            return rows
        try:
            res["db"] = db.write(work)
        finally:
            db.erased_changed()
        try:
            db.conn().execute("PRAGMA wal_checkpoint(TRUNCATE)")  # and not left in the journal beside it
        except sqlite3.Error:
            pass
    else:
        res["db"] = _rows(db.conn(), who, False)
    res["draws"] = _draws(db, who, apply)   # the giveaway logs: a winner's name is theirs to have removed
    res["kept_out"] = any(kept_out(db, i) for i in who.ids) or any(kept_out(db, "", h) for h in who.handles)
    # 2. chat logs
    live = _open_logs(db, busy)
    for f in _log_files(db, dp):
        is_open = _norm(f) in live
        counts, state = _scan(f, who, apply and not is_open)
        if counts is None:
            continue
        if is_open or state == "grew":
            res["open_logs"].append(str(f))
            continue
        if state:
            res["failed"].append(str(f))
            continue
        res["logs"] += 1
        for k, v in counts.items():
            res["chat"][k] += v
    # 3. gift lines written for other tools
    from . import overlay
    trig = overlay.trigger_file(dp.root)
    with overlay.TRIGGER_LOCK:   # the engine adds its lines under the same lock: none is lost to the swap
        counts, state = _scan(trig, who, apply)
    if counts is not None:
        if state:
            res["failed"].append(str(trig))
        else:
            res["triggers"] = sum(v for k, v in counts.items() if k != "diamonds")
    # 4. their picture
    for uid in who.ids:
        pic = dp.viewer_pic(uid)
        if pic.is_file():
            if apply:
                try:
                    pic.unlink()
                except OSError:
                    res["failed"].append(str(pic))
                    continue
            res["pictures"] += 1
    # 5. the "Extra people to spot" setting
    if settings is not None:
        from .logic import parse_handles
        listed = parse_handles(str(settings.get("audience.extra_handles") or ""))
        if any(h in who.handles for h in listed):
            res["spot_list"] = True
            if apply:
                settings.set_many({"audience.extra_handles": ", ".join(h for h in listed if h not in who.handles)})
    # 6. the copies of the database
    for f in _copies(dp):
        try:
            if _copy(f, who, apply, remember):
                res["backups"] += 1
        except (sqlite3.Error, OSError):
            res["backups_failed"].append(str(f))
    # what is not erased, but can be told
    res["exports"] = _exports_naming(dp, who)
    chat = sum(v for k, v in res["chat"].items() if k != "diamonds")
    res["total"] = chat + sum(res["db"].values()) + res["draws"] + res["pictures"] + res["triggers"] + int(res["spot_list"])
    return res


def preview(db, dp, user: dict | None, busy: Iterable[Any] = (), settings=None) -> dict:
    """What the app holds about one person, counted and not touched. user: {id and/or handle, nickname};
    busy: files being written now (Engine.busy_files). Returns
    {person, watched, kept_out, chat: {comments, gifts, diamonds, follows, shares, joins, other, mentions},
     logs, open_logs, failed, db: {viewers, sightings, guests, relations, notes, activity}, draws, pictures, triggers,
     backups, backups_failed, exports, spot_list, total}."""
    return _run(db, dp, user, busy, settings, False, False)


def erase(db, dp, user: dict | None, busy: Iterable[Any] = (), settings=None, remember: bool = True) -> dict:
    """Remove what the app holds about one person; the same shape as `preview`, saying what was removed.
    Safe to run again: a second run finds nothing. The log of a live that is still on is not touched and
    is listed in open_logs: run it again after that live ends. remember: also put the person on the list
    of people who are not stored again."""
    res = _run(db, dp, user, busy, settings, True, remember)
    _drop_summaries(dp)
    forget_caches()
    return res


def _drop_summaries(dp) -> int:
    """Remove the kept summaries of the lives whose logs were just rewritten: each holds a copy of the
    log's lines. (summaries.prune removes exactly those a changed log no longer stands behind.)"""
    try:
        from . import hostdata, summaries
    except ImportError:  # a version without summaries has nothing to drop
        return 0
    folders = {str(Path(dp.cache) / "summaries")}
    if getattr(hostdata, "_SUMMARIES", None):
        folders.add(str(hostdata._SUMMARIES))
    return sum(summaries.prune(f) for f in sorted(folders))


def forget_caches() -> None:
    """Let go of everything read from the chat logs, so no screen is served the erased person from memory."""
    from . import hostdata
    hostdata._CACHE.clear()
    with hostdata._CACHE.lock:
        del hostdata._SUPPORTERS[:]


def forget_in_engine(engine, db, user: dict | None) -> None:
    """Take the person out of what a running engine holds for the lives that are on: the latest chat
    lines and the latest gifts. (The rooms themselves go on showing them; nothing of it is written.)"""
    who = find(db, user)
    for name in ("chat_buffers", "_recent_gifts"):
        for q in list((getattr(engine, name, None) or {}).values()):
            for item in list(q):
                p = item[1] if isinstance(item, tuple) and len(item) == 2 else item
                u = p.get("user") if isinstance(p, dict) else None
                if isinstance(u, dict) and who.hit(u.get("id"), u.get("handle")):
                    try:
                        q.remove(item)
                    except ValueError:
                        pass


def summary(res: dict) -> list[str]:
    """What a preview or a result holds, as short lines for a person to read. Empty when there is nothing."""
    out = []
    c = res.get("chat") or {}
    bits = [text for count, text in (
        (c.get("comments"), ntr("{n} comment", "{n} comments", c.get("comments") or 0)),
        (c.get("gifts"), ntr("{n} gift", "{n} gifts", c.get("gifts") or 0)),
        (c.get("follows"), ntr("{n} follow", "{n} follows", c.get("follows") or 0)),
        (c.get("shares"), ntr("{n} share", "{n} shares", c.get("shares") or 0)),
        (c.get("joins"), ntr("{n} join", "{n} joins", c.get("joins") or 0)),
        (c.get("other"), ntr("{n} other line", "{n} other lines", c.get("other") or 0))) if count]
    if bits:
        logs, what = res.get('logs', 0), ", ".join(bits)
        out.append(ntr("Chat of {n} live: {what} ({diamonds} diamonds)", "Chat of {n} lives: {what} ({diamonds} diamonds)", logs,
                       what=what, diamonds=i18n.fmt_int(c['diamonds'])) if c.get("diamonds") else
                   ntr("Chat of {n} live: {what}", "Chat of {n} lives: {what}", logs, what=what))
    if c.get("mentions"):
        out.append(ntr("Lists inside chat logs (guests, rankings, likes, audience, battles): {n} line",
                       "Lists inside chat logs (guests, rankings, likes, audience, battles): {n} lines", c['mentions']))
    d = res.get("db") or {}
    if d.get("viewers"):
        out.append(ntr("{n} remembered viewer", "{n} remembered viewers", d["viewers"]))
    if d.get("sightings"):
        out.append(ntr("{n} sighting", "{n} sightings", d["sightings"]))
    if d.get("guests"):
        out.append(ntr("{n} guest record", "{n} guest records", d["guests"]))
    if d.get("relations"):
        out.append(ntr("{n} follower list entry", "{n} follower list entries", d["relations"]))
    if d.get("notes"):
        out.append(ntr("{n} private note", "{n} private notes", d["notes"]))
    if d.get("activity"):
        out.append(ntr("{n} activity entry", "{n} activity entries", d["activity"]))
    if res.get("draws"):
        out.append(ntr("{n} win in a giveaway draw", "{n} wins in giveaway draws", res["draws"]))
    if res.get("pictures"):
        out.append(ntr("{n} saved picture", "{n} saved pictures", res["pictures"]))
    if res.get("triggers"):
        out.append(ntr("{n} gift trigger line", "{n} gift trigger lines", res["triggers"]))
    if res.get("spot_list"):
        out.append(tr("Their username on the \"Extra people to spot\" list"))
    if res.get("backups"):
        out.append(ntr("The same entries in {n} database copy", "The same entries in {n} database copies", res['backups']))
    return out
