"""Make the vertical promo poster (1080x1920, ready to post on TikTok) and a wide banner for
GitHub from the logo and demo-data screenshots.

    .venv\\Scripts\\python -X utf8 scripts\\make_promo.py
Writes docs/promo/tthostkit_promo_vertical.png and docs/promo/tthostkit_banner.png."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "promo"
IMG = ROOT / "docs" / "images"
FONTS = Path(r"C:\Windows\Fonts")
# Leasha's colours, as on the website: the dark ground and indigo, blue as a fill, orange for accent words.
INK, INDIGO, BLUE, ORANGE, CHROME, WHITE = (12, 4, 41), (21, 8, 75), (10, 121, 219), (255, 153, 51), (205, 203, 216), (255, 255, 255)
GLOW = (59, 31, 184)        # a lighter indigo, only for the soft glows behind everything
PANEL = (36, 18, 110)       # a lifted indigo for the second kind of chip
BLUE_TEXT = (8, 102, 189)   # the blue that is safe for words on white


def font(size: int, weight: str = "bold") -> ImageFont.FreeTypeFont:
    for name in {"black": ["seguibl.ttf", "segoeuib.ttf"], "bold": ["segoeuib.ttf", "seguisb.ttf"],
                 "semi": ["seguisb.ttf", "segoeui.ttf"], "regular": ["segoeui.ttf"]}[weight] + ["arial.ttf"]:
        try:
            return ImageFont.truetype(str(FONTS / name), size)
        except OSError:
            continue
    return ImageFont.load_default()


def background(w: int, h: int) -> Image.Image:
    """The dark ground with blue and indigo glows and a little orange."""
    img = Image.new("RGB", (w, h), INK)
    glow = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(glow)
    for (cx, cy, r, col) in ((0.12, 0.10, 0.55, BLUE), (0.95, 0.38, 0.50, GLOW), (0.20, 0.92, 0.45, GLOW),
                             (0.90, 0.98, 0.30, tuple(c // 3 for c in ORANGE))):
        R = int(r * w)
        d.ellipse((cx * w - R, cy * h - R, cx * w + R, cy * h + R), fill=tuple(int(c * 0.55) for c in col))
    glow = glow.filter(ImageFilter.GaussianBlur(w // 5))
    return Image.blend(img, glow, 0.85)


def rounded(im: Image.Image, radius: int) -> Image.Image:
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im.convert("RGBA"), (0, 0), mask)
    return out


def paste_shot(canvas: Image.Image, path: Path, box: tuple[int, int, int], angle: float = 0.0) -> None:
    """Paste a screenshot at (x, y) scaled to width, with rounded corners, a border and a soft shadow."""
    if not path.exists():
        return
    x, y, width = box
    shot = Image.open(path).convert("RGB")
    shot = shot.resize((width, int(shot.height * width / shot.width)), Image.LANCZOS)
    card = rounded(shot, 26)
    border = Image.new("RGBA", (card.width + 8, card.height + 8), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle((0, 0, border.width - 1, border.height - 1), 30, fill=(255, 255, 255, 46))
    border.alpha_composite(card, (4, 4))
    if angle:
        border = border.rotate(angle, expand=True, resample=Image.BICUBIC)
    shadow = Image.new("RGBA", (border.width + 160, border.height + 160), (0, 0, 0, 0))
    sm = Image.new("L", border.size, 0)
    sm.paste(border.split()[3])
    shadow.paste((0, 0, 0, 190), (80, 100), sm)
    shadow = shadow.filter(ImageFilter.GaussianBlur(40))
    canvas.alpha_composite(shadow, (x - 80, y - 80))
    canvas.alpha_composite(border, (x, y))


def gradient_text(canvas: Image.Image, xy: tuple[int, int], text: str, f, c1=ORANGE, c2=ORANGE) -> int:
    d = ImageDraw.Draw(canvas)
    l, t, r, b = d.textbbox(xy, text, font=f)
    w, h = r - l, b - t
    grad = Image.new("RGBA", (w, h))
    px = grad.load()
    for i in range(w):
        k = i / max(1, w - 1)
        col = tuple(int(c1[j] + (c2[j] - c1[j]) * k) for j in range(3)) + (255,)
        for j in range(h):
            px[i, j] = col
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((xy[0] - l, xy[1] - t), text, font=f, fill=255)
    canvas.paste(grad, (l, t), mask)
    return r


def pill(canvas: Image.Image, xy: tuple[int, int], text: str, f, fill, fg=WHITE, pad=(26, 12)) -> tuple[int, int]:
    d = ImageDraw.Draw(canvas)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    d.rounded_rectangle((xy[0], xy[1], xy[0] + w, xy[1] + h), h // 2, fill=fill)
    d.text((xy[0] + pad[0] - l, xy[1] + pad[1] - t), text, font=f, fill=fg)
    return w, h


def logo(size: int) -> Image.Image:
    im = Image.open(ROOT / "assets" / "app_512.png").convert("RGBA").resize((size, size), Image.LANCZOS)
    return im


def vertical() -> Image.Image:
    W, H = 1080, 1920
    c = background(W, H).convert("RGBA")
    d = ImageDraw.Draw(c)
    # top: logo + name
    lg = logo(150)
    c.alpha_composite(lg, (70, 96))
    d.text((244, 104), "TT HostKit", font=font(74, "black"), fill=WHITE)
    d.text((248, 196), "by KIT  ·  @kit.surii", font=font(34, "semi"), fill=CHROME)
    # hook
    d.text((70, 300), "Record, replay", font=font(118, "black"), fill=WHITE)
    gradient_text(c, (70, 428), "and grow.", font(118, "black"))
    d.text((72, 578), "Records any public TikTok live. No login.", font=font(46, "bold"), fill=WHITE)
    # screenshots
    paste_shot(c, IMG / "dark_dashboard.png", (150, 700, 1010), angle=-4)
    paste_shot(c, IMG / "dark_insights_gifts.png", (-90, 1010, 860), angle=5)
    # feature chips
    f = font(36, "bold")
    y = 1470
    x = 70
    for text, col in (("Record any live", BLUE), ("No login", PANEL), ("Replay with chat", BLUE)):
        w, h = pill(c, (x, y), text, f, col)
        x += w + 18
    x, y = 70, y + 86
    for text, col in (("Top gifters", PANEL), ("Live analytics", BLUE), ("Share cards", PANEL)):
        w, h = pill(c, (x, y), text, f, col)
        x += w + 18
    # footer
    d.rounded_rectangle((70, 1690, W - 70, 1830), 36, fill=(255, 255, 255, 235))
    d.text((110, 1712), "FREE for Windows  ·  no TikTok login", font=font(40, "black"), fill=INK)
    d.text((110, 1768), "tthostkit.github.io", font=font(34, "semi"), fill=BLUE_TEXT)
    return c.convert("RGB")


def banner() -> Image.Image:
    W, H = 1600, 640
    c = background(W, H).convert("RGBA")
    d = ImageDraw.Draw(c)
    c.alpha_composite(logo(120), (70, 70))
    d.text((214, 74), "TT HostKit", font=font(64, "black"), fill=WHITE)
    d.text((218, 152), "by KIT  ·  @kit.surii", font=font(28, "semi"), fill=CHROME)
    d.text((70, 250), "Record, replay", font=font(84, "black"), fill=WHITE)
    gradient_text(c, (70, 342), "and grow.", font(84, "black"))
    d.text((72, 462), "Records any public TikTok live. No login.", font=font(34, "bold"), fill=WHITE)
    pill(c, (70, 528), "FREE for Windows · replay with chat · top gifters", font(26, "bold"), (255, 255, 255, 235), INK)
    paste_shot(c, IMG / "dark_dashboard.png", (800, 90, 900), angle=-3)
    return c.convert("RGB")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    vertical().save(OUT / "tthostkit_promo_vertical.png", optimize=True)
    banner().save(OUT / "tthostkit_banner.png", optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    sys.exit(main())
