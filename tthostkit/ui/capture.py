"""Capture: one control in the sidebar and a hotkey that works in every window of the app.

The screenshot is of the app itself: the window in front (the main window, a live viewer, a Replay
or a profile window), saved as a PNG under Screenshots/<account> and copied to the clipboard."""
from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QGuiApplication, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import QApplication, QMenu, QWidget

from .. import capture, plat
from . import icons, rtl, theme
from ..i18n import tr

log = logging.getLogger(__name__)


def ffmpeg_ready(path) -> bool:
    """Is there really an ffmpeg to run? The path may be a file or a bare program name to look up."""
    import shutil
    try:
        return bool(path) and (Path(path).is_file() or shutil.which(str(path)) is not None)
    except OSError:
        return False


def target_window(win) -> QWidget:
    """The app window in front; the main window when none of ours is."""
    w = QApplication.activeWindow()
    while w is not None and w.parentWidget() is not None and not w.isWindow():
        w = w.parentWidget()
    if w is None or isinstance(w, QMenu) or (w.windowFlags() & Qt.Popup) == Qt.Popup:
        return win
    return w


def account_of(window: QWidget) -> str:
    """Whose live or replay this window is showing, or '' when it is not about one account."""
    for holder in (window, getattr(window, "panel", None)):
        h = getattr(holder, "handle", "")
        if isinstance(h, str) and h:
            return h
    for w in window.findChildren(QWidget):
        if type(w).__name__ in ("LiveViewer", "ReplayPanel") and w.isVisible():
            h = getattr(w, "handle", "")
            if isinstance(h, str) and h:
                return h
    # the main window: the account picked on the page on show (Insights, Accounts, Activity, Search)
    try:
        page = window.stack.currentWidget()
        combo = getattr(page, "acc", None)
        aid = combo.currentData() if combo is not None and hasattr(combo, "currentData") else getattr(page, "selected", None)
        acc = window.db.account(aid) if aid else None
        return acc["handle"] if acc else ""
    except Exception:  # noqa: BLE001 - not the main window, or a page with no account
        return ""


def grab(window: QWidget) -> QPixmap:
    """The window as it is on screen (video and web pages included); drawn afresh if that fails."""
    pm = QPixmap()
    try:
        screen = window.screen() or QGuiApplication.primaryScreen()
        if screen is not None and window.isVisible() and not window.isMinimized() \
                and QGuiApplication.platformName() != "offscreen":
            pm = screen.grabWindow(window.winId())
    except Exception:  # noqa: BLE001 - fall back to drawing the window ourselves
        pm = QPixmap()
    if pm.isNull() or pm.width() < 8:
        pm = window.grab()
    return pm


def screenshots_root(win) -> Path:
    custom = str(win.settings.get("capture.folder") or "").strip()
    return Path(custom) if custom else Path(win.engine.dp.screenshots)


def account_row(win, handle: str) -> dict | None:
    return win.db.account(handle=handle.lower()) if handle else None


def _save(win, pm: QPixmap, handle: str, what: str, noun: str) -> Path | None:
    """Stamp, save and copy one picture of the app. ``noun`` says which: "screenshot" or "panel picture"."""
    panel = noun != "screenshot"
    from . import share
    img = pm.toImage()
    acc = account_row(win, handle)
    br = share.brand_for(win, acc) if acc else None
    if br and br["stamp"]:
        from . import cards as draw
        img = draw.stamped(img, br)
    dest = capture.shot_path(screenshots_root(win), handle, what=what)
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not img.save(str(dest), "PNG"):
            raise OSError(tr("the picture could not be written"))
    except OSError as e:
        log.warning("%s not saved: %s", noun, e)
        win.toast(tr("Could not save the panel picture: {e}", e=e) if panel else tr("Could not save the screenshot: {e}", e=e), "danger")
        return None
    copied = bool(win.settings.get("capture.clipboard"))
    if copied:  # the picture, and for a host a drafted caption with it
        from .. import cards
        share.copy_with_caption(img, cards.caption(None, br) if br else "")
    win.last_capture = dest
    where = {"folder": dest.parent.name, "file": dest.name}
    if panel:
        text = tr("Panel picture saved and copied · {folder}/{file}", **where) if copied else tr("Panel picture saved · {folder}/{file}", **where)
    else:
        text = tr("Screenshot saved and copied · {folder}/{file}", **where) if copied else tr("Screenshot saved · {folder}/{file}", **where)
    win.toast(text, "success")
    return dest


