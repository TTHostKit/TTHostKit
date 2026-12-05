"""Filesystem locations. Data root is configurable; settings live in %APPDATA% (on a Mac, in
~/Library/Application Support). What differs by system comes from plat."""
from __future__ import annotations

import os
from pathlib import Path

from . import plat

PROJECT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT_DIR / "assets"
APP_ICON = ASSETS_DIR / "app.ico"
APP_PNG = ASSETS_DIR / "app.png"

DEFAULT_DATA_ROOT = plat.data_base() / "TTHostKit" / "Data"
OLD_DATA_ROOT = plat.data_base() / "TikTokWatch" / "Data"  # the default before 2.0.0


def env(name: str) -> str:
    """An environment setting by its short name: TTHOSTKIT_<NAME>, or the old TIKTOKWATCH_<NAME>."""
    return os.environ.get("TTHOSTKIT_" + name) or os.environ.get("TIKTOKWATCH_" + name) or ""


FFMPEG_CANDIDATES = plat.ffmpeg_candidates()


_RUNS: dict[tuple, bool] = {}   # (path, changed, size) -> whether that file answered as ffmpeg
_PROBING: set = set()            # keys being asked on a helper thread right now


def _may_wait() -> bool:
    """Whether this thread may wait for ffmpeg to answer: not the window's thread and not the engine's event
    loop (asking there froze the window or held up every check for up to 8 s a file)."""
    import asyncio
    import threading
    if threading.current_thread() is threading.main_thread():
        return False
    try:
        asyncio.get_running_loop()
        return False
    except RuntimeError:
        return True


def warm_ffmpeg(configured: str = "") -> None:
    """Ask every possible ffmpeg on a helper thread now, so that later lookups find the answers kept."""
    import threading
    threading.Thread(target=find_ffmpeg, args=(configured,), name="ffmpeg-probe", daemon=True).start()


def ffmpeg_runs(path: str) -> bool:
    """Whether the file at `path` really is an ffmpeg that starts: it is asked for its version, once (the answer
    is kept until the file changes). A file named ffmpeg.exe is not always ffmpeg: a package manager's launcher
    whose program was removed, or a copy of it in the wrong folder, ends at once with an error code, and every
    recording made with it failed without a word. A file that takes too long to answer is given the benefit
    of the doubt."""
    import subprocess
    try:
        st = os.stat(path)
        key = (str(path), st.st_mtime_ns, st.st_size)
    except OSError:
        return False
    if key not in _RUNS and not _may_wait():
        # not asked yet, and this thread must not wait: ask on a helper thread, and give the file the benefit of
        # the doubt meanwhile (what every version before 2.3.0 did with every file)
        if key not in _PROBING:
            import threading
            _PROBING.add(key)
            threading.Thread(target=lambda: (ffmpeg_runs(path), _PROBING.discard(key)), name="ffmpeg-probe", daemon=True).start()
        return True
    if key not in _RUNS:
        try:
            r = subprocess.run([str(path), "-version"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=8, creationflags=plat.NO_WINDOW)
            _RUNS[key] = r.returncode == 0 and b"ffmpeg" in r.stdout[:400].lower()
        except subprocess.TimeoutExpired:
            _RUNS[key] = True
        except (OSError, ValueError):
            _RUNS[key] = False
    return _RUNS[key]


def _ffmpeg_places(configured: str = "") -> list[str]:
    """Every file that could be ffmpeg, best first: the one set in Settings, each one on PATH (not only the
    first), the well-known install folders, and winget's packages."""
    import shutil
    out: list[str] = []

    def add(x) -> None:
        x = str(x) if x else ""
        if x and x not in out and Path(x).exists():
            out.append(x)

    add(configured)
    add(shutil.which("ffmpeg"))
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        if folder.strip():
            try:
                add(shutil.which("ffmpeg", path=folder.strip().strip('"')))
            except OSError:
                pass
    for c in FFMPEG_CANDIDATES:
        add(c)
    wg = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    if plat.IS_WIN and wg.exists():
        for hit in wg.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"):
            add(hit)
    return out


def find_ffmpeg(configured: str = "") -> str:
    """The ffmpeg to use: the first of the path set in Settings, PATH and the well-known install locations
    that really runs (see ffmpeg_runs). When none of them runs, the first that is there at all, as before,
    so that what is said about it names a real file."""
    places = _ffmpeg_places(configured)
    for x in places:
        if ffmpeg_runs(x):
            return x
    return places[0] if places else (configured or "ffmpeg")


def settings_dir() -> Path:
    base = env("SETTINGS_DIR") or str(plat.settings_base() / "TTHostKit")
    p = Path(base)
    p.mkdir(parents=True, exist_ok=True)
    return p


def settings_file() -> Path:
    return settings_dir() / "settings.json"


def venv_python(windowed: bool = False) -> Path:
    return plat.python(windowed)


def venv_script(name: str) -> Path:
    """Path to a console script (yt-dlp.exe etc.) next to the interpreter."""
    return plat.script(name)


def _entries(folder: Path) -> list:
    try:
        with os.scandir(folder) as it:
            return [(folder / e.name, e) for e in it]
    except OSError:  # not a folder, gone meanwhile, or not allowed in
        return []


def walk(root: str | Path):
    """(path, directory entry) of everything under a folder, as Path.rglob("*") lists it (in the order of the
    Python this app ships with: a folder's entries, then those of each of its sub-folders, then deeper;
    links to folders are listed, not entered).
    The entry already knows what is a file and, on Windows, its size and time, so nothing is asked of the
    disk a second time per file: on a big data folder that is the difference between seconds and a moment."""
    root = Path(root)
    first = _entries(root)
    yield from first
    todo = [first]
    while todo:
        deeper = []
        for path, e in todo.pop():
            try:
                is_dir = e.is_dir(follow_symlinks=False)
            except OSError:
                is_dir = False
            if is_dir:
                inside = _entries(path)
                yield from inside
                deeper.append(inside)
        todo += reversed(deeper)


def folder_stats(folders, stop=None) -> tuple[int, int]:
    """(file count, total bytes) under the given folders. A file being written right now may be counted
    at the size the folder last noted for it (Windows updates that when the file is closed).
    stop: a threading.Event; once it is set the count ends early with what it has so far (the caller
    no longer wants the answer)."""
    n = size = 0
    for root in folders:
        for _f, e in walk(root):
            if stop is not None and stop.is_set():
                return n, size
            try:
                if e.is_file():
                    n += 1
                    size += e.stat().st_size
            except OSError:
                pass
    return n, size


def _folder_key(handle: str) -> str:
    """The folder name an account's files go under, as the recorder and the library make it,
    lower-cased because Windows and most Macs treat JANE and jane as the same folder."""
    name = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in str(handle or "")).strip("._")[:80]
    return (name or "live").lower()


