"""TikTok access without login: profile page parsing (curl_cffi browser
impersonation), post listing/download (yt-dlp, gallery-dl fallback) and live
checks (TikTokLive)."""
from __future__ import annotations

import asyncio
import importlib
import json
import logging
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import paths, plat
from .i18n import tr

log = logging.getLogger("tthostkit.tiktok")

UA_SCRIPT_RE = re.compile(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', re.S)
CREATE_NO_WINDOW = plat.NO_WINDOW
_live_library_loaded = False  # TikTokLive has been imported (see TikTokClient.is_live)


class TikTokError(Exception):
    pass


class Hidden(TikTokError):
    """The account owner has made this list private."""


class Throttled(TikTokError):
    """TikTok answered with nothing: it is limiting how fast lists may be read from this connection."""


class Limited(TikTokError):
    """TikTok served a page without its data: it is checking for robots or limiting this connection.
    The right response is to ask less often, not to try again at once."""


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
        raise Limited("TikTok sent the profile page without its data (it is limiting checks from this connection)")
    data = json.loads(m.group(1))
    detail = data.get("__DEFAULT_SCOPE__", {}).get("webapp.user-detail", {})
    status = detail.get("statusCode", 0)
    ui = detail.get("userInfo") or {}
    u = ui.get("user") or {}
    if status in (10202, 10221, 10222) or not u:
        if status == 10222:
            raise NotFound(tr("@{handle} is private now, so TikTok shows nothing about it", handle=handle))
        raise NotFound(tr("@{handle} not found (status {status})", handle=handle, status=status))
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
    def __init__(self, proxy: str = "", impersonate: str = "chrome", timeout: int = 30,
                 cookies_file: str = ""):
        self.proxy = proxy
        self.impersonate = impersonate
        self.timeout = timeout
        # set only when the user signed in AND switched on "Use my sign-in for checks"
        self.cookies_file = cookies_file if cookies_file and Path(cookies_file).exists() else ""

    def _kw(self, signed: bool = False) -> dict:
        """Request options. `signed=True` adds the sign-in cookies and is used ONLY for
        requests to www.tiktok.com, never for image servers or other hosts."""
        kw: dict[str, Any] = {"impersonate": self.impersonate, "timeout": self.timeout}
        if self.proxy:
            kw["proxy"] = self.proxy
        if signed and self.cookies_file:
            from .session import read_cookie_file
            ck = read_cookie_file(Path(self.cookies_file))
            if ck:
                kw["cookies"] = ck
        return kw

    def _tool_args(self) -> list[str]:
        """Options shared by yt-dlp and gallery-dl: proxy and, if opted in, the sign-in cookies."""
        out: list[str] = []
        if self.proxy:
            out += ["--proxy", self.proxy]
        if self.cookies_file:
            out += ["--cookies", self.cookies_file]
        return out

    async def fetch_profile(self, handle: str) -> Profile:
        from curl_cffi.requests import AsyncSession
        from curl_cffi.requests.exceptions import RequestException
        try:
            async with AsyncSession() as s:
                r = await s.get(f"https://www.tiktok.com/@{handle}", **self._kw(signed=True))
        except RequestException as e:
            raise Blocked(f"network error: {e}") from e
        if r.status_code == 404:
            raise NotFound(tr("@{handle} not found", handle=handle))
        if r.status_code != 200:
            raise TikTokError(f"HTTP {r.status_code}")
        return parse_profile_html(r.text, handle)

    async def list_relations(self, handle: str, sec_uid: str, kind: str, cap: int, page_delay: float = 1.5,
                             gate=None, on_page=None) -> tuple[list[dict], bool]:
        """Followers or following of an account, newest first, up to `cap`. Returns (users, complete);
        complete is False when the cap stopped the read. `gate` is an asyncio.Semaphore held per page."""
        import asyncio
        import random
        from curl_cffi.requests import AsyncSession
        from curl_cffi.requests.exceptions import RequestException
        params = {"aid": "1988", "app_language": "en", "app_name": "tiktok_web", "browser_language": "en-US",
                  "browser_name": "Mozilla", "browser_online": "true", "browser_platform": "Win32",
                  "browser_version": "5.0 (Windows)", "channel": "tiktok_web", "cookie_enabled": "true",
                  "device_id": str(random.randint(7_250_000_000_000_000_000, 7_325_099_899_999_994_577)),
                  "device_platform": "web_pc", "focus_state": "true", "from_page": "user", "history_len": "2",
                  "is_fullscreen": "false", "is_page_visible": "true", "language": "en", "os": "windows",
                  "region": "US", "screen_height": "1080", "screen_width": "1920", "tz_name": "UTC",
                  "webcast_language": "en", "count": "30", "scene": RELATION_SCENE[kind], "secUid": sec_uid,
                  "minCursor": "0", "maxCursor": "0"}
        users: list[dict] = []
        seen: set[str] = set()
        try:
            async with AsyncSession() as s:
                await s.get(f"https://www.tiktok.com/@{handle}", **self._kw(signed=True))  # cookies the API expects
                while True:
                    if gate is not None:
                        await gate.acquire()
                    try:
                        r = await s.get("https://www.tiktok.com/api/user/list/", params=params,
                                        headers={"referer": f"https://www.tiktok.com/@{handle}"}, **self._kw())
                    finally:
                        if gate is not None:
                            gate.release()
                    if r.status_code != 200:
                        raise TikTokError(f"{kind} list: HTTP {r.status_code}")
                    try:
                        data = json.loads(r.text or "")
                    except ValueError:
                        raise Throttled(f"{kind} list: TikTok returned no data (it is limiting list reads for now)")
                    page, more, cursors = parse_relations_page(data)
                    if not page and not users and (data.get("statusCode") or data.get("status_code")) == 10222:
                        raise Hidden(f"@{handle} keeps their {kind} list private")
                    if not page and not users and (data.get("statusCode") or data.get("status_code")):
                        raise TikTokError(f"{kind} list refused (status {data.get('statusCode') or data.get('status_code')}): "
                                          f"{data.get('statusMsg') or data.get('status_msg') or 'no reason given'}")
                    fresh = [u for u in page if u["id"] not in seen]
                    if on_page and fresh:
                        on_page(fresh[: max(0, cap - len(users))])
                    for u in fresh:
                        seen.add(u["id"])
                        users.append(u)
                        if len(users) >= cap:
                            return users, False
                    if not more or not fresh:
                        return users, True
                    params.update(cursors)
                    await asyncio.sleep(page_delay)
        except RequestException as e:
            raise Blocked(f"network error: {e}") from e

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
        global _live_library_loaded
        if not _live_library_loaded:  # its first load takes seconds: on a helper thread, not on this account's loop
            await asyncio.get_running_loop().run_in_executor(None, importlib.import_module, "TikTokLive")
            _live_library_loaded = True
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
        args = [*plat.tool("yt-dlp"), "--flat-playlist", "-J", "--no-warnings",
                "--playlist-end", str(limit), f"https://www.tiktok.com/@{handle}"]
        args[plat.TOOL_ARGS_AT:plat.TOOL_ARGS_AT] = self._tool_args()
        code, out, err = await run_proc(args, timeout=self.timeout * 4)
        if code != 0:
            raise TikTokError(f"yt-dlp list failed: {last_line(err)}")
        data = json.loads(out or "{}")
        return [normalize_entry(e, handle) for e in data.get("entries") or [] if e and e.get("id")]

    async def list_stories(self, handle: str) -> list[dict]:
        """Current stories (they expire after 24 hours). Public, no login; listed with gallery-dl."""
        args = [*plat.tool("gallery-dl"), "-j", "--no-download", f"https://www.tiktok.com/@{handle}/stories"]
        args[plat.TOOL_ARGS_AT:plat.TOOL_ARGS_AT] = self._tool_args()
        code, out, err = await run_proc(args, timeout=self.timeout * 4)
        # A lookup that failed or ran out of time leaves nothing on the output. Read as "[]" that looked exactly
        # like "no stories", and stories were missed with nothing said (5 Dec 2026: TikTok answered with a
        # JavaScript challenge gallery-dl could not solve). Nothing found and a failed run is an error now.
        if code != 0 and not out.strip():
            raise TikTokError(f"story list failed: {last_line(err) if err.strip() else f'gallery-dl stopped with code {code}'}")
        try:
            data = json.loads(out or "[]")
        except ValueError:
            raise TikTokError(f"story list failed: {last_line(err)}")
        if not isinstance(data, list):
            raise TikTokError(f"story list failed: {last_line(err)}")
        return parse_stories(data, handle)

    async def download_post(self, url: str, folder: Path, fmt: str, timeout: int, gallery_fallback: bool) -> dict:
        folder.mkdir(parents=True, exist_ok=True)
        tmpl = str(folder / "%(upload_date>%Y-%m-%d|0000-00-00)s_%(id)s.%(ext)s")
        args = [*plat.tool("yt-dlp"), "--no-warnings", "--no-progress", "-f", fmt,
                "--write-info-json", "--write-thumbnail", "--convert-thumbnails", "jpg",
                "--ffmpeg-location", str(Path(paths.find_ffmpeg()).parent),
                "-o", tmpl, "--print", "after_move:filepath", url]
        args[plat.TOOL_ARGS_AT:plat.TOOL_ARGS_AT] = self._tool_args()
        code, out, err = await run_proc(args, timeout=timeout)
        if code == 0 and out.strip():
            fp = Path(out.strip().splitlines()[-1])
            return {"file": str(fp), "thumb": _sibling(fp, ".jpg"), "info": _sibling(fp, ".info.json")}
        if gallery_fallback:
            gargs = [*plat.tool("gallery-dl"), "-D", str(folder), "--write-metadata", url]
            gargs[plat.TOOL_ARGS_AT:plat.TOOL_ARGS_AT] = self._tool_args()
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
            "likes": e.get("like_count"), "comments": e.get("comment_count"), "shares": e.get("repost_count"), "kind": kind}


