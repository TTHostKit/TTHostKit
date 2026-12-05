"""How many times TT HostKit's installers have been downloaded, over every release, as GitHub counts them.

    python scripts/download_count.py            print the number
    python scripts/download_count.py site       print it and write it into every page of site/

Counted: the Windows installer (TTHostKit-Setup.exe) and the Mac downloads (.dmg, .tar.gz) of every release ever
published. Not counted: the .zip the app downloads when it updates itself, checksum files and install scripts,
so one person updating is not counted again. GitHub keeps one plain number per file: there is no country,
no visitor and no source in it.

The website's publish workflow (tthostkit/tthostkit.github.io) runs the second form before each daily publish,
so the number on the pages stays current without building the site again. Standard library only, so the
workflow needs nothing installed. GITHUB_TOKEN is used when set (a higher rate limit); the API is public.
If GitHub cannot be reached, the pages keep the number they have and the command says so."""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

API = "https://api.github.com/repos/tthostkit/tthostkit/releases?per_page=100&page={page}"
SPAN = re.compile(r'(<span class="dl-count">)[^<]*(</span>)')


def counted(name: str) -> bool:
    """Is this release file an installer someone downloads to install the app?"""
    n = name.lower()
    return n == "tthostkit-setup.exe" or n.endswith(".dmg") or n.endswith(".tar.gz")


def total(releases: list[dict]) -> int:
    return sum(int(a.get("download_count") or 0) for r in releases for a in r.get("assets") or [] if counted(a.get("name") or ""))


def fetch() -> list[dict]:
    """Every release, page by page."""
    out, page = [], 1
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "tthostkit-site-build"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    while True:
        req = urllib.request.Request(API.format(page=page), headers=headers)
        with urllib.request.urlopen(req, timeout=30) as r:
            got = json.load(r)
        out += got
        if len(got) < 100:
            return out
        page += 1


def downloads() -> int | None:
    """The number, or None when GitHub could not be asked."""
    try:
        return total(fetch())
    except Exception as e:  # noqa: BLE001 - no number is better than a wrong one
        print(f"download count: GitHub could not be read ({e}); the pages keep the number they have", file=sys.stderr)
        return None


def shown(n: int) -> str:
    return f"{n:,}"


def fill(site: Path, n: int) -> int:
    """Write the number into every page that has the count; returns how many pages changed."""
    changed = 0
    for p in site.rglob("*.html"):
        text = p.read_text(encoding="utf-8")
        new = SPAN.sub(lambda m: m.group(1) + shown(n) + m.group(2), text)
        if new != text:
            p.write_text(new, encoding="utf-8")
            changed += 1
    return changed


def main(argv: list[str]) -> int:
    n = downloads()
    if n is None:
        return 0
    print(n)
    if argv:
        print(f"written into {fill(Path(argv[0]), n)} page(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
