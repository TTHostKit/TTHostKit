"""Long-running host and editor jobs that run on the engine loop: the highlight reel (ffmpeg)
and the weekly digest. Nothing here touches the UI thread; ffmpeg always goes through run_proc."""
from __future__ import annotations

import logging
import time
from pathlib import Path

from . import hostdata, hostkit, paths
from . import insights as ins
from .recorder import safe_name
from .tiktok import run_proc
from . import i18n
from .i18n import tr, ntr

log = logging.getLogger("tthostkit.hostjobs")


def recording_spans(recs: list[tuple]) -> list[tuple]:
    """[(path, start, length in seconds or None)] for hostkit.reel_plan, from [(path, start)].
    A recording was last written when it stopped, so it runs from its start to the file's own time; it also
    cannot run past the start of the next one. None when neither is known (then nothing is assumed)."""
    out = []
    for i, (p, t0) in enumerate(recs):
        ends = []
        try:
            m = Path(p).stat().st_mtime
            if m > t0:
                ends.append(m)
        except OSError:
            pass
        if i + 1 < len(recs) and recs[i + 1][1] > t0:
            ends.append(recs[i + 1][1])
        out.append((str(p), t0, min(ends) - t0 if ends else None))
    return out


async def make_reel(engine, b: dict) -> tuple[str, str]:
    """Cut the top moments of one broadcast (a `group_broadcasts` row) into a single video.
    Returns (output path or "", message for the user)."""
    s = engine.settings
    a, _ev = hostdata.load_broadcast(b)
    recs = ins.recordings_for(engine.dp.recordings / safe_name(b.get("handle") or ""), a["start"], a["end"],
                              b.get("recordings", []))
    if not recs:
        return "", tr("This broadcast was not recorded, so there is no video to cut. Turn on auto-record "
                      "(Settings → Live) or press Record in the live viewer next time.")
    hl = a.get("highlights") or []
    if not hl:
        return "", tr("No highlights were found in this broadcast, so there is nothing to put in a reel.")
    plan = hostkit.reel_plan(hl, recording_spans(recs), target_s=int(s.get("insights.reel_target")),
                             before=min(8, int(s.get("insights.clip_before"))), after=min(12, int(s.get("insights.clip_after"))))
    if not plan:
        return "", tr("None of the highlights fall inside the recorded part of this broadcast.")
    ffmpeg = paths.find_ffmpeg(s.get("live.ffmpeg_path"))
    folder = engine.dp.clips / safe_name(b.get("handle") or "account")
    tmp = folder / f"_reel_{int(time.time())}"
    tmp.mkdir(parents=True, exist_ok=True)
    out = folder / f"{safe_name(b.get('handle') or 'account')}_{time.strftime('%Y-%m-%d_%H-%M', time.localtime(b['start']))}_reel.mp4"
    parts: list[Path] = []
    kept = 0.0  # seconds of the moments that were really cut
    try:
        for i, seg in enumerate(plan):
            part = tmp / f"part{i:02d}.mp4"
            caption = seg.get("label", "") if s.get("insights.reel_captions") else ""
            args = hostkit.reel_cut_args(ffmpeg, seg["src"], seg["offset"], seg["length"], str(part),
                                         vertical=bool(s.get("insights.reel_vertical")), caption=caption)
            code, _o, err = await run_proc(args, timeout=1800)
            if code != 0 or not part.exists() or part.stat().st_size == 0:
                log.warning("reel segment %s failed: %s", i, err.strip()[-300:])
                continue
            parts.append(part)
            kept += seg["length"]
        if not parts:
            return "", tr("ffmpeg could not cut any of the moments. See Logs for details.")
        lst = tmp / "list.txt"
        lst.write_text(hostkit.reel_concat_list([str(p) for p in parts]), encoding="utf-8")
        code, _o, err = await run_proc(hostkit.reel_concat_args(ffmpeg, str(lst), str(out)), timeout=1800)
        if code != 0 or not out.exists() or out.stat().st_size == 0:
            return "", tr("ffmpeg could not join the moments: {error}", error=err.strip()[-200:] or tr("unknown error"))
        secs = kept
        return str(out), ntr("Reel made from {n} moment (about {secs} s)", "Reel made from {n} moments (about {secs} s)", len(parts), secs=int(secs))
    finally:
        for f in list(tmp.glob("*")):
            try:
                f.unlink()
            except OSError:
                pass
        try:
            tmp.rmdir()
        except OSError:
            pass


