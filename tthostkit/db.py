"""SQLite (WAL) storage. One connection per thread; all writes are short.

Changing the tables: add the statements to MIGRATIONS under the version they start from, raise
SCHEMA_VERSION, and put the same change in DDL so a new database is born with it. A step may only ADD
(a column with a default, a table, an index): then a database that a newer version has upgraded still
works with an older version, which matters when an update is undone. Before the first step runs, the
database is copied beside itself, so an upgrade that fails loses nothing.
"""
from __future__ import annotations

import datetime as dt
import json
import logging
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any, Callable, Iterable

log = logging.getLogger("tthostkit.db")

SCHEMA_VERSION = 4
SEARCH_NEWEST = 20000  # a search box looks through this many of the newest activity rows (Database.events)

# What turns a database of version N into version N + 1. Additive statements only (see the note above).
MIGRATIONS: dict[int, list[str]] = {
    1: ["CREATE INDEX IF NOT EXISTS ix_sightings_ts ON sightings(ts)"],   # clearing old sightings scanned the whole table
    2: [  # each of these replaced a read of a whole table, measured on a long-used database
        # finding a person by part of their name, newest first; also serves clearing old viewers by last_seen
        "CREATE INDEX IF NOT EXISTS ix_users_find ON users_cache(last_seen DESC, handle, nickname, user_id)",
        "CREATE INDEX IF NOT EXISTS ix_relations_seen ON relations(account_id, kind, first_seen)",   # a follower list's first page
        "CREATE INDEX IF NOT EXISTS ix_events_acc_kind ON events(account_id, kind, ts)",            # one account's activity by kind
        "CREATE INDEX IF NOT EXISTS ix_sightings_host ON sightings(host_handle)",                   # removing an account
        "CREATE INDEX IF NOT EXISTS ix_guests_host ON guests(host_handle)",                         # removing an account
        "CREATE INDEX IF NOT EXISTS ix_posts_id ON posts(id)",                                      # a post looked up by its id alone
    ],
    3: [  # comments and shares of a post, from the same listing that gives its views and likes
        "ALTER TABLE posts ADD COLUMN comments INTEGER",
        "ALTER TABLE posts ADD COLUMN shares INTEGER",
        "ALTER TABLE post_samples ADD COLUMN comments INTEGER",
        "ALTER TABLE post_samples ADD COLUMN shares INTEGER",
    ],
}

