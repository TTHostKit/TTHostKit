"""How every table and list in the app draws its rows, in one place.

`row_look(view)` gives a table or list:
  - what a row can do, in sight: a chevron at the end of the row that does the row's main action on
    one click (the same thing a double-click does) and a ⋯ button that opens the row's menu (the
    same menu a right-click opens). The row lights up under the pointer, the pointer turns into a
    hand, Enter does the main action and the Menu key opens the menu. Double-click and right-click
    work as before.
  - columns drawn by what they hold (see tthostkit.cells): a person as a round picture, the name and
    the @username; a category as a small coloured label that keeps its word; figures set to the
    right with – for unknown lined up under them.

Nothing here changes what a table holds: sorting, 'Show more' and export read the same cells."""
from __future__ import annotations

import time
from typing import Callable

from PySide6.QtCore import QEvent, QModelIndex, QPoint, QPointF, QRect, QRectF, QSize, Qt, QTimer, SIGNAL
from PySide6.QtGui import QColor, QContextMenuEvent, QFont, QFontMetrics, QIcon, QPainter, QPalette, QPen
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QListWidget, QStyle, QStyledItemDelegate,
                               QStyleOptionViewItem, QTableView, QTableWidget, QToolTip, QTreeWidget)

from .. import cells
from . import theme
from .widgets import person_pixmap
from ..i18n import tr, shown as shown_text

PERSON_ROLE = Qt.UserRole + 41   # the same slot people.ROLE uses: who a cell is about
ZONE = 24                        # width of one button at the end of a row
CHIP_H = 18

_BASE: dict[type, int] = {}


def _contrast(a: QColor, b: QColor) -> float:
    def lum(c: QColor) -> float:
        def ch(v: float) -> float:
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * ch(c.redF()) + 0.7152 * ch(c.greenF()) + 0.0722 * ch(c.blueF())
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _mix(a: QColor, b: QColor, k: float) -> QColor:
    return QColor(round(a.red() + (b.red() - a.red()) * k), round(a.green() + (b.green() - a.green()) * k),
                  round(a.blue() + (b.blue() - a.blue()) * k))


def chip_colors(tone: str, t: theme.Theme | None = None) -> tuple[QColor, QColor]:
    """(text, background) for a category label, from the theme. The text is pushed towards the
    theme's own text colour until it reads clearly on its background (4.5 to 1 or better), in
    dark and in light."""
    t = t or theme.current()
    surface = QColor(t.surface)
    fg, bg = {
        "success": (t.success, t.success_soft), "warning": (t.warning, t.warning_soft), "danger": (t.danger, t.live_soft),
        "live": (t.live, t.live_soft), "accent": (t.accent if not t.dark else "#B9B0FF", t.accent_soft),
        "info": (t.info, _mix(surface, QColor(t.info), 0.16).name()), "neutral": (t.text2, t.hover),
    }.get(tone, (t.text2, t.hover))
    fg, bg = QColor(fg), QColor(bg)
    k = 0.0
    out = fg
    while _contrast(out, bg) < 4.5 and k < 1.0:
        k += 0.1
        out = _mix(fg, QColor(t.text), k)
    return out, bg


def status_text_color(tone: str, t: theme.Theme | None = None) -> QColor:
    """The colour of a figure that carries a status (above, below, +12%...), readable on the table's own
    background: pushed towards the theme's text colour until it reads at 4.5 to 1 or better."""
    t = t or theme.current()
    surface = QColor(t.surface)
    fg = QColor({"success": t.success, "warning": t.warning, "danger": t.danger, "live": t.live, "info": t.info,
                 "accent": t.accent}.get(tone, t.text2))
    out, k = fg, 0.0
    while _contrast(out, surface) < 4.5 and k < 1.0:
        k += 0.1
        out = _mix(fg, QColor(t.text), k)
    return out


