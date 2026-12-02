"""Export for every list in the app.

Any table or list can be saved as a spreadsheet file (CSV) or copied, from its right-click menu:
ExportHook adds the two entries to whatever menu a list opens, and shows a small menu of its own
on lists that have none. The whole list is exported, not only the rows on show."""
from __future__ import annotations

import csv
import io
import re
import time
from pathlib import Path

from PySide6.QtCore import QEvent, QModelIndex, QObject, QPoint, Qt, QTimer
from PySide6.QtGui import QAction, QGuiApplication
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QHeaderView, QLabel, QListWidget, QMenu, QTableView, QTableWidget,
                               QWidget)

from .. import i18n
from . import icons, rtl, theme
from ..i18n import tr

NO_EXPORT = "noExport"      # set on lists that are navigation, not data
EXPORT_NAME = "exportName"  # optional: the file name stem for a list
_GROUPED = re.compile(r"^-?\d{1,3}(,\d{3})+$")
_GROUPING: dict[str, tuple[re.Pattern, str]] = {}   # language -> (what a grouped whole number looks like in it, its separator)
_ENGLISH: list = [None, {}]                         # the catalog in use, and the English text of each of its translations


def _grouped() -> tuple[re.Pattern, str]:
    """A whole number as the language in use groups it (1,234 / 1.234 / 1 234 / 12,34,567), and its separator."""
    lang = i18n.language()
    got = _GROUPING.get(lang)
    if got is None:
        marks = [ch for ch in i18n.fmt_int(12345678) if not ch.isdigit()]
        sep = marks[0] if marks else ","
        if sep.isspace():
            sep = " "            # _clean() has turned every kind of space into a plain one by then
        q = re.escape(sep)
        indian = len(marks) == 3  # 1,23,45,678
        pattern = re.compile(rf"^-?\d{{1,2}}(?:{q}\d{{2}})*{q}\d{{3}}$" if indian else rf"^-?\d{{1,3}}(?:{q}\d{{3}})+$") if marks else _GROUPED
        got = _GROUPING[lang] = (pattern, sep)
    return got


def _clean(v) -> str:
    s = " ".join(str(v if v is not None else "").split())
    pattern, sep = _grouped()
    return s.replace(sep, "") if pattern.match(s) else s  # 1,234 -> 1234 so a spreadsheet reads a number


def _english(text: str) -> str:
    """The English text a translated heading was made from, for a file name (file names stay English in every
    language); the text itself when it is not a translation."""
    lang = i18n.language()
    if lang == i18n.SOURCE:
        return text
    cat = i18n.catalog(lang)
    if _ENGLISH[0] is not cat:
        _ENGLISH[0], _ENGLISH[1] = cat, {v: k.split(i18n.CTX_SEP)[0] for k, v in cat.strings.items() if isinstance(v, str) and v}
    return _ENGLISH[1].get(text, text)


def _owner(view: QWidget):
    """The widget that knows the whole list behind a view (a paged table shows only part of it)."""
    if hasattr(view, "export_rows"):
        return view
    p = view.parentWidget()
    return p if p is not None and hasattr(p, "export_rows") else None


def table_of(view: QAbstractItemView) -> tuple[list[str], list[list[str]]]:
    """(headers, rows) for the whole list behind a view."""
    own = _owner(view)
    if own is not None:
        heads, rows = own.export_rows()
        return list(heads), [[_clean(c) for c in r] for r in rows]
    model = view.model()
    heads: list[str] = []
    cols = 0
    if model is not None:
        try:
            cols = model.columnCount(QModelIndex())
        except TypeError:  # a plain list model keeps its column count private: it has one
            cols = 1
    if isinstance(view, (QTableWidget, QTableView)) and model is not None:
        heads = [str(model.headerData(c, Qt.Horizontal) or "") for c in range(cols)]
    all_rows = getattr(view, "_all", None)  # a table filled by fill(): every row, not only those on show
    if all_rows is not None:
        return heads, [[_clean(c) for c in r] for r in all_rows[0]]
    rows: list[list[str]] = []
    if model is None:
        return heads, rows
    for r in range(model.rowCount(QModelIndex())):
        row = [_clean(model.index(r, c).data(Qt.DisplayRole)) for c in range(cols)]
        if not any(row) and isinstance(view, QListWidget):  # a row drawn by its own widget: use its texts
            w = view.itemWidget(view.item(r))
            if w is not None:
                row = [t for t in (_clean(lb.text()) for lb in w.findChildren(QLabel)) if t]
        if any(row):
            rows.append(row)
    if heads and not heads[-1] and all(len(r) == len(heads) and not r[-1] for r in rows):
        heads, rows = heads[:-1], [r[:-1] for r in rows]  # a last column of buttons
    return heads, rows


def to_csv(heads: list[str], rows: list[list[str]]) -> str:
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\r\n")
    if any(heads):
        w.writerow(heads)
    w.writerows(rows)
    return out.getvalue()


def _stem(view: QAbstractItemView, heads: list[str]) -> str:
    name = view.property(EXPORT_NAME) or (getattr(_owner(view), "export_name", "") if _owner(view) is not None else "")
    if not name:
        named = [_english(h) for h in heads if h and h != "#"]
        name = "_".join(named[:2]) if named else "list"
    return re.sub(r"[^A-Za-z0-9]+", "_", str(name)).strip("_").lower() or "list"