def build_digest(engine, acc: dict, now: float | None = None, days: int = 7) -> tuple[dict, str] | None:
    """(digest dict, html) for one account, or None when it has no broadcasts and no follower data."""
    now = now or time.time()
    hb = hostdata.broadcasts(engine.db, acc["id"], 200)
    points = [[r["ts"], r["followers"]] for r in engine.db.history(acc["id"], now - (days + 1) * 86400)
              if r["followers"] is not None]
    if not hb and len(points) < 2:
        return None
    week = [b for b in hb if b["start"] >= now - days * 86400]
    sup = ins.supporters([b["events"] for b in week])
    d = hostkit.digest([{"start": b["start"], "end": b["end"], "title": b["title"], "a": b["a"]} for b in hb],
                       points, sup, now, days)
    s = engine.settings
    html = hostkit.digest_html(d, title=tr("Weekly digest · {who}", who=engine.who(acc)), symbol=engine.money(acc)[1],
                               rate=engine.money(acc)[0])
    return d, html


def run_digest(engine, now: float | None = None) -> list[str]:
    """Write a digest per account that has something to report. Returns the files written."""
    from .db import normalize_handle
    now = now or time.time()
    s = engine.settings
    mine = normalize_handle(s.get("copilot.my_handle") or "")
    accs = [a for a in engine.db.accounts() if not mine or a["handle"] == mine] or engine.db.accounts()
    written: list[str] = []
    for acc in accs:
        try:
            res = build_digest(engine, acc, now)
        except Exception:  # noqa: BLE001 - one bad account must not stop the others
            log.exception("digest for %s", acc["handle"])
            continue
        if res is None:
            continue
        d, html = res
        folder = engine.dp.exports / safe_name(acc["handle"])
        folder.mkdir(parents=True, exist_ok=True)
        f = folder / f"{safe_name(acc['handle'])}_digest_{time.strftime('%Y-%m-%d', time.localtime(now))}.html"
        f.write_text(html, encoding="utf-8")
        written.append(str(f))
        overrides = dict(acc.get("overrides") or {})
        if not s.get("digest.ntfy"):
            overrides["notify.ev.digest.ntfy"] = False
        eid = engine.db.add_event("digest", tr("Weekly digest · {who}", who=engine.who(acc)), d.get("headline", ""), acc["id"],
                                  acc["handle"], "", {"file": str(f)})
        sent = engine.notifier.notify("digest", tr("Weekly digest · {who}", who=engine.who(acc)), d.get("headline", ""),
                                      overrides=overrides, buttons=[(tr("Open"), f"openfile:{f}")])
        if sent:
            engine.db.set_event_notified(eid, sent)
        engine.event_added.emit({"kind": "digest"})
    engine.db.x("INSERT OR REPLACE INTO meta VALUES('last_digest', ?)", (str(now),))
    return written


def digest_due(engine, now: float | None = None) -> bool:
    """True when the most recent scheduled moment has passed and no digest was made since
    (so a digest missed while the PC was off is made at the next start)."""
    now = now or time.time()
    s = engine.settings
    if not s.get("digest.enabled"):
        return False
    scheduled = hostkit.next_digest_time(now - 7 * 86400, int(s.get("digest.weekday")), str(s.get("digest.time")))
    r = engine.db.one("SELECT value FROM meta WHERE key='last_digest'")
    last = float(r["value"]) if r else 0.0
    if not last:
        # first run: do not fire immediately for a schedule that passed before the app was installed
        engine.db.x("INSERT OR REPLACE INTO meta VALUES('last_digest', ?)", (str(now - 1),))
        return False
    return scheduled <= now and last < scheduled


# -- the monthly report -------------------------------------------------------------------------
def month_views(engine, acc: dict, start: float, end: float, prev_start: float | None = None) -> list:
    """The views that make up a host's report for one period."""
    from . import hostdata, views
    rate, sym = engine.money(acc)
    every = hostdata.broadcasts(engine.db, acc["id"], 400)
    bl = views.within(every, start, end)
    prev = views.within(every, prev_start, start) if prev_start is not None else None
    if not bl:
        return []
    return [views.overview(bl, prev, rate, sym), views.win_back(every), views.gift_timing(bl), views.funnel(bl), views.repeat(bl),
            views.chat_topics(bl, prev)]


def build_monthly(engine, acc: dict, start: float, end: float, prev_start: float | None, label: str,
                  shown: str | None = None) -> str | None:
    """Write one host's report for a period. Returns the file, or None when there were no lives in it.
    ``label`` names the file (English); ``shown`` is the same period as the report's heading says it, when that differs."""
    from . import views
    vs = month_views(engine, acc, start, end, prev_start)
    if not vs:
        return None
    folder = engine.dp.exports / safe_name(acc["handle"])
    folder.mkdir(parents=True, exist_ok=True)
    f = folder / f"{safe_name(acc['handle'])}_report_{safe_name(label)}.html"
    f.write_text(views.report_html(f"{engine.who(acc)} · {shown or label}",
                                   tr("@{handle} · made {date}", handle=acc['handle'], date=i18n.strftime('%d %b %Y')), vs,
                                   engine.money(acc)[1]), encoding="utf-8")
    return str(f)


