"""The monitoring engine. One asyncio loop on a background thread runs every
network task; results reach the UI through Qt signals (thread-safe)."""
from __future__ import annotations

import asyncio
import collections
import concurrent.futures
import hashlib
import logging
import shutil
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable, Coroutine

from PySide6.QtCore import QObject, Signal

from . import logic, paths
from .db import Database
from .live import LiveSession
from .notifier import Notifier
from .recorder import Recorder, safe_name
from .settings import Settings
from .tiktok import Blocked, Hidden, NotFound, TikTokClient, TikTokError, live_proxy_kwargs, run_proc

log = logging.getLogger("tiktokwatch.engine")


class AccountWorker:
    def __init__(self, account_id: int):
        self.account_id = account_id
        self.tasks: list[asyncio.Task] = []
        kinds = ("profile", "posts", "live", "stories", "relations")
        self.wake = {k: asyncio.Event() for k in kinds}
        self.fails = {k: 0 for k in kinds}
        self.next_at = {k: 0.0 for k in kinds}
        self.last_live_true = 0.0


class Engine(QObject):
    accounts_changed = Signal()
    account_updated = Signal(int)
    event_added = Signal(dict)
    live_changed = Signal(int, bool)
    live_event = Signal(str, str, object)  # handle, kind, payload
    recording_changed = Signal(str, bool)
    state_changed = Signal()
    toast_action = Signal(str)
    open_viewer = Signal(str)
    busy = Signal(str)
    app_update_state = Signal(str)  # status text for the About page
    restart_requested = Signal()

    def __init__(self, settings: Settings, db: Database, dp: paths.DataPaths):
        super().__init__()
        self.settings = settings
        self.db = db
        self.dp = dp
        self.notifier = Notifier(settings, paths.APP_PNG, self._on_toast_action)
        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self._run_loop, name="engine-loop", daemon=True)
        self.paused = False
        self.offline = False
        self.last_error = ""
        self.workers: dict[int, AccountWorker] = {}
        self.sessions: dict[str, LiveSession] = {}
        self.recorders: dict[str, Recorder] = {}
        self.chat_buffers: dict[str, collections.deque] = {}
        self.spot_cooldown: dict[tuple, float] = {}
        self._sem: asyncio.Semaphore | None = None
        self._resume = None
        self._started = False
        self.update_log: list[str] = []
        self.app_update = None  # updater.Release when a newer version exists
        self.app_update_status = ""

    # -- thread / loop -----------------------------------------------------------
    def _run_loop(self) -> None:
        asyncio.set_event_loop(self.loop)
        self._sem = asyncio.Semaphore(int(self.settings.get("monitor.max_concurrent")))
        self._resume = asyncio.Event()
        self._resume.set()
        self.loop.create_task(self._supervisor())
        self.loop.create_task(self._housekeeping())
        self.loop.create_task(self._updater())
        self.loop.create_task(self._digest_loop())
        self.loop.run_forever()

    def start(self) -> None:
        if not self._started:
            self._started = True
            self.thread.start()

    def submit(self, coro: Coroutine) -> concurrent.futures.Future:
        return asyncio.run_coroutine_threadsafe(coro, self.loop)

    def call(self, fn: Callable, *a) -> None:
        self.loop.call_soon_threadsafe(fn, *a)

    def shutdown(self, timeout: float = 20) -> None:
        if not self._started:
            return
        try:
            self.submit(self._shutdown()).result(timeout)
        except Exception as e:
            log.warning("shutdown: %s", e)
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.thread.join(5)

    async def _shutdown(self) -> None:
        for h in list(self.recorders):
            await self._stop_recording(h)
        for s in list(self.sessions.values()):
            await s.stop()
        for w in self.workers.values():
            for t in w.tasks:
                t.cancel()

    # -- helpers -----------------------------------------------------------------
    def client(self) -> TikTokClient:
        cookies = ""
        if self.settings.get("account.use_login"):
            from .session import cookie_file
            cookies = str(cookie_file(self.dp.cache))
        return TikTokClient(self.settings.get("network.proxy"), self.settings.get("network.impersonate"),
                            int(self.settings.get("monitor.request_timeout")), cookies)

    @staticmethod
    def who(acc: dict | None, handle: str = "") -> str:
        if not acc:
            return f"@{handle}"
        return logic.who(acc.get("nickname"), acc["handle"])

    def acc_get(self, acc: dict, key: str) -> Any:
        return self.settings.get(key, acc.get("overrides"))

    def set_paused(self, paused: bool) -> None:
        self.paused = paused
        def _apply():
            if paused:
                self._resume.clear()
            else:
                self._resume.set()
        self.call(_apply)
        self.state_changed.emit()

    def check_now(self, account_id: int | None = None, what: tuple[str, ...] = ("profile", "posts", "live", "stories")) -> None:  # lists sync on their own timer
        def _wake():
            for aid, w in self.workers.items():
                if account_id is None or aid == account_id:
                    for k in what:
                        w.fails[k] = 0
                        w.wake[k].set()
        self.call(_wake)

    def emit_event(self, kind: str, title: str, body: str = "", acc: dict | None = None, url: str = "",
              data: dict | None = None, image: str = "", image_url: str = "",
              buttons: list[tuple[str, str]] | None = None, notify: bool = True) -> None:
        eid = self.db.add_event(kind, title, body, acc["id"] if acc else None, acc["handle"] if acc else None, url, data)
        sent = ""
        if notify:
            sent = self.notifier.notify(kind, title, body, url=url, image=image, image_url=image_url,
                                        overrides=acc.get("overrides") if acc else None, buttons=buttons)
            if sent:
                self.db.set_event_notified(eid, sent)
        self.event_added.emit({"id": eid, "kind": kind, "title": title, "body": body, "ts": time.time(),
                               "handle": acc["handle"] if acc else None, "url": url, "notified": sent})
        log.info("event %s: %s %s", kind, title, ("[" + sent + "]") if sent else "")

    def _on_toast_action(self, arg: str) -> None:
        self.toast_action.emit(arg)

    # -- supervisor --------------------------------------------------------------
    async def _supervisor(self) -> None:
        while True:
            try:
                accs = {a["id"]: a for a in self.db.accounts(enabled_only=True)}
                for aid in list(self.workers):
                    if aid not in accs:
                        for t in self.workers[aid].tasks:
                            t.cancel()
                        del self.workers[aid]
                stagger = float(self.settings.get("monitor.stagger"))
                for i, aid in enumerate(a for a in accs if a not in self.workers):
                    w = AccountWorker(aid)
                    self.workers[aid] = w
                    delay = i * stagger
                    for kind, fn in (("live", self.check_live), ("profile", self.check_profile), ("posts", self.check_posts),
                                     ("stories", self.check_stories), ("relations", self.check_relations)):
                        w.tasks.append(asyncio.ensure_future(self._loop_for(w, kind, fn, delay)))
                        delay += 1.5
            except Exception:
                log.exception("supervisor")
            await asyncio.sleep(3)

    async def _loop_for(self, w: AccountWorker, kind: str, fn, first_delay: float) -> None:
        await asyncio.sleep(first_delay)
        while True:
            await self._resume.wait()
            acc = self.db.account(w.account_id)
            if not acc or not acc["enabled"]:
                return
            if kind in ("posts", "stories", "relations") and not self.acc_get(acc, f"{kind}.enabled"):
                delay = 300.0
            else:
                ok = True
                try:
                    if kind == "relations":  # long job: takes a request slot per page, not for its whole run
                        if self.offline:
                            raise Blocked("offline")
                        await fn(acc)
                    else:
                        async with self._sem:
                            if self.offline and kind != "live":
                                raise Blocked("offline")
                            await fn(acc)
                    w.fails[kind] = 0
                except asyncio.CancelledError:
                    raise
                except NotFound as e:
                    ok = False
                    w.fails[kind] += 1
                    self.db.update_account(acc["id"], last_error=str(e), fail_count=w.fails[kind])
                except Blocked as e:
                    ok = False
                    await self._note_offline(str(e))
                except Exception as e:
                    ok = False
                    if logic.is_network_error(e):
                        # no route to TikTok (VPN down, Wi-Fi off): that is "offline", not a broken
                        # account, so no failure count, no backoff and no error alert per account
                        log.debug("@%s %s check: network unavailable (%s)", acc["handle"], kind, type(e).__name__)
                        await self._note_offline(f"{type(e).__name__}")
                        if self.offline:
                            self.account_updated.emit(acc["id"])
                            w.next_at[kind] = time.time() + float(self.settings.get("network.offline_retry"))
                            try:
                                await asyncio.wait_for(w.wake[kind].wait(), float(self.settings.get("network.offline_retry")))
                            except asyncio.TimeoutError:
                                pass
                            w.wake[kind].clear()
                            continue
                    w.fails[kind] += 1
                    msg = f"{kind} check: {type(e).__name__}: {e}"
                    log.warning("@%s %s", acc["handle"], msg)
                    self.db.update_account(acc["id"], last_error=msg[:500], fail_count=w.fails[kind])
                    if w.fails[kind] == int(self.settings.get("monitor.error_alert_after")):
                        self.emit_event("error", f"{self.who(acc)}: {kind} checks failing", msg[:300], acc)
                if ok and acc.get("last_error"):
                    self.db.update_account(acc["id"], last_error="", fail_count=0)
                self.account_updated.emit(acc["id"])
                interval = float(self.acc_get(acc, f"monitor.{kind}_interval"))
                if kind == "live" and acc["handle"] in self.sessions and self.sessions[acc["handle"]].connected:
                    interval = max(interval, 300)  # the room connection already tells us
                delay = logic.next_delay(interval, float(self.settings.get("monitor.jitter_pct")), w.fails[kind],
                                         float(self.settings.get("monitor.backoff_base")),
                                         float(self.settings.get("monitor.backoff_max")))
                if self.offline:
                    delay = float(self.settings.get("network.offline_retry"))
            w.next_at[kind] = time.time() + delay
            try:
                await asyncio.wait_for(w.wake[kind].wait(), delay)
            except asyncio.TimeoutError:
                pass
            w.wake[kind].clear()

    async def _note_offline(self, why: str) -> None:
        if not self.settings.get("network.connectivity_check"):
            return
        if self.offline:
            return  # already known; _offline_probe watches for the connection coming back
        ok = await self.client().connectivity_ok()
        if ok == (not self.offline):
            return
        self.offline = not ok
        self.last_error = "" if ok else why
        log.warning("network %s (%s)", "back online" if ok else "offline / TikTok unreachable", why)
        self.state_changed.emit()
        if ok:
            self.check_now()
        else:
            self.loop.create_task(self._offline_probe())

    async def _offline_probe(self) -> None:
        while self.offline:
            await asyncio.sleep(float(self.settings.get("network.offline_retry")))
            if await self.client().connectivity_ok():
                self.offline = False
                self.last_error = ""
                log.info("network back online")
                self.state_changed.emit()
                self.check_now()

    # -- profile -----------------------------------------------------------------
    async def check_profile(self, acc: dict) -> None:
        p = await self.client().fetch_profile(acc["handle"])
        now = time.time()
        for ev in logic.profile_changes(acc, p, int(self.acc_get(acc, "monitor.follower_milestone"))):
            image = ""
            if ev["kind"] == "profile_avatar":
                image = await self._fetch_avatar(acc["handle"], p.avatar_url, p.avatar_key) or ""
            self.emit_event(ev["kind"], ev["title"], ev["body"], acc, f"https://www.tiktok.com/@{acc['handle']}",
                       ev["data"], image=image or acc.get("avatar_path") or "", image_url=p.avatar_url,
                       buttons=[("Open profile", f"profile:{acc['handle']}"), ("Mute", "mute")])
        fields = dict(user_id=p.user_id, sec_uid=p.sec_uid, nickname=p.nickname, signature=p.signature,
                      avatar_url=p.avatar_url, avatar_key=p.avatar_key, followers=p.followers,
                      following=p.following, hearts=p.hearts, videos=p.videos, verified=int(p.verified),
                      private=int(p.private), last_profile_ts=now)
        if not acc.get("avatar_path") or acc.get("avatar_key") != p.avatar_key or not Path(acc["avatar_path"]).exists():
            ap = await self._fetch_avatar(acc["handle"], p.avatar_url, p.avatar_key)
            if ap:
                fields["avatar_path"] = ap
        self.db.update_account(acc["id"], **fields)
        self.db.add_history(acc["id"], now, p.followers, p.following, p.hearts, p.videos,
                            float(self.settings.get("monitor.history_min_gap")))
        self.db.cache_user(p.user_id, p.handle, p.nickname, p.avatar_url)
        if not acc.get("user_id"):
            self.accounts_changed.emit()

    async def _fetch_avatar(self, handle: str, url: str, key: str) -> str | None:
        if not url:
            return None
        h = hashlib.sha1(key.encode()).hexdigest()[:10]
        dest = self.dp.avatars / f"{safe_name(handle)}_{h}.jpg"
        if dest.exists():
            return str(dest)
        try:
            await self.client().download_file(url, dest)
            return str(dest)
        except Exception as e:
            log.debug("avatar %s: %s", handle, e)
            return None

    # -- posts -------------------------------------------------------------------
    def _sample_posts(self, acc: dict, listed: list[dict], now: float) -> None:
        """Note views and likes of recent posts over time. The numbers come with the listing
        we already fetched, so this costs no extra requests."""
        if not self.acc_get(acc, "posts.track_performance"):
            return
        from .hostkit import should_sample
        last = self.db.last_sample_times(acc["id"])
        days = int(self.settings.get("posts.sample_days"))
        every = float(self.acc_get(acc, "posts.sample_interval"))
        for p in listed:
            if p.get("views") is None or p.get("kind") == "story":
                continue
            if should_sample(last.get(p["id"]), p.get("created_ts"), now, days, every):
                self.db.add_post_sample(acc["id"], p["id"], now, p.get("views"), p.get("likes"))

    async def check_posts(self, acc: dict) -> None:
        if acc.get("private"):
            return
        listed = await self.client().list_posts(acc["handle"], int(self.settings.get("posts.list_limit")))
        known = self.db.known_post_ids(acc["id"])
        fresh, baseline = logic.new_posts(known, listed, bool(acc.get("posts_baselined")))
        for p in fresh:
            self.db.add_post(acc["id"], p, baseline)
        no_thumb = {r["id"] for r in self.db.q("SELECT id FROM posts WHERE account_id=? AND COALESCE(thumb_path,'')=''",
                                               (acc["id"],))}
        for p in listed:
            if p.get("thumb_url") and p["id"] in no_thumb:
                self.loop.create_task(self._fetch_thumb(acc["id"], p))
        now = time.time()
        self.db.update_account(acc["id"], last_posts_ts=now, posts_baselined=1)
        self._sample_posts(acc, listed, now)
        if baseline:
            self.db.add_event("baseline", f"{self.who(acc)}: {len(fresh)} existing posts recorded",
                              "Existing posts recorded silently; only newer posts will alert.", acc["id"], acc["handle"])
            self.event_added.emit({"kind": "baseline"})
            if self.acc_get(acc, "posts.download_baseline"):
                for p in fresh:
                    self.loop.create_task(self._download(acc, p, notify=False))
            return
        for p in sorted(fresh, key=lambda x: x.get("created_ts") or 0):
            word = "photo post" if p["kind"] == "photo" else "video"
            self.emit_event("new_post", f"{self.who(acc)} posted a new {word}", (p.get("title") or "")[:200], acc,
                       p["url"], {"post_id": p["id"]}, image=acc.get("avatar_path") or "", image_url=p.get("thumb_url", ""),
                       buttons=[("Open", f"open:{p['url']}"), ("Mute", "mute")])
            if self.acc_get(acc, "posts.auto_download"):
                self.loop.create_task(self._download(acc, p))

    async def check_relations(self, acc: dict) -> None:
        """Cache the follower and following lists locally, up to the configured cap."""
        for _ in range(24):  # a new account has no ids until its first profile check
            if acc.get("sec_uid"):
                break
            await asyncio.sleep(5)
            acc = self.db.account(acc["id"]) or acc
        if not acc.get("sec_uid"):
            return
        cap = int(self.acc_get(acc, "relations.cap"))
        delay = float(self.settings.get("relations.page_delay"))
        for kind in ("followers", "following"):
            if not self.acc_get(acc, f"relations.{kind}"):
                continue
            first = self.db.relation_counts(acc["id"], kind)["total"] == 0
            flag = f"relations_hidden:{acc['id']}:{kind}"
            got = {"new": 0}

            def keep(page: list[dict], aid=acc["id"], kind=kind, got=got) -> None:
                # saved page by page, so a long read that is interrupted keeps what it reached
                got["new"] += self.db.merge_relations(aid, kind, page, complete=False)[0]
            try:
                users, complete = await self.client().list_relations(acc["handle"], acc["sec_uid"], kind, cap, delay,
                                                                     self._sem, keep)
            except Hidden:
                self.db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (flag, str(time.time())))
                log.info("@%s keeps their %s list private", acc["handle"], kind)
                continue
            self.db.x("DELETE FROM meta WHERE key=?", (flag,))
            removed = self.db.merge_relations(acc["id"], kind, users, complete)[1]
            added = got["new"]
            log.info("@%s %s list: %d read, %d new, %d gone%s", acc["handle"], kind, len(users), added, removed,
                     "" if complete else f" (stopped at the cap of {cap})")
            if not first and (added or removed):
                word = "followers" if kind == "followers" else "accounts followed"
                bits = ([f"{added} new"] if added else []) + ([f"{removed} gone"] if removed else [])
                self.emit_event("relations_change", f"{self.who(acc)}: {word} changed", ", ".join(bits), acc,
                                data={"kind": kind, "added": added, "removed": removed}, notify=False)
        self.account_updated.emit(acc["id"])

    async def check_stories(self, acc: dict) -> None:
        """Stories vanish after 24 hours, so every story found is saved (when auto-download is on).
        The first check is silent; later ones alert."""
        listed = await self.client().list_stories(acc["handle"])
        known = self.db.known_post_ids(acc["id"])
        fresh = [s for s in listed if s["id"] not in known]
        flag = f"stories_baselined:{acc['id']}"
        first = self.db.one("SELECT value FROM meta WHERE key=?", (flag,)) is None
        for s in fresh:
            self.db.add_post(acc["id"], s, baseline=first)
            if s.get("thumb_url"):
                self.loop.create_task(self._fetch_thumb(acc["id"], s))
        self.db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (flag, str(time.time())))
        auto = self.acc_get(acc, "stories.auto_download")
        for s in fresh:
            if not first:
                self.emit_event("new_story", f"{self.who(acc)} added to their story", s["title"] if s["title"] != "Story" else "",
                                acc, s["url"], {"post_id": s["id"]}, image=acc.get("avatar_path") or "",
                                image_url=s.get("thumb_url", ""), buttons=[("Open", f"open:{s['url']}"), ("Mute", "mute")])
            if auto:
                self.loop.create_task(self._download(acc, s, notify=False))
        if fresh:
            self.event_added.emit({"kind": "stories"})

    async def _fetch_thumb(self, account_id: int, p: dict) -> None:
        dest = self.dp.cache / "thumbs" / f"{p['id']}.jpg"
        try:
            if not dest.exists():
                await self.client().download_file(p["thumb_url"], dest)
            row = self.db.one("SELECT thumb_path FROM posts WHERE account_id=? AND id=?", (account_id, p["id"]))
            if row is not None and not row["thumb_path"]:
                self.db.update_post(account_id, p["id"], thumb_path=str(dest))
        except Exception as e:
            log.debug("thumb %s: %s", p["id"], e)

    def post_folder(self, handle: str, ts: float | None) -> Path:
        t = time.localtime(ts or time.time())
        sub = self.settings.get("posts.folder_pattern").format(handle=safe_name(handle), year=t.tm_year,
                                                                month=f"{t.tm_mon:02d}")
        return self.dp.downloads / sub

    async def _download(self, acc: dict, p: dict, notify: bool = True) -> None:
        async with self._sem:
            try:
                folder = self.post_folder(acc["handle"], p.get("created_ts"))
                if p.get("kind") == "story":
                    folder = folder / "Stories"
                res = await self.client().download_post(
                    p["url"], folder, self.settings.get("posts.format"),
                    int(self.settings.get("posts.download_timeout")), bool(self.settings.get("posts.gallery_fallback")))
                self.db.update_post(acc["id"], p["id"], downloaded=1, file_path=res["file"], thumb_path=res.get("thumb", ""),
                                    info_path=res.get("info", ""), error=None)
                if notify:
                    self.emit_event("download_done", f"Saved post from {self.who(acc)}", Path(res["file"]).name, acc,
                               p["url"], {"file": res["file"]}, buttons=[("Play", f"openfile:{res['file']}")])
                else:
                    self.event_added.emit({"kind": "download"})
            except Exception as e:
                self.db.update_post(acc["id"], p["id"], error=str(e)[:500])
                log.warning("download %s: %s", p["url"], e)

    async def playable_file(self, url: str, post_id: str) -> str:
        """A local file for a post so the native player can show it (Qt's web engine has no H.264).
        Uses a saved download when we have one, else a cached copy fetched with yt-dlp."""
        r = self.db.one("SELECT file_path FROM posts WHERE id=? AND downloaded=1", (post_id,))
        if r and r["file_path"] and Path(r["file_path"]).exists() and Path(r["file_path"]).suffix.lower() in (".mp4", ".mkv", ".webm", ".mov"):
            return r["file_path"]
        folder = self.dp.cache / "play"
        hit = next(iter(folder.glob(f"*{post_id}.*")), None) if folder.exists() else None
        if hit and hit.suffix.lower() in (".mp4", ".mkv", ".webm", ".mov"):
            return str(hit)
        res = await self.client().download_post(url, folder, "b[ext=mp4]/b", 180, gallery_fallback=False)
        return res["file"]

    def download_post(self, account_id: int, post_id: str) -> None:
        acc = self.db.account(account_id)
        r = self.db.one("SELECT * FROM posts WHERE account_id=? AND id=?", (account_id, post_id))
        if acc and r:
            self.submit(self._download(acc, dict(r)))

    # -- live --------------------------------------------------------------------
    async def check_live(self, acc: dict) -> None:
        handle = acc["handle"]
        w = self.workers.get(acc["id"])
        sess = self.sessions.get(handle)
        if sess and sess.connected:
            live = True
        else:
            live = await self.client().is_live(handle)
        now = time.time()
        self.db.update_account(acc["id"], last_live_ts=now)
        if live:
            if w:
                w.last_live_true = now
            if not acc["is_live"]:
                self.db.update_account(acc["id"], is_live=1, live_since=now)
                self.live_changed.emit(acc["id"], True)
                self.emit_event("live_start", f"{self.who(acc)} is LIVE", acc.get("live_title") or "Tap Watch to open the stream", acc,
                           f"https://www.tiktok.com/@{handle}/live", image=acc.get("avatar_path") or "",
                           image_url=acc.get("avatar_url") or "",
                           buttons=[("Watch", f"watch:{handle}"), ("Record", f"record:{handle}"), ("Mute", "mute")])
            want = any(self.acc_get(acc, k) for k in ("live.auto_connect", "live.auto_record", "live.auto_open"))
            if want and handle not in self.sessions:
                await self._connect(acc)
                if self.acc_get(acc, "live.auto_open"):
                    self.open_viewer.emit(handle)
        elif acc["is_live"]:
            grace = float(self.settings.get("live.end_grace"))
            if not w or now - w.last_live_true >= grace:
                await self._mark_ended(acc)

    async def _mark_ended(self, acc: dict) -> None:
        handle = acc["handle"]
        acc = self.db.account(acc["id"]) or acc
        if not acc["is_live"]:
            return
        dur = time.time() - (acc.get("live_since") or time.time())
        self.db.update_account(acc["id"], is_live=0, room_id=None, live_title=None)
        self.live_changed.emit(acc["id"], False)
        s = self.sessions.pop(handle, None)
        if s:
            await s.stop()
        await self._stop_recording(handle)
        self.emit_event("live_end", f"{self.who(acc)}'s live ended", f"Lasted {logic.human_duration(dur)}", acc,
                   f"https://www.tiktok.com/@{handle}")

    def connect_live(self, handle: str) -> concurrent.futures.Future:
        async def _go():
            acc = self.db.account(handle=handle)
            if acc and handle not in self.sessions:
                await self._connect(acc)
        return self.submit(_go())

    def disconnect_live(self, handle: str) -> None:
        async def _go():
            s = self.sessions.pop(handle, None)
            if s:
                await s.stop()
        self.submit(_go())

    def spot_sets(self) -> tuple[set[str], set[str]]:
        ids, handles = set(), set()
        if self.settings.get("audience.spot"):
            if self.settings.get("audience.spot_watched"):
                for a in self.db.accounts():
                    if a.get("user_id"):
                        ids.add(a["user_id"])
                    handles.add(a["handle"])
            handles.update(logic.parse_handles(self.settings.get("audience.extra_handles")))
        return ids, handles

    async def _connect(self, acc: dict) -> None:
        handle = acc["handle"]
        ids, handles = self.spot_sets()
        chatlog = None
        if self.acc_get(acc, "live.save_chat"):
            chatlog = self.dp.chatlogs / safe_name(handle) / f"{time.strftime('%Y-%m-%d_%H-%M-%S')}.jsonl"
        buf = collections.deque(maxlen=int(self.settings.get("live.chat_buffer")))
        self.chat_buffers[handle] = buf
        sess: LiveSession

        def emit(kind: str, payload: dict) -> None:
            try:
                self._on_live(sess, acc, kind, payload, buf)
            except Exception:
                log.exception("live handler %s", kind)
            self.live_event.emit(handle, kind, payload)

        sess = LiveSession(handle, acc["id"], emit, proxy_kwargs=live_proxy_kwargs(self.settings.get("network.proxy")),
                           quality=self.settings.get("live.quality"), chatlog=chatlog,
                           log_joins=bool(self.settings.get("live.log_joins")),
                           detect_guests=bool(self.acc_get(acc, "guests.detect")), spot_ids=ids,
                           spot_handles=handles, reconnects=int(self.settings.get("live.reconnect_attempts")),
                           resolver=self._resolve_user)
        sess.flushed_users = set()  # type: ignore[attr-defined]
        self.sessions[handle] = sess
        sess.start()
        self.state_changed.emit()

    def _resolve_user(self, uid: str) -> dict | None:
        r = self.db.cached_user(uid)
        if r and (r["handle"] or r["nickname"]):
            return {"id": uid, "handle": r["handle"] or "", "nickname": r["nickname"] or "", "avatar": r["avatar"] or ""}
        return None

    def _flush_users(self, sess: LiveSession) -> None:
        """Remember everyone seen in rooms, so guests can be named in later lives."""
        done = sess.flushed_users  # type: ignore[attr-defined]
        for uid, u in list(sess.users_seen.items()):
            if uid not in done:
                self.db.cache_user(uid, u.get("handle", ""), u.get("nickname", ""), u.get("avatar", ""))
                done.add(uid)

    def emote_file(self, eid: str) -> Path:
        return self.dp.cache / "emotes" / f"{safe_name(eid)}.img"

    def fetch_emote(self, eid: str, url: str) -> None:
        dest = self.emote_file(eid)
        if dest.exists():
            return

        async def go():
            try:
                await self.client().download_file(url, dest)
            except Exception as e:
                log.debug("emote %s: %s", eid, e)
        self.submit(go())

    def _on_live(self, sess: LiveSession, acc: dict, kind: str, p: dict, buf: collections.deque) -> None:
        handle = acc["handle"]
        if kind == "connected":
            if sess.session_id:  # a reconnect to the same room continues the same session row
                self.db.update_session(sess.session_id, ended_ts=None, room_id=p["room_id"])
            else:
                sess.session_id = self.db.start_session(acc["id"], p["room_id"], p["title"],
                                                        str(sess.chatlog) if sess.chatlog else "")
            self.db.update_account(acc["id"], room_id=p["room_id"], live_title=p["title"])
            fresh = self.db.account(acc["id"])
            if fresh and not fresh["is_live"]:
                now = time.time()
                self.db.update_account(acc["id"], is_live=1, live_since=now)
                w = self.workers.get(acc["id"])
                if w:
                    w.last_live_true = now
                self.live_changed.emit(acc["id"], True)
            if self.acc_get(acc, "live.auto_record") and handle not in self.recorders and p.get("stream_url"):
                self.loop.create_task(self._start_recording(handle, p["stream_url"]))
            self.account_updated.emit(acc["id"])
        elif kind in ("comment", "gift", "social", "join"):
            buf.append((kind, p))
            if kind == "comment":
                self._keyword_check(acc, p)
        elif kind == "stats" and sess.session_id:
            st = sess.stats
            self.db.update_session(sess.session_id, peak_viewers=st.peak, total_viewers=st.total_viewers,
                                   likes=st.likes, diamonds=st.diamonds, comments=st.comments, gifts=st.gifts)
            self._flush_users(sess)
        elif kind in ("guest_join", "guest_named"):
            gi = p["guest"]
            if sess.session_id:
                if kind == "guest_join":
                    self.db.add_guest(sess.session_id, handle, gi["key"], gi.get("id", ""), gi.get("handle", ""),
                                      gi.get("nickname", ""))
                else:
                    self.db.x("UPDATE guests SET handle=?, nickname=? WHERE session_id=? AND guest_key=?",
                              (gi.get("handle", ""), gi.get("nickname", ""), sess.session_id, gi["key"]))
            watched = self.db.account(handle=gi["handle"]) if gi.get("handle") else None
            if kind == "guest_named" and not watched:
                return
            if watched:
                self.emit_event("guest_watched", f"{logic.who(gi.get('nickname'), gi['handle'])} joined {self.who(acc)}'s live as a guest",
                           gi.get("nickname", ""), watched, f"https://www.tiktok.com/@{handle}/live",
                           image=watched.get("avatar_path") or "",
                           buttons=[("Watch", f"watch:{handle}"), ("Mute", "mute")])
            elif gi.get("initial"):
                pass  # already on screen when we connected: listed in the Guests tab, not announced
            else:
                who = ("@" + gi["handle"]) if gi.get("handle") else f"Guest #{gi.get('id', '')[-6:]}"
                body = (gi.get("nickname", "") if gi.get("resolved") else
                        "Name appears once they chat, like or rank in this room (or were seen in an earlier live)")
                self.emit_event("guest_join", f"{who} joined @{handle}'s live on screen", body,
                           acc, f"https://www.tiktok.com/@{handle}/live", gi,
                           notify=bool(self.settings.get("guests.alert_every_guest")))
        elif kind == "spotted":
            u = p["user"]
            key = (u.get("id") or u.get("handle"), handle)
            cd = float(self.settings.get("audience.cooldown"))
            if sess.session_id:
                self.db.add_sighting(sess.session_id, handle, u.get("id", ""), u.get("handle", ""),
                                     u.get("nickname", ""), p["kind"], str(p.get("detail", ""))[:300])
            if time.time() - self.spot_cooldown.get(key, 0) >= cd:
                self.spot_cooldown[key] = time.time()
                verb = {"comment": "commented in", "gift": "sent a gift in", "like": "is liking",
                        "join": "joined", "top_viewer": "is a top viewer in", "guest": "is a guest in",
                        "follow": "followed from", "share": "shared"}.get(p["kind"], "is in")
                self.emit_event("audience_spotted", f"{logic.who(u.get('nickname'), u.get('handle') or '')} {verb} {self.who(acc)}'s live",
                           str(p.get("detail", ""))[:200], acc, f"https://www.tiktok.com/@{handle}/live",
                           {"user": u, "kind": p["kind"]}, buttons=[("Watch", f"watch:{handle}"), ("Mute", "mute")])
        elif kind == "ended":
            self.loop.create_task(self._mark_ended(acc))
        elif kind == "closed":
            self._flush_users(sess)
            if sess.session_id:
                st = sess.stats
                self.db.update_session(sess.session_id, ended_ts=time.time(), peak_viewers=st.peak,
                                       total_viewers=st.total_viewers, likes=st.likes, diamonds=st.diamonds,
                                       comments=st.comments, gifts=st.gifts)
            if self.sessions.get(handle) is sess:
                self.sessions.pop(handle, None)
                if p.get("ended"):
                    self.loop.create_task(self._mark_ended(acc))
                else:
                    self.check_now(acc["id"], ("live",))
            self.state_changed.emit()

    def _keyword_check(self, acc: dict, p: dict) -> None:
        """Alert when a chat message contains one of the user's keywords (their name, 'collab', a question...)."""
        words = [w.strip().lower() for w in str(self.acc_get(acc, "live.keywords") or "").replace("\n", ",").split(",")]
        words = [w for w in words if w]
        text = (p.get("text") or "").lower()
        if not words or not text:
            return
        hit = next((w for w in words if w in text), None)
        if not hit:
            return
        key = ("kw", hit, acc["handle"])
        if time.time() - self.spot_cooldown.get(key, 0) < float(self.settings.get("live.keyword_cooldown")):
            return
        self.spot_cooldown[key] = time.time()
        u = p.get("user") or {}
        self.emit_event("chat_keyword", f"\"{hit}\" in {self.who(acc)}'s chat",
                        f"{logic.who(u.get('nickname'), u.get('handle') or 'viewer')}: {(p.get('text') or '')[:200]}",
                        acc, f"https://www.tiktok.com/@{acc['handle']}/live", {"keyword": hit, "user": u},
                        buttons=[("Watch", f"watch:{acc['handle']}"), ("Mute", "mute")])

    def mark_moment(self, handle: str, note: str = "") -> float | None:
        """Mark 'now' in a connected live; returns seconds since the broadcast was joined."""
        s = self.sessions.get(handle)
        if not s or not s.connected:
            return None
        ts = s.mark(note)
        return ts - s.stats.started

    # -- recording -----------------------------------------------------------------
    def toggle_recording(self, handle: str) -> None:
        async def _go():
            if handle in self.recorders:
                await self._stop_recording(handle)
                return
            s = self.sessions.get(handle)
            if not s:
                acc = self.db.account(handle=handle)
                if not acc:
                    return
                await self._connect(acc)
                s = self.sessions[handle]
                for _ in range(40):
                    if s.stream_url:
                        break
                    await asyncio.sleep(0.5)
            if s and s.stream_url:
                await self._start_recording(handle, s.stream_url)
            else:
                log.warning("no stream URL for %s; cannot record", handle)
        self.submit(_go())

    async def _start_recording(self, handle: str, url: str) -> None:
        if handle in self.recorders:
            return
        r = Recorder(paths.find_ffmpeg(self.settings.get("live.ffmpeg_path")), url, self.dp.recordings, handle,
                     self.settings.get("live.record_container"), float(self.settings.get("live.record_max_hours")),
                     float(self.settings.get("live.min_free_gb")), self.settings.get("network.proxy"))
        try:
            await r.start()
        except Exception as e:
            acc = self.db.account(handle=handle)
            self.emit_event("error", f"Could not record {self.who(acc, handle)}", str(e), acc)
            return
        self.recorders[handle] = r
        self.recording_changed.emit(handle, True)
        self.db.add_event("recording_start", f"Recording @{handle}", str(r.ts_path), None, handle)
        self.event_added.emit({"kind": "recording_start"})

        async def _wait():
            await r.wait()
            if self.recorders.get(handle) is r:
                await self._stop_recording(handle)
        self.loop.create_task(_wait())

    async def _stop_recording(self, handle: str) -> None:
        r = self.recorders.pop(handle, None)
        if not r:
            return
        self.recording_changed.emit(handle, False)
        out = await r.stop()
        s = self.sessions.get(handle)
        if s and s.session_id and out:
            self.db.update_session(s.session_id, recording_path=str(out))
        acc = self.db.account(handle=handle)
        if out:
            mb = out.stat().st_size / 1024 ** 2 if out.exists() else 0
            self.emit_event("recording_done", f"Recording of {self.who(acc, handle)} saved",
                       f"{out.name} · {mb:.0f} MB · {logic.human_duration(time.time() - r.started)}"
                       + (f" · stopped: {r.stop_reason}" if r.stop_reason else ""), acc, "", {"file": str(out)},
                       buttons=[("Play", f"openfile:{out}"), ("Show folder", f"openfolder:{out.parent}")])

    # -- maintenance -----------------------------------------------------------------
    async def _housekeeping(self) -> None:
        await asyncio.sleep(60)
        while True:
            try:
                self.db.prune(int(self.settings.get("storage.activity_keep_days")))
                cut_log = time.time() - int(self.settings.get("storage.log_keep_days")) * 86400
                for f in self.dp.logs.glob("*.log*"):
                    if f.stat().st_mtime < cut_log and f.name != self.dp.log_file.name:
                        f.unlink(missing_ok=True)
                cut_cache = time.time() - int(self.settings.get("storage.cache_keep_days")) * 86400
                used = {a.get("avatar_path") for a in self.db.accounts()}
                for f in self.dp.avatars.glob("*"):
                    if str(f) not in used and f.stat().st_mtime < cut_cache:
                        f.unlink(missing_ok=True)
                # videos fetched only for the Browse player: keep two days
                for f in (self.dp.cache / "play").glob("*"):
                    if f.stat().st_mtime < time.time() - 2 * 86400:
                        f.unlink(missing_ok=True)
            except Exception:
                log.exception("housekeeping")
            await asyncio.sleep(6 * 3600)

    async def _digest_loop(self) -> None:
        """Weekly digest on the chosen day and time; one missed while the PC was off is made at start-up."""
        from . import hostjobs
        await asyncio.sleep(45)
        while True:
            try:
                if hostjobs.digest_due(self):
                    files = await self.loop.run_in_executor(None, hostjobs.run_digest, self)
                    log.info("weekly digest: %d file(s)", len(files))
                    if files and self.settings.get("digest.open"):
                        self.toast_action.emit(f"openfile:{files[0]}")
            except Exception:
                log.exception("digest")
            await asyncio.sleep(300)

    async def check_app_update(self, notify: bool = True) -> str:
        from . import updater
        loop = asyncio.get_running_loop()
        try:
            newer, rel = await loop.run_in_executor(None, updater.check, self.settings.get("network.proxy"),
                                                    bool(self.settings.get("updates.app_prerelease")))
        except Exception as e:
            self.app_update_status = f"Could not reach GitHub: {type(e).__name__}"
            self.app_update_state.emit(self.app_update_status)
            return self.app_update_status
        self.db.x("INSERT OR REPLACE INTO meta VALUES('last_app_check', ?)", (str(time.time()),))
        if not newer:
            self.app_update = None
            self.app_update_status = f"You're up to date (v{__import__('tiktokwatch').__version__})" +                 (f" · latest release {rel.tag}" if rel else " · no releases published yet")
            self.app_update_state.emit(self.app_update_status)
            return self.app_update_status
        self.app_update = rel
        self.app_update_status = f"Version {rel.version} is available"
        self.app_update_state.emit(self.app_update_status)
        seen = self.db.one("SELECT value FROM meta WHERE key='notified_version'")
        if notify and (not seen or seen["value"] != rel.version):
            self.db.x("INSERT OR REPLACE INTO meta VALUES('notified_version', ?)", (rel.version,))
            self.emit_event("app_update", f"TikTok Watch {rel.version} is available", (rel.notes or "").strip()[:180],
                            None, rel.html_url, {"version": rel.version},
                            buttons=[("Install and restart", "update:install"), ("What's new", f"open:{rel.html_url}")])
        if self.settings.get("updates.app_auto_install") and not self.recorders:
            await self.install_app_update()
        return self.app_update_status

    async def install_app_update(self) -> str:
        from . import updater
        rel = self.app_update
        if rel is None:
            await self.check_app_update(notify=False)
            rel = self.app_update
            if rel is None:
                return self.app_update_status
        if self.recorders:
            self.app_update_status = "Waiting for recordings to finish before updating"
            self.app_update_state.emit(self.app_update_status)
            return self.app_update_status
        self.app_update_state.emit(f"Installing {rel.version}…")
        loop = asyncio.get_running_loop()
        try:
            msg = await loop.run_in_executor(None, updater.apply, rel, self.settings.get("network.proxy"))
        except Exception as e:
            self.app_update_status = f"Update failed and was rolled back: {e}"
            self.app_update_state.emit(self.app_update_status)
            self.db.add_event("update", "App update failed", str(e)[:300])
            self.event_added.emit({"kind": "update"})
            return self.app_update_status
        self.db.add_event("update", f"Installed TikTok Watch {rel.version}", msg)
        self.app_update_status = f"Installed {rel.version} - restarting"
        self.app_update_state.emit(self.app_update_status)
        self.restart_requested.emit()
        return self.app_update_status

    async def _updater(self) -> None:
        await asyncio.sleep(90)
        while True:
            if self.settings.get("updates.app_check"):
                row = self.db.one("SELECT value FROM meta WHERE key='last_app_check'")
                last = float(row["value"]) if row else 0
                if time.time() - last >= float(self.settings.get("updates.interval_hours")) * 3600:
                    await self.check_app_update()
            if self.settings.get("updates.enabled"):
                last = float(self.db.one("SELECT value FROM meta WHERE key='last_update'")["value"]
                             if self.db.one("SELECT value FROM meta WHERE key='last_update'") else 0)
                if time.time() - last >= float(self.settings.get("updates.interval_hours")) * 3600:
                    await self.run_updates()
            await asyncio.sleep(1800)

    def update_specs(self) -> list[str]:
        specs = []
        if self.settings.get("updates.yt_dlp"):
            specs.append("yt-dlp")
        if self.settings.get("updates.gallery_dl"):
            specs.append("gallery-dl")
        tl = self.settings.get("updates.tiktoklive")
        if tl == "minor":
            specs.append("TikTokLive>=7,<8")
        elif tl == "latest":
            specs.append("TikTokLive")
        return specs

    async def run_updates(self) -> str:
        specs = self.update_specs()
        if not specs:
            return "nothing selected"
        self.busy.emit("Updating tools…")
        py = str(paths.venv_python())
        args = [py, "-m", "pip", "install", "-U", "--disable-pip-version-check", *specs]
        proxy = self.settings.get("network.proxy")
        if proxy:
            args += ["--proxy", proxy]
        code, out, err = await run_proc(args, timeout=900)
        self.db.x("INSERT OR REPLACE INTO meta VALUES('last_update', ?)", (str(time.time()),))
        upgraded = [l.split("Successfully installed", 1)[1].strip() for l in out.splitlines() if "Successfully installed" in l]
        msg = ("Updated: " + ", ".join(upgraded)) if upgraded else ("Up to date" if code == 0 else f"Update failed: {err.strip()[-200:]}")
        self.update_log.append(time.strftime("%Y-%m-%d %H:%M ") + msg)
        self.db.add_event("update", "Tool update check", msg)
        self.event_added.emit({"kind": "update"})
        self.busy.emit("")
        log.info("updates: %s", msg)
        return msg

    # -- status ---------------------------------------------------------------------
    def state(self) -> str:
        if self.paused:
            return "paused"
        if self.offline:
            return "offline"
        if self.settings.get("notify.dnd"):
            return "dnd"
        if self.recorders:
            return "recording"
        if any(a["is_live"] for a in self.db.accounts(enabled_only=True)):
            return "live"
        return "ok"
