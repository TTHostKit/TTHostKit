"""Optional TikTok sign-in: pure helpers (no Qt) for the cookie file the download tools can read.

The user signs in on TikTok's own page inside the Browse tab. The app never sees the
password; it only keeps TikTok's cookies, which Chromium already stores in the browser profile.
When "Use my sign-in for checks" is on, those cookies are also written in Netscape format so
yt-dlp and gallery-dl can use them."""
from __future__ import annotations

import os
import time
from pathlib import Path

SESSION_COOKIES = ("sessionid", "sessionid_ss", "sid_tt")


def is_tiktok_domain(domain: str) -> bool:
    d = (domain or "").lstrip(".").lower()
    return d == "tiktok.com" or d.endswith(".tiktok.com")


def signed_in(cookies: list[dict]) -> bool:
    """True when a non-empty, unexpired TikTok session cookie is present."""
    now = time.time()
    for c in cookies:
        if c.get("name") in SESSION_COOKIES and c.get("value") and is_tiktok_domain(c.get("domain", "")):
            exp = c.get("expires") or 0
            if not exp or exp > now:
                return True
    return False


def netscape_line(c: dict) -> str:
    domain = c.get("domain", "")
    prefix = "#HttpOnly_" if c.get("http_only") else ""
    return "\t".join([prefix + domain, "TRUE" if domain.startswith(".") else "FALSE", c.get("path") or "/",
                      "TRUE" if c.get("secure") else "FALSE", str(int(c.get("expires") or 0)),
                      c.get("name", ""), c.get("value", "")])


def write_cookie_file(cookies: list[dict], dest: Path) -> int:
    """Write TikTok cookies for yt-dlp / gallery-dl. Returns how many were written."""
    rows = [netscape_line(c) for c in cookies if is_tiktok_domain(c.get("domain", "")) and c.get("name")]
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    tmp.write_text("# Netscape HTTP Cookie File\n# Written by TikTok Watch. Treat like a password.\n"
                   + "\n".join(rows) + "\n", encoding="utf-8")
    os.replace(tmp, dest)
    return len(rows)


def read_cookie_file(path: Path) -> dict[str, str]:
    """name -> value for tiktok.com, for the profile requests."""
    out: dict[str, str] = {}
    try:
        for ln in path.read_text(encoding="utf-8").splitlines():
            if ln.startswith("#HttpOnly_"):
                ln = ln[len("#HttpOnly_"):]
            elif ln.startswith("#") or not ln.strip():
                continue
            parts = ln.split("\t")
            if len(parts) >= 7 and is_tiktok_domain(parts[0]):
                out[parts[5]] = parts[6]
    except OSError:
        pass
    return out


def cookie_file(cache_dir: Path) -> Path:
    return cache_dir / "web" / "tiktok_cookies.txt"
