"""Build the app logo (assets/app.ico, app.png, app_512.png, app_face.png) from assets/icon_source.png.

Large sizes show the whole picture in a rounded tile. Small sizes (taskbar, tray) use a
tight crop of the cat's face, because the full scene turns to mush below 48 px."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
SOURCE = OUT / "icon_source.png"
FACE = (0.30, 0.00, 0.78, 0.48)  # fractional crop box around the cat's head
BRAND = [(124, 108, 255), (45, 212, 240)]


def rounded(img: Image.Image, radius: float) -> Image.Image:
    size = img.width
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * radius), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def full_tile(size: int) -> Image.Image:
    src = Image.open(SOURCE).convert("RGBA")
    side = min(src.size)
    left, top = (src.width - side) // 2, (src.height - side) // 2
    src = src.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)
    return rounded(src, 0.22)


def face_tile(size: int) -> Image.Image:
    """Cat face in a circle with a brand-gradient ring: legible at 16 px."""
    src = Image.open(SOURCE).convert("RGBA")
    w, h = src.size
    box = (int(FACE[0] * w), int(FACE[1] * h), int(FACE[2] * w), int(FACE[3] * h))
    face = src.crop(box)
    s = min(face.size)
    face = face.crop((0, 0, s, s)).resize((size, size), Image.LANCZOS)
    face = ImageEnhance.Contrast(ImageEnhance.Color(face).enhance(1.15)).enhance(1.08)
    ring = Image.new("RGBA", (size, size))
    px = ring.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * size)
            px[x, y] = tuple(int(BRAND[0][i] + (BRAND[1][i] - BRAND[0][i]) * t) for i in range(3)) + (255,)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    out.paste(ring, (0, 0), m)
    inset = max(1, int(size * 0.07))
    m2 = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m2).ellipse((inset, inset, size - 1 - inset, size - 1 - inset), fill=255)
    out.paste(face, (0, 0), m2)
    return out


def main() -> None:
    big = full_tile(1024)
    big.resize((256, 256), Image.LANCZOS).save(OUT / "app.png")
    big.resize((512, 512), Image.LANCZOS).save(OUT / "app_512.png")
    face = face_tile(1024)
    face.resize((256, 256), Image.LANCZOS).save(OUT / "app_face.png")
    frames = []
    for s in (16, 20, 24, 32, 40, 48, 64, 128, 256):
        frames.append((face if s <= 48 else big).resize((s, s), Image.LANCZOS))
    frames[-1].save(OUT / "app.ico", sizes=[f.size for f in frames], append_images=frames[:-1])
    # Same icon under a second name for shortcuts: Windows caches shortcut icons by file path, so
    # shortcuts made for the old logo kept showing it. A new path makes Explorer load the new one.
    import shutil
    shutil.copyfile(OUT / "app.ico", OUT / "tiktokwatch.ico")
    print("wrote", OUT / "app.ico")


if __name__ == "__main__":
    sys.exit(main())
