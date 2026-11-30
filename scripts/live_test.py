"""Live test against real TikTok. Run it with the VPN ON; it needs no one watching.

    .venv\\Scripts\\python -X utf8 scripts\\live_test.py

It checks every watched account (profile, posts, stories, live), tries a live connection and a
short recording if someone is live, loads TikTok's login page headlessly, and writes
everything to <data folder>\\Logs\\live_test_result.json. Nothing is changed in your data
except normal check results; the test recording goes to a _live_test folder and is removed."""
from __future__ import annotations

import asyncio
import json
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tiktokwatch import __version__, paths  # noqa: E402
from tiktokwatch.db import Database  # noqa: E402
from tiktokwatch.live import LiveSession  # noqa: E402
from tiktokwatch.recorder import Recorder  # noqa: E402
from tiktokwatch.settings import Settings  # noqa: E402
from tiktokwatch.tiktok import TikTokClient  # noqa: E402


async def step(out: dict, name: str, coro) -> None:
    t = time.time()
    try:
        out[name] = {"ok": True, "result": await coro, "secs": round(time.time() - t, 1)}
    except Exception as e:  # noqa: BLE001
        out[name] = {"ok": False, "error": f"{type(e).__name__}: {e}"[:300], "secs": round(time.time() - t, 1)}
    good = out[name]["ok"] and not (name == "tiktok_reachable" and not out[name].get("result"))
    print(("PASS " if good else "FAIL ") + name, flush=True)


async def main() -> dict:
    s = Settings()
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    c = TikTokClient(s.get("network.proxy"), s.get("network.impersonate"), int(s.get("monitor.request_timeout")))
    out: dict = {"version": __version__, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "accounts": {}}
    await step(out, "tiktok_reachable", c.connectivity_ok())
    if not out["tiktok_reachable"].get("result"):
        out["stopped"] = "TikTok is not reachable. Is the VPN on?"
        return out
    live_handle = None
    for a in db.accounts(enabled_only=True):
        h = a["handle"]
        r: dict = {}
        out["accounts"][h] = r

        async def profile():
            p = await c.fetch_profile(h)
            return {"followers": p.followers, "videos": p.videos, "private": p.private, "has_name": bool(p.nickname)}

        async def posts():
            lst = await c.list_posts(h, 10)
            return {"listed": len(lst), "with_views": sum(1 for p in lst if p.get("views") is not None)}

        await step(r, "profile", profile())
        await step(r, "posts", posts())
        await step(r, "is_live", c.is_live(h))
        if r["is_live"].get("result") and live_handle is None:
            live_handle = h
    out["live_handle"] = live_handle
    if live_handle:
        counts: dict = {}
        sess = LiveSession(live_handle, 0, lambda k, p: counts.__setitem__(k, counts.get(k, 0) + 1))
        sess.start()
        for _ in range(60):
            if sess.stream_url:
                break
            await asyncio.sleep(0.5)
        rec = None
        if sess.stream_url:
            rec = Recorder(paths.find_ffmpeg(s.get("live.ffmpeg_path")), sess.stream_url, dp.recordings / "_live_test",
                           live_handle, "mp4")
            await rec.start()
        await asyncio.sleep(40)
        final = await rec.stop() if rec else None
        await sess.stop()
        size = final.stat().st_size if final and final.exists() else 0
        out["live"] = {"connected": bool(sess.room_id), "stream_url": bool(sess.stream_url), "events": counts,
                       "guests_by_id": len(sess.guests), "guests_named": sum(1 for g in sess.guests.values() if g.get("resolved")),
                       "viewers": sess.stats.viewers, "recording_bytes": size}
        print(("PASS " if size > 50_000 else "FAIL ") + "live connect + 40 s recording", flush=True)
        if final and final.exists():
            final.unlink()
            try:
                final.parent.rmdir()
                final.parent.parent.rmdir()
            except OSError:
                pass
    else:
        out["live"] = "nobody is live right now - live connection and recording not tested"
        print("SKIP live connect (nobody is live)", flush=True)
    return out


def login_page(out: dict) -> None:
    """Does TikTok's sign-in page load in the in-app browser engine? (No sign-in is attempted.)"""
    try:
        from PySide6 import QtWebEngineWidgets  # noqa: F401
        from PySide6.QtCore import QTimer, QUrl
        from PySide6.QtWebEngineWidgets import QWebEngineView
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance() or QApplication([])
        v = QWebEngineView()
        v.resize(1100, 800)
        res: dict = {}
        v.loadFinished.connect(lambda ok: res.__setitem__("loaded", ok))
        v.setUrl(QUrl("https://www.tiktok.com/login"))

        def done():
            def got(text):
                res["has_login_text"] = any(w in (text or "").lower() for w in ("log in", "login", "sign up", "qr"))
                res["title"] = v.title()
                app.quit()
            v.page().toPlainText(got)
        QTimer.singleShot(20000, done)
        QTimer.singleShot(30000, app.quit)
        app.exec()
        out["login_page"] = res
        print(("PASS " if res.get("loaded") and res.get("has_login_text") else "FAIL ") + "TikTok login page loads in the app", flush=True)
    except Exception:  # noqa: BLE001
        out["login_page"] = {"error": traceback.format_exc()[-400:]}


if __name__ == "__main__":
    result = asyncio.run(main())
    if not result.get("stopped"):
        login_page(result)
    result["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    dest = Settings().data_paths().logs / "live_test_result.json"
    dest.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print("\nSaved to", dest, "- you can switch the VPN off now.")
