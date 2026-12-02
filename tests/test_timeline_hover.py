"""The replay timeline: a mark is picked by pointing near it, at any height, and says what it is."""
from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QMouseEvent  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def move(t, x: float, y: float = 40, buttons=Qt.NoButton) -> None:
    t.mouseMoveEvent(QMouseEvent(QEvent.MouseMove, QPointF(x, y), QPointF(x, y), Qt.NoButton, buttons, Qt.NoModifier))


def timeline(marks):
    from tthostkit.ui.replay import Timeline
    t = Timeline()
    t.resize(900, t.height())
    t.set_data(4800, [{"offset": 0, "duration": 3000}], marks)
    return t


MARKS = [{"pos": 300, "kind": "gift", "label": "Maya sent Rose"}, {"pos": 1500, "kind": "gift", "label": "Gus sent Perfume"},
         {"pos": 1510, "kind": "gift", "label": "Dee Dee sent Lion"}, {"pos": 2200, "kind": "battle", "label": "Battle started"},
         {"pos": 4700, "kind": "guest", "label": "Kiran joined on screen"}]


def test_pointing_near_a_mark_picks_it_at_any_height(app):
    t = timeline(MARKS)
    x = t._x(300)
    for dx in (-12, -5, 0, 5, 12):
        for y in (2, 30, 60, 85):          # above the bar, on it, below it, on the key
            move(t, x + dx, y)
            assert t._hover is MARKS[0], (dx, y)
            assert "Maya sent Rose" in t.caption() and t.caption().startswith("5:00")
    move(t, x + 40)
    assert t._hover is None and "click to jump here" in t.caption()
    t.grab()                                # painting every state must not raise


def test_marks_on_top_of_each_other_say_so(app):
    t = timeline(MARKS)
    move(t, t._x(1510) + 1)
    assert t._hover is MARKS[2]
    assert "and 1 more right here" in t.caption()
    move(t, t._x(4700))
    assert "more right here" not in t.caption()


def test_leaving_clears_the_pick_and_a_click_jumps_just_before_the_mark(app):
    t = timeline(MARKS)
    got = []
    t.seek.connect(got.append)
    x = t._x(2200) + 10
    t.mousePressEvent(QMouseEvent(QEvent.MouseButtonPress, QPointF(x, 70), QPointF(x, 70), Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
    assert got == [2197]
    move(t, t._x(300))
    t.leaveEvent(QEvent(QEvent.Leave))
    assert t._hover is None and t.caption() == ""
    move(t, t._x(3600), buttons=Qt.LeftButton)          # dragging scrubs, and picks no mark
    assert t._hover is None and abs(got[-1] - 3600) < 1


def test_an_empty_live_paints_and_has_nothing_to_pick(app):
    t = timeline([])
    move(t, 400)
    assert t._hover is None
    t.grab()
