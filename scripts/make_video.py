"""Make the 30-second promo video, in two shapes, with its own soundtrack.

    python scripts/make_video.py            both shapes
    python scripts/make_video.py wide       1920x1080, for the website and GitHub
    python scripts/make_video.py tiktok     1080x1920, for TikTok (kept clear of TikTok's buttons and caption)

Writes docs/promo/tthostkit_promo_wide.mp4, docs/promo/tthostkit_promo_tiktok.mp4 and a poster
picture for each. Everything is made here: the pictures are the demo-data screenshots in
docs/images, the motion is drawn frame by frame, and the music is synthesised by this script
(no samples, no one else's recording). ffmpeg puts picture and sound together."""
from __future__ import annotations

import math
import random
import struct
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tthostkit import paths  # noqa: E402

IMG = ROOT / "docs" / "images"
OUT = ROOT / "docs" / "promo"
FONTS = Path(r"C:\Windows\Fonts")
FPS, SECONDS = 30, 30
DARK, INK, BLUE, ORANGE, CHROME, WHITE = (12, 4, 41), (21, 8, 75), (10, 121, 219), (255, 153, 51), (205, 203, 216), (255, 255, 255)

SHAPES = {
    #          size          text x, y   headline, sub, eyebrow   shot box (x, y, w)        safe bottom
    "wide": {"size": (1920, 1080), "tx": 120, "ty": 330, "h": 84, "sub": 34, "eye": 26, "shot": (1010, 240, 790), "panel": (790, 600), "bar": 1068},
    "tiktok": {"size": (1080, 1920), "tx": 80, "ty": 250, "h": 96, "sub": 40, "eye": 30, "shot": (80, 820, 900), "panel": (900, 690), "bar": 1908},
}

# (start, end, eyebrow, headline lines [(text, orange?)], line under, pictures)
SCENES = [
    (0, 4, "", [("A TikTok live ends.", False), ("And it's gone.", True)], "Not any more.", []),
    (4, 8, "Record", [("Record any public", False), ("TikTok live.", False), ("No login.", True)], "Add a username. It records by itself.", "record"),
    (8, 12, "Replay", [("Replay it with", False), ("the chat, gifts", False), ("and battles.", True)], "Every moment, exactly as it happened.", "replay"),
    (12, 16, "Gifters", [("Know your", False), ("top gifters.", True)], "Who gives, who is new, who went quiet.", "gifters"),
    (16, 20, "Analytics", [("See what works.", False), ("Do more of it.", True)], "Best times, length, battles and goals.", "analytics"),
    (20, 24, "Share", [("Cards and clips,", False), ("ready to post.", True)], "Thank-you cards, battle results, recaps.", ["card_gifters.png", "card_recap_square.png"]),
]
END = (24, 30)


def font(size: int, weight: str = "bold") -> ImageFont.FreeTypeFont:
    for name in {"black": ["seguibl.ttf", "segoeuib.ttf"], "bold": ["segoeuib.ttf"], "semi": ["seguisb.ttf", "segoeui.ttf"], "regular": ["segoeui.ttf"]}[weight] + ["arial.ttf"]:
        try:
            return ImageFont.truetype(str(FONTS / name), size)
        except OSError:
            continue
    return ImageFont.load_default()


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