def monthly_due(engine, now: float | None = None) -> bool:
    """True once in each month, until last month's reports have been made."""
    from . import views
    now = now or time.time()
    key = time.strftime("%Y-%m", time.localtime(views.month_start(now, -1)))
    row = engine.db.one("SELECT value FROM meta WHERE key='last_monthly'")
    return not row or row["value"] != key


def run_monthly(engine, now: float | None = None) -> list[str]:
    """Last month's report for every host that went live in it."""
    from . import views
    now = now or time.time()
    start, end, before = views.month_start(now, -1), views.month_start(now), views.month_start(now, -2)
    label = time.strftime("%B %Y", time.localtime(start))    # in the file name: English
    shown = i18n.strftime("%B %Y", start)
    written: list[str] = []
    for acc in engine.db.accounts():
        try:
            f = build_monthly(engine, acc, start, end, before, label, shown)
        except Exception:  # noqa: BLE001 - one bad account must not stop the others
            log.exception("monthly report for %s", acc["handle"])
            continue
        if not f:
            continue
        written.append(f)
        engine.emit_event("report", tr("Monthly report · {who}", who=engine.who(acc)), tr("{label} is ready", label=shown), acc, data={"file": f},
                          buttons=[(tr("Open"), f"openfile:{f}")])
    engine.db.x("INSERT OR REPLACE INTO meta VALUES('last_monthly', ?)", (time.strftime("%Y-%m", time.localtime(start)),))
    return written


# -- a post that is taking off --------------------------------------------------------------------
def post_takeoff(engine, acc: dict, listed: list[dict], now: float) -> int:
    """Called after the views of recent posts have been noted. Raises one alert for each recent post that has
    several times the views this account's posts usually have at the same age (postintel.takeoff says when).
    Once per post: a post that already has an activity entry of this kind is skipped. Nothing is fetched, and
    nothing is read at all unless a listed post is young enough. Returns how many alerts were raised."""
    try:
        import json

        from . import postintel
        if not engine.acc_get(acc, "posts.track_performance"):
            return 0
        lo, hi = postintel.TAKEOFF_AGES
        if not any(p.get("kind") != "story" and p.get("created_ts") and lo <= now - p["created_ts"] <= hi + postintel.FRESH
                   for p in listed):
            return 0
        since = now - 120 * 86400  # far enough back for the 20 most recent other posts
        posts = engine.db.q("SELECT id, created_ts, title, url, kind, views, likes FROM posts WHERE account_id=? AND created_ts>=?",
                            (acc["id"], since))
        samples = engine.db.q("SELECT post_id, ts, views, likes FROM post_samples WHERE account_id=? AND ts>=? ORDER BY post_id, ts",
                              (acc["id"], since))
        told = set()
        for r in engine.db.q("SELECT data FROM events WHERE kind='post_takeoff' AND account_id=? AND ts>=?", (acc["id"], now - hi - 7 * 86400)):
            try:
                told.add(str(json.loads(r["data"] or "{}").get("post_id") or ""))
            except ValueError:
                pass
        hot = postintel.taking_off(posts, samples, now, float(engine.acc_get(acc, "analytics.takeoff_multiple")),
                                   int(engine.settings.get("analytics.post_usual_min")), told)
        for t in hot:
            p = t["post"]
            url = p.get("url") or ""
            body = (tr("{views} views {age} after posting, {ratio} times the usual {usual} at that age.", views=i18n.fmt_int(t['views']),
                       age=postintel._age(t['age']), ratio=i18n.fmt_num(t['ratio'], 1), usual=i18n.fmt_int(t['usual']))
                    + " " + " ".join(str(p.get("title") or "").split())[:120]).strip()
            engine.emit_event("post_takeoff", tr("{who}'s post is taking off", who=engine.who(acc)), body, acc, url,
                              {"post_id": p["id"], "views": t["views"], "usual": t["usual"], "ratio": round(t["ratio"], 2)},
                              image=acc.get("avatar_path") or "", buttons=[(tr("Open"), f"open:{url}"), (tr("Mute"), "mute")] if url else None)
        return len(hot)
    except Exception:  # noqa: BLE001 - an alert must never disturb the posts check
        log.exception("take-off check for %s", acc.get("handle"))
        return 0


# -- the report of a live, to send to the host ------------------------------------------------------
def live_report(engine, acc: dict) -> str:
    """Save the report of the account's newest finished live in Exports (a web page and its text beside it).
    Returns the page's path, or "" when there is no finished live or it could not be made. Never raises: the
    digest and the alert after a live go ahead without it."""
    try:
        from . import report
        return report.after_live(engine.db, engine.dp, engine.settings, acc)
    except Exception:  # noqa: BLE001 - a report must never disturb monitoring
        log.exception("report after the live of %s", acc.get("handle"))
        return ""
