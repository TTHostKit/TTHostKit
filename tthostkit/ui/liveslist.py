"""The lives list: the one list of past lives every page shows.

A row per saved live: when, whose, how long, peak viewers, diamonds, gifters, comments, whether there is a
recording, and at the end of the row the app's row buttons (tablelook: › opens the live, ⋯ is its menu). It filters by account and period, searches, sorts on any heading, and stays
quick with hundreds of lives: the rows come straight from the saved sessions, and the figures that need a
live's chat read (gifters, the recording files) are filled in from a helper thread as they become known.

    from tthostkit.ui.liveslist import LivesList
    lst = LivesList(win)                      # every account, with account, period and search filters
    lst = LivesList(win, account_id=3)        # one account: no account filter, no account column
    lst = LivesList(win, on_open=fn)          # fn(b) is called when a live is opened: "Open", a double-click
                                              # or Enter; b is the live (a dict of insights.group_broadcasts).
                                              # Without on_open the live opens on the Live page (dive.goto_live).
    lst.opened.connect(lambda b: ...)         # also said as a signal, whoever opens it
    lst.selected.connect(lambda b: ...)       # the row the user is on changed (b is None when there is none)
    lst.refresh()                             # read the saved lives again (cheap when nothing changed)
    lst.set_lives(lives)                      # or: show exactly these lives (the page did the filtering)
"""
from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QAbstractTableModel, QEvent, QModelIndex, QSortFilterProxyModel, Qt, QTimer, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QAbstractItemView, QComboBox, QHeaderView, QSizePolicy, QTableView

from .. import hostdata, views
from .. import replay as rp
from ..logic import human_duration
from ..recorder import safe_name
from . import icons, theme
from .widgets import Card, CardHeader, EmptyState, SearchBox, add_account, button, flatten, round_pixmap
from ..i18n import tr, ntr, N_
from .. import i18n

COLS = [("when", N_("Date")), ("account", N_("Account")), ("length", N_("Length")), ("peak", N_("Peak viewers")),
        ("diamonds", N_("Diamonds")), ("gifters", N_("Gifters")), ("comments", N_("Comments")), ("rec", N_("Recording"))]
KEYS = [k for k, _n in COLS]
NUMERIC = {"length", "peak", "diamonds", "gifters", "comments"}
WIDTHS = {"when": 150, "account": 140, "length": 64, "peak": 96, "diamonds": 78, "gifters": 66, "comments": 84,
          "rec": 150}   # the last column also holds the row's buttons (open, menu)
GIVE_WAY = ["gifters", "peak", "comments", "length"]   # the columns a narrow list leaves out, first to go first
PERIODS = [(k, n) for k, n in views.PERIODS if not k.startswith("custom")]
BATCH = 12   # lives whose details are handed to the list together
UNKNOWN = "…"


def live_end(b: dict) -> float:
    return time.time() if b.get("open") else (b.get("end") or b.get("start") or 0)