RELATION_SCENE = {"following": "21", "followers": "67"}


def parse_relations_page(data: dict) -> tuple[list[dict], bool, dict]:
    """One page of api/user/list -> (users, has more, cursor parameters for the next page)."""
    out = []
    for row in data.get("userList") or []:
        u = (row or {}).get("user") or {}
        uid = str(u.get("id") or "")
        if not uid:
            continue
        st = row.get("stats") or {}
        out.append({"id": uid, "handle": u.get("uniqueId") or "", "nickname": u.get("nickname") or "",
                    "avatar": u.get("avatarThumb") or "", "followers": st.get("followerCount"),
                    "verified": bool(u.get("verified"))})
    cursors = {"minCursor": str(data.get("minCursor") or 0), "maxCursor": str(data.get("maxCursor") or 0)}
    return out, bool(data.get("hasMore")), cursors


def parse_stories(data: list, handle: str) -> list[dict]:
    """gallery-dl -j output -> story dicts shaped like posts. Entries are [2, meta] per story and [3, url, meta] per file."""
    out: dict[str, dict] = {}
    for e in data:
        if not isinstance(e, list) or len(e) < 2 or not isinstance(e[-1], dict):
            continue
        m = e[-1]
        sid = str(m.get("id") or "")
        if not sid:
            continue
        video = m.get("video") or {}
        stats = m.get("stats") or {}
        try:
            ts = float(m.get("createTime") or 0) or tiktok_id_ts(sid)
        except (TypeError, ValueError):
            ts = tiktok_id_ts(sid)
        s = out.setdefault(sid, {"id": sid, "kind": "story", "media": "video", "created_ts": ts,
                                 "title": (m.get("desc") or "").strip() or "Story",   # stored, and compared in engine_posts: stays English
                                 "duration": video.get("duration") or None, "views": stats.get("playCount"),
                                 "likes": stats.get("diggCount"), "comments": stats.get("commentCount"),
                                 "shares": stats.get("shareCount"), "thumb_url": video.get("cover") or "",
                                 "url": f"https://www.tiktok.com/@{handle}/video/{sid}"})
        if e[0] == 3 and m.get("type") == "image":
            s["media"] = "photo"
            s["url"] = f"https://www.tiktok.com/@{handle}/photo/{sid}"
    return sorted(out.values(), key=lambda s: s["created_ts"] or 0)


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
    except asyncio.CancelledError:  # the caller was stopped (the app is closing): do not leave the tool running
        try:
            proc.kill()
        except (ProcessLookupError, OSError):
            pass
        raise
    return proc.returncode, out.decode("utf-8", "replace"), err.decode("utf-8", "replace")