# ---- the soundtrack ---------------------------------------------------------------------------
def make_audio(path: Path) -> None:
    """A 30-second bed at 120 beats a minute: a soft pad that is there from the start, a kick and bass
    from second 4, hats and claps from 8, a plucked line from 12, a lift into the last scene and a
    held chord to finish. Scenes change every 4 seconds, which is every second bar."""
    sr = 44100
    n = sr * SECONDS
    left = [0.0] * n
    right = [0.0] * n
    rnd = random.Random(7)
    tau = 2 * math.pi
    chords = [(220.00, 261.63, 329.63), (174.61, 220.00, 261.63), (261.63, 329.63, 392.00), (196.00, 246.94, 293.66)]  # Am F C G
    bar = 2.0

    def add(i: int, v: float, pan: float = 0.0) -> None:
        if 0 <= i < n:
            left[i] += v * (1 - max(0.0, pan))
            right[i] += v * (1 + min(0.0, pan))

    # pad: three notes of each chord, two slightly detuned sines each, slow in and out
    for b in range(int(SECONDS / bar)):
        notes = chords[b % 4]
        start = int(b * bar * sr)
        length = int(bar * sr)
        level = 0.055 if b < 2 else 0.07
        for f in notes:
            for det, pan in ((0.997, -0.5), (1.003, 0.5)):
                w = tau * f * det / sr
                for k in range(length):
                    env = min(1.0, k / (0.25 * sr)) * min(1.0, (length - k) / (0.25 * sr))
                    add(start + k, math.sin(w * k) * env * level, pan)
    # bass: the chord's root an octave down, on every beat from second 4
    for b in range(2, 14):
        root = chords[b % 4][0] / 2
        for beat in range(4):
            start = int((b * bar + beat * 0.5) * sr)
            w = tau * root / sr
            for k in range(int(0.42 * sr)):
                env = math.exp(-k / (0.16 * sr)) * min(1.0, k / 200)
                s = math.sin(w * k) + 0.35 * math.sin(2 * w * k) + 0.15 * math.sin(3 * w * k)
                add(start + k, s * env * 0.20)
    # kick on every beat from second 4 to 28
    for beat in range(8, 56):
        start = int(beat * 0.5 * sr)
        ph = 0.0
        for k in range(int(0.22 * sr)):
            f = 48 + 90 * math.exp(-k / (0.018 * sr))
            ph += tau * f / sr
            add(start + k, math.sin(ph) * math.exp(-k / (0.07 * sr)) * 0.55)
    # hats on the off-beats and claps on beats 2 and 4, from second 8
    for beat in range(16, 56):
        start = int((beat * 0.5 + 0.25) * sr)
        prev = 0.0
        for k in range(int(0.05 * sr)):
            x = rnd.uniform(-1, 1)
            hp = x - prev            # a crude high-pass: only the hiss is kept
            prev = x
            add(start + k, hp * math.exp(-k / (0.012 * sr)) * 0.07, 0.3 if beat % 2 else -0.3)
        if beat % 2 == 1:
            start = int(beat * 0.5 * sr)
            for k in range(int(0.14 * sr)):
                add(start + k, rnd.uniform(-1, 1) * math.exp(-k / (0.035 * sr)) * 0.13)
    # a plucked line over the chords from second 12
    steps = [0, 1, 2, 1, 2, 1, 0, 2]
    for b in range(6, 14):
        notes = chords[b % 4]
        for s8 in range(8):
            f = notes[steps[s8]] * 2
            start = int((b * bar + s8 * 0.25) * sr)
            w = tau * f / sr
            for k in range(int(0.22 * sr)):
                env = math.exp(-k / (0.06 * sr)) * min(1.0, k / 80)
                add(start + k, (math.sin(w * k) + 0.3 * math.sin(2 * w * k)) * env * 0.075, 0.4 if s8 % 2 else -0.4)
    # a rising hiss into second 4 and into second 24
    for hit in (4.0, 24.0):
        start = int((hit - 1.5) * sr)
        prev = 0.0
        for k in range(int(1.5 * sr)):
            x = rnd.uniform(-1, 1)
            prev = prev * 0.85 + x * 0.15
            add(start + k, (x - prev) * (k / (1.5 * sr)) ** 2 * 0.10)
    # the last chord, held, with a soft bell on top
    start = 24 * sr
    for f in (220.00, 329.63, 440.00, 659.25):
        w = tau * f / sr
        for k in range(6 * sr):
            add(start + k, math.sin(w * k) * math.exp(-k / (2.2 * sr)) * 0.05)
    # level, a gentle limiter, and a fade at each end
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        out = bytearray()
        for i in range(n):
            fade = min(1.0, i / (0.05 * sr)) * min(1.0, (n - i) / (1.6 * sr))
            lv = math.tanh(left[i] * 1.5) * fade
            rv = math.tanh(right[i] * 1.5) * fade
            out += struct.pack("<hh", int(lv * 30000), int(rv * 30000))
        wf.writeframes(bytes(out))


