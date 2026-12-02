"""Move data to another PC: one file out, one file in. No Qt here. It copies the data once; it is not a sync.

`export_bundle` writes one zip: a consistent copy of the database (taken with SQLite's own backup, never
the file the app is writing to), the settings, the pictures of the watched accounts and, when asked, the
chat logs, the saved posts and the recordings. A manifest in the zip lists every file with its size and
SHA-256, the app and database versions and what was counted. Files are streamed a piece at a time, so a
recording of many gigabytes never sits in memory.

What never goes in: the phone pairing (the key in the settings and the list of people who may open the
phone app; an import keeps the ones of the PC it runs on, and phones are paired again there) and settings that only
describe this PC (folders, the path to ffmpeg, the proxy). The alert keys (ntfy topic and token, Discord
webhook link, Telegram bot token and chat) go in only when the person ticks "include my alert keys".

`import_bundle` on the other PC: reads the manifest, refuses a bundle from a newer database version,
refuses any name in the zip that is not a plain relative path under one of the known folders (the same care
as updater.extract, but a bad name stops the whole import instead of being skipped), checks every file
against its checksum as it is unpacked, and never overwrites a file that is already there.

Replace, not merge. Two databases number their accounts, lives and posts separately and keep histories that
cannot be told apart afterwards, so combining them soundly is not possible; the import replaces this PC's
database and settings and only ever ADDS media files. That is said in the window before anything happens.

Works with the app running. A database that many threads have open cannot be swapped under them, so the
import unpacks and checks everything, makes a backup of the current database, and leaves the new one
"staged" in <data>/Import. `apply_at_start` (called from app.main before the database is opened) moves the
old database into Backups and the staged one into place; if anything fails there, the old one is put back
and the app starts as before. With the app closed (or in a test) `apply_pending` can be called at once.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import shutil
import sqlite3
import time
import zipfile
from pathlib import Path
from typing import Callable

from . import APP_NAME, __version__, paths
from .settings_schema import FIELDS
from . import i18n
from .i18n import tr, N_

log = logging.getLogger("tthostkit.transfer")

FORMAT = 1
MANIFEST = "manifest.json"
DB_NAME = "database/tthostkit.sqlite3"
OLD_DB_NAME = "database/tiktokwatch.sqlite3"   # the name inside a file made by a version up to 2.1


def db_row(rows: dict) -> dict | None:
    """The database among a file's contents (a dict by name), under the name of today or the one up to 2.1."""
    for name in (DB_NAME, OLD_DB_NAME):
        for key in (name, name.lower()):
            if key in rows:
                return rows[key]
    return None
SETTINGS_NAME = "settings.json"
# optional parts: key -> (folder in the zip, what the person is asked)
PARTS: dict[str, tuple[str, str]] = {
    "chatlogs": ("chatlogs", N_("Chat and gifts of lives")),
    "downloads": ("downloads", N_("Saved posts and stories")),
    "recordings": ("recordings", N_("Recordings of lives")),
}
AVATARS = "avatars"   # the watched accounts' own pictures: small, always included
TOPS = tuple(v[0] for v in PARTS.values()) + (AVATARS,)
CHUNK = 1024 * 1024
MARGIN = 64 * 1024 * 1024   # free space kept spare beyond what the files need
STORED = {".mp4", ".ts", ".mkv", ".mov", ".webm", ".m4a", ".mp3", ".aac", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".zip", ".gz"}
SKIP_SUFFIXES = (".part", ".tmp", ".importing")

# settings that never travel: the phone's pairing, and what only describes this PC
NEVER_KEYS = frozenset(k for k in FIELDS if k.startswith("companion."))
LOCAL_KEYS = frozenset(k for k, f in FIELDS.items() if f.type in ("path", "file")) | {"network.proxy", "account.use_login",
                                                                                     "overlay.enabled", "overlay.port"}
# the alert keys: only with "include my alert keys"
ALERT_KEYS = (frozenset(k for k, f in FIELDS.items() if f.type == "secret" and not k.startswith("companion."))
              | {"notify.ntfy_topic", "notify.telegram_chat", "notify.discord_webhook", "notify.telegram_token"}) - NEVER_KEYS
PRIVACY = N_("This file holds what the app saved about other people too: their names, comments and gifts in your lives. "
             "Keep it as private as the app's own data, and delete it when the move is done.")
ONCE = N_("This copies your data once. It does not keep two PCs in step afterwards.")
NO_MERGE = N_("Importing replaces the lists on this PC (accounts, lives, posts, activity, people) with the ones in the file. "
              "The two cannot be merged: each PC numbers its accounts and lives on its own, so the histories could not be told "
              "apart afterwards. Recordings, chat files and posts already on this PC are never deleted or overwritten.")