def screenshot(win, window: QWidget | None = None) -> Path | None:
    """Save the window in front as a PNG and copy it to the clipboard. Returns the file."""
    window = window or target_window(win)
    hide = [w for w in (getattr(win, "_safe_overlay", None),) if w is not None and w.isVisible()]
    for w in hide:  # guides are never in a saved picture
        w.hide()
    if hide:
        QApplication.processEvents()
    pm = grab(window)
    for w in hide:
        w.show()
    if pm.isNull():
        win.toast(tr("Could not take the screenshot"), "danger")
        return None
    return _save(win, pm, account_of(window), "", "screenshot")


def panel_of(widget: QWidget | None) -> QWidget | None:
    """The card (board) a widget sits in, if any."""
    w = widget
    for _ in range(30):
        if w is None or w.isWindow():
            return None
        if w.property("card"):
            return w
        w = w.parentWidget()
    return None


def panel_name(panel: QWidget) -> str:
    from .widgets import CardHeader
    head = panel.findChild(CardHeader)
    if head is not None:
        return head.title.text()
    cap = getattr(panel, "caption", None)
    return cap.text() if cap is not None else "panel"


def save_panel(win, panel: QWidget) -> Path | None:
    """One board as a picture: no sidebar, no settings, nothing else in the post."""
    pm = panel.grab()
    if pm.isNull():
        win.toast(tr("Could not capture this panel"), "danger")
        return None
    return _save(win, pm, account_of(panel.window()), panel_name(panel), "panel picture")


def record_panel(win, panel: QWidget) -> bool:
    return recording(win).start(panel.window(), panel)


def add_panel_actions(menu: QMenu, win, panel: QWidget) -> None:
    """'Save as image' and 'Record this' for the board that was right-clicked. Once per menu."""
    if menu.property("panelAdded"):
        return
    menu.setProperty("panelAdded", True)
    t = theme.current()
    if menu.actions():
        menu.addSeparator()
    name = panel_name(panel)
    menu.addAction(icons.icon("image", t.text2, 16), tr("Save as image: {name}", name=name), lambda: save_panel(win, panel))
    rec = recording(win)
    if rec.active:
        menu.addAction(icons.icon("stop", t.live, 16), tr("Stop recording"), rec.stop)
    else:
        menu.addAction(icons.icon("record", t.live, 16), tr("Record this: {name}", name=name), lambda: record_panel(win, panel))


def open_folder(win) -> None:
    root = screenshots_root(win)
    root.mkdir(parents=True, exist_ok=True)
    last = getattr(win, "last_capture", None)
    if last is not None and Path(last).exists():
        win.reveal(last)
    else:
        win.open_path(root)


class _Done(QObject):
    done = Signal(str, str)  # path, error: carries a worker thread's result back to the screen's thread


class RecBadge(QWidget):
    """The only sign that a recording is running: a red dot, the time and a stop button, in a tiny
    window of its own. It sits over the recorded window's title bar, so it moves nothing in the
    app and is not in the recording (only the chosen window is recorded). Drag it anywhere."""

    def __init__(self, on_stop):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setObjectName("RecBadge")
        t = theme.current()
        self.setStyleSheet(f"#RecBadge {{ background: {t.surface2}; border: 1px solid {t.live}; border-radius: 8px; }}")
        from PySide6.QtWidgets import QHBoxLayout, QLabel
        from .widgets import button, label
        h = QHBoxLayout(self)
        h.setContentsMargins(8, 3, 4, 3)
        h.setSpacing(6)
        dot = QLabel()
        dot.setFixedSize(9, 9)
        dot.setStyleSheet(f"background: {t.live}; border-radius: 4px;")
        h.addWidget(dot)
        self.time = label("0:00", "h3")
        self.time.setMinimumWidth(40)
        h.addWidget(self.time)
        stop = button("", "stop", "ghost", tr("Stop recording"))
        stop.clicked.connect(on_stop)
        h.addWidget(stop)
        self._drag = None

    def set_seconds(self, s: float) -> None:
        s = int(s)
        self.time.setText(f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}")

    def place_on(self, window: QWidget) -> None:
        self.adjustSize()
        g = window.frameGeometry()
        self.move(g.right() - self.width() - 150, g.top() + 3)

    def mousePressEvent(self, e) -> None:
        self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e) -> None:
        if self._drag is not None:
            self.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, _e) -> None:
        self._drag = None


