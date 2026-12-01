"""The move from the app's old name (TikTok Watch) to TT HostKit, done once at start-up so
nothing is lost: settings, where the data lives, start-with-Windows, the notification identity and
the shortcuts. Each step does nothing when there is nothing old to move, and no step ever deletes
user data. The data folder itself is never moved: if it was at the old default place, the app is
simply told to keep using it there."""
from __future__ import annotations

import json
import logging
import shutil
import subprocess
from pathlib import Path

from . import APP_ID, APP_NAME, AUMID

log = logging.getLogger("tiktokwatch.migrate")

OLD_ID, OLD_NAME, OLD_AUMID = "TikTokWatch", "TikTok Watch", "Local.TikTokWatch.App"


def move_settings(appdata: Path) -> str:
    """%APPDATA%/TikTokWatch -> %APPDATA%/TTHostKit, when the new one is not there yet."""
    old, new = Path(appdata) / OLD_ID, Path(appdata) / APP_ID
    if not old.is_dir():
        return "nothing to move"
    if new.exists():
        return "kept both: the new settings folder already exists"
    shutil.move(str(old), str(new))
    return "moved"


def keep_data_where_it_is(settings_file: Path, old_default: Path, new_default: Path) -> str:
    """When the data was at the old default place (no folder chosen in Settings), write that place
    into the settings so the app keeps using it. Nothing is moved or copied."""
    if not Path(old_default).is_dir() or Path(new_default).exists():
        return "nothing to do"
    try:
        values = json.loads(Path(settings_file).read_text(encoding="utf-8")) if Path(settings_file).exists() else {}
    except (OSError, ValueError):
        values = {}
    if not isinstance(values, dict):
        values = {}
    if str(values.get("storage.data_root") or "").strip():
        return "a data folder is already chosen"
    values["storage.data_root"] = str(old_default)
    Path(settings_file).parent.mkdir(parents=True, exist_ok=True)
    Path(settings_file).write_text(json.dumps(values, indent=1), encoding="utf-8")
    return "kept at the old place"


def move_autostart(get, put, delete, command: str) -> str:
    """Start-with-Windows: remove the old entry and, if it was on, write the new one.
    get(name) -> value or None; put(name, value); delete(name)."""
    if get(OLD_ID) is None:
        return "nothing to move"
    delete(OLD_ID)
    put(APP_ID, command)
    return "moved"


def is_ours(arguments: str, target: str, root: str) -> bool:
    """Does a shortcut start this copy of the app? (Its arguments or target name this folder's launcher.)"""
    want = str(Path(root) / "launch.pyw").lower()
    return want in str(arguments or "").lower().replace('"', "") or want in str(target or "").lower()


SHORTCUT_PS = r"""
$ErrorActionPreference = 'SilentlyContinue'
$ws = New-Object -ComObject WScript.Shell
$want = (Join-Path $env:TTHK_ROOT 'launch.pyw').ToLower()
foreach ($dir in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) {
    $old = Join-Path $dir ($env:TTHK_OLD + '.lnk')
    if (-not (Test-Path $old)) { continue }
    $o = $ws.CreateShortcut($old)
    $mine = ($o.Arguments.ToLower().Replace('"','').Contains($want)) -or ($o.TargetPath.ToLower().Contains($want))
    if (-not $mine) { Write-Output "left alone (not this app): $old"; continue }
    $new = Join-Path $dir ($env:TTHK_NEW + '.lnk')
    $n = $ws.CreateShortcut($new)
    $n.TargetPath = $o.TargetPath; $n.Arguments = $o.Arguments; $n.WorkingDirectory = $o.WorkingDirectory
    $n.IconLocation = $o.IconLocation; $n.Description = $env:TTHK_SAYS; $n.Save()
    if (Test-Path $new) { Remove-Item $old -Force -Confirm:$false; Write-Output "renamed: $new" }
}
"""


