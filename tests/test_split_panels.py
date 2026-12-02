"""Two panels side by side keep readable widths, however the window was sized on the way there."""
from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QWidget  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def state(monkeypatch):
    from tthostkit.ui import widgets
    saved: dict = {}
    monkeypatch.setattr(widgets, "_UI_STATE", saved)
    monkeypatch.setattr(widgets, "save_ui_state", lambda: None)
    return saved


def split(need=820):
    from tthostkit.ui.widgets import Split
    s = Split("test.panels", need=need)
    s.addWidget(QWidget())
    s.addWidget(QWidget())
    s.setSizes([600, 400])
    return s


def share(s) -> float:
    a, b = s.sizes()
    return b / (a + b)


def test_a_window_that_starts_small_and_grows_gets_the_pages_own_shares(app, state):
    s = split()
    s.resize(300, 120)          # as when the app starts in the tray, or comes back from being minimised
    s.show()
    app.processEvents()
    assert s.orientation() == Qt.Vertical
    s.setSizes([110, 10])       # whatever the stacked panels happened to measure
    s.resize(1500, 900)
    app.processEvents()
    assert s.orientation() == Qt.Horizontal
    assert 0.36 < share(s) < 0.44          # 600 : 400, not 110 : 10
    for _ in range(3):                      # and again, each time it comes back
        s.resize(200, 80)
        app.processEvents()
        s.resize(1500, 900)
        app.processEvents()
        assert 0.36 < share(s) < 0.44


def test_the_users_own_divider_position_is_kept(app, state):
    state["split.test.panels"] = [900, 300]
    s = split()
    s.resize(1500, 900)
    s.show()
    app.processEvents()
    assert 0.22 < share(s) < 0.28
    s.resize(300, 100)
    app.processEvents()
    s.resize(1300, 900)
    app.processEvents()
    assert 0.22 < share(s) < 0.28


@pytest.mark.parametrize("bad", [[1480, 20], [0, 500], [500], "x", [700, 5]])
def test_a_remembered_sliver_is_not_put_back(app, state, bad):
    state["split.test.panels"] = bad
    s = split()
    s.resize(1500, 900)
    s.show()
    app.processEvents()
    assert 0.36 < share(s) < 0.44


def test_a_sliver_is_never_remembered(app, state):
    s = split()
    s.resize(1500, 900)
    s.show()
    app.processEvents()
    super(type(s), s).setSizes([1480, 10])
    s._moved()
    assert "split.test.panels" not in state
    super(type(s), s).setSizes([1000, 490])
    s._moved()
    assert state["split.test.panels"] == s.sizes()
