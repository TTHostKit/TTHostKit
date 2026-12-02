"""Trying the phone features on this computer, without a phone.

Two things: the phone app in a phone-sized window, and a picture of how alerts look on a phone's lock screen.

The phone app is opened in Edge or Chrome, not in the app's own web view, because the web view cannot play
the recordings (it has no H.264). The window gets its own browser profile inside the data folder, so the
pairing key is not left in the history of the browser the person uses every day. When neither Edge, Chrome
nor Brave is installed, the address is opened in the usual browser instead, and that browser does keep the
address, with the pairing key in it, in its history."""
from __future__ import annotations

import datetime as dt
import os
import subprocess
import webbrowser
from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from .. import i18n, plat
from ..notifier import TAGS
from ..i18n import tr, N_
from . import rtl

PHONE_W, PHONE_H = 412, 892          # a common phone screen, in the units a web page sees


def browsers() -> list[Path]:
    """Browsers that can show one page in a window of its own, best first."""
    if plat.IS_WIN:
        roots = [os.environ.get(k, "") for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")]
        tails = [r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe",
                 r"BraveSoftware\Brave-Browser\Application\brave.exe"]
        return [Path(r) / t for t in tails for r in roots if r]
    if plat.IS_MAC:
        names = [("Google Chrome", "Google Chrome"), ("Microsoft Edge", "Microsoft Edge"), ("Brave Browser", "Brave Browser")]
        return [base / f"{app}.app" / "Contents" / "MacOS" / exe
                for app, exe in names for base in (Path("/Applications"), Path.home() / "Applications")]
    return [Path(p) for p in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/microsoft-edge")]


def find_browser() -> Path | None:
    return next((p for p in browsers() if p.is_file()), None)


def phone_window_args(exe: Path, url: str, profile: Path) -> list[str]:
    return [str(exe), f"--app={url}", f"--window-size={PHONE_W},{PHONE_H}", f"--user-data-dir={profile}",
            "--no-first-run", "--no-default-browser-check", "--disable-sync"]


def open_phone_app(url: str, profile: Path) -> str:
    """Open the phone app on this computer. Says how it was opened: "window" (phone-sized) or "browser" (an
    ordinary tab, when no browser that can make such a window is installed)."""
    exe = find_browser()
    if exe is not None:
        try:
            profile.mkdir(parents=True, exist_ok=True)
            subprocess.Popen(phone_window_args(exe, url, profile), creationflags=plat.NO_WINDOW,  # noqa: S603 - a browser found on this PC
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "window"
        except OSError:
            pass
    webbrowser.open(url)
    return "browser"


# -- how alerts look on a phone ------------------------------------------------------------------------
EMOJI = {"red_circle": "🔴", "black_circle": "⚫", "movie_camera": "🎥", "busts_in_silhouette": "👥", "star": "⭐",
         "eyes": "👀", "pencil2": "✏️", "memo": "📝", "frame_with_picture": "🖼️", "chart_with_upwards_trend": "📈",
         "film_projector": "📽️", "inbox_tray": "📥", "warning": "⚠️", "bell": "🔔"}

# The app's own wording for each alert, with a made-up account. Shown in this order; only the kinds whose
# phone switch is on are drawn. The texts are translated when they are drawn (sample_alerts); "Nova" and "Orion"
# are made-up names and the file line is a file name: those stay as they are.
SAMPLES = [
    ("live_start", N_("Nova is LIVE"), N_("Tap Watch to open the stream"), N_("now")),   # i18n: when an alert arrived: this moment
    ("guest_watched", N_("Nova joined Orion's live as a guest"), "Nova", N_("2 min ago")),
    ("new_post", N_("Nova posted a new video"), N_("Behind the scenes of tonight's live"), N_("18 min ago")),
    ("new_story", N_("Nova added to their story"), "", N_("25 min ago")),
    ("followers_milestone", N_("Nova passed 10,000 followers"), "9,987 → 10,004", N_("1 h ago")),
    ("recording_done", N_("Recording of Nova saved"), "nova_live.mp4 · 812 MB · 1:42:10", N_("2 h ago")),
    ("live_end", N_("Nova's live ended"), N_("Lasted 1:42:10"), N_("2 h ago")),
    ("app_update", N_("TT HostKit 2.1.0 is available"), "", N_("yesterday")),
]


def sample_alerts(settings, limit: int = 5) -> list[dict]:
    """The sample alerts this computer would send to a phone as its switches stand now."""
    out = []
    for kind, title, body, when in SAMPLES:
        if not settings.get(f"notify.ev.{kind}.ntfy"):
            continue
        out.append({"kind": kind, "title": f"{EMOJI.get(TAGS.get(kind, 'bell'), '🔔')} {tr(title)}", "body": tr(body), "when": tr(when),
                    "priority": int(settings.get(f"notify.ev.{kind}.priority") or 3)})
        if len(out) >= limit:
            break
    return out


class _Screen(QWidget):
    """The phone's body and wallpaper, painted; the alerts sit on top as ordinary widgets."""

    def __init__(self, parent=None):
        super().__init__(parent)
        rtl.keep_ltr(self)   # a drawing of a phone: the same way round in every language

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        body = QPainterPath()
        body.addRoundedRect(r, 44, 44)
        p.fillPath(body, QColor("#05060a"))
        inner = QPainterPath()
        inner.addRoundedRect(r.adjusted(9, 9, -9, -9), 36, 36)
        p.setClipPath(inner)
        from PySide6.QtGui import QLinearGradient
        g = QLinearGradient(0, 0, 0, self.height())
        g.setColorAt(0.0, QColor("#1b1f3a"))
        g.setColorAt(0.55, QColor("#3a1d4f"))
        g.setColorAt(1.0, QColor("#0d1022"))
        p.fillRect(self.rect(), g)
        p.setClipping(False)
        p.setBrush(QColor("#05060a"))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(QRectF(self.width() / 2 - 46, 20, 92, 24), 12, 12)   # the camera cut-out


class AlertPreview(QDialog):
    """A phone's lock screen with the alerts this computer would send, in the app's own words."""

    def __init__(self, settings, icon_png: Path, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("How alerts look on your phone"))
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setStyleSheet("QDialog { background: #14161d; } QLabel { background: transparent; }")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(22, 20, 22, 16)
        outer.setSpacing(12)
        scr = _Screen()
        scr.setFixedSize(372, 720)
        outer.addWidget(scr, 0, Qt.AlignHCenter)
        v = QVBoxLayout(scr)
        v.setContentsMargins(22, 58, 22, 26)
        v.setSpacing(8)
        now = dt.datetime.now()
        day = QLabel(i18n.strftime("%A, %-d %B", now.timetuple()))
        day.setAlignment(Qt.AlignCenter)
        day.setStyleSheet("color: rgba(255,255,255,0.85); font-size: 15px; font-weight: 600;")
        clock = QLabel(f"{now:%H:%M}")
        clock.setAlignment(Qt.AlignCenter)
        clock.setStyleSheet("color: white; font-size: 64px; font-weight: 300;")
        v.addWidget(day)
        v.addWidget(clock)
        v.addSpacing(10)
        alerts = sample_alerts(settings)
        self.shown = len(alerts)
        icon = QPixmap(str(icon_png)).scaled(20, 20, Qt.KeepAspectRatio, Qt.SmoothTransformation) if Path(icon_png).is_file() else QPixmap()
        for a in alerts:
            v.addWidget(self._alert(a, icon))
        if not alerts:
            none = QLabel(tr("No event is set to reach your phone.\nSwitch on the phone column for the events you want."))
            none.setAlignment(Qt.AlignCenter)
            none.setWordWrap(True)
            none.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 14px;")
            v.addWidget(none)
        v.addStretch(1)
        on = bool(settings.get("notify.ntfy_enabled"))
        note = (tr("These are examples, with a made-up account, of the events whose phone switch is on. "
                   "The exact look depends on the phone. To check a real phone, use “Send test to phone”.")
                if on else tr("Phone alerts are switched off, so nothing is sent yet. These examples show what would arrive "
                              "once “ntfy push to phone” is on. "
                              "The exact look depends on the phone. To check a real phone, use “Send test to phone”."))
        cap = QLabel(note)
        cap.setWordWrap(True)
        cap.setFixedWidth(372)
        cap.setStyleSheet("color: #aab0c0; font-size: 12px;")
        outer.addWidget(cap, 0, Qt.AlignHCenter)
        close = QPushButton(tr("Close"))
        close.clicked.connect(self.accept)
        outer.addWidget(close, 0, Qt.AlignRight)

    @staticmethod
    def _alert(a: dict, icon: QPixmap) -> QFrame:
        card = QFrame()
        card.setObjectName("alert")
        card.setStyleSheet("#alert { background: rgba(245,246,250,0.94); border-radius: 18px; } #alert QLabel { background: transparent; border: none; }")
        cv = QVBoxLayout(card)
        cv.setContentsMargins(12, 9, 12, 10)
        cv.setSpacing(2)
        top = QHBoxLayout()
        top.setSpacing(6)
        ic = QLabel()
        ic.setPixmap(icon)
        ic.setFixedSize(20, 20)
        top.addWidget(ic)
        app = QLabel(tr("ntfy  ·  high priority") if a["priority"] >= 4 else "ntfy")
        app.setStyleSheet("color: #5b6170; font-size: 11px; font-weight: 600;")
        top.addWidget(app)
        top.addStretch(1)
        when = QLabel(a["when"])
        when.setStyleSheet("color: #5b6170; font-size: 11px;")
        top.addWidget(when)
        cv.addLayout(top)
        title = QLabel(a["title"])
        title.setWordWrap(True)
        title.setStyleSheet("color: #11131a; font-size: 14px; font-weight: 700;")
        cv.addWidget(title)
        if a["body"]:
            body = QLabel(a["body"])
            body.setWordWrap(True)
            body.setStyleSheet("color: #2c303b; font-size: 13px;")
            cv.addWidget(body)
        return card
