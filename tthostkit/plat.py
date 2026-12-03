"""What differs between Windows and the Mac, in one place.

The rest of the app asks this module instead of asking which system it is on: where settings
and data live, how to start at sign-in, how to open a file, how to show an alert and play a
sound. On Windows every answer is what the app did before this module existed."""
from __future__ import annotations

import logging
import os
import plistlib
import subprocess
import sys
import time
from pathlib import Path

from .i18n import tr

log = logging.getLogger("tthostkit.plat")

IS_WIN = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"

# subprocess creation flags. They exist on Windows only; anywhere else they must be 0.
NO_WINDOW = 0x08000000 if IS_WIN else 0        # CREATE_NO_WINDOW
DETACHED = 0x00000008 if IS_WIN else 0         # DETACHED_PROCESS
BELOW_NORMAL = 0x00004000 if IS_WIN else 0     # BELOW_NORMAL_PRIORITY_CLASS
EXE = ".exe" if IS_WIN else ""
TOOL_ARGS_AT = 1 if IS_WIN else 3               # where extra arguments go in a tool() command: after its own words

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
MAC_AGENT = "io.github.tthostkit.app"           # the name of the start-at-login entry on a Mac
START_LABEL = "Start at login" if IS_MAC else "Start with Windows"
FILES_APP = "Finder" if IS_MAC else "File Explorer"
MENU_PLACE = "menu bar" if IS_MAC else "tray"


def _packaged() -> bool:
    """True when this copy runs from the Microsoft Store package (MSIX). Windows answers that itself: a process
    inside a package has a package name, any other process gets APPMODEL_ERROR_NO_PACKAGE (15700)."""
    if not IS_WIN:
        return False
    try:
        import ctypes
        n = ctypes.c_uint32(0)
        return ctypes.windll.kernel32.GetCurrentPackageFullName(ctypes.byref(n), None) != 15700
    except Exception:  # noqa: BLE001  (Windows before 8 has no such call: not a package)
        return False


# The Store copy cannot change its own files (Windows keeps them read-only) and gets new versions from the Store,
# so its updaters are off. It starts through its own name, which stays the same from one Store version to the next.
PACKAGED = _packaged()
STORE_ALIAS = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Microsoft" / "WindowsApps" / "tthostkit.exe"


def user_name() -> str:
    return os.environ.get("USERNAME") or os.environ.get("USER") or "user"


# ---- folders ----------------------------------------------------------------------------------
def settings_base() -> Path:
    """The folder that holds the app's settings folder."""
    if IS_WIN:
        return Path(os.environ.get("APPDATA", str(Path.home())))
    if IS_MAC:
        return Path.home() / "Library" / "Application Support"
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")


def data_base() -> Path:
    """The folder that holds the app's data folder."""
    if IS_WIN:
        return Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
    if IS_MAC:
        return Path.home() / "Library" / "Application Support"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")


def default_logs(app_id: str) -> Path | None:
    """Where logs go when the data folder is the default one. None means inside the data folder."""
    return Path.home() / "Library" / "Logs" / app_id if IS_MAC else None


def ffmpeg_candidates() -> list[Path]:
    if IS_WIN:
        return [Path(r"C:\ProgramData\chocolatey\bin\ffmpeg.exe"),
                Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Links" / "ffmpeg.exe",
                Path(r"C:\Program Files\ffmpeg\bin\ffmpeg.exe")]
    # a Mac app started from Finder does not get the Terminal's PATH, so Homebrew's folders are named here
    return [Path("/opt/homebrew/bin/ffmpeg"), Path("/usr/local/bin/ffmpeg"), Path("/opt/local/bin/ffmpeg"), Path("/usr/bin/ffmpeg")]


def ffmpeg_hint() -> str:
    """One plain sentence on how to get ffmpeg on this system."""
    if IS_MAC:
        return tr("ffmpeg was not found. In Terminal, run: brew install ffmpeg  (Homebrew is at brew.sh).")
    return tr("ffmpeg was not found. In PowerShell, run: winget install Gyan.FFmpeg")


def script(name: str) -> Path:
    """A console script (yt-dlp and so on) installed next to the interpreter."""
    return Path(sys.executable).with_name(name + EXE)


def tool(name: str) -> list[str]:
    """How to start yt-dlp or gallery-dl. On Windows it is the .exe beside the interpreter, as before. Elsewhere
    the module is run by the interpreter, because a script's first line names a folder that a moved app no longer has."""
    if IS_WIN:
        return [str(script(name))]
    return [sys.executable, "-m", name.replace("-", "_")]


def python(windowed: bool = False) -> Path:
    exe = Path(sys.executable)
    if not IS_WIN:
        return exe
    cand = exe.with_name("pythonw.exe" if windowed else "python.exe")
    return cand if cand.exists() else exe


def app_bundle(project_dir: Path) -> Path | None:
    """The .app this copy runs from on a Mac, or None (a source checkout, or not a Mac)."""
    if IS_MAC:
        for p in Path(project_dir).resolve().parents:
            if p.suffix == ".app":
                return p
    return None


