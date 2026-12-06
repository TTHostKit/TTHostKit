"""The engine, part: what runs beside the checks: the phone companion, the overlays and triggers, tidying
up, the weekly digest, and updates of the app and its tools. Mixed into `Engine` (engine.py)."""
from __future__ import annotations

import asyncio
import collections
import logging
import time

from . import paths, plat
from .tiktok import run_proc
from .i18n import tr

log = logging.getLogger("tthostkit.engine")  # one name for every part of the engine: log filters match it


class ServicesMixin:
    """Companion, overlay, housekeeping, digest and updates: methods of `Engine`."""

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
        from .overlay import trigger_line, write_trigger
        tier = hostintel.tier_of(int(p.get("diamonds") or 0), hostintel.tiers(self.settings.get("trigger.tiers")))
        if not tier:
            return
        line = trigger_line(handle, p.get("user"), p.get("gift"), p.get("count", 1), p.get("diamonds", 0), tier)
        try:
            write_trigger(self.dp.root, line)   # under the lock erase.py rewrites the file with
        except OSError as e:
            log.debug("trigger not written: %s", e)
        if getattr(self, "overlay", None) is not None:
            self.overlay.publish(line)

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
            self.db.add_event("cleanup", tr("Automatic clean-up"),
                              tr("{files} files ({size}) to the Recycle Bin, {rows} old entries removed", files=done['files'], size=cleanup.fmt_size(done['bytes']), rows=done['rows']))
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
        if plat.PACKAGED:  # the Store copy is updated by the Microsoft Store, and its files are read-only
            self.app_update_status = tr("Updates come from the Microsoft Store")
            self.app_update_state.emit(self.app_update_status)
            return self.app_update_status
        from . import updater
        loop = asyncio.get_running_loop()
        try:
            newer, rel = await loop.run_in_executor(None, updater.check, self.settings.get("network.proxy"),
                                                    bool(self.settings.get("updates.app_prerelease")))
        except Exception as e:
            self.app_update_status = tr("Could not reach GitHub: {error}", error=type(e).__name__)
            self.app_update_state.emit(self.app_update_status)
            return self.app_update_status
        self.db.x("INSERT OR REPLACE INTO meta VALUES('last_app_check', ?)", (str(time.time()),))
        if not newer:
            self.app_update = None
            version = __import__('tthostkit').__version__
            self.app_update_status = (tr("You're up to date (v{version}) · latest release {tag}", version=version, tag=rel.tag) if rel else
                                      tr("You're up to date (v{version}) · no releases published yet", version=version))
            self.app_update_state.emit(self.app_update_status)
            return self.app_update_status
        self.app_update = rel
        self.app_update_status = tr("Version {version} is available", version=rel.version)
        self.app_update_state.emit(self.app_update_status)
        seen = self.db.one("SELECT value FROM meta WHERE key='notified_version'")
        if notify and (not seen or seen["value"] != rel.version):
            self.db.x("INSERT OR REPLACE INTO meta VALUES('notified_version', ?)", (rel.version,))
            self.emit_event("app_update", tr("TT HostKit {version} is available", version=rel.version), (rel.notes or "").strip()[:180],
                            None, rel.html_url, {"version": rel.version},
                            buttons=[(tr("Install and restart"), "update:install"), (tr("What's new"), f"open:{rel.html_url}")])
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
        if plat.PACKAGED:  # the Store copy is updated by the Microsoft Store, and its files are read-only
            return tr("Updates come from the Microsoft Store")
        from . import updater
        rel = self.app_update
        if rel is None:
            await self.check_app_update(notify=False)
            rel = self.app_update
            if rel is None:
                return self.app_update_status
        if self.recorders:
            self.app_update_status = tr("Waiting for recordings to finish before updating")
            self.app_update_state.emit(self.app_update_status)
            return self.app_update_status
        self.app_update_state.emit(tr("Installing {version}…", version=rel.version))
        loop = asyncio.get_running_loop()
        try:
            msg = await loop.run_in_executor(None, updater.apply, rel, self.settings.get("network.proxy"))
        except Exception as e:
            self.app_update_status = tr("Update failed and was rolled back: {error}", error=str(e))
            self.app_update_state.emit(self.app_update_status)
            self.db.add_event("update", tr("App update failed"), str(e)[:300])
            self.event_added.emit({"kind": "update"})
            return self.app_update_status
        self.db.add_event("update", tr("Installed TT HostKit {version}", version=rel.version), msg)
        self.app_update_status = tr("Installed {version} - restarting", version=rel.version)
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
        if plat.PACKAGED:  # the Store copy is updated by the Microsoft Store, and its files are read-only
            return tr("Updates come from the Microsoft Store")
        specs = self.update_specs()
        if not specs:
            return tr("nothing selected")
        self.busy.emit(tr("Updating tools…"))
        try:
            py = str(paths.venv_python())
            args = [py, "-m", "pip", "install", "-U", "--disable-pip-version-check", *specs]
            proxy = self.settings.get("network.proxy")
            if proxy:
                args += ["--proxy", proxy]
            code, out, err = await run_proc(args, timeout=900)
            if code == 0:   # a failed update (a tool busy at that moment, no network) is tried again in 30 minutes
                self.db.x("INSERT OR REPLACE INTO meta VALUES('last_update', ?)", (str(time.time()),))
            upgraded = [l.split("Successfully installed", 1)[1].strip() for l in out.splitlines() if "Successfully installed" in l]
            msg = tr("Updated: {names}", names=", ".join(upgraded)) if upgraded else (tr("Up to date") if code == 0 else tr("Update failed: {err}", err=err.strip()[-200:]))
            self.update_log.append(time.strftime("%Y-%m-%d %H:%M ") + msg)
            self.db.add_event("update", tr("Tool update check"), msg)
            self.event_added.emit({"kind": "update"})
        finally:
            self.busy.emit("")  # whatever happened, the "Updating tools…" note goes away
        log.info("updates: %s", msg)
        return msg
