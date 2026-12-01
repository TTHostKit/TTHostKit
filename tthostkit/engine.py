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
import os
import threading
import time
from pathlib import Path
from typing import Any, Callable, Coroutine

from PySide6.QtCore import QObject, Signal

from . import logic, paths, plat
from .db import Database
from .live import LiveSession
from .notifier import Notifier
from .recorder import Recorder, safe_name
from .settings import Settings
from .tiktok import Blocked, Hidden, Limited, NotFound, Throttled, TikTokClient, TikTokError, live_proxy_kwargs, run_proc

log = logging.getLogger("tthostkit.engine")


class Gate:
    """Limits how many TikTok requests run at once across every account thread.
    (An asyncio.Semaphore belongs to one loop; this one is shared by all of them.)"""

    def __init__(self, n: int):
        self._sem = threading.BoundedSemaphore(max(1, n))

    async def acquire(self) -> None:
        while not self._sem.acquire(blocking=False):
            await asyncio.sleep(0.05)

    def release(self) -> None:
        self._sem.release()

    async def __aenter__(self) -> "Gate":
        await self.acquire()
        return self

    async def __aexit__(self, *_exc) -> None:
        self.release()


class AccountWorker:
    """One watched account: its own thread and its own asyncio loop. Its checks, its live room
    connection and its recording all run here, so a slow or busy account cannot hold up another."""

    def __init__(self, account_id: int):
        self.account_id = account_id
        self.loop = asyncio.new_event_loop()
        self.thread: threading.Thread | None = None
        self.tasks: list[asyncio.Task] = []
        kinds = ("profile", "posts", "live", "stories", "relations")
        self.wake = {k: asyncio.Event() for k in kinds}
        self.fails = {k: 0 for k in kinds}
        self.next_at = {k: 0.0 for k in kinds}
        self.last_live_true = 0.0
        self.not_live_since = 0.0  # when a check first said "not live" while the account was live (0 = no doubt)


