"""Build the app icon (assets/app.ico, app.png, app_512.png) from assets/icon_source.png:
the picture is cropped square and given rounded corners so it sits well in the taskbar and tray."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
SOURCE = OUT / "icon_source.png"


def tile(size: int = 1024) -> Image.Image:
    src = Image.open(SOURCE).convert("RGBA")
    side = min(src.size)
    left, top = (src.width - side) // 2, (src.height - side) // 2
    src = src.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * 0.22), fill=255)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    img.paste(src, (0, 0), mask)
    return img


def main() -> None:
    big = tile(1024)
    big.resize((256, 256), Image.LANCZOS).save(OUT / "app.png")
    big.resize((512, 512), Image.LANCZOS).save(OUT / "app_512.png")
    sizes = [(16, 16), (20, 20), (24, 24), (32, 32), (40, 40), (48, 48), (64, 64), (128, 128), (256, 256)]
    big.resize((256, 256), Image.LANCZOS).save(OUT / "app.ico", sizes=sizes)
    print("wrote", OUT / "app.ico")


if __name__ == "__main__":
    sys.exit(main())
