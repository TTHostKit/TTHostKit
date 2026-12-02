"""A clip cut from a recording with captions burned in.

The captions are the saved CHAT of that stretch of the live (and its gifts, as highlighted lines).
They are not what was said: the app has no speech-to-text and none is added here.

How it works: the chat of the stretch is written to an .ass subtitle file (a style with a position
inside TikTok's safe zones, a size and an optional background box), and ffmpeg's `subtitles` filter
draws it onto a 9:16 picture while cutting. ffmpeg is always run with a list of arguments, never a
shell line; the subtitle file's path is escaped for the filter, which has its own two levels of
quoting (a drive colon, spaces, quotes, brackets and commas all need care on Windows).

No Qt here. `run` is meant for a worker thread: it reports progress and can be cancelled."""
from __future__ import annotations

import logging
import os
import subprocess
import tempfile
import threading
import time
import unicodedata
from pathlib import Path
from typing import Any, Callable

from . import cards, plat
from .insights import _name
from .i18n import tr, N_

log = logging.getLogger("tthostkit.clips")

W, H = cards.SIZES["9x16"]
POSITIONS = ("top", "middle", "bottom")
SIZES = {"small": 40, "medium": 52, "large": 66}
MAX_CLIP_S = 600.0
GIFT_COLOUR = "F5B544"       # RRGGBB; the same gold the app uses for gifts
NOT_SPEECH = N_("Captions are the chat, not what was said. TT HostKit does not turn speech into text.")
NO_FILTER = N_("This copy of ffmpeg cannot burn in captions (it was built without the 'subtitles' filter). "
               "Install a full build of ffmpeg, or choose one in Settings → Live → ffmpeg.")
CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0


# -- text ---------------------------------------------------------------------------------------
def clean_text(text: Any, keep_emoji: bool = False, limit: int = 140) -> str:
    """A chat line made safe to draw: control characters removed, line breaks closed up, and (unless
    `keep_emoji`) emoji and pictographs removed, because most fonts lack them and ffmpeg would draw
    empty boxes. Cut to `limit` characters with "…"."""
    out = []
    for ch in str(text or ""):
        cat = unicodedata.category(ch)
        o = ord(ch)
        if ch in "\r\n\t":
            out.append(" ")
        elif cat in ("Cc", "Cf", "Cs", "Co", "Cn"):
            continue                                         # control, format (joiners, direction marks), unassigned
        elif not keep_emoji and (cat == "So" or 0xFE00 <= o <= 0xFE0F or 0x1F000 <= o <= 0x1FAFF or cat == "Sk"
                                 or 0xE0020 <= o <= 0xE007F or o == 0x20E3):
            continue
        else:
            out.append(ch)
    s = " ".join("".join(out).split())
    return s if len(s) <= limit else s[:limit - 1].rstrip() + "…"


def ass_escape(text: str) -> str:
    """Text as an .ass dialogue line takes it: no override blocks can be opened by a viewer's message.
    A backslash becomes a slash (the format has no way to write one), braces become brackets."""
    return str(text).replace("\\", "/").replace("{", "(").replace("}", ")").replace("\n", " ").replace("\r", " ")


def ass_time(seconds: float) -> str:
    cs = int(round(max(0.0, seconds) * 100))
    return f"{cs // 360000}:{cs % 360000 // 6000:02d}:{cs % 6000 // 100:02d}.{cs % 100:02d}"


