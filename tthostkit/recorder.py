"""Live recording with ffmpeg: stream copy to .ts (survives crashes), then an
optional remux to mp4/mkv when the recording stops."""
from __future__ import annotations

import asyncio
import collections
import logging
import os
import shutil
import time
from pathlib import Path

from .i18n import tr, N_
from .tiktok import CREATE_NO_WINDOW, run_proc

log = logging.getLogger("tthostkit.recorder")


def safe_name(s: str) -> str:
    keep = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in s)
    return keep.strip("._")[:80] or "live"


class Recorder:
    def __init__(self, ffmpeg: str, url: str, out_dir: Path, handle: str, container: str = "mp4",
                 max_hours: float = 6.0, min_free_gb: float = 5.0, proxy: str = ""):
        self.ffmpeg = ffmpeg
        self.url = url
        self.out_dir = out_dir
        self.handle = handle
        self.container = container
        self.max_seconds = max_hours * 3600
        self.min_free = min_free_gb * 1024 ** 3
        self.proxy = proxy
        stamp = time.strftime("%Y-%m-%d_%H-%M-%S")
        self.ts_path = self._free(out_dir / safe_name(handle) / f"{safe_name(handle)}_{stamp}.ts")
        self.final_path: Path | None = None
        self.proc: asyncio.subprocess.Process | None = None
        self.started = 0.0
        self.stop_reason = ""
        self.exit_code: int | None = None
        self.last_errors: list[str] = []   # the last lines ffmpeg wrote before it ended
        self.ended_at = 0.0                # when ffmpeg ended (0 while it runs)
        self.ended_alone: bool | None = None   # True when ffmpeg ended by itself, before anybody asked it to stop
        self._watch: asyncio.Task | None = None
        self._errs: asyncio.Task | None = None

    def _free(self, ts: Path) -> Path:
        """A name no earlier recording has: a number is added rather than write over a file
        (two parts of one live can start in the same second)."""
        stem, n, p = ts.stem, 2, ts
        while p.exists() or (self.container != "ts" and p.with_suffix("." + self.container).exists()):
            p = ts.with_name(f"{stem}_{n}.ts")
            n += 1
        return p

    def _part(self) -> Path:
        """Where the finished file is put together before it takes its final name."""
        return self.ts_path.with_name(f"{self.ts_path.stem}.part.{self.container}")

    async def _drain(self, p) -> None:
        """Read what ffmpeg says as it says it (unread, it would fill up and ffmpeg would stall),
        keeping the last lines so a recording that fails has its reason in the log."""
        tail: collections.deque = collections.deque(maxlen=20)
        try:
            while True:
                chunk = await (p.stderr or p.stdout).read(4096)
                if not chunk:
                    break
                for ln in chunk.decode("utf-8", "replace").splitlines():
                    if ln.strip():
                        tail.append(ln.strip()[:300])
                self.last_errors = list(tail)
            code = await p.wait()
            self.ended_at = self.ended_at or time.time()
        except asyncio.CancelledError:
            raise
        except Exception as e:  # noqa: BLE001 - reading the messages must never disturb the recording
            log.debug("ffmpeg messages for %s: %s", self.handle, e)
            return
        self.exit_code = code
        self.last_errors = list(tail)
        if code:
            log.warning("ffmpeg for %s ended with code %s: %s", self.handle, code, " | ".join(tail) or "it said nothing")
        elif tail:
            log.debug("ffmpeg for %s: %s", self.handle, " | ".join(tail))

    @property
    def running(self) -> bool:
        return self.proc is not None and self.proc.returncode is None

    @property
    def size(self) -> int:
        try:
            return self.ts_path.stat().st_size
        except OSError:
            return 0

    async def start(self) -> None:
        if not Path(self.ffmpeg).exists():
            raise FileNotFoundError(tr("ffmpeg not found at {path}", path=self.ffmpeg))
        self.ts_path.parent.mkdir(parents=True, exist_ok=True)
        self.ts_path = self._free(self.ts_path)  # another recording may have taken the name since
        args =[self.ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                "-reconnect", "1", "-reconnect_streamed", "1", "-reconnect_delay_max", "10",
                "-rw_timeout", "15000000"]
        if self.proxy.startswith("http"):
            args += ["-http_proxy", self.proxy]
        args += ["-i", self.url, "-c", "copy", "-f", "mpegts", str(self.ts_path)]
        self.proc = await asyncio.create_subprocess_exec(
            *args, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT, creationflags=CREATE_NO_WINDOW)   # both: a launcher that is not ffmpeg complains on the other one
        self.started = time.time()
        if (self.proc.stderr or self.proc.stdout) is not None:
            self._errs = asyncio.ensure_future(self._drain(self.proc))
        self._watch = asyncio.ensure_future(self._watchdog())
        log.info("recording %s -> %s", self.handle, self.ts_path)

    async def _watchdog(self) -> None:
        while self.running:
            await asyncio.sleep(10)
            if time.time() - self.started > self.max_seconds:
                self.stop_reason = N_("maximum length reached")   # a key (kept with the recording's status): tr() where it is shown
                await self.stop()
                return
            try:
                if shutil.disk_usage(self.ts_path.parent).free < self.min_free:
                    self.stop_reason = N_("low disk space")
                    await self.stop()
                    return
            except OSError:
                pass

    async def stop(self) -> Path | None:
        p = self.proc
        if self.ended_alone is None:  # asked once: a second stop() of the same recording changes nothing
            self.ended_alone = p is not None and p.returncode is not None
        if p is not None and p.returncode is None:
            try:
                p.stdin.write(b"q")
                await p.stdin.drain()
                await asyncio.wait_for(p.wait(), 15)
            except Exception:
                try:
                    p.kill()
                    await p.wait()
                except Exception:
                    pass
        self.ended_at = self.ended_at or time.time()
        if self._watch and self._watch is not asyncio.current_task():
            self._watch.cancel()
        return await self.finalize()

    async def wait(self) -> int:
        if self.proc is None:
            return -1
        return await self.proc.wait()

    async def finalize(self) -> Path | None:
        if self.final_path:
            return self.final_path
        if not self.ts_path.exists() or self.size < 64 * 1024:
            log.warning("recording %s produced no usable file", self.ts_path)
            try:
                self.ts_path.unlink()
            except OSError:
                pass
            return None
        if self.container == "ts":
            self.final_path = self.ts_path
            return self.final_path
        out = self.ts_path.with_suffix("." + self.container)
        part = self._part()  # written under another name: a half-made file must never look like the recording
        extra = ["-movflags", "+faststart"] if self.container == "mp4" else []
        done = False
        try:
            code, _o, err = await run_proc([self.ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i",
                                            str(self.ts_path), "-c", "copy", *extra, str(part)], timeout=3600)
            if code == 0 and part.exists() and part.stat().st_size > 0 and not out.exists():
                try:
                    os.replace(part, out)
                    done = True
                except OSError as e:
                    err = str(e)
        finally:
            if not done:  # also when the app is closing in the middle: the .ts is the recording
                try:
                    part.unlink()
                except OSError:
                    pass
        if done:
            try:
                self.ts_path.unlink()
            except OSError:
                pass
            self.final_path = out
        else:
            log.warning("remux failed (%s); keeping .ts", err.strip()[-200:])
            self.final_path = self.ts_path
        return self.final_path
