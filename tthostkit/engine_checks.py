"""The engine, part: one thread per watched account and the loops that run its checks, the rests TikTok
asks for (kept across a restart) and noticing that the network is away. Mixed into `Engine` (engine.py)."""
from __future__ import annotations

import asyncio
import concurrent.futures
import json
import logging
import threading
import time
from typing import Any

from . import logic
from .tiktok import Blocked, Limited, NotFound, Throttled
from .i18n import tr, N_

log = logging.getLogger("tthostkit.engine")  # one name for every part of the engine: log filters match it

# what the screen says while a check runs, and the title of the alert when one kind of check keeps failing
_CHECKING = {"profile": N_("Checking @{handle}'s profile"), "posts": N_("Checking @{handle}'s posts"),
             "stories": N_("Checking @{handle}'s stories"), "": N_("Checking @{handle}'s {kind}")}
_FAILING = {"profile": N_("{who}: profile checks failing"), "posts": N_("{who}: posts checks failing"),
            "live": N_("{who}: live checks failing"), "stories": N_("{who}: stories checks failing"),
            "relations": N_("{who}: relations checks failing"), "": N_("{who}: {kind} checks failing")}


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
        self.usual_starts: list[float] = []  # when its lives of the last weeks began, for checking more often near that time
        self.usual_read = 0.0


class ChecksMixin:
    """Account workers, check loops, back-off and offline handling: methods of `Engine`."""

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
            self._save_backoff()
        log.warning("TikTok is limiting follower / following list reads; trying again at %s (%s)",
                    time.strftime("%H:%M", time.localtime(self.rel_pause_until)), why)
        self.state_changed.emit()

    # What TikTok's refusals have cost so far is remembered across a restart, so that closing and opening
    # the app does not send the checks straight back to a TikTok that asked for a rest.
    def _save_backoff(self) -> None:
        try:
            self.db.x("INSERT OR REPLACE INTO meta VALUES('tiktok_backoff', ?)", (json.dumps(
                {"limit": [self.limit_until, self._limit_backoff], "rel": [self.rel_pause_until, self._rel_backoff]}),))
        except Exception:  # noqa: BLE001 - the rest itself goes on; only a restart would forget it
            log.debug("remembering the rest TikTok asked for", exc_info=True)

    def _restore_backoff(self) -> None:
        """At start-up: go on with a rest that was still running when the app was closed. Only what is
        left of it is waited, a rest that is over changes nothing (and the next refusal starts from the
        shortest rest again), and no rest is ever longer than its own full length from now, so a clock
        that was set back cannot make it endless."""
        try:
            row = self.db.one("SELECT value FROM meta WHERE key='tiktok_backoff'")
            saved = json.loads(row["value"]) if row and row["value"] else {}
            now, out = time.time(), {}
            for name in ("limit", "rel"):
                until, step = saved.get(name) or (0.0, 0)
                until, step = float(until), min(max(int(step), 0), 4)
                if step and now < until:
                    out[name] = (min(until, now + 900 * 2 ** (step - 1)), step)
        except Exception:  # noqa: BLE001 - an unreadable note delays nothing
            log.debug("reading the rest TikTok asked for", exc_info=True)
            return
        if "limit" in out:
            self.limit_until, self._limit_backoff = out["limit"]
            log.info("TikTok asked for a rest before the app was closed; profile checks rest until %s",
                     time.strftime("%H:%M", time.localtime(self.limit_until)))
        if "rel" in out:
            self.rel_pause_until, self._rel_backoff = out["rel"]
            log.info("TikTok asked for a rest before the app was closed; follower list reads rest until %s",
                     time.strftime("%H:%M", time.localtime(self.rel_pause_until)))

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
            while kind != "live" and self.browsing():  # the person is using Browse: only live checks go on
                await asyncio.sleep(2)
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
                            self._busy_set(acc, "relations", tr("Reading @{handle}'s follower lists", handle=acc['handle']))
                            try:
                                got = await fn(acc)
                            finally:
                                self._busy_clear(acc, "relations")
                            await asyncio.sleep(float(self.settings.get("relations.page_delay")) * 2)
                        if self._rel_backoff:
                            self._rel_backoff = 0
                            self._save_backoff()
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
                                self._busy_set(acc, kind, tr(_CHECKING.get(kind, _CHECKING[""]), handle=acc['handle'], kind=kind))
                            try:
                                await fn(acc)
                            finally:
                                self._busy_clear(acc, kind)
                        if kind == "profile" and self._limit_backoff:
                            self._limit_backoff = 0  # profile pages are being served again
                            self._save_backoff()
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
                            self._save_backoff()
                            log.warning("TikTok is limiting %s checks; resting them until %s (%s)", kind,
                                        time.strftime("%H:%M", time.localtime(self.limit_until)), e)
                            self.state_changed.emit()
                    self.db.update_account(acc["id"], last_error=tr("TikTok is limiting checks for now; next try {time}",
                                                                         time=time.strftime("%H:%M", time.localtime(self.limit_until))))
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
                        private = tr("@{handle} is private now", handle=acc['handle'])
                        if "private" not in (acc.get("last_error") or "") and acc.get("last_error") != private:
                            log.info("@%s is private now; %s cannot be read", acc["handle"], kind)
                        self.db.update_account(acc["id"], last_error=private)
                        self.account_updated.emit(acc["id"])
                        await self._wait(w, kind, float(self.acc_get(acc, f"monitor.{kind}_interval")))
                        continue
                    w.fails[kind] += 1
                    msg = f"{kind} check: {type(e).__name__}: {e}"
                    log.warning("@%s %s", acc["handle"], msg)
                    self.db.update_account(acc["id"], last_error=msg[:500], fail_count=w.fails[kind])
                    if w.fails[kind] == int(self.settings.get("monitor.error_alert_after")):
                        self.emit_event("error", tr(_FAILING.get(kind, _FAILING[""]), who=self.who(acc), kind=kind), msg[:300], acc)
                if ok and acc.get("last_error"):
                    self.db.update_account(acc["id"], last_error="", fail_count=0)
                self.account_updated.emit(acc["id"])
                interval = float(self.acc_get(acc, f"monitor.{kind}_interval"))
                if kind == "live" and acc["handle"] in self.sessions and self.sessions[acc["handle"]].connected:
                    interval = max(interval, 300)  # the room connection already tells us
                elif kind == "live" and self.settings.get("monitor.live_fast_near_usual"):
                    interval = logic.live_check_interval(interval, logic.near_usual_start(self._usual_starts(w), time.time()))
                delay = logic.next_delay(interval, float(self.settings.get("monitor.jitter_pct")), w.fails[kind],
                                         float(self.settings.get("monitor.backoff_base")),
                                         float(self.settings.get("monitor.backoff_max")))
                if self.offline:
                    delay = float(self.settings.get("network.offline_retry"))
                if kind == "live" and not ok and w.fails[kind] == 1:
                    delay = min(delay, 15.0)   # one failed look is usually a hiccup: look again at once, not an interval later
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

    def _usual_starts(self, w) -> list[float]:
        """When this account's lives of the last four weeks began (read from the database once an hour)."""
        now = time.time()
        if now - w.usual_read > 3600:
            w.usual_read = now
            try:
                rows = self.db.q("SELECT started_ts FROM live_sessions WHERE account_id=? AND started_ts>?",
                                 (w.account_id, now - 28 * 86400))
                w.usual_starts = [float(r["started_ts"]) for r in rows if r["started_ts"]]
            except Exception:  # noqa: BLE001 - without the history the set interval is used
                w.usual_starts = []
        return w.usual_starts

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
