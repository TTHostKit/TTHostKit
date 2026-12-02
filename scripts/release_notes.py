"""Print the release notes for one version: its section of CHANGELOG.md, then how to install.

    python scripts/release_notes.py 2.1.0
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAC_LINE = "curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh"


def section(version: str, changelog: str) -> str:
    """The lines under '## <version> ...' up to the next '## ' heading."""
    out, on = [], False
    for line in changelog.splitlines():
        if line.startswith("## "):
            if on:
                break
            on = bool(re.match(rf"## {re.escape(version)}(\s|$)", line))
            continue
        if on:
            out.append(line)
    return "\n".join(out).strip()


def notes(version: str, changelog: str) -> str:
    body = section(version, changelog)
    if not body:
        raise SystemExit(f"CHANGELOG.md has no section for {version}")
    return "\n".join([
        f"## TT HostKit {version}", "", body, "",
        "**Windows:** download `TTHostKit-Setup.exe`, or update from inside the app (About). Checksums are in `SHA256SUMS.txt`, and that list is signed with the project's key (`SHA256SUMS.txt.sig`); the app checks the signature before it installs an update.",
        "**Mac (beta, untested on a real Mac):** install from Terminal:", f"`{MAC_LINE}`",
        "The `.dmg` is not signed, so a Mac blocks it when it is downloaded in a browser. Checksums are in `SHA256SUMS-mac-x86_64.txt`.",
        "", "The installer is not signed with a Windows certificate, so Windows shows its blue warning: click More info, then Run anyway. See the code signing policy in the repository.", ""])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")
    print(notes(sys.argv[1].lstrip("v"), (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")))
