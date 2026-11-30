"""Generate the original app icon (assets/app.ico + app.png). No TikTok marks:
a violet-to-cyan tile with a lens ring, play glyph and two signal arcs."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def tile(size: int = 1024) -> Image.Image:
    s = size
    c1, c2 = (124, 108, 255), (45, 212, 240)
    grad = Image.new("RGBA", (s, s))
    px = grad.load()
    for y in range(s):
        for x in range(s):
            t = (x * 0.55 + y * 0.45) / s
            px[x, y] = lerp(c1, c2, min(1, max(0, t))) + (255,)
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * 0.23), fill=255)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    img.paste(grad, (0, 0), mask)
    # soft top highlight
    hl = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse((-s * 0.3, -s * 0.75, s * 1.3, s * 0.45), fill=(255, 255, 255, 38))
    hl = hl.filter(ImageFilter.GaussianBlur(s * 0.04))
    img = Image.alpha_composite(img, Image.composite(hl, Image.new("RGBA", (s, s)), mask))
    d = ImageDraw.Draw(img)
    cx, cy = s * 0.45, s * 0.55
    r = s * 0.235
    w = int(s * 0.068)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 255), width=w)
    tr = r * 0.52
    d.polygon([(cx - tr * 0.55, cy - tr), (cx - tr * 0.55, cy + tr), (cx + tr, cy)], fill=(255, 255, 255, 255))
    # signal arcs (top-right)
    ax, ay = cx, cy
    for k, rr in enumerate((s * 0.315, s * 0.405)):
        d.arc((ax - rr, ay - rr, ax + rr, ay + rr), start=-78, end=-12, fill=(255, 255, 255, 235 - k * 45),
              width=int(s * 0.055))
    # live dot
    lx, ly, lr = s * 0.815, s * 0.185, s * 0.068
    d.ellipse((lx - lr, ly - lr, lx + lr, ly + lr), fill=(255, 61, 104, 255), outline=(255, 255, 255, 255),
              width=int(s * 0.022))
    return img


def main() -> None:
    OUT.mkdir(exist_ok=True)
    big = tile(1024)
    big.resize((256, 256), Image.LANCZOS).save(OUT / "app.png")
    big.resize((512, 512), Image.LANCZOS).save(OUT / "app_512.png")
    sizes = [(16, 16), (20, 20), (24, 24), (32, 32), (40, 40), (48, 48), (64, 64), (128, 128), (256, 256)]
    big.resize((256, 256), Image.LANCZOS).save(OUT / "app.ico", sizes=sizes)
    print("wrote", OUT / "app.ico")


if __name__ == "__main__":
    sys.exit(main())