def _seconds(ffmpeg: str, f: Path) -> float:
    """How long a video file plays, or 0 when it cannot be told (ffprobe sits beside ffmpeg)."""
    import subprocess
    probe = Path(ffmpeg).with_name("ffprobe" + plat.EXE)
    try:
        r = subprocess.run([str(probe) if probe.exists() else "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                           capture_output=True, text=True, timeout=60, creationflags=plat.NO_WINDOW, stdin=subprocess.DEVNULL)
        return float((r.stdout or "0").strip() or 0)
    except Exception:  # noqa: BLE001
        return 0.0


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
        self.doing: dict[tuple[int, str], dict] = {}  # what is being done right now: (account, kind) -> {text, read, of, since}
        self._pic_seen: set[str] = set()   # viewers whose picture has been asked for
        self._recent_gifts: dict[str, collections.deque] = {}  # handle -> the latest gifts, for the overlays
        self.overlay = None
        self._pic_lock = threading.Lock()
        self._pic_gate: asyncio.Semaphore | None = None
        self.thread = threading.Thread(target=self._run_loop, name="engine-loop", daemon=True)
        self.paused = False
        self.offline = False
        self.last_error = ""
        self.workers: dict[int, AccountWorker] = {}
        self.sessions: dict[str, LiveSession] = {}
        self.recorders: dict[str, Recorder] = {}
        self.chat_buffers: dict[str, collections.deque] = {}
        self.spot_cooldown: dict[tuple, float] = {}
        self._sem = Gate(int(settings.get("monitor.max_concurrent")))
        self._resume = threading.Event()  # set = running, clear = paused
        self._resume.set()
        self._net_lock = threading.Lock()
        self._rel_gate = Gate(1)  # one follower / following list is read at a time, whatever the account
        self.rel_pause_until = 0.0  # TikTok limited list reads: nobody tries again before this time
        self.limit_until = 0.0      # TikTok refused profile pages: profile checks rest until this time
        self._limit_backoff = 0
        self._rel_backoff = 0
        self._notify_lock = threading.Lock()
        self._stopping = False
        self._started = False
        self._starting: set[str] = set()      # handles whose recording is being started right now
        self._captured: set[str] = set()      # handles whose current live was connected to (it has a saved session)
        self._shared_noted: set[str] = set()  # handles already told about in the log: folder shared with another account
        self._installing = False              # an app update is being installed
        self.update_log: list[str] = []
        self.app_update = None  # updater.Release when a newer version exists
        self.app_update_status = ""

    # -- thread / loop -----------------------------------------------------------
    def _run_loop(self) -> None:
        asyncio.set_event_loop(self.loop)
        self.loop.create_task(self._supervisor())
        self.loop.create_task(self._housekeeping())
        self.loop.create_task(self._updater())
        self.loop.create_task(self._digest_loop())
        self.loop.run_forever()

    def start(self) -> None:
        if not self._started:
            self._started = True
            self._reset_live_state()  # before any check runs
            self.thread.start()
            self._start_overlay()
            self.start_companion()
            # The library that opens live rooms takes about ten seconds to load the first time. Loaded here,
            # a little after start-up and on a thread of its own, the first live of the day connects at once.
            self._warm = threading.Timer(5.0, self._warm_live_library)
            self._warm.daemon = True
            self._warm.start()

    def _warm_live_library(self) -> None:
        if self._stopping:
            return
        try:
            import importlib
            importlib.import_module("TikTokLive")
        except Exception as e:  # noqa: BLE001 - connecting to a live says what is wrong, when it comes to it
            log.debug("loading the live library ahead of time: %s", e)

    def _reset_live_state(self) -> None:
        """At start-up nobody is known to be live and no live is being followed. What an earlier run
        left behind when it was closed or crashed in the middle of a live is put right here, so the
        first check announces a live that is still on, and the old live has an end."""
        try:
            for r in self.db.q("SELECT id, started_ts, chatlog_path FROM live_sessions WHERE ended_ts IS NULL"):
                end = r["started_ts"] or 0.0
                try:  # the chat log was written to until the app stopped
                    f = Path(r["chatlog_path"]) if r["chatlog_path"] else None
                    if f is not None and f.is_file():
                        end = max(end, f.stat().st_mtime)
                except OSError:
                    pass
                self.db.x("UPDATE live_sessions SET ended_ts=? WHERE id=? AND ended_ts IS NULL", (end, r["id"]))
            self.db.x("UPDATE accounts SET is_live=0, room_id=NULL, live_title=NULL "
                      "WHERE is_live!=0 OR room_id IS NOT NULL OR live_title IS NOT NULL")
        except Exception:  # noqa: BLE001 - the app must still start
            log.exception("putting the live state right at start-up")

    def _remove_part_files(self) -> int:
        """Remove half-made files left when the app was closed while a recording was being finished
        (name.part.mp4). The recording itself, the .ts beside it, is complete and stays."""
        n = 0
        try:
            found = [p for p in self.dp.recordings.rglob("*.part.*") if p.is_file() and p.stem.endswith(".part")]
        except OSError:
            return 0
        for f in found:
            try:
                f.unlink()
                n += 1
                log.info("removed a half-made file: %s", f.name)
            except OSError:
                pass
        return n

    # -- the phone companion (phones on the local network that were paired with the code in Settings) ----
    def start_companion(self) -> None:
        """Start, restart or stop the phone app's server to match the settings."""
        old = getattr(self, "companion", None)
        if old is not None:
            old.stop()
        self.companion = None
        if not self.settings.get("companion.enabled"):
            return
        from . import companion
        if not companion.good_token(str(self.settings.get("companion.token") or "")):
            # none yet, or one typed by hand that is short enough to guess: the app makes its own
            self.settings.set("companion.token", companion.new_token())
        if getattr(self, "companion_api", None) is None:
            api = self.companion_api = companion.Api(self.db, self.settings, self.dp, self)
            last = {"t": 0.0}

            def refresh(*_a) -> None:                  # many small changes arrive together: tell phones once
                now = time.time()
                if now - last["t"] > 1.5:
                    last["t"] = now
                    api.push({"type": "refresh"})
            self.event_added.connect(lambda ev: api.push({"type": "event", "kind": (ev or {}).get("kind", ""), "title": (ev or {}).get("title", "")}))
            for sig in (self.live_changed, self.recording_changed, self.accounts_changed, self.state_changed):
                sig.connect(refresh)
        srv = companion.CompanionServer(int(self.settings.get("companion.port")), self.companion_api, str(self.settings.get("companion.token")))
        if srv.start():
            self.companion = srv
        else:
            self.companion_error = srv.error

    # -- overlays and triggers for other tools (this PC only) -------------------------------------------
    def _start_overlay(self) -> None:
        self.overlay = None
        if not self.settings.get("overlay.enabled"):
            return
        from . import cards
        from .overlay import OverlayServer

        def colours() -> tuple[str, str]:
            acc = self._overlay_account()
            a = dict(acc) if acc else {}
            return (cards.colour(self.acc_get(a, "brand.accent"), cards.DEFAULT_ACCENT),
                    cards.colour(self.acc_get(a, "brand.accent2"), cards.DEFAULT_ACCENT2))
        srv = OverlayServer(int(self.settings.get("overlay.port")), self.overlay_state, colours)
        if srv.start():
            self.overlay = srv

    def _overlay_account(self) -> dict | None:
        """The live the overlays show: your own account when it is connected, else any connected live."""
        from .db import normalize_handle
        mine = normalize_handle(self.settings.get("copilot.my_handle") or "")
        handle = mine if mine in self.sessions else next((h for h, x in list(self.sessions.items()) if x.connected), mine)
        return self.db.account(handle=handle) if handle else None

    def overlay_state(self) -> dict:
        from .overlay import state_of
        acc = self._overlay_account()
        handle = acc["handle"] if acc else ""
        sess = self.sessions.get(handle)
        people = sess.stats.people_rows() if sess is not None else []
        a = dict(acc) if acc else {}
        target = int(self.settings.get("copilot.goal_target"))
        return state_of(people, list(self._recent_gifts.get(handle, [])), str(self.settings.get("copilot.goal_kind")), target,
                        int(sess.stats.follows) if sess is not None else 0, handle, int(self.settings.get("overlay.rows")),
                        int(self.settings.get("overlay.gifts"))) | {"live": sess is not None and sess.connected, "host": a.get("nickname") or handle}

    def _gift_seen(self, handle: str, p: dict) -> None:
        """Remember the latest gifts for the overlays, and fire a trigger when a gift reaches a tier."""
        q = self._recent_gifts.get(handle)
        if q is None:
            q = self._recent_gifts[handle] = collections.deque(maxlen=40)
        q.append({"user": p.get("user"), "gift": p.get("gift"), "count": p.get("count", 1), "diamonds": p.get("diamonds", 0)})
        if not self.settings.get("trigger.enabled"):
            return
        from . import hostintel
        from .overlay import trigger_line
        tier = hostintel.tier_of(int(p.get("diamonds") or 0), hostintel.tiers(self.settings.get("trigger.tiers")))
        if not tier:
            return
        line = trigger_line(handle, p.get("user"), p.get("gift"), p.get("count", 1), p.get("diamonds", 0), tier)
        try:
            import json
            folder = self.dp.root / "Triggers"
            folder.mkdir(parents=True, exist_ok=True)
            with open(folder / "events.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(line, ensure_ascii=False) + "\n")
        except OSError as e:
            log.debug("trigger not written: %s", e)
        if getattr(self, "overlay", None) is not None:
            self.overlay.publish(line)

    def submit(self, coro: Coroutine) -> concurrent.futures.Future:
        return asyncio.run_coroutine_threadsafe(coro, self.loop)

    def call(self, fn: Callable, *a) -> None:
        self.loop.call_soon_threadsafe(fn, *a)

    def loop_of(self, handle: str) -> asyncio.AbstractEventLoop:
        """The loop that owns this account's live connection and recording."""
        for owner in (self.sessions.get(handle), self.recorders.get(handle)):
            lp = getattr(owner, "loop", None)
            if lp is not None and lp.is_running():
                return lp
        acc = self.db.account(handle=handle)
        w = self.workers.get(acc["id"]) if acc else None
        return w.loop if w and w.loop.is_running() else self.loop

    def submit_for(self, handle: str, coro: Coroutine) -> concurrent.futures.Future:
        return asyncio.run_coroutine_threadsafe(coro, self.loop_of(handle))

    @staticmethod
    def _spawn(coro: Coroutine) -> asyncio.Task:
        """Start a side job on whichever loop is running the caller."""
        return asyncio.get_running_loop().create_task(coro)

    async def _close_handle(self, handle: str) -> None:
        await self._stop_recording(handle)
        s = self.sessions.pop(handle, None)
        if s:
            await s.stop()

    def _start_worker(self, w: AccountWorker, loops: list[tuple[str, Any, float]]) -> None:
        def run() -> None:
            asyncio.set_event_loop(w.loop)
            for kind, fn, delay in loops:
                w.tasks.append(w.loop.create_task(self._loop_for(w, kind, fn, delay)))
            try:
                w.loop.run_forever()
            finally:
                try:
                    for t in asyncio.all_tasks(w.loop):
                        t.cancel()
                    w.loop.run_until_complete(asyncio.sleep(0.05))
                    w.loop.close()
                except Exception:  # noqa: BLE001 - the thread is ending anyway
                    pass
        w.thread = threading.Thread(target=run, name=f"account-{w.account_id}", daemon=True)
        w.thread.start()

    def _stop_worker(self, w: AccountWorker) -> concurrent.futures.Future | None:
        """Close the account's live connection and recording, then end its thread."""
        async def end() -> None:
            mine = [h for h, o in [*list(self.sessions.items()), *list(self.recorders.items())] if getattr(o, "loop", None) is w.loop]
            for h in dict.fromkeys(mine):
                try:
                    await self._close_handle(h)
                except Exception:
                    log.exception("closing @%s", h)
            for t in w.tasks:
                t.cancel()
            w.loop.call_soon(w.loop.stop)
        if not w.loop.is_running():
            return None
        return asyncio.run_coroutine_threadsafe(end(), w.loop)

    def shutdown(self, timeout: float = 20) -> None:
        if not self._started:
            return
        self._stopping = True
        if getattr(self, "_warm", None) is not None:
            self._warm.cancel()
        if getattr(self, "companion", None) is not None:      # no phone may start a recording while the app is closing
            self.companion.stop()
            self.companion = None
        if getattr(self, "overlay", None) is not None:
            self.overlay.stop()
            self.overlay = None
        futs = [f for f in (self._stop_worker(w) for w in list(self.workers.values())) if f]
        try:
            futs.append(self.submit(self._shutdown()))
            concurrent.futures.wait(futs, timeout)
        except Exception as e:
            log.warning("shutdown: %s", e)
        for w in list(self.workers.values()):
            if w.thread:
                w.thread.join(2)
        self.workers.clear()
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.thread.join(5)
        try:
            self.notifier.flush(3)  # "recording saved" and the like, asked for while stopping
        except Exception:  # noqa: BLE001
            pass

    async def _shutdown(self) -> None:
        # whatever runs on the main loop (a live opened for an account that is not being watched)
        for h in list({**self.sessions, **self.recorders}):
            owner = self.sessions.get(h) or self.recorders.get(h)
            if getattr(owner, "loop", None) in (None, self.loop):
                await self._close_handle(h)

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

    # -- what is happening right now, for the screen ---------------------------------------------------
    def _busy_set(self, acc: dict, kind: str, text: str, read: int = 0, of: int | None = None) -> None:
        cur = self.doing.get((acc["id"], kind))
        self.doing[(acc["id"], kind)] = {"text": text, "read": read, "of": of, "handle": acc["handle"],
                                       "since": cur["since"] if cur else time.time()}
        self.account_updated.emit(acc["id"])
        self.state_changed.emit()

    def _busy_clear(self, acc: dict, kind: str) -> None:
        if self.doing.pop((acc["id"], kind), None) is not None:
            self.account_updated.emit(acc["id"])
            self.state_changed.emit()

    def activity(self) -> list[str]:
        """Plain lines saying what is being done at this moment (longest-running first)."""
        return self.doing_for(None)

    def doing_for(self, account_id: int | None) -> list[str]:
        """What is being done for one account (or for all, with None), one line per job. While a
        list is being read, its own line with the running count stands in for the general one."""
        items = [(k, b) for k, b in sorted(list(self.doing.items()), key=lambda kv: kv[1]["since"])
                 if account_id is None or k[0] == account_id]
        detailed = {k[0] for k, _b in items if k[1].startswith("relations:")}
        return [b["text"] for k, b in items if not (k[1] == "relations" and k[0] in detailed)]

    def relations_state(self, acc: dict, kind: str) -> dict:
        """Where one follower or following list stands:
        {state: reading | off | hidden | offline | limited | waiting, read, of, next (when it is due), last}."""
        aid = acc["id"]
        b = self.doing.get((aid, "relations:" + kind))
        row = self.db.one("SELECT value FROM meta WHERE key=?", (f"relations_done:{aid}",))
        try:
            last = float(row["value"]) if row else 0.0
        except (TypeError, ValueError):
            last = 0.0
        out = {"read": b["read"] if b else 0, "of": acc.get(kind) if isinstance(acc.get(kind), int) else None, "last": last,
               "next": last + float(self.acc_get(acc, "monitor.relations_interval")) if last else 0.0}
        if b:
            out["state"] = "reading"
        elif not self.settings.get("relations.enabled") or not self.acc_get(acc, f"relations.{kind}"):
            out["state"] = "off"
        elif self.db.one("SELECT 1 FROM meta WHERE key=?", (f"relations_hidden:{aid}:{kind}",)):
            out["state"] = "hidden"
        elif self.paused:
            out["state"] = "paused"
        elif self.offline:
            out["state"] = "offline"
        elif time.time() < self.rel_pause_until:
            out["state"], out["next"] = "limited", self.rel_pause_until
        elif (aid, "relations") in self.doing:
            out["state"] = "queued"   # the other list of this account is being read first
        else:
            out["state"] = "waiting"
        return out

    def money(self, acc: dict | None) -> tuple[float, str]:
        """(what one diamond is worth, currency symbol) for this account: its own values if set, else the app's."""
        a = dict(acc) if acc else {}
        return float(self.acc_get(a, "insights.diamond_value")), str(self.acc_get(a, "insights.currency") or "$")

    def set_paused(self, paused: bool) -> None:
        self.paused = paused
        if paused:
            self._resume.clear()
        else:
            self._resume.set()
        self.state_changed.emit()

    def check_now(self, account_id: int | None = None, what: tuple[str, ...] = ("profile", "posts", "live", "stories")) -> None:  # lists sync on their own timer
        for aid, w in list(self.workers.items()):
            if (account_id is None or aid == account_id) and w.loop.is_running():
                def _wake(w=w):
                    for k in what:
                        w.fails[k] = 0
                        w.wake[k].set()
                w.loop.call_soon_threadsafe(_wake)

    def emit_event(self, kind: str, title: str, body: str = "", acc: dict | None = None, url: str = "",
              data: dict | None = None, image: str = "", image_url: str = "",
              buttons: list[tuple[str, str]] | None = None, notify: bool = True) -> None:
        eid = self.db.add_event(kind, title, body, acc["id"] if acc else None, acc["handle"] if acc else None, url, data)
        sent = ""
        if notify:
            with self._notify_lock:  # events arrive from every account thread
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
                if self._stopping:
                    return
                for aid in list(self.workers):
                    if aid not in accs:
                        self._stop_worker(self.workers.pop(aid))
                    elif (any(t.done() for t in list(self.workers[aid].tasks))
                          and accs[aid]["handle"] not in self.sessions and accs[aid]["handle"] not in self.recorders):
                        # (never while that account is live or being recorded: starting again closes both, and a
                        # recording matters more than a check that has stopped. It is done once the live is over.)
                        # one of its checks ended (the account was switched off and on again in a moment):
                        # the account gets a new thread with every check running
                        log.warning("a check of account %s had stopped; starting its checks again", aid)
                        self._stop_worker(self.workers.pop(aid))
                stagger = float(self.settings.get("monitor.stagger"))
                for i, aid in enumerate(a for a in accs if a not in self.workers):
                    w = AccountWorker(aid)
                    self.workers[aid] = w
                    delay = i * stagger
                    loops = []
                    for kind, fn in (("live", self.check_live), ("profile", self.check_profile), ("posts", self.check_posts),
                                     ("stories", self.check_stories), ("relations", self.check_relations)):
                        loops.append((kind, fn, delay))
                        delay += 1.5
                    self._start_worker(w, loops)
            except Exception:
                log.exception("supervisor")
            await asyncio.sleep(3)

    async def _wait(self, w: AccountWorker, kind: str, delay: float) -> None:
        w.next_at[kind] = time.time() + delay
        try:
            await asyncio.wait_for(w.wake[kind].wait(), delay)
        except asyncio.TimeoutError:
            pass
        w.wake[kind].clear()

    def _relations_due_in(self, acc: dict) -> float:
        """Seconds until this account's lists are due again. Lists are big, so a restart must not
        re-read them all at once: the time of the last full read is remembered."""
        row = self.db.one("SELECT value FROM meta WHERE key=?", (f"relations_done:{acc['id']}",))
        try:
            last = float(row["value"]) if row else 0.0
        except (TypeError, ValueError):
            last = 0.0
        return max(0.0, last + float(self.acc_get(acc, "monitor.relations_interval")) - time.time())

    def _relations_throttled(self, why: str) -> None:
        with self._net_lock:
            if time.time() < self.rel_pause_until:
                return
            self._rel_backoff = min(self._rel_backoff + 1, 4)
            pause = 900 * 2 ** (self._rel_backoff - 1)  # 15 min, 30 min, 1 h, 2 h
            self.rel_pause_until = time.time() + pause
        log.warning("TikTok is limiting follower / following list reads; trying again at %s (%s)",
                    time.strftime("%H:%M", time.localtime(self.rel_pause_until)), why)
        self.state_changed.emit()

    async def _loop_for(self, w: AccountWorker, kind: str, fn, first_delay: float) -> None:
        """One kind of check for one account, for as long as the account is watched. Whatever goes
        wrong inside (the database refusing a write because the disk is full, say) is logged and the
        check starts again a minute later: it never stops for good."""
        while True:
            try:
                await self._loop_body(w, kind, fn, first_delay)
                return  # the account was removed or switched off
            except asyncio.CancelledError:
                raise
            except Exception:
                log.exception("%s check of account %s stopped unexpectedly; starting it again in a minute", kind, w.account_id)
            first_delay = 0.0
            await asyncio.sleep(60)

    async def _loop_body(self, w: AccountWorker, kind: str, fn, first_delay: float) -> None:
        await asyncio.sleep(first_delay)
        if kind == "relations":
            acc = self.db.account(w.account_id)
            due = self._relations_due_in(acc) if acc else 0.0
            if due > 0:
                await self._wait(w, kind, due)  # the Sync button wakes it early
        while True:
            while not self._resume.is_set():  # paused
                await asyncio.sleep(0.5)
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
                        async with self._rel_gate:
                            wait = self.rel_pause_until - time.time()
                            if wait > 0:
                                raise Throttled("waiting")
                            self._busy_set(acc, "relations", f"Reading @{acc['handle']}'s follower lists")
                            try:
                                got = await fn(acc)
                            finally:
                                self._busy_clear(acc, "relations")
                            await asyncio.sleep(float(self.settings.get("relations.page_delay")) * 2)
                        self._rel_backoff = 0
                        if got is False:
                            # TikTok handed over nothing although the profile counts followers: try again in
                            # half an hour instead of calling the list read and waiting a whole day
                            log.info("@%s lists: nothing came back; trying again in 30 minutes", acc["handle"])
                            await self._wait(w, kind, 1800.0 + 20 * (w.account_id % 9))
                            continue
                        self.db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (f"relations_done:{acc['id']}", str(time.time())))
                    else:
                        if kind == "profile" and time.time() < self.limit_until:
                            raise Limited("resting")
                        async with self._sem:
                            if self.offline and kind != "live":
                                raise Blocked("offline")
                            if kind != "live":  # the live check runs every few seconds: saying so would only flicker
                                self._busy_set(acc, kind, f"Checking @{acc['handle']}'s {kind}")
                            try:
                                await fn(acc)
                            finally:
                                self._busy_clear(acc, kind)
                        if kind == "profile":
                            self._limit_backoff = 0  # profile pages are being served again
                    w.fails[kind] = 0
                except asyncio.CancelledError:
                    raise
                except NotFound as e:
                    ok = False
                    w.fails[kind] += 1
                    self.db.update_account(acc["id"], last_error=str(e), fail_count=w.fails[kind])
                except Limited as e:
                    # TikTok is refusing these pages for now. Every account's profile check rests, for longer
                    # each time it happens again; one line in the log instead of an error per account.
                    with self._net_lock:
                        if time.time() >= self.limit_until:
                            self._limit_backoff = min(self._limit_backoff + 1, 4)
                            self.limit_until = time.time() + 900 * 2 ** (self._limit_backoff - 1)  # 15 min .. 2 h
                            log.warning("TikTok is limiting %s checks; resting them until %s (%s)", kind,
                                        time.strftime("%H:%M", time.localtime(self.limit_until)), e)
                            self.state_changed.emit()
                    self.db.update_account(acc["id"], last_error="TikTok is limiting checks for now; next try "
                                           + time.strftime("%H:%M", time.localtime(self.limit_until)))
                    self.account_updated.emit(acc["id"])
                    await self._wait(w, kind, max(60.0, self.limit_until - time.time()) + 15 * (w.account_id % 9))
                    continue
                except Throttled as e:
                    # not this account's fault and not an error: every list read waits, then tries again
                    if str(e) != "waiting":
                        self._relations_throttled(str(e))
                    self.account_updated.emit(acc["id"])
                    await self._wait(w, kind, max(30.0, self.rel_pause_until - time.time()) + 20 * (w.account_id % 9))
                    continue
                except Blocked as e:
                    ok = False
                    await self._note_offline(str(e))
                except Exception as e:
                    ok = False
                    if logic.is_network_error(e) or self.offline:  # tools like yt-dlp fail in their own words when offline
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
                    if "account is private" in str(e).lower():
                        # the owner made the account private: say so once, plainly, and keep checking quietly
                        if "private" not in (acc.get("last_error") or ""):
                            log.info("@%s is private now; %s cannot be read", acc["handle"], kind)
                        self.db.update_account(acc["id"], last_error=f"@{acc['handle']} is private now")
                        self.account_updated.emit(acc["id"])
                        await self._wait(w, kind, float(self.acc_get(acc, f"monitor.{kind}_interval")))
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
                if kind == "live" and w.not_live_since:
                    # a check said "not live": look again once the grace period is over, not a whole interval later
                    left = w.not_live_since + float(self.settings.get("live.end_grace")) - time.time()
                    delay = min(delay, max(1.0, left + 1.0))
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
        with self._net_lock:  # several account threads can notice at the same moment
            if ok or self.offline:
                return
            self.offline = True
            self.last_error = why
        log.warning("network offline / TikTok unreachable (%s)", why)
        self.state_changed.emit()
        self.submit(self._offline_probe())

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

    def want_viewer_pic(self, user: dict | None) -> None:
        """Save a gifter's picture while TikTok's link to it still works (the links expire in days).
        Each person once, a few at a time; safe to call from any thread and for every gift."""
        u = user if isinstance(user, dict) else {}
        uid, url = str(u.get("id") or ""), str(u.get("avatar") or "")
        if not uid or not url.startswith("http"):
            return
        with self._pic_lock:
            if uid in self._pic_seen:
                return
            if len(self._pic_seen) >= 20000:
                self._pic_seen.clear()  # start the list again; a picture already saved is not fetched twice
            self._pic_seen.add(uid)
        dest = self.dp.viewer_pic(uid)
        if dest.exists():
            return
        if self.loop.is_running():  # not in tests or screenshot runs
            self.submit(self._fetch_viewer_pic(url, dest))

    def fetch_viewer_pics(self, users: list[dict], wait: float = 5.0) -> None:
        """Fetch the pictures of a few people now (the top gifters of a card being made) and wait
        briefly for them. People whose link has expired simply stay without a picture."""
        if not self.loop.is_running():
            return
        futs = []
        for u in users:
            uid, url = str(u.get("id") or ""), str(u.get("avatar") or "")
            if uid and url.startswith("http") and not self.dp.viewer_pic(uid).exists():
                futs.append(self.submit(self._fetch_viewer_pic(url, self.dp.viewer_pic(uid))))
        if futs:
            concurrent.futures.wait(futs, timeout=wait)

    async def _fetch_viewer_pic(self, url: str, dest: Path) -> None:
        if self._pic_gate is None:
            self._pic_gate = asyncio.Semaphore(3)
        async with self._pic_gate:
            try:
                await self.client().download_file(url, dest)
            except Exception as e:  # noqa: BLE001 - a missing picture is drawn as an initial
                log.debug("viewer picture: %s", e)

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
        if baseline and not listed:
            # nothing came back the first time: that is no list of "existing posts" to compare with,
            # so the first listing that has posts becomes it
            self.db.update_account(acc["id"], last_posts_ts=time.time())
            return
        if not baseline and fresh:
            # a post that only slid into the listing because a newer one was deleted is recorded, not announced
            row = self.db.one("SELECT MAX(created_ts) m FROM posts WHERE account_id=? AND COALESCE(kind,'')!='story'", (acc["id"],))
            fresh, slid = logic.split_new(fresh, row["m"] if row else None)
            for p in slid:
                self.db.add_post(acc["id"], p, True)
        for p in fresh:
            self.db.add_post(acc["id"], p, baseline)
        no_thumb = {r["id"] for r in self.db.q("SELECT id FROM posts WHERE account_id=? AND COALESCE(thumb_path,'')=''",
                                               (acc["id"],))}
        for p in listed:
            if p.get("thumb_url") and p["id"] in no_thumb:
                self._spawn(self._fetch_thumb(acc["id"], p))
        now = time.time()
        self.db.update_account(acc["id"], last_posts_ts=now, posts_baselined=1)
        self._sample_posts(acc, listed, now)
        if baseline:
            self.db.add_event("baseline", f"{self.who(acc)}: {len(fresh)} existing posts recorded",
                              "Existing posts recorded silently; only newer posts will alert.", acc["id"], acc["handle"])
            self.event_added.emit({"kind": "baseline"})
            if self.acc_get(acc, "posts.download_baseline"):
                for p in fresh:
                    self._spawn(self._download(acc, p, notify=False))
            return
        for p in sorted(fresh, key=lambda x: x.get("created_ts") or 0):
            word = "photo post" if p["kind"] == "photo" else "video"
            self.emit_event("new_post", f"{self.who(acc)} posted a new {word}", (p.get("title") or "")[:200], acc,
                       p["url"], {"post_id": p["id"]}, image=acc.get("avatar_path") or "", image_url=p.get("thumb_url", ""),
                       buttons=[("Open", f"open:{p['url']}"), ("Mute", "mute")])
            if self.acc_get(acc, "posts.auto_download"):
                self._spawn(self._download(acc, p))

    async def check_relations(self, acc: dict) -> bool:
        """Cache the follower and following lists locally, up to the configured cap.
        Returns False when TikTok handed over nothing for a list the profile says is not empty."""
        for _ in range(24):  # a new account has no ids until its first profile check
            if acc.get("sec_uid"):
                break
            await asyncio.sleep(5)
            acc = self.db.account(acc["id"]) or acc
        if not acc.get("sec_uid"):
            return False
        cap = int(self.acc_get(acc, "relations.cap"))
        delay = float(self.settings.get("relations.page_delay"))
        empty = False
        for kind in ("followers", "following"):
            if not self.acc_get(acc, f"relations.{kind}"):
                continue
            first = self.db.relation_counts(acc["id"], kind)["total"] == 0
            flag = f"relations_hidden:{acc['id']}:{kind}"
            got = {"new": 0}

            want = min(cap, acc[kind]) if isinstance(acc.get(kind), int) else None
            word = "followers" if kind == "followers" else "following list"
            self._busy_set(acc, "relations:" + kind, f"Reading @{acc['handle']}'s {word}", 0, want)

            def keep(page: list[dict], aid=acc["id"], kind=kind, got=got, acc=acc, want=want, word=word) -> None:
                # saved page by page, so a long read that is interrupted keeps what it reached
                got["new"] += self.db.merge_relations(aid, kind, page, complete=False)[0]
                got["read"] = got.get("read", 0) + len(page)
                self._busy_set(acc, "relations:" + kind, f"Reading @{acc['handle']}'s {word} · {got['read']:,}"
                               + (f" of {want:,}" if want else ""), got["read"], want)  # also redraws the list as it grows
            try:
                users, complete = await self.client().list_relations(acc["handle"], acc["sec_uid"], kind, cap, delay,
                                                                     self._sem, keep)
            except Hidden:
                self.db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (flag, str(time.time())))
                log.info("@%s keeps their %s list private", acc["handle"], kind)
                continue
            finally:
                self._busy_clear(acc, "relations:" + kind)
            if not users and isinstance(acc.get(kind), int) and acc[kind] > 0:
                empty = True
            self.db.x("DELETE FROM meta WHERE key=?", (flag,))
            # TikTok often hands out only part of a big list, and a different part each time. Unless
            # the read covers (nearly) everyone the profile counts, nobody can be called "gone".
            claimed = acc.get(kind)
            whole = complete and (not isinstance(claimed, int) or len(users) >= claimed * 0.97 - 5)
            if complete and not whole:
                log.info("@%s %s list: TikTok gave %d of %d, so nobody is marked as gone", acc["handle"], kind,
                         len(users), claimed)
                # (people marked gone by an earlier whole read stay marked: a part of the list cannot say
                # they are back, and anyone who is in this part is un-marked when it is stored below)
            removed = self.db.merge_relations(acc["id"], kind, users, whole)[1]
            added = got["new"]
            log.info("@%s %s list: %d read, %d new, %d gone%s", acc["handle"], kind, len(users), added, removed,
                     "" if complete else f" (stopped at the cap of {cap})")
            if not first and (added or removed):
                word = "followers" if kind == "followers" else "accounts followed"
                bits = ([f"{added} new"] if added else []) + ([f"{removed} gone"] if removed else [])
                self.emit_event("relations_change", f"{self.who(acc)}: {word} changed", ", ".join(bits), acc,
                                data={"kind": kind, "added": added, "removed": removed}, notify=False)
        self.account_updated.emit(acc["id"])
        return not empty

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
                self._spawn(self._fetch_thumb(acc["id"], s))
        self.db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (flag, str(time.time())))
        auto = self.acc_get(acc, "stories.auto_download")
        for s in fresh:
            if not first:
                self.emit_event("new_story", f"{self.who(acc)} added to their story", s["title"] if s["title"] != "Story" else "",
                                acc, s["url"], {"post_id": s["id"]}, image=acc.get("avatar_path") or "",
                                image_url=s.get("thumb_url", ""), buttons=[("Open", f"open:{s['url']}"), ("Mute", "mute")])
            if auto:
                self._spawn(self._download(acc, s, notify=False))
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
                w.not_live_since = 0.0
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
            # one "not live" answer can be wrong: the first one is only noted, and the live is ended
            # when a check after the grace period still says so (the loop comes back just after it)
            grace = float(self.settings.get("live.end_grace"))
            if w and not w.not_live_since:
                w.not_live_since = now
            if not w or grace <= 0 or now - w.not_live_since >= grace:
                await self._mark_ended(acc)

    async def _mark_ended(self, acc: dict) -> None:
        handle = acc["handle"]
        acc = self.db.account(acc["id"]) or acc
        if not acc["is_live"]:
            return
        dur = time.time() - (acc.get("live_since") or time.time())
        self.db.update_account(acc["id"], is_live=0, room_id=None, live_title=None)
        w = self.workers.get(acc["id"])
        if w:
            w.not_live_since = 0.0
        captured = handle in self._captured  # this live was connected to, so there is something to sum up
        self._captured.discard(handle)
        self.live_changed.emit(acc["id"], False)
        s = self.sessions.pop(handle, None)
        if s:
            await s.stop()
        await self._stop_recording(handle)
        self.emit_event("live_end", f"{self.who(acc)}'s live ended", f"Lasted {logic.human_duration(dur)}", acc,
                   f"https://www.tiktok.com/@{handle}")
        if not captured:
            return  # a live that was never connected to has no numbers: the last captured live is not summed up again
        if self.settings.get("reports.number_alerts"):
            self.loop.run_in_executor(None, self._number_alerts, dict(acc))
        if self.settings.get("postlive.digest"):
            self.loop.run_in_executor(None, self._post_live_digest, dict(acc))

    def _post_live_digest(self, acc: dict) -> None:
        """After a live: its top moments, drop-offs, new top gifters and a few suggestions, as a file and a note."""
        try:
            from . import hostdata, hostintel
            from .recorder import safe_name
            s = self.settings
            bl = hostdata.broadcasts(self.db, acc["id"], 60)
            if not bl:
                return
            d = hostintel.live_digest(bl[-1], bl[:-1], int(s.get("postlive.moments")), int(s.get("postlive.drops")),
                                      int(s.get("postlive.supporters")), float(s.get("postlive.drop_pct")))
            folder = self.dp.exports / safe_name(acc["handle"])
            folder.mkdir(parents=True, exist_ok=True)
            f = folder / f"{safe_name(acc['handle'])}_after_live_{time.strftime('%Y-%m-%d_%H-%M', time.localtime(d['start']))}.txt"
            f.write_text(hostintel.digest_text(d, self.who(acc)), encoding="utf-8")
            body = d["headline"] + (" · " + d["actions"][0] if d["actions"] else "")
            self.emit_event("postlive", f"After the live · {self.who(acc)}", body[:300], acc, data={"file": str(f)},
                            buttons=[("Open", f"openfile:{f}")])
        except Exception:  # noqa: BLE001 - a digest must never disturb monitoring
            log.exception("digest after the live of %s", acc.get("handle"))

    def _number_alerts(self, acc: dict) -> None:
        """After a live: say so if it was a record, far below usual, or brought a top gifter back."""
        try:
            from . import hostdata, views
            for n in views.notable(hostdata.broadcasts(self.db, acc["id"], 40)):
                self.emit_event(n["kind"], f"{self.who(acc)}: {n['title']}", n["body"], acc)
        except Exception:  # noqa: BLE001 - an alert must never disturb monitoring
            log.exception("number alerts for %s", acc.get("handle"))

    def connect_live(self, handle: str) -> concurrent.futures.Future:
        async def _go():
            acc = self.db.account(handle=handle)
            if acc and handle not in self.sessions:
                await self._connect(acc)
        return self.submit_for(handle, _go())

    def disconnect_live(self, handle: str) -> None:
        async def _go():
            s = self.sessions.pop(handle, None)
            if s:
                await s.stop()
        self.submit_for(handle, _go())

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
        sess.loop = asyncio.get_running_loop()  # type: ignore[attr-defined]  # the thread that owns this room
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
        fresh = [(uid, u.get("handle", ""), u.get("nickname", ""), u.get("avatar", ""))
                 for uid, u in list(sess.users_seen.items()) if uid and uid not in done]
        if fresh:
            self.db.cache_users(fresh)  # one write for the whole batch; a busy room adds hundreds at a time
            done.update(r[0] for r in fresh)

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
            self._captured.add(handle)
            self.db.update_account(acc["id"], room_id=p["room_id"], live_title=p["title"])
            fresh = self.db.account(acc["id"])
            if fresh and not fresh["is_live"]:
                now = time.time()
                self.db.update_account(acc["id"], is_live=1, live_since=now)
                w = self.workers.get(acc["id"])
                if w:
                    w.last_live_true = now
                    w.not_live_since = 0.0
                self.live_changed.emit(acc["id"], True)
            if self.acc_get(acc, "live.auto_record") and handle not in self.recorders and p.get("stream_url"):
                self._spawn(self._start_recording(handle, p["stream_url"]))
            self.account_updated.emit(acc["id"])
        elif kind in ("comment", "gift", "social", "join"):
            buf.append((kind, p))
            if kind == "comment":
                self._keyword_check(acc, p)
            elif kind == "gift":
                self.want_viewer_pic(p.get("user"))  # gifters' pictures go on the thank-you cards
                self._gift_seen(handle, p)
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
            self._spawn(self._mark_ended(acc))
        elif kind == "closed":
            self._flush_users(sess)
            if sess.session_id:
                st = sess.stats
                self.db.update_session(sess.session_id, ended_ts=time.time(), peak_viewers=st.peak,
                                       total_viewers=st.total_viewers, likes=st.likes, diamonds=st.diamonds,
                                       comments=st.comments, gifts=st.gifts)
            if self.chat_buffers.get(handle) is buf:  # this connection's latest chat lines: not kept once it is over
                self.chat_buffers.pop(handle, None)   # (a new connection to the same account has its own)
            if self.sessions.get(handle) is sess:
                self.sessions.pop(handle, None)
                if p.get("ended"):
                    self._spawn(self._mark_ended(acc))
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
            await self._begin_recording(handle)
        self.submit_for(handle, _go())

    def start_recording(self, handle: str) -> None:
        """Record this live. Does nothing when it is already being recorded or the recording is just
        starting (so a "Record" button never stops a recording that started by itself)."""
        async def _go():
            if handle in self.recorders or handle in self._starting:
                return
            await self._begin_recording(handle)
        self.submit_for(handle, _go())

    async def _begin_recording(self, handle: str) -> None:
        s = self.sessions.get(handle)
        if not s:
            acc = self.db.account(handle=handle)
            if not acc:
                return
            await self._connect(acc)
            s = self.sessions[handle]
        for _ in range(40):  # a room that is still being joined has no stream address yet
            if s.stream_url or s.connected or handle in self.recorders:
                break
            await asyncio.sleep(0.5)
        if s and s.stream_url:
            await self._start_recording(handle, s.stream_url)
        else:
            log.warning("no stream URL for %s; cannot record", handle)

    async def _start_recording(self, handle: str, url: str) -> None:
        if handle in self.recorders or handle in self._starting:
            return
        self._starting.add(handle)  # taken before the first wait, so two requests cannot both start ffmpeg
        try:
            owner = self.db.account(handle=handle) or {}
            r = Recorder(paths.find_ffmpeg(self.settings.get("live.ffmpeg_path")), url, self.dp.recordings, handle,
                         self.settings.get("live.record_container"), float(self.acc_get(owner, "live.record_max_hours")),
                         float(self.settings.get("live.min_free_gb")), self.settings.get("network.proxy"))
            try:
                await r.start()
            except Exception as e:
                acc = self.db.account(handle=handle)
                self.emit_event("error", f"Could not record {self.who(acc, handle)}", str(e), acc)
                return
            r.loop = asyncio.get_running_loop()  # type: ignore[attr-defined]
            self.recorders[handle] = r
        finally:
            self._starting.discard(handle)
        self.recording_changed.emit(handle, True)
        acc = self.db.account(handle=handle)  # tied to the account, so it goes when the account is removed
        self.db.add_event("recording_start", f"Recording @{handle}", str(r.ts_path), acc["id"] if acc else None, handle)
        self.event_added.emit({"kind": "recording_start"})

        async def _wait():
            await r.wait()
            if self.recorders.get(handle) is r:
                alone = not r.stop_reason  # ffmpeg ended by itself: the stream broke off, nobody asked it to stop
                await self._stop_recording(handle)
                if alone:
                    await self._resume_recording(handle, time.time() - r.started)
        self._spawn(_wait())

    REC_RESTARTS = 5  # how often a recording that broke off is started again before giving up

    async def _resume_recording(self, handle: str, ran: float) -> None:
        """A recording ended although the live goes on: carry on in a new file, after a short pause.
        Tried a few times in a row, each after a longer pause; a part that ran for ten minutes or
        more counts as working, and the count starts again."""
        s = self.sessions.get(handle)
        acc = self.db.account(handle=handle)
        if self._stopping or s is None or s.ended or not acc or not acc["is_live"]:
            return  # (a room that closed and is joined again starts its recording itself)
        if not self.acc_get(acc, "live.auto_record"):
            return
        n = 0 if ran >= 600 else int(getattr(s, "rec_restarts", 0))
        if n >= self.REC_RESTARTS:
            log.warning("the recording of @%s broke off %d times in a row; not starting it again for this live", handle, n)
            return
        s.rec_restarts = n + 1  # type: ignore[attr-defined]
        pause = min(5.0 * 2 ** n, 60.0)  # 5 s, 10 s, 20 s, 40 s, 60 s
        log.info("the recording of @%s broke off while the live goes on; starting a new part in %.0f s", handle, pause)
        await asyncio.sleep(pause)
        if (self._stopping or self.sessions.get(handle) is not s or not s.connected or s.ended
                or handle in self.recorders or not s.stream_url):
            return
        await self._start_recording(handle, s.stream_url)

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
            self._after_recording(handle, acc, out)

    def _after_recording(self, handle: str, acc: dict | None, out: Path) -> None:
        """Once a recording is saved: make it smaller if that is switched on for the account, then keep
        only the newest few if a limit is set. Both run off the account's own thread, so checks carry on."""
        a = acc or {}
        from . import shrink
        todo = shrink.plan(str(self.acc_get(a, "live.shrink")), int(self.acc_get(a, "live.shrink_quality")),
                           str(self.acc_get(a, "live.shrink_side")), str(self.settings.get("live.shrink_codec")))
        keep = int(self.acc_get(a, "live.record_keep"))

        def work() -> None:
            try:
                if todo:
                    self._shrink_file(handle, acc, out, todo)
                if keep > 0:
                    self._keep_newest(handle, out.parent, keep)
            except Exception:  # noqa: BLE001 - never let tidying up break monitoring
                log.exception("after recording %s", handle)
        threading.Thread(target=work, name=f"after-recording-{handle}", daemon=True).start()

    _shrink_lock = threading.Lock()  # one recording is encoded at a time, so the PC stays usable

    def _shrink_file(self, handle: str, acc: dict | None, out: Path, todo: dict) -> bool:
        """Encode `out` again, smaller, and put the result in its place. True when it was replaced."""
        import subprocess
        from . import shrink
        ffmpeg = paths.find_ffmpeg(self.settings.get("live.ffmpeg_path"))
        tmp = shrink.temp_path(out)
        with self._shrink_lock:
            if not out.exists():
                return False
            before = out.stat().st_size
            if acc:
                self._busy_set(acc, "shrink", "Making the recording smaller")
            log.info("shrinking %s (%s)", out.name, todo)
            try:
                # below-normal priority: the encode yields to everything else on the PC
                p = subprocess.run(shrink.ffmpeg_args(ffmpeg, out, tmp, todo["crf"], todo["side"], todo["codec"]), capture_output=True,
                                   text=True, errors="replace", timeout=12 * 3600, creationflags=plat.NO_WINDOW | plat.BELOW_NORMAL, stdin=subprocess.DEVNULL)
                after = tmp.stat().st_size if tmp.exists() else 0
                ok = p.returncode == 0 and shrink.worth_keeping(before, after, _seconds(ffmpeg, out), _seconds(ffmpeg, tmp))
                if ok:
                    for _try in range(5):  # the file may be open in the player for a moment
                        try:
                            os.replace(tmp, out)
                            break
                        except OSError:
                            time.sleep(3)
                    else:
                        ok = False
                if not ok:
                    log.info("shrink of %s not kept (code %s, %s -> %s bytes) %s", out.name, p.returncode, before, after, (p.stderr or "").strip()[-200:])
            except Exception as e:  # noqa: BLE001 - the original recording is untouched on any failure
                log.warning("shrink of %s failed: %s", out.name, e)
                ok, after = False, 0
            finally:
                try:
                    if tmp.exists():
                        tmp.unlink()
                except OSError:
                    pass
                if acc:
                    self._busy_clear(acc, "shrink")
        if ok:
            self.emit_event("recording_done", f"Recording of {self.who(acc, handle)} made smaller", f"{out.name} · {shrink.saved_text(before, after)}",
                            acc, "", {"file": str(out)}, notify=False)
        return ok

    def _keep_newest(self, handle: str, folder: Path, keep: int) -> int:
        """Send the account's oldest recordings to the Recycle Bin so only the newest `keep` remain."""
        from PySide6.QtCore import QFile
        from . import shrink
        if paths.shares_folder(handle, [a["handle"] for a in self.db.accounts()]):
            # jane and jane_ record into one folder: "the newest few" of one would remove the other's
            if handle not in self._shared_noted:
                self._shared_noted.add(handle)
                log.warning("@%s shares its recordings folder with another account, so older recordings are not removed "
                            "automatically for it", handle)
            return 0
        busy = self.recorders.get(handle)
        files = [(p, p.stat().st_mtime) for p in folder.iterdir() if p.is_file() and (busy is None or p != busy.ts_path)]
        gone = 0
        for p in shrink.beyond_newest(files, keep):
            if QFile.moveToTrash(str(p)):
                gone += 1
                self.db.x("UPDATE live_sessions SET recording_path=NULL WHERE recording_path=?", (str(p),))
        if gone:
            log.info("%s: %d older recording(s) moved to the Recycle Bin (keeping the newest %d)", handle, gone, keep)
        return gone

    # -- maintenance -----------------------------------------------------------------
    async def _housekeeping(self) -> None:
        try:  # at once, before any recording of this run can be finishing
            self._remove_part_files()
        except Exception:  # noqa: BLE001
            log.exception("tidying half-made recordings")
        await asyncio.sleep(60)
        try:  # smaller copies an earlier run was still making when it closed
            from . import shrink
            if not self._shrink_lock.locked():
                for f in shrink.leftovers(self.dp.recordings):
                    try:
                        if f.is_file():
                            f.unlink()
                            log.info("removed a half-made file: %s", f.name)
                    except OSError as e:
                        log.debug("could not remove %s: %s", f.name, e)
        except Exception:  # noqa: BLE001
            log.exception("tidying half-made recordings")
        while True:
            try:
                self.db.prune(int(self.settings.get("storage.activity_keep_days")))
                if self.settings.get("storage.auto_clean"):
                    self.auto_clean()
                cut_log = time.time() - int(self.settings.get("storage.log_keep_days")) * 86400
                for f in self.dp.logs.glob("*.log*"):
                    try:
                        if f.is_file() and f.stat().st_mtime < cut_log and f.name != self.dp.log_file.name:
                            f.unlink(missing_ok=True)
                    except OSError:
                        pass  # one file that cannot be removed must not stop the rest
                cut_cache = time.time() - int(self.settings.get("storage.cache_keep_days")) * 86400
                used = {a.get("avatar_path") for a in self.db.accounts()}
                for f in self.dp.avatars.glob("*"):
                    try:  # files only: the folder of gifters' pictures in here is kept
                        if f.is_file() and str(f) not in used and f.stat().st_mtime < cut_cache:
                            f.unlink(missing_ok=True)
                    except OSError:
                        pass
                # videos fetched only for the Browse player: keep two days
                for f in (self.dp.cache / "play").glob("*"):
                    try:
                        if f.is_file() and f.stat().st_mtime < time.time() - 2 * 86400:
                            f.unlink(missing_ok=True)
                    except OSError:
                        pass
            except Exception:
                log.exception("housekeeping")
            await asyncio.sleep(6 * 3600)

    def busy_files(self) -> set[str]:
        """Files being written right now: clean-up never touches them."""
        busy = {str(r.ts_path) for r in list(self.recorders.values())}
        busy |= {str(s.chatlog) for s in list(self.sessions.values()) if getattr(s, "chatlog", None)}
        return busy

    def auto_clean(self) -> dict:
        """Apply the automatic clean-up rules from Settings. Returns what was removed."""
        from PySide6.QtCore import QFile

        from . import cleanup
        days, max_gb = cleanup.rules_from_settings(self.settings)
        pl = cleanup.plan(self.dp, self.db, days, max_recordings_gb=max_gb, busy=self.busy_files())
        done = cleanup.apply(pl, self.db, QFile.moveToTrash)
        if done["files"] or done["rows"]:
            log.info("clean-up: %d file(s), %s, %d database row(s) removed", done["files"],
                     cleanup.fmt_size(done["bytes"]), done["rows"])
            self.db.add_event("cleanup", "Automatic clean-up",
                              f"{done['files']} files ({cleanup.fmt_size(done['bytes'])}) to the Recycle Bin, "
                              f"{done['rows']} old entries removed")
            self.event_added.emit({"kind": "cleanup"})
        return done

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
                if self.settings.get("reports.monthly_auto") and hostjobs.monthly_due(self):
                    files = await self.loop.run_in_executor(None, hostjobs.run_monthly, self)
                    log.info("monthly report: %d file(s)", len(files))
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
            self.app_update_status = f"You're up to date (v{__import__('tthostkit').__version__})" +                 (f" · latest release {rel.tag}" if rel else " · no releases published yet")
            self.app_update_state.emit(self.app_update_status)
            return self.app_update_status
        self.app_update = rel
        self.app_update_status = f"Version {rel.version} is available"
        self.app_update_state.emit(self.app_update_status)
        seen = self.db.one("SELECT value FROM meta WHERE key='notified_version'")
        if notify and (not seen or seen["value"] != rel.version):
            self.db.x("INSERT OR REPLACE INTO meta VALUES('notified_version', ?)", (rel.version,))
            self.emit_event("app_update", f"TT HostKit {rel.version} is available", (rel.notes or "").strip()[:180],
                            None, rel.html_url, {"version": rel.version},
                            buttons=[("Install and restart", "update:install"), ("What's new", f"open:{rel.html_url}")])
        if self.settings.get("updates.app_auto_install") and not self.recorders:
            if updater.failed_version() == rel.version:
                # this version was installed, could not start, and was undone: do not go round again by itself.
                # "Install and restart" still works for anyone who wants to try it.
                log.info("version %s could not start last time; it is not installed again automatically", rel.version)
            else:
                await self.install_app_update()
        return self.app_update_status

    async def install_app_update(self) -> str:
        if self._installing:  # asked twice (the button, while the automatic install runs): once is enough
            log.info("an update is already being installed; the second request is ignored")
            return self.app_update_status
        self._installing = True
        try:
            return await self._install_app_update()
        finally:
            self._installing = False

    async def _install_app_update(self) -> str:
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
        self.db.add_event("update", f"Installed TT HostKit {rel.version}", msg)
        self.app_update_status = f"Installed {rel.version} - restarting"
        self.app_update_state.emit(self.app_update_status)
        self.restart_requested.emit()
        return self.app_update_status

    async def _updater(self) -> None:
        await asyncio.sleep(90)
        while True:
            try:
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
            except asyncio.CancelledError:
                raise
            except Exception:  # one failed round (the database busy, the disk full) must not end the checks for good
                log.exception("update check")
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
        try:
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
        finally:
            self.busy.emit("")  # whatever happened, the "Updating tools…" note goes away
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