DDL = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS accounts(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  handle TEXT UNIQUE NOT NULL COLLATE NOCASE,
  user_id TEXT, sec_uid TEXT, nickname TEXT, signature TEXT,
  avatar_url TEXT, avatar_key TEXT, avatar_path TEXT,
  followers INTEGER, following INTEGER, hearts INTEGER, videos INTEGER,
  verified INTEGER DEFAULT 0, private INTEGER DEFAULT 0,
  enabled INTEGER DEFAULT 1, overrides TEXT DEFAULT '{}', notes TEXT DEFAULT '',
  added_ts REAL, last_profile_ts REAL, last_posts_ts REAL, last_live_ts REAL,
  is_live INTEGER DEFAULT 0, room_id TEXT, live_since REAL, live_title TEXT,
  posts_baselined INTEGER DEFAULT 0, fail_count INTEGER DEFAULT 0, last_error TEXT,
  sort_order INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS profile_history(
  id INTEGER PRIMARY KEY AUTOINCREMENT, account_id INTEGER NOT NULL, ts REAL NOT NULL,
  followers INTEGER, following INTEGER, hearts INTEGER, videos INTEGER);
CREATE INDEX IF NOT EXISTS ix_hist ON profile_history(account_id, ts);
CREATE TABLE IF NOT EXISTS posts(
  id TEXT NOT NULL, account_id INTEGER NOT NULL, created_ts REAL, seen_ts REAL,
  title TEXT, url TEXT, kind TEXT, duration REAL, views INTEGER, likes INTEGER,
  thumb_path TEXT, file_path TEXT, info_path TEXT, downloaded INTEGER DEFAULT 0,
  baseline INTEGER DEFAULT 0, error TEXT, comments INTEGER, shares INTEGER, PRIMARY KEY(account_id, id));
CREATE INDEX IF NOT EXISTS ix_posts_seen ON posts(seen_ts);
CREATE TABLE IF NOT EXISTS events(
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, account_id INTEGER,
  handle TEXT, kind TEXT NOT NULL, title TEXT, body TEXT, url TEXT, data TEXT DEFAULT '{}',
  notified TEXT DEFAULT '');
CREATE INDEX IF NOT EXISTS ix_events_ts ON events(ts);
CREATE INDEX IF NOT EXISTS ix_events_kind ON events(kind, ts);
CREATE TABLE IF NOT EXISTS live_sessions(
  id INTEGER PRIMARY KEY AUTOINCREMENT, account_id INTEGER NOT NULL, room_id TEXT,
  started_ts REAL, ended_ts REAL, title TEXT, peak_viewers INTEGER DEFAULT 0,
  total_viewers INTEGER DEFAULT 0, likes INTEGER DEFAULT 0, diamonds INTEGER DEFAULT 0,
  comments INTEGER DEFAULT 0, gifts INTEGER DEFAULT 0, recording_path TEXT, chatlog_path TEXT);
CREATE INDEX IF NOT EXISTS ix_sess ON live_sessions(account_id, started_ts);
CREATE TABLE IF NOT EXISTS guests(
  id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER, host_handle TEXT, ts REAL,
  guest_key TEXT, user_id TEXT, handle TEXT, nickname TEXT, left_ts REAL);
CREATE TABLE IF NOT EXISTS sightings(
  id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER, host_handle TEXT, ts REAL,
  user_id TEXT, handle TEXT, nickname TEXT, kind TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS users_cache(
  user_id TEXT PRIMARY KEY, handle TEXT, nickname TEXT, avatar TEXT, last_seen REAL);
CREATE TABLE IF NOT EXISTS relations(
  account_id INTEGER NOT NULL, kind TEXT NOT NULL, user_id TEXT NOT NULL, handle TEXT, nickname TEXT,
  avatar TEXT, followers INTEGER, verified INTEGER DEFAULT 0, first_seen REAL, last_seen REAL, gone_ts REAL,
  PRIMARY KEY(account_id, kind, user_id));
CREATE TABLE IF NOT EXISTS post_samples(
  account_id INTEGER NOT NULL, post_id TEXT NOT NULL, ts REAL NOT NULL, views INTEGER, likes INTEGER,
  comments INTEGER, shares INTEGER);
CREATE INDEX IF NOT EXISTS ix_post_samples ON post_samples(account_id, post_id, ts);
CREATE TABLE IF NOT EXISTS studio_metrics(
  account_id INTEGER NOT NULL, day TEXT NOT NULL, metric TEXT NOT NULL, value REAL, source_file TEXT, imported_ts REAL,
  PRIMARY KEY(account_id, day, metric));
CREATE TABLE IF NOT EXISTS viewer_notes(user_key TEXT PRIMARY KEY, note TEXT, updated_ts REAL);
CREATE TABLE IF NOT EXISTS viewer_note_log(user_key TEXT NOT NULL, note TEXT, author TEXT, ts REAL);
CREATE INDEX IF NOT EXISTS ix_viewer_note_log ON viewer_note_log(user_key, ts);
CREATE TABLE IF NOT EXISTS handover_notes(id INTEGER PRIMARY KEY AUTOINCREMENT, account_id INTEGER NOT NULL, note TEXT, author TEXT, ts REAL);
CREATE INDEX IF NOT EXISTS ix_handover_notes ON handover_notes(account_id, id);
CREATE TABLE IF NOT EXISTS companion_people(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, access TEXT NOT NULL DEFAULT 'view',
  salt TEXT NOT NULL, key_hash TEXT NOT NULL, created REAL, last_seen REAL, last_ip TEXT);
CREATE INDEX IF NOT EXISTS ix_guests2 ON guests(session_id, guest_key);
CREATE INDEX IF NOT EXISTS ix_sightings ON sightings(session_id);
CREATE INDEX IF NOT EXISTS ix_events_acc ON events(account_id, ts);
CREATE INDEX IF NOT EXISTS ix_sightings_ts ON sightings(ts);
CREATE INDEX IF NOT EXISTS ix_users_find ON users_cache(last_seen DESC, handle, nickname, user_id);
CREATE INDEX IF NOT EXISTS ix_relations_seen ON relations(account_id, kind, first_seen);
CREATE INDEX IF NOT EXISTS ix_events_acc_kind ON events(account_id, kind, ts);
CREATE INDEX IF NOT EXISTS ix_sightings_host ON sightings(host_handle);
CREATE INDEX IF NOT EXISTS ix_guests_host ON guests(host_handle);
CREATE INDEX IF NOT EXISTS ix_posts_id ON posts(id);
CREATE TABLE IF NOT EXISTS missed_lives(
  id INTEGER PRIMARY KEY AUTOINCREMENT, account_id INTEGER, handle TEXT, ts REAL NOT NULL, kind TEXT NOT NULL,
  reason TEXT, detail TEXT DEFAULT '', seen INTEGER DEFAULT 0);
CREATE INDEX IF NOT EXISTS ix_missed_lives_ts ON missed_lives(ts);
CREATE TABLE IF NOT EXISTS kept_files(path TEXT PRIMARY KEY, ts REAL);
"""


class _WriteLock:
    """One writer at a time. If the write fails, whatever it had begun is undone before the next writer goes:
    otherwise the failed thread would keep SQLite's own write lock and every other writer would wait on it."""

    def __init__(self, db: "Database"):
        self.db = db
        self._lock = threading.RLock()

    def __enter__(self) -> "_WriteLock":
        self._lock.acquire()
        return self

    def __exit__(self, kind, _value, _tb) -> bool:
        try:
            if kind is not None:
                c = getattr(self.db._local, "c", None)
                if c is not None and c.in_transaction:
                    c.rollback()
        except sqlite3.Error:
            pass
        finally:
            self._lock.release()
        return False


class UpgradeFailed(RuntimeError):
    """The database could not be brought up to this version. It was left as it was, with a copy beside it."""

ACCOUNT_COLS = None


class Database:
    def __init__(self, path: Path | str):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._local = threading.local()
        self._wlock = _WriteLock(self)
        self._erased: tuple[str, frozenset[str]] | None = None  # see erased_marks
        self._erased_gen = 0
        c = self.conn()
        try:
            fresh = c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='meta'").fetchone() is None
            if fresh:
                c.executescript(DDL)
                c.execute("INSERT OR REPLACE INTO meta VALUES('schema_version', ?)", (str(SCHEMA_VERSION),))
                c.commit()
            else:
                self._upgrade(c)
                c.executescript(DDL)      # tables and indexes are all "IF NOT EXISTS": this only fills in what is missing
                c.commit()
        except Exception:
            self.close()                  # do not keep a file open that could not be used
            raise

    def schema_version(self) -> int:
        try:
            row = self.conn().execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()
            return int(row[0]) if row else 1
        except (sqlite3.Error, ValueError, TypeError):
            return 1

    def _upgrade(self, c: sqlite3.Connection) -> None:
        have = self.schema_version()
        if have > SCHEMA_VERSION:
            # made by a newer version of the app (an update that was undone, or a data folder shared with a newer
            # copy). Upgrades only ever add, so it still works; it is left exactly as it is.
            log.warning("the database is version %s, newer than this app's %s; using it as it is", have, SCHEMA_VERSION)
            return
        if have == SCHEMA_VERSION:
            return
        copy = Path(self.path).with_name(f"{Path(self.path).stem}.before-v{SCHEMA_VERSION}.sqlite3")
        try:
            if not copy.exists():
                self.copy_to(copy)
        except (sqlite3.Error, OSError) as e:
            raise UpgradeFailed(f"The database could not be copied before upgrading it, so it was left alone: {e}") from e
        try:
            c.execute("BEGIN IMMEDIATE")
            for v in range(have, SCHEMA_VERSION):
                for sql in MIGRATIONS.get(v, []):
                    try:
                        c.execute(sql)
                    except sqlite3.OperationalError as e:
                        # a column that is already there: nothing to add
                        if not (sql.startswith("ALTER TABLE") and "duplicate column" in str(e)):
                            raise
            c.execute("INSERT OR REPLACE INTO meta VALUES('schema_version', ?)", (str(SCHEMA_VERSION),))
            c.commit()
        except sqlite3.Error as e:
            c.rollback()
            raise UpgradeFailed(f"The database could not be upgraded from version {have} to {SCHEMA_VERSION}: {e}. "
                                f"Nothing was changed. A copy is at {copy}.") from e
        log.info("database upgraded from version %s to %s (a copy from before is at %s)", have, SCHEMA_VERSION, copy.name)

    # -- keeping it safe ------------------------------------------------------
    def copy_to(self, dest: Path | str) -> Path:
        """A complete, consistent copy of the database in one file, taken while the app carries on using it."""
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_name(dest.name + ".part")
        part.unlink(missing_ok=True)
        out = sqlite3.connect(str(part))
        try:
            self.conn().backup(out)
            out.commit()
        finally:
            out.close()
        part.replace(dest)
        return dest

    def check(self) -> str:
        """"ok", or what SQLite says is wrong with the file."""
        try:
            rows = self.conn().execute("PRAGMA quick_check(5)").fetchall()
            return "ok" if rows and rows[0][0] == "ok" else "; ".join(str(r[0]) for r in rows)[:300] or "no answer"
        except sqlite3.Error as e:
            return str(e)[:300]

    def daily_backup(self, folder: Path | str, keep: int = 7, now: float | None = None) -> Path | None:
        """One copy a day in `folder`, the newest `keep` kept. Returns the file made, or None when today's is there."""
        folder = Path(folder)
        stem = Path(self.path).stem
        day = dt.date.fromtimestamp(now or time.time()).isoformat()
        dest = folder / f"{stem}-{day}.sqlite3"
        if dest.exists():
            return None
        self.copy_to(dest)
        from .paths import daily_copies
        for old in daily_copies(folder, stem)[:-max(1, int(keep))]:
            try:
                old.unlink()
            except OSError:
                pass
        return dest

    def close(self) -> None:
        """Close this thread's connection (other threads' close with them)."""
        c = getattr(self._local, "c", None)
        if c is not None:
            try:
                c.close()
            except sqlite3.Error:
                pass
            self._local.c = None

    def conn(self) -> sqlite3.Connection:
        c = getattr(self._local, "c", None)
        if c is None:
            c = sqlite3.connect(self.path, timeout=30, check_same_thread=False)
            try:
                c.row_factory = sqlite3.Row
                c.execute("PRAGMA journal_mode=WAL")
                c.execute("PRAGMA synchronous=NORMAL")
                c.execute("PRAGMA foreign_keys=ON")
            except sqlite3.Error:
                c.close()                 # a file that is not a database must not stay held open: it has to be moved aside
                raise
            self._local.c = c
        return c

    def q(self, sql: str, args: Iterable[Any] = ()) -> list[sqlite3.Row]:
        return self.conn().execute(sql, tuple(args)).fetchall()

    def one(self, sql: str, args: Iterable[Any] = ()) -> sqlite3.Row | None:
        return self.conn().execute(sql, tuple(args)).fetchone()

    def x(self, sql: str, args: Iterable[Any] = ()) -> int:
        with self._wlock:
            c = self.conn()
            try:
                cur = c.execute(sql, tuple(args))
                c.commit()
            except sqlite3.Error:
                c.rollback()              # or this thread would go on holding the write lock, and every other writer would wait
                raise
            return cur.lastrowid

    def write(self, work: Callable[[sqlite3.Connection], Any]) -> Any:
        """Run work(connection) as one transaction, one writer at a time: kept when it returns, undone
        when it raises. For a change that spans several tables and must happen whole or not at all."""
        with self._wlock:
            c = self.conn()
            try:
                out = work(c)
                c.commit()
            except BaseException:
                c.rollback()
                raise
            return out

    # -- people erased on request (see erase.py) --------------------------------
    def erased_marks(self) -> tuple[str, frozenset[str]]:
        """(salt, marks) of the people who asked to be erased and are not to be stored again. A mark is a
        scrambled user id or username (erase.mark), so the list recognises a person without naming them."""
        got = self._erased
        if got is None:
            gen = self._erased_gen
            rows = {r["key"]: r["value"] for r in self.q("SELECT key, value FROM meta WHERE key IN ('erase_salt', 'erased_people')")}
            try:
                marks = frozenset(str(m) for m in json.loads(rows.get("erased_people") or "[]"))
            except (ValueError, TypeError):
                marks = frozenset()
            got = (rows.get("erase_salt") or "", marks)
            if gen == self._erased_gen:  # not if the list was written while this was read: the next look reads it again
                self._erased = got
        return got

    def erased_changed(self) -> None:
        """The list of erased people was written: read it again at the next look."""
        self._erased_gen += 1
        self._erased = None

    def keeps_out(self, user_id: Any, handle: Any = "") -> bool:
        """True for a person who asked to be erased: nothing about them is written again."""
        if not self.erased_marks()[1]:
            return False
        from . import erase
        return erase.kept_out(self, user_id, handle)

    # -- accounts ------------------------------------------------------------
    def add_account(self, handle: str) -> int:
        handle = normalize_handle(handle)
        row = self.one("SELECT id FROM accounts WHERE handle=?", (handle,))
        if row:
            return row["id"]
        n = self.one("SELECT COALESCE(MAX(sort_order),0)+1 n FROM accounts")["n"]
        return self.x("INSERT INTO accounts(handle, added_ts, sort_order) VALUES(?,?,?)", (handle, time.time(), n))

    # Everything kept per account. A new per-account table or `meta` key goes in one of these two lists, and
    # then both removing an account and clearing out what a removed account left behind know about it.
    ACCOUNT_TABLES = ("profile_history", "posts", "live_sessions", "relations", "post_samples", "events",
                      "handover_notes",    # its handover note and that note's history
                      "studio_metrics",    # the numbers imported from TikTok Studio for it
                      "missed_lives")      # the lives it missed (see recstatus.py)
    ACCOUNT_META = ("giveaway_log:", "schedule_plan:", "schedule_ticks:", "schedule_reminded:", "relations_done:",
                    "relations_hidden:")   # `meta` keys that end in the account's id (or id:something)
    # Not per account, so left alone by both: kept_files (the marks belong to files, which removing an account
    # does not delete), viewer_notes and viewer_note_log (about a viewer, whoever's live they were in),
    # companion_people (the team).

    @classmethod
    def _meta_account(cls, key: str) -> int | None:
        """The account id inside a per-account `meta` key, or None when the key is not one."""
        for prefix in cls.ACCOUNT_META:
            if key.startswith(prefix):
                head = key[len(prefix):].split(":", 1)[0]
                return int(head) if head.isdigit() else None
        return None

    def remove_account(self, account_id: int) -> None:
        """Remove an account and everything the database holds about it: its history, posts, lives,
        follower lists, activity entries, notes, imported numbers, missed lives, plans and draw logs, and
        the guests and viewers recorded in its lives."""
        with self._wlock:
            c = self.conn()
            row = c.execute("SELECT handle FROM accounts WHERE id=?", (account_id,)).fetchone()
            for t in self.ACCOUNT_TABLES:
                c.execute(f"DELETE FROM {t} WHERE account_id=?", (account_id,))
            if row is not None:
                for t in ("guests", "sightings"):
                    c.execute(f"DELETE FROM {t} WHERE host_handle=?", (row[0],))
                # activity written with the handle but no account id (recordings, in earlier versions)
                c.execute("DELETE FROM events WHERE account_id IS NULL AND lower(handle)=lower(?)", (row[0],))
            for prefix in self.ACCOUNT_META:
                c.execute("DELETE FROM meta WHERE key=? OR substr(key, 1, ?)=?",
                          (f"{prefix}{int(account_id)}", len(prefix) + len(str(int(account_id))) + 1, f"{prefix}{int(account_id)}:"))
            c.execute("DELETE FROM accounts WHERE id=?", (account_id,))
            c.commit()

    def purge_orphans(self) -> int:
        """Delete rows left behind by accounts that are no longer in the app (an account removed by an
        earlier version, or a list that was still being read when its account went). Returns how many."""
        n = 0
        with self._wlock:
            c = self.conn()
            for t in self.ACCOUNT_TABLES:
                n += c.execute(f"DELETE FROM {t} WHERE account_id IS NOT NULL AND account_id NOT IN (SELECT id FROM accounts)").rowcount
            for t in ("guests", "sightings"):
                n += c.execute(f"DELETE FROM {t} WHERE host_handle NOT IN (SELECT handle FROM accounts)").rowcount
            n += c.execute("DELETE FROM events WHERE account_id IS NULL AND handle IS NOT NULL AND handle != '' "
                           "AND lower(handle) NOT IN (SELECT lower(handle) FROM accounts)").rowcount
            ids = {r[0] for r in c.execute("SELECT id FROM accounts")}
            for (key,) in c.execute("SELECT key FROM meta").fetchall():
                aid = self._meta_account(key)
                if aid is not None and aid not in ids:
                    n += c.execute("DELETE FROM meta WHERE key=?", (key,)).rowcount
            c.commit()
        return n

    def accounts(self, enabled_only: bool = False) -> list[dict]:
        sql = "SELECT * FROM accounts" + (" WHERE enabled=1" if enabled_only else "") + " ORDER BY sort_order, handle"
        from .logic import account_order, pinned_ids
        return account_order([account_dict(r) for r in self.q(sql)], pinned_ids(self))  # pinned accounts first, in every list

    def account(self, account_id: int | None = None, handle: str | None = None) -> dict | None:
        if account_id is not None:
            r = self.one("SELECT * FROM accounts WHERE id=?", (account_id,))
        else:
            r = self.one("SELECT * FROM accounts WHERE handle=?", (normalize_handle(handle or ""),))
        return account_dict(r) if r else None

    def update_account(self, account_id: int, **fields: Any) -> None:
        if not fields:
            return
        if "overrides" in fields and not isinstance(fields["overrides"], str):
            fields["overrides"] = json.dumps(fields["overrides"])
        cols = ", ".join(f"{k}=?" for k in fields)
        self.x(f"UPDATE accounts SET {cols} WHERE id=?", (*fields.values(), account_id))

    # -- history ---------------------------------------------------------------
    def add_history(self, account_id: int, ts: float, followers, following, hearts, videos, min_gap: float = 0) -> bool:
        last = self.one("SELECT * FROM profile_history WHERE account_id=? ORDER BY ts DESC LIMIT 1", (account_id,))
        if last is not None:
            same = (last["followers"], last["following"], last["hearts"], last["videos"]) == (followers, following, hearts, videos)
            if same and ts - last["ts"] < min_gap:
                return False
        self.x("INSERT INTO profile_history(account_id, ts, followers, following, hearts, videos) VALUES(?,?,?,?,?,?)",
               (account_id, ts, followers, following, hearts, videos))
        return True

    def history(self, account_id: int, since: float = 0) -> list[sqlite3.Row]:
        return self.q("SELECT * FROM profile_history WHERE account_id=? AND ts>=? ORDER BY ts", (account_id, since))

    def history_before(self, account_id: int, ts: float) -> sqlite3.Row | None:
        """The last profile sample with a follower count at or before ts, or None."""
        return self.one("SELECT * FROM profile_history WHERE account_id=? AND ts<=? AND followers IS NOT NULL "
                        "ORDER BY ts DESC LIMIT 1", (account_id, ts))

    # -- posts -------------------------------------------------------------------
    def known_post_ids(self, account_id: int) -> set[str]:
        return {r["id"] for r in self.q("SELECT id FROM posts WHERE account_id=?", (account_id,))}

    def add_post(self, account_id: int, p: dict, baseline: bool) -> None:
        self.x("""INSERT OR IGNORE INTO posts(id, account_id, created_ts, seen_ts, title, url, kind, duration,
                  views, likes, baseline, comments, shares) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
               (p["id"], account_id, p.get("created_ts"), time.time(), p.get("title"), p.get("url"),
                p.get("kind", "video"), p.get("duration"), p.get("views"), p.get("likes"), 1 if baseline else 0,
                p.get("comments"), p.get("shares")))

    def update_post_counts(self, account_id: int, listed: list[dict]) -> None:
        """The newest views, likes, comments and shares of posts already saved, from a listing. A post row kept
        the counts of the first listing for ever (INSERT OR IGNORE), so with performance tracking off the
        Scoreboard showed them stale. A count the listing does not give keeps the one there."""
        rows = [(p.get("views"), p.get("likes"), p.get("comments"), p.get("shares"), account_id, str(p["id"]))
                for p in listed if p.get("id") and p.get("kind") != "story"]
        if not rows:
            return
        with self._wlock:
            c = self.conn()
            try:
                c.executemany("UPDATE posts SET views=COALESCE(?, views), likes=COALESCE(?, likes), comments=COALESCE(?, comments), "
                              "shares=COALESCE(?, shares) WHERE account_id=? AND id=?", rows)
                c.commit()
            except sqlite3.Error:
                c.rollback()   # as x(): a failed write must not keep the write lock from the next writer
                raise

    def update_post(self, account_id: int, post_id: str, **fields: Any) -> None:
        cols = ", ".join(f"{k}=?" for k in fields)
        self.x(f"UPDATE posts SET {cols} WHERE account_id=? AND id=?", (*fields.values(), account_id, post_id))

    def posts(self, account_id: int | None = None, downloaded_only: bool = False, limit: int = 500) -> list[sqlite3.Row]:
        where, args = [], []
        if account_id:
            where.append("p.account_id=?"); args.append(account_id)
        if downloaded_only:
            where.append("p.downloaded=1")
        sql = ("SELECT p.*, a.handle FROM posts p JOIN accounts a ON a.id=p.account_id"
               + (" WHERE " + " AND ".join(where) if where else "")
               + " ORDER BY COALESCE(p.created_ts, p.seen_ts) DESC LIMIT ?")
        return self.q(sql, (*args, limit))

    # -- events ------------------------------------------------------------------
    def add_event(self, kind: str, title: str, body: str = "", account_id: int | None = None,
                  handle: str | None = None, url: str = "", data: dict | None = None, ts: float | None = None) -> int:
        return self.x("INSERT INTO events(ts, account_id, handle, kind, title, body, url, data) VALUES(?,?,?,?,?,?,?,?)",
                      (ts or time.time(), account_id, handle, kind, title, body, url,
                       json.dumps(data or {}, ensure_ascii=False, default=str)))

    def set_event_notified(self, event_id: int, channels: str) -> None:
        self.x("UPDATE events SET notified=? WHERE id=?", (channels, event_id))

    def events(self, kinds: list[str] | None = None, account_id: int | None = None, search: str = "",
               since: float = 0, limit: int = 500, before: float = 0, search_newest: int = 0) -> list[sqlite3.Row]:
        """search_newest: look for the text only in the newest that-many rows the other filters leave
        (a search box that is typed into; 0, as an export uses it, looks through every row). No index can
        help a "contains" search, so without this each keystroke reads the whole table."""
        where, args = ["ts>=?"], [since]
        if before:
            where.append("ts<?"); args.append(before)
        if kinds:
            where.append("kind IN (%s)" % ",".join("?" * len(kinds))); args += kinds
        if account_id:
            where.append("account_id=?"); args.append(account_id)
        src = "events"
        if search:
            if search_newest > 0:
                src = "(SELECT * FROM events WHERE " + " AND ".join(where) + " ORDER BY ts DESC, id DESC LIMIT ?)"
                args.append(int(search_newest))
                where = []
            where.append("(title LIKE ? OR body LIKE ? OR handle LIKE ?)"); args += [f"%{search}%"] * 3
        return self.q(f"SELECT * FROM {src} WHERE " + " AND ".join(where) + " ORDER BY ts DESC, id DESC LIMIT ?", (*args, limit))

    def event_kinds(self, account_id: int | None = None) -> list[str]:
        """The kinds of activity there are, for the filter chips: what SELECT DISTINCT kind FROM events gives,
        sorted. Asked as "the next kind after this one" so the index is stepped through kind by kind (a dozen
        look-ups) instead of being read from end to end, which a plain DISTINCT does."""
        acc, a = ("account_id=? AND ", (account_id,)) if account_id else ("", ())
        rows = self.q(f"WITH RECURSIVE k(kind) AS (SELECT MIN(kind) FROM events WHERE {acc}1 "
                      f"UNION ALL SELECT (SELECT MIN(kind) FROM events WHERE {acc}kind > k.kind) FROM k WHERE k.kind IS NOT NULL) "
                      "SELECT kind FROM k WHERE kind IS NOT NULL", (*a, *a))
        return [r["kind"] for r in rows]

    def count_events(self, since: float, kinds: list[str] | None = None) -> int:
        if kinds:
            return self.one("SELECT COUNT(*) n FROM events WHERE ts>=? AND kind IN (%s)" % ",".join("?" * len(kinds)),
                            (since, *kinds))["n"]
        return self.one("SELECT COUNT(*) n FROM events WHERE ts>=?", (since,))["n"]

    # -- live --------------------------------------------------------------------
    def start_session(self, account_id: int, room_id: str, title: str, chatlog: str = "") -> int:
        return self.x("INSERT INTO live_sessions(account_id, room_id, started_ts, title, chatlog_path) VALUES(?,?,?,?,?)",
                      (account_id, room_id, time.time(), title, chatlog))

    def update_session(self, session_id: int, **fields: Any) -> None:
        cols = ", ".join(f"{k}=?" for k in fields)
        self.x(f"UPDATE live_sessions SET {cols} WHERE id=?", (*fields.values(), session_id))

    def sessions(self, limit: int = 100) -> list[sqlite3.Row]:
        return self.q("SELECT s.*, a.handle, a.nickname FROM live_sessions s JOIN accounts a ON a.id=s.account_id "
                      "ORDER BY s.started_ts DESC LIMIT ?", (limit,))

    def sessions_for(self, account_id: int) -> list[sqlite3.Row]:
        """Every session row of one account, newest first (no cap: 'all time' must mean all)."""
        return self.q("SELECT s.*, a.handle, a.nickname FROM live_sessions s JOIN accounts a ON a.id=s.account_id "
                      "WHERE s.account_id=? ORDER BY s.started_ts DESC", (account_id,))

    def add_guest(self, session_id: int, host: str, key: str, user_id: str = "", handle: str = "", nickname: str = "") -> int:
        if self.keeps_out(user_id, handle):
            return 0
        return self.x("INSERT INTO guests(session_id, host_handle, ts, guest_key, user_id, handle, nickname) VALUES(?,?,?,?,?,?,?)",
                      (session_id, host, time.time(), key, user_id, handle, nickname))

    def add_sighting(self, session_id: int, host: str, user_id: str, handle: str, nickname: str, kind: str, detail: str) -> int:
        if self.keeps_out(user_id, handle):
            return 0
        return self.x("INSERT INTO sightings(session_id, host_handle, ts, user_id, handle, nickname, kind, detail) VALUES(?,?,?,?,?,?,?,?)",
                      (session_id, host, time.time(), user_id, handle, nickname, kind, detail))

    def cache_user(self, user_id: str, handle: str, nickname: str, avatar: str = "") -> None:
        if not user_id or self.keeps_out(user_id, handle):
            return
        self.x("INSERT INTO users_cache(user_id, handle, nickname, avatar, last_seen) VALUES(?,?,?,?,?) "
               "ON CONFLICT(user_id) DO UPDATE SET handle=excluded.handle, nickname=excluded.nickname, "
               "avatar=COALESCE(NULLIF(excluded.avatar,''), users_cache.avatar), last_seen=excluded.last_seen",
               (user_id, handle, nickname, avatar, time.time()))

    def cache_users(self, rows: list[tuple[str, str, str, str]]) -> None:
        """Many (user_id, handle, nickname, avatar) rows in one transaction."""
        now = time.time()
        if self.erased_marks()[1]:
            rows = [r for r in rows if not self.keeps_out(r[0], r[1])]
        with self._wlock:
            c = self.conn()
            c.executemany(
                "INSERT INTO users_cache(user_id, handle, nickname, avatar, last_seen) VALUES(?,?,?,?,?) "
                "ON CONFLICT(user_id) DO UPDATE SET handle=excluded.handle, nickname=excluded.nickname, "
                "avatar=COALESCE(NULLIF(excluded.avatar,''), users_cache.avatar), last_seen=excluded.last_seen",
                [(*r, now) for r in rows])
            c.commit()

    def cached_user(self, user_id: str) -> sqlite3.Row | None:
        return self.one("SELECT * FROM users_cache WHERE user_id=?", (user_id,))

    # -- followers / following ---------------------------------------------------
    def merge_relations(self, account_id: int, kind: str, users: list[dict], complete: bool,
                        now: float | None = None) -> tuple[int, int]:
        """Store one fetched list ('followers' or 'following'). Returns (newly seen, no longer listed).
        People are only marked gone when the whole list was read; a capped or interrupted read cannot tell."""
        now = now or time.time()
        with self._wlock:
            c = self.conn()
            known = {r["user_id"]: r["gone_ts"] for r in c.execute(
                "SELECT user_id, gone_ts FROM relations WHERE account_id=? AND kind=?", (account_id, kind))}
            seen: set[str] = set()
            added = 0
            for u in users:
                uid = str(u.get("id") or "")
                if not uid or uid in seen or self.keeps_out(uid, u.get("handle")):
                    continue
                seen.add(uid)
                if uid not in known or known[uid]:
                    added += 1
                c.execute(
                    "INSERT INTO relations(account_id, kind, user_id, handle, nickname, avatar, followers, verified, "
                    "first_seen, last_seen) VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT(account_id, kind, user_id) DO UPDATE SET "
                    "handle=excluded.handle, nickname=excluded.nickname, avatar=excluded.avatar, "
                    "followers=excluded.followers, verified=excluded.verified, last_seen=excluded.last_seen, gone_ts=NULL",
                    (account_id, kind, uid, u.get("handle") or "", u.get("nickname") or "", u.get("avatar") or "",
                     u.get("followers"), 1 if u.get("verified") else 0, now, now))
            removed = 0
            if complete:
                gone = [uid for uid, g in known.items() if uid not in seen and not g]
                removed = len(gone)
                c.executemany("UPDATE relations SET gone_ts=? WHERE account_id=? AND kind=? AND user_id=?",
                              [(now, account_id, kind, uid) for uid in gone])
            c.commit()
        return added, removed

    RELATION_SORTS = {"nickname": "nickname COLLATE NOCASE", "handle": "handle COLLATE NOCASE",
                      "followers": "followers", "when": None}  # "when": first seen, or gone since

    def relations(self, account_id: int, kind: str, search: str = "", limit: int = 2000,
                  gone: bool = False, sort: str = "", ascending: bool = True) -> list[sqlite3.Row]:
        where = ["account_id=?", "kind=?", "gone_ts IS NOT NULL" if gone else "gone_ts IS NULL"]
        args: list[Any] = [account_id, kind]
        if search:
            where.append("(handle LIKE ? OR nickname LIKE ?)")
            args += [f"%{search}%"] * 2
        order = "gone_ts DESC" if gone else "first_seen DESC, rowid DESC"
        if sort in self.RELATION_SORTS:  # only these fixed column names ever reach the query
            col = self.RELATION_SORTS[sort] or ("gone_ts" if gone else "first_seen")
            order = f"{col} IS NULL, {col} {'ASC' if ascending else 'DESC'}, rowid DESC"
        return self.q(f"SELECT * FROM relations WHERE {' AND '.join(where)} ORDER BY {order} LIMIT ?", (*args, limit))

    def relation_counts(self, account_id: int, kind: str) -> dict:
        r = self.one("SELECT COUNT(*) total, SUM(gone_ts IS NULL) current, MAX(last_seen) synced FROM relations "
                     "WHERE account_id=? AND kind=?", (account_id, kind))
        return {"total": r["total"] or 0, "current": r["current"] or 0, "gone": (r["total"] or 0) - (r["current"] or 0),
                "synced": r["synced"]}

    # -- housekeeping ------------------------------------------------------------
    # -- post performance ----------------------------------------------------------
    def add_post_sample(self, account_id: int, post_id: str, ts: float, views, likes, comments=None, shares=None) -> None:
        self.x("INSERT INTO post_samples(account_id, post_id, ts, views, likes, comments, shares) VALUES(?,?,?,?,?,?,?)",
               (account_id, post_id, ts, views, likes, comments, shares))

    def last_sample_times(self, account_id: int) -> dict[str, float]:
        return {r["post_id"]: r["t"] for r in self.q(
            "SELECT post_id, MAX(ts) t FROM post_samples WHERE account_id=? GROUP BY post_id", (account_id,))}

    def post_samples(self, account_id: int) -> list[dict]:
        return [dict(r) for r in self.q(
            "SELECT post_id, ts, views, likes, comments, shares FROM post_samples WHERE account_id=? ORDER BY post_id, ts", (account_id,))]

    # -- private notes about viewers ---------------------------------------------------
    def viewer_note(self, user_key: str) -> str:
        r = self.one("SELECT note FROM viewer_notes WHERE user_key=?", (user_key,))
        return (r["note"] or "") if r else ""

    def set_viewer_note(self, user_key: str, note: str) -> None:
        if note.strip():
            self.x("INSERT INTO viewer_notes(user_key, note, updated_ts) VALUES(?,?,?) "
                   "ON CONFLICT(user_key) DO UPDATE SET note=excluded.note, updated_ts=excluded.updated_ts",
                   (user_key, note.strip(), time.time()))
        else:
            self.x("DELETE FROM viewer_notes WHERE user_key=?", (user_key,))

    def prune(self, activity_days: int) -> int:
        cut = time.time() - activity_days * 86400
        with self._wlock:
            c = self.conn()
            n = c.execute("DELETE FROM events WHERE ts<?", (cut,)).rowcount
            c.execute("DELETE FROM sightings WHERE ts<?", (cut,))
            c.commit()
        return n


def normalize_handle(h: str) -> str:
    h = (h or "").strip()
    if "tiktok.com/" in h:
        h = h.split("tiktok.com/", 1)[1]
    h = h.split("?")[0].strip("/").split("/")[0]
    return h.lstrip("@").strip().lower()


def account_dict(r: sqlite3.Row) -> dict:
    d = dict(r)
    try:
        d["overrides"] = json.loads(d.get("overrides") or "{}")
    except ValueError:
        d["overrides"] = {}
    return d