class Recording:
    """Start and stop a recording of the window in front. One at a time."""

    def __init__(self, win):
        self.win = win
        self.rec = None
        self.badge: RecBadge | None = None
        self._clock = None

    @property
    def active(self) -> bool:
        return self.rec is not None and self.rec.active

    def toggle(self) -> None:
        if self.active:
            self.stop()
        else:
            self.start()

    def start(self, window: QWidget | None = None, panel: QWidget | None = None) -> bool:
        from PySide6.QtCore import QTimer
        from .. import paths
        from .screenrec import AppRecording
        win = self.win
        if self.active:
            return False
        ffmpeg = paths.find_ffmpeg(win.settings.get("live.ffmpeg_path"))
        if not ffmpeg_ready(ffmpeg):
            win.toast(tr("Recording needs ffmpeg. See About for how to get it."), "danger")
            return False
        window = window or target_window(win)
        pres = getattr(win, "_presentation", None)
        if panel is None and window is win and pres is not None and pres.active:
            panel = win.centralWidget()  # no title bar or borders: the content is already 9:16
        from .. import cards
        from . import share
        handle = account_of(window)
        acc = account_row(win, handle)
        shape = str(win.settings.get("capture.shape") or "window")
        dest = capture.shot_path(screenshots_root(win), handle, what="recording" + (" " + panel_name(panel) if panel is not None and panel.property("card") else ""), ext="mp4")
        self.rec = AppRecording(ffmpeg, win)
        self.rec.finished.connect(self._done)
        want_sound = bool(win.settings.get("capture.sound"))
        if plat.IS_MAC and not getattr(win, "_mac_rec_told", False):      # said once each time the app is opened
            win._mac_rec_told = True
            win.toast(tr("Your Mac may ask to let TT HostKit record the screen. Allow it in System Settings, "
                      "Privacy & Security, Screen Recording, then start the recording again."))
        if not self.rec.start(window, dest, sound=want_sound, size=cards.SIZES.get(shape), panel=panel,
                              brand=share.brand_for(win, acc) if acc else None):
            win.toast(tr("Could not start recording: {reason}", reason=self.rec._err or tr("this window cannot be recorded")), "danger")
            self.rec.deleteLater()
            self.rec = None
            return False
        if want_sound and self.rec.sound is None:
            win.toast(tr("Recording without sound: the app's players could not be recorded") if plat.IS_MAC
                      else tr("Recording without sound: the PC's sound could not be read"))
        self.badge = RecBadge(self.stop)
        self.badge.place_on(window)
        self.badge.show()
        self._clock = QTimer(win)
        self._ticks = 0

        def tick() -> None:
            # Windows only hands over a new picture when the window changes, so a still screen would
            # make a recording shorter than it really was. Asking the window to redraw keeps them coming.
            try:
                window.update()
            except RuntimeError:
                return
            self._ticks += 1
            if self._ticks % 5 == 0 and self.badge and self.rec:
                self.badge.set_seconds(self.rec.elapsed())
        self._clock.timeout.connect(tick)
        self._clock.start(100)
        return True

    def stop(self) -> None:
        if not self.active:
            return
        if self._clock is not None:
            self._clock.stop()
        if self.badge is not None:
            self.badge.close()
            self.badge = None
        self.rec.stop()
        self.win.toast(tr("Finishing the recording…"))

    def _done(self, path: str, err: str) -> None:
        if err or not path:
            self.win.toast(tr("The recording could not be saved: {reason}", reason=err or tr("unknown reason")), "danger")
        else:
            p = Path(path)
            self.win.last_capture = p
            self.win.toast(tr("Recording saved · {folder}/{file}", folder=p.parent.name, file=p.name), "success")
        rec, self.rec = self.rec, None
        if self._clock is not None:  # already stopped by stop()
            self._clock.deleteLater()
            self._clock = None
        if rec is not None:
            rec.deleteLater()


