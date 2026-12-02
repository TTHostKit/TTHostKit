"""People who may open the phone companion, each paired by name with their own key and an access level.

The key in Settings ("Owner", full access) stays as it was. Besides it, the owner can add people: each gets
a pairing link of their own, and is either "full" (may do what the owner's phone may) or "view" (may look,
and change nothing). A person's key is shown once, when it is made; only a salted hash of it is kept, so
the database does not hold anything that opens the companion. Making a new link for someone ends the old
one, and removing them ends their access on their very next request.

A key reads "<person number>.<secret>". The secret is 256 random bits, so it cannot be found by guessing
and a plain salted hash of it cannot be turned back; a slow password hash would only be paid again on every
request a phone makes. Comparisons take the same time whether or not the key, or the person, exists.

No Qt in this file."""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import threading
import time
import unicodedata

from .i18n import tr, N_

ACCESS = ("full", "view")
ACCESS_LABEL = {"full": N_("Full access"), "view": N_("View only")}
NAME_MAX = 40
MAX_PEOPLE = 50
OWNER = {"id": 0, "name": N_("Owner"), "access": "full", "owner": True}   # the name is a key too: tr() where it is shown
KEY_OK = re.compile(r"^([1-9][0-9]{0,8})\.([A-Za-z0-9_-]{40,128})$")
SEEN_EVERY = 60.0   # seconds between two "last seen" writes for one person
_NOBODY = ("0" * 32, "0" * 64)   # compared against when the person does not exist, so that takes as long


def clean_name(name) -> str:
    """A name as it is stored: one line, no control characters, at most NAME_MAX characters."""
    text = "".join(" " if unicodedata.category(ch)[0] in "CZ" else ch for ch in str(name or ""))
    return " ".join(text.split())[:NAME_MAX].strip()


def new_secret() -> str:
    return secrets.token_urlsafe(32)


def _hash(salt: str, secret: str) -> str:
    return hashlib.sha256(f"{salt}:{secret}".encode()).hexdigest()


def _public(r) -> dict:
    return {"id": r["id"], "name": r["name"], "access": r["access"] if r["access"] in ACCESS else "view",
            "created": r["created"], "last_seen": r["last_seen"], "last_ip": r["last_ip"] or "", "owner": False}


class Team:
    """The people in the `companion_people` table. Every answer is read from the database, so the list in
    Settings and the running server never disagree, and a change takes effect on the next request."""

    def __init__(self, db):
        self.db = db
        self._seen: dict[int, float] = {}
        self._lock = threading.Lock()

    # ---- reading ---------------------------------------------------------------------------------
    def people(self) -> list[dict]:
        return [_public(r) for r in self.db.q("SELECT * FROM companion_people ORDER BY lower(name), id")]

    def person(self, pid: int) -> dict | None:
        r = self.db.one("SELECT * FROM companion_people WHERE id=?", (int(pid),))
        return _public(r) if r else None

    def verify(self, key: str) -> dict | None:
        """The person this key belongs to, or None. A key that was replaced, or whose person was removed, is nobody's."""
        m = KEY_OK.match(key or "")
        r = self.db.one("SELECT * FROM companion_people WHERE id=?", (int(m.group(1)),)) if m else None
        salt, want = (r["salt"], r["key_hash"]) if r else _NOBODY
        same = hmac.compare_digest(_hash(salt, m.group(2) if m else ""), want)
        return _public(r) if (same and r is not None) else None

    # ---- changing (the owner, in Settings) ---------------------------------------------------------
    def _check(self, name: str, access: str, but: int = 0) -> str:
        name = clean_name(name)
        if not name:
            raise ValueError(tr("Type a name for this person."))
        if access not in ACCESS:
            raise ValueError(tr("Choose full access or view only."))
        taken = {p["name"].casefold() for p in self.people() if p["id"] != but} | {OWNER["name"].casefold()}
        if name.casefold() in taken:
            raise ValueError(tr("There is already a person called {name}. Use a different name.", name=name))
        return name

    def add(self, name: str, access: str = "view") -> tuple[dict, str]:
        """(the new person, their key). The key is not kept: this is the only time it can be shown."""
        name = self._check(name, access)
        if len(self.people()) >= MAX_PEOPLE:
            raise ValueError(tr("{max_people} people is the most the phone app keeps. Remove someone first.", max_people=MAX_PEOPLE))
        salt, secret = secrets.token_hex(16), new_secret()
        pid = self.db.x("INSERT INTO companion_people(name, access, salt, key_hash, created) VALUES(?,?,?,?,?)",
                        (name, access, salt, _hash(salt, secret), time.time()))
        return self.person(pid), f"{pid}.{secret}"

    def reissue(self, pid: int) -> str:
        """A new key for this person. The old one stops working at once."""
        if self.person(pid) is None:
            raise ValueError(tr("That person is no longer on the list."))
        salt, secret = secrets.token_hex(16), new_secret()
        self.db.x("UPDATE companion_people SET salt=?, key_hash=? WHERE id=?", (salt, _hash(salt, secret), int(pid)))
        return f"{int(pid)}.{secret}"

    def set_access(self, pid: int, access: str) -> None:
        if access not in ACCESS:
            raise ValueError(tr("Choose full access or view only."))
        self.db.x("UPDATE companion_people SET access=? WHERE id=?", (access, int(pid)))

    def rename(self, pid: int, name: str) -> str:
        p = self.person(pid)
        if p is None:
            raise ValueError(tr("That person is no longer on the list."))
        name = self._check(name, p["access"], but=int(pid))
        self.db.x("UPDATE companion_people SET name=? WHERE id=?", (name, int(pid)))
        return name

    def remove(self, pid: int) -> None:
        self.db.x("DELETE FROM companion_people WHERE id=?", (int(pid),))
        with self._lock:
            self._seen.pop(int(pid), None)

    # ---- the server notes who was here -------------------------------------------------------------
    def seen(self, pid: int, ip: str, now: float | None = None) -> None:
        """Remember when and from where this person last used the companion; written at most once a minute."""
        now = now or time.time()
        with self._lock:
            if now - self._seen.get(int(pid), 0) < SEEN_EVERY:
                return
            self._seen[int(pid)] = now
        try:
            self.db.x("UPDATE companion_people SET last_seen=?, last_ip=? WHERE id=?", (now, str(ip)[:45], int(pid)))
        except Exception:  # noqa: BLE001 - a busy database must not turn a request away
            pass
