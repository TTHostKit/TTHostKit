"""Filesystem locations. Data root is configurable; settings live in %APPDATA%."""
from __future__ import annotations

import os
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT_DIR / "assets"
APP_ICON = ASSETS_DIR / "app.ico"
APP_PNG = ASSETS_DIR / "app.png"

DEFAULT_DATA_ROOT = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "TTHostKit" / "Data"
OLD_DATA_ROOT = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "TikTokWatch" / "Data"  # the default before 2.0.0


def env(name: str) -> str:
    """An environment setting by its short name: TTHOSTKIT_<NAME>, or the old TIKTOKWATCH_<NAME>."""
    return os.environ.get("TTHOSTKIT_" + name) or os.environ.get("TIKTOKWATCH_" + name) or ""


FFMPEG_CANDIDATES = [
    Path(r"C:\ProgramData\chocolatey\bin\ffmpeg.exe"),
    Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Links" / "ffmpeg.exe",
    Path(r"C:\Program Files\ffmpeg\bin\ffmpeg.exe"),
]


def find_ffmpeg(configured: str = "") -> str:
    """Configured path if it exists, else PATH, else well-known install locations."""
    import shutil
    if configured and Path(configured).exists():
        return configured
    w = shutil.which("ffmpeg")
    if w:
        return w
    for c in FFMPEG_CANDIDATES:
        if c.exists():
            return str(c)
    wg = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    if wg.exists():
        for hit in wg.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"):
            return str(hit)
    return configured or "ffmpeg"


def settings_dir() -> Path:
    base = env("SETTINGS_DIR") or os.path.join(os.environ.get("APPDATA", str(Path.home())), "TTHostKit")
    p = Path(base)
    p.mkdir(parents=True, exist_ok=True)
    return p


def settings_file() -> Path:
    return settings_dir() / "settings.json"


def venv_python(windowed: bool = False) -> Path:
    exe = Path(sys.executable)
    name = "pythonw.exe" if windowed else "python.exe"
    cand = exe.with_name(name)
    return cand if cand.exists() else exe


def venv_script(name: str) -> Path:
    """Path to a console script (yt-dlp.exe etc.) next to the interpreter."""
    exe = Path(sys.executable).with_name(name + ".exe")
    return exe


def folder_stats(folders) -> tuple[int, int]:
    """(file count, total bytes) under the given folders."""
    n = size = 0
    for root in folders:
        for f in Path(root).rglob("*"):
            try:
                if f.is_file():
                    n += 1
                    size += f.stat().st_size
            except OSError:
                pass
    return n, size


class DataPaths:
    """All data folders, derived from the configured root and overrides."""

    def __init__(self, root: str | Path | None = None, downloads: str = "",
                 recordings: str = "", chatlogs: str = ""):
        self.root = Path(root) if root else DEFAULT_DATA_ROOT
        self.db = self.root / "tiktokwatch.sqlite3"
        self.downloads = Path(downloads) if downloads else self.root / "Downloads"
        self.recordings = Path(recordings) if recordings else self.root / "Recordings"
        self.chatlogs = Path(chatlogs) if chatlogs else self.root / "ChatLogs"
        self.clips = self.root / "Clips"
        self.exports = self.root / "Exports"
        self.screenshots = self.root / "Screenshots"
        self.cache = self.root / "Cache"
        self.avatars = self.cache / "avatars"
        self.viewer_pics = self.avatars / "viewers"  # gifters' pictures, for share cards
        self.logs = self.root / "Logs"
        self.log_file = self.logs / "tiktokwatch.log"

    def viewer_pic(self, user_id: str) -> Path:
        """Where the picture of one viewer is kept (it may not have been fetched)."""
        name = "".join(ch for ch in str(user_id) if ch.isalnum())[:40] or "unknown"
        return self.viewer_pics / f"{name}.jpg"

    def account_folders(self, handle: str) -> list[Path]:
        """Folders that hold one account's library (those that exist)."""
        name = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in handle).strip("._")[:80]
        if not name:
            return []
        roots = (self.downloads, self.recordings, self.chatlogs, self.clips, self.exports, self.screenshots)
        return [r / name for r in roots if (r / name).is_dir()]

    def ensure(self) -> "DataPaths":
        for p in (self.root, self.downloads, self.recordings, self.chatlogs,
                  self.cache, self.avatars, self.logs):
            p.mkdir(parents=True, exist_ok=True)
        return self
