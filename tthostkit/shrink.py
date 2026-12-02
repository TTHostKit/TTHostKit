"""Making a finished recording smaller, and keeping only the newest few. No Qt here.

TikTok's stream is saved exactly as it arrives, which is quick and loses nothing but is not small.
After a live the recording can be encoded again with a more efficient codec. The level says how
far to go: every step down in size is a step down in sharpness, and "custom" lets the user set the
numbers. The original is only replaced when the new file is complete, about as long, and smaller."""
from __future__ import annotations

from pathlib import Path

from . import i18n
from .i18n import tr

# level -> (quality number, longest side in pixels or 0 to keep the picture's size)
# The quality number is the encoder's CRF for H.265: higher is smaller and softer.
LEVELS = {"light": (26, 0), "balanced": (29, 0), "strong": (32, 0), "smallest": (33, 960)}
CODECS = {"h265": "libx265", "h264": "libx264"}
VIDEO = (".mp4", ".mkv", ".ts")
TEMP_MARK = ".shrinking"


def plan(level: str, quality: int = 29, side: int | str = 0, codec: str = "h265") -> dict | None:
    """What to do for a level: {"crf", "side", "codec"}, or None when shrinking is off.
    quality and side are only used by the "custom" level."""
    level = (level or "off").lower()
    codec = codec if codec in CODECS else "h265"
    if level in LEVELS:
        crf, s = LEVELS[level]
    elif level == "custom":
        crf, s = max(18, min(40, int(quality or 29))), max(0, int(side or 0))
    else:
        return None
    if codec == "h264":
        crf = max(16, crf - 5)  # H.264 needs a lower number for the same look
    return {"crf": crf, "side": s, "codec": codec}


def ffmpeg_args(ffmpeg: str, src: Path, dst: Path, crf: int, side: int = 0, codec: str = "h265") -> list[str]:
    """The command that writes a smaller copy of src to dst. Sound is copied untouched."""
    a = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-map", "0:v:0", "-map", "0:a?",
         "-c:v", CODECS.get(codec, "libx265"), "-preset", "medium", "-crf", str(int(crf))]
    if side:
        # never bigger than the original; the longest side becomes `side`, the other keeps the shape (even numbers)
        a += ["-vf", f"scale='if(gt(iw,ih),min({side},iw),-2)':'if(gt(iw,ih),-2,min({side},ih))'"]
    a += ["-c:a", "copy"]
    if dst.suffix.lower() == ".mp4":
        a += ["-movflags", "+faststart"] + (["-tag:v", "hvc1"] if codec == "h265" else [])  # hvc1: plays in more players
    if dst.suffix.lower() == ".ts":
        a += ["-f", "mpegts"]
    return a + [str(dst)]


def temp_path(src: Path) -> Path:
    """Where the smaller copy is written while it is being made (same folder, same kind of file)."""
    return src.with_name(src.stem + TEMP_MARK + src.suffix)


def worth_keeping(before: int, after: int, seconds_before: float = 0.0, seconds_after: float = 0.0, least: float = 0.05) -> bool:
    """Replace the original only when the new file exists, is at least `least` smaller, and (when both
    lengths are known) is not shorter by more than two seconds or 1%."""
    if after <= 0 or before <= 0 or after > before * (1 - least):
        return False
    if seconds_before > 0 and seconds_after > 0 and seconds_before - seconds_after > max(2.0, seconds_before * 0.01):
        return False
    return True


def saved_text(before: int, after: int) -> str:
    mb = 1024 ** 2
    return tr("{before} MB → {after} MB ({percent}% smaller)", before=i18n.fmt_num(before / mb, 0), after=i18n.fmt_num(after / mb, 0),
              percent=f"{(1 - after / before) * 100:.0f}") if before else ""


def leftovers(folder: Path) -> list[Path]:
    """Half-made smaller copies left by an encode that was cut short (the app closed, the PC slept).
    The recording they were made from is untouched, so they are simply removed."""
    try:
        return [p for p in folder.rglob("*") if p.is_file() and TEMP_MARK + p.suffix == p.name[-len(TEMP_MARK + p.suffix):]]
    except OSError:
        return []


def beyond_newest(files: list[tuple[Path, float]], keep: int, kept=()) -> list[Path]:
    """The recordings to let go so only the newest `keep` remain. files: [(path, when modified)].
    keep 0 or less means no limit. Never chosen: a file still being written, finished (name.part.mp4)
    or shrunk (name.shrinking.mp4), the file such a one is being made from, and a recording marked
    "Keep for ever" (kept: those paths, or anything `in` answers for). A kept recording does not use up
    one of the `keep` places either: marking one must not push another one out."""
    if keep <= 0:
        return []
    marks = (TEMP_MARK + ".", ".part.")
    making = set()
    for p, _t in files:
        low = p.name.lower()
        for m in marks:
            i = low.find(m)
            if i > 0:
                making.add(low[:i])
    done = [(p, t) for p, t in files if p.suffix.lower() in VIDEO and TEMP_MARK not in p.name
            and not any(m in p.name.lower() for m in marks) and p.stem.lower() not in making and p not in kept and str(p) not in kept]
    done.sort(key=lambda x: -x[1])
    return [p for p, _t in done[keep:]]
