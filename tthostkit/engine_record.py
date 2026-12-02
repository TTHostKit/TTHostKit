"""The engine, part: recording a live: start, stop, carrying on after a break, and what is done with the
file afterwards (making it smaller, keeping the newest few). Mixed into `Engine` (engine.py)."""
from __future__ import annotations

import asyncio
import logging
import os
import threading
import time
from pathlib import Path

from . import logic, paths, plat, recstatus
from .recorder import Recorder
from .i18n import tr

log = logging.getLogger("tthostkit.engine")  # one name for every part of the engine: log filters match it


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


class RecordMixin:
    """Recording and what follows it: methods of `Engine`."""

    # -- recording -----------------------------------------------------------------
    def toggle_recording(self, handle: str) -> None:
        async def _go():
            if handle in self.recorders:
                recstatus.on_manual_stop(self, handle)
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
                self.emit_event("error", tr("Could not record {who}", who=self.who(acc, handle)), str(e), acc)
                recstatus.on_record_failed(self, handle, str(e))
                if isinstance(e, FileNotFoundError):   # the words are translated, so the cause is told apart from them
                    recstatus.on_ffmpeg_missing(self, handle)
                return
            r.loop = asyncio.get_running_loop()  # type: ignore[attr-defined]
            self.recorders[handle] = r
            recstatus.on_record_start(self, handle, r)
        finally:
            self._starting.discard(handle)
        self.recording_changed.emit(handle, True)
        acc = self.db.account(handle=handle)  # tied to the account, so it goes when the account is removed
        self.db.add_event("recording_start", tr("Recording @{handle}", handle=handle), str(r.ts_path), acc["id"] if acc else None, handle)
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
        recstatus.on_record_stop(self, handle, r, out)
        s = self.sessions.get(handle)
        if s and s.session_id and out:
            self.db.update_session(s.session_id, recording_path=str(out))
        acc = self.db.account(handle=handle)
        if out:
            mb = out.stat().st_size / 1024 ** 2 if out.exists() else 0
            self.emit_event("recording_done", tr("Recording of {who} saved", who=self.who(acc, handle)),
                       tr("{name} · {mb} MB · {duration} · stopped: {reason}", name=out.name, mb=f"{mb:.0f}",
                          duration=logic.human_duration(time.time() - r.started), reason=tr(r.stop_reason)) if r.stop_reason else
                       tr("{name} · {mb} MB · {duration}", name=out.name, mb=f"{mb:.0f}",
                          duration=logic.human_duration(time.time() - r.started)), acc, "", {"file": str(out)},
                       buttons=[(tr("Play"), f"openfile:{out}"), (tr("Show folder"), f"openfolder:{out.parent}")])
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
                self._busy_set(acc, "shrink", tr("Making the recording smaller"))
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
            self.emit_event("recording_done", tr("Recording of {who} made smaller", who=self.who(acc, handle)), f"{out.name} · {shrink.saved_text(before, after)}",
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
        for p in shrink.beyond_newest(files, keep, recstatus.kept_strict(self.db)):  # never one marked "Keep for ever"
            if QFile.moveToTrash(str(p)):
                gone += 1
                self.db.x("UPDATE live_sessions SET recording_path=NULL WHERE recording_path=?", (str(p),))
        if gone:
            log.info("%s: %d older recording(s) moved to the Recycle Bin (keeping the newest %d)", handle, gone, keep)
        return gone
