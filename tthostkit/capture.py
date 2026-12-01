"""Capturing the app for posts: where a capture is saved and what it is called. No Qt here.

Screenshots (and later recordings and cards) go under <data>/Screenshots, one folder per account,
or "app" when the capture is not about one account."""
from __future__ import annotations

import time
from pathlib import Path
from typing import Callable

GENERAL = "app"  # the folder for captures that are not about one account


def folder_name(handle: str | None) -> str:
    """A safe folder name for an account's captures."""
    keep = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in (handle or "").lstrip("@"))
    return keep.strip("._")[:80] or GENERAL


def shot_path(root: str | Path, handle: str | None, when: float | None = None, what: str = "",
              ext: str = "png", exists: Callable[[Path], bool] | None = None) -> Path:
    """<root>/<account>/<account>[_<what>]_<date>_<time>.<ext>; a number is added rather than
    overwrite a capture taken in the same second."""
    exists = exists or (lambda p: p.exists())
    name = folder_name(handle)
    part = "".join(ch if ch.isalnum() else "_" for ch in what.lower()).strip("_")
    stem = "_".join(x for x in (name, part, time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(when))) if x)
    folder = Path(root) / name
    p = folder / f"{stem}.{ext}"
    n = 2
    while exists(p):
        p = folder / f"{stem}_{n}.{ext}"
        n += 1
    return p


# -- recording: sound kept in step with the picture -------------------------------------------
def silence_needed(elapsed: float, rate: int, written: int, incoming: int, slack: float = 0.1) -> int:
    """How many silent frames to write before a block of `incoming` frames that arrived
    `elapsed` seconds after the recording began, when `written` frames are in the file so far.

    Windows hands over nothing at all while the PC is silent, so without this the sound track
    would be shorter than the picture and drift ahead of it. Small timing jitter (under `slack`
    seconds) is left alone so ordinary blocks are never padded."""
    due = int(elapsed * rate) - incoming  # where this block starts on the recording's clock
    gap = due - written
    return gap if gap > int(slack * rate) else 0


def even(n: int) -> int:
    """n rounded up to an even number (video sizes must be even)."""
    return n + n % 2


def crop_rect(video: tuple[int, int], client: tuple[int, int], panel: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    """Where a panel sits in a recorded window frame, as (x, y, w, h) with even sizes.

    video: the recorded frame's size (it includes the window's title bar and borders).
    client: the size of the window's own content, in the same device pixels.
    panel: the panel's (x, y, w, h) inside that content, in device pixels."""
    vw, vh = video
    cw, ch = client
    side = max(0, (vw - cw) // 2)          # left, right and bottom borders are the same width
    top = max(0, vh - ch - side)           # what is left above is the title bar
    x, y, w, h = panel
    x, y = min(max(0, x + side), max(0, vw - 2)), min(max(0, y + top), max(0, vh - 2))
    w, h = max(2, min(w, vw - x)), max(2, min(h, vh - y))
    return x, y, w - w % 2, h - h % 2


def mux_args(ffmpeg: str, video: str | Path, audio: str | Path | None, out: str | Path, audio_offset: float = 0.0,
             size: tuple[int, int] | None = None, crop: tuple[int, int, int, int] | None = None,
             stamp: str | Path | None = None) -> list[str]:
    """ffmpeg arguments that join the recorded picture and sound into the finished MP4.

    audio_offset: seconds the sound track started after the picture (negative: before it).
    crop: keep only this (x, y, w, h) of the picture (one panel of the window).
    size: fit the picture inside this frame with bars (1080x1920 for TikTok); None keeps it as recorded.
    stamp: a picture (the brand strip) to place along the bottom. Without `size` it must be as wide
    as the picture after cropping, rounded up to an even number (see even())."""
    args = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(video)]
    if audio:
        args += ["-itsoffset", f"{audio_offset:.3f}", "-i", str(audio)]
    if stamp:
        args += ["-i", str(stamp)]
    steps = []
    if crop:
        steps.append("crop={2}:{3}:{0}:{1}".format(*crop))
    if size:
        w, h = size
        steps.append(f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black,setsar=1")
    elif stamp or crop:
        steps.append("pad=ceil(iw/2)*2:ceil(ih/2)*2")
    if stamp:
        si = 2 if audio else 1
        if size:  # a fixed frame: the strip sits along its bottom edge
            chain = ",".join(steps)
            graph = f"[0:v]{chain}[v];[{si}:v]scale={size[0]}:-2[s];[v][s]overlay=0:H-h[out]"
        else:     # as recorded: the strip (made as wide as the picture) is added under it, covering nothing
            chain = ",".join(steps) or "null"
            graph = f"[0:v]{chain}[v];[v][{si}:v]vstack,pad=ceil(iw/2)*2:ceil(ih/2)*2[out]"
        args += ["-filter_complex", graph, "-map", "[out]"]
    elif steps:
        args += ["-vf", ",".join(steps), "-map", "0:v:0"]
    else:
        args += ["-map", "0:v:0"]
    if audio:
        args += ["-map", "1:a:0"]
    if steps or stamp:
        args += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
    else:
        args += ["-c:v", "copy"]
    if audio:
        args += ["-c:a", "aac", "-b:a", "160k", "-shortest"]
    args += ["-movflags", "+faststart", str(out)]
    return args


def last_seconds_args(ffmpeg: str, recording: str | Path, seconds: float, out: str | Path) -> list[str]:
    """ffmpeg arguments that copy the last `seconds` of a recording (which may still be growing)
    into its own MP4, without re-encoding."""
    return [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-sseof", f"-{max(1.0, float(seconds)):.1f}", "-i", str(recording),
            "-c", "copy", "-avoid_negative_ts", "make_zero", "-movflags", "+faststart", str(out)]
