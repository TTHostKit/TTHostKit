"""Windowless launcher used by the Start Menu shortcut and the Run key.

It also undoes an update that cannot start. The updater leaves a marker (.update.json) naming a backup of the
version it replaced, and the app clears the marker once it is up. If the app fails before that, the code below
puts the backup back and starts the old version. It uses only Python's own library, because the app's own code
is the thing that may be broken.
"""
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
NEVER = {".venv", ".git", ".claude", "dist", "work-orders", ".update.json", ".update-failed.json"}


def undo_update(root: str, why: str = "") -> bool:
    """Put back the version an update replaced. True when it was put back."""
    marker = os.path.join(root, ".update.json")
    try:
        with open(marker, encoding="utf-8") as f:
            d = json.load(f)
        backup = d["backup"]
        if not os.path.isdir(backup):
            return False
        for name in d.get("names") or os.listdir(backup):
            if not isinstance(name, str) or name in NEVER or os.sep in name or "/" in name or name in (".", ".."):
                continue
            src, dst = os.path.join(backup, name), os.path.join(root, name)
            if os.path.isdir(src):
                shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(src, dst, dirs_exist_ok=True)
            elif os.path.isfile(src):
                shutil.copy2(src, dst)
        with open(os.path.join(root, ".update-failed.json"), "w", encoding="utf-8") as f:
            json.dump({"to": d.get("to"), "from": d.get("from"), "ts": time.time(), "why": why[:500]}, f)
        os.remove(marker)
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False


def run(argv: list) -> int:
    sys.path.insert(0, ROOT)
    try:
        from tthostkit.app import main
        return main(argv)
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001 - whatever stopped the new version from starting
        if os.path.exists(os.path.join(ROOT, ".update.json")) and undo_update(ROOT, f"{type(e).__name__}: {e}"):
            flags = 0x08000000 if os.name == "nt" else 0          # no console window
            subprocess.Popen([sys.executable, "-X", "utf8", os.path.abspath(__file__), *argv], cwd=ROOT, creationflags=flags)
            return 1
        raise


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