def launch_args(project_dir: Path, extra: list[str]) -> list[str]:
    """The command that starts the app, as a list."""
    if PACKAGED:
        return [str(STORE_ALIAS), *extra]
    app = app_bundle(project_dir)
    if app:
        return ["/usr/bin/open", "-n", str(app), "--args", *extra]
    return [str(python(windowed=True)), "-X", "utf8", str(Path(project_dir) / "launch.pyw"), *extra]


# ---- the process ------------------------------------------------------------------------------
def set_app_id(aumid: str) -> None:
    """Windows groups windows and alerts by this name. Nothing to do elsewhere."""
    if IS_WIN:
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(aumid)
        except Exception:  # noqa: BLE001
            pass


def wait_for_pid(pid: int, timeout: float = 60) -> None:
    """Return when the process has gone, or after `timeout` seconds."""
    if IS_WIN:
        import ctypes
        h = ctypes.windll.kernel32.OpenProcess(0x00100000, False, int(pid))  # SYNCHRONIZE
        if h:
            ctypes.windll.kernel32.WaitForSingleObject(h, int(timeout * 1000))
            ctypes.windll.kernel32.CloseHandle(h)
        return
    end = time.time() + timeout
    while time.time() < end:
        try:
            os.kill(int(pid), 0)
        except (ProcessLookupError, PermissionError, OSError):
            return
        time.sleep(0.2)


# ---- start at sign-in -------------------------------------------------------------------------
def mac_agent_file() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{MAC_AGENT}.plist"


def set_autostart(on: bool, app_id: str, win_command: str, args: list[str]) -> None:
    """Windows: a value under the user's Run key. Mac: a LaunchAgent file, read at the next login."""
    if IS_WIN:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE) as k:
            if on:
                winreg.SetValueEx(k, app_id, 0, winreg.REG_SZ, win_command)
            else:
                try:
                    winreg.DeleteValue(k, app_id)
                except FileNotFoundError:
                    pass
        return
    if not IS_MAC:
        return
    f = mac_agent_file()
    if not on:
        f.unlink(missing_ok=True)
        return
    want = plistlib.dumps({"Label": MAC_AGENT, "ProgramArguments": args, "RunAtLoad": True, "ProcessType": "Interactive"})
    if not f.exists() or f.read_bytes() != want:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(want)


def autostart_enabled(app_id: str) -> bool:
    if IS_WIN:
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
                winreg.QueryValueEx(k, app_id)
                return True
        except FileNotFoundError:
            return False
    return IS_MAC and mac_agent_file().exists()


# ---- files ------------------------------------------------------------------------------------
def open_path(p: str | Path) -> None:
    """Open a file or folder the way a double-click would."""
    if IS_WIN:
        os.startfile(str(p))  # noqa: S606 - opening a local file the user chose
    else:
        subprocess.Popen(["open" if IS_MAC else "xdg-open", str(p)])


def reveal(p: str | Path) -> None:
    """Show a file in its folder, selected."""
    if IS_WIN:
        subprocess.Popen(["explorer", "/select,", str(p)])
    elif IS_MAC:
        subprocess.Popen(["open", "-R", str(p)])
    else:
        subprocess.Popen(["xdg-open", str(Path(p).parent)])


# ---- sound and alerts -------------------------------------------------------------------------
# The Mac's own sounds that stand in for the Windows notification sounds of the same setting.
MAC_SOUNDS = {"Default": "Glass", "IM": "Pop", "Mail": "Purr", "Reminder": "Tink", "SMS": "Ping", "Alarm": "Sosumi", "Alarm2": "Basso",
              "Call": "Hero", "Call2": "Submarine"}


def beep() -> None:
    try:
        if IS_WIN:
            import winsound
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
        elif IS_MAC:
            subprocess.Popen(["afplay", "/System/Library/Sounds/Tink.aiff"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:  # noqa: BLE001 - a beep is never worth an error
        pass


def play_file(path: str) -> None:
    """Play a sound file without waiting for it to end."""
    if IS_WIN:
        import winsound
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
    elif IS_MAC:
        subprocess.Popen(["afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _as(s: str) -> str:
    """A string as AppleScript writes one."""
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\r", " ").replace("\n", " ") + '"'


def mac_notify_script(title: str, body: str, sound: str = "") -> str:
    s = f"display notification {_as(body)} with title {_as(title)}"
    return s + (f" sound name {_as(sound)}" if sound else "")


def mac_notify(title: str, body: str, sound: str = "") -> None:
    """A Mac alert in Notification Centre. It carries no buttons; the Mac shows it under 'Script Editor'
    until the app is a signed bundle with its own alert permission."""
    r = subprocess.run(["/usr/bin/osascript", "-e", mac_notify_script(title, body, sound)], capture_output=True, text=True, timeout=15)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or tr("the Mac refused the alert")).strip()[:200])
