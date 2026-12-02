"""Self-test against real TikTok, run from inside the app (About -> Test with TikTok).

It runs in the app's own environment, so it uses the real settings and accounts. It checks every
watched account (profile, posts, live), and if someone is live it connects to the room and
records 30 seconds. The result is saved to <data>/Logs/live_test_result.json."""
from __future__ import annotations

import asyncio
import json
import time

from . import __version__, i18n, paths
from .i18n import tr
from .live import LiveSession
from .recorder import Recorder


async def _step(out: dict, name: str, coro) -> None:
    t = time.time()
    try:
        out[name] = {"ok": True, "result": await coro, "secs": round(time.time() - t, 1)}
    except Exception as e:  # noqa: BLE001 - a failing check is a result, not a crash
        out[name] = {"ok": False, "error": f"{type(e).__name__}: {e}"[:300], "secs": round(time.time() - t, 1)}


async def run(engine) -> dict:
    s, db, dp = engine.settings, engine.db, engine.dp
    c = engine.client()
    out: dict = {"version": __version__, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "accounts": {},
                 "signed_in_checks": bool(c.cookies_file)}
    await _step(out, "tiktok_reachable", c.connectivity_ok())
    if not out["tiktok_reachable"].get("result"):
        out["stopped"] = "TikTok is not reachable. Is the VPN on?"
        return out
    live_handle = None
    for a in db.accounts(enabled_only=True):
        h = a["handle"]
        r: dict = {}
        out["accounts"][h] = r

        async def profile(h=h):
            p = await c.fetch_profile(h)
            return {"followers": p.followers, "videos": p.videos, "private": p.private, "has_name": bool(p.nickname)}

        async def posts(h=h):
            lst = await c.list_posts(h, 10)
            return {"listed": len(lst), "with_views": sum(1 for p in lst if p.get("views") is not None)}

        await _step(r, "profile", profile())
        await _step(r, "posts", posts())
        await _step(r, "is_live", c.is_live(h))
        if r["is_live"].get("result") and live_handle is None:
            live_handle = h
    out["live_handle"] = live_handle
    if not live_handle:
        out["live"] = {"skipped": "nobody is live right now, so the live connection and recording were not tested"}
        return out
    counts: dict = {}
    sess = LiveSession(live_handle, 0, lambda k, p: counts.__setitem__(k, counts.get(k, 0) + 1),
                       resolver=engine._resolve_user)
    sess.start()
    for _ in range(60):
        if sess.stream_url:
            break
        await asyncio.sleep(0.5)
    rec = None
    if sess.stream_url:
        rec = Recorder(paths.find_ffmpeg(s.get("live.ffmpeg_path")), sess.stream_url, dp.recordings / "_live_test",
                       live_handle, "mp4")
        try:
            await rec.start()
        except Exception as e:  # noqa: BLE001
            out["recorder_error"] = str(e)[:200]
            rec = None
    await asyncio.sleep(30)
    final = await rec.stop() if rec else None
    await sess.stop()
    size = final.stat().st_size if final and final.exists() else 0
    out["live"] = {"connected": bool(sess.room_id), "stream_url": bool(sess.stream_url), "events": counts,
                   "guests_by_id": len(sess.guests),
                   "guests_named": sum(1 for g in sess.guests.values() if g.get("resolved")),
                   "viewers": sess.stats.viewers, "recording_bytes": size}
    if final and final.exists():
        try:
            final.unlink()
            final.parent.rmdir()
            final.parent.parent.rmdir()
        except OSError:
            pass
    return out


def lines(result: dict) -> list[tuple[str, bool | None, str]]:
    """(check, passed / None for skipped, detail) rows for display."""
    rows: list[tuple[str, bool | None, str]] = []
    reach = bool(result.get("tiktok_reachable", {}).get("result"))
    rows.append((tr("TikTok can be reached"), reach, "" if reach else tr("Check that the VPN is connected")))
    if not reach:
        return rows
    for h, r in result.get("accounts", {}).items():
        for key, name in (("profile", tr("@{handle}: profile", handle=h)), ("posts", tr("@{handle}: posts list", handle=h)),
                          ("is_live", tr("@{handle}: live check", handle=h))):
            x = r.get(key, {})
            detail = x.get("error", "")
            if x.get("ok") and key == "profile":
                detail = tr("{n} followers", n=i18n.fmt_int(x['result'].get('followers'))) if x["result"].get("followers") is not None else ""
            elif x.get("ok") and key == "posts":
                detail = tr("{listed} listed, {with_views} with view counts", listed=x['result'].get('listed'), with_views=x['result'].get('with_views'))
            elif x.get("ok") and key == "is_live":
                detail = tr("live now") if x.get("result") else tr("not live")
            rows.append((name, bool(x.get("ok")), detail))
    if not result.get("accounts"):
        rows.append((tr("Accounts"), None, tr("No accounts to test - add one first")))
    lv = result.get("live", {})
    if "skipped" in lv:
        rows.append((tr("Live connection and recording"), None, tr("Nobody is live right now")))
    elif lv:
        ev = lv.get("events", {})
        rows.append((tr("@{handle}: joined the live room", handle=result.get('live_handle')), bool(lv.get("connected")),
                     tr("{comments} comments, {viewers} watching, {named} of {guests} guests named", comments=ev.get('comment', 0),
                        viewers=lv.get('viewers', 0), named=lv.get('guests_named', 0), guests=lv.get('guests_by_id', 0))))
        rows.append((tr("30-second recording"), lv.get("recording_bytes", 0) > 50_000,
                     tr("{kb} KB", kb=f"{lv.get('recording_bytes', 0) / 1024:.0f}") + (" - " + result["recorder_error"]
                                                                                     if result.get("recorder_error") else "")))
    lp = result.get("login_page")
    if lp is not None:
        rows.append((tr("TikTok sign-in page opens in Browse"), bool(lp.get("ok")), lp.get("title", "") or lp.get("error", "")))
    return rows


def save(engine, result: dict) -> str:
    result["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    result["summary"] = [{"check": n, "passed": ok, "detail": d} for n, ok, d in lines(result)]
    dest = engine.dp.logs / "live_test_result.json"
    dest.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return str(dest)
