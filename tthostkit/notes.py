"""Notes people share: a note about a viewer, and a handover note on each watched account.

A viewer's note lives where it always has, in `viewer_notes` (one current text per person). Beside it,
`viewer_note_log` keeps every version with who wrote it and when, so "last edited by Maya, 2 h ago" can be
shown and nothing typed is ever lost: when two people edit the same note the later save is the one shown,
the earlier one stays in the log, and the later writer is told that the note had changed under them.

A handover note is a short text on an account "for whoever is on next". Every save is a new row in
`handover_notes`; the newest row is the note, the rest is its history.

Notes are plain text. They are cut to a length, control characters are dropped, and every screen shows
them as text, never as markup. No Qt in this file."""
from __future__ import annotations

import time
import unicodedata
from .i18n import tr

NOTE_MAX = 2000        # a note about a viewer
HANDOVER_MAX = 500     # a handover note
AUTHOR_MAX = 40
HISTORY = 30
ON_THE_PC = ""         # the author of a note written before authors were kept


def clean(text, limit: int) -> str:
    """Plain text: line ends made the same, control characters dropped, cut to `limit` characters."""
    text = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(ch for ch in text if ch in "\n\t" or unicodedata.category(ch)[0] != "C")
    return text.strip()[:limit].strip()


def _author(name) -> str:
    return " ".join(clean(name, 200).split())[:AUTHOR_MAX]


def _same(a, b) -> bool:
    return abs(float(a or 0) - float(b or 0)) < 0.001


# ---- a note about a viewer ---------------------------------------------------------------------
def _viewer(c, key: str) -> dict:
    r = c.execute("SELECT note, updated_ts FROM viewer_notes WHERE user_key=?", (key,)).fetchone()
    if r is None or not (r[0] or "").strip():
        last = c.execute("SELECT author, ts FROM viewer_note_log WHERE user_key=? ORDER BY ts DESC, rowid DESC LIMIT 1", (key,)).fetchone()
        gone = last is not None
        return {"note": "", "ts": float(last[1]) if gone else 0.0, "author": (last[0] or "") if gone else "", "cleared": gone}
    log = c.execute("SELECT note, author FROM viewer_note_log WHERE user_key=? ORDER BY ts DESC, rowid DESC LIMIT 1", (key,)).fetchone()
    # the log knows the author only if its newest entry is this very text (the app on the PC wrote notes before the log existed)
    return {"note": r[0], "ts": float(r[1] or 0), "author": (log[1] or "") if log is not None and log[0] == r[0] else ON_THE_PC, "cleared": False}


def viewer_note(db, key: str) -> dict:
    """{"note", "ts", "author", "cleared"}: the note as it stands. An empty "author" means it was written on the PC
    before authors were kept; "cleared" means someone emptied it (their name and the time are given)."""
    return _viewer(db.conn(), str(key))


def save_viewer_note(db, key: str, text, author: str, base: float | None = None, must_match: bool = False) -> dict:
    """Save a viewer's note. The last save wins. `base` is the "ts" the writer saw when they began: if the note
    has changed since, the answer says so ("changed") and carries what was replaced ("previous"), which also
    stays in the history.
    must_match=True (the box on the PC) does not write over a note that changed since `base`: nothing is saved and
    the answer is {"ok": False, "conflict": True, "note": the note as it stands}, so the writer can be shown both
    and choose. The check and the write are one transaction, so no change can slip in between them."""
    key, text, author = str(key), clean(text, NOTE_MAX), _author(author)
    if not key:
        raise ValueError("no person")

    def work(c):
        now = time.time()
        was = _viewer(c, key)
        if was["note"] == text:
            return {"ok": True, "note": was, "changed": False, "previous": None}
        if must_match and base is not None and not _same(base, was["ts"]):
            return {"ok": False, "conflict": True, "note": was, "changed": True, "previous": None}
        if was["note"]:
            newest = c.execute("SELECT note FROM viewer_note_log WHERE user_key=? ORDER BY ts DESC, rowid DESC LIMIT 1", (key,)).fetchone()
            if newest is None or newest[0] != was["note"]:      # written before the log existed: keep it before it is replaced
                c.execute("INSERT INTO viewer_note_log(user_key, note, author, ts) VALUES(?,?,?,?)", (key, was["note"], ON_THE_PC, min(was["ts"] or now, now)))
        if text:
            c.execute("INSERT INTO viewer_notes(user_key, note, updated_ts) VALUES(?,?,?) "
                      "ON CONFLICT(user_key) DO UPDATE SET note=excluded.note, updated_ts=excluded.updated_ts", (key, text, now))
        else:
            c.execute("DELETE FROM viewer_notes WHERE user_key=?", (key,))
        c.execute("INSERT INTO viewer_note_log(user_key, note, author, ts) VALUES(?,?,?,?)", (key, text, author, now))
        moved = base is not None and not _same(base, was["ts"])
        return {"ok": True, "note": {"note": text, "ts": now, "author": author, "cleared": not text},
                "changed": moved, "previous": was if moved else None}
    return db.write(work)


