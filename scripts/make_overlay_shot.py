"""Draw docs/images/overlays.png: the three OBS overlays as a browser shows them, over a plain
backdrop standing in for a live picture. The overlays are the app's real pages, served by its own
overlay server with made-up names and numbers.

    python scripts/make_overlay_shot.py
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QUrl, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter  # noqa: E402
from PySide6.QtWebEngineWidgets import QWebEngineView  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from tthostkit.overlay import OverlayServer, state_of  # noqa: E402

PEOPLE = [("Gus", 1260), ("Hana", 1153), ("Bo K", 563), ("Dee Dee", 539), ("Fay", 435)]
GIFTS = [("Fay", "Rose", 5, 5), ("Bo K", "Hat", 1, 99), ("Hana", "Perfume", 2, 40), ("Gus", "Galaxy", 1, 1000)]
BACK = QColor(74, 48, 104)   # the stand-in for the live picture; the overlays are see-through, so it shows behind them
SIZES = {"goal": (520, 130), "leaderboard": (420, 300), "gifts": (466, 250)}


def main() -> None:
    app = QApplication(sys.argv[:1])
    people = [{"user": {"nickname": n, "handle": n.lower().replace(" ", "") + ".demo"}, "diamonds": d} for n, d in PEOPLE]
    gifts = [{"user": {"nickname": n}, "gift": g, "count": c, "diamonds": d} for n, g, c, d in GIFTS]
    srv = OverlayServer(0, lambda: state_of(people, gifts, "diamonds", 5000, 0, "nova.demo"))
    if not srv.start():
        raise SystemExit("the overlay server did not start: " + srv.error)
    shots: dict[str, QImage] = {}
    for name, (w, h) in SIZES.items():
        v = QWebEngineView()
        v.setAttribute(Qt.WA_DontShowOnScreen, True)
        v.page().setBackgroundColor(BACK)
        v.resize(w, h)
        v.show()
        v.load(QUrl(f"http://127.0.0.1:{srv.port}/{name}"))
        end = time.time() + 4.0          # the page asks for its numbers once a second
        while time.time() < end:
            app.processEvents()
            time.sleep(0.02)
        shots[name] = v.grab().toImage().scaled(w, h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
        v.close()
    srv.stop()
    W, H = 1280, 720
    out = QImage(W, H, QImage.Format_RGB32)
    out.fill(BACK)
    p = QPainter(out)
    p.drawImage(24, 20, shots["goal"])
    p.drawImage(24, 170, shots["leaderboard"])
    p.drawImage(W - 490, 20, shots["gifts"])
    p.setPen(QColor(255, 255, 255, 160))
    f = p.font()
    f.setPixelSize(22)
    p.setFont(f)
    p.drawText(0, H - 70, W, 40, Qt.AlignCenter, "Your live picture is here. The three boxes are the overlays.")
    p.end()
    dest = ROOT / "docs" / "images" / "overlays.png"
    out.save(str(dest))
    print("wrote", dest)


if __name__ == "__main__":
    main()
