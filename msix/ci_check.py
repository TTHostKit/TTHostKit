"""CI's check of the installed Store package, run INSIDE it by the workflow (Invoke-CommandInDesktopPackage), because
Windows lets no outside process start the programs in a package's folder.

    python.exe -s -X utf8 ci_check.py <package folder> <result folder>

It checks that the installed app imports and knows it is the Store copy, then has it draw every page from demo data.
The outcome goes to <result folder>/result.json, which the workflow waits for. This file is not in the package.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import traceback
from pathlib import Path

pkg, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
log: list[str] = []


def done(ok: bool, **more) -> None:
    tmp = out / "result.tmp"
    tmp.write_text(json.dumps({"ok": ok, "log": log, **more}), encoding="utf-8")
    tmp.replace(out / "result.json")  # appears whole, so the workflow never reads half of it


try:
    sys.path.insert(0, str(pkg))
    import gallery_dl  # noqa: F401
    import PySide6  # noqa: F401
    import TikTokLive  # noqa: F401
    import yt_dlp  # noqa: F401

    import tthostkit
    import tthostkit.app  # noqa: F401
    import tthostkit.engine  # noqa: F401
    from tthostkit import plat
    where = Path(tthostkit.__file__).resolve().parent
    log.append(f"installed {tthostkit.__version__} from {where}; packaged: {plat.PACKAGED}")
    if where.parent != pkg.resolve():
        done(False, why=f"tthostkit was imported from {where}, not from the package")
    elif not plat.PACKAGED:
        done(False, why="inside the package the app does not know it is the Store copy")
    else:
        py = sys.executable
        demo, pages = out / "demo", out / "pages"
        env = dict(os.environ, TTHOSTKIT_DEMO="1", PYTHONFAULTHANDLER="1")
        seed = subprocess.run([py, "-s", "-X", "utf8", str(pkg / "scripts" / "demo_seed.py"), str(demo)],
                              cwd=pkg, env=env, capture_output=True, text=True, timeout=600)
        log.append(f"demo data: exit {seed.returncode}")
        env["TTHOSTKIT_SETTINGS_DIR"] = str(demo / "settings")
        app = subprocess.run([py, "-s", "-X", "utf8", str(pkg / "launch.pyw"), "--no-engine", "--screenshots", str(pages)],
                             cwd=pkg, env=env, capture_output=True, text=True, timeout=900)
        n = len(list(pages.glob("*.png")))
        log.append(f"the app ended with code {app.returncode}; pages drawn: {n}")
        ok = seed.returncode == 0 and app.returncode == 0 and n >= 15
        done(ok, why="" if ok else "the demo data or the pages failed",
             output=(seed.stderr[-2000:] + app.stdout[-2000:] + app.stderr[-4000:]))
except BaseException:  # noqa: BLE001 - whatever happens, the workflow must get an answer
    done(False, why=traceback.format_exc())
