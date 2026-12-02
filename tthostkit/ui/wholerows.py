"""Lists and tables never show a row that is cut in half at their top or bottom edge.

A list is as tall as its page lets it be, which is hardly ever a whole number of rows, so the last row in
sight used to be drawn cut through the middle (and, after scrolling, the first one too). It read as a fault:
the list "cuts off". One helper for the whole app puts that right, for every table, tree and plain list:

  * a row that does not fit whole at the bottom or the top edge is not drawn; the list's own background
    shows there instead, and the row appears as soon as it fits;
  * the mouse wheel stops on a row's edge (see SmoothScroll in widgets.py, which asks row_step here).

Lists whose rows are cards (a row holding its own widgets, or taller than a third of the list) and picture
grids are left as they are: there a part of the next card is what tells the eye that the list goes on.
Nothing here changes a list's size, its rows or what a click does."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QModelIndex, QObject, QPoint, QRect
from PySide6.QtGui import QPaintEvent, QRegion
from PySide6.QtWidgets import QAbstractItemView, QApplication, QListView, QWidget

MAX_ROW = 96      # a taller row is a card, not a row of a list
HIDDEN_MIN = 3    # a row missing less than this many pixels counts as whole


def _row_at(view: QAbstractItemView, y: int) -> QRect | None:
    """The rectangle of the row at height y of the list (None when no row is there, or it is a card)."""
    vp = view.viewport()
    w, h = vp.width(), vp.height()
    for x in (6, w // 2, w - 7):
        idx: QModelIndex = view.indexAt(QPoint(max(0, x), y))
        if idx.isValid():
            break
    else:
        return None
    r = view.visualRect(idx)
    if r.height() <= 0 or r.height() > MAX_ROW or r.height() * 3 > h:
        return None
    if view.indexWidget(idx) is not None:
        return None
    return r


def _same_row(view: QAbstractItemView, row: QRect, y: int) -> bool:
    """Whether the pixel line y still belongs to the row with this rectangle."""
    w = view.viewport().width()
    for x in (6, w // 2, w - 7):
        idx = view.indexAt(QPoint(max(0, x), y))
        if idx.isValid():
            return view.visualRect(idx).top() == row.top()
    return False


def plain_rows(view: QAbstractItemView) -> bool:
    """Whether this is a list of rows (and not a grid of pictures, or a list laid out sideways)."""
    if view.model() is None:
        return False
    if isinstance(view, QListView) and (view.viewMode() == QListView.IconMode or view.flow() != QListView.TopToBottom
                                        or view.isWrapping()):
        return False
    return not bool(view.property("cut_rows_ok"))


def cut_strips(view: QAbstractItemView) -> list[QRect]:
    """The parts of the list, at its top and bottom edge, that hold a row which does not fit whole."""
    if not plain_rows(view):
        return []
    vp = view.viewport()
    w, h = vp.width(), vp.height()
    if h < 48:
        return []
    out: list[QRect] = []
    top = _row_at(view, 0)
    if top is not None and top.top() <= -HIDDEN_MIN:
        end = top.bottom() + 1
        while end < h and end <= top.bottom() + 4 and _same_row(view, top, end):
            end += 1                        # the line under a table's row belongs to that row
        out.append(QRect(0, 0, w, end))
    bottom = _row_at(view, h - 1)
    if bottom is not None and bottom.bottom() - (h - 1) >= HIDDEN_MIN and bottom.top() > 0:
        out.append(QRect(0, bottom.top(), w, h - bottom.top()))
    return out


def row_step(view: QAbstractItemView) -> int:
    """The height of a row when the list scrolls by pixels and its rows are all one height; 0 otherwise
    (the wheel then moves as it always did)."""
    try:
        if not plain_rows(view) or view.verticalScrollMode() != QAbstractItemView.ScrollPerPixel:
            return 0
        m = view.model()
        root = view.rootIndex()
        n = m.rowCount(root)
        if n < 2:
            return 0
        def top(i: int) -> int:
            return view.visualRect(m.index(i, 0, root)).top()

        # from the top of one row to the top of the next: a table's row is one pixel more than its rectangle
        # (the line under it), and a step that is one pixel short would drift off the rows
        steps = {top(i + 1) - top(i) for i in {0, n // 2 - 1 if n > 3 else 0, n - 2}}
        if len(steps) != 1:
            return 0
        h = steps.pop()
        return h if 0 < h <= MAX_ROW and view.indexWidget(m.index(0, 0, root)) is None else 0
    except RuntimeError:   # the list has gone
        return 0


def snapped(view: QAbstractItemView, value: int, maximum: int) -> int:
    """`value` for the list's scroll bar, moved to the nearest edge of a row (the very end stays the end)."""
    step = row_step(view)
    if step <= 0 or value >= maximum or value <= 0:
        return value
    return min(maximum, int(round(value / step)) * step)


class WholeRows(QObject):
    """Installed once on the app (see app.py). Leaves out the cut rows whenever a list paints itself."""

    def __init__(self, app: QApplication):
        super().__init__(app)
        self._inside = False
        app.installEventFilter(self)

    def eventFilter(self, obj, e) -> bool:
        if e.type() != QEvent.Paint or self._inside or not isinstance(obj, QWidget):
            return False
        view = obj.parentWidget()
        if not isinstance(view, QAbstractItemView):
            return False
        try:
            if view.viewport() != obj:
                return False
            strips = cut_strips(view)
        except RuntimeError:
            return False
        if not strips:
            return False
        region = QRegion(e.region())
        for s in strips:
            region = region.subtracted(QRegion(s))
        # the background of the whole area was filled before this event was sent; the rows are now drawn
        # only where they fit, so the strips keep the plain background
        if not region.isEmpty():
            self._inside = True
            try:
                QApplication.sendEvent(obj, QPaintEvent(region))
            finally:
                self._inside = False
        return True


__all__ = ["WholeRows", "cut_strips", "row_step", "snapped", "plain_rows"]