class TransferError(RuntimeError):
    """Why an export or import did not go ahead, in words for the person."""


class Cancelled(TransferError):
    def __init__(self):
        super().__init__(tr("Cancelled. Nothing was changed."))


def _stopped(cancel) -> bool:
    if cancel is None:
        return False
    return bool(cancel.is_set()) if hasattr(cancel, "is_set") else bool(cancel())


def _tell(progress, done: int, total: int, what: str) -> None:
    if progress is not None:
        try:
            progress(done, total, what)
        except Exception:  # noqa: BLE001 - a progress bar must never stop the work
            pass


def human(n: float) -> str:
    n = float(n or 0)
    for unit, text in (("bytes", N_("{n} bytes")), ("KB", N_("{n} KB")), ("MB", N_("{n} MB")), ("GB", N_("{n} GB")), ("TB", N_("{n} TB"))):
        if n < 1024 or unit == "TB":
            return tr(text, n=i18n.fmt_num(n, 0 if unit in ("bytes", "KB") else 1))
        n /= 1024
    return ""


# -- the settings that travel ------------------------------------------------------------------------
def bundle_settings(values: dict, alert_keys: bool = False) -> dict:
    """The settings that go in a bundle (and the only ones an import takes out of one): known settings,
    without the phone pairing, without what describes one PC, and without the alert keys unless asked."""
    out = {}
    for k, v in (values or {}).items():
        if k not in FIELDS or k in NEVER_KEYS or k in LOCAL_KEYS:
            continue
        if k in ALERT_KEYS and not alert_keys:
            continue
        out[k] = v
    return out


# -- looking at a database file without the app's own connection ----------------------------------------
def _ro(path: Path, still: bool = False) -> sqlite3.Connection:
    """A read-only connection. still=True is for a file nothing else is writing (a copy, a staged or unpacked
    database): SQLite then reads it as it lies and leaves no side files next to it."""
    from urllib.parse import quote
    return sqlite3.connect(f"file:{quote(Path(path).as_posix())}?mode=ro" + ("&immutable=1" if still else ""), uri=True, timeout=30)


def _no_side_files(db_file: Path) -> None:
    for ext in ("-wal", "-shm", "-journal"):
        try:
            Path(str(db_file) + ext).unlink(missing_ok=True)
        except OSError:
            pass