def recording(win) -> Recording:
    r = getattr(win, "_recording", None)
    if r is None:
        r = win._recording = Recording(win)
    return r


def save_last_seconds(win) -> bool:
    """Cut the moment that just happened out of the live recording that is already running."""
    import subprocess
    import threading
    from .. import paths
    recs = {h: r for h, r in win.engine.recorders.items() if r.running}
    front = account_of(target_window(win))
    handle = front if front in recs else (next(iter(recs)) if len(recs) == 1 else "")
    if not handle:
        if recs:
            win.toast(tr("Several lives are being recorded: open the one you want first"))
        elif front:
            win.toast(tr("@{front}'s live is not being recorded, so there is nothing to cut. Start recording it first.", front=front))
        else:
            win.toast(tr("No live is being recorded, so there is nothing to cut. Start recording a live first."))
        return False
    ffmpeg = paths.find_ffmpeg(win.settings.get("live.ffmpeg_path"))
    if not ffmpeg_ready(ffmpeg):
        win.toast(tr("Saving a moment needs ffmpeg. See About for how to get it."), "danger")
        return False
    seconds = int(win.settings.get("capture.instant_seconds"))
    src = recs[handle].ts_path
    dest = capture.shot_path(win.engine.dp.clips, handle, what=f"last {seconds}s", ext="mp4")
    dest.parent.mkdir(parents=True, exist_ok=True)
    args = capture.last_seconds_args(ffmpeg, src, seconds, dest)
    box = _Done(win)
    keep = getattr(win, "_clip_jobs", [])
    keep.append(box)
    win._clip_jobs = keep

    def finished(path: str, err: str) -> None:
        if box in keep:
            keep.remove(box)
        if err:
            win.toast(tr("The moment could not be saved: {reason}", reason=err), "danger")
        else:
            win.last_capture = Path(path)
            win.toast(tr("Saved the last {seconds} seconds · Clips/{folder}/{file}", seconds=seconds, folder=Path(path).parent.name, file=Path(path).name), "success")

    box.done.connect(finished)

    def work() -> None:
        err = ""
        try:
            r = subprocess.run(args, capture_output=True, text=True, creationflags=plat.NO_WINDOW, timeout=120)
            if r.returncode != 0 or not dest.exists() or dest.stat().st_size < 1024:
                err = (r.stderr or tr("nothing could be cut yet")).strip()[-200:]
        except Exception as e:  # noqa: BLE001 - reported to the user
            err = str(e)
        box.done.emit(str(dest), err)

    threading.Thread(target=work, name="last-seconds", daemon=True).start()
    win.toast(tr("Saving the last {seconds} seconds of @{handle}'s live…", seconds=seconds, handle=handle))
    return True


