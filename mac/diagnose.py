"""Find which part of the app a Mac cannot run. Each part is tried in its own process, so one
that crashes does not hide the others. Used by .github/workflows/build-mac.yml; run it with the
app's own Python from the app's folder:

    ../python/bin/python3 -X utf8 mac/diagnose.py
"""
from __future__ import annotations

import subprocess
import sys

HEAD = """
import faulthandler, sys
faulthandler.enable()
from PySide6.QtCore import QTimer, Qt, QCoreApplication
QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
from PySide6 import QtWebEngineWidgets
from PySide6.QtWidgets import QApplication, QWidget, QLabel
app = QApplication(sys.argv[:1])
keep = []
"""
TAIL = """
QTimer.singleShot(6000, app.quit)
app.exec()
print("ok")
"""
PARTS = {
    "a plain window": "w = QLabel('hello'); w.resize(400, 300); w.show(); keep.append(w)",
    "the menu-bar icon": "from PySide6.QtWidgets import QSystemTrayIcon, QMenu\nfrom PySide6.QtGui import QIcon\n"
                         "t = QSystemTrayIcon(QIcon('assets/app.png')); m = QMenu(); m.addAction('Open'); t.setContextMenu(m); t.show(); keep += [t, m]",
    "the .ico window icon": "from PySide6.QtGui import QIcon\napp.setWindowIcon(QIcon('assets/app.ico')); w = QLabel('x'); w.show(); keep.append(w)",
    "the built-in browser": "from PySide6.QtWebEngineWidgets import QWebEngineView\nv = QWebEngineView(); v.setHtml('<h1>hi</h1>'); v.resize(400, 300); v.show(); keep.append(v)",
    "a video player": "from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput\nfrom PySide6.QtMultimediaWidgets import QVideoWidget\n"
                      "p = QMediaPlayer(); a = QAudioOutput(); p.setAudioOutput(a); v = QVideoWidget(); p.setVideoOutput(v); v.show(); keep += [p, a, v]",
    "window capture": "from PySide6.QtMultimedia import QMediaCaptureSession, QWindowCapture, QMediaRecorder\n"
                      "s = QMediaCaptureSession(); c = QWindowCapture(); s.setWindowCapture(c); r = QMediaRecorder(); s.setRecorder(r); keep += [s, c, r]",
    "the theme": "from tthostkit.ui import theme\ntheme.apply(app, 'dark'); w = QLabel('x'); w.show(); keep.append(w)",
    "smooth scrolling and export hooks": "from tthostkit.ui.widgets import SmoothScroll\nfrom tthostkit.ui.export import ExportHook\n"
                                         "keep += [SmoothScroll(app), ExportHook(app)]; w = QLabel('x'); w.show(); keep.append(w)",
    "the single-instance server": "from PySide6.QtNetwork import QLocalServer\ns = QLocalServer(); QLocalServer.removeServer('tthk-diag'); s.listen('tthk-diag'); keep.append(s)",
}


def reports() -> None:
    """Print what the Mac recorded about each crash: the thread that crashed and where it was."""
    import json
    from pathlib import Path
    for f in sorted((Path.home() / "Library" / "Logs" / "DiagnosticReports").glob("*.ips"))[-4:]:
        print("===", f.name)
        try:
            text = f.read_text(errors="replace")
            body = json.loads(text.split(chr(10), 1)[1])
            images = body.get("usedImages", [])
            print("  ", body.get("exception", {}), body.get("termination", {}).get("indicator", ""))
            for t in body.get("threads", []):
                if not t.get("triggered"):
                    continue
                for fr in t.get("frames", [])[:40]:
                    img = images[fr.get("imageIndex", 0)].get("name", "?") if images else "?"
                    print(f"     {img:34} {fr.get('symbol', '?')}")
        except Exception as e:  # noqa: BLE001
            print("   could not read it:", e)
            print(text[:3000])


def main() -> int:
    if "--reports" in sys.argv:
        reports()
        return 0
    bad = 0
    for name, body in PARTS.items():
        r = subprocess.run([sys.executable, "-X", "utf8", "-c", HEAD + body + TAIL], capture_output=True, text=True, timeout=120)
        good = r.returncode == 0 and "ok" in r.stdout
        print(f"{'ok    ' if good else 'FAILED'}  {name}" + ("" if good else f"  (code {r.returncode})"), flush=True)
        if not good:
            bad += 1
            print("\n".join("        " + line for line in ((r.stdout or "")[-300:] + chr(10) + (r.stderr or "")).splitlines()[:40]), flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
