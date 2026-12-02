"""Make the 30-second advert, in two shapes, with its own soundtrack.

    python scripts/make_video.py            both shapes
    python scripts/make_video.py wide       1920x1080, for the website and GitHub
    python scripts/make_video.py tiktok     1080x1920, for TikTok (kept clear of TikTok's buttons and caption)

Writes docs/promo/tthostkit_promo_wide.mp4, docs/promo/tthostkit_promo_tiktok.mp4 and a poster
picture for each, then copies all four to site/video. Everything is made here: the pictures are the
demo-data screenshots in docs/images (a missing one falls back to another, so new screenshots are picked
up by running this again), the laptop and phone around them are drawn, the motion is drawn frame by frame
and the music is synthesised by this script (no samples, no one else's recording). ffmpeg puts picture and
sound together.

How the picture is built: every frame is a pure function of its number. A scene draws a backdrop, the
devices (flat pictures put into perspective), the cards floating over them, the flying things and the
words; then one finishing pass adds the cut (whip or flash), bloom, grade, vignette and grain. Frames are
drawn on several processor cores and piped to ffmpeg in order.

For checking: ``python scripts/make_video.py stills <folder> [wide|tiktok]`` writes one picture every half
second instead of a video.

TikTok's own furniture covers the top ~220 px, the right ~170 px and the bottom ~440 px of a 1080x1920
video, so in that shape every word sits inside x 64..900, y 230..1480; only backdrop and the edges of
devices go outside it."""
from __future__ import annotations

import math
import os
import random
import shutil
import subprocess
import sys
import time
import wave
from array import array
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "docs" / "images"
OUT = ROOT / "docs" / "promo"
SITE = ROOT / "site" / "video"
FONTS = Path(r"C:\Windows\Fonts")
FPS, SECONDS = 30, 30
DARK, INK, BLUE, ORANGE, CHROME, WHITE = (10, 4, 36), (21, 8, 75), (10, 121, 219), (255, 153, 51), (205, 203, 216), (255, 255, 255)
RED, GREEN, PINK, VIOLET, CYAN = (236, 52, 78), (46, 196, 110), (255, 86, 150), (124, 92, 255), (70, 200, 255)
SIZES = {"wide": (1920, 1080), "tiktok": (1080, 1920)}
SCENES = [("hook", 0.0), ("record", 4.0), ("replay", 8.0), ("gifters", 12.0), ("analytics", 14.0), ("share", 16.0),
          ("phone", 18.0), ("copilot", 20.0), ("langs", 22.0), ("end", 24.0)]
WHIPS = {8.0: (1, 0), 12.0: (-1, 0), 14.0: (0, 1), 16.0: (1, 0), 18.0: (-1, 0), 20.0: (0, -1), 22.0: (1, 0)}   # cut time: direction
FLASHES = {1.5: 0.35, 3.0: 0.30, 3.25: 0.30, 3.5: 0.40, 4.0: 0.55, 24.0: 0.6, 29.0: 0.22}                     # hit time: strength
POSTER_AT = 28.6

# The app's languages by their own names. Pillow here has no text shaper, so only names that draw correctly
# letter by letter are listed (Hindi needs joined letters and is left out); Arabic is given already shaped
# and in drawing order, Urdu's four letters do not join so it is only reversed.
LANGS = [("English", ""), ("ગુજરાતી", "nirmala"), ("नेपाली", "nirmala"), ("\uFE94\uFEF4\uFE91\uFEAE\uFECC\uFEDF\uFE8D", "arabic"),
         ("Español", ""), ("日本語", "yu"), ("Français", ""), ("한국어", "malgun"), ("Português", ""), ("বাংলা", "nirmala"),
         ("Deutsch", ""), ("简体中文", "yahei"), ("Türkçe", ""), ("ไทย", "thai"), ("Русский", ""), ("Tiếng Việt", ""),
         ("\u0648\u062F\u0631\u0627", "arabic"), ("Italiano", ""), ("Bahasa Indonesia", ""), ("Polski", ""), ("Українська", ""),
         ("Nederlands", ""), ("繁體中文", "yahei"), ("Filipino", ""), ("Bahasa Melayu", "")]
FACES = {"black": [("seguibl.ttf", 0), ("segoeuib.ttf", 0)], "bold": [("segoeuib.ttf", 0)], "semi": [("seguisb.ttf", 0), ("segoeui.ttf", 0)],
         "regular": [("segoeui.ttf", 0)], "nirmala": [("Nirmala.ttc", 1), ("NirmalaB.ttf", 0), ("Nirmala.ttf", 0)],
         "arabic": [("segoeuib.ttf", 0)], "yu": [("YuGothB.ttc", 0), ("meiryob.ttc", 0), ("meiryo.ttc", 0)],
         "yahei": [("msyhbd.ttc", 0), ("msyh.ttc", 0)], "malgun": [("malgunbd.ttf", 0), ("malgun.ttf", 0)],
         "thai": [("LEELAWDB.TTF", 0), ("LeelawUI.ttf", 0)]}
CHAT = [("Hana", "this is my favourite live"), ("Gus", "hello from the demo crew"), ("Bo K", "love this!!"), ("Dee Dee", "where are you from?"),
        ("Ivo", "so good"), ("Fay", "play that again"), ("Kai", "hahaha"), ("Lea", "just followed"), ("Ana", "battle time!!"),
        ("Eli", "what time tomorrow?"), ("Cyrus", "you got this"), ("Jun", "one more song")]
GIFTS = [("Gus", "Rose ×10", "heart"), ("Dee Dee", "Galaxy ×1", "star"), ("Hana", "Perfume ×4", "gift"), ("Bo K", "Hat ×1", "gem")]
NAMECOL = [VIOLET, CYAN, GREEN, PINK, ORANGE, (255, 210, 90)]


# ---- small maths ------------------------------------------------------------------------------
def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if x < a else b if x > b else x


def lin(t: float, a: float, b: float) -> float:
    return clamp((t - a) / (b - a))


def lerp(a, b, k: float):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k


def eo(x: float) -> float:
    return 1 - (1 - clamp(x)) ** 3


def eio(x: float) -> float:
    x = clamp(x)
    return x * x * (3 - 2 * x)


def expo(x: float) -> float:
    x = clamp(x)
    return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)


def back(x: float, s: float = 1.9) -> float:
    x = clamp(x) - 1
    return 1 + x * x * ((s + 1) * x + s)


def mixc(a, b, k: float):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def font(size: int, face: str = "bold"):
    for name, index in FACES[face] + ([] if face in ("nirmala", "yu", "yahei", "malgun", "thai", "arabic") else [("arial.ttf", 0)]):
        try:
            return ImageFont.truetype(str(FONTS / name), size, index=index)
        except OSError:
            continue
    return None


# ---- perspective ------------------------------------------------------------------------------
def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        d = m[c][c] or 1e-12
        m[c] = [v / d for v in m[c]]
        for r in range(n):
            if r != c and m[r][c]:
                f = m[r][c]
                m[r] = [v - f * w for v, w in zip(m[r], m[c])]
    return [m[i][n] for i in range(n)]


def _coeffs(quad, sw: float, sh: float) -> list[float]:
    """What Image.transform needs to put a sw x sh picture's corners on the four points of ``quad``."""
    a, b = [], []
    for (x, y), (u, v) in zip(quad, ((0, 0), (sw, 0), (sw, sh), (0, sh))):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return _solve(a, b)


def _alpha(img: Image.Image, a: float):
    if a >= 0.995:
        return img
    return img.getchannel("A").point([int(i * max(0.0, a)) for i in range(256)])


def put(cv: Image.Image, img: Image.Image, x: float, y: float, alpha: float = 1.0) -> None:
    if alpha > 0.004:
        cv.paste(img, (int(round(x)), int(round(y))), _alpha(img, alpha))


def puts(cv: Image.Image, img: Image.Image, cx: float, cy: float, scale: float = 1.0, alpha: float = 1.0, rot: float = 0.0) -> None:
    """A picture centred on a point, at a scale and a small turn."""
    if alpha <= 0.004 or scale <= 0.01:
        return
    if abs(scale - 1) > 0.004:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.Resampling.BICUBIC if scale > 1 else Image.Resampling.LANCZOS)
    if abs(rot) > 0.05:
        img = img.rotate(rot, Image.Resampling.BICUBIC, expand=True)
    put(cv, img, cx - img.width / 2, cy - img.height / 2, alpha)


def warp(cv: Image.Image, img: Image.Image, quad, alpha: float = 1.0) -> None:
    """A flat RGBA picture drawn with its corners on ``quad`` (top-left, top-right, bottom-right, bottom-left)."""
    if alpha <= 0.004:
        return
    w, h = cv.size
    xs, ys = [p[0] for p in quad], [p[1] for p in quad]
    x0, y0, x1, y1 = max(0, int(min(xs)) - 1), max(0, int(min(ys)) - 1), min(w, int(max(xs)) + 2), min(h, int(max(ys)) + 2)
    if x1 <= x0 or y1 <= y0:
        return
    sw, sh = img.size
    d = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1])
    est = max(d(quad[0], quad[1]) / sw, d(quad[3], quad[2]) / sw, d(quad[0], quad[3]) / sh, d(quad[1], quad[2]) / sh)
    img = img.convert("RGBa")
    if est < 0.8:                                           # shrink cleanly first; the transform itself would shimmer
        k = max(0.04, est * 1.12)
        img = img.resize((max(2, int(sw * k)), max(2, int(sh * k))), Image.Resampling.LANCZOS)
        sw, sh = img.size
    co = _coeffs([(x - x0, y - y0) for x, y in quad], sw, sh)
    out = img.transform((x1 - x0, y1 - y0), Image.Transform.PERSPECTIVE, co, Image.Resampling.BICUBIC).convert("RGBA")
    put(cv, out, x0, y0, alpha)


class Plane:
    """A flat sheet in space, seen by a camera straight in front: turn it (yaw, pitch, roll in degrees), size it,
    and ask where points of the sheet land on the picture. Sheet units are the pixels of the device drawn on it,
    measured from its centre; ``lift`` raises a point off the sheet towards the camera."""

    def __init__(self, cx: float, cy: float, scale: float, yaw: float = 0, pitch: float = 0, roll: float = 0, depth: float = 3200):
        self.cx, self.cy, self.scale, self.depth = cx, cy, scale, depth
        y, p, r = math.radians(yaw), math.radians(pitch), math.radians(roll)
        self.t = (math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r))

    @classmethod
    def at(cls, focus, where, scale, yaw=0, pitch=0, roll=0) -> "Plane":
        """A plane placed so that the sheet point ``focus`` lands on the picture point ``where``."""
        pl = cls(0, 0, scale, yaw, pitch, roll)
        x, y = pl.pt(*focus)
        pl.cx, pl.cy = where[0] - x, where[1] - y
        return pl

    def pt(self, x: float, y: float, lift: float = 0.0) -> tuple[float, float]:
        cy_, sy_, cp, sp, cr, sr = self.t
        z = -lift
        x, y = x * cr - y * sr, x * sr + y * cr
        x, z = x * cy_ + z * sy_, -x * sy_ + z * cy_
        y, z = y * cp - z * sp, y * sp + z * cp
        k = self.depth / (self.depth + z) * self.scale
        return self.cx + x * k, self.cy + y * k

    def quad(self, rect, lift: float = 0.0):
        x0, y0, x1, y1 = rect
        return [self.pt(x0, y0, lift), self.pt(x1, y0, lift), self.pt(x1, y1, lift), self.pt(x0, y1, lift)]

    def place(self, cv, img, rect=None, lift: float = 0.0, alpha: float = 1.0, centre=None, size: float = 1.0) -> None:
        if centre is not None:
            w, h = img.width * size / 2, img.height * size / 2
            rect = (centre[0] - w, centre[1] - h, centre[0] + w, centre[1] + h)
        elif rect is None:
            rect = (-img.width / 2, -img.height / 2, img.width / 2, img.height / 2)
        warp(cv, img, self.quad(rect, lift), alpha)