# ---- the picture ------------------------------------------------------------------------------
def background(w: int, h: int) -> Image.Image:
    """The dark indigo ground with a faint grid and blue points, as on the website."""
    im = Image.new("RGB", (w, h), DARK)
    glow = Image.new("RGB", (w, h), DARK)
    d = ImageDraw.Draw(glow)
    for cx, cy, r, col in ((0.1, 0.05, 0.5, BLUE), (0.95, 0.9, 0.45, (59, 31, 184))):
        rr = int(r * max(w, h))
        d.ellipse((cx * w - rr, cy * h - rr, cx * w + rr, cy * h + rr), fill=tuple(int(c * 0.45) for c in col))
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(max(w, h) // 6)), 0.8)
    d = ImageDraw.Draw(im, "RGBA")
    step = 80
    for x in range(0, w, step):
        d.line((x, 0, x, h), fill=(255, 255, 255, 9))
    for y in range(0, h, step):
        d.line((0, y, w, y), fill=(255, 255, 255, 9))
    for x in range(0, w, step * 2):
        for y in range(0, h, step * 2):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(61, 147, 230, 90))
    return im


def card(path: Path, width: int, radius: int = 22) -> Image.Image:
    """A screenshot as a rounded card with a thin light edge and a soft shadow around it (RGBA)."""
    shot = Image.open(path).convert("RGB")
    shot = shot.resize((width, round(shot.height * width / shot.width)), Image.LANCZOS)
    mask = Image.new("L", shot.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, shot.width - 1, shot.height - 1), radius, fill=255)
    pad = 70
    out = Image.new("RGBA", (shot.width + pad * 2, shot.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 18, pad + shot.width, pad + shot.height + 18), radius, fill=170)
    out.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(28)))
    edge = Image.new("RGBA", shot.size, (0, 0, 0, 0))
    ImageDraw.Draw(edge).rounded_rectangle((0, 0, shot.width - 1, shot.height - 1), radius, outline=(255, 255, 255, 70), width=2)
    rgba = shot.convert("RGBA")
    rgba.alpha_composite(edge)
    out.paste(rgba, (pad, pad), mask)
    return out


def faded(im: Image.Image, a: float) -> Image.Image:
    if a >= 0.999:
        return im
    out = im.copy()
    out.putalpha(im.getchannel("A").point(lambda v: int(v * max(0.0, a))))
    return out