def cues(events: list[dict], start_ts: float, end_ts: float, hold: float = 4.0, gifts: bool = True,
         keep_emoji: bool = False, kept_out: Callable[[Any, Any], bool] | None = None) -> list[dict]:
    """The captions of a stretch of a live: [{"t0", "t1" (seconds into the clip), "text", "kind"}] for the
    comments (and gifts) written from `start_ts` up to `end_ts`, oldest first. A line that is empty once
    cleaned is left out, and so is anyone on the list of people who are not stored."""
    out = []
    length = max(0.0, end_ts - start_ts)
    for e in events:
        ts = e.get("ts")
        if not isinstance(ts, (int, float)) or ts < start_ts or ts >= end_ts:
            continue
        t = e.get("t")
        if t not in ("comment", "gift") or (t == "gift" and not gifts):
            continue
        u = e.get("user") if isinstance(e.get("user"), dict) else {}
        if kept_out is not None and kept_out(u.get("id"), u.get("handle")):
            continue
        h, nick = _name(u)
        name = clean_text(nick, keep_emoji, 28) or (("@" + h) if h else tr("viewer"))  # i18n: stands in a caption for a viewer with no readable name
        if t == "comment":
            body = clean_text(e.get("text"), keep_emoji)
            if not body:
                continue
            text = f"{name}: {body}"
        else:
            n = int(e.get("count") or 1)
            gift = clean_text(e.get('gift'), keep_emoji, 40)
            # i18n: a caption burned into a clip when a gift arrives: "Maya sent Rose x5"
            text = ((tr("{name} sent {gift} x{count}", name=name, gift=gift, count=n) if n > 1 else tr("{name} sent {gift}", name=name, gift=gift)) if gift
                    else (tr("{name} sent a gift x{count}", name=name, count=n) if n > 1 else tr("{name} sent a gift", name=name)))
        t0 = ts - start_ts
        out.append({"t0": t0, "t1": min(length, t0 + max(0.5, hold)), "text": text, "kind": t})
    out.sort(key=lambda c: c["t0"])
    return out


def limit_lines(cs: list[dict], max_lines: int = 3) -> list[dict]:
    """At most `max_lines` captions on screen at once: when another arrives, the oldest one still showing
    ends there. Returns new cue dicts; captions cut to nothing are dropped."""
    max_lines = max(1, int(max_lines))
    out: list[dict] = []
    showing: list[dict] = []
    for c in cs:
        c = dict(c)
        showing = [s for s in showing if s["t1"] > c["t0"]]
        while len(showing) >= max_lines:
            old = min(showing, key=lambda s: s["t0"])
            old["t1"] = c["t0"]
            showing.remove(old)
        showing.append(c)
        out.append(c)
    return [c for c in out if c["t1"] - c["t0"] >= 0.2]


def style(position: str = "bottom", size: str = "medium", box: bool = True) -> dict:
    """Where and how captions are drawn on the 1080x1920 picture, kept inside TikTok's safe zones
    (cards.SAFE_9x16: the parts TikTok covers with its own buttons and caption)."""
    left, top, right, bottom = cards.SAFE_9x16
    position = position if position in POSITIONS else "bottom"
    return {"position": position, "size": size if size in SIZES else "medium", "box": bool(box),
            "font_px": SIZES.get(size, SIZES["medium"]), "align": {"bottom": 2, "middle": 5, "top": 8}[position],
            "margin_l": left + 20, "margin_r": right + 20,
            "margin_v": {"bottom": bottom + 20, "top": top + 20, "middle": 0}[position]}


def font_name() -> str:
    return "Segoe UI" if plat.IS_WIN else "Helvetica Neue" if plat.IS_MAC else "DejaVu Sans"


def ass_text(cs: list[dict], st: dict, font: str = "") -> str:
    """The whole .ass file for these captions and this style."""
    font = font or font_name()
    if st["box"]:   # an opaque box behind each line
        look = f"&H00FFFFFF,&H00FFFFFF,&H99000000,&H99000000,-1,0,0,0,100,100,0,0,3,{max(6, st['font_px'] // 5)},0"
    else:           # white letters with a dark edge and a soft shadow
        look = f"&H00FFFFFF,&H00FFFFFF,&H00000000,&H99000000,-1,0,0,0,100,100,0,0,1,{max(3, st['font_px'] // 14)},2"
    head = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0",
            "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
            "MarginV, Encoding",
            f"Style: Chat,{font.replace(',', ' ')},{st['font_px']},{look},{st['align']},{st['margin_l']},{st['margin_r']},{st['margin_v']},1",
            "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    bgr = GIFT_COLOUR[4:6] + GIFT_COLOUR[2:4] + GIFT_COLOUR[0:2]
    for c in cs:
        text = ass_escape(c["text"])
        if c.get("kind") == "gift":
            text = "{\\c&H" + bgr + "&}" + text
        head.append(f"Dialogue: 0,{ass_time(c['t0'])},{ass_time(c['t1'])},Chat,,0,0,0,,{text}")
    return "\n".join(head) + "\n"


