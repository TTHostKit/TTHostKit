"""Live recording with ffmpeg: stream copy to .ts (survives crashes), then an
optional remux to mp4/mkv when the recording stops."""
from __future__ import annotations

import asyncio
import logging
import shutil
import time
from pathlib import Path

from .tiktok import CREATE_NO_WINDOW, run_proc

log = logging.getLogger("tiktokwatch.recorder")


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
        self.ts_path = out_dir / safe_name(handle) / f"{safe_name(handle)}_{stamp}.ts"
        self.final_path: Path | None = None
        self.proc: asyncio.subprocess.Process | None = None
        self.started = 0.0
        self.stop_reason = ""
        self._watch: asyncio.Task | None = None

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
            raise FileNotFoundError(f"ffmpeg not found at {self.ffmpeg}")
        self.ts_path.parent.mkdir(parents=True, exist_ok=True)
        args = [self.ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                "-reconnect", "1", "-reconnect_streamed", "1", "-reconnect_delay_max", "10",
                "-rw_timeout", "15000000"]
        if self.proxy.startswith("http"):
            args += ["-http_proxy", self.proxy]
        args += ["-i", self.url, "-c", "copy", "-f", "mpegts", str(self.ts_path)]
        self.proc = await asyncio.create_subprocess_exec(
            *args, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.PIPE, creationflags=CREATE_NO_WINDOW)
        self.started = time.time()
        self._watch = asyncio.ensure_future(self._watchdog())
        log.info("recording %s -> %s", self.handle, self.ts_path)

    async def _watchdog(self) -> None:
        while self.running:
            await asyncio.sleep(10)
            if time.time() - self.started > self.max_seconds:
                self.stop_reason = "maximum length reached"
                await self.stop()
                return
            try:
                if shutil.disk_usage(self.ts_path.parent).free < self.min_free:
                    self.stop_reason = "low disk space"
                    await self.stop()
                    return
            except OSError:
                pass

    async def stop(self) -> Path | None:
        p = self.proc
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
        extra = ["-movflags", "+faststart"] if self.container == "mp4" else []
        code, _o, err = await run_proc([self.ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i",
                                        str(self.ts_path), "-c", "copy", *extra, str(out)], timeout=3600)
        if code == 0 and out.exists() and out.stat().st_size > 0:
            try:
                self.ts_path.unlink()
            except OSError:
                pass
            self.final_path = out
        else:
            log.warning("remux failed (%s); keeping .ts", err.strip()[-200:])
            self.final_path = self.ts_path
        return self.final_path