class LivesModel(QAbstractTableModel):
    """A row per live. `details` holds what was read from a live's chat and folder: {key: {a, recs}}."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.lives: list[dict] = []
        self.details: dict[str, dict] = {}
        self.accounts: dict[int, dict] = {}
        self._cells: dict[tuple, tuple] = {}   # (live, column) -> (text, sort key): sorting asks for each many times
        self._cells_lang = i18n.language()     # the texts in it are in this language

    # -- filling ----------------------------------------------------------------------------
    def set_lives(self, lives: list[dict], accounts: dict[int, dict]) -> None:
        self.beginResetModel()
        self._cells.clear()
        self.lives = list(lives)
        self.accounts = accounts
        self.endResetModel()

    def add_details(self, got: list[tuple[str, dict]]) -> None:
        at = {b["key"]: i for i, b in enumerate(self.lives)}
        rows = []
        for key, d in got:
            self.details[key] = d
            for col in KEYS:
                self._cells.pop((key, col), None)
            if key in at:
                rows.append(at[key])
        if rows:
            self.dataChanged.emit(self.index(min(rows), 0), self.index(max(rows), len(COLS) - 1))

    def live(self, row: int) -> dict | None:
        return self.lives[row] if 0 <= row < len(self.lives) else None

    # -- the figures of one live ----------------------------------------------------------------
    def value(self, b: dict, col: str):
        """(text, sort key) of one cell."""
        if b.get("open"):
            return self._value(b, col)   # a live in progress changes by the minute
        if self._cells_lang != i18n.language():   # the language changed: dates, numbers and words are made again
            self._cells.clear()
            self._cells_lang = i18n.language()
        got = self._cells.get((b["key"], col))
        if got is None:
            got = self._cells[(b["key"], col)] = self._value(b, col)
        return got

    def _value(self, b: dict, col: str):
        d = self.details.get(b["key"]) or {}
        a = d.get("a") or {}
        if col == "when":
            date = i18n.fmt_date(b["start"], "full_datetime")
            # i18n: in the list of lives, after the date of a live that is on now
            return (tr("{date}  ·  LIVE", date=date) if b.get("open") else date), b["start"]
        if col == "account":
            return "@" + (b.get("handle") or ""), (b.get("handle") or "").lower()
        if col == "length":
            sec = max(0.0, live_end(b) - b["start"])
            return human_duration(sec), sec
        if col == "peak":
            n = int(a.get("peak_viewers") or b.get("peak_viewers") or 0)
            return (i18n.fmt_int(n) if n else "–"), n
        if col == "diamonds":
            n = int(a["diamonds"] if "diamonds" in a else b.get("diamonds") or 0)
            return i18n.fmt_int(n), n
        if col == "comments":
            n = int(a["comments"] if "comments" in a else b.get("comments") or 0)
            return i18n.fmt_int(n), n
        if col == "gifters":
            if "gifters" not in a:
                return UNKNOWN, -1
            return i18n.fmt_int(int(a["gifters"])), int(a["gifters"])
        if col == "rec":
            n = d.get("recs")
            if n is None:
                return UNKNOWN, -1
            # i18n: in the Recording column of a live: there is a video of it ("Video"), in more than one file, or none
            return ((ntr("Video · {n} file", "Video · {n} files", n) if n > 1 else tr("Video")) if n else tr("Chat only")), n
        return "", 0

    # -- Qt ---------------------------------------------------------------------------------
    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.lives)

    def columnCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(COLS)

    def headerData(self, section: int, orientation, role=Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return tr(COLS[section][1])
        if orientation == Qt.Horizontal and role == Qt.TextAlignmentRole:
            return int((Qt.AlignRight if KEYS[section] in NUMERIC else Qt.AlignLeft) | Qt.AlignVCenter)
        return None

    def data(self, index: QModelIndex, role=Qt.DisplayRole):
        if not index.isValid() or not (0 <= index.row() < len(self.lives)):
            return None
        b, col = self.lives[index.row()], KEYS[index.column()]
        if role == Qt.DisplayRole:
            return self.value(b, col)[0]
        if role == Qt.UserRole:
            return self.value(b, col)[1]
        if role == Qt.TextAlignmentRole:
            return int((Qt.AlignRight if col in NUMERIC else Qt.AlignLeft) | Qt.AlignVCenter)
        t = theme.current()
        if role == Qt.ForegroundRole:
            if self.value(b, col)[0] in (UNKNOWN, "–", tr("Chat only")):
                return QColor(t.muted)
            return None
        if role == Qt.DecorationRole:
            if col == "account":
                acc = self.accounts.get(b.get("account_id")) or {}
                return round_pixmap(acc.get("avatar_path"), 20, b.get("handle") or "", acc.get("nickname") or b.get("handle") or "")
            if col == "rec" and (self.details.get(b["key"]) or {}).get("recs"):
                return icons.icon("video", t.text2, 14)
            return None
        if role == Qt.ToolTipRole:
            if col == "account":
                acc = self.accounts.get(b.get("account_id")) or {}
                return flatten(acc.get("nickname") or b.get("nickname") or "") + f" @{b.get('handle') or ''}"
            if col == "when" and b.get("title"):
                return flatten(b["title"])
            if self.value(b, col)[0] == UNKNOWN:
                return tr("Being read from this live's saved chat")
            if col == "rec":
                return (tr("A recording of this live is on this computer") if (self.details.get(b["key"]) or {}).get("recs")
                        else tr("No recording was kept: the chat, gifts and numbers can still be replayed"))
        if role == Qt.AccessibleTextRole:
            return f"{tr(COLS[index.column()][1])}: {self.value(b, col)[0]}"
        return None


class LivesProxy(QSortFilterProxyModel):
    """Sorts on what a cell means (a number, a time), and keeps the lives the filters ask for."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.text = ""
        self.account: int | None = None
        self.span: tuple[float, float] | None = None
        self.setSortRole(Qt.UserRole)

    def set_filter(self, text: str | None = None, account=..., span=...) -> None:
        if text is not None:
            self.text = text.strip().lower()
        if account is not ...:
            self.account = account
        if span is not ...:
            self.span = span
        self.invalidate()

    def lessThan(self, left: QModelIndex, right: QModelIndex) -> bool:
        m: LivesModel = self.sourceModel()
        a, b = m.live(left.row()), m.live(right.row())
        if a is None or b is None:
            return False
        col = KEYS[left.column()]
        return m.value(a, col)[1] < m.value(b, col)[1]

    def filterAcceptsRow(self, row: int, parent: QModelIndex) -> bool:
        m: LivesModel = self.sourceModel()
        b = m.live(row)
        if b is None:
            return False
        if self.account and b.get("account_id") != self.account:
            return False
        if self.span and not (self.span[0] <= b["start"] < self.span[1]):
            return False
        if self.text:
            acc = m.accounts.get(b.get("account_id")) or {}
            hay = " ".join((m.value(b, "when")[0], b.get("handle") or "", b.get("nickname") or "", acc.get("nickname") or "",
                            b.get("title") or "", time.strftime("%B %A %d/%m/%Y %Y-%m-%d", time.localtime(b["start"])),
                            i18n.strftime("%B %A", b["start"]))).lower()   # found by the month and day in English and in the language in use
            return all(w in hay for w in self.text.split())
        return True