class Film:
    def __init__(self, shape: str):
        self.k = SHAPES[shape]
        self.shape = shape
        self.w, self.h = self.k["size"]
        self.bg = background(self.w, self.h)
        self.f_head = font(self.k["h"], "black")
        self.f_sub = font(self.k["sub"], "semi")
        self.f_eye = font(self.k["eye"], "bold")
        self.f_brand = font(40 if shape == "wide" else 44, "black")
        self.icon = Image.open(ROOT / "assets" / "app_512.png").convert("RGBA")
        self.cards: dict[tuple, Image.Image] = {}
        self.fonts: dict[tuple, ImageFont.FreeTypeFont] = {}
        pw, ph = self.k["panel"]
        sh = Image.new("L", (pw + 140, ph + 140), 0)
        ImageDraw.Draw(sh).rounded_rectangle((70, 88, 70 + pw, 88 + ph), 26, fill=180)
        self.shadow = Image.new("RGBA", sh.size, (0, 0, 0, 0))
        self.shadow.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(30)))
        grad = Image.linear_gradient("L").resize((64, 64))
        self.video = Image.composite(Image.new("RGB", (64, 64), (255, 94, 138)), Image.new("RGB", (64, 64), (72, 38, 190)), grad)

    def F(self, size: float, weight: str = "bold") -> ImageFont.FreeTypeFont:
        key = (int(size), weight)
        if key not in self.fonts:
            self.fonts[key] = font(int(size), weight)
        return self.fonts[key]

    # ---- the drawn panels: what the app does, shown moving ------------------------------------
    def panel(self, kind: str, lt: float) -> Image.Image:
        pw, ph = self.k["panel"]
        u = pw / 820
        im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, pw - 1, ph - 1), int(26 * u), fill=(20, 13, 56, 255), outline=(255, 255, 255, 60), width=2)
        for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
            d.ellipse(((26 + i * 26) * u, 22 * u, (40 + i * 26) * u, 36 * u), fill=c)
        d.text((122 * u, 13 * u), {"record": "Live", "replay": "Replay", "gifters": "Top gifters", "analytics": "Analytics"}[kind],
               font=self.F(22 * u, "semi"), fill=CHROME)
        d.line((0, 58 * u, pw, 58 * u), fill=(255, 255, 255, 30))
        getattr(self, "p_" + kind)(im, d, lt, u, pw, ph)
        return im

    def avatar(self, d, x, y, r, name, col) -> None:
        d.ellipse((x, y, x + 2 * r, y + 2 * r), fill=col)
        f = self.F(r * 1.05, "black")
        d.text((x + r - d.textlength(name[0], font=f) / 2, y + r - f.size * 0.68), name[0], font=f, fill=WHITE)

    def tick(self, d, x, y, s, label, f, a) -> None:
        if a <= 0:
            return
        d.ellipse((x, y, x + s, y + s), fill=(39, 174, 96))
        d.line((x + s * 0.26, y + s * 0.52, x + s * 0.44, y + s * 0.70, x + s * 0.76, y + s * 0.32), fill=WHITE, width=max(2, int(s * 0.13)))
        d.text((x + s * 1.4, y + (s - f.size) / 2 - f.size * 0.12), label, font=f, fill=WHITE)

    PEOPLE = (("Nova Rivera", "@nova.demo", (255, 94, 138)), ("Gus Park", "@gus.demo", (10, 121, 219)), ("Hana Lee", "@hana.demo", (124, 92, 255)))

    def p_record(self, im, d, lt, u, pw, ph) -> None:
        live = lt >= 1.0
        for i, (name, handle, col) in enumerate(self.PEOPLE):
            y = (84 + i * 112) * u
            d.rounded_rectangle((24 * u, y, pw - 24 * u, y + 96 * u), int(18 * u), fill=(33, 24, 84))
            if i == 0 and live:
                pulse = (lt * 1.6) % 1.0
                rr = (34 + 14 * pulse) * u
                cx, cy = 80 * u, y + 48 * u
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 70, 90, int(200 * (1 - pulse))), width=int(4 * u))
            self.avatar(d, 48 * u, y + 16 * u, 32 * u, name, col)
            d.text((130 * u, y + 16 * u), name, font=self.F(30 * u, "bold"), fill=WHITE)
            d.text((130 * u, y + 54 * u), handle, font=self.F(22 * u, "semi"), fill=CHROME)
            if i == 0 and live:
                secs = int((lt - 1.0) * 6) + 1
                label = "LIVE  ·  REC 00:%02d" % secs
                f = self.F(24 * u, "black")
                w = d.textlength(label, font=f) + 66 * u
                grow = ease((lt - 1.0) / 0.3)
                x0 = pw - 44 * u - w
                d.rounded_rectangle((x0, y + 24 * u, x0 + w, y + 72 * u), int(24 * u), fill=(226, 44, 68))
                if int(lt * 2.5) % 2 == 0:
                    d.ellipse((x0 + 20 * u, y + 39 * u, x0 + 38 * u, y + 57 * u), fill=WHITE)
                d.text((x0 + 50 * u, y + 30 * u), label, font=f, fill=WHITE)
                if grow < 1:
                    d.rounded_rectangle((x0, y + 24 * u, x0 + w, y + 72 * u), int(24 * u), outline=WHITE, width=int(3 * u))
            else:
                f = self.F(22 * u, "bold")
                label = "Watching"
                w = d.textlength(label, font=f) + 44 * u
                d.rounded_rectangle((pw - 44 * u - w, y + 26 * u, pw - 44 * u, y + 70 * u), int(22 * u), fill=(52, 42, 110))
                d.text((pw - 22 * u - w, y + 32 * u), label, font=f, fill=CHROME)
        y = 430 * u
        if live:                                                    # the file growing on the PC
            a = ease((lt - 1.2) / 0.4)
            d.rounded_rectangle((24 * u, y, pw - 24 * u, y + 70 * u), int(16 * u), fill=(12, 4, 41), outline=(255, 153, 51, int(255 * a)), width=2)
            d.text((48 * u, y + 18 * u), "nova.demo  live.mp4", font=self.F(24 * u, "semi"), fill=WHITE)
            size = "%d MB" % (4 + (lt - 1.0) * 31)
            f = self.F(24 * u, "black")
            d.text((pw - 48 * u - d.textlength(size, font=f), y + 18 * u), size, font=f, fill=ORANGE)
        f = self.F(24 * u, "bold")
        self.tick(d, 30 * u, 526 * u, 34 * u, "No TikTok login", f, lt - 1.7)
        self.tick(d, pw / 2 + 6 * u, 526 * u, 34 * u, "Chat and gifts saved", f, lt - 2.1)

    CHAT = (("Hana", (124, 92, 255), "hi from Leeds!", False), ("Gus", (10, 121, 219), "sent Rose x10", True), ("Bo K", (39, 174, 96), "play that again", False),
            ("Dee Dee", (255, 94, 138), "followed the host", False), ("Fay", (255, 153, 51), "sent Galaxy x1", True), ("Hana", (124, 92, 255), "battle time!!", False),
            ("Gus", (10, 121, 219), "we got this", False))

    def p_replay(self, im, d, lt, u, pw, ph) -> None:
        vx, vy, vw, vh = int(24 * u), int(82 * u), int(pw * 0.50), int(ph - 106 * u)
        vid = self.video.resize((vw, vh), Image.BILINEAR).convert("RGBA")
        mask = Image.new("L", (vw, vh), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, vw - 1, vh - 1), int(18 * u), fill=255)
        im.paste(vid, (vx, vy), mask)
        self.avatar(d, vx + 18 * u, vy + 18 * u, 24 * u, "Nova", (20, 13, 56))
        d.text((vx + 78 * u, vy + 24 * u), "Nova Rivera", font=self.F(24 * u, "bold"), fill=WHITE)
        # the battle score, moving
        bx0, bx1, by = vx + 18 * u, vx + vw - 18 * u, vy + 92 * u
        share = 0.5 + 0.16 * math.sin(lt * 1.3)
        d.rounded_rectangle((bx0, by, bx1, by + 22 * u), int(11 * u), fill=(10, 121, 219))
        d.rounded_rectangle((bx0, by, bx0 + (bx1 - bx0) * share, by + 22 * u), int(11 * u), fill=(255, 153, 51))
        d.text((bx0, by + 28 * u), "%d" % (1200 + lt * 420), font=self.F(22 * u, "black"), fill=WHITE)
        r = "%d" % (1100 + lt * 300)
        d.text((bx1 - d.textlength(r, font=self.F(22 * u, "black")), by + 28 * u), r, font=self.F(22 * u, "black"), fill=WHITE)
        cx, cy, s = vx + vw / 2, vy + vh / 2 + 20 * u, 44 * u
        d.ellipse((cx - s, cy - s, cx + s, cy + s), fill=(255, 255, 255, 235))
        d.polygon((cx - s * 0.28, cy - s * 0.45, cx - s * 0.28, cy + s * 0.45, cx + s * 0.5, cy), fill=(72, 38, 190))
        # the scrub bar
        sy_ = vy + vh - 44 * u
        pos = 0.18 + 0.16 * lt
        d.rounded_rectangle((bx0, sy_, bx1, sy_ + 8 * u), int(4 * u), fill=(255, 255, 255, 90))
        d.rounded_rectangle((bx0, sy_, bx0 + (bx1 - bx0) * pos, sy_ + 8 * u), int(4 * u), fill=WHITE)
        px = bx0 + (bx1 - bx0) * pos
        d.ellipse((px - 11 * u, sy_ - 7 * u, px + 11 * u, sy_ + 15 * u), fill=WHITE)
        d.text((bx0, sy_ + 14 * u), "0:%02d:%02d" % (12 + int(lt * 3), int(lt * 47) % 60), font=self.F(18 * u, "semi"), fill=WHITE)
        # the chat, arriving as it did on the night
        x = vx + vw + 22 * u
        shown = min(len(self.CHAT), int((lt - 0.3) / 0.42) + 1) if lt > 0.3 else 0
        rows = self.CHAT[max(0, shown - 6):shown]
        y = 86 * u
        for name, col, text, gift in rows:
            if gift:
                d.rounded_rectangle((x - 8 * u, y - 4 * u, pw - 20 * u, y + 70 * u), int(14 * u), fill=(84, 52, 20), outline=ORANGE, width=2)
            d.text((x + 6 * u, y), name, font=self.F(21 * u, "black"), fill=ORANGE if gift else col)
            d.text((x + 6 * u, y + 30 * u), text, font=self.F(24 * u, "semi"), fill=WHITE)
            y += 82 * u

    GIFTERS = (("Gus", 1268, (10, 121, 219), ""), ("Hana", 1153, (124, 92, 255), "NEW"), ("Bo K", 863, (39, 174, 96), ""), ("Dee Dee", 539, (255, 94, 138), ""), ("Fay", 435, (255, 153, 51), "BACK"))

    def p_gifters(self, im, d, lt, u, pw, ph) -> None:
        for i, (name, n, col, tag) in enumerate(self.GIFTERS):
            g = ease((lt - 0.35 - i * 0.13) / 0.9)
            y = (82 + i * 100) * u
            d.text((30 * u, y + 22 * u), str(i + 1), font=self.F(34 * u, "black"), fill=ORANGE if i == 0 else CHROME)
            self.avatar(d, 74 * u, y + 10 * u, 34 * u, name, col)
            d.text((162 * u, y + 4 * u), name, font=self.F(28 * u, "bold"), fill=WHITE)
            if tag and g > 0.9:
                f = self.F(17 * u, "black")
                tx = 162 * u + d.textlength(name, font=self.F(28 * u, "bold")) + 14 * u
                d.rounded_rectangle((tx, y + 10 * u, tx + d.textlength(tag, font=f) + 20 * u, y + 38 * u), int(14 * u), fill=(39, 174, 96))
                d.text((tx + 10 * u, y + 12 * u), tag, font=f, fill=WHITE)
            x0, x1 = 162 * u, pw - 150 * u
            d.rounded_rectangle((x0, y + 50 * u, x1, y + 70 * u), int(10 * u), fill=(44, 34, 100))
            w = (x1 - x0) * n / 1268 * g
            if w > 20 * u:
                d.rounded_rectangle((x0, y + 50 * u, x0 + w, y + 70 * u), int(10 * u), fill=ORANGE if i == 0 else BLUE)
            v = "{:,}".format(int(n * g))
            f = self.F(30 * u, "black")
            d.text((pw - 34 * u - d.textlength(v, font=f), y + 34 * u), v, font=f, fill=WHITE)

    BARS = (22, 35, 18, 48, 30, 62, 41, 55, 28, 74, 46, 88, 60, 100)

    def p_analytics(self, im, d, lt, u, pw, ph) -> None:
        tiles = (("Diamonds", "{:,}".format(int(12480 * ease((lt - 0.3) / 1.2)))), ("Best time", "Thu 20:00"), ("Top gifter", "Gus"))
        tw = (pw - 48 * u - 2 * 16 * u) / 3
        for i, (label, value) in enumerate(tiles):
            x = 24 * u + i * (tw + 16 * u)
            d.rounded_rectangle((x, 82 * u, x + tw, 196 * u), int(16 * u), fill=(33, 24, 84))
            d.text((x + 18 * u, 94 * u), label.upper(), font=self.F(17 * u, "black"), fill=CHROME)
            d.text((x + 18 * u, 126 * u), value, font=self.F(38 * u, "black"), fill=ORANGE if i == 0 else WHITE)
        x0, x1, y0, y1 = 44 * u, pw - 44 * u, 236 * u, ph - 62 * u
        for k in range(4):
            yy = y0 + (y1 - y0) * k / 3
            d.line((x0, yy, x1, yy), fill=(255, 255, 255, 26))
        step = (x1 - x0) / len(self.BARS)
        best = self.BARS.index(max(self.BARS))
        for i, v in enumerate(self.BARS):
            g = ease((lt - 0.4 - i * 0.07) / 0.7)
            h = (y1 - y0) * v / 100 * g
            if h > 4:
                d.rounded_rectangle((x0 + i * step + step * 0.18, y1 - h, x0 + (i + 1) * step - step * 0.18, y1), int(7 * u), fill=ORANGE if i == best else BLUE)
        d.text((x0, y1 + 12 * u), "Diamonds, live by live", font=self.F(20 * u, "semi"), fill=CHROME)
        f = self.F(20 * u, "black")
        if lt > 1.9:
            d.text((x1 - d.textlength("Your best live", font=f), y0 - 30 * u), "Your best live", font=f, fill=ORANGE)

    def get_card(self, name: str, width: int) -> Image.Image:
        key = (name, width)
        if key not in self.cards:
            self.cards[key] = card(IMG / name, width)
        return self.cards[key]

    def text(self, d: ImageDraw.ImageDraw, xy, s: str, f, col, a: float, dy: float = 0.0) -> None:
        d.text((xy[0], xy[1] + dy), s, font=f, fill=col + (int(255 * max(0.0, min(1.0, a))),))

    def frame(self, t: float) -> Image.Image:
        im = self.bg.copy().convert("RGBA")
        over = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(over)
        k = self.k
        if t >= END[0]:
            self.ending(im, d, t - END[0])
        else:
            sc = next(s for s in SCENES if s[0] <= t < s[1])
            lt, dur = t - sc[0], sc[1] - sc[0]
            out = 1 - ease((lt - (dur - 0.35)) / 0.35) if lt > dur - 0.35 else 1.0     # everything leaves together
            self.pictures(im, sc[5], lt, out)
            x, y = k["tx"], k["ty"]
            if not sc[5]:                                                               # the opening: bigger, lower
                y = int(self.h * (0.33 if self.shape == "wide" else 0.30))
            if sc[2]:
                a = ease(lt / 0.35) * out
                d.rectangle((x, y - 26, x + 60, y - 20), fill=ORANGE + (int(255 * a),))
                self.text(d, (x, y), sc[2].upper(), self.f_eye, CHROME, a)
                y += int(k["eye"] * 2.2)
            lh = int(k["h"] * 1.12)
            for i, (line, orange) in enumerate(sc[3]):
                start = 0.12 + i * 0.16 + (0.9 if not sc[5] and i == 1 else 0)          # "And it's gone." lands a beat later
                a = ease((lt - start) / 0.4)
                self.text(d, (x, y + i * lh), line, self.f_head, ORANGE if orange else WHITE, a * out, (1 - a) * 46)
            y += len(sc[3]) * lh + int(k["sub"] * 0.6)
            start = 2.5 if not sc[5] else 0.75
            a = ease((lt - start) / 0.45)
            self.text(d, (x, y), sc[4], self.f_sub, WHITE if not sc[5] else CHROME, a * out, (1 - a) * 30)
            self.brand(im, d, min(1.0, ease(t / 0.6)))
        im.alpha_composite(over)
        d2 = ImageDraw.Draw(im)
        d2.rectangle((0, k["bar"], int(self.w * t / SECONDS), k["bar"] + 12), fill=ORANGE)   # how far through
        return im.convert("RGB")

    def brand(self, im: Image.Image, d: ImageDraw.ImageDraw, a: float) -> None:
        s = 64 if self.shape == "wide" else 72
        x, y = self.k["tx"], (70 if self.shape == "wide" else 120)
        ic = self.icon.resize((s, s), Image.LANCZOS)
        mask = Image.new("L", (s, s), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, s - 1, s - 1), 14, fill=int(255 * a))
        im.paste(ic, (x, y), mask)
        self.text(d, (x + s + 18, y + (s - self.f_brand.size) // 2 - 6), "TT HostKit", self.f_brand, WHITE, a)

    def pictures(self, im: Image.Image, names: list[str], lt: float, out: float) -> None:
        if not names:
            return
        sx, sy, sw = self.k["shot"]
        a = ease((lt - 0.2) / 0.55)
        if isinstance(names, str):
            c = self.shadow.copy()
            c.alpha_composite(self.panel(names, lt), (70, 70))
            if self.shape == "wide":
                x, y = sx + int((1 - a) * 220) - 70, sy - 70 + int(lt * -6)             # slides in from the right, then drifts
            else:
                x, y = sx - 70, sy - 70 + int((1 - a) * 240) + int(lt * -6)              # rises from below
            im.alpha_composite(faded(c, a * out), (x, y))
            return
        # two share cards, the tall one in front
        tall = self.get_card(names[0], int(sw * (0.36 if self.shape == "wide" else 0.5)))
        square = self.get_card(names[1], int(sw * (0.5 if self.shape == "wide" else 0.6)))
        b = ease((lt - 0.45) / 0.55)
        if self.shape == "wide":
            im.alpha_composite(faded(square, b * out), (sx + 330, sy + 150 + int((1 - b) * 160)))
            im.alpha_composite(faded(tall, a * out), (sx + 20, sy - 60 + int((1 - a) * 200)))
        else:
            im.alpha_composite(faded(square, b * out), (sx + 380, sy + 240 + int((1 - b) * 200)))
            im.alpha_composite(faded(tall, a * out), (sx - 40, sy - 60 + int((1 - a) * 240)))

    def ending(self, im: Image.Image, d: ImageDraw.ImageDraw, lt: float) -> None:
        cx = self.w // 2
        top = int(self.h * (0.17 if self.shape == "wide" else 0.24))
        a = ease(lt / 0.5)
        s = int((190 if self.shape == "wide" else 240) * (0.86 + 0.14 * a))
        ic = self.icon.resize((s, s), Image.LANCZOS)
        mask = Image.new("L", (s, s), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, s - 1, s - 1), int(s * 0.22), fill=int(255 * a))
        im.paste(ic, (cx - s // 2, top), mask)
        y = top + (190 if self.shape == "wide" else 240) + 40

        def centred(s_: str, f, col, start: float, y_: int) -> None:
            aa = ease((lt - start) / 0.45)
            w_ = d.textlength(s_, font=f)
            self.text(d, (cx - w_ / 2, y_), s_, f, col, aa, (1 - aa) * 36)
        big = font(128 if self.shape == "wide" else 132, "black")
        centred("TT HostKit", big, WHITE, 0.25, y)
        y += int(big.size * 1.42)
        tag = font(48 if self.shape == "wide" else 50, "semi")
        if self.shape == "wide":
            centred("Record any TikTok live. Replay it. Grow.", tag, ORANGE, 0.6, y)
            y += int(tag.size * 2.1)
        else:
            centred("Record any TikTok live.", tag, ORANGE, 0.6, y)
            centred("Replay it. Grow.", tag, ORANGE, 0.75, y + int(tag.size * 1.25))
            y += int(tag.size * 3.4)
        aa = ease((lt - 1.1) / 0.45)
        pf = font(40 if self.shape == "wide" else 44, "black")
        label = "Free for Windows  ·  no login"
        pw = d.textlength(label, font=pf) + 80
        d.rounded_rectangle((cx - pw / 2, y, cx + pw / 2, y + pf.size + 44), (pf.size + 44) // 2, fill=BLUE + (int(255 * aa),))
        self.text(d, (cx - pw / 2 + 40, y + 16), label, pf, WHITE, aa)
        y += pf.size + 44 + 48
        centred("tthostkit.github.io", font(44 if self.shape == "wide" else 48, "bold"), WHITE, 1.5, y)


def render(shape: str, audio: Path) -> Path:
    film = Film(shape)
    dest = OUT / f"tthostkit_promo_{shape}.mp4"
    ffmpeg = paths.find_ffmpeg("")
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{film.w}x{film.h}", "-r", str(FPS), "-i", "-",
           "-i", str(audio), "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-movflags", "+faststart", "-shortest", str(dest)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    poster_at = int(5.6 * FPS)
    for i in range(FPS * SECONDS):
        fr = film.frame(i / FPS)
        if i == poster_at:
            fr.save(OUT / f"tthostkit_promo_{shape}.jpg", quality=86)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg could not write " + dest.name)
    return dest


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    want = [a for a in sys.argv[1:] if a in SHAPES] or list(SHAPES)
    audio = OUT / "_soundtrack.wav"
    make_audio(audio)
    for shape in want:
        f = render(shape, audio)
        print(f"{f.relative_to(ROOT)}  {f.stat().st_size / 1e6:.1f} MB")
    audio.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