def counts_of(db_file: Path | str, still: bool = False) -> dict:
    """{accounts, lives, posts, activity, people, schema_version} of a database file; {} when there is none.
    still=True for a file nothing is writing to (see _ro)."""
    db_file = Path(db_file)
    if not db_file.is_file():
        return {}
    c = _ro(db_file, still)
    try:
        out = {}
        for name, table in (("accounts", "accounts"), ("lives", "live_sessions"), ("posts", "posts"), ("activity", "events"),
                            ("people", "users_cache")):
            try:
                out[name] = int(c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
            except sqlite3.Error:
                out[name] = 0
        try:
            row = c.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()
            out["schema_version"] = int(row[0]) if row else 1
        except (sqlite3.Error, ValueError, TypeError):
            out["schema_version"] = 1
        return out
    finally:
        c.close()


def check_db(db_file: Path | str) -> str:
    """"ok", or what SQLite says is wrong with a database file that nothing is writing to."""
    try:
        c = _ro(Path(db_file), still=True)
        try:
            rows = c.execute("PRAGMA quick_check(5)").fetchall()
            return "ok" if rows and rows[0][0] == "ok" else "; ".join(str(r[0]) for r in rows)[:300] or tr("no answer")
        finally:
            c.close()
    except sqlite3.Error as e:
        return str(e)[:300]


def _copy_db(dp, dest: Path, db=None) -> Path:
    """A consistent copy of the database at `dest`: db.copy_to when the app's database is given, else the same
    SQLite backup from a read-only connection (for a closed app). Never a plain copy of the live file."""
    if db is not None:
        return db.copy_to(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    src = _ro(Path(dp.db))
    out = sqlite3.connect(str(dest))
    try:
        src.backup(out)
        out.commit()
    finally:
        out.close()
        src.close()
    return dest


# -- the phone pairing stays with its PC ----------------------------------------------------------------
PAIRING_TABLE = "companion_people"   # the people who may open the phone app, each with the hash of their key (team.py)


def _table_sql(c: sqlite3.Connection, table: str) -> str:
    row = c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()
    return str(row[0]) if row and row[0] else ""


def _no_pairing(db_file: Path) -> None:
    """Empty the list of people who may open the phone app in a copy that is about to travel: like the pairing
    key in the settings, it belongs to the PC it was made on."""
    c = sqlite3.connect(str(db_file), timeout=10)
    try:
        if _table_sql(c, PAIRING_TABLE):
            c.execute("PRAGMA secure_delete=ON")
            c.execute(f"DELETE FROM {PAIRING_TABLE}")
            c.commit()
    finally:
        c.close()
    _no_side_files(db_file)


def _pairing_of(c: sqlite3.Connection) -> tuple[str, list[str], list[tuple]]:
    """(how the table is made, its columns, its rows) from this PC's database; ("", [], []) when it has none."""
    sql = _table_sql(c, PAIRING_TABLE)
    if not sql:
        return "", [], []
    cur = c.execute(f"SELECT * FROM {PAIRING_TABLE} ORDER BY id")
    return sql, [d[0] for d in cur.description], [tuple(r) for r in cur.fetchall()]


def _keep_pairing(staged: Path, kept: tuple[str, list[str], list[tuple]]) -> None:
    """Give the database that is about to be put in place this PC's list of people who may open the phone app,
    in place of whatever list it came with: an import never changes who is paired with this PC."""
    sql, cols, rows = kept
    c = sqlite3.connect(str(staged), timeout=10)
    try:
        if _table_sql(c, PAIRING_TABLE):
            c.execute("PRAGMA secure_delete=ON")
            c.execute(f"DELETE FROM {PAIRING_TABLE}")
        elif sql:
            c.execute(sql)
        if rows:
            have = {r[1] for r in c.execute(f"PRAGMA table_info({PAIRING_TABLE})")}
            use = [i for i, name in enumerate(cols) if name in have]
            c.executemany(f"INSERT INTO {PAIRING_TABLE}({', '.join(cols[i] for i in use)}) VALUES({', '.join('?' * len(use))})",
                          [tuple(r[i] for i in use) for r in rows])
        c.commit()
    finally:
        c.close()
    _no_side_files(staged)


def _roots(dp) -> dict[str, Path]:
    return {"chatlogs": Path(dp.chatlogs), "downloads": Path(dp.downloads), "recordings": Path(dp.recordings), AVATARS: Path(dp.avatars)}


def _files(root: Path, top: str, deep: bool = True, stop=None) -> list[tuple[str, Path, int]]:
    """[(name in the zip, file, size)] under one folder. Half-written and temporary files are left out."""
    out = []
    root = Path(root)
    if not root.is_dir():
        return out
    for p, e in (paths.walk(root) if deep else paths._entries(root)):
        if _stopped(stop):
            break
        try:
            if not e.is_file(follow_symlinks=False) or p.name.lower().endswith(SKIP_SUFFIXES):
                continue
            rel = p.relative_to(root).as_posix()
            out.append((f"{top}/{rel}", p, e.stat().st_size))
        except (OSError, ValueError):
            continue
    return out


def sizes(dp, stop=None) -> dict:
    """What each part would add to a bundle: {"database": bytes, "chatlogs": (files, bytes), "downloads": …,
    "recordings": …, "avatars": …}. Walks the folders: call it off the screen's thread."""
    out: dict = {"database": 0}
    try:
        out["database"] = Path(dp.db).stat().st_size
    except OSError:
        pass
    roots = _roots(dp)
    for key in list(PARTS) + [AVATARS]:
        fl = _files(roots[key], key, deep=key != AVATARS, stop=stop)
        out[key] = (len(fl), sum(s for _n, _p, s in fl))
    return out


def free_space(folder: Path | str) -> int:
    p = Path(folder)
    while not p.exists() and p.parent != p:
        p = p.parent
    try:
        return shutil.disk_usage(p).free
    except OSError:
        return 0


# -- export --------------------------------------------------------------------------------------------
def export_bundle(dp, settings, out_path, what: dict | None = None, progress: Callable | None = None, cancel=None, *,
                  db=None) -> dict:
    """Write one bundle to `out_path`. Returns its manifest.

    what: {"chatlogs": bool, "downloads": bool, "recordings": bool, "alert_keys": bool}; the database, the
    settings and the accounts' pictures always go in. progress(done bytes, total bytes, name). cancel: a
    threading.Event or a function; when it says stop the half-written file is removed and Cancelled is raised.
    db: the app's open Database, so the copy is taken with its own copy_to."""
    what = dict(what or {})
    out_path = Path(out_path)
    if out_path.suffix.lower() != ".zip":
        out_path = out_path.with_name(out_path.name + ".zip")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not Path(dp.db).is_file():
        raise TransferError(tr("There is no database to copy yet."))
    roots = _roots(dp)
    part = out_path.with_name(out_path.name + ".part")
    tmp = out_path.with_name(f".{out_path.stem}-db-{os.getpid()}.sqlite3")
    try:
        files: list[tuple[str, Path, int]] = _files(roots[AVATARS], AVATARS, deep=False, stop=cancel)
        for key, (top, _label) in PARTS.items():
            if what.get(key):
                files += _files(roots[key], top, stop=cancel)
        if _stopped(cancel):
            raise Cancelled()
        db_size = Path(dp.db).stat().st_size
        need = sum(s for _n, _p, s in files) + 2 * db_size + MARGIN
        have = free_space(out_path.parent)
        if have < need:
            raise TransferError(tr("Not enough free space where the file is being saved: it needs about {need} "
                                   "and {have} is free. Choose another drive or leave the recordings out.", need=human(need), have=human(have)))
        _tell(progress, 0, need, tr("Copying the database"))
        _copy_db(dp, tmp, db)
        try:
            _no_pairing(tmp)
        except sqlite3.Error as e:
            raise TransferError(tr("{name} could not be read to the end ({error}). Nothing was saved.", name=Path(dp.db).name, error=str(e))) from e
        files.insert(0, (DB_NAME, tmp, tmp.stat().st_size))
        total = sum(s for _n, _p, s in files)
        done = 0
        listed, skipped = [], []
        with zipfile.ZipFile(part, "w", allowZip64=True) as zf:
            for name, src, _size in files:
                if _stopped(cancel):
                    raise Cancelled()
                info = zipfile.ZipInfo(name, time.localtime(time.time())[:6])
                info.compress_type = zipfile.ZIP_STORED if src.suffix.lower() in STORED else zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                try:
                    f = open(src, "rb")
                except OSError:
                    skipped.append(name)   # gone or locked since it was listed: left out, and the manifest says so
                    continue
                sha, n = hashlib.sha256(), 0
                with f, zf.open(info, "w", force_zip64=True) as dst:
                    while True:
                        if _stopped(cancel):
                            raise Cancelled()
                        try:
                            buf = f.read(CHUNK)
                        except OSError as e:
                            raise TransferError(tr("{name} could not be read to the end ({error}). Nothing was saved.", name=src.name, error=str(e.strerror or e))) from e
                        if not buf:
                            break
                        dst.write(buf)
                        sha.update(buf)
                        n += len(buf)
                        done += len(buf)
                        _tell(progress, done, total, name)
                listed.append({"name": name, "size": n, "sha256": sha.hexdigest()})
            st = bundle_settings(settings.as_dict(), bool(what.get("alert_keys")))
            raw = json.dumps(st, indent=1, ensure_ascii=False, sort_keys=True).encode("utf-8")
            zf.writestr(zipfile.ZipInfo(SETTINGS_NAME, time.localtime(time.time())[:6]), raw, zipfile.ZIP_DEFLATED)
            listed.append({"name": SETTINGS_NAME, "size": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
            counts = counts_of(tmp, still=True)
            per = {top: [0, 0] for top in TOPS}
            for row in listed:
                top = row["name"].split("/", 1)[0]
                if top in per:
                    per[top][0] += 1
                    per[top][1] += row["size"]
            manifest = {
                "format": FORMAT, "app": APP_NAME, "app_version": __version__, "schema_version": counts.get("schema_version", 1),
                "made": time.time(),
                "includes": {"database": True, "settings": True, "alert_keys": bool(what.get("alert_keys")),
                             **{k: bool(what.get(k)) for k in PARTS}},
                "counts": {k: v for k, v in counts.items() if k != "schema_version"},
                "parts": {top: {"files": n, "bytes": b} for top, (n, b) in per.items()},
                "database_bytes": listed[0]["size"], "total_bytes": sum(r["size"] for r in listed),
                "roots": {"root": str(dp.root), **{k: str(v) for k, v in roots.items()}},
                "skipped": skipped, "files": listed,
            }
            zf.writestr(zipfile.ZipInfo(MANIFEST, time.localtime(time.time())[:6]),
                        json.dumps(manifest, indent=1, ensure_ascii=False).encode("utf-8"), zipfile.ZIP_DEFLATED)
        os.replace(part, out_path)
        log.info("bundle written: %s files, %s", len(listed), human(manifest["total_bytes"]))
        return manifest
    finally:
        for leftover in (tmp, Path(str(tmp) + ".part"), part):
            try:
                leftover.unlink(missing_ok=True)
            except OSError:
                pass
        _no_side_files(tmp)


# -- reading a bundle ----------------------------------------------------------------------------------
_BAD_CHARS = set('<>:"|?*\\')
_RESERVED = {"con", "prn", "aux", "nul"} | {f"com{i}" for i in range(1, 10)} | {f"lpt{i}" for i in range(1, 10)}


def safe_name(name) -> bool:
    """True for a name the import will unpack: the database, the settings, or a plain relative path under one of
    the known folders. No "..", no absolute or drive path, no backslash, nothing Windows treats specially."""
    if not isinstance(name, str) or not name or len(name) > 800:
        return False
    if name in (DB_NAME, OLD_DB_NAME, SETTINGS_NAME, MANIFEST):
        return True
    parts = name.split("/")
    if len(parts) < 2 or parts[0] not in TOPS:
        return False
    for p in parts:
        if p in ("", ".", "..") or p != p.strip() or p.endswith(".") or len(p) > 255:
            return False
        if any(ch in _BAD_CHARS or ord(ch) < 32 for ch in p):
            return False
        if p.split(".", 1)[0].lower() in _RESERVED:
            return False
    return True


def _is_link(info: zipfile.ZipInfo) -> bool:
    return (info.external_attr >> 16) & 0o170000 == 0o120000


def inspect_bundle(path) -> dict:
    """The manifest of a bundle, after checking that the file can be imported at all. Raises TransferError
    with the reason when it cannot. Does not read the big files (the checksums are checked while unpacking)."""
    from .db import SCHEMA_VERSION
    path = Path(path)
    try:
        zf = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as e:
        raise TransferError(tr("This is not a {app_name} data file, or it is damaged ({error}).", app_name=APP_NAME, error=str(e))) from e
    with zf:
        infos = zf.infolist()
        names = [i.filename for i in infos]
        if MANIFEST not in names:
            raise TransferError(tr("This is not a {app_name} data file: it has no list of contents.", app_name=APP_NAME))
        if zf.getinfo(MANIFEST).file_size > 256 * 1024 * 1024:
            raise TransferError(tr("The list of contents in this file is too large to be real."))
        try:
            man = json.loads(zf.read(MANIFEST).decode("utf-8"))
        except (ValueError, OSError, zipfile.BadZipFile, UnicodeDecodeError) as e:
            raise TransferError(tr("The list of contents in this file cannot be read ({error}).", error=str(e))) from e
    if not isinstance(man, dict) or not isinstance(man.get("files"), list) or not isinstance(man.get("format"), int):
        raise TransferError(tr("The list of contents in this file is not in a form this app knows."))
    if man["format"] > FORMAT:
        raise TransferError(tr("This file was made by a newer {app_name} ({version}). Update {app_name} on this PC first, then import it.",
                               app_name=APP_NAME, version=man.get('app_version', tr('unknown version'))))
    try:
        schema = int(man.get("schema_version"))
    except (TypeError, ValueError):
        raise TransferError(tr("The file does not say which database version it holds.")) from None
    if schema > SCHEMA_VERSION:
        raise TransferError(tr("This file holds a database of version {schema}, made by a newer {app_name} "
                               "({version}); this one reads up to version {reads}. "
                               "Update {app_name} on this PC first, then import it. Nothing was changed.",
                               schema=schema, app_name=APP_NAME, version=man.get('app_version', tr('unknown version')), reads=SCHEMA_VERSION))
    listed: dict[str, dict] = {}
    for row in man["files"]:
        if not (isinstance(row, dict) and isinstance(row.get("size"), int) and row["size"] >= 0
                and isinstance(row.get("sha256"), str) and len(row["sha256"]) == 64):
            raise TransferError(tr("The list of contents in this file is not in a form this app knows."))
        name = row.get("name")
        if not safe_name(name) or name == MANIFEST:
            raise TransferError(tr("The file lists a name that is not allowed ({name}), so none of it is imported.", name=repr(str(name)[:80])))
        if name.lower() in listed:
            raise TransferError(tr("The file lists {name} twice, so none of it is imported.", name=repr(name[:80])))
        listed[name.lower()] = row
    seen = set()
    for info in infos:
        n = info.filename
        if n == MANIFEST:
            continue
        if info.is_dir() or _is_link(info) or not safe_name(n):
            raise TransferError(tr("The file holds something that is not allowed ({name}), so none of it is imported.", name=repr(n[:80])))
        if n.lower() in seen:
            raise TransferError(tr("The file holds {name} twice, so none of it is imported.", name=repr(n[:80])))
        seen.add(n.lower())
        row = listed.get(n.lower())
        if row is None or row["name"] != n:
            raise TransferError(tr("The file holds {name}, which its list of contents does not name, so none of it is imported.", name=repr(n[:80])))
        if info.file_size != row["size"]:
            raise TransferError(tr("{name} is not the size its list of contents says, so none of it is imported.", name=repr(n[:80])))
    missing = [r["name"] for k, r in listed.items() if k not in seen]
    if missing:
        raise TransferError(tr("The file is incomplete: {count} of its files are missing (for example {name}).", count=i18n.fmt_int(len(missing)), name=repr(missing[0][:80])))
    if db_row(listed) is None:
        raise TransferError(tr("The file has no database in it."))
    return man


def _unpack(zf: zipfile.ZipFile, row: dict, dest: Path, progress, cancel, state: dict) -> None:
    """One file out of the zip to `dest`, checked against its checksum as it is written. The data goes to
    dest + ".importing" first and only gets its name when the checksum is right."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".importing")
    sha, n = hashlib.sha256(), 0
    try:
        with zf.open(row["name"]) as src, open(part, "wb") as out:
            while True:
                if _stopped(cancel):
                    raise Cancelled()
                buf = src.read(CHUNK)
                if not buf:
                    break
                n += len(buf)
                if n > row["size"]:
                    raise TransferError(tr("{name} is larger than its list of contents says. The import stopped.", name=repr(row['name'][:80])))
                sha.update(buf)
                out.write(buf)
                state["done"] += len(buf)
                _tell(progress, state["done"], state["total"], row["name"])
        if n != row["size"] or sha.hexdigest() != row["sha256"].lower():
            raise TransferError(tr("{name} is damaged (its checksum is wrong). The import stopped; "
                                   "copy the file from the other PC again.", name=repr(row['name'][:80])))
        os.replace(part, dest)
    except (zipfile.BadZipFile, OSError) as e:
        raise TransferError(tr("{name} could not be unpacked ({error}). The import stopped.", name=repr(row['name'][:80]), error=str(e))) from e
    finally:
        try:
            part.unlink(missing_ok=True)
        except OSError:
            pass


# -- folder names inside the database ------------------------------------------------------------------
def _norm(p: str) -> str:
    return str(p).replace("\\", "/").rstrip("/").lower()


def rebase(value, pairs: list[tuple[str, Path]]):
    """A file path saved on the other PC, as it is on this one. pairs: [(folder there, folder here)], the
    longest folder first. Anything that was not under one of those folders comes back unchanged."""
    if not isinstance(value, str) or not value:
        return value
    v = _norm(value)
    for old, new in pairs:
        o = _norm(old)
        if o and (v == o or v.startswith(o + "/")):
            rest = [x for x in value.replace("\\", "/")[len(o):].split("/") if x]
            return str(Path(new).joinpath(*rest)) if rest else str(new)
    return value


def rebase_database(db_file: Path, old_roots: dict, dp) -> int:
    """Rewrite the file paths in a database that came from another PC (or another data folder) so that they
    point into this PC's folders. Returns how many values changed."""
    here = {"root": Path(dp.root), **_roots(dp)}
    pairs = [(str(old_roots[k]), here[k]) for k in here if old_roots.get(k) and _norm(str(old_roots[k])) != _norm(str(here[k]))]
    if not pairs:
        return 0
    pairs.sort(key=lambda p: -len(_norm(p[0])))
    changed = 0
    c = sqlite3.connect(str(db_file))
    try:
        for table, key, cols in (("accounts", "id", ("avatar_path",)), ("posts", "rowid", ("thumb_path", "file_path", "info_path")),
                                 ("live_sessions", "id", ("recording_path", "chatlog_path"))):
            try:
                rows = c.execute(f"SELECT {key}, {', '.join(cols)} FROM {table}").fetchall()
            except sqlite3.Error:
                continue
            for row in rows:
                new = [rebase(v, pairs) for v in row[1:]]
                if list(row[1:]) != new:
                    c.execute(f"UPDATE {table} SET {', '.join(col + '=?' for col in cols)} WHERE {key}=?", (*new, row[0]))
                    changed += 1

        def walk(x):
            if isinstance(x, dict):
                return {k: walk(v) for k, v in x.items()}
            if isinstance(x, list):
                return [walk(v) for v in x]
            return rebase(x, pairs)
        try:
            rows = c.execute("SELECT id, data FROM events WHERE data IS NOT NULL AND length(data) > 2").fetchall()
        except sqlite3.Error:
            rows = []
        for eid, data in rows:
            try:
                d = json.loads(data)
            except (ValueError, TypeError):
                continue
            new = walk(d)
            if new != d:
                c.execute("UPDATE events SET data=? WHERE id=?", (json.dumps(new, ensure_ascii=False), eid))
                changed += 1
        c.commit()
    finally:
        c.close()
    return changed


# -- import --------------------------------------------------------------------------------------------
def import_dir(dp) -> Path:
    return Path(dp.root) / "Import"


def pending(dp) -> dict | None:
    """The import that is unpacked and waiting for the next start, or None."""
    try:
        return json.loads((import_dir(dp) / "pending.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def last_result(dp) -> dict | None:
    """What the last finished (or failed) import did, for the window to say."""
    try:
        return json.loads((import_dir(dp) / "last.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def cancel_pending(dp) -> bool:
    """Forget an import that has not been applied yet. The media files it added stay; nothing else changed."""
    d = import_dir(dp)
    had = (d / "pending.json").exists()
    for f in (d / "pending.json", d / "staged.sqlite3"):
        try:
            f.unlink(missing_ok=True)
        except OSError:
            pass
    _no_side_files(d / "staged.sqlite3")
    return had


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def import_bundle(path, dp, settings, progress: Callable | None = None, cancel=None, *, db=None, apply_now: bool = False) -> dict:
    """Unpack a bundle on this PC. Returns {"manifest", "added", "already", "differs", "backup", "pending", …}.

    The media files are added to this PC's folders (a file that is already there is left exactly as it is).
    The database in the bundle is checked, its folder names are rewritten for this PC, a backup of the
    current database is made, and the new one is left staged for the next start (see the top of this file).
    apply_now=True swaps it in at once: only for when no app has the database open."""
    from .db import SCHEMA_VERSION
    path = Path(path)
    man = inspect_bundle(path)
    rows = {r["name"]: r for r in man["files"]}
    roots = _roots(dp)
    stage_dir = import_dir(dp)
    staged = stage_dir / "staged.sqlite3"
    # what has to fit, drive by drive
    need: dict[str, int] = {}
    plan: list[tuple[dict, Path]] = []
    already = differs = 0
    for name, row in rows.items():
        top = name.split("/", 1)[0]
        if top not in roots:
            continue
        root = roots[top]
        dest = root.joinpath(*name.split("/")[1:])
        inside = root.resolve()
        if not dest.resolve().is_relative_to(inside):
            raise TransferError(tr("{name} would land outside the data folders, so none of it is imported.", name=repr(name[:80])))
        try:
            have = dest.stat().st_size if dest.is_file() else None
        except OSError:
            have = None
        if have is not None:
            if have == row["size"]:
                already += 1
            else:
                differs += 1
            continue
        plan.append((row, dest))
        drive = inside.anchor
        need[drive] = need.get(drive, 0) + row["size"]
    drive = Path(dp.root).resolve().anchor
    need[drive] = need.get(drive, 0) + 2 * db_row(rows)["size"]
    for drv, n in need.items():
        folder = next((r for r in list(roots.values()) + [Path(dp.root)] if r.resolve().anchor == drv), Path(dp.root))
        have_free = free_space(folder)
        if have_free < n + MARGIN:
            raise TransferError(tr("Not enough free space on {drive}: the import needs about {need} "
                                   "and {have} is free. Nothing was changed.", drive=drv or tr('the data drive'), need=human(n + MARGIN), have=human(have_free)))
    state = {"done": 0, "total": db_row(rows)["size"] + sum(r["size"] for r, _d in plan)}
    cancel_pending(dp)   # an earlier import that was never applied is superseded by this one
    added = 0
    try:
        with zipfile.ZipFile(path) as zf:
            _unpack(zf, db_row(rows), staged, progress, cancel, state)
            state_ok = check_db(staged)
            if state_ok != "ok":
                raise TransferError(tr("The database in the file is damaged ({state}). Nothing was changed.", state=state_ok))
            found = counts_of(staged, still=True)
            if found.get("schema_version", 1) > SCHEMA_VERSION:
                raise TransferError(tr("The database in the file is version {version}, newer than this app reads "
                                       "({reads}). Update {app_name} first. Nothing was changed.",
                                       version=found['schema_version'], reads=SCHEMA_VERSION, app_name=APP_NAME))
            try:
                new_settings = bundle_settings(json.loads(zf.read(SETTINGS_NAME).decode("utf-8")), alert_keys=True) \
                    if SETTINGS_NAME in rows else {}
            except (ValueError, UnicodeDecodeError, KeyError):
                new_settings = {}
            if not isinstance(new_settings, dict):
                new_settings = {}
            for row, dest in plan:
                _unpack(zf, row, dest, progress, cancel, state)
                added += 1
        rebased = rebase_database(staged, man.get("roots") if isinstance(man.get("roots"), dict) else {}, dp)
        _no_side_files(staged)
    except BaseException:
        try:
            staged.unlink(missing_ok=True)
        except OSError:
            pass
        _no_side_files(staged)
        raise
    backup = ""
    if Path(dp.db).is_file():
        dest = Path(dp.root) / "Backups" / f"{Path(dp.db).stem}.before-import-{time.strftime('%Y-%m-%d_%H-%M-%S')}.sqlite3"
        try:
            backup = str(_copy_db(dp, dest, db))
        except (sqlite3.Error, OSError) as e:
            staged.unlink(missing_ok=True)
            raise TransferError(tr("A backup of the current database could not be made ({error}), so it was not replaced. "
                                   "The media files that were added stay.", error=str(e))) from e
    note = {"staged": str(staged), "settings": new_settings, "backup": backup, "bundle": path.name, "when": time.time(),
            "from_version": man.get("app_version"), "counts": man.get("counts") or {}, "added": added, "already": already,
            "differs": differs, "rebased": rebased, "alert_keys": bool((man.get("includes") or {}).get("alert_keys"))}
    _write_json(stage_dir / "pending.json", note)
    out = dict(note, manifest=man, pending=True)
    if apply_now:
        res = apply_pending(dp, settings)
        out.update(pending=False, applied=bool(res and res.get("ok")), result=res)
        if not out["applied"]:
            raise TransferError((res or {}).get("error") or tr("The database could not be put in place. Nothing was replaced."))
    log.info("import unpacked from %s: %s files added, %s already here, %s left as they were", path.name, added, already, differs)
    return out


def apply_pending(dp, settings=None) -> dict | None:
    """Put a staged import in place: the current database is moved into Backups, the staged one takes its
    name, and the bundle's settings are saved. None when nothing is waiting. Only call this when no app has the
    database open. On any failure the old database is put back and {"ok": False, "error"} is returned."""
    note = pending(dp)
    if note is None:
        return None
    d = import_dir(dp)
    staged = Path(note.get("staged") or d / "staged.sqlite3")
    cur = Path(dp.db)
    res = {"ok": False, "when": time.time(), "bundle": note.get("bundle"), "counts": note.get("counts") or {},
           "added": note.get("added", 0), "already": note.get("already", 0), "differs": note.get("differs", 0), "kept": ""}

    def finish(error: str = "") -> dict:
        res["error"] = error
        try:
            (d / "pending.json").unlink(missing_ok=True)
            if error:
                staged.unlink(missing_ok=True)
            _no_side_files(staged)
            _write_json(d / "last.json", res)
        except OSError:
            pass
        return res
    if staged.resolve().parent != d.resolve() or not staged.is_file():
        return finish(tr("The unpacked database was no longer there, so nothing was replaced."))
    state = check_db(staged)
    if state != "ok":
        return finish(tr("The unpacked database did not pass its check ({state}), so nothing was replaced.", state=state))
    aside = None
    kept: tuple[str, list[str], list[tuple]] = ("", [], [])
    try:
        if cur.is_file():
            try:   # fold the side files into the main file so that one file is the whole old database
                c = sqlite3.connect(str(cur), timeout=10)
                try:
                    c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
                    kept = _pairing_of(c)   # who is paired with this PC: that list stays, whatever the file holds
                finally:
                    c.close()
            except sqlite3.Error as e:
                return finish(tr("The current database is in use or cannot be read ({error}), so it was not replaced.", error=str(e)))
        try:
            _keep_pairing(staged, kept)
        except sqlite3.Error as e:
            return finish(tr("The database could not be put in place ({error}), so the old one was kept.", error=str(e)))
        if cur.is_file():
            aside = Path(dp.root) / "Backups" / f"{cur.stem}.replaced-{time.strftime('%Y-%m-%d_%H-%M-%S')}{cur.suffix}"
            aside.parent.mkdir(parents=True, exist_ok=True)
            os.replace(cur, aside)
        for ext in ("-wal", "-shm"):   # the old database's side files must not be applied to the new one
            Path(str(cur) + ext).unlink(missing_ok=True)
        try:
            os.replace(staged, cur)
        except OSError:
            if aside is not None:
                os.replace(aside, cur)
            raise
    except OSError as e:
        return finish(tr("The database could not be put in place ({error}), so the old one was kept.", error=str(e)))
    res["ok"] = True
    res["kept"] = str(aside) if aside is not None else ""
    early = note.get("backup") or ""
    if aside is not None and early:   # the file just moved aside is the newer and complete copy of the same thing
        try:
            if Path(early).resolve().parent == aside.parent.resolve():
                Path(early).unlink(missing_ok=True)
        except OSError:
            pass
    try:
        shutil.rmtree(Path(dp.cache) / "summaries", ignore_errors=True)   # read from the old database's lives
    except OSError:
        pass
    values = bundle_settings(note.get("settings") if isinstance(note.get("settings"), dict) else {}, alert_keys=True)
    if settings is not None and values:
        try:
            settings.set_many(values)
        except Exception as e:  # noqa: BLE001 - the data is in; the settings can be set by hand
            log.warning("the imported settings could not be saved: %s", e)
    log.info("import applied from %s; the database from before is kept as %s", note.get("bundle"), aside.name if aside else "(there was none)")
    return finish()


def apply_at_start(settings) -> dict | None:
    """Called once from app.main, before the database is opened. Never raises: a start must not fail because
    of an import; whatever went wrong is in <data>/Import/last.json and in the log."""
    try:
        return apply_pending(settings.data_paths(), settings)
    except Exception:  # noqa: BLE001
        log.exception("a waiting import could not be applied; the app starts with the data it had")
        return None
