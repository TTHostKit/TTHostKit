"""The monitoring engine. One asyncio loop on a background thread runs every
network task; results reach the UI through Qt signals (thread-safe).

The class is put together here from parts, one file per job; this file holds what the parts share:
the signals, construction, start and shutdown, the loops' plumbing, events, and the app's state.
    engine_checks.py    account threads and check loops, TikTok's rests, offline
    engine_posts.py     profile, posts, stories, follower lists, downloads
    engine_live.py      live detection, room sessions and what happens in them
    engine_record.py    recording, and the file afterwards
    engine_services.py  phone companion, overlays, tidying up, digest, updates
Every name that used to live in this file can still be imported from it."""
from __future__ import annotations

import asyncio
import collections
import concurrent.futures
import hashlib
import json
import logging
import shutil
import sys
import os
import threading
import time
from pathlib import Path
from typing import Any, Callable, Coroutine

from PySide6.QtCore import QObject, Signal

# (some of these names are used only by the parts now; they stay importable from here, as they always were)
from . import erase, logic, paths, plat, recstatus
from .db import Database
from .live import LiveSession
from .notifier import Notifier
from .recorder import Recorder, safe_name
from .settings import Settings
from .tiktok import Blocked, Hidden, Limited, NotFound, Throttled, TikTokClient, TikTokError, live_proxy_kwargs, run_proc

from .engine_checks import AccountWorker, ChecksMixin, Gate
from .engine_live import LiveMixin
from .engine_posts import PostsMixin
from .engine_record import RecordMixin, _seconds
from .engine_services import ServicesMixin

log = logging.getLogger("tthostkit.engine")


class Engine(QObject, ChecksMixin, PostsMixin, LiveMixin, RecordMixin, ServicesMixin):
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
        # not `self.thread`: that name is QObject.thread(), which Qt and anyone holding an engine may call
        self.loop_thread = threading.Thread(target=self._run_loop, name="engine-loop", daemon=True)
        self.paused = False
        self.browse_until = 0.0  # Browse in use until then: checks other than live wait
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
        from . import schedule
        self.loop.create_task(schedule.reminder_loop(self))  # an alert a few minutes before a planned live
        self.loop.run_forever()

    def start(self) -> None:
        if not self._started:
            self._started = True
            self._reset_live_state()  # before any check runs
            self._restore_backoff()
            recstatus.on_start(self)  # notes how long the app was closed, for the accounts that are recorded
            self.loop_thread.start()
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

    def shutdown(self, timeout: float = 20) -> None:
        if not self._started:
            return
        self._stopping = True
        recstatus.on_stop(self)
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
        self.loop_thread.join(5)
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
    def client(self, acc: dict | None = None) -> TikTokClient:
        """The TikTok client. With an account: its own "Use my sign-in for checks" (off for an account that
        blocked you, so it is never read as you)."""
        cookies = ""
        if self.settings.get("account.use_login") and (acc is None or self.acc_get(acc, "account.use_login")):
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

    def note_browsing(self, active: bool = True) -> None:
        """Browse is being used (a page opened there), or was left. While it is in use, every check but the
        live check waits, so TikTok sees one person browsing and not a tool besides (see account.pause_while_browsing).
        It ends by itself a while after the last page (account.browse_pause_minutes, 15 at first)."""
        was = self.browsing()
        self.browse_until = time.time() + 60 * float(self.settings.get("account.browse_pause_minutes")) if active else 0.0
        if was != self.browsing():
            log.info("browsing: %s", "other checks wait; live checks go on" if not was else "checks go on again")

    def browsing(self) -> bool:
        return time.time() < self.browse_until and bool(self.settings.get("account.pause_while_browsing"))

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