def _base_receivers(view) -> int:
    """How many listeners a view of this kind has on doubleClicked before anyone asks for one."""
    for cls in (QTableWidget, QListWidget, QTreeWidget):
        if isinstance(view, cls):
            if cls not in _BASE:
                probe = cls()
                _BASE[cls] = probe.receivers(SIGNAL("doubleClicked(QModelIndex)"))
                probe.deleteLater()
            return _BASE[cls]
    return 0


class RowLook(QStyledItemDelegate):
    """Draws the cells of one view and runs its row buttons. Made by row_look()."""

    def __init__(self, view: QAbstractItemView):
        super().__init__(view)
        self.view = view
        self.hints: dict | None = None          # {column: kind} said by whoever filled the table
        self.primary: Callable[[int], None] | None = None   # fn(row on show); None = whatever a double-click does
        self.menu: Callable[[int, QPoint], None] | None = None  # fn(row on show, global pos); None = the right-click menu
        self.row_ok: Callable[[int], bool] | None = None    # whether this row has the main action
        self.primary_tip = ""
        self.menu_tip = tr("More for this row (the same menu as a right-click)")
        self.click_acts = False                 # one click anywhere on the row already does the main action
        self.buttons = True                     # False: columns only, no buttons at the end of rows
        self._kinds: dict[int, str] | None = None
        self._hover = -1
        self._plain = False
        self._caps: tuple[float, bool, bool] = (0.0, False, False)
        self._zone_now = 0                      # how many buttons the rows had when last asked
        self._press: tuple[int, str] | None = None
        self._sync = QTimer(self)
        self._sync.setSingleShot(True)
        self._sync.setInterval(0)
        self._sync.timeout.connect(self._align_headers)
        self._again = QTimer(self)
        self._again.setSingleShot(True)
        self._again.setInterval(450)
        self._again.timeout.connect(self._ask_again)
        self._again.start()
        m = view.model()
        if m is not None:
            for sig in (m.modelReset, m.rowsInserted, m.rowsRemoved, m.dataChanged, m.layoutChanged):
                sig.connect(self._changed)
        view.viewport().setMouseTracking(True)
        view.viewport().installEventFilter(self)
        view.installEventFilter(self)

    # -- what the view can do ------------------------------------------------------------------
    def _capabilities(self) -> tuple[bool, bool]:
        """(rows have a main action, rows have a menu). Asked on every paint, so remembered briefly."""
        now = time.monotonic()
        if now - self._caps[0] < 0.4:
            return self._caps[1], self._caps[2]
        v = self.view
        prim = self.primary is not None
        if not prim:
            try:
                prim = (v.receivers(SIGNAL("doubleClicked(QModelIndex)")) > _base_receivers(v)
                        or (isinstance(v, QTableWidget) and (v.receivers(SIGNAL("cellDoubleClicked(int,int)")) > 0
                                                             or v.receivers(SIGNAL("itemDoubleClicked(QTableWidgetItem*)")) > 0))
                        or (isinstance(v, QListWidget) and v.receivers(SIGNAL("itemDoubleClicked(QListWidgetItem*)")) > 0))
            except RuntimeError:
                prim = False
        menu = self.menu is not None or callable(getattr(v, "drill", None))
        if not menu:
            try:
                menu = (v.contextMenuPolicy() == Qt.CustomContextMenu
                        and v.receivers(SIGNAL("customContextMenuRequested(QPoint)")) > 0)
            except RuntimeError:
                menu = False
        before = self._zone_now
        self._caps = (now, bool(prim), bool(menu))
        self._zone_now = (int(bool(menu)) + int(bool(prim) and not self.click_acts)) if self.buttons else 0
        if before != self._zone_now:
            self._sync.start()
        if before != self._zone_now and callable(getattr(v, "fit_columns", None)):
            # the row's buttons came (an action was connected after the table was filled) or went: the last
            # column is measured again, so its values are not left under the buttons
            QTimer.singleShot(0, self._refit)
        return bool(prim), bool(menu)

    def _refit(self) -> None:
        try:
            self.view.fit_columns()
            self.view.viewport().update()
        except RuntimeError:   # the table has gone
            pass

    def _ask_again(self) -> None:
        """A little after the table was filled: an action connected just after the fill is seen now, not only
        at the next repaint (which may never come for a table nobody points at)."""
        try:
            self._caps = (0.0, False, False)
            self._capabilities()
        except RuntimeError:
            pass

    def forget(self) -> None:
        """Ask the view again what its rows can do (after connecting a new action)."""
        self._caps = (0.0, False, False)
        self._kinds = None
        self.view.viewport().update()

    def _last_col(self) -> int:
        v = self.view
        if isinstance(v, QTableView):
            hh = v.horizontalHeader()
            for visual in range(hh.count() - 1, -1, -1):
                c = hh.logicalIndex(visual)
                if not hh.isSectionHidden(c):
                    return -1 if c in (getattr(v, "fixed_cols", None) or {}) else c  # a column of real buttons: leave it be
            return -1
        return 0

    def _flip(self, rect: QRect, cell: QRect) -> QRect:
        """Where a rectangle worked out for left-to-right belongs in its cell: the same place, or its mirror image
        when the view is right to left (the end of a row is then at the left)."""
        return QStyle.visualRect(self.view.layoutDirection(), cell, rect)

    def _row_buttons(self, row: int) -> list[str]:
        """The buttons at the end of this row, from the start of the row to its end: 'menu' and/or 'go'."""
        if not self.buttons:
            return []
        v = self.view
        if isinstance(v, QListWidget) and v.item(row) is not None and v.itemWidget(v.item(row)) is not None:
            return []   # a row drawn by its own widget has its own controls
        prim, menu = self._capabilities()
        out = ["menu"] if menu else []
        if prim and not self.click_acts and (self.row_ok is None or self._ok(row)):
            out.append("go")
        return out

    def _ok(self, row: int) -> bool:
        try:
            return bool(self.row_ok(row))
        except Exception:  # noqa: BLE001 - a row the caller cannot judge has no button
            return False

    def _zone_width(self) -> int:
        if not self.buttons:
            return 0
        prim, menu = self._capabilities()
        n = int(menu) + int(prim and not self.click_acts)
        return n * ZONE + (4 if n else 0)

    def button_at(self, pos: QPoint) -> tuple[int, str] | None:
        """(row, 'go' or 'menu') for a point in the viewport, or None."""
        ix = self.view.indexAt(pos)
        if not ix.isValid() or ix.column() != max(0, self._last_col()) or self._last_col() < 0:
            return None
        names = self._row_buttons(ix.row())
        if not names:
            return None
        r = self.view.visualRect(ix)
        x = r.right() - 2 - ZONE * len(names)
        for i, name in enumerate(names):
            box = self._flip(QRect(x + i * ZONE, r.top(), ZONE, r.height()), r)
            if box.left() <= pos.x() <= box.right():
                return ix.row(), name
        return None

    def button_rect(self, row: int, name: str) -> QRect:
        """Where a row's button is, in the viewport (empty when the row has no such button)."""
        col = self._last_col()
        names = self._row_buttons(row)
        if col < 0 or name not in names:
            return QRect()
        r = self.view.visualRect(self.view.model().index(row, col))
        x = r.right() - 2 - ZONE * len(names) + names.index(name) * ZONE
        return self._flip(QRect(x, r.top(), ZONE, r.height()), r)

    # -- doing it ------------------------------------------------------------------------------
    def run_primary(self, row: int) -> bool:
        prim, _m = self._capabilities()
        if not prim or row < 0 or (self.row_ok is not None and not self._ok(row)):
            return False
        if self.primary is not None:
            self.primary(row)
        else:
            cur = self.view.currentIndex()
            col = cur.column() if cur.isValid() and cur.row() == row else 0
            self.view.doubleClicked.emit(self.view.model().index(row, max(0, col)))
        return True

    def run_menu(self, row: int) -> bool:
        _p, menu = self._capabilities()
        if not menu or row < 0:
            return False
        rect = self.button_rect(row, "menu")
        vp = self.view.viewport()
        if rect.isEmpty():
            rect = self.view.visualRect(self.view.model().index(row, 0))
        pos = QPoint(rect.left() + 2, rect.bottom())
        if self.menu is not None:
            self.menu(row, vp.mapToGlobal(pos))
        else:  # exactly what a right-click on this row does
            QApplication.sendEvent(vp, QContextMenuEvent(QContextMenuEvent.Mouse, QPoint(rect.center().x(), rect.center().y()),
                                                         vp.mapToGlobal(rect.center())))
        return True

    def eventFilter(self, obj, e) -> bool:
        v = self.view
        try:
            vp = v.viewport()
        except RuntimeError:
            return False
        kind = e.type()
        if obj is vp:
            if kind == QEvent.MouseMove:
                pos = e.position().toPoint()
                ix = v.indexAt(pos)
                self._set_hover(ix.row() if ix.isValid() else -1)
                hit = self.button_at(pos)
                prim, _m = self._capabilities()
                hand = hit is not None or (ix.isValid() and prim and (self.row_ok is None or self._ok(ix.row())))
                if hand != (vp.cursor().shape() == Qt.PointingHandCursor):
                    if hand:
                        vp.setCursor(Qt.PointingHandCursor)
                    else:
                        vp.unsetCursor()
            elif kind == QEvent.Leave:
                self._set_hover(-1)
            elif kind in (QEvent.MouseButtonPress, QEvent.MouseButtonDblClick) and e.button() == Qt.LeftButton:
                hit = self.button_at(e.position().toPoint())
                self._press = hit if kind == QEvent.MouseButtonPress else None
                if hit is not None:
                    v.setCurrentIndex(v.model().index(hit[0], max(0, self._last_col())))
                    v.setFocus(Qt.MouseFocusReason)
                    return True  # the click is for the button, not for the row under it
            elif kind == QEvent.MouseButtonRelease and e.button() == Qt.LeftButton:
                hit = self.button_at(e.position().toPoint())
                press, self._press = self._press, None
                if hit is not None:
                    if hit == press:
                        if hit[1] == "go":
                            self.run_primary(hit[0])
                        else:
                            self.run_menu(hit[0])
                    return True
        elif obj is v and kind == QEvent.KeyPress:
            if e.key() in (Qt.Key_Return, Qt.Key_Enter) and not e.modifiers() & (Qt.ControlModifier | Qt.AltModifier):
                cur = v.currentIndex()
                if cur.isValid() and v.state() != QAbstractItemView.EditingState and self.run_primary(cur.row()):
                    return True
        return False

    def _set_hover(self, row: int) -> None:
        if row != self._hover:
            self._hover = row
            self.view.viewport().update()

    def helpEvent(self, e, view, option, index) -> bool:
        if e.type() == QEvent.ToolTip:
            hit = self.button_at(e.pos())
            if hit is not None:
                QToolTip.showText(e.globalPos(), (self.primary_tip or tr("Open this row (Enter)")) if hit[1] == "go" else self.menu_tip,
                                  view)
                return True
            if index.isValid():
                text = str(index.data(Qt.DisplayRole) or "")   # any cell cut short (a label, a name, a title) can be read in full by pointing at it
                if text and not index.data(Qt.ToolTipRole) and view.visualRect(index).width() < self.sizeHint(option, index).width():
                    QToolTip.showText(e.globalPos(), text, view)
                    return True
        return super().helpEvent(e, view, option, index)

    # -- what the columns are --------------------------------------------------------------------
    def _changed(self, *_a) -> None:
        self._kinds = None
        self._sync.start()
        self._again.start()

    def kinds(self) -> dict[int, str]:
        if self._kinds is None:
            self._kinds = self._work_out()
        return self._kinds

    def _work_out(self) -> dict[int, str]:
        v = self.view
        m = v.model()
        if m is None or not isinstance(v, QTableView):
            return {}
        cols = m.columnCount(QModelIndex())
        heads = [str(m.headerData(c, Qt.Horizontal) or "") for c in range(cols)]
        all_ = getattr(v, "_all", None)
        if all_ is not None:      # a table filled by fill(): judge every row, not only those on show
            rows, kw = all_
            return cells.kinds_for(heads, rows, kw.get("people"), kw.get("person_col", 0), self.hints)
        n = min(m.rowCount(QModelIndex()), 60)
        rows = [[m.index(r, c).data(Qt.DisplayRole) for c in range(cols)] for r in range(n)]
        people, pcol = None, None
        tagged = [r for r in range(n) if any(m.index(r, c).data(PERSON_ROLE) for c in range(cols))]
        if tagged:   # the column that reads like a person in the rows that are about one
            score = {c: sum(1 for r in tagged if "@" in str(rows[r][c] or "")) for c in range(cols)}
            best = max(score, key=lambda c: score[c])
            if score[best] * 2 >= len(tagged):
                people, pcol = [True], best
        return cells.kinds_for(heads, rows, people, pcol, self.hints)

    def _align_headers(self) -> None:
        """Headings of number columns sit over their figures, on the right."""
        v = self.view
        try:
            if not isinstance(v, QTableWidget):
                return
            kinds = self.kinds()
            last, zone = self._last_col(), self._zone_width()
            for c in range(v.columnCount()):
                it = v.horizontalHeaderItem(c)
                if it is None:
                    continue
                right = kinds.get(c) == cells.NUMBER
                if right and c == last and zone:
                    right = False   # its figures end before the row's buttons: a heading set to the right would sit over the buttons
                if bool(it.data(Qt.UserRole + 7)) != right:
                    it.setData(Qt.UserRole + 7, right)
                    it.setTextAlignment((Qt.AlignRight if right else Qt.AlignLeft) | Qt.AlignVCenter)
        except RuntimeError:
            pass

    # -- drawing -----------------------------------------------------------------------------------
    def initStyleOption(self, option, index) -> None:
        super().initStyleOption(option, index)
        option.text = shown_text(option.text)   # right to left: a @username, a clock or "-6" keeps its order
        if self._plain:   # the content only: the row's background has been drawn already
            option.state &= ~(QStyle.State_MouseOver | QStyle.State_Selected | QStyle.State_HasFocus)
            option.backgroundBrush = Qt.NoBrush
        elif isinstance(self.view, QTableView) and index.row() == self._hover:
            option.state |= QStyle.State_MouseOver   # the whole row lights up, not one cell
        if self.kinds().get(index.column()) == cells.NUMBER:
            option.displayAlignment = Qt.AlignRight | Qt.AlignVCenter

    def _chip_font(self, base: QFont) -> QFont:
        f = QFont(base)
        f.setPixelSize(max(10, round(11 * theme._scale)))
        f.setWeight(QFont.DemiBold)
        return f

    def _person(self, index) -> tuple[dict | None, str, str]:
        u = index.data(PERSON_ROLE)
        name, handle = cells.split_person(str(index.data(Qt.DisplayRole) or ""))
        return (u if isinstance(u, dict) else None), name, handle

    def sizeHint(self, option, index) -> QSize:
        s = super().sizeHint(option, index)
        kind = self.kinds().get(index.column())
        text = str(index.data(Qt.DisplayRole) or "")
        if kind == cells.CHIP and cells.tone_of(text) is not None:
            s.setWidth(QFontMetrics(self._chip_font(option.font)).horizontalAdvance(text) + 18 + 14)
        elif kind == cells.PERSON:
            _u, name, handle = self._person(index)
            fm = QFontMetrics(option.font)
            s.setWidth(6 + 22 + 8 + fm.horizontalAdvance(name) + (8 + fm.horizontalAdvance(handle) if handle else 0) + 10)
        if index.column() == self._last_col():
            s.setWidth(s.width() + self._zone_width())
        return s

    def paint(self, painter: QPainter, option, index) -> None:
        kind = self.kinds().get(index.column())
        text = str(index.data(Qt.DisplayRole) or "")
        last = index.column() == self._last_col()
        names = self._row_buttons(index.row()) if last else []
        zone = self._zone_width() if last else 0
        custom = (kind == cells.CHIP and cells.tone_of(text) is not None) or (kind == cells.PERSON and bool(text.strip()))
        status = None if custom else cells.status_tone(text)   # "1,234 (above)", "+12%": the figure in its status colour
        if not custom and not zone and not status:
            super().paint(painter, option, index)
            return
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        style = opt.widget.style() if opt.widget is not None else QApplication.style()
        # the row's own background (hover, selection, the line under it), across the whole cell
        bg = QStyleOptionViewItem(opt)
        bg.text = ""
        bg.icon = QIcon()
        bg.features &= ~(QStyleOptionViewItem.HasDisplay | QStyleOptionViewItem.HasDecoration)
        style.drawControl(QStyle.CE_ItemViewItem, bg, painter, opt.widget)
        inner = QRect(opt.rect)
        inner.setRight(inner.right() - zone)
        inner = self._flip(inner, opt.rect)   # the buttons are at the end of the row: at the left when right to left
        t = theme.current()
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setClipRect(opt.rect)
        if kind == cells.CHIP and custom:
            self._paint_chip(painter, inner, text, opt, t)
        elif kind == cells.PERSON and custom:
            self._paint_person(painter, inner, index, opt, t)
        else:
            painter.restore()
            self._plain = True
            try:
                shrunk = QStyleOptionViewItem(option)
                shrunk.rect = inner
                if status:
                    fg = status_text_color(status, t)
                    for role in (QPalette.Text, QPalette.HighlightedText, QPalette.WindowText):
                        shrunk.palette.setColor(role, fg)
                super().paint(painter, shrunk, index)
            finally:
                self._plain = False
            painter.save()
            painter.setRenderHint(QPainter.Antialiasing)
        if names:
            self._paint_buttons(painter, opt.rect, names, index.row(), t)
        painter.restore()

    def _paint_chip(self, p: QPainter, r: QRect, text: str, opt, t) -> None:
        fg, bg = chip_colors(cells.tone_of(text) or "neutral", t)
        f = self._chip_font(opt.font)
        fm = QFontMetrics(f)
        pad = 9
        room = max(20, r.width() - 12)
        shown = fm.elidedText(text, Qt.ElideRight, room - 2 * pad)
        w = min(room, fm.horizontalAdvance(shown) + 2 * pad)
        h = min(CHIP_H, r.height() - 4)
        box = QRectF(r.left() + 6, r.center().y() - h / 2 + 0.5, w, h)
        if self.view.layoutDirection() == Qt.RightToLeft:   # a label sits at the start of its cell
            box.moveLeft(r.left() + r.width() - 6 - w)
        p.setPen(Qt.NoPen)
        p.setBrush(bg)
        p.drawRoundedRect(box, h / 2, h / 2)
        p.setPen(fg)
        p.setFont(f)
        p.drawText(box, Qt.AlignCenter, shown_text(shown))

    def _paint_person(self, p: QPainter, r: QRect, index, opt, t) -> None:
        u, name, handle = self._person(index)
        d = max(14, min(22, r.height() - 6))
        who = u or {"nickname": name or handle.lstrip("@"), "handle": handle.lstrip("@")}
        # picture, name, @username from the start. Absolute in right-to-left: the view's painter is right to left
        # too and would swap the side back.
        start = (Qt.AlignRight | Qt.AlignAbsolute) if self.view.layoutDirection() == Qt.RightToLeft else Qt.AlignLeft
        p.drawPixmap(self._flip(QRect(r.left() + 6, r.center().y() - d // 2 + 1, d, d), r), person_pixmap(who, 36))
        x = r.left() + 6 + d + 8
        room = r.right() - x - 4
        if room <= 6:
            return
        fm = QFontMetrics(opt.font)
        p.setFont(opt.font)
        first = name or handle
        w1 = fm.horizontalAdvance(first)
        p.setPen(QColor(t.text))
        p.drawText(self._flip(QRect(x, r.top(), room, r.height()), r), Qt.AlignVCenter | start, shown_text(fm.elidedText(first, Qt.ElideRight, room)))
        rest = room - w1 - 8
        if name and handle and rest > 24:   # the @username, quieter, for as much room as is left
            p.setPen(QColor(t.muted))
            p.drawText(self._flip(QRect(x + w1 + 8, r.top(), rest, r.height()), r), Qt.AlignVCenter | start,
                       shown_text(fm.elidedText(handle, Qt.ElideRight, rest)))

    def _paint_buttons(self, p: QPainter, cell: QRect, names: list[str], row: int, t) -> None:
        hot = row == self._hover or (self.view.currentIndex().isValid() and self.view.currentIndex().row() == row
                                     and self.view.hasFocus())
        if not hot:
            # drawn on the row under the pointer (or the keyboard's row) only: the same two marks on every row of a
            # long list were noise. Their room stays kept, so nothing moves when they appear.
            return
        x = cell.right() - 2 - ZONE * len(names)
        cy = cell.center().y() + 1
        fwd = -1 if self.view.layoutDirection() == Qt.RightToLeft else 1   # "open" points to the end of the row
        for i, name in enumerate(names):
            box = QRectF(self._flip(QRect(x + i * ZONE + 2, cy - 9, ZONE - 4, 18), cell))
            col = QColor(t.text if hot else t.muted)
            if hot:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(t.border_strong))
                p.drawRoundedRect(box, 6, 6)
            cx = box.center().x()
            if name == "go":
                pen = QPen(col, 1.7)
                pen.setCapStyle(Qt.RoundCap)
                pen.setJoinStyle(Qt.RoundJoin)
                p.setPen(pen)
                p.setBrush(Qt.NoBrush)
                p.drawPolyline([QPointF(cx - 2 * fwd, cy - 4), QPointF(cx + 2 * fwd, cy), QPointF(cx - 2 * fwd, cy + 4)])
            else:
                p.setPen(Qt.NoPen)
                p.setBrush(col)
                for dx in (-5, 0, 5):
                    p.drawEllipse(QPointF(cx + dx, cy), 1.5, 1.5)


def row_look(view: QAbstractItemView, kinds: dict | None = None, primary: Callable[[int], None] | None = None,
             menu: Callable[[int, QPoint], None] | None = None, row_ok: Callable[[int], bool] | None = None,
             primary_tip: str = "", menu_tip: str = "", click_acts: bool | None = None,
             buttons: bool | None = None) -> RowLook:
    """Give a table or list the app's row look (see the top of this file). Safe to call again on
    the same view: what is passed is updated, the rest is kept.

    With nothing passed, the chevron does whatever a double-click on the row does and ⋯ opens
    whatever a right-click opens; a view with neither shows no buttons."""
    look = getattr(view, "_row_look", None)
    if not isinstance(look, RowLook):
        look = RowLook(view)
        view.setItemDelegate(look)
        view._row_look = look
        if not view.accessibleDescription():
            view.setAccessibleDescription(tr("Press Enter to open the selected row. Press the Menu key for more actions."))
    for name, val in (("hints", kinds), ("primary", primary), ("menu", menu), ("row_ok", row_ok), ("click_acts", click_acts),
                      ("buttons", buttons)):
        if val is not None:
            setattr(look, name, val)
    if primary_tip:
        look.primary_tip = primary_tip
    if menu_tip:
        look.menu_tip = menu_tip
    look.forget()
    look._sync.start()
    return look


__all__ = ["RowLook", "chip_colors", "row_look", "status_text_color"]
