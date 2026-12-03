"""Print what macOS wrote down about the app's last crash: the functions the crashed thread was in.
Used by .github/workflows/build-mac.yml after a run of the app that did not end cleanly; Python's own
trace stops at the Python line (theme.py, say), and this shows where inside Qt it went wrong.

    python3 mac/crash_report.py [seconds to wait for the report, default 30]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

FOLDERS = [Path.home() / "Library/Logs/DiagnosticReports", Path("/Library/Logs/DiagnosticReports")]
NAMES = ("python", "tthostkit", "tt hostkit")


def newest(since: float) -> Path | None:
    found = [p for d in FOLDERS if d.is_dir() for p in d.iterdir()
             if p.suffix in (".ips", ".crash") and p.name.lower().startswith(NAMES) and p.stat().st_mtime >= since]
    return max(found, key=lambda p: p.stat().st_mtime) if found else None


def frames(report: dict, limit: int = 60) -> list[str]:
    images = report.get("usedImages") or []
    out: list[str] = []
    for th in report.get("threads") or []:
        if not th.get("triggered"):
            continue
        for i, f in enumerate((th.get("frames") or [])[:limit]):
            img = images[f["imageIndex"]] if isinstance(f.get("imageIndex"), int) and f["imageIndex"] < len(images) else {}
            name = f.get("symbol") or hex(int(f.get("imageOffset") or 0))
            out.append(f"{i:3d}  {img.get('name', '?'):34s} {name} + {f.get('symbolLocation', 0)}")
    return out


def main() -> int:
    wait = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0
    since, end = time.time() - 900, time.time() + wait
    path = newest(since)
    while path is None and time.time() < end:      # macOS writes the report a few seconds after the crash
        time.sleep(2)
        path = newest(since)
    if path is None:
        print("no crash report was written")
        return 0
    print("crash report:", path.name)
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".crash":
        print(text[:12000])
        return 0
    head, _, body = text.partition("\n")            # an .ips file is two JSON texts: one line, then the report
    try:
        report = json.loads(body)
    except ValueError:
        print(text[:12000])
        return 0
    exc = report.get("exception") or {}
    print("exception:", exc.get("type"), exc.get("signal"), exc.get("subtype", ""))
    for line in frames(report):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