class LivesList(Card):
    """The lives list (see the top of this file).

    win:          the main window (gives db, engine and the shared right-click menu of a live)
    account_id:   show only this account's lives; None shows every account's, with an account filter
    filters:      which of "account", "period", "search" to offer (default: all that make sense)
    title:        the heading of the card
    rows_visible: None lets the list take the room its layout gives it; a number makes it that many rows tall
    on_open:      called with the live when it is opened; default: the Live page's past-live view
    limit:        the most lives listed (newest first)"""

    opened = Signal(object)
    selected = Signal(object)
    _got = Signal(int, object)

    def __init__(self, win, account_id: int | None = None, *, filters: tuple[str, ...] | None = None, title: str = "",
                 rows_visible: int | None = None, on_open: Callable[[dict], None] | None = None, limit: int = 2000,
                 subtitle: str = ""):
        super().__init__(pad=12)
        self.win, self.db = win, win.db
        self.account_id = account_id
        self._fixed_account = account_id is not None
        self._on_open = on_open
        self._limit = limit
        self._rows_visible = rows_visible
        self._subtitle = subtitle
        self._fed = False            # True once set_lives was used: the page hands the lives over itself
        self._sig: tuple | None = None
        self._gen = 0                # goes up whenever the helper thread should stop
        self._worker: threading.Thread | None = None
        self._worker_gen = -1
        self._one_account = False
        self._keep: str | None = None
        if filters is None:
            filters = ("period", "search") if self._fixed_account else ("account", "period", "search")
        self.search = SearchBox(tr("Find a live"))
        self.search.setMinimumWidth(150)
        self.search.setMaximumWidth(220)
        self.search.setToolTip(tr("Find a live by its date, title or account"))
        self.search.setAccessibleName(tr("Find a live"))
        self.search.textChanged.connect(lambda t: (self.proxy.set_filter(text=t), self._after_filter()))
        self.acc = QComboBox()
        self.acc.setMinimumWidth(150)
        self.acc.setToolTip(tr("Whose lives to list"))
        self.acc.setAccessibleName(tr("Account"))
        self.acc.currentIndexChanged.connect(lambda _i: (self.proxy.set_filter(account=self.acc.currentData()), self._after_filter()))
        self.period = QComboBox()
        for k, n in PERIODS:
            self.period.addItem(tr(n), k)
        self.period.setToolTip(tr("How far back to list lives"))
        self.period.setAccessibleName(tr("Period"))
        self.period.currentIndexChanged.connect(lambda _i: self._period_changed())
        acts = [w for k, w in (("search", self.search), ("account", self.acc), ("period", self.period)) if k in filters]
        for k, w in (("search", self.search), ("account", self.acc), ("period", self.period)):
            if k not in filters:
                w.hide()
        self.head = CardHeader(title or tr("Lives"), "radio", subtitle or tr("Saved lives"), acts)
        self.add(self.head)

        self.model = LivesModel(self)
        self.proxy = LivesProxy(self)
        self.proxy.setSourceModel(self.model)
        self.table = QTableView()
        self.table.setModel(self.proxy)
        self.table.setAccessibleName(tr("Lives"))
        self.table.setToolTip(tr("Press › at the end of a row, double-click or press Enter to open a live. ⋯ or a right-click "
                              "gives its numbers, gifts, people and recording. Click a heading to sort."))
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.setWordWrap(False)
        self.table.setTextElideMode(Qt.ElideRight)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.table.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.table.verticalHeader().hide()
        # 26 px a row, more when the words of the language in use are taller than that leaves room for (Thai, Devanagari)
        self._row_h = max(26, self.table.fontMetrics().boundingRect(" ".join(tr(n) for _k, n in COLS)).height() + 6)
        self.table.verticalHeader().setDefaultSectionSize(self._row_h)
        self.table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)   # no row is measured: quick with any number
        hh = self.table.horizontalHeader()
        hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        hh.setMinimumSectionSize(40)
        hh.setStretchLastSection(False)
        hh.setSectionsClickable(True)
        hh.setToolTip(tr("Click a heading to sort; click again to reverse"))
        for i, k in enumerate(KEYS):
            # the date takes the room that is left; every other column can be dragged wider or narrower
            hh.setSectionResizeMode(i, QHeaderView.Stretch if k == "when" else QHeaderView.Interactive)
            if k != "when":
                self.table.setColumnWidth(i, self._col_width(k))
        self.table.setSortingEnabled(True)
        self.table.sortByColumn(0, Qt.DescendingOrder)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._menu)
        self.table.doubleClicked.connect(lambda ix: self._open_row(ix.row()))
        self.table.selectionModel().currentRowChanged.connect(lambda cur, _old: self._row_changed(cur))
        # the app's row look: › at the end of a row opens the live, ⋯ opens the menu a right-click does, Enter opens
        from .. import cells
        from .tablelook import row_look
        self.look = row_look(self.table, kinds={i: (cells.NUMBER if k in NUMERIC else cells.TEXT) for i, k in enumerate(KEYS)},
                             primary=self._open_row,
                             menu=lambda row, gpos: self._menu_for(self._live_at(row), gpos),
                             primary_tip=tr("Open this live: replay it with its chat, gifts and numbers (Enter, or double-click)"),
                             menu_tip=tr("This live's numbers, gifts, people, exports and recording (the same menu as a right-click)"))
        self.table.installEventFilter(self)   # its width decides which columns there is room for
        self.add(self.table, 1)
        self.empty_box = Card(flat=True, pad=0)
        self.add(self.empty_box)
        self.empty_box.hide()
        self._empty_kind = ""
        self._got.connect(self._details_in)
        if rows_visible is not None:
            self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
        self._tick = QTimer(self)        # a live in progress gets longer: its row is drawn again now and then
        self._tick.setInterval(30000)
        self._tick.timeout.connect(self._tick_open)

    # -- the lives --------------------------------------------------------------------------
    def refresh(self) -> None:
        """Read the saved lives again. Does nothing when they are the same as last time."""
        if self._fed:
            return
        lives = hostdata.grouped(self.db, self.account_id)[:self._limit]
        self._show(lives)

    def set_lives(self, lives: list[dict]) -> None:
        """Show exactly these lives (rows of insights.group_broadcasts), newest first."""
        self._fed = True
        self._show(list(lives)[:self._limit])

    def set_account(self, account_id: int | None) -> None:
        """Change whose lives are listed (for a list made for one account)."""
        if account_id != self.account_id:
            self.account_id = account_id
            self._sig = None
            self.refresh()

    def set_period(self, key: str) -> None:
        i = self.period.findData(key)
        if i >= 0:
            self.period.setCurrentIndex(i)

    def lives(self) -> list[dict]:
        """The lives on show, in the order they are shown."""
        return [self.model.lives[self.proxy.mapToSource(self.proxy.index(r, 0)).row()] for r in range(self.proxy.rowCount())]

    def current(self) -> dict | None:
        ix = self.table.currentIndex()
        return self.model.live(self.proxy.mapToSource(ix).row()) if ix.isValid() else None

    def select(self, key: str | None) -> bool:
        """Put the list on the live with this key. False when it is not in the list."""
        for r in range(self.proxy.rowCount()):
            b = self.model.live(self.proxy.mapToSource(self.proxy.index(r, 0)).row())
            if b is not None and b["key"] == key:
                self.table.setCurrentIndex(self.proxy.index(r, 0))
                return True
        return False

    def _show(self, lives: list[dict]) -> None:
        sig = tuple((b["key"], int(b["end"]), b["open"], b.get("comments"), len(b.get("logs") or ())) for b in lives)
        if sig == self._sig:
            return
        self._sig = sig
        accounts = {a["id"]: a for a in self.db.accounts()}
        if not self._fixed_account:
            ids = [None] + sorted({b["account_id"] for b in lives}, key=lambda i: (accounts.get(i) or {}).get("handle") or "")
            if [self.acc.itemData(i) for i in range(self.acc.count())] != ids:
                cur = self.acc.currentData()
                self.acc.blockSignals(True)
                self.acc.clear()
                add_account(self.acc, None)
                for i in ids[1:]:
                    if i in accounts:
                        add_account(self.acc, accounts[i])
                self.acc.setCurrentIndex(max(0, self.acc.findData(cur)))
                self.acc.blockSignals(False)
                self.proxy.set_filter(account=self.acc.currentData())
        keep = (self.current() or {}).get("key") or self._keep
        self._gen += 1
        for b in lives:   # a live that went on since it was read is read again
            d = self.model.details.get(b["key"])
            if d is not None and d.get("end") != (0 if b["open"] else int(b["end"])):
                self.model.details.pop(b["key"], None)
        self.model.set_lives(lives, accounts)
        one = self._fixed_account or len({b["account_id"] for b in lives}) <= 1
        self._one_account = one
        self._fit_columns()
        self._after_filter(keep)
        self._tick.start() if any(b.get("open") for b in lives) else self._tick.stop()
        if self.isVisible():
            self._read_details()

    def _tick_open(self) -> None:
        rows = [i for i, b in enumerate(self.model.lives) if b.get("open")]
        if rows:
            self.model.dataChanged.emit(self.model.index(min(rows), 0), self.model.index(max(rows), len(COLS) - 1))

    # -- filters and the empty state -----------------------------------------------------------
    def _period_changed(self) -> None:
        key = self.period.currentData() or "all"
        self.proxy.set_filter(span=None if key == "all" else views.period_range(key, time.time()))
        self._after_filter()

    def clear_filters(self) -> None:
        self.search.clear()
        self.period.setCurrentIndex(0)
        if not self._fixed_account:
            self.acc.setCurrentIndex(0)

    def _after_filter(self, keep: str | None = None) -> None:
        total, shown = len(self.model.lives), self.proxy.rowCount()
        if total and not shown:
            self._set_empty("filter")
        elif not total:
            self._set_empty("none")
        else:
            self._set_empty("")
        if hasattr(self.head, "sub"):
            if not total:
                text = self._subtitle or tr("Saved lives")
            elif shown == total:
                text = tr("{total} saved · press › to open one with its chat, gifts and numbers", total=i18n.fmt_int(total))
            else:
                text = tr("{shown} of {total} saved lives", shown=i18n.fmt_int(shown), total=i18n.fmt_int(total))
            self.head.sub.setText(text)
        self._fit_height()
        if shown and not (keep and self.select(keep)) and not self.table.currentIndex().isValid():
            self.table.setCurrentIndex(self.proxy.index(0, 0))
        elif not shown:
            self.selected.emit(None)

    def _set_empty(self, kind: str) -> None:
        self.table.setVisible(not kind)
        self.empty_box.setVisible(bool(kind))
        if kind == self._empty_kind:
            return
        self._empty_kind = kind
        while self.empty_box.lay.count():
            it = self.empty_box.lay.takeAt(0)
            w_ = it.widget()
            if w_ is not None:
                w_.setParent(None)
                w_.deleteLater()
        from .lenssummary import roomy
        if kind == "filter":
            b = button(tr("Clear the filters"), "x", "", tr("Show every saved live again"))
            b.setAccessibleName(tr("Clear the filters"))
            b.clicked.connect(self.clear_filters)
            self.empty_box.add(roomy(EmptyState("search", tr("No live matches"), tr("No saved live fits the search and filters above."),
                                                b, compact=True)))
        elif kind == "none":
            self.empty_box.add(roomy(EmptyState(
                "clock", tr("No lives saved yet"),
                tr("When an account you watch goes live and the app connects, the live is saved here with its chat and gifts. "
                "Turn on auto-record in Settings → Live to keep the video too."), compact=True), 300))

    # -- columns and height -------------------------------------------------------------------
    def _col_width(self, key: str) -> int:
        """The width of a column: the one set for it, and in another language at least what its heading needs."""
        w = round(WIDTHS[key] * getattr(theme, "_scale", 1.0))
        if i18n.language() != i18n.SOURCE:
            hh = self.table.horizontalHeader()
            w = max(w, hh.fontMetrics().horizontalAdvance(tr(dict(COLS)[key])) + 30)   # the heading, its margins and the sort arrow
        return w

    def _fit_columns(self) -> None:
        """Leave out the least important columns when the list is too narrow for all of them (never squeeze)."""
        hidden = {"account"} if getattr(self, "_one_account", False) else set()
        try:
            avail = self.table.viewport().width() or self.table.width()
        except RuntimeError:
            return   # the list was closed before this delayed pass ran
        scale = getattr(theme, "_scale", 1.0)

        def need() -> int:
            return sum(self._col_width(k) for k in KEYS if k not in hidden)

        if avail > 120:
            for k in GIVE_WAY:
                if need() <= avail:
                    break
                hidden.add(k)
        for i, k in enumerate(KEYS):
            if self.table.isColumnHidden(i) != (k in hidden):
                self.table.setColumnHidden(i, k in hidden)

    def _fit_height(self) -> None:
        if self._rows_visible is None:
            self.table.setMinimumHeight(self.table.horizontalHeader().sizeHint().height() + 4 * self._row_h + 4)
            return
        n = max(1, min(self._rows_visible, self.proxy.rowCount()))
        self.table.setFixedHeight(self.table.horizontalHeader().sizeHint().height() + n * self._row_h + 4)

    def eventFilter(self, obj, e) -> bool:
        if obj is self.table and e.type() == QEvent.Resize:
            QTimer.singleShot(0, self._fit_columns)
        return False

    # -- details read on a helper thread ---------------------------------------------------------
    def showEvent(self, e) -> None:
        super().showEvent(e)
        QTimer.singleShot(0, self._fit_columns)
        self._read_details()

    def _read_details(self) -> None:
        todo = [b for b in self.model.lives if b["key"] not in self.model.details]
        if not todo or (self._worker is not None and self._worker.is_alive() and self._worker_gen == self._gen):
            return
        gen = self._worker_gen = self._gen
        folder = Path(self.win.engine.dp.recordings)

        def work() -> None:
            batch: list[tuple[str, dict]] = []
            last = time.monotonic()
            for b in todo:
                if gen != self._gen:
                    return
                d: dict = {"end": 0 if b["open"] else int(b["end"])}
                try:
                    d["a"] = hostdata.load_analysis(b)
                except Exception:  # noqa: BLE001 - a chat log that cannot be read leaves its row as it is
                    d["a"] = {}
                try:
                    d["recs"] = len(rp.find_recordings(folder / safe_name(b.get("handle") or "x"), b["start"], live_end(b),
                                                       b.get("recordings", [])))
                except Exception:  # noqa: BLE001
                    d["recs"] = None
                batch.append((b["key"], d))
                if len(batch) >= BATCH or time.monotonic() - last > 0.4:
                    if not self._hand_over(gen, batch):
                        return
                    batch, last = [], time.monotonic()
            self._hand_over(gen, batch)

        self._worker = threading.Thread(target=work, name="lives-list", daemon=True)
        self._worker.start()

    def _hand_over(self, gen: int, batch: list) -> bool:
        try:
            self._got.emit(gen, batch)
            return True
        except RuntimeError:
            return False   # the list was closed meanwhile

    def _details_in(self, _gen: int, batch: list) -> None:
        self.model.add_details(batch)   # true of the live whichever list asked: kept even after the rows changed

    def details_pending(self) -> int:
        """How many lives on the list are still being read."""
        return sum(1 for b in self.model.lives if b["key"] not in self.model.details)

    def stop(self) -> None:
        """Stop reading details (the list is going away)."""
        self._gen += 1

    # -- acting on a row ----------------------------------------------------------------------
    def _live_at(self, proxy_row: int) -> dict | None:
        ix = self.proxy.index(proxy_row, 0)
        return self.model.live(self.proxy.mapToSource(ix).row()) if ix.isValid() else None

    def _row_changed(self, cur: QModelIndex) -> None:
        b = self._live_at(cur.row()) if cur.isValid() else None
        if b is not None:
            self._keep = b["key"]
        self.selected.emit(b)

    def _open_row(self, proxy_row: int) -> None:
        b = self._live_at(proxy_row)
        if b is not None:
            self.open(b)

    def open(self, b: dict) -> None:
        self.opened.emit(b)
        if self._on_open is not None:
            self._on_open(b)
        else:
            from .dive import goto_live
            goto_live(self.win, b["account_id"], b["key"], "replay")

    def _menu(self, pos) -> None:
        ix = self.table.indexAt(pos)
        self._menu_for(self._live_at(ix.row()) if ix.isValid() else None, self.table.viewport().mapToGlobal(pos))

    def _menu_for(self, b: dict | None, gpos) -> None:
        if b is not None:
            from .dive import broadcast_menu
            broadcast_menu(self.win, self.table, b, gpos)