def rename_shortcuts(root: Path) -> list[str]:
    """Desktop and Start menu: 'TikTok Watch' becomes 'TT HostKit', only where the shortcut starts this app."""
    try:
        import os
        env = dict(os.environ, TTHK_ROOT=str(root), TTHK_OLD=OLD_NAME, TTHK_NEW=APP_NAME, TTHK_SAYS="The live host's toolkit")
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", SHORTCUT_PS],
                           capture_output=True, text=True, timeout=40, creationflags=0x08000000, env=env, stdin=subprocess.DEVNULL)
        return [line.strip() for line in (r.stdout or "").splitlines() if line.strip()]
    except Exception as e:  # noqa: BLE001 - a shortcut is a convenience; the app must still start
        return [f"shortcuts not checked: {e}"]


def has_old_shortcut() -> bool:
    import os
    home = Path(os.environ.get("USERPROFILE", str(Path.home())))
    places = [home / "Desktop", home / "OneDrive" / "Desktop",
              Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs"]
    try:  # the Desktop can be somewhere else (a moved or synced folder): ask Windows where it is
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "/".join(["Software", "Microsoft", "Windows", "CurrentVersion", "Explorer", "User Shell Folders"]).replace("/", chr(92))) as k:
            places.append(Path(os.path.expandvars(winreg.QueryValueEx(k, "Desktop")[0])))
    except (ImportError, OSError):
        pass
    return any((p / f"{OLD_NAME}.lnk").exists() for p in places)


def run(appdata: Path, old_data: Path, new_data: Path, root: Path, command: str, env_override: bool = False) -> list[str]:
    """Everything, in order. Returns what was done, for the log. Safe to call on every start."""
    notes: list[str] = []
    if env_override:  # tests and demo runs use their own settings folder: leave the real one alone
        return notes
    try:
        res = move_settings(appdata)
        if res == "moved":
            notes.append(f"settings: {res}")
        elif res != "nothing to move":
            log.debug("settings: %s", res)
        res = keep_data_where_it_is(Path(appdata) / APP_ID / "settings.json", old_data, new_data)
        if res == "kept at the old place":
            notes.append(f"data: {res} ({old_data})")
    except OSError as e:
        notes.append(f"settings not moved: {e}")
    try:
        import winreg
        run_key = r"Software\Microsoft\Windows\CurrentVersion\Run"

        def get(name: str):
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, run_key) as k:
                    return winreg.QueryValueEx(k, name)[0]
            except FileNotFoundError:
                return None

        def put(name: str, value: str) -> None:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, run_key, 0, winreg.KEY_SET_VALUE) as k:
                winreg.SetValueEx(k, name, 0, winreg.REG_SZ, value)

        def delete(name: str) -> None:
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, run_key, 0, winreg.KEY_SET_VALUE) as k:
                    winreg.DeleteValue(k, name)
            except FileNotFoundError:
                pass
        res = move_autostart(get, put, delete, command)
        if res == "moved":
            notes.append("start with Windows: moved to the new name")
        try:  # the old notification identity; the new one is registered when notifications start
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, rf"Software\Classes\AppUserModelId\{OLD_AUMID}")
            notes.append("notifications: old identity removed")
        except FileNotFoundError:
            pass
        except OSError as e:
            notes.append(f"old notification identity not removed: {e}")
    except ImportError:
        pass
    done = Path(appdata) / APP_ID / "shortcuts_renamed"  # looked at once: a shortcut left alone is not asked about on every start
    if not done.exists() and has_old_shortcut():
        notes += [f"shortcut {x}" for x in rename_shortcuts(root)]
        try:
            done.parent.mkdir(parents=True, exist_ok=True)
            done.write_text("\n".join(notes), encoding="utf-8")
        except OSError:
            pass
    for n in notes:
        log.info("rename to %s: %s", APP_NAME, n)
    return notes


__all__ = ["AUMID", "OLD_AUMID", "OLD_ID", "OLD_NAME", "is_ours", "keep_data_where_it_is", "move_autostart", "move_settings", "run"]
