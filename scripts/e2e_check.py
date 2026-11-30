"""End-to-end check against a real public account (pass any public @handle).
Exercises: profile parse, post listing + download, live check, live room
connection, ffmpeg recording, ntfy publish and a Windows toast.

    .venv\\Scripts\\python -X utf8 scripts\\e2e_check.py <handle>
"""
from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tiktokwatch import paths  # noqa: E402
from tiktokwatch.live import LiveSession  # noqa: E402
from tiktokwatch.notifier import Notifier  # noqa: E402
from tiktokwatch.recorder import Recorder  # noqa: E402
from tiktokwatch.settings import Settings  # noqa: E402
from tiktokwatch.tiktok import TikTokClient  # noqa: E402


async def main(handle: str) -> dict:
    s = Settings()
    dp = s.data_paths().ensure()
    c = TikTokClient(s.get("network.proxy"))
    out: dict = {"handle": handle}
    t = time.time()
    out["online"] = await c.connectivity_ok()
    p = await c.fetch_profile(handle)
    out["profile"] = {"user_id": p.user_id, "followers": p.followers, "videos": p.videos, "avatar_key": p.avatar_key,
                      "secs": round(time.time() - t, 1)}
    posts = await c.list_posts(handle, 10)
    out["posts_listed"] = len(posts)
    if posts:
        t = time.time()
        res = await c.download_post(posts[0]["url"], dp.downloads / handle, s.get("posts.format"), 600, True)
        f = Path(res["file"])
        out["download"] = {"file": str(f), "bytes": f.stat().st_size if f.exists() else 0,
                           "thumb": bool(res.get("thumb")), "info": bool(res.get("info")), "secs": round(time.time() - t, 1)}
    out["is_live"] = await c.is_live(handle)
    if out["is_live"]:
        counts: dict = {}
        def emit(kind, payload):
            counts[kind] = counts.get(kind, 0) + 1
        sess = LiveSession(handle, 0, emit, chatlog=dp.chatlogs / "_e2e" / "e2e.jsonl")
        sess.start()
        for _ in range(40):
            if sess.stream_url:
                break
            await asyncio.sleep(0.5)
        rec = None
        if sess.stream_url:
            rec = Recorder(s.get("live.ffmpeg_path"), sess.stream_url, dp.recordings / "_e2e", handle, "mp4")
            await rec.start()
        await asyncio.sleep(25)
        final = await rec.stop() if rec else None
        await sess.stop()
        out["live"] = {"events": counts, "stats": {k: v for k, v in sess.stats.as_dict().items()
                                                   if k not in ("top_viewers", "top_gifters")},
                       "guests": len(sess.guests), "stream": bool(sess.stream_url),
                       "recording": str(final) if final else None,
                       "recording_bytes": final.stat().st_size if final and final.exists() else 0}
    n = Notifier(s, paths.APP_PNG, lambda a: None)
    try:
        out["ntfy_status"] = n.ntfy("TikTok Watch end-to-end test", f"@{handle}: followers {p.followers}", "", 2, "",
                                    "new_post")
    except Exception as e:
        out["ntfy_status"] = f"error: {e}"
    try:
        n.toast("TikTok Watch test", f"End-to-end check for @{handle} finished", buttons=[("Open", "show")])
        out["toast"] = "shown"
    except Exception as e:
        out["toast"] = f"error: {e}"
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: e2e_check.py <public @handle that goes live often>")
    h = sys.argv[1].lstrip("@")
    print(json.dumps(asyncio.run(main(h)), indent=1, ensure_ascii=False))