def shares_folder(handle: str, other_handles) -> bool:
    """True when another watched account keeps its files in the same folder as this one
    (jane, jane_ and _jane all use the folder "jane"). Such a folder must never be emptied or
    trimmed for one of them, because the files of the other would go too."""
    mine = _folder_key(handle)
    me = str(handle or "").lower()
    return any(_folder_key(h) == mine for h in (other_handles or ()) if str(h or "").lower() != me)


DB_FILE, LOG_FILE = "tthostkit.sqlite3", "tthostkit.log"
OLD_DB_FILE, OLD_LOG_FILE = "tiktokwatch.sqlite3", "tiktokwatch.log"   # the names up to 2.1
DB_STEMS = (Path(DB_FILE).stem, Path(OLD_DB_FILE).stem)   # copies of the database carry one of these at the front
DB_SIDES = ("-wal", "-shm", "-journal")                   # what SQLite keeps beside a database that is in use


def daily_copies(folder: Path | str, *stems: str) -> list[Path]:
    """The daily copies of the database in a folder, oldest first: <name>-<year>-<month>-<day>.sqlite3, under
    the name of today, the name up to 2.1 and any other name given."""
    folder = Path(folder)
    if not folder.is_dir():
        return []
    found = {f for stem in dict.fromkeys(DB_STEMS + stems) for f in folder.glob(f"{stem}-????-??-??.sqlite3")}
    return sorted(found, key=lambda f: (f.stem[-10:], f.name))


def foreign_wal(db: Path | str) -> bool:
    """Whether the -wal file beside a database belongs to another, much smaller database, so that opening the
    two together would cut the database down to a fraction of itself. It happens when a second copy of the
    app that saw an empty data folder left its side files where the real database is. Only what the files
    themselves say is used: the size the database has on disk, and the size the last complete write in the
    -wal file says it should have. A -wal file that would leave at least half of the database is never
    called foreign."""
    import struct
    db = Path(db)
    wal = Path(str(db) + "-wal")
    try:
        if not db.is_file() or not wal.is_file() or wal.stat().st_size < 56:
            return False
        with open(db, "rb") as f:
            head = f.read(100)
        if len(head) < 100 or head[:16] != b"SQLite format 3" + bytes(1):
            return False
        page = struct.unpack(">H", head[16:18])[0] or 65536
        if page == 1:
            page = 65536
        have = db.stat().st_size // page
        with open(wal, "rb") as f:
            wh = f.read(32)
            if len(wh) < 32 or struct.unpack(">I", wh[:4])[0] not in (0x377F0682, 0x377F0683):
                return False
            if struct.unpack(">I", wh[8:12])[0] != page:
                return True                      # written for a database with pages of another size
            salts = wh[16:24]
            says = 0
            while True:
                fh = f.read(24)
                if len(fh) < 24 or fh[8:16] != salts:
                    break
                size_after = struct.unpack(">I", fh[4:8])[0]
                if len(f.read(page)) < page:
                    break
                if size_after:
                    says = size_after
        return bool(says) and have > 64 and says * 2 < have
    except OSError:
        return False


