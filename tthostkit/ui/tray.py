"""System tray icon (state-aware badge) and its menu."""
from __future__ import annotations

from functools import lru_cache

from PySide6.QtCore import QRectF, Qt, Signal, QObject
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from .. import APP_NAME, BYLINE, paths
from . import icons, theme
from ..i18n import N_, tr

STATE_TEXT = {"ok": N_("Watching"), "live": N_("Someone is live"), "recording": N_("Recording"), "paused": N_("Paused"),
              "offline": N_("Offline - TikTok unreachable"), "dnd": N_("Do not disturb")}


@lru_cache(maxsize=16)
def tray_icon(state: str) -> QIcon:
    ic = QIcon()
    for size in (16, 20, 24, 32, 40, 48, 64):
        base = QPixmap(str(paths.ASSETS_DIR / "app_face.png")).scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        pm = QPixmap(size, size)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        if state in ("paused", "offline"):
            p.setOpacity(0.45)
        p.drawPixmap(0, 0, base)
        p.setOpacity(1.0)
        badge = {"live": "#FF3D68", "recording": "#FF3D68", "paused": "#F5B544", "offline": "#8A92A6",
                 "dnd": "#7C6CFF"}.get(state)
        if badge:
            r = size * 0.46
            rect = QRectF(size - r - 0.5, size - r - 0.5, r, r)
            p.setPen(QPen(QColor("#0E1015"), max(1.0, size / 16)))
            p.setBrush(QColor(badge))
            p.drawEllipse(rect)
            if state == "recording":
                p.setBrush(QColor("white"))
                p.setPen(Qt.NoPen)
                p.drawEllipse(rect.adjusted(r * 0.3, r * 0.3, -r * 0.3, -r * 0.3))
            elif state == "paused":
                p.setPen(Qt.NoPen)
                p.setBrush(QColor("#0E1015"))
                bw = r * 0.16
                p.drawRect(QRectF(rect.center().x() - bw * 1.6, rect.top() + r * 0.28, bw, r * 0.44))
                p.drawRect(QRectF(rect.center().x() + bw * 0.6, rect.top() + r * 0.28, bw, r * 0.44))
        p.end()
        ic.addPixmap(pm)
    return ic


class Tray(QObject):
    """Owns the QSystemTrayIcon and a menu that rebuilds on open."""

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.engine = win.engine
        self.icon = QSystemTrayIcon(tray_icon("ok"), win)
        self.icon.setToolTip(APP_NAME)
        self.menu = QMenu()
        self.menu.aboutToShow.connect(self.rebuild)
        self.icon.setContextMenu(self.menu)
        self.icon.activated.connect(self._activated)
        self.rebuild()
        self.icon.show()

    def _activated(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.win.toggle_visible()

    def set_state(self, state: str, live_count: int = 0) -> None:
        self.icon.setIcon(tray_icon(state))
        tip = f"{APP_NAME} {BYLINE}\n{tr(STATE_TEXT.get(state, ''))}"
        if live_count:
            tip += "\n" + tr("{live_count} live now", live_count=live_count)  # i18n: how many watched accounts are live at this moment
        self.icon.setToolTip(tip)

    def _ic(self, name: str, color: str | None = None) -> QIcon:
        t = theme.current()
        return icons.icon(name, color or t.text2, 16)

    def rebuild(self) -> None:
        t = theme.current()
        m = self.menu
        m.clear()
        e = self.engine
        db = e.db
        hdr = QAction(self._ic("eye", t.accent), f"{APP_NAME} - {tr(STATE_TEXT.get(e.state(), ''))}", m)
        hdr.setEnabled(False)
        m.addAction(hdr)
        m.addAction(self._ic("dashboard"), tr("Open TT HostKit"), self.win.show_page_named("dashboard"))
        m.addSeparator()
        live = [a for a in db.accounts() if a["is_live"]]
        lm = m.addMenu(self._ic("radio", t.live), tr("Live now ({count})", count=len(live)))
        if live:
            for a in live:
                from ..logic import who
                lm.addAction(self._ic("video", t.live), who(a.get("nickname"), a["handle"], 30),
                             lambda h=a["handle"]: self.win.watch(h))
        else:
            x = lm.addAction(tr("Nobody is live"))
            x.setEnabled(False)
        rp = m.addMenu(self._ic("film"), tr("Recent posts"))
        posts = db.posts(limit=8)
        if posts:
            for p in posts:
                title = (p["title"] or p["id"]).replace("\n", " ")
                rp.addAction(self._ic("image" if p["kind"] == "photo" else "film"),
                             f"@{p['handle']}: {title}"[:60], lambda r=dict(p): self.win.open_post(r))
        else:
            x = rp.addAction(tr("No posts yet"))
            x.setEnabled(False)
        m.addSeparator()
        m.addAction(self._ic("refresh-cw"), tr("Check all now"), lambda: (e.check_now(), self.win.toast(tr("Checking all accounts…"))))
        pa = m.addAction(self._ic("play" if e.paused else "pause"), tr("Resume monitoring") if e.paused else tr("Pause monitoring"),
                         self.win.toggle_pause)
        dnd = m.addAction(self._ic("moon"), tr("Do not disturb"), self.win.toggle_dnd)
        dnd.setCheckable(True)
        dnd.setChecked(bool(e.settings.get("notify.dnd")))
        del pa
        m.addSeparator()
        m.addAction(self._ic("folder-open"), tr("Open downloads"), lambda: self.win.open_path(e.dp.downloads))
        m.addAction(self._ic("settings"), tr("Settings"), self.win.show_page_named("settings"))
        from . import langpick
        lang = m.addMenu(self._ic("globe"), langpick.menu_title())
        langpick.fill_menu(lang, e.settings)
        m.addSeparator()
        m.addAction(self._ic("power", t.danger), tr("Quit"), self.win.quit_app)