def export_view(win, view: QAbstractItemView) -> Path | None:
    """Save the whole list behind a view to the Exports folder. Returns the file, or None when it is empty."""
    heads, rows = table_of(view)
    if not rows:
        win.toast(tr("This list is empty: nothing to export"))
        return None
    folder = Path(win.engine.dp.exports)
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / f"{_stem(view, heads)}_{time.strftime('%Y-%m-%d_%H-%M-%S')}.csv"
    dest.write_text(to_csv(heads, rows), encoding="utf-8-sig", newline="")  # BOM so Excel reads names right
    win.toast(tr("Exported {n} rows to {name}", n=i18n.fmt_int(len(rows)), name=dest.name), "success")
    win.reveal(dest)
    return dest


def copy_view(win, view: QAbstractItemView) -> int:
    """Copy the whole list, tab-separated, ready to paste into a spreadsheet."""
    heads, rows = table_of(view)
    lines = (["\t".join(heads)] if any(heads) else []) + ["\t".join(r) for r in rows]
    QGuiApplication.clipboard().setText("\n".join(lines))
    win.toast(tr("Copied {n} rows", n=i18n.fmt_int(len(rows))) if rows else tr("This list is empty"))
    return len(rows)


def attach(menu: QMenu, win, view: QAbstractItemView) -> None:
    """Add 'Export this list' and 'Copy this list' to a menu, once."""
    if menu.property("exportAdded"):
        return
    menu.setProperty("exportAdded", True)
    t = theme.current()
    if callable(getattr(view, "drill", None)):  # this table's rows have detail behind them
        from PySide6.QtGui import QCursor
        ix = view.indexAt(view.viewport().mapFromGlobal(QCursor.pos()))
        row = ix.row() if ix.isValid() else -1
        if row >= 0:
            src = view.src(row) if hasattr(view, "src") else row
            from . import drill as _drill
            first = menu.actions()[0] if menu.actions() else None
            act = QAction(rtl.icon("list", t.text2, 16), getattr(view, "drill_label", "") or tr("Details of this row"), menu)
            act.triggered.connect(lambda: _drill.open_row(win, view, src))
            menu.insertAction(first, act)
            if first is not None:
                menu.insertSeparator(first)
    if menu.actions():
        menu.addSeparator()
    menu.addAction(icons.icon("download", t.text2, 16), tr("Export this list (CSV)"), lambda: export_view(win, view))
    menu.addAction(icons.icon("copy", t.text2, 16), tr("Copy this list"), lambda: copy_view(win, view))


def export_button(win, view_of, tip: str = ""):
    """A small Export button for a list. view_of: the view, or a function returning it. `tip`: its own tooltip,
    already in the language in use; without one it says what the button does."""
    from .widgets import button
    b = button(tr("Export"), "download", "ghost", tip or tr("Save this whole list as a spreadsheet file (CSV)"))
    b.clicked.connect(lambda: export_view(win, view_of() if callable(view_of) else view_of))
    return b


def _view_of(obj) -> QAbstractItemView | None:
    w = obj
    for _ in range(3):  # the menu's parent, the viewport that was clicked, or a row widget inside it
        if isinstance(w, QHeaderView):
            w = w.parentWidget()
            continue
        if isinstance(w, QAbstractItemView):
            return None if w.property(NO_EXPORT) else w
        w = w.parentWidget() if isinstance(w, QWidget) else None
        if w is None:
            break
    return None


class ExportHook(QObject):
    """Gives every list an export entry in its right-click menu, with no code in the list itself."""

    def __init__(self, app: QApplication):
        super().__init__(app)
        self.win = None  # the main window, set once it exists
        self._last = 0.0
        app.installEventFilter(self)

    def eventFilter(self, obj, ev) -> bool:
        if self.win is None:
            return False
        kind = ev.type()
        if kind == QEvent.Show and isinstance(obj, QMenu):
            parent = obj.parentWidget()
            view = _view_of(parent)
            if view is not None:
                attach(obj, self.win, view)
            from .capture import add_panel_actions, panel_of
            panel = panel_of(parent)
            if panel is not None and (view is not None or parent is panel):
                add_panel_actions(obj, self.win, panel)
        elif kind == QEvent.ContextMenu and isinstance(obj, QWidget):
            from .capture import panel_of
            view = _view_of(obj)
            panel = panel_of(obj)
            if (view is not None or panel is not None) and time.time() - self._last > 0.3:
                self._last = time.time()
                gpos = QPoint(ev.globalPos())
                # after the list or board has had its turn: if it opened no menu of its own, open ours
                QTimer.singleShot(0, lambda: self._fallback(view, panel, gpos))
        return False

    def _fallback(self, view: QAbstractItemView | None, panel: QWidget | None, gpos: QPoint) -> None:
        if QApplication.activePopupWidget() is not None:
            return
        host = view if view is not None else panel
        try:
            if host is None or not host.isVisible():
                return
        except RuntimeError:  # it went away meanwhile
            return
        m = QMenu(host)  # the Show hook adds the list's and the board's entries
        if view is None and panel is not None:
            from .capture import add_panel_actions
            add_panel_actions(m, self.win, panel)
        else:
            attach(m, self.win, view)
        m.exec(gpos)