def set_aside_foreign_wal(db: Path | str, backups: Path | str) -> Path | None:
    """Move a foreign -wal file (see foreign_wal) and its -shm out of the way, into the backups folder. Nothing
    is deleted. Returns the folder they went to, or None when there was nothing to do or it could not be done
    (the caller then goes on as before)."""
    import time
    db = Path(db)
    if not foreign_wal(db):
        return None
    dest = Path(backups) / ("side-files-of-another-database-" + time.strftime("%Y-%m-%d_%H-%M-%S"))
    try:
        dest.mkdir(parents=True, exist_ok=True)
        for ext in ("-wal", "-shm"):
            side = Path(str(db) + ext)
            if side.exists():
                os.replace(side, dest / side.name)
    except OSError:
        return None
    return dest


def adopt_names(dp: "DataPaths") -> list[str]:
    """Give the database and the log of a version up to 2.1 their names of today. Called once at every
    start, before the log and the database are opened. Returns what was renamed, for the log.

    The database is renamed only when there is no database under the new name. Its side files go with
    it, because a database without its side files can lose what was saved last. When any of it cannot
    be renamed (another program has the file open, the drive is read-only) everything is put back and
    the app goes on with the old name: `dp.db` stays the old file, and it is tried again at the next start."""
    done: list[str] = []
    old_log, new_log = dp.logs / OLD_LOG_FILE, dp.logs / LOG_FILE
    try:
        if old_log.is_file() and not new_log.exists():
            old_log.rename(new_log)
            done.append(f"{OLD_LOG_FILE} -> {LOG_FILE}")
    except OSError:
        pass   # the old log stays where it is; the cleanup of old logs removes it in time
    old, new = dp.root / OLD_DB_FILE, dp.root / DB_FILE
    if new.exists() or not old.is_file():
        return done
    moved: list[tuple[Path, Path]] = []
    try:
        for ext in ("",) + DB_SIDES:
            a, b = Path(str(old) + ext), Path(str(new) + ext)
            if not a.exists():
                continue
            if ext:
                os.replace(a, b)   # a side file under the new name with no database beside it belongs to nothing
            else:
                a.rename(b)
            moved.append((a, b))
    except OSError:
        for a, b in reversed(moved):
            try:
                b.rename(a)
            except OSError:
                pass
        dp.db = (old if old.exists() else new)
        return done
    dp.db = new
    done.append(f"{OLD_DB_FILE} -> {DB_FILE}")
    return done


class DataPaths:
    """All data folders, derived from the configured root and overrides."""

    def __init__(self, root: str | Path | None = None, downloads: str = "",
                 recordings: str = "", chatlogs: str = ""):
        self.root = Path(root) if root else DEFAULT_DATA_ROOT
        self.db = self.root / DB_FILE
        if not self.db.exists() and (self.root / OLD_DB_FILE).exists():
            self.db = self.root / OLD_DB_FILE   # a database of a version up to 2.1 that has not been renamed yet (see adopt_names)
        self.downloads = Path(downloads) if downloads else self.root / "Downloads"
        self.recordings = Path(recordings) if recordings else self.root / "Recordings"
        self.chatlogs = Path(chatlogs) if chatlogs else self.root / "ChatLogs"
        self.clips = self.root / "Clips"
        self.exports = self.root / "Exports"
        self.screenshots = self.root / "Screenshots"
        self.cache = self.root / "Cache"
        self.avatars = self.cache / "avatars"
        self.viewer_pics = self.avatars / "viewers"  # gifters' pictures, for share cards
        self.logs = (not root and plat.default_logs("TTHostKit")) or self.root / "Logs"   # a Mac keeps logs in ~/Library/Logs
        self.log_file = self.logs / LOG_FILE

    def viewer_pic(self, user_id: str) -> Path:
        """Where the picture of one viewer is kept (it may not have been fetched)."""
        name = "".join(ch for ch in str(user_id) if ch.isalnum())[:40] or "unknown"
        return self.viewer_pics / f"{name}.jpg"

    def account_folders(self, handle: str, others=None) -> list[Path]:
        """Folders that hold one account's library (those that exist).
        others: the handles of the other watched accounts; when one of them uses the same folder
        name, nothing is returned, so removing this account cannot take the other's files."""
        name = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in handle).strip("._")[:80]
        if not name:
            return []
        if others and shares_folder(handle, others):
            return []
        roots = (self.downloads, self.recordings, self.chatlogs, self.clips, self.exports, self.screenshots)
        return [r / name for r in roots if (r / name).is_dir()]

    def ensure(self) -> "DataPaths":
        for p in (self.root, self.downloads, self.recordings, self.chatlogs,
                  self.cache, self.avatars, self.logs):
            p.mkdir(parents=True, exist_ok=True)
        return self