class SafeOverlay(QWidget):
    """The TikTok safe-zone guide over the window in presentation mode. It is a window of its own
    that mouse clicks pass through, so it is never in a recording or a screenshot of the app."""

    def __init__(self, win):
        super().__init__(win, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.win = win
        rtl.keep_ltr(self)   # a picture of TikTok's own screen: never mirrored
        win.installEventFilter(self)

    def eventFilter(self, obj, ev) -> bool:
        from PySide6.QtCore import QEvent
        if obj is self.win and ev.type() in (QEvent.Move, QEvent.Resize, QEvent.Show, QEvent.WindowStateChange):
            self.follow()
        return False

    def follow(self) -> None:
        c = self.win.centralWidget() or self.win
        self.setGeometry(c.mapToGlobal(c.rect().topLeft()).x(), c.mapToGlobal(c.rect().topLeft()).y(), c.width(), c.height())

    def paintEvent(self, _e) -> None:
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QColor, QPainter, QPen
        from .. import cards
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        k = self.width() / 1080.0
        l, t, r, b = (v * k for v in cards.SAFE_9x16)
        w, h = self.width(), self.height()
        red = QColor(255, 59, 92, 46)
        p.setPen(Qt.NoPen)
        for rect in (QRectF(0, 0, w, t), QRectF(0, h - b, w, b), QRectF(w - r, t, r, h - t - b), QRectF(0, t, l, h - t - b)):
            p.fillRect(rect, red)
        p.setPen(QPen(QColor(255, 59, 92, 220), 1.5, Qt.DashLine))
        p.drawRect(QRectF(l, t, w - l - r, h - t - b))
        p.setPen(QColor(255, 255, 255, 230))
        p.drawText(QRectF(0, 0, w, t), Qt.AlignCenter, tr("TikTok's top bar"))
        p.drawText(QRectF(0, h - b, w, b), Qt.AlignCenter, tr("Caption, sound and navigation"))


class Presentation:
    """Presentation mode: the app without its sidebar, with bigger text, in a 9:16 window, so a
    recording is already TikTok-shaped and readable on a phone. Esc or the shortcut leaves it."""

    def __init__(self, win):
        self.win = win
        self.active = False
        self._before: dict = {}
        self._esc: QShortcut | None = None
        self.overlay: SafeOverlay | None = None

    def toggle(self) -> None:
        self.leave() if self.active else self.enter()

    def enter(self) -> None:
        win = self.win
        if self.active:
            return
        self._before = {"geometry": win.geometry(), "min": win.minimumSize(), "maximized": win.isMaximized()}
        self.active = True
        if win.isMaximized() or win.isFullScreen():
            win.showNormal()
        win.side.hide()
        win.side_spacer.setFixedWidth(0)
        if getattr(win, "navbar", None) is not None:
            win.navbar.hide()        # a presentation shows the page alone
        self._restyle(int(win.settings.get("capture.present_scale")) / 100.0)
        avail = (win.screen() or QGuiApplication.primaryScreen()).availableGeometry()
        h = min(avail.height() - 60, 1040)
        w = round(h * 9 / 16)
        win.setMinimumSize(320, 520)
        win.resize(w, h)
        win.move(avail.center().x() - w // 2, avail.top() + 8)
        self._esc = QShortcut(QKeySequence("Esc"), win, activated=self.leave)
        self._esc.activatedAmbiguously.connect(self.leave)  # a page with its own Esc must not swallow this one
        self.sync_guide()
        key = str(win.settings.get("capture.present_hotkey") or "")
        win.toast(tr("Presentation mode · {key} or Esc to leave", key=key) if key else tr("Presentation mode · Esc to leave"))

    def leave(self) -> None:
        win = self.win
        if not self.active:
            return
        self.active = False
        if self._esc is not None:
            self._esc.setEnabled(False)
            self._esc.deleteLater()
            self._esc = None
        if self.overlay is not None:
            self.overlay.hide()
        self._restyle(1.0)
        win.setMinimumSize(self._before["min"])
        win.side.show()
        if getattr(win, "navbar", None) is not None:
            win.navbar.setVisible(bool(win.settings.get("general.nav_bar")))
        win._apply_sidebar_mode(animate=False)
        win.setGeometry(self._before["geometry"])
        if self._before.get("maximized"):
            win.showMaximized()

    def _restyle(self, scale: float) -> None:
        from .widgets import frozen
        theme.set_scale(scale)
        with frozen(self.win):  # one repaint at the end instead of one per widget
            theme.apply(self.win.app, self.win.settings.get("general.theme"))

    def sync_guide(self) -> None:
        """Show or hide the safe-zone guide to match the setting (only ever in presentation mode)."""
        want = self.active and bool(self.win.settings.get("capture.safe_zone"))
        if want and self.overlay is None:
            self.overlay = SafeOverlay(self.win)
            self.win._safe_overlay = self.overlay
        if self.overlay is not None:
            if want:
                self.overlay.follow()
                self.overlay.show()
                self.overlay.update()
            else:
                self.overlay.hide()


def presentation(win) -> Presentation:
    p = getattr(win, "_presentation", None)
    if p is None:
        p = win._presentation = Presentation(win)
    return p


def build_menu(win, parent: QWidget) -> QMenu:
    """The Capture menu. Later capture tools are added here, not as new buttons."""
    t = theme.current()
    m = QMenu(parent)
    key = str(win.settings.get("capture.hotkey") or "")
    a = m.addAction(icons.icon("camera", t.text2, 16), tr("Screenshot"), lambda: screenshot(win, win))
    if key:
        a.setShortcut(QKeySequence(key))
        a.setShortcutVisibleInContextMenu(True)
    a.setToolTip(tr("Save a picture of the app window and copy it"))
    rec = recording(win)
    r = m.addAction(icons.icon("stop" if rec.active else "record", t.live, 16),
                    tr("Stop recording") if rec.active else tr("Record"), lambda: rec.stop() if rec.active else rec.start(win))
    rkey = str(win.settings.get("capture.record_hotkey") or "")
    if rkey:
        r.setShortcut(QKeySequence(rkey))
        r.setShortcutVisibleInContextMenu(True)
    secs = int(win.settings.get("capture.instant_seconds"))
    last = m.addAction(icons.icon("film", t.text2, 16), tr("Save the last {secs} seconds", secs=secs), lambda: save_last_seconds(win))
    last.setToolTip(tr("Cuts the moment that just happened out of the live recording that is running"))
    lkey = str(win.settings.get("capture.instant_hotkey") or "")
    if lkey:
        last.setShortcut(QKeySequence(lkey))
        last.setShortcutVisibleInContextMenu(True)
    m.addSeparator()
    pres = presentation(win)
    pm = m.addAction(tr("Presentation mode"))
    pm.setCheckable(True)
    pm.setChecked(pres.active)
    pkey = str(win.settings.get("capture.present_hotkey") or "")
    if pkey:
        pm.setShortcut(QKeySequence(pkey))
        pm.setShortcutVisibleInContextMenu(True)
    pm.triggered.connect(lambda _on: pres.toggle())
    sz = m.addAction(tr("TikTok safe-zone guide"))
    sz.setCheckable(True)
    sz.setChecked(bool(win.settings.get("capture.safe_zone")))
    sz.setToolTip(tr("Marks where TikTok's own buttons and caption sit, in presentation mode and on card previews"))
    sz.toggled.connect(lambda on: (win.settings.set("capture.safe_zone", bool(on)), pres.sync_guide()))
    m.addSeparator()
    snd = m.addAction(tr("Record sound"))
    snd.setCheckable(True)
    snd.setChecked(bool(win.settings.get("capture.sound")))
    snd.setEnabled(not rec.active)
    snd.toggled.connect(lambda on: win.settings.set("capture.sound", bool(on)))
    if plat.IS_MAC:                                             # a Mac cannot read back its speakers; the app's own players are recorded
        snd.setText(tr("Record sound (the live, replay and post players only)"))
    size = m.addMenu(tr("Recording shape"))
    size.setEnabled(not rec.active)
    for val, text in (("window", tr("As the window")), ("9x16", tr("9:16 vertical (TikTok, Reels, Shorts)")), ("1x1", tr("1:1 square (feed post)")),
                      ("16x9", tr("16:9 wide (YouTube)"))):
        s = size.addAction(text, lambda v=val: win.settings.set("capture.shape", v))
        s.setCheckable(True)
        s.setChecked(win.settings.get("capture.shape") == val)
    m.addSeparator()
    m.addAction(icons.icon("folder-open", t.text2, 16), tr("Open Screenshots folder"), lambda: open_folder(win))
    return m


class Hotkeys:
    """The capture shortcuts, live in every window of the app and rebuilt when the setting changes."""

    def __init__(self, win):
        self.win = win
        self._keys: list[QShortcut] = []
        self.apply()

    def apply(self) -> None:
        for k in self._keys:
            k.setEnabled(False)
            k.deleteLater()
        self._keys = []
        for setting, fn in (("capture.hotkey", lambda: screenshot(self.win)),
                            ("capture.record_hotkey", lambda: recording(self.win).toggle()),
                            ("capture.instant_hotkey", lambda: save_last_seconds(self.win)),
                            ("capture.present_hotkey", lambda: presentation(self.win).toggle())):
            key = str(self.win.settings.get(setting) or "").strip()
            seq = QKeySequence(key)
            if key and not seq.isEmpty():
                k = QShortcut(seq, self.win, activated=fn)
                k.setContext(Qt.ApplicationShortcut)
                self._keys.append(k)


def finish_before_exit(win, wait: float = 90.0) -> None:
    """Stop a recording that is running and wait for its file to be joined, so quitting or
    restarting the app never loses it."""
    import time
    r = getattr(win, "_recording", None)
    if r is None or r.rec is None:
        return
    if r.active:
        r.stop()
    end = time.time() + wait
    while r.rec is not None and time.time() < end:
        QApplication.processEvents()
        time.sleep(0.05)
