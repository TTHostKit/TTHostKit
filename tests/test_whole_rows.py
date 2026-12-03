"""Lists never show a row cut in half, a list with a tab to itself fills the tab, and a tab is only as tall
as what it shows (not as tall as the longest hidden tab)."""
import pytest

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication, QLabel, QListWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget  # noqa: E402

from tthostkit.ui import wholerows  # noqa: E402
from tthostkit.ui.widgets import FitStack  # noqa: E402


@pytest.fixture
def app():
    return QApplication.instance() or QApplication([])


def _table(rows: int, height: int) -> QTableWidget:
    t = QTableWidget(rows, 2)
    t.verticalHeader().setDefaultSectionSize(24)
    t.verticalHeader().hide()
    t.horizontalHeader().hide()
    t.setFrameShape(QTableWidget.NoFrame)
    t.setVerticalScrollMode(QTableWidget.ScrollPerPixel)
    for r in range(rows):
        t.setItem(r, 0, QTableWidgetItem(f"row {r}"))
    t.resize(300, height)
    t.show()
    QApplication.processEvents()
    return t


def test_a_row_that_does_not_fit_at_the_bottom_is_left_out(app):
    t = _table(40, 24 * 5 + 10)                     # five whole rows and ten pixels of a sixth
    strips = wholerows.cut_strips(t)
    assert [(s.top(), s.height()) for s in strips] == [(120, t.viewport().height() - 120)]


def test_rows_that_fit_whole_are_all_drawn(app):
    t = _table(40, 24 * 5)
    assert wholerows.cut_strips(t) == []


def test_after_scrolling_the_cut_row_at_the_top_is_left_out_too(app):
    t = _table(40, 24 * 5)
    t.verticalScrollBar().setValue(10)
    QApplication.processEvents()
    tops = [s.top() for s in wholerows.cut_strips(t)]
    assert 0 in tops and len(tops) == 2


def test_a_list_of_cards_and_a_short_list_are_left_alone(app):
    t = _table(40, 24 * 5 + 10)
    t.setProperty("cut_rows_ok", True)
    assert wholerows.cut_strips(t) == []
    lw = QListWidget()
    lw.addItems(["a", "b"])
    lw.resize(200, 300)
    lw.show()
    QApplication.processEvents()
    assert wholerows.cut_strips(lw) == []           # nothing is cut: the list ends before its edge


def test_the_wheel_stops_on_the_edge_of_a_row(app):
    t = _table(40, 24 * 5)
    top = t.verticalScrollBar().maximum()
    assert wholerows.row_step(t) == 24
    assert wholerows.snapped(t, 30, top) == 24
    assert wholerows.snapped(t, 40, top) == 48
    assert wholerows.snapped(t, top, top) == top    # the very end stays the end
    assert wholerows.snapped(t, 0, top) == 0


def test_the_cut_row_is_not_painted(app):
    wholerows.WholeRows(app)
    t = _table(40, 24 * 5 + 12)
    t.setStyleSheet("QTableWidget { background: #ffffff; color: #000000; gridline-color: #000000; }")
    QApplication.processEvents()
    img = t.viewport().grab().toImage()
    strip = [img.pixelColor(x, y).name() for y in range(122, img.height()) for x in range(0, 120, 3)]
    assert set(strip) == {"#ffffff"}                # only the list's own background where the sixth row would be
    above = {img.pixelColor(x, y).name() for y in range(96, 120) for x in range(0, 120)}
    assert len(above) > 1                           # the fifth row is drawn


def test_a_tab_is_as_tall_as_the_page_it_shows_not_as_the_tallest_hidden_one(app):
    def page(lines: int) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        lab = QLabel(" ".join(["word"] * 40 * lines))
        lab.setWordWrap(True)                       # a wrapped text is what makes Qt ask every page for its height
        v.addWidget(lab)
        return w

    host = QWidget()
    lay = QVBoxLayout(host)
    stack = FitStack()
    short, long = page(1), page(60)
    stack.addWidget(short)
    stack.addWidget(long)
    lay.addWidget(stack.fitted(), 1)
    host.resize(400, 300)
    host.show()
    stack.setCurrentWidget(long)
    QApplication.processEvents()
    tall = host.sizeHint().height()
    stack.setCurrentWidget(short)
    QApplication.processEvents()
    QApplication.processEvents()
    assert host.sizeHint().height() < tall / 3
    assert stack.geometry() == stack.fitted().rect()


def test_nothing_is_cleaned_away_while_the_app_is_restyled(app, monkeypatch):
    """Python's clean-up deleting a thrown-away widget in the middle of a restyle ended the app on a Mac."""
    import gc

    from tthostkit.ui import theme
    seen = []
    monkeypatch.setattr(theme, "_apply", lambda a, m: seen.append(gc.isenabled()) or "done")
    assert gc.isenabled()
    assert theme.apply(app, "dark") == "done" and seen == [False] and gc.isenabled()
    gc.disable()
    try:
        theme.apply(app, "dark")
        assert not gc.isenabled()          # it is left as it was found
    finally:
        gc.enable()
    monkeypatch.setattr(theme, "_apply", lambda a, m: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        theme.apply(app, "dark")
    assert gc.isenabled()                  # ... also when the restyle fails