# -- ffmpeg -------------------------------------------------------------------------------------
def filter_path(path: str | Path) -> str:
    """A file path as the value of a filter option inside a -vf filtergraph, with no quoting left to
    chance. Backslashes become forward slashes (ffmpeg accepts them on Windows); then the characters
    that mean something to the option parser (\\ ' :) and to the filtergraph parser (\\ ' [ ] , ;) are
    each escaped, so `C:\\My clips\\it's [1].ass` arrives as exactly that file."""
    s = str(path).replace("\\", "/")
    for ch in ("\\", "'", ":"):          # option level
        s = s.replace(ch, "\\" + ch)
    return "".join("\\" + ch if ch in "\\'[],;" else ch for ch in s)   # filtergraph level


def clip_args(ffmpeg: str, src: str | Path, offset: float, length: float, subs: str | Path | None, out: str | Path) -> list[str]:
    """The ffmpeg arguments for one captioned clip: `length` seconds from `offset` into `src`, scaled to
    fit 1080x1920 and padded so the picture keeps its shape, the subtitle file drawn on top, h264 + aac.
    Progress lines go to standard output. A list for subprocess: no shell is involved."""
    vf = [f"scale={W}:{H}:force_original_aspect_ratio=decrease", f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black", "setsar=1"]
    if subs:
        vf.append(f"subtitles=filename={filter_path(subs)}")
    vf.append("format=yuv420p")
    return [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-ss", f"{max(0.0, offset):.3f}", "-i", str(src),
            "-t", f"{length:.3f}", "-vf", ",".join(vf), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart",
            "-f", "mp4", "-progress", "pipe:1", "-nostats", str(out)]


_FILTER_MEMO: dict[str, bool | None] = {}


def has_subtitles_filter(ffmpeg: str) -> bool | None:
    """Whether this ffmpeg can burn in subtitles. None when ffmpeg could not be run at all.
    Asks ffmpeg once per path (a second or so): call it off the screen's thread."""
    if ffmpeg in _FILTER_MEMO:
        return _FILTER_MEMO[ffmpeg]
    try:
        r = subprocess.run([ffmpeg, "-hide_banner", "-filters"], capture_output=True, timeout=30,
                           creationflags=CREATE_NO_WINDOW, stdin=subprocess.DEVNULL)
        text = r.stdout.decode("utf-8", "replace")
        got: bool | None = any(len(ln.split()) >= 2 and ln.split()[1] == "subtitles" for ln in text.splitlines()) if text.strip() else None
    except (OSError, subprocess.SubprocessError):
        got = None
    if got is not None:
        _FILTER_MEMO[ffmpeg] = got
    return got


def free_path(path: str | Path) -> Path:
    """`path` when nothing is there, else the same name with (2), (3)… so no file is ever overwritten."""
    p = Path(path)
    if not p.exists():
        return p
    for n in range(2, 10000):
        q = p.with_name(f"{p.stem} ({n}){p.suffix}")
        if not q.exists():
            return q
    return p.with_name(f"{p.stem} ({int(time.time())}){p.suffix}")


def clip_name(handle: str, broadcast_start: float, pos: float) -> str:
    from .recorder import safe_name
    s = int(max(0, pos))
    return (f"{safe_name(handle or 'account')}_{time.strftime('%Y-%m-%d', time.localtime(broadcast_start))}_"
            f"{s // 3600:02d}-{s % 3600 // 60:02d}-{s % 60:02d}_captions.mp4")


def pick_part(parts: list[dict], start: float, end: float) -> tuple[dict, float, float, str] | None:
    """The recording a stretch of a live is cut from. parts: [{path, offset, duration}] in broadcast
    seconds (as the replay holds them). Returns (part, start, end, note): the stretch trimmed to the one
    file that holds its beginning, and a sentence when it had to be trimmed. None when no recording
    covers the start."""
    for p in parts:
        a, b = p["offset"], p["offset"] + max(float(p.get("duration") or 0), 0.0)
        if a <= start < b:
            note = ""
            if end > b:
                note = tr("The recording stops before the end you chose, so the clip ends where the recording does.")
            return p, start, min(end, b), note
    return None


class Job:
    """One clip being made. `cancel()` stops it from another thread."""

    def __init__(self) -> None:
        self._cancel = threading.Event()
        self._proc: subprocess.Popen | None = None

    def cancel(self) -> None:
        self._cancel.set()
        p = self._proc
        if p is not None and p.poll() is None:
            try:
                p.terminate()
            except OSError:
                pass

    @property
    def cancelled(self) -> bool:
        return self._cancel.is_set()


def run(ffmpeg: str, src: str | Path, offset: float, length: float, captions: list[dict], st: dict, out: str | Path,
        job: Job | None = None, progress: Callable[[float], Any] | None = None, timeout: float = 3600,
        tmp_root: str | Path | None = None) -> tuple[str, str]:
    """Make the clip. Blocks until it is done: call from a worker thread.

    Writes to a ".part" file beside `out` and renames it when ffmpeg succeeds; `out` itself is never
    overwritten (a free name is chosen). `progress(0..1)` is called as ffmpeg works.
    Returns (path of the clip, "") or ("", what went wrong); ("", "cancelled") after `job.cancel()`."""
    job = job or Job()
    out = free_path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_name(out.stem + ".part.mp4")
    tmp = Path(tempfile.mkdtemp(prefix="tthk_clip_", dir=str(tmp_root) if tmp_root else None))
    subs = None
    err_lines: list[str] = []
    try:
        if captions:
            subs = tmp / "captions.ass"
            subs.write_text(ass_text(captions, st), encoding="utf-8")
        args = clip_args(ffmpeg, src, offset, length, subs, part)
        log.debug("clip: %s", " ".join(args[:8]))
        try:
            proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                                    creationflags=CREATE_NO_WINDOW)
        except OSError as e:
            return "", tr("ffmpeg could not be started: {error}", error=str(e))
        job._proc = proc

        def drain() -> None:
            for raw in proc.stderr:  # type: ignore[union-attr]
                err_lines.append(raw.decode("utf-8", "replace").rstrip())
                del err_lines[:-40]
        threading.Thread(target=drain, name="clip-stderr", daemon=True).start()
        killer = threading.Timer(timeout, proc.kill)
        killer.daemon = True
        killer.start()
        try:
            if job.cancelled:
                proc.terminate()
            for raw in proc.stdout:  # type: ignore[union-attr]
                line = raw.decode("ascii", "replace").strip()
                if line.startswith(("out_time_us=", "out_time_ms=")) and progress is not None and length > 0:
                    try:
                        progress(max(0.0, min(1.0, int(line.split("=", 1)[1]) / 1e6 / length)))
                    except ValueError:
                        pass
            code = proc.wait()
        finally:
            killer.cancel()
        if job.cancelled:
            return "", "cancelled"
        if code != 0 or not part.exists() or part.stat().st_size == 0:
            return "", (next((ln for ln in reversed(err_lines) if ln.strip()), "") or tr("ffmpeg failed"))[-300:]
        out = free_path(out)            # another clip may have taken the name meanwhile
        os.replace(part, out)
        if progress is not None:
            progress(1.0)
        return str(out), ""
    finally:
        for f in (subs, part):
            try:
                if f is not None and f.exists():
                    f.unlink()
            except OSError:
                pass
        try:
            tmp.rmdir()
        except OSError:
            pass
