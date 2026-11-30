"""No widget may show itself as its own top-level window while pages are built or refreshed.

On Windows that appears as small windows flashing on screen (it happened with the status
pills). This drives every page headlessly and fails if any stray window is shown."""
from __future__ import annotations

import os
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEvent, QObject  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialog, QMainWindow, QMenu, QWidget  # noqa: E402


class Spy(QObject):
    def __init__(self):
        super().__init__()
        self.stray: list[str] = []

    def eventFilter(self, o, e):
        if (e.type() == QEvent.Show and isinstance(o, QWidget) and o.isWindow()
                and not isinstance(o, (QMainWindow, QDialog, QMenu))
                and o.windowType().name not in ("ToolTip", "Popup")):
            self.stray.append(type(o).__name__)
        return False


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def test_no_stray_windows(app, tmp_path, monkeypatch):
    monkeypatch.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    from tiktokwatch.db import Database
    from tiktokwatch.engine import Engine
    from tiktokwatch.settings import Settings
    from tiktokwatch.ui import theme
    from tiktokwatch.ui.main_window import MainWindow

    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "general.start_with_windows": False})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    now = time.time()
    for i, live in enumerate((1, 0, 0)):
        aid = db.add_account(f"demo{i}.user")
        db.update_account(aid, user_id=str(100 + i), nickname=f"Demo {i}", followers=10, is_live=live,
                          live_since=now, last_error="x" if i == 1 else None)
        db.add_event("live_start", "t", "b", aid, f"demo{i}.user")
    theme.apply(app, "dark")
    spy = Spy()
    app.installEventFilter(spy)
    try:
        w = MainWindow(app, s, db, Engine(s, db, dp))
        w.show()
        for key in w.PAGE_KEYS:
            if key == "browse":  # needs the web engine and the network
                continue
            w.go(key)
            app.processEvents()
        sp = w.page("settings")
        for i in range(sp.nav.count()):
            sp.nav.setCurrentRow(i)
            app.processEvents()
        w.go("accounts")
        w.page("accounts")._data_sig = None
        w.page("accounts").refresh()
        app.processEvents()
        w.hide()
    finally:
        app.removeEventFilter(spy)
    assert spy.stray == []