def viewer_history(db, key: str, limit: int = HISTORY) -> list[dict]:
    """Every saved version of a viewer's note, newest first. An empty note is the moment it was cleared."""
    rows = db.q("SELECT note, author, ts FROM viewer_note_log WHERE user_key=? ORDER BY ts DESC, rowid DESC LIMIT ?", (str(key), int(limit)))
    out = [{"note": r["note"] or "", "author": r["author"] or "", "ts": r["ts"]} for r in rows]
    now = viewer_note(db, key)
    if now["note"] and (not out or out[0]["note"] != now["note"]):   # a note the log has not met yet
        out.insert(0, {"note": now["note"], "author": ON_THE_PC, "ts": now["ts"]})
    return out


def noted(db) -> set[str]:
    """The people who have a note."""
    return {r["user_key"] for r in db.q("SELECT user_key FROM viewer_notes WHERE note IS NOT NULL AND note != ''")}


# ---- the handover note on an account -------------------------------------------------------------
def _handover(c, account_id: int) -> dict:
    r = c.execute("SELECT note, author, ts FROM handover_notes WHERE account_id=? ORDER BY id DESC LIMIT 1", (int(account_id),)).fetchone()
    return {"note": (r[0] or "") if r else "", "author": (r[1] or "") if r else "", "ts": float(r[2] or 0) if r else 0.0}


def handover(db, account_id: int) -> dict:
    """{"note", "author", "ts"} for the account; an empty note with a time means it was cleared then."""
    return _handover(db.conn(), account_id)


def save_handover(db, account_id: int, text, author: str, base: float | None = None) -> dict:
    """Save the account's handover note (an empty text clears it). The last save wins; see save_viewer_note for `base`."""
    text, author = clean(text, HANDOVER_MAX), _author(author)

    def work(c):
        was = _handover(c, account_id)
        if was["note"] == text:
            return {"ok": True, "note": was, "changed": False, "previous": None}
        now = time.time()
        c.execute("INSERT INTO handover_notes(account_id, note, author, ts) VALUES(?,?,?,?)", (int(account_id), text, author, now))
        moved = base is not None and not _same(base, was["ts"])
        return {"ok": True, "note": {"note": text, "author": author, "ts": now}, "changed": moved, "previous": was if moved else None}
    return db.write(work)


def handover_history(db, account_id: int, limit: int = HISTORY) -> list[dict]:
    return [{"note": r["note"] or "", "author": r["author"] or "", "ts": r["ts"]} for r in
            db.q("SELECT note, author, ts FROM handover_notes WHERE account_id=? ORDER BY id DESC LIMIT ?", (int(account_id), int(limit)))]


def edited_line(n: dict, ago: str) -> str:
    """"Last edited by Maya, 2 h ago", for a screen. `ago` is the time already put in words."""
    if not n or not n.get("ts"):
        return ""
    who = n.get("author") or tr("the owner, on the PC")
    return (tr("Cleared by {who}, {ago}", who=who, ago=ago) if not n.get("note") else tr("Last edited by {who}, {ago}", who=who, ago=ago))