# ---- the soundtrack ---------------------------------------------------------------------------
def make_audio(path: Path) -> dict:
    """Thirty seconds at 120 beats a minute, all arithmetic: a dark opening with three heartbeats and a power-down
    at 1.5 s, three hits and a riser into the drop at 4 s, kick, off-beat bass, plucked arpeggio, chords that duck
    under the kick, a lead from 12 s, a whoosh on every cut, a two-note "ding" when the live is found, a breakdown
    with a snare roll at 22 s, the full band for the end card and one last chord on the beat at 29 s. Echo, a small
    reverb and a limiter that keeps the true peak under -1 dB finish it. Returns the measured peak and loudness."""
    sr = 44100
    n = sr * SECONDS
    rnd = random.Random(7)
    tau, sin, exp = 2 * math.pi, math.sin, math.exp
    main, duck = [[0.0] * n, [0.0] * n], [[0.0] * n, [0.0] * n]
    send, echo = [0.0] * n, [0.0] * n

    def mix(bus, at: float, buf, gain: float = 1.0, pan: float = 0.0, rev: float = 0.0, ech: float = 0.0) -> None:
        s = int(at * sr)
        if s < 0:
            buf, s = buf[-s:], 0
        e = min(n, s + len(buf))
        if e <= s:
            return
        if e - s < len(buf):
            buf = buf[:e - s]
        gl, gr = gain * min(1.0, 1 - pan), gain * min(1.0, 1 + pan)
        bus[0][s:e] = [a + b * gl for a, b in zip(bus[0][s:e], buf)]
        bus[1][s:e] = [a + b * gr for a, b in zip(bus[1][s:e], buf)]
        if rev:
            g = rev * gain
            send[s:e] = [a + b * g for a, b in zip(send[s:e], buf)]
        if ech:
            g = ech * gain
            echo[s:e] = [a + b * g for a, b in zip(echo[s:e], buf)]

    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    noise = lambda k: [rnd.uniform(-1, 1) for _ in range(k)]

    def lp(buf, fc: float):
        a, y, out = 1 - exp(-tau * fc / sr), 0.0, []
        for x in buf:
            y += a * (x - y)
            out.append(y)
        return out

    def hp(buf, fc: float):
        return [x - y for x, y in zip(buf, lp(buf, fc))]

    def env(buf, attack: float, release: float):
        m, a, r = len(buf), max(1, int(attack * sr)), max(1, int(release * sr))
        return [v * min(1.0, k / a, (m - k) / r) for k, v in enumerate(buf)]

    def kick(f0=46.0, sweep=130.0, dec=0.10, dur=0.34, click=0.45):
        out, ph = [], 0.0
        for k in range(int(dur * sr)):
            ph += tau * (f0 + sweep * exp(-k / (0.020 * sr))) / sr
            out.append(sin(ph) * exp(-k / (dec * sr)) + (click * exp(-k / (0.003 * sr)) * sin(tau * 3100 * k / sr) if k < 600 else 0.0))
        return env(out, 0.0005, 0.02)

    def saws(freqs, dur: float):
        steps = [f / sr for f in freqs]
        g = 2.0 / len(steps)
        return [sum((s * k) % 1.0 for s in steps) * g - 1.0 for k in range(int(dur * sr))]

    def chord(notes, dur, cutoff, attack=0.02, release=0.18):
        fs = [hz(m) * d for m in notes for d in (0.9955, 1.0045)]
        return env(lp(lp(saws(fs, dur), cutoff), cutoff), attack, release)

    def bass(m, dur=0.21):
        w, st = tau * hz(m) / sr, hz(m) / sr
        raw = [0.9 * (2 * ((st * k) % 1.0) - 1) + 0.55 * sin(w * k) for k in range(int(dur * sr))]
        return env(lp(raw, 950), 0.004, 0.05)

    def pluck(m, dur=0.30, dec=0.07, bright=2.2):
        w = tau * hz(m) / sr
        return [sin(w * k + bright * exp(-k / (0.035 * sr)) * sin(2 * w * k)) * exp(-k / (dec * sr)) * min(1.0, k / 60) for k in range(int(dur * sr))]

    def lead(m, dur=0.24):
        w, vib = tau * hz(m) / sr, tau * 5.5 / sr
        raw = [sin(w * k + 0.9 * sin(w * k) + 0.004 * k / dur / sr * 0 + 0.25 * sin(vib * k)) + 0.35 * sin(2 * w * k + 0.5 * sin(w * k)) for k in range(int(dur * sr))]
        return env(raw, 0.006, 0.07)

    def bell(m, dur=1.1):
        w = tau * hz(m) / sr
        return [(sin(w * k) * exp(-k / (0.30 * sr)) + 0.45 * sin(2.76 * w * k) * exp(-k / (0.12 * sr)) + 0.25 * sin(5.4 * w * k) * exp(-k / (0.05 * sr)))
                * min(1.0, k / 40) for k in range(int(dur * sr))]

    def hat(dur=0.05, dec=0.012):
        return [v * exp(-k / (dec * sr)) for k, v in enumerate(hp(noise(int(dur * sr)), 7000))]

    def clap():
        m = int(0.22 * sr)
        raw = lp(hp(noise(m), 900), 5200)
        return [v * (exp(-k / (0.045 * sr)) + sum(0.9 * exp(-abs(k - o * sr) / (0.0025 * sr)) for o in (0.0, 0.011, 0.022))) * 0.6 for k, v in enumerate(raw)]

    def snare():
        m = int(0.16 * sr)
        w = tau * 196 / sr
        return [v * exp(-k / (0.05 * sr)) * 0.8 + sin(w * k) * exp(-k / (0.03 * sr)) * 0.6 for k, v in enumerate(hp(noise(m), 1400))]

    def crash(dur=1.7, dec=0.42):
        return [v * exp(-k / (dec * sr)) for k, v in enumerate(hp(noise(int(dur * sr)), 5200))]

    def sweep(dur, f_of, a_of, q=0.5):
        """Noise through a band that moves: f_of(p) is its centre, a_of(p) its level, p running 0..1."""
        m = int(dur * sr)
        low = band = 0.0
        out = []
        for k in range(m):
            p = k / m
            f = 2 * sin(math.pi * min(0.24, f_of(p) / sr))
            low += f * band
            high = rnd.uniform(-1, 1) - low - q * band
            band += f * high
            out.append(band * a_of(p))
        return out

    def boom(dur=1.3, f0=40.0):
        out, ph = [], 0.0
        for k in range(int(dur * sr)):
            ph += tau * (f0 + 50 * exp(-k / (0.05 * sr))) / sr
            out.append(sin(ph) * exp(-k / (0.30 * sr)))
        thump = lp(noise(int(0.4 * sr)), 900)
        return [v + (thump[k] * exp(-k / (0.07 * sr)) * 0.9 if k < len(thump) else 0.0) for k, v in enumerate(out)]

    def tick():
        return [(sin(tau * 2100 * k / sr) * 0.6 + rnd.uniform(-1, 1) * 0.5) * exp(-k / (0.0022 * sr)) for k in range(int(0.02 * sr))]

    Am, F, G, C = (57, 60, 64), (53, 57, 60), (55, 59, 62), (55, 60, 64)
    ROOT_ = {Am: 33, F: 29, G: 31, C: 36}
    TUNE = {F: [72, 0, 77, 76, 0, 72, 69, 0], G: [74, 0, 79, 76, 0, 74, 71, 0], Am: [76, 0, 81, 79, 0, 76, 72, 0], C: [79, 0, 84, 79, 76, 0, 74, 72]}
    bars = [Am, Am, F, G, Am, C, F, G, Am, C, F, G, C, Am, F]                      # one every two seconds
    drop = lambda t: 4.0 <= t < 22.0 or 24.0 <= t < 29.0

    K, HAT, OHAT, CLAP, SNARE, TICK = kick(), hat(), hat(0.28, 0.07), clap(), snare(), tick()
    # the opening: a dark chord, a low drone, three heartbeats under the three words, a clock
    for b in (0, 1):
        mix(main, b * 2.0, chord(Am, 2.2, 700 if b == 0 else 1000, 0.4, 0.5), 0.26, rev=0.4)
    mix(main, 0.0, env([sin(tau * 55 * k / sr) for k in range(int(1.6 * sr))], 0.05, 0.12), 0.07)
    soft = kick(40, 70, 0.14, 0.4, 0.1)
    for t in (0.0, 0.5, 1.0):
        mix(main, t, soft, 0.42)
        mix(main, t + 0.16, soft, 0.20)
    for i in range(6):
        mix(main, i * 0.25, HAT, 0.10, 0.4 if i % 2 else -0.4, rev=0.5)
    # 1.5 s: the live ends. A tone falls away, static crackles, a thud.
    fall, ph = [], 0.0
    for k in range(int(0.7 * sr)):
        ph += tau * (38 + 900 * exp(-k / (0.11 * sr))) / sr
        fall.append((sin(ph) + 0.3 * sin(2 * ph)) * exp(-k / (0.25 * sr)))
    mix(main, 1.5, fall, 0.40, rev=0.5)
    mix(main, 1.5, boom(1.2, 40), 0.36, rev=0.2)
    for i in range(7):
        mix(main, 1.5 + i * 0.035 + rnd.uniform(0, 0.01), [v * (1 if (k // 40) % 2 else 0.2) for k, v in enumerate(noise(int(0.02 * sr)))], 0.22, rnd.uniform(-0.7, 0.7))
    # 3.0 s: "Not. Any. More." Three drums going up, a riser, a short snare roll
    for i, t in enumerate((3.0, 3.25, 3.5)):
        mix(main, t, kick(62 + i * 16, 150, 0.16, 0.4, 0.6), 0.55, rev=0.25)
        mix(main, t, crash(0.5, 0.09), 0.20 + i * 0.05, rev=0.3)
    for t0, dur, lvl in ((2.5, 1.5, 0.42), (22.0, 2.0, 0.46)):
        mix(main, t0, sweep(dur, lambda p: 300 + 9000 * p * p, lambda p: p ** 2.2), lvl, rev=0.3)
        up, ph = [], 0.0
        for k in range(int(dur * sr)):
            p = k / (dur * sr)
            ph += tau * (180 + 1400 * p * p) / sr
            up.append(sin(ph) * p * p)
        mix(main, t0, up, lvl * 0.25, rev=0.4)
    for i in range(4):
        mix(main, 3.5 + i * 0.125, SNARE, 0.32 + i * 0.08, rev=0.2)
    # the band
    for b, ch in enumerate(bars):
        t0 = b * 2.0
        if b >= 2 and b != 11:
            cut = 1500 if t0 < 8 else 2300 if t0 < 12 else 3300
            if b == 14:                                   # the last bar: F for a beat, G for a beat, then the button
                mix(duck, 28.0, chord(F, 0.5, cut), 0.42, rev=0.25)
                mix(duck, 28.5, chord(G, 0.5, cut), 0.44, rev=0.25)
            else:
                mix(duck, t0, chord(ch, 2.0, cut), 0.36 if t0 < 8 else 0.42, rev=0.25)
        if b == 11:                                       # the breakdown: one held chord opening up, nothing under it
            mix(main, t0, chord(G, 2.0, 2600, 0.8, 0.1), 0.30, rev=0.4)
        for beat in range(4):
            t = t0 + beat * 0.5
            if not drop(t):
                continue
            c = (F if beat < 1 else G) if b == 14 and beat < 2 else ch
            if b == 14 and beat >= 2:
                continue
            root = ROOT_[c]
            mix(duck, t + 0.25, bass(root), 0.30)
            mix(duck, t + 0.375, bass(root + (12 if beat % 2 else 0), 0.11), 0.24)
            if beat == 3:
                mix(duck, t, bass(root + 7, 0.10), 0.2)
            seq = [c[0], c[2], c[1] + 12, c[2], c[0] + 12, c[2], c[1] + 12, c[2]]
            for s in range(4 if t >= 8 else 2):
                step = 0.125 if t >= 8 else 0.25
                m = seq[(beat * (4 if t >= 8 else 2) + s) % 8] + 12
                mix(main, t + s * step, pluck(m), 0.19 if t < 8 else 0.21, 0.45 if s % 2 else -0.45, rev=0.35, ech=0.5)
            if t >= 12.0:
                for s in range(2):
                    m = TUNE[c][beat * 2 + s]
                    if m:
                        mix(main, t + s * 0.25, lead(m), 0.17, 0.0, rev=0.5, ech=0.6)
    for i in range(60):
        t = i * 0.5
        if not drop(t):
            continue
        mix(main, t, K, 0.62)
        if i % 2 == 1:
            mix(main, t, CLAP, 0.55, rev=0.35)
        if t >= 12.0:
            mix(main, t + 0.25, OHAT, 0.17, 0.2)
            mix(main, t + 0.125, HAT, 0.12, -0.35)
            mix(main, t + 0.375, HAT, 0.15, 0.35)
        else:
            mix(main, t + 0.25, HAT, 0.22, 0.25)
            if t >= 8.0:
                mix(main, t + 0.375, HAT, 0.11, -0.3)
    # the breakdown's roll: eighths, then sixteenths, then thirty-seconds, getting louder
    t = 22.0
    while t < 23.99:
        mix(main, t, SNARE, 0.14 + 0.34 * ((t - 22.0) / 2) ** 1.5, rev=0.25)
        t += 0.25 if t < 23.0 else 0.125 if t < 23.5 else 0.0625
    for i in range(15):                                   # a note for every language that flips past
        mix(main, 22.0 + i * (4 / FPS), pluck((72, 74, 76, 79, 81)[i % 5] + 12 * (i // 5), 0.25, 0.05, 1.2), 0.15, 0.5 if i % 2 else -0.5, rev=0.5)
    # marks on the picture: crashes on the big cuts, a whoosh across every cut, hits, the ding, two clicks
    C16 = crash()
    for t, g in ((4.0, 0.40), (8.0, 0.22), (12.0, 0.30), (16.0, 0.20), (20.0, 0.20), (24.0, 0.42)):
        mix(main, t, C16, g, rev=0.3)
    for t in (4.0, 24.0):
        mix(main, t, boom(1.4, 42), 0.45)
    for t in WHIPS:
        wh = sweep(0.5, lambda p: 500 + 5200 * math.sin(math.pi * p) ** 2, lambda p: math.sin(math.pi * p) ** 2, 0.7)
        half = len(wh) // 2
        mix(main, t - 0.27, wh[:half], 0.36, -0.5, rev=0.2)
        mix(main, t - 0.27 + 0.25, wh[half:], 0.36, 0.5, rev=0.2)
    mix(main, 4.5, bell(88), 0.34, -0.1, rev=0.8, ech=0.3)        # ding: the live is found
    mix(main, 4.6, bell(93), 0.36, 0.1, rev=0.8, ech=0.3)
    for t in (5.5, 27.0):
        mix(main, t, TICK, 0.7, rev=0.2)
        mix(main, t + 0.07, TICK, 0.35, rev=0.2)
    mix(main, 5.5, bell(81, 0.5), 0.14, rev=0.6)
    for i in range(4):                                    # a small fill into the last beat
        mix(main, 28.5 + i * 0.125, SNARE, 0.2 + 0.06 * i, rev=0.2)
    # 29.0 s: the button. One short bright chord with everything on it, then nothing.
    mix(main, 29.0, K, 0.7)
    mix(main, 29.0, boom(0.7, 46), 0.3)
    mix(main, 29.0, chord((48, 55, 60, 64, 67, 72), 0.34, 4200, 0.004, 0.10), 0.60, rev=0.5)
    mix(main, 29.0, crash(0.6, 0.10), 0.30, rev=0.3)
    for j, m in enumerate((72, 76, 79, 84)):
        mix(main, 29.0, pluck(m, 0.5, 0.12), 0.18, (-0.5, 0.5, -0.2, 0.2)[j], rev=0.6)

    # the chords and bass dip on every kick, as if the kick pushed them down
    gate = [1.0] * n
    shape = [0.22 + 0.78 * min(1.0, k / (0.24 * sr)) ** 1.6 for k in range(int(0.26 * sr))]
    for i in range(60):
        if drop(i * 0.5):
            s = int(i * 0.5 * sr)
            gate[s:s + len(shape)] = shape[:max(0, n - s)]
    # echo (three sixteenths long, bouncing side to side) and a small room
    d = int(0.375 * sr)
    for b in range(d, n, d):
        e = min(n, b + d)
        echo[b:e] = [x + 0.40 * y for x, y in zip(echo[b:e], echo[b - d:b - d + (e - b)])]
    wet = lp(send, 6000)
    rooms = []
    for combs, alls in (((1557, 1617, 1491, 1422), (225, 556)), ((1580, 1640, 1514, 1445), (248, 579))):
        acc = [0.0] * n
        for dl in combs:
            y = wet[:]
            for b in range(dl, n, dl):
                e = min(n, b + dl)
                y[b:e] = [x + 0.80 * v for x, v in zip(wet[b:e], y[b - dl:b - dl + (e - b)])]
            acc = [a + v for a, v in zip(acc, y)]
        for dl in alls:
            y = [0.0] * n
            y[:dl] = [-0.5 * x for x in acc[:dl]]
            for b in range(dl, n, dl):
                e = min(n, b + dl)
                m = e - b
                y[b:e] = [-0.5 * x + xd + 0.5 * yd for x, xd, yd in zip(acc[b:e], acc[b - dl:b - dl + m], y[b - dl:b - dl + m])]
            acc = y
        rooms.append(acc)
    half = d // 2
    zeros = [0.0] * (d + half)
    echo_l, echo_r = (zeros[:d] + echo)[:n], (zeros + echo)[:n]
    out = []
    for c, (room, ech) in enumerate(zip(rooms, (echo_l, echo_r))):
        # the very top is rolled off a little: it is where peaks hide between samples
        out.append(lp([math.tanh((m + dk * g + 0.055 * r + 0.30 * e) * 0.92) for m, dk, g, r, e in zip(main[c], duck[c], gate, room, ech)], 13000))
    # limiter: find the gain that keeps every peak under the ceiling, ease into it and out of it
    ceil = 10 ** (-3.2 / 20)                               # sample peak; the true peak lands about 1.8 dB higher
    gain = [min(1.0, ceil / max(abs(a), abs(b), 1e-9)) for a, b in zip(out[0], out[1])]
    up_a, up_r = 1.0 / (0.004 * sr), 1.0 / (0.08 * sr)
    for i in range(n - 2, -1, -1):
        if gain[i] > gain[i + 1] + up_a:
            gain[i] = gain[i + 1] + up_a
    for i in range(1, n):
        if gain[i] > gain[i - 1] + up_r:
            gain[i] = gain[i - 1] + up_r
    fade_in, fade_out = int(0.004 * sr), int(0.12 * sr)
    pcm = array("h")
    peak = sq = 0.0
    for i in range(n):
        f = gain[i] * min(1.0, i / fade_in, (n - 1 - i) / fade_out)
        l, r = out[0][i] * f, out[1][i] * f
        peak = max(peak, abs(l), abs(r))
        sq += l * l + r * r
        pcm.append(int(l * 32767))
        pcm.append(int(r * 32767))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return {"peak_db": 20 * math.log10(max(peak, 1e-9)), "rms_db": 10 * math.log10(max(sq / (2 * n), 1e-12))}


# ---- drawn pieces -----------------------------------------------------------------------------
def mesh(w: int, h: int, rows) -> Image.Image:
    """A smooth wash of colour: a few points of colour stretched over the whole picture."""
    small = Image.new("RGB", (len(rows[0]), len(rows)))
    small.putdata([c for row in rows for c in row])
    return small.resize((w, h), Image.Resampling.BICUBIC)


def rr_mask(w: int, h: int, r: int) -> Image.Image:
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)


def glyph(d: ImageDraw.ImageDraw, kind: str, cx: float, cy: float, s: float, col=WHITE, a: int = 255) -> None:
    """The small drawn signs: heart, gem, gift, star, crown, tick, eye. ``s`` is half the size."""
    c = tuple(col) + (a,)
    if kind == "heart":
        d.ellipse((cx - s, cy - s * 0.9, cx, cy + s * 0.1), fill=c)
        d.ellipse((cx, cy - s * 0.9, cx + s, cy + s * 0.1), fill=c)
        d.polygon((cx - s * 0.93, cy - s * 0.15, cx + s * 0.93, cy - s * 0.15, cx, cy + s), fill=c)
    elif kind == "gem":
        top = [(cx - s, cy - s * 0.25), (cx - s * 0.5, cy - s * 0.85), (cx + s * 0.5, cy - s * 0.85), (cx + s, cy - s * 0.25)]
        d.polygon(top + [(cx, cy + s)], fill=(70, 200, 255, a))
        d.polygon([(cx - s, cy - s * 0.25), (cx + s, cy - s * 0.25), (cx, cy + s)], fill=(30, 150, 240, a))
        d.polygon([(cx - s * 0.35, cy - s * 0.25), (cx + s * 0.35, cy - s * 0.25), (cx, cy + s)], fill=(120, 225, 255, a))
        d.polygon([(cx - s * 0.5, cy - s * 0.85), (cx + s * 0.5, cy - s * 0.85), (cx + s * 0.35, cy - s * 0.25), (cx - s * 0.35, cy - s * 0.25)], fill=(190, 240, 255, a))
    elif kind == "gift":
        d.rounded_rectangle((cx - s * 0.85, cy - s * 0.25, cx + s * 0.85, cy + s * 0.9), s * 0.15, fill=c)
        d.rounded_rectangle((cx - s, cy - s * 0.6, cx + s, cy - s * 0.15), s * 0.12, fill=c)
        d.rectangle((cx - s * 0.16, cy - s * 0.6, cx + s * 0.16, cy + s * 0.9), fill=(255, 255, 255, int(a * 0.85)))
        d.ellipse((cx - s * 0.6, cy - s * 1.05, cx, cy - s * 0.55), outline=c, width=max(2, int(s * 0.16)))
        d.ellipse((cx, cy - s * 1.05, cx + s * 0.6, cy - s * 0.55), outline=c, width=max(2, int(s * 0.16)))
    elif kind == "star":
        pts = []
        for i in range(10):
            r = s if i % 2 == 0 else s * 0.45
            an = -math.pi / 2 + i * math.pi / 5
            pts.append((cx + r * math.cos(an), cy + r * math.sin(an)))
        d.polygon(pts, fill=c)
    elif kind == "crown":
        d.polygon([(cx - s, cy + s * 0.6), (cx - s, cy - s * 0.5), (cx - s * 0.45, cy), (cx, cy - s * 0.8), (cx + s * 0.45, cy), (cx + s, cy - s * 0.5), (cx + s, cy + s * 0.6)], fill=c)
    elif kind == "tick":
        d.ellipse((cx - s, cy - s, cx + s, cy + s), fill=GREEN + (a,))
        d.line((cx - s * 0.48, cy + s * 0.04, cx - s * 0.12, cy + s * 0.40, cx + s * 0.52, cy - s * 0.36), fill=(255, 255, 255, a), width=max(2, int(s * 0.26)), joint="curve")
    elif kind == "eye":
        d.ellipse((cx - s, cy - s * 0.6, cx + s, cy + s * 0.6), outline=c, width=max(2, int(s * 0.2)))
        d.ellipse((cx - s * 0.3, cy - s * 0.3, cx + s * 0.3, cy + s * 0.3), fill=c)


class Film:
    def __init__(self, shape: str):
        self.shape, self.wide = shape, shape == "wide"
        self.w, self.h = SIZES[shape]
        self.cache: dict = {}
        self.fonts: dict = {}
        w, h = self.w, self.h
        # finishing layers, made once: vignette, three grains, the grade
        v = Image.new("L", (64, 64))
        v.putdata([int(255 * (1 - 0.46 * min(1.0, math.hypot((x - 31.5) / 44, (y - 31.5) / 44) ** 2.4))) for y in range(64) for x in range(64)])
        v = v.resize((w, h), Image.Resampling.BICUBIC)
        self.vignette = Image.merge("RGB", (v, v, v))
        rnd = random.Random(11)
        lut = [int(128 + (i - 128) * 0.085) for i in range(256)]
        self.grain = []
        for _ in range(3):
            g = Image.frombytes("L", (w, h), rnd.randbytes(w * h)).point(lut).filter(ImageFilter.GaussianBlur(0.55))
            self.grain.append(Image.merge("RGB", (g, g, g)))
        curve = []
        for ch, (gain, lift, warm) in enumerate(((1.0, 0.010, 0.030), (0.985, 0.008, 0.010), (1.0, 0.034, -0.012))):
            for i in range(256):
                x = i / 255
                y = 0.5 + (x - 0.5) * 1.07 + 0.035 * math.sin((x - 0.5) * math.pi)
                y = y * gain + lift * (1 - x) + warm * x * x
                curve.append(int(255 * clamp(y)))
        self.grade = curve
        self.bloom_lut = [int(clamp((i - 165) / 90) ** 1.3 * 105) for i in range(256)] * 3
        self.icon = Image.open(ROOT / "assets" / "app_512.png").convert("RGBA")
        self.langs = [(s, f) for s, f in LANGS if self.draws(s, f or "black")]

    # ---- helpers that remember what they made ------------------------------------------------
    def memo(self, key, make):
        if key not in self.cache:
            self.cache[key] = make()
        return self.cache[key]

    def v(self, wide, tall):
        return wide if self.wide else tall

    def F(self, size: float, face: str = "bold"):
        key = (int(size), face)
        if key not in self.fonts:
            self.fonts[key] = font(int(size), face)
        return self.fonts[key]

    def draws(self, s: str, face: str) -> bool:
        """True when the face has every letter of ``s``: no empty boxes, ever."""
        f = self.F(40, face)
        if f is None:
            return False
        try:
            box = bytes(f.getmask("\uFFFE"))
            return all(c == " " or bytes(f.getmask(c)) not in (box, b"") for c in s)
        except Exception:                                 # noqa: BLE001 - a face that cannot be asked is a face not used
            return False

    def T(self, s: str, size: float, face: str = "black", fill=WHITE, track: float = 0.0, shadow: int = 0) -> Image.Image:
        """A line of words as a picture with a clear edge (and a soft dark shadow under it when asked)."""
        key = ("T", s, int(size), face, fill, track, shadow)
        if key in self.cache:
            return self.cache[key]
        f = self.F(size, face)
        asc, desc = f.getmetrics()
        gap = track * size
        width = f.getlength(s) if not track else sum(f.getlength(c) for c in s) + gap * (len(s) - 1)
        pad = 8 + shadow * 3
        im = Image.new("RGBA", (int(width) + 2 * pad + 4, asc + desc + 2 * pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if track:
            x = float(pad)
            for c in s:
                d.text((x, pad), c, font=f, fill=fill)
                x += f.getlength(c) + gap
        else:
            d.text((pad, pad), s, font=f, fill=fill)
        if shadow:
            a = im.getchannel("A").filter(ImageFilter.GaussianBlur(shadow)).point([min(255, int(i * 1.5)) for i in range(256)])
            under = Image.new("RGBA", im.size, (4, 2, 18, 0))
            under.putalpha(a)
            under.alpha_composite(im)
            im = under
        im.info["pad"] = pad
        self.cache[key] = im
        return im

    def fit(self, lines, size: float, maxw: float, face: str = "black", track: float = 0.0) -> int:
        f = lambda sz: max(self.F(sz, face).getlength(s) + track * sz * (len(s) - 1) for s in lines)
        size = int(size)
        while size > 20 and f(size) > maxw:
            size -= 2
        return size

    def tx(self, cv, img, x, y, alpha=1.0) -> None:
        p = img.info.get("pad", 0)
        put(cv, img, x - p, y - p, alpha)

    def rise(self, cv, img, x, y, p: float) -> None:
        """Words coming up from behind an edge at their own baseline."""
        if p <= 0:
            return
        pad, h = img.info.get("pad", 0), img.height
        off = int((1 - expo(p)) * h * 0.92)
        part = img.crop((0, 0, img.width, h - off)) if off else img
        put(cv, part, x - pad, y - pad + off, min(1.0, p * 5))

    def slam(self, cv, img, cx, cy, p: float, s0: float = 1.8) -> None:
        """Words landing: big and faint, then exactly their size."""
        if p > 0:
            puts(cv, img, cx, cy, lerp(s0, 1.0, expo(p)), min(1.0, p * 3.5))

    # ---- screenshots and the devices around them ---------------------------------------------
    def shot(self, names, size) -> Image.Image:
        """The first of ``names`` that exists in docs/images, fitted to ``size`` from its top-left; if none does,
        the dashboard, and failing that a plain dark screen, so the film can always be made."""
        def make():
            for n in tuple(names) + ("dark_dashboard.png", "dark_live.png"):
                p = IMG / n
                if p.exists():
                    try:
                        im = Image.open(p).convert("RGB")
                    except OSError:
                        continue
                    k = max(size[0] / im.width, size[1] / im.height) if im.width / im.height < size[0] / size[1] * 1.6 else size[1] / im.height
                    k = size[0] / im.width if im.height * (size[0] / im.width) >= size[1] * 0.75 else k
                    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.Resampling.LANCZOS)
                    out = Image.new("RGB", size, im.getpixel((3, im.height - 3)))
                    out.paste(im, (0, 0))
                    return out
            return Image.new("RGB", size, (14, 16, 24))
        return self.memo(("shot", tuple(names), size), make)

    def laptop(self, names, video_t: float | None = None):
        """A laptop with the screenshot on it: (flat RGBA picture, its shadow, the screen's box in sheet units).
        If the screenshot has a large pure-black hole (the replay screen with no recording), a drawn live fills it."""
        sw, sh, bz, top, lip, ext, m = 1600, 1000, 22, 34, 34, 120, 8

        def make():
            shot = self.shot(names, (sw, sh))
            lw, lh = sw + 2 * bz, sh + top + bz
            fw, fh = lw + 2 * ext + 2 * m, lh + lip + 2 * m
            im = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            lx, ly = m + ext, m
            d.rounded_rectangle((lx, ly, lx + lw, ly + lh), 30, fill=(16, 16, 22, 255), outline=(96, 98, 118, 255), width=3)
            d.ellipse((lx + lw / 2 - 5, ly + 12, lx + lw / 2 + 5, ly + 22), fill=(44, 46, 60, 255))
            bar = mesh(fw - 2 * m, lip, [[(196, 198, 210)] * 3, [(120, 122, 136)] * 3, [(58, 60, 72)] * 3]).convert("RGBA")
            bm = Image.new("L", bar.size, 0)
            ImageDraw.Draw(bm).rounded_rectangle((0, -30, bar.width - 1, lip - 1), 26, fill=255)
            im.paste(bar, (m, ly + lh - 4), bm)
            d.rounded_rectangle((fw / 2 - 110, ly + lh - 4, fw / 2 + 110, ly + lh + 8), 8, fill=(70, 72, 86, 255))
            im.paste(shot, (lx + bz, ly + top), rr_mask(sw, sh, 12))
            gloss = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
            ImageDraw.Draw(gloss).polygon([(sw * 0.55, 0), (sw, 0), (sw, sh * 0.55)], fill=(255, 255, 255, 9))
            im.alpha_composite(gloss, (lx + bz, ly + top))
            box = None
            g = shot.convert("L").point([255 if i <= 3 else 0 for i in range(256)]).filter(ImageFilter.MinFilter(15))
            bb = g.getbbox()
            if bb and (bb[2] - bb[0]) * (bb[3] - bb[1]) > 0.05 * sw * sh and ImageStat.Stat(g.crop(bb)).mean[0] > 205:
                box = (bb[0] - 7, bb[1] - 7, bb[2] + 7, bb[3] + 7)
            return im, self.shadow_of(im), (lx + bz, ly + top), box
        im, shadow, (ox, oy), box = self.memo(("laptop", tuple(names)), make)
        if video_t is not None and box:
            im = im.copy()
            bw, bh = box[2] - box[0], box[3] - box[1]
            im.paste(self.stream(bw, bh, video_t), (ox + box[0], oy + box[1]), self.memo(("rr", bw, bh, 16), lambda: rr_mask(bw, bh, 16)))
        scr = (ox - im.width / 2, oy - im.height / 2, ox - im.width / 2 + sw, oy - im.height / 2 + sh)
        return im, shadow, scr

    def phone_screen(self, names) -> Image.Image:
        """A phone screenshot under a drawn status bar, 720 x 1564."""
        def make():
            shot = self.shot(names, (720, 1500))
            out = Image.new("RGB", (720, 1564), shot.getpixel((6, 6)))
            out.paste(shot, (0, 64))
            self.status_bar(out)
            return out
        return self.memo(("pscreen", tuple(names)), make)

    def status_bar(self, im: Image.Image) -> None:
        d = ImageDraw.Draw(im, "RGBA")
        d.text((56, 18), "9:41", font=self.F(30, "bold"), fill=WHITE)
        for i in range(4):
            d.rounded_rectangle((548 + i * 11, 44 - 6 - i * 5, 555 + i * 11, 46), 2, fill=WHITE)
        d.rounded_rectangle((606, 24, 660, 48), 7, outline=(255, 255, 255, 200), width=2)
        d.rounded_rectangle((610, 28, 648, 44), 4, fill=WHITE)
        d.rounded_rectangle((662, 31, 666, 41), 2, fill=(255, 255, 255, 200))

    def phone(self, screen: Image.Image):
        """A phone around a 720 x 1564 screen: (flat RGBA, shadow)."""
        sw, sh, bz, m = 720, 1564, 20, 16
        fw, fh = sw + 2 * bz + 2 * m, sh + 2 * bz + 2 * m

        def make():
            body = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            d = ImageDraw.Draw(body)
            for y0, y1, side in ((300, 400, 0), (440, 600, 0), (380, 600, 1)):
                x = m - 6 if side == 0 else fw - m - 4
                d.rounded_rectangle((x, y0, x + 10, y1), 4, fill=(70, 72, 88, 255))
            d.rounded_rectangle((m, m, fw - m - 1, fh - m - 1), 104, fill=(126, 128, 146, 255))
            d.rounded_rectangle((m + 5, m + 5, fw - m - 6, fh - m - 6), 100, fill=(10, 10, 14, 255))
            over = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            do = ImageDraw.Draw(over)
            do.rounded_rectangle((fw / 2 - 100, m + bz + 14, fw / 2 + 100, m + bz + 56), 21, fill=(0, 0, 0, 255))
            do.ellipse((fw / 2 + 58, m + bz + 27, fw / 2 + 74, m + bz + 43), fill=(22, 24, 40, 255))
            do.polygon([(m + bz + sw * 0.5, m + bz), (m + bz + sw, m + bz), (m + bz + sw, m + bz + sh * 0.42)], fill=(255, 255, 255, 10))
            return body, over, rr_mask(sw, sh, 84), None
        body, over, mask, _ = self.memo(("phonebody",), make)
        im = body.copy()
        im.paste(screen, (m + bz, m + bz), mask)
        im.alpha_composite(over)
        return im, self.memo(("phoneshadow",), lambda: self.shadow_of(im))

    def shadow_of(self, im: Image.Image) -> Image.Image:
        pad = 120
        a = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
        a.paste(im.getchannel("A"), (pad, pad))
        a = a.reduce(4).filter(ImageFilter.GaussianBlur(16)).point([int(i * 0.8) for i in range(256)])
        out = Image.new("RGBA", a.size, (0, 0, 8, 0))
        out.putalpha(a)
        return out

    def device(self, cv, pl: Plane, flat, shadow=None, sheen: float | None = None, alpha: float = 1.0) -> None:
        w, h = flat.size
        if shadow is not None:
            pl.place(cv, shadow, (-w / 2 - 120 + 30, -h / 2 - 120 + 80, w / 2 + 120 + 30, h / 2 + 120 + 80), -60, 0.9 * alpha)
        if sheen is not None and 0 < sheen < 1:
            flat = self.sheen(flat, sheen)
        pl.place(cv, flat, None, 0, alpha)

    def sheen(self, flat: Image.Image, p: float, strength: int = 70) -> Image.Image:
        """A band of light crossing the glass."""
        w, h = flat.size

        def make():
            bw = int(w * 0.36)
            g = Image.new("L", (bw, 1))
            g.putdata([int(strength * math.sin(math.pi * i / bw) ** 3) for i in range(bw)])
            g = g.resize((bw, int(h * 1.5)))
            band = Image.new("RGBA", g.size, (255, 255, 255, 0))
            band.putalpha(g)
            return band.rotate(-18, Image.Resampling.BICUBIC, expand=True)
        band = self.memo(("sheen", w, h, strength), make)
        out = flat.copy()
        a = out.getchannel("A")
        out.paste(band, (int(lerp(-band.width, w, p)), -int(h * 0.3)), band)
        out.putalpha(a)
        return out

    def soft(self, key, im: Image.Image, blur: float, dim: float) -> Image.Image:
        """A device out of focus and in the dark, for the back of a shot."""
        def make():
            a = im.getchannel("A")
            rgb = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, DARK), dim).filter(ImageFilter.GaussianBlur(blur))
            out = rgb.convert("RGBA")
            out.putalpha(a.filter(ImageFilter.GaussianBlur(blur)))
            return out
        return self.memo(("soft", key, blur, dim), make)

    def glass(self, w: int, h: int, r: int = 30, fill=(26, 18, 70, 240), edge=(255, 255, 255, 64)) -> Image.Image:
        def make():
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=edge, width=3)
            hi = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(hi).rounded_rectangle((3, 3, w - 4, h // 2), r, fill=(255, 255, 255, 12))
            im.alpha_composite(hi)
            return im
        return self.memo(("glass", w, h, r, fill, edge), make).copy()

    def float_card(self, cv, pl: Plane, card: Image.Image, centre, size: float, lift: float, pop: float, alpha: float = 1.0) -> None:
        """A drawn card hovering over a device, with its shadow on the device below."""
        if pop <= 0:
            return
        s = size * (0.6 + 0.4 * back(pop))
        a = min(1.0, pop * 4) * alpha
        blob = self.memo(("blob",), lambda: self._blob())
        w, h = card.width * s / 2, card.height * s / 2
        pl.place(cv, blob, (centre[0] - w * 1.12 + 24, centre[1] - h * 1.2 + 50, centre[0] + w * 1.12 + 24, centre[1] + h * 1.2 + 50), lift * 0.25, 0.75 * a)
        pl.place(cv, card, centre=centre, size=s, lift=lift, alpha=a)

    @staticmethod
    def _blob() -> Image.Image:
        a = Image.new("L", (120, 80), 0)
        ImageDraw.Draw(a).rounded_rectangle((16, 14, 104, 66), 12, fill=210)
        im = Image.new("RGBA", a.size, (0, 0, 10, 0))
        im.putalpha(a.filter(ImageFilter.GaussianBlur(7)))
        return im

    # ---- the drawn live, used on the phone in the opening and inside the replay screen ---------
    def stream(self, w: int, h: int, t: float, alive: bool = True) -> Image.Image:
        u = w / 720
        bg = self.memo(("streambg", w, h), lambda: mesh(w, h, [[(255, 88, 120), (214, 60, 190), (120, 50, 210)], [(232, 60, 160), (150, 50, 214), (80, 44, 200)],
                                                           [(120, 40, 190), (70, 36, 170), (30, 22, 120)]]))
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        for i in range(7):
            cx, cy = (0.5 + 0.46 * math.sin(t * 0.31 + i * 2.1)) * w, (0.36 + 0.3 * math.cos(t * 0.23 + i * 1.7)) * h
            r = (70 + 34 * i) * u
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 11))
        cx, cy, rad = w / 2, h * 0.40, 150 * u
        for k in range(3):
            p = (t * 0.7 + k / 3) % 1
            r = rad * (1.08 + 0.95 * p)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, int(120 * (1 - p))), width=max(2, int(6 * u)))
        d.ellipse((cx - rad * 1.08, cy - rad * 1.08, cx + rad * 1.08, cy + rad * 1.08), fill=(255, 255, 255, 235))
        d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(255, 112, 96, 255))
        d.pieslice((cx - rad, cy - rad, cx + rad, cy + rad), 20, 200, fill=(246, 70, 130, 255))
        f = self.F(190 * u, "black")
        d.text((cx - f.getlength("N") / 2, cy - f.size * 0.70), "N", font=f, fill=WHITE)
        base = cy + rad * 1.95
        for i in range(23):
            hgt = (16 + 92 * abs(math.sin(t * 7.1 + i * 0.9) * math.sin(t * 3.3 + i * 1.7))) * u
            x = cx + (i - 11) * 24 * u
            d.rounded_rectangle((x - 7 * u, base - hgt, x + 7 * u, base), 6 * u, fill=(255, 255, 255, 190))
        # who, and how many are watching
        d.ellipse((28 * u, 96 * u, 100 * u, 168 * u), fill=(255, 255, 255, 60))
        f = self.F(34 * u, "black")
        d.text((64 * u - f.getlength("N") / 2, 132 * u - f.size * 0.68), "N", font=f, fill=WHITE)
        d.text((116 * u, 98 * u), "Nova Rivera", font=self.F(32 * u, "bold"), fill=WHITE)
        d.text((116 * u, 136 * u), "@nova.demo", font=self.F(24 * u, "semi"), fill=(255, 255, 255, 200))
        f = self.F(26 * u, "black")
        viewers = "{:,}".format(1284 + int(t * 37) + int(6 * math.sin(t * 5)))
        vw = f.getlength(viewers) + 74 * u
        d.rounded_rectangle((w - 30 * u - vw, 108 * u, w - 30 * u, 156 * u), 24 * u, fill=(0, 0, 0, 90))
        glyph(d, "eye", w - 30 * u - vw + 30 * u, 132 * u, 13 * u)
        d.text((w - 30 * u - vw + 56 * u, 113 * u), viewers, font=f, fill=WHITE)
        lw = f.getlength("LIVE") + 56 * u
        lx = w - 44 * u - vw - lw
        d.rounded_rectangle((lx, 108 * u, lx + lw, 156 * u), 24 * u, fill=RED + (255,))
        if int(t * 2.5) % 2 == 0:
            d.ellipse((lx + 16 * u, 124 * u, lx + 32 * u, 140 * u), fill=WHITE)
        d.text((lx + 40 * u, 113 * u), "LIVE", font=f, fill=WHITE)
        # the chat climbing up the left, hearts up the right, a gift now and then
        step, row = 0.42, 66 * u
        first = int(t / step)
        fn, ft = self.F(26 * u, "black"), self.F(28 * u, "semi")
        for j in range(7):
            i = first - j
            if i < 0:
                continue
            name, text = CHAT[i % len(CHAT)]
            y = h - 190 * u - (j + (t / step - first)) * row
            a = int(255 * clamp(1.4 - j * 0.2) * min(1.0, (t - i * step) / 0.15))
            if a <= 0:
                continue
            tw = fn.getlength(name) + ft.getlength(text) + 50 * u
            d.rounded_rectangle((26 * u, y, 26 * u + tw, y + 52 * u), 26 * u, fill=(0, 0, 0, int(a * 0.32)))
            d.text((44 * u, y + 8 * u), name, font=fn, fill=mixc(NAMECOL[i % 6], WHITE, 0.45) + (a,))
            d.text((54 * u + fn.getlength(name), y + 6 * u), text, font=ft, fill=(255, 255, 255, a))
        for i in range(9):
            p = (t * 0.55 + i * 0.37) % 1
            x = w - (90 + 46 * math.sin(i * 1.9 + p * 7)) * u
            y = h - 160 * u - p * h * 0.5
            glyph(d, "heart", x, y, (20 + 12 * ((i * 7) % 3)) * u * (0.6 + 0.6 * p), (PINK, WHITE, ORANGE, (255, 120, 170))[i % 4], int(235 * (1 - p) ** 0.8))
        gp = (t % 2.4) / 2.4
        if gp < 0.75:
            who, what, kind = GIFTS[int(t / 2.4) % len(GIFTS)]
            a = min(1.0, gp * 12, (0.75 - gp) * 10)
            x = (-380 + 410 * eo(gp * 8)) * u
            y = h * 0.60
            d.rounded_rectangle((x, y, x + 420 * u, y + 84 * u), 42 * u, fill=(255, 153, 51, int(235 * a)))
            glyph(d, kind, x + 48 * u, y + 42 * u, 24 * u, WHITE, int(255 * a))
            d.text((x + 90 * u, y + 8 * u), who, font=self.F(26 * u, "black"), fill=(255, 255, 255, int(255 * a)))
            d.text((x + 90 * u, y + 40 * u), "sent " + what, font=self.F(26 * u, "semi"), fill=(255, 255, 255, int(255 * a)))
        if not alive:
            im = Image.blend(ImageOps.grayscale(im).convert("RGB"), Image.new("RGB", im.size, (6, 6, 12)), 0.86)
            d = ImageDraw.Draw(im, "RGBA")
            f1, f2 = self.F(54 * u, "black"), self.F(30 * u, "semi")
            d.text((w / 2 - f1.getlength("LIVE has ended") / 2, h * 0.42), "LIVE has ended", font=f1, fill=(235, 235, 245, 255))
            d.text((w / 2 - f2.getlength("0 viewers") / 2, h * 0.42 + 80 * u), "0 viewers", font=f2, fill=(150, 150, 170, 255))
        return im

    # ---- things that move across the picture ---------------------------------------------------
    def backdrop(self, cv, key: str, t: float) -> None:
        a, b = {"hook": (PINK, VIOLET), "not": (ORANGE, BLUE), "record": (RED, BLUE), "replay": (BLUE, VIOLET), "gifters": (ORANGE, VIOLET),
                "analytics": (BLUE, CYAN), "share": (PINK, ORANGE), "phone": (VIOLET, BLUE), "copilot": (GREEN, BLUE), "langs": (BLUE, ORANGE),
                "end": (BLUE, ORANGE), "dead": ((40, 40, 70), (30, 30, 60))}[key]
        w, h = self.w, self.h
        bw, bh = int(w * 1.1), int(h * 1.1)

        def make():
            m = lambda c, k: mixc(DARK, c, k)
            rows = [[m(a, 0.62), m(a, 0.30), DARK, m(b, 0.12)], [m(a, 0.24), (16, 7, 58), m(b, 0.16), m(b, 0.36)], [(6, 2, 22), m(b, 0.14), m(b, 0.44), m(b, 0.66)]]
            if not self.wide:
                rows = [[m(a, 0.62), m(a, 0.26), m(b, 0.10)], [m(a, 0.26), (16, 7, 58), m(b, 0.20)], [(8, 3, 28), m(b, 0.20), m(b, 0.40)], [(6, 2, 22), m(b, 0.40), m(b, 0.66)]]
            return mesh(bw, bh, rows)
        bg = self.memo(("bg", key), make)
        ox, oy = int((bw - w) * (0.5 + 0.5 * math.sin(t * 0.5))), int((bh - h) * (0.5 + 0.5 * math.cos(t * 0.4)))
        cv.paste(bg.crop((ox, oy, ox + w, oy + h)), (0, 0))
        d = ImageDraw.Draw(cv, "RGBA")
        rnd = random.Random(5)
        for i in range(46):                               # dust in the light
            sp, r = rnd.uniform(8, 46), rnd.uniform(1.2, 3.6)
            x = (rnd.uniform(0, w) + t * sp) % w
            y = (rnd.uniform(0, h) - t * sp * 0.45) % h
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(rnd.uniform(26, 84))))

    def scrim(self, cv, side: str) -> None:
        """Darkness behind the words so they read over a device: left, right or top."""
        w, h = self.w, self.h

        def make():
            g = Image.new("L", (256, 1))
            g.putdata([int(232 * eio(1 - i / 255) ** 1.2) for i in range(256)])
            if side == "top":
                return g.rotate(-90, expand=True).resize((w, int(h * 0.56)))
            g = g.resize((int(w * 0.60), h))
            return g if side == "left" else ImageOps.mirror(g)
        m = self.memo(("scrim", side), make)
        cv.paste((7, 3, 26), (0 if side != "right" else w - m.width, 0), m)

    def burst(self, cv, age: float, origin, count: int, seed: int, cols, speed: float = 900, life: float = 0.9, gravity: float = 500, size: float = 4) -> None:
        """Sparks thrown from a point: each a short streak that slows, falls and fades."""
        if age < 0 or age > life * 1.3:
            return
        d = ImageDraw.Draw(cv, "RGBA")
        rnd = random.Random(seed)
        for i in range(count):
            an, v, lf = rnd.uniform(0, 2 * math.pi), speed * rnd.uniform(0.25, 1.0), life * rnd.uniform(0.6, 1.3)
            col, sz = cols[i % len(cols)], size * rnd.uniform(0.5, 1.4)
            if age > lf:
                continue
            pos = lambda a: (origin[0] + math.cos(an) * v * (1 - math.exp(-3 * a)) / 3, origin[1] + math.sin(an) * v * (1 - math.exp(-3 * a)) / 3 + gravity * a * a)
            (x0, y0), (x1, y1) = pos(max(0.0, age - 0.045)), pos(age)
            a = int(255 * (1 - age / lf) ** 0.7)
            wd = max(2, int(sz * 1.2))
            d.line((x0, y0, x1, y1), fill=tuple(col) + (int(a * 0.55),), width=wd)
            d.ellipse((x1 - wd / 2, y1 - wd / 2, x1 + wd / 2, y1 + wd / 2), fill=tuple(col) + (a,))

    def ring(self, cv, age: float, centre, r0: float, r1: float, col=WHITE, life: float = 0.45, width: int = 5) -> None:
        if 0 <= age < life:
            p = age / life
            r = lerp(r0, r1, eo(p))
            ImageDraw.Draw(cv, "RGBA").ellipse((centre[0] - r, centre[1] - r, centre[0] + r, centre[1] + r), outline=tuple(col) + (int(230 * (1 - p)),), width=width)

    def cursor(self, cv, x: float, y: float, press: float = 0.0) -> None:
        def make():
            s = 4
            im = Image.new("RGBA", (40 * s, 52 * s), (0, 0, 0, 0))
            pts = [(4, 3), (4, 39), (13, 31), (19, 45), (26, 42), (20, 29), (32, 29)]
            sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).polygon([((px + 3) * s, (py + 5) * s) for px, py in pts], fill=(0, 0, 0, 150))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3 * s)))
            d = ImageDraw.Draw(im)
            d.polygon([(px * s, py * s) for px, py in pts], fill=WHITE)
            d.line([(px * s, py * s) for px, py in pts + pts[:1]], fill=(10, 10, 20, 255), width=2 * s, joint="curve")
            k = 1.5 if self.wide else 1.7
            return im.resize((int(40 * k), int(52 * k)), Image.Resampling.LANCZOS)
        im = self.memo(("cursor",), make)
        k = 1 - 0.16 * press
        if press > 0.01:
            im = im.resize((int(im.width * k), int(im.height * k)), Image.Resampling.BICUBIC)
        put(cv, im, x - 5, y - 4)

    def bug(self, cv, t: float) -> None:
        """The name in the corner while the features go by."""
        a = lin(t, 4.1, 4.6) * 0.95
        s = self.v(54, 60)
        x, y = self.v((70, 54), (66, 236))
        ic = self.memo(("bugicon", s), lambda: self.rounded_icon(s))
        put(cv, ic, x, y, a)
        self.tx(cv, self.T("TT HostKit", self.v(32, 36), "black", WHITE, shadow=6), x + s + 16, y + s / 2 - self.v(32, 36) * 0.72, a)

    def rounded_icon(self, s: int) -> Image.Image:
        ic = self.icon.resize((s, s), Image.Resampling.LANCZOS)
        ic.putalpha(rr_mask(s, s, int(s * 0.23)))
        return ic

    def title(self, cv, lt: float, x: float, y: float, eyebrow: str, lines, sub: str, maxw: float, size: float | None = None, at: float = 0.05) -> float:
        """The words of a scene: a small label with a bar, the headline rising line by line, a line under it.
        Returns the y just under the block."""
        size = self.fit([s for s, _ in lines], size or self.v(108, 122), maxw)
        p = lin(lt, at, at + 0.3)
        if eyebrow and p > 0:
            d = ImageDraw.Draw(cv, "RGBA")
            d.rounded_rectangle((x, y, x + 76 * eo(p), y + 8), 4, fill=ORANGE + (255,))
            es = self.v(26, 30)
            img = self.T(eyebrow, es, "bold", CHROME, track=0.28 + 0.5 * (1 - eo(p)), shadow=5) if p < 1 else self.T(eyebrow, es, "bold", CHROME, track=0.28, shadow=5)
            self.tx(cv, img, x + 96, y + 4 - es * 0.78, p)
        y += 34
        pitch = size * 0.98
        for i, (s, col) in enumerate(lines):
            self.rise(cv, self.T(s, size, "black", col, shadow=10), x - size * 0.04, y + i * pitch - size * 0.22, lin(lt, at + 0.06 + i * 0.09, at + 0.50 + i * 0.09))
        y += len(lines) * pitch + size * 0.14
        if sub:
            ss = self.fit([sub], self.v(36, 40), maxw, "semi")
            p = lin(lt, at + 0.5, at + 0.85)
            self.tx(cv, self.T(sub, ss, "semi", CHROME, shadow=7), x, y + (1 - eo(p)) * 18, p)
            y += ss * 1.7
        return y

    def chip(self, cv, x: float, y: float, label: str, p: float) -> float:
        """A small ticked claim; returns its width."""
        fs = self.v(28, 32)
        f = self.F(fs, "bold")
        w, h = int(f.getlength(label) + fs * 2.5), int(fs * 1.9)
        if p > 0:
            def make():
                im = self.glass(w, h, h // 2, (20, 30, 60, 235), (255, 255, 255, 70))
                d = ImageDraw.Draw(im)
                glyph(d, "tick", h / 2 + 2, h / 2, fs * 0.52)
                d.text((fs * 1.75, h / 2 - fs * 0.72), label, font=f, fill=WHITE)
                return im
            puts(cv, self.memo(("chip", label, fs), make), x + w / 2, y + h / 2, 0.7 + 0.3 * back(p), min(1.0, p * 4))
        return w

    # ---- scene 1: the live ends, and it's gone --------------------------------------------------
    def s_hook(self, cv, t: float, lt: float) -> None:
        w, h = self.w, self.h
        if t >= 3.0:
            self.backdrop(cv, "not", t)
            cx, cy = w / 2, self.v(h / 2, 820)
            words = ["NOT", "ANY", "MORE."]
            d = ImageDraw.Draw(cv, "RGBA")
            rnd = random.Random(2)
            for i in range(70):                           # speed lines out of the middle
                an, r0 = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.25, 0.7) * max(w, h)
                r0 += ((t - 3.0) * rnd.uniform(500, 1500)) % (max(w, h) * 0.5)
                ln = rnd.uniform(60, 260)
                d.line((cx + math.cos(an) * r0, cy + math.sin(an) * r0, cx + math.cos(an) * (r0 + ln), cy + math.sin(an) * (r0 + ln)),
                       fill=(255, 255, 255, int(rnd.uniform(20, 70))), width=3)
            grow = 1 + 0.05 * lin(t, 3.5, 4.0) + 0.5 * lin(t, 3.86, 4.0) ** 2
            if self.wide:
                size = self.fit(["NOT ANY MORE."], 210, 1560)
                imgs = [self.T(s, size, "black", ORANGE if i == 2 else WHITE, shadow=12) for i, s in enumerate(words)]
                gap = size * 0.28
                total = sum(im.width - 2 * im.info["pad"] for im in imgs) + 2 * gap
                x = cx - total / 2
                for i, im in enumerate(imgs):
                    tw = im.width - 2 * im.info["pad"]
                    self.slam(cv, im if grow == 1 else im.resize((int(im.width * grow), int(im.height * grow))), cx + (x + tw / 2 - cx) * grow, cy, lin(t, 3.0 + i * 0.25, 3.2 + i * 0.25), 2.2)
                    x += tw + gap
            else:
                size = self.fit(["MORE."], 290, 760)
                for i, s in enumerate(words):
                    im = self.T(s, size, "black", ORANGE if i == 2 else WHITE, shadow=12)
                    self.slam(cv, im if grow == 1 else im.resize((int(im.width * grow), int(im.height * grow))), cx, cy + (i - 1) * size * 0.95 * grow, lin(t, 3.0 + i * 0.25, 3.2 + i * 0.25), 2.2)
            for i in range(3):
                self.burst(cv, t - (3.0 + i * 0.25), (cx, cy), 46, 20 + i, [WHITE, ORANGE, (255, 210, 120)], 2600, 0.7, 0, 4)
            return
        alive = t < 1.5
        self.backdrop(cv, "hook" if alive else "dead", t)
        k = eio(t / 3.0)
        flat, shadow = self.phone(self._hook_screen(t, alive))
        pl = Plane(*self.v((1410, 560), (560, 1345)), self.v(0.585, 0.54) * (1 + 0.07 * k), yaw=-20 + 9 * k, pitch=7 - 3 * k, roll=4 - 3 * k)
        self.device(cv, pl, flat, shadow, sheen=lin(t, 0.2, 1.3) if alive else None)
        if not alive:
            self.burst(cv, t - 1.5, pl.pt(0, 0), 110, 3, [WHITE, PINK, VIOLET, ORANGE], self.v(2600, 2200), 1.3, 500, 5)
            self.ring(cv, t - 1.5, pl.pt(0, 0), 60, self.v(900, 800), WHITE, 0.5, 6)
        self.scrim(cv, self.v("left", "top"))
        x = self.v(110, 70)
        maxw = self.v(900, 830)
        size = self.fit(["THE LIVE"], self.v(190, 170), maxw)
        y = self.v(200, 300)
        self.rise(cv, self.T("THE LIVE", size, "black", WHITE, shadow=12), x - size * 0.04, y, lin(t, 0.02, 0.30))
        self.rise(cv, self.T("ENDS.", size, "black", WHITE, shadow=12), x - size * 0.04, y + size * 0.96, lin(t, 0.5, 0.78))
        s2 = self.fit(["AND IT'S GONE."], size * 0.74, maxw)
        im = self.T("AND IT'S GONE.", s2, "black", ORANGE, shadow=12)
        y2 = y + size * 2.12
        self.slam(cv, im, x + (im.width - 2 * im.info["pad"]) / 2, y2 + im.height / 2 - im.info["pad"], lin(t, 1.5, 1.72), 1.6)
        p = lin(t, 2.05, 2.4)
        sub = self.T("The chat. The gifts. The battle. All of it.", self.fit(["The chat. The gifts. The battle. All of it."], self.v(40, 42), maxw, "semi"), "semi", CHROME, shadow=7)
        self.tx(cv, sub, x, y2 + s2 * 1.42 + (1 - eo(p)) * 16, p)

    def _hook_screen(self, t: float, alive: bool) -> Image.Image:
        scr = Image.new("RGB", (720, 1564), (10, 8, 20))
        scr.paste(self.stream(720, 1564, t if alive else 1.5, alive), (0, 0))
        if not alive and t < 1.75:                        # the picture tears as it dies
            rnd = random.Random(int(t * FPS))
            for _ in range(9):
                y0 = rnd.randrange(0, 1500)
                hh = rnd.randrange(12, 90)
                band = scr.crop((0, y0, 720, y0 + hh))
                scr.paste(ImageChops.offset(band, rnd.randrange(-160, 160), 0), (0, y0))
        self.status_bar(scr)
        return scr

    # ---- scene 2: record -------------------------------------------------------------------------
    def s_record(self, cv, t: float, lt: float) -> None:
        self.backdrop(cv, "record", t)
        flat, shadow, scr = self.laptop(("dark_dashboard.png", "dark_live.png", "dark_recordings.png"))
        k = eio(lin(lt, 0.75, 1.75))
        card_c = self.v((-330, -110), (-20, -60))
        sc = lerp(self.v(0.58, 0.60), self.v(0.76, 0.86), k) * (1 + 0.012 * lt)
        pl = Plane.at(lerp((0, 0), card_c, k), lerp(self.v((1420, 580), (600, 1240)), self.v((1360, 560), (500, 1200)), k), sc,
                      yaw=lerp(-19, -10, k), pitch=lerp(7, 3, k), roll=lerp(1.5, 0, k))
        self.device(cv, pl, flat, shadow, sheen=lin(lt, 0.1, 0.9))
        clicked = lt >= 1.5
        size, lift = self.v(1.0, 1.12), 150
        # the card: Nova Rivera is live, with a Record button
        cw, ch = 760, 220
        card = self.glass(cw, ch, 36, (30, 20, 74, 246), (255, 90, 110, 200) if clicked else (255, 255, 255, 70))
        d = ImageDraw.Draw(card, "RGBA")
        pulse = (lt * 1.5) % 1
        r = 62 + 22 * pulse
        d.ellipse((110 - r, 110 - r, 110 + r, 110 + r), outline=RED + (int(220 * (1 - pulse)),), width=5)
        d.ellipse((50, 50, 170, 170), fill=(255, 104, 110, 255), outline=RED + (255,), width=5)
        f = self.F(64, "black")
        d.text((110 - f.getlength("N") / 2, 110 - 46), "N", font=f, fill=WHITE)
        d.text((200, 30), "Nova Rivera", font=self.F(46, "black"), fill=WHITE)
        d.ellipse((202, 108, 220, 126), fill=RED + (255,))
        d.text((232, 96), "is LIVE now", font=self.F(30, "bold"), fill=(255, 150, 160, 255))
        d.text((200, 144), "@nova.demo", font=self.F(28, "semi"), fill=CHROME)
        bx0, by0, bx1, by1 = 496, 122, 730, 192
        hover = lin(lt, 1.25, 1.45)
        if clicked:
            d.rounded_rectangle((bx0, by0, bx1, by1), 35, fill=RED + (255,), outline=WHITE, width=3)
            if int(lt * 3) % 2 == 0:
                d.ellipse((bx0 + 22, by0 + 24, bx0 + 44, by0 + 46), fill=WHITE)
            d.text((bx0 + 58, by0 + 14), "REC 0:%02d" % (1 + int((lt - 1.5) * 9)), font=self.F(32, "black"), fill=WHITE)
        else:
            d.rounded_rectangle((bx0, by0, bx1, by1), 35, fill=mixc((226, 44, 68), (255, 110, 120), hover) + (255,))
            d.ellipse((bx0 + 30, by0 + 21, bx0 + 58, by0 + 49), outline=WHITE, width=4)
            d.ellipse((bx0 + 38, by0 + 29, bx0 + 50, by0 + 41), fill=WHITE)
            d.text((bx0 + 74, by0 + 14), "Record", font=self.F(32, "black"), fill=WHITE)
        self.float_card(cv, pl, card, card_c, size, lift, lin(lt, 0.5, 0.8))
        # the file growing on the computer
        pf = lin(lt, 1.62, 1.95)
        if pf > 0:
            fc = self.glass(cw, 104, 28, (12, 6, 40, 246), (255, 153, 51, 220))
            d = ImageDraw.Draw(fc, "RGBA")
            d.rounded_rectangle((26, 26, 78, 78), 10, fill=ORANGE + (255,))
            d.polygon([(44, 38), (44, 66), (66, 52)], fill=(12, 6, 40, 255))
            d.text((100, 28), "nova.demo  live.mp4", font=self.F(32, "bold"), fill=WHITE)
            mb = "%d MB" % (3 + (lt - 1.5) * 96)
            f = self.F(36, "black")
            d.text((cw - 30 - f.getlength(mb), 26), mb, font=f, fill=ORANGE)
            self.float_card(cv, pl, fc, (card_c[0], card_c[1] + (ch / 2 + 78) * size), size, lift * 0.8, pf)
        btn = pl.pt(card_c[0] + ((bx0 + bx1) / 2 - cw / 2) * size, card_c[1] + ((by0 + by1) / 2 - ch / 2) * size, lift)
        self.ring(cv, lt - 0.5, pl.pt(card_c[0] - 270 * size, card_c[1], lift), 30, 190, RED, 0.6, 6)
        self.ring(cv, lt - 1.5, btn, 12, 120, WHITE, 0.45, 6)
        self.burst(cv, lt - 1.5, btn, 34, 8, [WHITE, RED, ORANGE], 900, 0.7, 700, 4)
        self.scrim(cv, self.v("left", "top"))
        x, maxw = self.v(110, 70), self.v(780, 830)
        y = self.title(cv, lt, x, self.v(285, 330), "RECORD", [("RECORD ANY", WHITE), ("PUBLIC LIVE.", ORANGE)], "It finds the live and records it for you.", maxw)
        x2 = x + self.chip(cv, x, y, "No login", lin(lt, 2.1, 2.35)) + 16
        self.chip(cv, x2, y, "Chat and gifts saved", lin(lt, 2.35, 2.6))
        # the pointer: in from the corner, onto the button, click
        if 0.7 < lt:
            start = self.v((1700, 1010), (930, 1640))
            p = eio(lin(lt, 0.75, 1.42))
            px, py = lerp(start[0], btn[0], p), lerp(start[1], btn[1], p) - 70 * math.sin(math.pi * p)
            if lt > 2.0:
                q = eio(lin(lt, 2.0, 2.6))
                px, py = px + self.v(300, 200) * q, py + self.v(250, 290) * q
            self.cursor(cv, px, py, clamp(1 - abs(lt - 1.52) / 0.09))

    # ---- scene 3: replay -------------------------------------------------------------------------
    def s_replay(self, cv, t: float, lt: float) -> None:
        self.backdrop(cv, "replay", t)
        flat, shadow, scr = self.laptop(("dark_replay_timeline.png", "dark_replay.png", "dark_replay_whole.png"), video_t=lt + 3)
        sx = lambda fx, fy: (scr[0] + (scr[2] - scr[0]) * fx, scr[1] + (scr[3] - scr[1]) * fy)
        k = eio(lin(lt, 0.3, 2.8))
        pl = Plane.at(lerp(sx(0.50, 0.50), sx(0.74, 0.46), k), self.v((520, 590), (520, 1250)), lerp(self.v(0.64, 0.70), self.v(0.80, 1.0), k),
                      yaw=lerp(19, 9, k), pitch=lerp(6, 3, k), roll=lerp(-1.5, 0, k))
        self.device(cv, pl, flat, shadow, sheen=lin(lt, 0.2, 1.2))
        # the battle, floating over the picture
        bw, bh = 640, 170
        bc = self.glass(bw, bh, 34)
        d = ImageDraw.Draw(bc, "RGBA")
        d.text((30, 20), "BATTLE", font=self.F(24, "black"), fill=CHROME)
        g = eo(lin(lt, 0.9, 2.6))
        a_, b_ = int(96300 + 32150 * g), int(88200 + 8100 * g)
        f = self.F(46, "black")
        d.text((30, 50), "{:,}".format(a_), font=f, fill=ORANGE)
        d.text((bw - 30 - f.getlength("{:,}".format(b_)), 50), "{:,}".format(b_), font=f, fill=CYAN)
        share = a_ / (a_ + b_) + 0.03 * math.sin(lt * 5)
        d.rounded_rectangle((30, 122, bw - 30, 146), 12, fill=BLUE + (255,))
        d.rounded_rectangle((30, 122, 30 + (bw - 60) * share, 146), 12, fill=ORANGE + (255,))
        self.float_card(cv, pl, bc, sx(*self.v((0.62, 0.84), (0.67, 0.88))), self.v(1.0, 1.05), 150, lin(lt, 0.85, 1.15))
        self.scrim(cv, self.v("right", "top"))
        # chat lines and gifts leaving the screen, kept clear of the words
        rnd = random.Random(31)
        for i in range(13):
            born = 0.55 + i * 0.21
            an = (rnd.uniform(0.30, 1.10) if i % 3 else rnd.uniform(-2.8, -2.2)) if self.wide else rnd.uniform(1.0, 2.7)
            dist, fy, rot = rnd.uniform(520, 900), rnd.uniform(0.34, 0.86), rnd.uniform(-7, 7)
            p = (lt - born) / 1.25
            if not 0 < p < 1:
                continue
            o = pl.pt(*sx(0.86, fy))
            e = expo(p * 0.9)
            puts(cv, self.sprite(i), o[0] + math.cos(an) * dist * e, o[1] + math.sin(an) * dist * e * 0.8, self.v(1.0, 0.92) * lerp(0.35, 1.2, e), min(1.0, p * 6, (1 - p) * 3.2), rot * e)
        x, maxw = self.v(1090, 70), self.v(740, 830)
        self.title(cv, lt, x, self.v(240, 330), "REPLAY", [("REPLAY IT", WHITE), ("WITH THE CHAT,", WHITE), ("GIFTS & BATTLES.", ORANGE)],
                   "Every moment, exactly as it happened.", maxw)

    def sprite(self, i: int) -> Image.Image:
        """A chat line or a gift as a pill, for throwing out of the replay."""
        def make():
            gift = i % 3 == 2
            if gift:
                who, what, kind = GIFTS[(i // 3) % len(GIFTS)]
                f1, f2 = self.F(30, "black"), self.F(30, "semi")
                w = int(f1.getlength(who) + f2.getlength(" sent " + what) + 130)
                im = self.glass(w, 76, 38, (255, 140, 40, 250), (255, 230, 190, 255))
                d = ImageDraw.Draw(im, "RGBA")
                glyph(d, kind, 46, 38, 22)
                d.text((84, 14), who, font=f1, fill=WHITE)
                d.text((84 + f1.getlength(who), 14), " sent " + what, font=f2, fill=WHITE)
            else:
                who, what = CHAT[i % len(CHAT)]
                f1, f2 = self.F(28, "black"), self.F(30, "semi")
                w = int(f1.getlength(who) + f2.getlength(what) + 76)
                im = self.glass(w, 70, 35, (24, 18, 64, 244), (255, 255, 255, 90))
                d = ImageDraw.Draw(im, "RGBA")
                d.text((28, 13), who, font=f1, fill=mixc(NAMECOL[i % 6], WHITE, 0.25))
                d.text((42 + f1.getlength(who), 11), what, font=f2, fill=WHITE)
            return im
        return self.memo(("sprite", i), make)

    # ---- scene 4: top gifters --------------------------------------------------------------------
    def s_gifters(self, cv, t: float, lt: float) -> None:
        self.backdrop(cv, "gifters", t)
        k = eio(lt / 2.0)
        if self.wide:
            flat, shadow, _ = self.laptop(("dark_analytics_gifters.png", "dark_gifters.png", "dark_insights_gifts.png"))
            pl = Plane(1400 - 30 * k, 590, 0.62 + 0.04 * k, yaw=-17 + 5 * k, pitch=6 - 2 * k, roll=1)
            centre, size = (-330, 10), 1.08
        else:
            flat, shadow = self.phone(self.phone_screen(("phone_supporters.png", "phone_insights.png", "phone_account.png")))
            pl = Plane(300 + 20 * k, 1340, 0.60 + 0.03 * k, yaw=16 - 5 * k, pitch=5 - 2 * k, roll=-2)
            centre, size = (500, -150), 1.12
        self.device(cv, pl, flat, shadow, sheen=lin(lt, 0.1, 1.0))
        cw, ch = 700, 560
        card = self.glass(cw, ch, 38)
        d = ImageDraw.Draw(card, "RGBA")
        glyph(d, "crown", 54, 50, 22, ORANGE)
        d.text((92, 30), "TOP GIFTERS", font=self.F(30, "black"), fill=CHROME)
        rows = (("Dee Dee", 5702, PINK), ("Gus", 1862, CYAN), ("Bo K", 1565, GREEN), ("Hana", 1450, VIOLET))
        for i, (name, n, col) in enumerate(rows):
            g = eo(lin(lt, 0.30 + i * 0.09, 1.15 + i * 0.09))
            y = 96 + i * 112
            if i == 0:
                d.rounded_rectangle((16, y - 6, cw - 16, y + 100), 26, fill=(255, 153, 51, 46), outline=(255, 153, 51, int(120 + 120 * abs(math.sin(lt * 6)))), width=3)
            d.text((36, y + 22), str(i + 1), font=self.F(40, "black"), fill=ORANGE if i == 0 else CHROME)
            d.ellipse((84, y + 10, 160, y + 86), fill=col + (255,))
            f = self.F(40, "black")
            d.text((122 - f.getlength(name[0]) / 2, y + 48 - 29), name[0], font=f, fill=WHITE)
            d.text((182, y + 4), name, font=self.F(36, "bold"), fill=WHITE)
            x0, x1 = 182, cw - 220
            d.rounded_rectangle((x0, y + 60, x1, y + 78), 9, fill=(52, 42, 110, 255))
            if g > 0.03:
                d.rounded_rectangle((x0, y + 60, x0 + (x1 - x0) * n / 5702 * g, y + 78), 9, fill=(ORANGE if i == 0 else BLUE) + (255,))
            val = "{:,}".format(int(n * g))
            f = self.F(42, "black")
            d.text((cw - 76 - f.getlength(val), y + 20), val, font=f, fill=WHITE)
            glyph(d, "gem", cw - 46, y + 50, 17)
        self.float_card(cv, pl, card, centre, size, 170, lin(lt, 0.12, 0.42))
        top = pl.pt(centre[0] + (cw / 2 - 46) * size, centre[1] + (146 - ch / 2) * size, 170)
        self.burst(cv, lt - 1.0, top, 40, 12, [CYAN, WHITE, ORANGE, (120, 225, 255)], 1100, 0.8, 900, 5)
        self.ring(cv, lt - 1.0, top, 14, 150, CYAN, 0.45, 5)
        self.scrim(cv, self.v("left", "top"))
        self.title(cv, lt, self.v(110, 70), self.v(300, 330), "GIFTERS", [("KNOW YOUR", WHITE), ("TOP GIFTERS.", ORANGE)], "Who gives, who is new, who went quiet.", self.v(760, 830))

    # ---- scene 5: analytics ----------------------------------------------------------------------
    def stat(self, label: str, value: str, col, w: int = 440) -> Image.Image:
        im = self.glass(w, 190, 34)
        d = ImageDraw.Draw(im, "RGBA")
        d.text((34, 26), label, font=self.F(26, "black"), fill=CHROME)
        d.text((32, 64), value, font=self.F(84, "black"), fill=col)
        return im

    def s_analytics(self, cv, t: float, lt: float) -> None:
        self.backdrop(cv, "analytics", t)
        k = eio(lt / 2.0)
        if self.wide:
            flat, shadow, _ = self.laptop(("dark_live_report.png", "dark_analytics_overview.png", "dark_pastlive_stats.png", "dark_dashboard.png"))
            pl = Plane(520 + 30 * k, 590, 0.60 + 0.04 * k, yaw=17 - 5 * k, pitch=6 - 2 * k, roll=-1)
            spots, size = [(-420, -300), (330, -110), (-80, 290)], 1.0
        else:
            flat, shadow = self.phone(self.phone_screen(("phone_insights.png", "phone_account.png", "phone_supporters.png")))
            pl = Plane(300 + 20 * k, 1340, 0.60 + 0.03 * k, yaw=16 - 5 * k, pitch=5 - 2 * k, roll=-2)
            spots, size = [(500, -470), (560, -210), (530, 150)], 1.12
        self.device(cv, pl, flat, shadow, sheen=lin(lt, 0.1, 1.0))
        g = eo(lin(lt, 0.25, 1.25))
        self.float_card(cv, pl, self.stat("DIAMONDS", "{:,}".format(int(13948 * g)), ORANGE), spots[0], size, 170, lin(lt, 0.15, 0.45))
        self.float_card(cv, pl, self.stat("PEAK VIEWERS", "{:,}".format(int(371 * g)), WHITE, 400), spots[1], size, 230, lin(lt, 0.3, 0.6))
        cw, ch = 640, 300
        card = self.glass(cw, ch, 34)
        d = ImageDraw.Draw(card, "RGBA")
        d.text((34, 24), "FOLLOWERS", font=self.F(26, "black"), fill=CHROME)
        f = self.F(40, "black")
        fol = "+{:,}".format(int(6493 * g))
        d.text((cw - 34 - f.getlength(fol), 16), fol, font=f, fill=GREEN)
        vals = [0.08, 0.12, 0.10, 0.20, 0.26, 0.24, 0.38, 0.46, 0.44, 0.60, 0.72, 0.70, 0.86, 1.0]
        draw = lin(lt, 0.45, 1.45) * (len(vals) - 1)
        pts = []
        for i, v in enumerate(vals):
            if i <= draw + 1:
                f_ = clamp(draw - (i - 1))
                vv = vals[i - 1] + (v - vals[i - 1]) * f_ if i else v
                pts.append((40 + (cw - 80) * ((i - 1 + f_) if i else 0) / (len(vals) - 1), ch - 40 - (ch - 130) * vv))
        if len(pts) > 1:
            d.polygon(pts + [(pts[-1][0], ch - 34), (40, ch - 34)], fill=(124, 92, 255, 70))
            d.line(pts, fill=(170, 150, 255, 255), width=7, joint="curve")
            d.ellipse((pts[-1][0] - 12, pts[-1][1] - 12, pts[-1][0] + 12, pts[-1][1] + 12), fill=WHITE)
        self.float_card(cv, pl, card, spots[2], size, 150, lin(lt, 0.4, 0.7))
        self.burst(cv, lt - 1.0, pl.pt(spots[0][0], spots[0][1], 170), 30, 14, [ORANGE, WHITE, CYAN], 900, 0.7, 700, 4)
        self.scrim(cv, self.v("right", "top"))
        self.title(cv, lt, self.v(1130, 70), self.v(300, 330), "ANALYTICS", [("SEE WHAT", WHITE), ("WORKS.", ORANGE)], "Lives and posts, in numbers.", self.v(720, 830))

    # ---- scene 6: share cards --------------------------------------------------------------------
    def share_card(self, name: str, size) -> Image.Image:
        def make():
            im = self.shot((name, "card_recap_square.png", "card_gifters.png"), size).convert("RGBA")
            im.putalpha(rr_mask(size[0], size[1], 34))
            ImageDraw.Draw(im).rounded_rectangle((1, 1, size[0] - 2, size[1] - 2), 34, outline=(255, 255, 255, 90), width=3)
            return im
        return self.memo(("sharecard", name, size), make)

    def s_share(self, cv, t: float, lt: float) -> None:
        self.backdrop(cv, "share", t)
        items = [("card_battle_wide.png", (960, 540), self.v((1470, 810), (640, 1470)), self.v(0.58, 0.64), 9, 0.22),
                 ("card_recap_square.png", (800, 800), self.v((1560, 390), (740, 1090)), self.v(0.52, 0.56), -7, 0.11),
                 ("card_gifters.png", (675, 1200), self.v((1150, 570), (300, 1250)), self.v(0.60, 0.64), -4, 0.0)]
        for i, (name, size, pos, sc, roll, delay) in enumerate(items):
            p = lin(lt, delay, delay + 0.55)
            if p <= 0:
                continue
            e = expo(p)
            im = self.share_card(name, size)
            if 0 < lt - delay - 0.35 < 0.9:
                im = self.sheen(im, (lt - delay - 0.35) / 0.9, 110)
            drift = math.sin(lt * 1.6 + i * 2) * 8
            pl = Plane(pos[0] + (1 - e) * self.v(500, 300), pos[1] + (1 - e) * 420 + drift, sc * (1 + 0.03 * lt), yaw=lerp(-70, -12 + i * 5, e), pitch=lerp(20, 4, e), roll=lerp(roll * 4, roll, e), depth=1800)
            sh = self.memo(("blob",), lambda: self._blob())
            pl.place(cv, sh, (-size[0] * 0.56 + 30, -size[1] * 0.56 + 60, size[0] * 0.56 + 30, size[1] * 0.56 + 60), -80, 0.8 * min(1.0, p * 3))
            pl.place(cv, im, alpha=min(1.0, p * 4))
        self.burst(cv, lt - 1.0, self.v((1330, 560), (520, 1200)), 60, 16, [PINK, ORANGE, WHITE, VIOLET], self.v(1900, 1500), 0.8, 500, 5)
        self.scrim(cv, self.v("left", "top"))
        self.title(cv, lt, self.v(110, 70), self.v(300, 330), "SHARE", [("CARDS & CLIPS,", WHITE), ("READY TO POST.", ORANGE)], "Thank-you cards, battle results, recaps.", self.v(790, 830))

    # ---- scene 7: the phone app ------------------------------------------------------------------
    def s_phone(self, cv, t: float, lt: float) -> None:
        self.backdrop(cv, "phone", t)
        k = eio(lt / 2.0)
        lap, _, _ = self.laptop(("dark_dashboard.png", "dark_live.png"))
        back_ = self.soft("lapdash", lap, 7, 0.45)
        Plane(*self.v((1560 - 40 * k, 600), (760 - 30 * k, 1010)), self.v(0.50, 0.44), yaw=-24, pitch=6, roll=2).place(cv, back_)
        a = self.phone_screen(("phone_account.png", "phone_supporters.png", "phone_insights.png"))
        b = self.phone_screen(("phone_replay.png", "phone_insights.png", "phone_supporters.png"))
        s = eio(lin(lt, 0.95, 1.25))
        scr = a
        if s > 0:
            scr = Image.new("RGB", a.size)
            scr.paste(a, (int(-720 * s), 0))
            scr.paste(b, (int(720 * (1 - s)), 0))
        flat, shadow = self.phone(scr)
        e = expo(lin(lt, 0.0, 0.5))
        pl = Plane(*self.v((1290 + 20 * k, 575 + (1 - e) * 500), (500 + 16 * k, 1270 + (1 - e) * 500)), self.v(0.57, 0.57) * (1 + 0.03 * k), yaw=lerp(-30, -11, e) + 4 * k, pitch=5 - 2 * k, roll=lerp(8, 2, e))
        self.device(cv, pl, flat, shadow, sheen=lin(lt, 0.3, 1.1))
        self.ring(cv, lt - 1.0, pl.pt(0, 0), 100, self.v(700, 640), VIOLET, 0.5, 6)
        self.scrim(cv, self.v("left", "top"))
        self.title(cv, lt, self.v(110, 70), self.v(300, 330), "PHONE APP", [("AND IT'S ON", WHITE), ("YOUR PHONE.", ORANGE)], "A companion app, on your own Wi-Fi.", self.v(800, 830))

    # ---- scene 8: the co-pilot -------------------------------------------------------------------
    def s_copilot(self, cv, t: float, lt: float) -> None:
        self.backdrop(cv, "copilot", t)
        k = eio(lt / 2.0)

        def make():
            shot = self.shot(("copilot.png",), (680, 1120)).filter(ImageFilter.UnsharpMask(2, 60, 2))
            im = Image.new("RGBA", (700, 1140), (0, 0, 0, 0))
            ImageDraw.Draw(im).rounded_rectangle((0, 0, 699, 1139), 30, fill=(20, 22, 34, 255), outline=(120, 124, 150, 255), width=3)
            im.paste(shot, (10, 10), rr_mask(680, 1120, 22))
            return im, self.shadow_of(im)
        panel, shadow = self.memo(("copilot",), make)
        live, lsh = self.phone(self._hook_screen(lt + 6, True))
        Plane(*self.v((190 + 20 * k, 640), (820, 1130)), self.v(0.42, 0.40), yaw=self.v(26, -24), pitch=5, roll=self.v(-3, 3)).place(cv, self.soft_live(live))
        e = expo(lin(lt, 0.0, 0.5))
        pl = Plane(*self.v((560 - 20 * k, 580 + (1 - e) * 400), (330 + 14 * k, 1330 + (1 - e) * 400)), self.v(0.76, 0.80) * (1 + 0.03 * k), yaw=lerp(34, 13, e) - 3 * k, pitch=5 - 2 * k, roll=-1.5)
        self.device(cv, pl, panel, shadow, sheen=lin(lt, 0.25, 1.1))
        tags = (("Questions you missed", -350, 0.45, CYAN), ("Supporters who came back", 30, 0.75, ORANGE), ("Goal reached", -470, 1.05, GREEN))
        for label, y, at, col in tags:
            p = lin(lt, at, at + 0.28)
            if p <= 0:
                continue
            f = self.F(34, "black")
            w = int(f.getlength(label) + 96)

            def mk(label=label, col=col, w=w, f=f):
                im = self.glass(w, 84, 42, (18, 14, 52, 250), col + (255,))
                d = ImageDraw.Draw(im, "RGBA")
                d.ellipse((24, 26, 56, 58), fill=col + (255,))
                d.text((72, 16), label, font=f, fill=WHITE)
                return im
            size = self.v(1.0, 0.92)
            self.float_card(cv, pl, self.memo(("tag", label), mk), (self.v(170, 150) + w * size / 2, y), size, 190, p)
        self.burst(cv, lt - 1.05, pl.pt(200, -470, 190), 26, 18, [GREEN, WHITE], 800, 0.6, 700, 4)
        self.scrim(cv, self.v("right", "top"))
        self.title(cv, lt, self.v(1150, 70), self.v(250, 330), "CO-PILOT", [("A CO-PILOT", WHITE), ("WHILE YOU", WHITE), ("ARE LIVE.", ORANGE)], "It watches the chat. You do the talking.", self.v(720, 830))

    def soft_live(self, live: Image.Image) -> Image.Image:
        a = live.getchannel("A")
        out = Image.blend(live.convert("RGB"), Image.new("RGB", live.size, DARK), 0.35).resize((live.width // 3, live.height // 3)).filter(ImageFilter.GaussianBlur(2)).resize(live.size)
        out = out.convert("RGBA")
        out.putalpha(a)
        return out

    # ---- scene 9: 26 languages -------------------------------------------------------------------
    def lang_img(self, i: int, size: int, fill) -> Image.Image:
        s, face = self.langs[i % len(self.langs)]
        return self.T(s, size, face or "black", fill, shadow=8)

    def s_langs(self, cv, t: float, lt: float) -> None:
        self.backdrop(cv, "langs", t)
        w = self.w
        # walls of names sliding past behind
        rows = self.v(6, 11)
        for r in range(rows):
            size = self.v(64, 62)

            def make(r=r, size=size):
                order = list(range(len(self.langs)))
                random.Random(40 + r).shuffle(order)
                imgs = [self.lang_img(i, size, WHITE) for i in order[:14]]
                strip = Image.new("RGBA", (sum(im.width for im in imgs) + 40 * len(imgs), imgs[0].height + 30), (0, 0, 0, 0))
                x = 0
                for im in imgs:
                    strip.alpha_composite(im, (x, (strip.height - im.height) // 2))
                    x += im.width + 40
                return strip
            strip = self.memo(("wall", r), make)
            y = self.v(26 + r * 176, 230 + r * 152)
            sp = (90 + 40 * (r % 3)) * (1 if r % 2 else -1)
            x = int(-((lt * sp + r * 331) % strip.width))
            a = 0.16 * lin(lt, 0.0, 0.3)
            while x < w:
                put(cv, strip, x, y, a)
                x += strip.width
        cx = w / 2
        puts(cv, self.memo(("langdark",), lambda: self._glow(self.v(2300, 1500), self.v(1300, 1700), (5, 2, 22), 250)), cx, self.v(540, 860), 1, 1)
        puts(cv, self.memo(("langglow",), lambda: self._glow(self.v(1500, 1000), self.v(900, 1100))), cx, self.v(540, 860), 1, 0.9)
        count = max(1, min(26, int(1 + 25 * eo(lin(lt, 0.05, 1.15)) + 0.5)))
        if self.wide:
            self.tx(cv, self.T("THE WHOLE APP, NOW IN", 34, "bold", CHROME, track=0.3, shadow=6), cx - self.F(34, "bold").getlength("THE WHOLE APP, NOW IN") / 2 - 34 * 0.3 * 10, 190, lin(lt, 0.05, 0.3))
            num = self.T(str(count), 330, "black", ORANGE, shadow=12)
            word = self.T("LANGUAGES", 170, "black", WHITE, shadow=12)
            total = 560 + 40 + word.width - 2 * word.info["pad"]
            x0 = cx - total / 2
            pop = 1 + 0.08 * (1 - lin(lt % (1 / 12), 0, 1 / 12)) if lt < 1.15 else 1.0
            puts(cv, num, x0 + 280, 450, pop * lerp(1.5, 1.0, expo(lin(lt, 0.0, 0.25))), lin(lt, 0.0, 0.12))
            self.rise(cv, word, x0 + 600, 450 - 170 * 0.72, lin(lt, 0.12, 0.5))
            ly, lsize, boxw = 760, 120, 900
        else:
            self.tx(cv, self.T("THE WHOLE APP, NOW IN", 34, "bold", CHROME, track=0.24, shadow=6), cx - self.F(34, "bold").getlength("THE WHOLE APP, NOW IN") / 2 - 34 * 0.24 * 10, 400, lin(lt, 0.05, 0.3))
            num = self.T(str(count), 440, "black", ORANGE, shadow=12)
            pop = 1 + 0.08 * (1 - lin(lt % (1 / 12), 0, 1 / 12)) if lt < 1.15 else 1.0
            puts(cv, num, cx, 690, pop * lerp(1.5, 1.0, expo(lin(lt, 0.0, 0.25))), lin(lt, 0.0, 0.12))
            size = self.fit(["LANGUAGES"], 150, 740)
            word = self.T("LANGUAGES", size, "black", WHITE, shadow=12)
            self.rise(cv, word, cx - (word.width - 2 * word.info["pad"]) / 2, 900, lin(lt, 0.12, 0.5))
            ly, lsize, boxw = 1220, 110, 740
        # one name after another, rolling through a window
        p = lin(lt, 0.25, 0.5)
        if p > 0:
            bh = int(lsize * 1.7)
            box = self.glass(boxw, bh, bh // 2, (16, 10, 52, 235), (255, 153, 51, 230))
            step = 4 / FPS
            i = int(lt / step)
            f = (lt - i * step) / step
            for j in (i,):
                im = self.lang_img(j, self.fit_lang(j, lsize, boxw - 110), WHITE)
                roll = (1 - expo(lin(f, 0, 0.5))) * bh * 0.55
                layer = Image.new("RGBA", box.size, (0, 0, 0, 0))
                layer.alpha_composite(im, (int((boxw - im.width) / 2), int((bh - im.height) / 2 + roll)))
                m = ImageChops.multiply(layer.getchannel("A"), self.memo(("rr", boxw, bh, bh // 2), lambda: rr_mask(boxw, bh, bh // 2)))
                layer.putalpha(m.point([int(v * min(1.0, 0.25 + f * 3)) for v in range(256)]))
                box.alpha_composite(layer)
            puts(cv, box, cx, ly, 0.8 + 0.2 * back(p), p)

    def fit_lang(self, i: int, size: int, maxw: float) -> int:
        s, face = self.langs[i % len(self.langs)]
        return self.fit([s], size, maxw, face or "black")

    @staticmethod
    def _glow(w: int, h: int, col=(10, 121, 219), top: int = 120) -> Image.Image:
        a = Image.new("L", (64, 64))
        a.putdata([int(top * max(0.0, 1 - math.hypot((x - 31.5) / 31, (y - 31.5) / 31)) ** 1.6) for y in range(64) for x in range(64)])
        im = Image.new("RGBA", (w, h), col + (0,))
        im.putalpha(a.resize((w, h), Image.Resampling.BICUBIC))
        return im

    # ---- scene 10: the end card ------------------------------------------------------------------
    def s_end(self, cv, t: float, lt: float) -> None:
        self.backdrop(cv, "end", t)
        cx = self.w / 2
        mid = self.v(430, 760)
        # turning rays of light behind the name
        rays = self.memo(("rays",), self._rays)
        r = rays.rotate(lt * 7, Image.Resampling.BICUBIC).resize((self.v(2300, 2100),) * 2, Image.Resampling.BILINEAR)
        put(cv, r, cx - r.width / 2, mid - r.height / 2, 0.55 * lin(lt, 0.0, 0.6))
        puts(cv, self.memo(("endglow",), lambda: self._glow(self.v(1500, 1300), self.v(1000, 1300))), cx, mid, 1, lin(lt, 0, 0.4))
        # the app, out of focus, either side
        e = expo(lin(lt, 0.2, 1.1))
        lap, _, _ = self.laptop(("dark_dashboard.png", "dark_live.png"))
        ph, _ = self.phone(self.phone_screen(("phone_account.png", "phone_supporters.png")))
        drift = math.sin(lt * 0.8) * 8
        if self.wide:
            Plane(250 - (1 - e) * 500, 800 + drift, 0.50, yaw=28, pitch=6, roll=-5).place(cv, self.soft("lapend", lap, 5, 0.40), alpha=e)
            Plane(1700 + (1 - e) * 400, 760 - drift, 0.44, yaw=-26, pitch=5, roll=6).place(cv, self.soft("phend", ph, 5, 0.40), alpha=e)
        else:
            Plane(330, 1790 + (1 - e) * 300 + drift, 0.44, yaw=18, pitch=14, roll=-4).place(cv, self.soft("lapend", lap, 4, 0.40), alpha=e)
            Plane(860, 1740 + (1 - e) * 300 - drift, 0.30, yaw=-22, pitch=6, roll=6).place(cv, self.soft("phend", ph, 4, 0.40), alpha=e)
        d = ImageDraw.Draw(cv, "RGBA")
        # the icon lands
        isz = self.v(180, 230)
        iy = self.v(190, 385)
        p = lin(lt, 0.0, 0.35)
        ic = self.memo(("endicon", isz), lambda: self.rounded_icon(isz * 2))
        self.ring(cv, lt - 0.05, (cx, iy), isz * 0.5, isz * 2.6, WHITE, 0.6, 6)
        self.ring(cv, lt - 2.0, (cx, iy), isz * 0.5, isz * 2.2, ORANGE, 0.6, 5)
        puts(cv, ic, cx, iy, 0.5 * (0.4 + 0.6 * back(p, 2.6)) * (1 + 0.03 * max(0.0, math.sin(lt * math.pi * 2)) ** 6), min(1.0, p * 4))
        self.burst(cv, lt, (cx, iy), 90, 21, [WHITE, ORANGE, CYAN, (255, 210, 120)], self.v(2600, 2200), 1.2, 600, 5)
        self.burst(cv, lt - 2.0, (cx, iy), 50, 22, [WHITE, ORANGE], self.v(1700, 1500), 0.9, 600, 4)
        # the name, with light crossing it
        size = self.fit(["TT HostKit"], self.v(180, 170), self.v(1400, 760))
        name = self.T("TT HostKit", size, "black", (236, 238, 250), shadow=14)
        ny = self.v(415, 640)
        sp = lin(lt, 0.9, 1.9)
        if 0 < sp < 1:
            name = self.sheen_text(name, sp)
        self.slam(cv, name, cx, ny, lin(lt, 0.22, 0.5), 1.7)
        y = ny + size * 0.62
        tag_lines = ["Record every live. Replay it. Grow."] if self.wide else ["Record every live.", "Replay it. Grow."]
        ts = self.v(46, 52)
        for i, s in enumerate(tag_lines):
            p = lin(lt, 0.65 + i * 0.1, 1.0 + i * 0.1)
            im = self.T(s, ts, "semi", ORANGE, shadow=7)
            self.tx(cv, im, cx - (im.width - 2 * im.info["pad"]) / 2, y + i * ts * 1.3 + (1 - eo(p)) * 20, p)
        y += len(tag_lines) * ts * 1.3 + self.v(34, 44)
        # free, for both
        p = lin(lt, 1.05, 1.35)
        ps = self.v(34, 36)
        label = "FREE FOR WINDOWS AND MAC"
        pw_, phh = int(self.F(ps, "black").getlength(label) + ps * 0.12 * (len(label) - 1) + ps * 2.6), int(ps * 2.2)
        if p > 0:
            def mk():
                im = self.glass(pw_, phh, phh // 2, (10, 121, 219, 255), (150, 210, 255, 255))
                t_ = self.T(label, ps, "black", WHITE, track=0.12)
                im.alpha_composite(t_, (int((pw_ - t_.width) / 2), int((phh - t_.height) / 2 - ps * 0.04)))
                return im
            puts(cv, self.memo(("freepill",), mk), cx, y + phh / 2, 0.7 + 0.3 * back(p), min(1.0, p * 4))
        y += phh + self.v(34, 46)
        # the button, breathing on the beat, pressed once
        p = lin(lt, 1.5, 1.85)
        bs = self.v(46, 52)
        bw_, bh_ = int(self.F(bs, "black").getlength("Get it free") + bs * 4.2), int(bs * 2.3)
        by = y + bh_ / 2
        press = clamp(1 - abs(lt - 3.02) / 0.1)
        if p > 0:
            def mkb():
                im = Image.new("RGBA", (bw_, bh_), (0, 0, 0, 0))
                im.paste(mesh(bw_, bh_, [[(255, 190, 90), (255, 160, 60)], [(255, 130, 30), (250, 110, 20)]]), (0, 0), rr_mask(bw_, bh_, bh_ // 2))
                d_ = ImageDraw.Draw(im)
                d_.rounded_rectangle((1, 1, bw_ - 2, bh_ - 2), bh_ // 2, outline=(255, 230, 190, 255), width=3)
                f = self.F(bs, "black")
                tw = f.getlength("Get it free")
                x0 = (bw_ - tw - bs * 1.3) / 2
                d_.text((x0, bh_ / 2 - bs * 0.72), "Get it free", font=f, fill=(30, 12, 60))
                ax, ay = x0 + tw + bs * 0.45, bh_ / 2
                d_.line((ax, ay, ax + bs * 0.8, ay), fill=(30, 12, 60), width=max(4, int(bs * 0.14)))
                d_.line((ax + bs * 0.45, ay - bs * 0.32, ax + bs * 0.82, ay, ax + bs * 0.45, ay + bs * 0.32), fill=(30, 12, 60), width=max(4, int(bs * 0.14)), joint="curve")
                return im
            beat = max(0.0, math.sin((lt % 0.5) / 0.5 * math.pi)) ** 2 if lt > 2 else 0
            glow = self.memo(("btnglow",), lambda: self._glow(int(bw_ * 1.9), int(bh_ * 3.2), (255, 140, 40)))
            puts(cv, glow, cx, by, 1, (0.55 + 0.45 * beat) * p)
            puts(cv, self.memo(("button",), mkb), cx, by, (0.7 + 0.3 * back(p)) * (1 + 0.025 * beat - 0.06 * press), min(1.0, p * 4))
        y += bh_ + self.v(30, 40)
        us = self.fit(["tthostkit.github.io"], self.v(62, 68), self.v(900, 740), "bold")
        p = lin(lt, 1.9, 2.25)
        im = self.T("tthostkit.github.io", us, "bold", WHITE, shadow=8)
        self.tx(cv, im, cx - (im.width - 2 * im.info["pad"]) / 2, y + (1 - eo(p)) * 20, p)
        if p >= 1:
            uw = (im.width - 2 * im.info["pad"]) * lin(lt, 2.25, 2.7)
            d.rounded_rectangle((cx - uw / 2, y + us * 1.42, cx + uw / 2, y + us * 1.42 + 5), 2, fill=ORANGE + (255,))
        y += us * 1.42 + self.v(34, 44)
        fs = self.v(25, 29)
        small = ["No login needed  ·  by KIT (@kit.surii)  ·  Not affiliated with TikTok"] if self.wide else ["No login needed  ·  by KIT (@kit.surii)", "Not affiliated with TikTok"]
        p = lin(lt, 2.4, 2.8)
        for i, s in enumerate(small):
            im = self.T(s, fs, "semi", CHROME, shadow=5)
            self.tx(cv, im, cx - (im.width - 2 * im.info["pad"]) / 2, y + i * fs * 1.5, p * 0.85)
        # the pointer comes and presses the button
        if 2.3 < lt < 4.4:
            start = self.v((1500, 1060), (870, 1500))
            q = eio(lin(lt, 2.35, 2.95))
            px, py = lerp(start[0], cx + bw_ * 0.22, q), lerp(start[1], by + 6, q) - 60 * math.sin(math.pi * q)
            if lt > 3.5:
                o = eio(lin(lt, 3.5, 4.3))
                px, py = px + 300 * o, py + 420 * o
            self.cursor(cv, px, py, press)
        self.ring(cv, lt - 3.02, (cx + bw_ * 0.22, by), 14, 150, WHITE, 0.45, 6)
        self.burst(cv, lt - 3.02, (cx + bw_ * 0.22, by), 44, 23, [WHITE, ORANGE, (255, 220, 150)], 1300, 0.8, 800, 5)
        self.burst(cv, lt - 5.0, (cx, by), 70, 24, [WHITE, ORANGE, CYAN], self.v(2200, 1800), 0.9, 700, 5)

    def sheen_text(self, im: Image.Image, p: float) -> Image.Image:
        out = im.copy()
        a = out.getchannel("A")
        bw = int(im.height * 0.9)
        band = self.memo(("tband", bw, im.height), lambda: self._tband(bw, im.height))
        out.paste(band, (int(lerp(-bw, im.width, p)), 0), band)
        out.putalpha(a)
        return out

    @staticmethod
    def _tband(bw: int, h: int) -> Image.Image:
        g = Image.new("L", (bw, 1))
        g.putdata([int(255 * math.sin(math.pi * i / bw) ** 2) for i in range(bw)])
        band = Image.new("RGBA", (bw, h), (255, 205, 130, 0))
        band.putalpha(g.resize((bw, h)))
        return band

    @staticmethod
    def _rays() -> Image.Image:
        s = 520
        a = Image.new("L", (s, s), 0)
        d = ImageDraw.Draw(a)
        rnd = random.Random(9)
        for i in range(22):
            an = i * 2 * math.pi / 22 + rnd.uniform(-0.05, 0.05)
            wd = rnd.uniform(0.03, 0.09)
            d.polygon([(s / 2, s / 2), (s / 2 + math.cos(an - wd) * s, s / 2 + math.sin(an - wd) * s), (s / 2 + math.cos(an + wd) * s, s / 2 + math.sin(an + wd) * s)], fill=rnd.randrange(40, 110))
        fall = Image.new("L", (64, 64))
        fall.putdata([int(255 * max(0.0, 1 - math.hypot((x - 31.5) / 31, (y - 31.5) / 31)) ** 1.2) for y in range(64) for x in range(64)])
        a = ImageChops.multiply(a.filter(ImageFilter.GaussianBlur(3)), fall.resize((s, s), Image.Resampling.BICUBIC))
        im = Image.new("RGBA", (s, s), (120, 180, 255, 0))
        im.putalpha(a)
        return im

    # ---- one frame, and its finish ---------------------------------------------------------------
    def frame(self, i: int) -> Image.Image:
        t = i / FPS
        cv = Image.new("RGB", (self.w, self.h), DARK)
        name, t0 = [s for s in SCENES if s[1] <= t][-1]
        getattr(self, "s_" + name)(cv, t, t - t0)
        if 4.0 <= t < 22.0:
            self.bug(cv, t)
        return self.finish(cv, t, i)

    def finish(self, cv: Image.Image, t: float, i: int) -> Image.Image:
        w, h = self.w, self.h
        # whip cuts: the old shot is thrown off one way, the new one arrives from the other, both smeared
        for cut, (dx, dy) in WHIPS.items():
            if abs(t - cut) < 0.134:
                p = 1 - abs(t - cut) / 0.134
                sign = -1 if t < cut else 1
                amt = sign * p * p * 0.55
                cv = ImageChops.offset(cv, int(dx * amt * w), int(dy * amt * h))
                r = p * (150 if dx else 190)
                cv = cv.filter(ImageFilter.BoxBlur((r, 0) if dx else (0, r)))
        # a push-in on every hit, and a rush through the lens into the two big cuts
        zoom = 1.0
        for hit, s in FLASHES.items():
            if 0 <= t - hit < 0.4:
                zoom += 0.05 * s * math.exp(-(t - hit) / 0.07)
        for cut in (4.0, 24.0):
            if 0 < cut - t < 0.2:
                zoom += 0.5 * (1 - (cut - t) / 0.2) ** 2.5
        if zoom > 1.004:
            cw_, ch_ = w / zoom, h / zoom
            cv = cv.resize((w, h), Image.Resampling.BILINEAR, box=((w - cw_) / 2, (h - ch_) / 2, (w + cw_) / 2, (h + ch_) / 2))
            if zoom > 1.12:
                cv = Image.blend(cv, cv.filter(ImageFilter.GaussianBlur((zoom - 1) * 26)), 0.6)
        # bloom: what is bright spills a little
        glow = cv.reduce(4).point(self.bloom_lut).filter(ImageFilter.GaussianBlur(9)).resize((w, h), Image.Resampling.BILINEAR)
        cv = ImageChops.add(cv, glow)
        # colour fringes on the hits and through the power-down
        fringe = 0.0
        for hit, s in FLASHES.items():
            if 0 <= t - hit < 0.3:
                fringe = max(fringe, 9 * s * math.exp(-(t - hit) / 0.08))
        if 1.5 <= t < 1.8:
            fringe = max(fringe, 12 * (1 - (t - 1.5) / 0.3))
        if fringe > 0.8:
            r, g, b = cv.split()
            cv = Image.merge("RGB", (ImageChops.offset(r, int(fringe), 0), g, ImageChops.offset(b, -int(fringe), 0)))
        cv = ImageChops.multiply(cv.point(self.grade), self.vignette)
        flash = 0.0
        for hit, s in FLASHES.items():
            if 0 <= t - hit < 0.35:
                flash = max(flash, s * math.exp(-(t - hit) / 0.075))
        for cut in (4.0, 24.0):
            if 0 < cut - t < 0.12:
                flash = max(flash, 0.7 * (1 - (cut - t) / 0.12))
        if flash > 0.02:
            v = int(210 * flash)
            cv = ImageChops.add(cv, Image.new("RGB", (w, h), (v, int(v * 0.94), int(v * 0.86))))
        g = self.grain[i % 3]
        if (i // 3) % 2:
            g = ImageOps.mirror(g)
        return ImageChops.overlay(cv, g)


# ---- making the files -------------------------------------------------------------------------
_FILM: Film | None = None


def _start(shape: str) -> None:
    global _FILM
    _FILM = Film(shape)


def _frame(i: int) -> bytes:
    return _FILM.frame(i).tobytes()


def _ffmpeg() -> str:
    try:
        sys.path.insert(0, str(ROOT))
        from tthostkit import paths
        return paths.find_ffmpeg("")
    except Exception:                                     # noqa: BLE001 - the app may be mid-edit; ffmpeg on PATH will do
        return shutil.which("ffmpeg") or "ffmpeg"


def _workers() -> int:
    return max(1, min(int(os.environ.get("PROMO_WORKERS", "0")) or (os.cpu_count() or 4) - 2, 10))


def render(shape: str, audio: Path) -> Path:
    w, h = SIZES[shape]
    dest = OUT / f"tthostkit_promo_{shape}.mp4"
    cmd = [_ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
           "-i", str(audio), "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-maxrate", "1850k", "-bufsize", "5000k", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", str(SECONDS), str(dest)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    poster_at = int(POSTER_AT * FPS)
    with Pool(_workers(), _start, (shape,)) as pool:
        for i, raw in enumerate(pool.imap(_frame, range(FPS * SECONDS), chunksize=2)):
            if i == poster_at:
                Image.frombytes("RGB", (w, h), raw).save(OUT / f"tthostkit_promo_{shape}.jpg", quality=88)
            p.stdin.write(raw)
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg could not write " + dest.name)
    return dest


def stills(folder: Path, shapes: list[str], step: float = 0.5) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for shape in shapes:
        frames = [int(round(k * step * FPS)) for k in range(int(SECONDS / step))]
        with Pool(_workers(), _start, (shape,)) as pool:
            for i, raw in zip(frames, pool.imap(_frame, frames)):
                Image.frombytes("RGB", SIZES[shape], raw).save(folder / f"{shape}_{i:04d}.jpg", quality=90)


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "stills":
        stills(Path(args[1]), [a for a in args[2:] if a in SIZES] or list(SIZES), float(os.environ.get("PROMO_STEP", "0.5")))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    want = [a for a in args if a in SIZES] or list(SIZES)
    audio = OUT / "_soundtrack.wav"
    t0 = time.time()
    levels = make_audio(audio)
    print(f"soundtrack  peak {levels['peak_db']:.1f} dB  rms {levels['rms_db']:.1f} dB  ({time.time() - t0:.0f} s)")
    SITE.mkdir(parents=True, exist_ok=True)
    for shape in want:
        t0 = time.time()
        f = render(shape, audio)
        for made in (f, f.with_suffix(".jpg")):
            shutil.copy2(made, SITE / made.name)
        print(f"{f.relative_to(ROOT)}  {f.stat().st_size / 1e6:.1f} MB  ({time.time() - t0:.0f} s)")
    audio.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
