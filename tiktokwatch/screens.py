"""Screenshot mode (--screenshots DIR): renders every page, the live viewer and
the tray menu to PNG in both themes, then quits. Used for visual QA."""
from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import QTimer

log = logging.getLogger("tiktokwatch.screens")

import os

DEMO = bool(os.environ.get("TTHOSTKIT_DEMO") or os.environ.get("TIKTOKWATCH_DEMO"))
# demo mode: no Browse (it would load real tiktok.com) and no live viewer (needs a real stream)
PAGES = [p for p in ["dashboard", "live", "browse", "accounts", "activity", "insights", "settings", "logs", "about"]
         if not (DEMO and p == "browse")]


class ScreenshotRunner:
    def __init__(self, app, win, out: Path, wait: int):
        self.app = app
        self.win = win
        self.out = out
        self.wait = wait
        self.steps: list = []
        self.orig_theme = win.settings.get("general.theme")

    def start(self):
        self.out.mkdir(parents=True, exist_ok=True)
        self.win.resize(1400, 900)
        self.win.show_window()
        for th in ("dark", "light"):
            self.steps.append(lambda th=th: self._theme(th))
            for p in PAGES:
                self.steps.append(lambda p=p, th=th: self._page(p, th))
            self.steps.append(lambda th=th: self._extra(th))
        self.steps.append(self._viewer)
        self.steps.append(self._tray)
        self.steps.append(self._done)
        QTimer.singleShot(max(1500, self.wait * 1000), self._next)

    def _next(self):
        if not self.steps:
            return
        step = self.steps.pop(0)
        delay = 900
        try:
            r = step()
            if isinstance(r, int):
                delay = r
        except Exception:
            log.exception("screenshot step failed")
        QTimer.singleShot(delay, self._next)

    def _grab(self, name: str):
        self.app.processEvents()
        log.info("grab %s: page=%s", name, type(self.win.stack.currentWidget()).__name__)
        pm = self.win.grab()
        path = self.out / f"{name}.png"
        pm.save(str(path))
        print("saved", path, flush=True)

    def _theme(self, th: str):
        self.win.settings.set("general.theme", th)
        return 1200

    def _page(self, p: str, th: str):
        self.win.go(p)
        QTimer.singleShot(700, lambda: self._grab(f"{th}_{p}"))
        return 1100

    def _extra(self, th: str):
        # settings sub-sections worth seeing
        sp = self.win.page("settings")
        self.win.go("settings")
        from .settings_schema import SCHEMA
        sp.nav.setCurrentRow([s.id for s in SCHEMA].index("notify"))
        QTimer.singleShot(600, lambda: self._grab(f"{th}_settings_notifications"))
        ap = self.win.page("accounts")
        for n, key in enumerate(("posts", "followers", "chat")):
            QTimer.singleShot(3900 + n * 900, lambda key=key: (self.win.go("accounts"), ap.open_library(key)))
            QTimer.singleShot(4500 + n * 900, lambda key=key: self._grab(f"{th}_accounts_{key}"))
        QTimer.singleShot(6500, lambda: ap.open_library("overview"))
        ip = self.win.page("insights")

        def tab(key):
            self.win.go("insights")
            ip.tab.set(key)
            ip.scroll_top()
            ip.refresh(force=True)
        QTimer.singleShot(900, lambda: tab("supporters"))
        QTimer.singleShot(1500, lambda: self._grab(f"{th}_insights_supporters"))
        QTimer.singleShot(1700, lambda: tab("times"))
        QTimer.singleShot(2300, lambda: self._grab(f"{th}_insights_times"))
        QTimer.singleShot(2400, lambda: tab("broadcasts"))

        def lower():
            from PySide6.QtWidgets import QScrollArea
            sa = ip.findChild(QScrollArea)
            if sa:
                sa.verticalScrollBar().setValue(sa.verticalScrollBar().maximum())
        QTimer.singleShot(2900, lower)
        QTimer.singleShot(3400, lambda: self._grab(f"{th}_insights_lower"))
        # host tools tabs (after the account tabs above have finished)
        for n, key in enumerate(("gifts", "followers", "posts", "guests")):
            QTimer.singleShot(7000 + n * 1100, lambda key=key: tab(key))
            QTimer.singleShot(7700 + n * 1100, lambda key=key: self._grab(f"{th}_insights_{key}"))
        QTimer.singleShot(11500, lambda: tab("broadcasts"))
        return 12200

    def _viewer(self):
        if DEMO or not self.win.engine._started:
            return 100
        live = [a for a in self.win.db.accounts() if a["is_live"]]
        if not live:
            print("no live account for viewer screenshot", flush=True)
            return 100
        self.win.watch(live[0]["handle"])
        log.info("viewer step: page=%s", type(self.win.stack.currentWidget()).__name__)
        QTimer.singleShot(25000, lambda: self._grab("viewer_chat"))
        QTimer.singleShot(26000, lambda: self.win.page("live").viewer and self.win.page("live").viewer.tabs.setCurrentIndex(4))
        QTimer.singleShot(27500, lambda: self._grab("viewer_stats"))
        QTimer.singleShot(28000, lambda: self.win.page("live").viewer and self.win.page("live").viewer.tabs.setCurrentIndex(2))
        QTimer.singleShot(29500, lambda: self._grab("viewer_topviewers"))
        return 30500

    def _tray(self):
        m = self.win.tray.menu
        self.win.tray.rebuild()
        m.adjustSize()
        m.popup(self.win.mapToGlobal(self.win.rect().center()))
        def g():
            m.grab().save(str(self.out / "tray_menu.png"))
            print("saved tray_menu", flush=True)
            m.hide()
        QTimer.singleShot(700, g)
        return 1200

    def _done(self):
        self.win.settings.set("general.theme", self.orig_theme)
        self.win.quit_app()
