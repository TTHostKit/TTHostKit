"""TikTok access without login: profile page parsing (curl_cffi browser
impersonation), post listing/download (yt-dlp, gallery-dl fallback) and live
checks (TikTokLive)."""
from __future__ import annotations

import asyncio
import json
import logging
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import paths

log = logging.getLogger("tiktokwatch.tiktok")

UA_SCRIPT_RE = re.compile(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', re.S)
CREATE_NO_WINDOW = 0x08000000


class TikTokError(Exception):
    pass


class NotFound(TikTokError):
    pass


class Blocked(TikTokError):
    """Network unreachable / blocked (e.g. VPN off in a blocked country)."""


@dataclass
class Profile:
    handle: str
    user_id: str = ""
    sec_uid: str = ""
    nickname: str = ""
    signature: str = ""
    avatar_url: str = ""
    verified: bool = False
    private: bool = False
    room_id: str = ""
    followers: int | None = None
    following: int | None = None
    hearts: int | None = None
    videos: int | None = None
    raw: dict = field(default_factory=dict, repr=False)

    @property
    def avatar_key(self) -> str:
        return avatar_key(self.avatar_url)


def avatar_key(url: str) -> str:
    """Stable identity of an avatar image: the object path without the
    signed query string or the resize suffix (~tplv-...)."""
    if not url:
        return ""
    u = url.split("?", 1)[0]
    u = u.split("~", 1)[0]
    m = re.search(r"/([^/]+/[^/]+)$", u)
    return m.group(1) if m else u


def parse_profile_html(html: str, handle: str) -> Profile:
    m = UA_SCRIPT_RE.search(html)
    if not m:
        raise TikTokError("profile page had no rehydration data (layout changed or bot check)")
    data = json.loads(m.group(1))
    detail = data.get("__DEFAULT_SCOPE__", {}).get("webapp.user-detail", {})
    status = detail.get("statusCode", 0)
    ui = detail.get("userInfo") or {}
    u = ui.get("user") or {}
    if status in (10202, 10221, 10222) or not u:
        raise NotFound(f"@{handle} not found (status {status})")
    st = ui.get("statsV2") or ui.get("stats") or {}

    def num(k: str) -> int | None:
        v = st.get(k)
        try:
            return int(v) if v is not None else None
        except (TypeError, ValueError):
            return None

    return Profile(
        handle=u.get("uniqueId") or handle,
        user_id=str(u.get("id") or ""),
        sec_uid=u.get("secUid") or "",
        nickname=u.get("nickname") or "",
        signature=u.get("signature") or "",
        avatar_url=u.get("avatarLarger") or u.get("avatarMedium") or u.get("avatarThumb") or "",
        verified=bool(u.get("verified")),
        private=bool(u.get("privateAccount")),
        room_id=str(u.get("roomId") or ""),
        followers=num("followerCount"), following=num("followingCount"),
        hearts=num("heartCount") if st.get("heartCount") is not None else num("heart"),
        videos=num("videoCount"), raw=ui,
    )


class TikTokClient:
    def __init__(self, proxy: str = "", impersonate: str = "chrome", timeout: int = 30):
        self.proxy = proxy
        self.impersonate = impersonate
        self.timeout = timeout

    def _kw(self) -> dict:
        kw: dict[str, Any] = {"impersonate": self.impersonate, "timeout": self.timeout}
        if self.proxy:
            kw["proxy"] = self.proxy
        return kw

    async def fetch_profile(self, handle: str) -> Profile:
        from curl_cffi.requests import AsyncSession
        from curl_cffi.requests.exceptions import RequestException
        try:
            async with AsyncSession() as s:
                r = await s.get(f"https://www.tiktok.com/@{handle}", **self._kw())
        except RequestException as e:
            raise Blocked(f"network error: {e}") from e
        if r.status_code == 404:
            raise NotFound(f"@{handle} not found")
        if r.status_code != 200:
            raise TikTokError(f"HTTP {r.status_code}")
        return parse_profile_html(r.text, handle)

    async def download_file(self, url: str, dest: Path) -> Path:
        from curl_cffi.requests import AsyncSession
        async with AsyncSession() as s:
            r = await s.get(url, **self._kw())
        if r.status_code != 200:
            raise TikTokError(f"HTTP {r.status_code} for {url[:60]}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".part")
        tmp.write_bytes(r.content)
        tmp.replace(dest)
        return dest

    async def connectivity_ok(self) -> bool:
        from curl_cffi.requests import AsyncSession
        try:
            async with AsyncSession() as s:
                r = await s.get("https://www.tiktok.com/robots.txt", **{**self._kw(), "timeout": 15})
            return r.status_code < 500
        except Exception:
            return False

    async def is_live(self, handle: str) -> bool:
        from TikTokLive import TikTokLiveClient
        client = TikTokLiveClient(unique_id=handle, **live_proxy_kwargs(self.proxy))
        try:
            return bool(await client.is_live())
        except Exception as e:
            # Accounts that have never gone live (or cannot) raise UserNotFoundError: that simply means "not live".
            if type(e).__name__ in ("UserNotFoundError", "UserOfflineError"):
                return False
            raise
        finally:
            try:
                await client.web.close()
            except Exception:
                pass

    # -- posts ---------------------------------------------------------------
    async def list_posts(self, handle: str, limit: int) -> list[dict]:
        args = [str(paths.venv_script("yt-dlp")), "--flat-playlist", "-J", "--no-warnings",
                "--playlist-end", str(limit), f"https://www.tiktok.com/@{handle}"]
        if self.proxy:
            args[1:1] = ["--proxy", self.proxy]
        code, out, err = await run_proc(args, timeout=self.timeout * 4)
        if code != 0:
            raise TikTokError(f"yt-dlp list failed: {last_line(err)}")
        data = json.loads(out or "{}")
        return [normalize_entry(e, handle) for e in data.get("entries") or [] if e and e.get("id")]

    async def download_post(self, url: str, folder: Path, fmt: str, timeout: int, gallery_fallback: bool) -> dict:
        folder.mkdir(parents=True, exist_ok=True)
        tmpl = str(folder / "%(upload_date>%Y-%m-%d|0000-00-00)s_%(id)s.%(ext)s")
        args = [str(paths.venv_script("yt-dlp")), "--no-warnings", "--no-progress", "-f", fmt,
                "--write-info-json", "--write-thumbnail", "--convert-thumbnails", "jpg",
                "--ffmpeg-location", str(Path(paths.find_ffmpeg()).parent),
                "-o", tmpl, "--print", "after_move:filepath", url]
        if self.proxy:
            args[1:1] = ["--proxy", self.proxy]
        code, out, err = await run_proc(args, timeout=timeout)
        if code == 0 and out.strip():
            fp = Path(out.strip().splitlines()[-1])
            return {"file": str(fp), "thumb": _sibling(fp, ".jpg"), "info": _sibling(fp, ".info.json")}
        if gallery_fallback:
            gargs = [str(paths.venv_script("gallery-dl")), "-D", str(folder), "--write-metadata", url]
            if self.proxy:
                gargs[1:1] = ["--proxy", self.proxy]
            gcode, gout, gerr = await run_proc(gargs, timeout=timeout)
            files = [l.strip().lstrip("# ").strip() for l in gout.splitlines() if l.strip()]
            files = [f for f in files if Path(f).exists() and not f.endswith(".json")]
            if gcode == 0 and files:
                imgs = [f for f in files if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]
                return {"file": files[0], "thumb": imgs[0] if imgs else "", "info": "", "all": files}
            raise TikTokError(f"download failed: {last_line(err)} / gallery-dl: {last_line(gerr)}")
        raise TikTokError(f"download failed: {last_line(err)}")


def _sibling(fp: Path, suffix: str) -> str:
    c = fp.with_suffix(suffix)
    return str(c) if c.exists() else ""


def normalize_entry(e: dict, handle: str) -> dict:
    url = e.get("url") or e.get("webpage_url") or f"https://www.tiktok.com/@{handle}/video/{e['id']}"
    kind = "photo" if "/photo/" in url else "video"
    ts = e.get("timestamp")
    if not ts:
        ts = tiktok_id_ts(e["id"])
    thumbs = [t.get("url") for t in (e.get("thumbnails") or []) if t.get("url")]
    return {"id": str(e["id"]), "url": url, "title": e.get("title") or e.get("description") or "",
            "thumb_url": thumbs[-1] if thumbs else "",
            "created_ts": ts, "duration": e.get("duration"), "views": e.get("view_count"),
            "likes": e.get("like_count"), "kind": kind}


def tiktok_id_ts(post_id: str) -> float | None:
    """TikTok IDs carry the creation time in their top 32 bits."""
    try:
        return float(int(post_id) >> 32)
    except (TypeError, ValueError):
        return None


def live_proxy_kwargs(proxy: str) -> dict:
    if not proxy:
        return {}
    try:
        import httpx
        return {"web_proxy": httpx.Proxy(proxy)}
    except Exception:
        return {}


def last_line(s: str) -> str:
    lines = [l for l in (s or "").strip().splitlines() if l.strip()]
    return lines[-1][:300] if lines else "no output"


async def run_proc(args: list[str], timeout: float = 120, cwd: str | None = None) -> tuple[int, str, str]:
    """Run a console tool without flashing a window. Returns (code, stdout, stderr)."""
    log.debug("run %s", " ".join(args[:6]))
    env = None
    import os
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    proc = await asyncio.create_subprocess_exec(
        *args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, cwd=cwd, env=env,
        creationflags=CREATE_NO_WINDOW)
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        return -1, "", f"timed out after {timeout:.0f}s"
    return proc.returncode, out.decode("utf-8", "replace"), err.decode("utf-8", "replace")
