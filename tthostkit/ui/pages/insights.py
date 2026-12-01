"""Insights: broadcast reports, highlight moments with clip export, supporters and best times.
Everything is computed from saved chat logs by tthostkit.insights."""
from __future__ import annotations

import asyncio
import time
from pathlib import Path

from PySide6.QtCore import QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import (QAbstractItemView, QBoxLayout, QComboBox, QGridLayout, QHBoxLayout, QHeaderView, QListWidget,
                               QListWidgetItem, QMenu, QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout,
                               QWidget)

from ... import insights as ins
from ... import paths
from ...logic import human_count, human_duration
from ...logic import items as _items
from ...recorder import safe_name
from ...tiktok import run_proc
from .. import theme
from ..widgets import FlowBox, reflow_row, Split, top_box, add_account, FitStack, Reflow, TileLayout, reflow_row, AutoList, AreaChart, Card, CardHeader, EmptyState, SearchBox, Segmented, StatCard, button, flatten, label
from .base import Page

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
METRICS = [("comments", "Comments"), ("diamonds", "Diamonds"), ("viewers", "Viewers")]
HEAT = [("diamonds_per_hour", "Diamonds / hour"), ("comments_per_min", "Comments / min"), ("avg_viewers", "Viewers"),
        ("minutes", "Minutes live")]
HEAT_VIEWER_HOUR = ("diamonds_per_viewer_hour", "Diamonds / viewer hour")  # shown when its setting is on


def person(r: dict) -> str:
    nick = flatten(r.get("nickname") or "")[:28]
    h = r.get("handle") or ""
    return f"{nick}  @{h}" if nick and h else (nick or (f"@{h}" if h else "viewer"))


def sort_key(text) -> tuple:
    """Order cells the way a person reads them: numbers as numbers (1,234 · 12% · $3.50 · 4.2K),
    times as times (1:02:03), everything else as text. Empty cells always go last."""
    s = str(text if text is not None else "").strip()
    if not s or s in ("–", "-"):
        return (2, 0, "")
    t = s.replace(",", "").replace("%", "").replace("×", "").strip()
    while t and not (t[0].isdigit() or t[0] in "-+."):
        t = t[1:]  # a currency sign in front
    mult = 1.0
    if t[-1:] in ("K", "M", "B") and len(t) > 1:
        mult = {"K": 1e3, "M": 1e6, "B": 1e9}[t[-1]]
        t = t[:-1]
    try:
        return (0, float(t) * mult, "")
    except ValueError:
        pass
    parts = s.split(":")
    if 2 <= len(parts) <= 3 and all(x.isdigit() for x in parts):
        sec = 0
        for x in parts:
            sec = sec * 60 + int(x)
        return (0, float(sec), "")
    return (1, 0, s.lower())


class FitTable(QTableWidget):
    """The app's table. Its columns fit its width (the widest give way, their text shortening
    with …, so none is hidden); drag a column edge to size it yourself; click a heading to sort
    the whole list, click again to reverse, and a third time for the original order."""

    stretch_col = 0
    fixed_cols: dict[int, int] = {}  # column -> width, for columns that hold buttons (their size is not measured)

    STRETCH_MIN = 140  # room kept for the column that takes the rest (usually the name)

    def __init__(self, rows: int, cols: int):
        super().__init__(rows, cols)
        self._user: dict[int, int] = {}   # widths the user dragged
        self._fitting = False
        self._sort: tuple[int, bool] | None = None  # (column, ascending)
        self._order: list[int] | None = None        # row on show -> row in the data it was filled from
        hh = self.horizontalHeader()
        hh.setSectionsClickable(True)
        hh.setStretchLastSection(False)
        hh.sectionResized.connect(self._resized)
        hh.sectionClicked.connect(self._header_clicked)
        # a table filled cell by cell (not through fill()) still gets its columns sized once it is filled
        self._refit = QTimer(self)
        self._refit.setSingleShot(True)
        self._refit.setInterval(0)
        self._refit.timeout.connect(self.fit_columns)
        self.model().rowsInserted.connect(lambda *_: self._refit.start())
        self.model().dataChanged.connect(lambda *_: None if self._fitting else self._refit.start())
        hh.setToolTip("Click a heading to sort. Drag the edge of a heading to size the column; double-click it to fit.")

    # -- rows: what is on show against the data it came from ---------------------------------
    def src(self, row: int) -> int:
        """The position in the original data of the row on show (they differ once sorted)."""
        if row < 0 or self._order is None or row >= len(self._order):
            return row
        return self._order[row]

    def on_double(self, fn) -> None:
        """Call fn(row in the data, column) on a double-click."""
        self.cellDoubleClicked.connect(lambda r, c: fn(self.src(r), c))

    def on_click(self, fn) -> None:
        self.cellClicked.connect(lambda r, c: fn(self.src(r), c))

    def _header_clicked(self, col: int) -> None:
        if getattr(self, "_all", None) is None or col in self.fixed_cols:
            return
        rows = self._all[0]
        if self._sort is None or self._sort[0] != col:
            numeric = sum(1 for r in rows[:50] if col < len(r) and sort_key(r[col])[0] == 0) * 2 >= max(1, min(50, len(rows)))
            self._sort = (col, not numeric)  # numbers start biggest first, text starts A to Z
        elif self._sort[1] == (not self._first_asc(col)):
            self._sort = None  # third click: back to the original order
        else:
            self._sort = (col, not self._sort[1])
        rows, kw = self._all
        fill(self, rows, _keep=True, **kw)

    def _first_asc(self, col: int) -> bool:
        rows = self._all[0]
        numeric = sum(1 for r in rows[:50] if col < len(r) and sort_key(r[col])[0] == 0) * 2 >= max(1, min(50, len(rows)))
        return not numeric

    def order_for(self, rows: list[list]) -> list[int] | None:
        """The order to show `rows` in, or None for as given."""
        hh = self.horizontalHeader()
        if self._sort is None:
            hh.setSortIndicatorShown(False)
            return None
        col, asc = self._sort
        keys = [sort_key(r[col]) if col < len(r) else (2, 0, "") for r in rows]
        filled = [i for i in range(len(rows)) if keys[i][0] != 2]
        empty = [i for i in range(len(rows)) if keys[i][0] == 2]
        filled.sort(key=lambda i: keys[i], reverse=not asc)
        hh.setSortIndicator(col, Qt.AscendingOrder if asc else Qt.DescendingOrder)
        hh.setSortIndicatorShown(True)
        return filled + empty

    # -- columns ---------------------------------------------------------------------------
    def _resized(self, col: int, _old: int, new: int) -> None:
        if not self._fitting and col not in self.fixed_cols:
            self._user[col] = max(30, new)  # the user dragged this edge: keep it

    def fit_columns(self) -> None:
        """Size every column from what it holds, measured now. (Leaving it to the header's own
        'resize to contents' went wrong for a table filled before it was on screen: the widths it
        reported were stale, and columns with room to spare stayed cut short.)"""
        hh = self.horizontalHeader()
        want: dict[int, int] = {}
        used, stretch = 0, None
        self._fitting = True
        try:
            for i in range(self.columnCount()):
                if i in self.fixed_cols:
                    hh.setSectionResizeMode(i, QHeaderView.Fixed)
                    hh.resizeSection(i, self.fixed_cols[i])
                    used += self.fixed_cols[i]
                    continue
                hh.setSectionResizeMode(i, QHeaderView.Interactive)
                if i in self._user:
                    hh.resizeSection(i, self._user[i])
                    used += self._user[i]
                elif i == self.stretch_col:
                    stretch = i
                else:
                    want[i] = max(self.sizeHintForColumn(i), hh.sectionSizeHint(i), 40)
            width = self.viewport().width()
            if width >= 50:  # too wide for the card: the widest columns give way, their text shortens with ...
                room = width - used - (self.STRETCH_MIN if stretch is not None else 0)
                for _ in range(len(want) * 4):
                    over = sum(want.values()) - room
                    wide = [i for i in want if want[i] > 48]
                    if over <= 0 or not wide:
                        break
                    i = max(wide, key=lambda k: want[k])
                    want[i] = max(48, want[i] - over)
            for i, w in want.items():
                hh.resizeSection(i, w)
            if stretch is not None:  # the name column takes whatever is left
                rest = (width - used - sum(want.values())) if width >= 50 else 0
                hh.resizeSection(stretch, max(60, rest, 0) if width >= 50 else
                                 max(self.sizeHintForColumn(stretch), hh.sectionSizeHint(stretch), self.STRETCH_MIN))
        finally:
            self._fitting = False

    def reset_columns(self) -> None:
        self._user.clear()
        self.fit_columns()

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        if e.size().width() != e.oldSize().width():
            self.fit_columns()  # start again from full-width columns: a wider card gives the room back


def rows_that_fit(widget, used: int, least: int = 8, row_h: int = 25) -> int:
    """How many table rows fit under `used` pixels of other content in the widget's window, so
    a list grows with the window instead of stopping short and leaving empty space."""
    try:
        h = widget.window().height()
    except RuntimeError:
        return least
    return max(least, (h - used) // row_h)


def make_table(headers: list[str], stretch: int = 0, row_h: int = 30) -> QTableWidget:
    row_h = max(24, row_h - 5)  # dense rows everywhere
    t = FitTable(0, len(headers))
    t.stretch_col = stretch
    t.setTextElideMode(Qt.ElideRight)
    t.horizontalHeader().setMinimumSectionSize(40)
    t.setHorizontalHeaderLabels(headers)
    t.verticalHeader().hide()
    t.verticalHeader().setDefaultSectionSize(row_h)
    t.setShowGrid(False)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setSelectionMode(QAbstractItemView.SingleSelection)
    t.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    hh = t.horizontalHeader()
    hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    return t


PAGE = 100  # people shown before "Show more"


def _more_button(t: QTableWidget):
    """The 'Show more' button under a table, made once and placed right after it in its layout."""
    b = getattr(t, "_more_btn", None)
    if b is not None:
        return b
    lay = t.parentWidget().layout() if t.parentWidget() is not None else None
    if lay is None or lay.indexOf(t) < 0:
        return None
    b = button("Show more", "chevron-right", "ghost", "Show the next 100 people")
    b.clicked.connect(lambda: _show_more(t))
    lay.insertWidget(lay.indexOf(t) + 1, b, 0, Qt.AlignLeft)
    t._more_btn = b
    return b


def _show_more(t: QTableWidget) -> None:
    rows, kw = t._all
    t._shown = min(len(rows), t._shown + PAGE)
    bar = t.verticalScrollBar().value()
    fill(t, rows, _keep=True, **kw)
    t.verticalScrollBar().setValue(bar)


def fill(t: QTableWidget, rows: list[list], fit: bool = True, max_rows: int = 12,
         people: list | None = None, page=None, person_col: int = 0, _keep: bool = False) -> None:
    """Fill a table. `people` (one dict per row) says who each row is about, which gives the
    table the right-click person menu; `page` is the Insights page, for 'Supporter history'.

    A long list shows its first 100 rows with a 'Show more' button under the table for the next
    100; the table itself stays `max_rows` tall and scrolls inside."""
    total = len(rows)
    if not _keep or not hasattr(t, "_shown"):
        t._shown = PAGE
    t._all = (rows, {"fit": fit, "max_rows": max_rows, "people": people, "page": page, "person_col": person_col})
    shown = min(total, getattr(t, "_shown", PAGE))
    if total > shown or getattr(t, "_more_btn", None) is not None:
        b = _more_button(t)
        if b is not None:
            left = total - shown
            b.setVisible(left > 0)
            b.setText(f" Show {min(PAGE, left)} more  ·  {left:,} not shown")
    order = t.order_for(rows) if isinstance(t, FitTable) else None
    if order is not None:
        rows = [rows[i] for i in order]
        if people is not None:
            people = [people[i] if i < len(people) else None for i in order]
    if isinstance(t, FitTable):
        t._order = order
    rows = rows[:shown]
    if people is not None:
        people = people[:shown]
    t.setRowCount(len(rows))
    if people is not None and page is not None and not getattr(t, "_people_on", False):
        from ..people import enable_people
        enable_people(t, page.win, history=page.open_supporter, gifter=getattr(page, "open_gifter", None))
        t._people_on = True
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            it = QTableWidgetItem(str(v))
            if isinstance(v, str) and len(v) > 28:
                it.setToolTip(v)  # a long message can always be read in full by pointing at it
            if isinstance(v, (int, float)) or (isinstance(v, str) and v[:1].isdigit() and c > 0):
                it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            t.setItem(r, c, it)
        if people is not None and r < len(people) and t.item(r, person_col) is not None:
            from ..people import as_person, tag
            tag(t.item(r, person_col), people[r])
            who_ = as_person(people[r])
            if who_ is not None:  # their picture beside their name
                from ..widgets import person_icon
                t.item(r, person_col).setIcon(person_icon(who_))
            if person_col:
                tag(t.item(r, 0), people[r])
    if isinstance(t, FitTable):
        t.fit_columns()
    if fit:
        n = min(max(1, len(rows)), max_rows)
        t.setFixedHeight(t.horizontalHeader().sizeHint().height() + n * t.verticalHeader().defaultSectionSize() + 6)


class Heatmap(QWidget):
    """Seven days by twenty-four hours; the stronger the colour, the better that hour has been."""

    def __init__(self):
        super().__init__()
        self.grid: list[list[dict]] = []
        self.metric_key = "diamonds_per_hour"
        self.setMinimumHeight(250)
        self.setMouseTracking(True)

    def set(self, grid: list[list[dict]], metric: str) -> None:
        self.grid, self.metric_key = grid, metric
        self.update()

    def _geom(self):
        left, top = 44, 22
        cw = max(8.0, (self.width() - left - 6) / 24)
        ch = max(8.0, (self.height() - top - 6) / 7)
        return left, top, cw, ch

    def mouseMoveEvent(self, e):
        if not self.grid:
            return
        left, top, cw, ch = self._geom()
        h, d = int((e.position().x() - left) // cw), int((e.position().y() - top) // ch)
        if 0 <= d < 7 and 0 <= h < 24:
            c = self.grid[d][h]
            if c["minutes"]:
                self.setToolTip(f"{DAYS[d]} {h:02d}:00 · {c['minutes']:.0f} min live · {c['comments']} comments · "
                                f"{c['diamonds']:,} diamonds" + (f" · {c['avg_viewers']} avg viewers" if c["avg_viewers"] else ""))
            else:
                self.setToolTip(f"{DAYS[d]} {h:02d}:00 · no live recorded")

    def paintEvent(self, _e):
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        f = QFont(self.font())
        f.setPixelSize(11)
        p.setFont(f)
        left, top, cw, ch = self._geom()
        p.setPen(QColor(t.muted))
        for h in range(0, 24, 3):
            p.drawText(QRectF(left + h * cw, 0, cw * 3, top - 4), Qt.AlignLeft | Qt.AlignVCenter, f"{h:02d}:00")
        mx = max([c[self.metric_key] for row in self.grid for c in row] + [0]) if self.grid else 0
        acc = QColor(t.accent)
        for d in range(7):
            p.setPen(QColor(t.muted))
            p.drawText(QRectF(0, top + d * ch, left - 8, ch), Qt.AlignRight | Qt.AlignVCenter, DAYS[d])
            for h in range(24):
                r = QRectF(left + h * cw + 1.5, top + d * ch + 1.5, cw - 3, ch - 3)
                c = self.grid[d][h] if self.grid else None
                col = QColor(t.border)
                if c and c["minutes"]:
                    col = QColor(acc)
                    col.setAlpha(40 + int(215 * (c[self.metric_key] / mx)) if mx else 40)
                p.setPen(Qt.NoPen)
                p.setBrush(col)
                p.drawRoundedRect(r, 4, 4)


# The lenses of the Analytics page and the views under each. A view is either one of the page's
# own panels or one of views.py's, drawn by the shared ViewPanel.
LENSES = [
    ("overview", "Overview", [("overview", "Overview"), ("goals", "Goals"), ("forecast", "Forecast")]),
    ("host", "Host", [("broadcasts", "Broadcasts"), ("scorecard", "Scorecard"), ("repeat", "What to repeat"), ("length", "Length"),
                      ("times", "Best times"), ("battles", "Battles"), ("topics", "Chat topics"), ("posts", "Posts"), ("postlive", "Posts and lives")]),
    ("gifterlens", "Gifters", [("giving", "Over time"), ("gifters", "Gifters"), ("gifts", "Gifts"), ("timing", "Gift timing"), ("lifecycle", "Lifecycle"),
                               ("winback", "Win back"), ("supporters", "Supporters")]),
    ("audience", "Audience", [("funnel", "Funnel"), ("cohorts", "Loyalty"), ("followers", "Followers"), ("followers_back", "New followers"),
                              ("guests", "Guests"), ("shared", "Shared audience")]),
    ("reports", "Reports", [("reports", "Reports"), ("hosts", "Hosts side by side"), ("rival", "Rival")]),
]
VIEW_TABS = {"overview", "goals", "repeat", "length", "battles", "topics", "timing", "lifecycle", "winback", "funnel", "cohorts",
             "followers_back", "shared", "hosts", "forecast", "postlive", "rival", "giving"}
READ_AHEAD = 3  # this many lives not yet read from disk are read off the window's thread before the page is shown
# views made from nothing but the finished lives of the period on the bar: they are the same a minute later
STEADY_TABS = {"repeat", "length", "battles", "topics", "timing", "lifecycle", "winback", "funnel", "cohorts", "followers_back"}
NO_LIVE_NEEDED = {"posts", "followers", "reports", "hosts", "goals", "overview", "forecast", "postlive", "rival", "giving"}


class LensTabs(QWidget):
    """Two rows that stand in for one tab bar: the lens (whose question is this?) and the views
    under it. It answers value() and set() like a single tab bar, so the page need not know."""

    changed = Signal(str)

    def __init__(self, current: str = "overview"):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)
        self.top = FlowBox(spacing=8)
        self.lens = Segmented([(k, n) for k, n, _t in LENSES], LENSES[0][0])
        self.lens.setToolTip("Whose question is it? Each lens has its own views underneath.")
        self.lens.changed.connect(self._lens_changed)
        self.top.add(self.lens)
        v.addWidget(self.top)
        self.rows: dict[str, Segmented] = {}
        self.buttons: dict[str, object] = {}
        for k, _n, tabs in LENSES:
            seg = Segmented(tabs, tabs[0][0])
            seg.changed.connect(lambda tab, lens=k: self._picked(lens, tab))
            seg.setVisible(False)
            self.rows[k] = seg
            self.buttons.update(seg.buttons)
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            row.addWidget(seg)
            row.addStretch(1)
            v.addLayout(row)
        self.set(current)

    def _picked(self, lens: str, tab: str) -> None:
        """A view was chosen: make sure its lens is the one on show, then say so."""
        if self.lens.value() != lens:
            self.lens.set(lens)
            for k, seg in self.rows.items():
                seg.setVisible(k == lens)
        self.changed.emit(tab)

    def _lens_changed(self, key: str) -> None:
        for k, seg in self.rows.items():
            seg.setVisible(k == key)
        self.changed.emit(self.value())

    def value(self) -> str:
        return self.rows[self.lens.value()].value()

    def lens_of(self, tab: str) -> str:
        return next((k for k, _n, tabs in LENSES if any(t == tab for t, _x in tabs)), LENSES[0][0])

    def set(self, tab: str) -> None:
        """Show this view (and the lens it belongs to) without announcing a change."""
        k = self.lens_of(tab)
        self.lens.set(k)
        for kk, seg in self.rows.items():
            seg.setVisible(kk == k)
        self.rows[k].set(tab)

    def go(self, tab: str) -> None:
        self.set(tab)
        self.changed.emit(self.value())


class InsightsPage(Page):
    job_done = Signal(str, str)  # (output path or "", error text)
    reel_done = Signal(str, str)  # (output path or "", message)
    read_done = Signal(object)    # (the lives that were read ahead: _read_first's key)

    def __init__(self, win):
        self.acc = QComboBox()
        self.acc.setMinimumWidth(200)
        self.tab = LensTabs("overview")
        self.digest_btn = button("Weekly digest", "chart", "", "Make this week's one-page summary now and open it")
        self.copilot_btn = button("Co-pilot", "eye", "", "Open the always-on-top helper for your own live: new chatters, "
                                  "returning supporters, unanswered questions and your goal")
        super().__init__(win, "Analytics", "How the lives are going, who gives, who comes back, and what to do next",
                         [self.acc, self.digest_btn, self.copilot_btn])
        self.digest_btn.clicked.connect(self._digest_now)
        self.copilot_btn.clicked.connect(self._open_copilot)
        # one bar every view obeys: when, and compared with what; and what a diamond is worth
        from ... import views as _views
        self.period = QComboBox()
        for k, n in _views.PERIODS:
            self.period.addItem(n, k)
        self.period.setToolTip("The period every view on this page covers")
        self.period.currentIndexChanged.connect(lambda _i: self.refresh(force=True))
        self.period.activated.connect(self._period_picked)
        # Gifters > Over time only: whose gifting, and in what steps
        self.span = QComboBox()
        self.span.addItem("This account", False)
        self.span.addItem("All accounts together", True)
        self.span.setToolTip("Show the gifting of the account picked at the top, or of every account added to the app, added up")
        self.step = QComboBox()
        for k_, n_ in (("", "Steps: automatic"), ("day", "By day"), ("week", "By week"), ("month", "By month")):
            self.step.addItem(n_, k_)
        self.step.setToolTip("How the period is cut up. Automatic uses days for a few weeks, weeks for a few months, months beyond.")
        for c_ in (self.span, self.step):
            c_.currentIndexChanged.connect(lambda _i: self.refresh(force=True))
            c_.setVisible(False)
        self.compare = QComboBox()
        self.compare.addItem("Compared with the period before", True)
        self.compare.addItem("No comparison", False)
        self.compare.setToolTip("Show each number's change against the period just before, of the same length")
        self.compare.currentIndexChanged.connect(lambda _i: self.refresh(force=True))
        self.rate_btn = button("", "sparkles", "ghost", "What one diamond is worth, used for every money figure. Click to change it.")
        self.rate_btn.clicked.connect(self._edit_rate)
        self.goal_btn = button("Goal", "star", "ghost", "Set a monthly diamond or follower goal for this account")
        self.goal_btn.clicked.connect(self._edit_goal)
        for w_ in (self.period, self.compare, self.span, self.step, self.rate_btn, self.goal_btn):
            self.tab.top.add(w_)
        self.body.addWidget(self.tab)
        self._sig = None
        self._read_key: tuple | None = None   # the lives last read ahead of showing them (see _read_first)
        self._reading: tuple | None = None    # ... and those being read right now
        self.read_done.connect(self._read_done)
        self.cur: dict | None = None      # selected broadcast
        self.cur_a: dict | None = None    # its analysis
        self.cur_ev: list[dict] = []
        self.cur_recs: list[tuple[Path, float]] = []
        self.blist: list[dict] = []
        self.acc.currentIndexChanged.connect(lambda _i: self.refresh(force=True))
        self.tab.changed.connect(lambda _k: (self.scroll_top(), self.refresh(force=True)))
        self.job_done.connect(self._job_done)
        self.reel_done.connect(self._reel_done)

        self.stack = FitStack()
        self.stack.addWidget(self._build_broadcasts())
        self.stack.addWidget(self._build_supporters())
        self.stack.addWidget(self._build_times())
        from . import hosttools  # here, not at the top: hosttools uses this module's table helpers
        self.hosttools = hosttools
        from . import scorecards
        self.panels = {"scorecard": scorecards.ScorecardPanel(), "gifters": scorecards.GifterBoardPanel(),
                       "gifts": hosttools.GiftPanel(), "followers": hosttools.FollowerPanel(),
                       "posts": hosttools.PostPerfPanel(), "guests": hosttools.GuestPanel()}
        for w in self.panels.values():
            self.stack.addWidget(w)
        from ..viewpanel import ViewPanel
        self.viewpanel = ViewPanel(self)
        self.stack.addWidget(self.viewpanel)
        self.reports_panel = self._build_reports()
        self.stack.addWidget(self.reports_panel)
        self._view_cache: dict[tuple, object] = {}
        self.empty = Card()
        self.empty.add(EmptyState("chart", "No broadcasts recorded yet",
                                  "A report appears here after TT HostKit has been connected to a live with "
                                  "\"Save chat logs\" on. Watch your own account to get your own numbers."), 1)
        self.stack.addWidget(self.empty)
        self.body.addWidget(self.stack, 1)

    # -- building ----------------------------------------------------------------
    def _build_broadcasts(self) -> QWidget:
        w = h = Split("insights.broadcasts", need=860)  # the list moves above the report when the window is narrow
        lc = Card(pad=12)
        lc.add(CardHeader("Broadcasts", "radio"))
        self.list = AutoList()
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.currentRowChanged.connect(self._pick)
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._blist_menu)
        self.list.setToolTip("Right-click a broadcast to replay it or open its gifts and people")
        lc.add(self.list)
        lc.setMinimumWidth(200)
        h.addWidget(top_box(lc))

        right_host = QWidget()
        right = QVBoxLayout(right_host)
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(10)
        head = QHBoxLayout()
        tv = QVBoxLayout()
        tv.setSpacing(2)
        self.b_title = label("", "h2")
        self.b_sub = label("", "small", wrap=True)
        self.b_sub.setTextFormat(Qt.PlainText)
        tv.addWidget(self.b_title)
        tv.addWidget(self.b_sub)
        head.addLayout(tv, 1)
        self.export_btn = button("Export", "download", "primary", "Report, markers, chapters and chat for editing")
        m = QMenu(self.export_btn)
        for key, text in (("report", "Broadcast report (HTML)"), ("chapters", "Chapter list (.txt)"),
                          ("markers", "Highlight markers (.csv)"), ("edl", "DaVinci Resolve markers (.edl)"),
                          ("srt", "Chat as subtitles (.srt)"), ("chat", "Chat and gifts (.csv)")):
            m.addAction(text, lambda k=key: self._export(k))
        m.addSeparator()
        m.addAction("Export everything", lambda: self._export("all"))
        m.addSeparator()  # for posting: pictures and short videos made from this live's numbers
        from .. import share
        sm = m.addMenu("Share card")
        for key, text in share.CARD_NAMES:
            sm.addAction(text, lambda k=key: self._share("card", k))
        am = m.addMenu("Animated card")
        for key, text in share.VIDEO_NAMES:
            am.addAction(text, lambda k=key: self._share("video", k))
        m.addAction("End-of-live pack", lambda: self._share("pack", ""))
        self.export_btn.setMenu(m)
        self.reel_btn = button("Highlight reel", "film", "", "Cut this broadcast's best moments into one video. "
                               "Needs a recording of the broadcast.")
        self.reel_btn.clicked.connect(self._reel)
        self.replay_btn = button("Replay", "play", "", "Watch the recording with the chat and gifts moving in step. "
                                 "Without a recording it steps through the chat and gifts on their own.")
        self.replay_btn.clicked.connect(self._replay)
        acts = FlowBox(spacing=8, right=True)  # the three buttons wrap under the title when the pane is narrow
        for b_ in (self.replay_btn, self.reel_btn, self.export_btn):
            acts.add(b_)
        head_host, head_lay = reflow_row(need=600, spacing=8)
        head_lay.addLayout(head, 1)
        head_lay.addWidget(acts)
        right.addWidget(head_host)

        g = TileLayout(min_width=165, spacing=10, max_cols=3)
        self.kpi: dict[str, StatCard] = {}
        for i, (key, icon, title, tone) in enumerate((
                ("duration", "clock", "Time live", "accent"), ("viewers", "eye", "Peak viewers", "info"),
                ("comments", "message", "Comments", "accent"), ("diamonds", "gift", "Diamonds", "warning"),
                ("money", "trending-up", "Estimated earnings", "success"), ("follows", "user-plus", "New followers", "live"))):
            c = StatCard(icon, title, tone)
            self.kpi[key] = c
            g.addWidget(c)
        right.addLayout(g)

        cc = Card()
        self.metric_key = Segmented(METRICS, "comments")
        self.metric_key.changed.connect(lambda _k: self._draw_chart())
        cc.add(CardHeader("Minute by minute", "activity", "", [self.metric_key]))
        self.chart = AreaChart()
        self.chart.floor = 0
        self.chart.setMinimumHeight(210)
        cc.add(self.chart)
        right.addWidget(cc)

        hc = Card()
        hc.add(CardHeader("Highlights", "sparkles", "Moments worth clipping, found from chat, gifts and viewers"))
        self.rec_lbl = label("", "small", wrap=True)
        hc.add(self.rec_lbl)
        self.hl = make_table(["Time", "Moment", "Detail", ""], stretch=2, row_h=32)
        self.hl.fixed_cols = {3: 96}  # room for the Clip button
        self.hl.fit_columns()
        self.hl.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self.hl.setColumnWidth(3, 96)
        self.hl.setContextMenuPolicy(Qt.CustomContextMenu)
        self.hl.customContextMenuRequested.connect(self._hl_menu)
        hc.add(self.hl)
        self.hl_empty = label("No stand-out moments in this broadcast. Use \"Mark\" in the live viewer to flag your own.",
                              "muted", wrap=True)
        hc.add(self.hl_empty)
        right.addWidget(hc)

        two_host, two = reflow_row(need=560, spacing=10)
        gc = Card()
        gc.add(CardHeader("Top gifters", "gift"))
        self.gifters = make_table(["Viewer", "Diamonds", "Gifts"])
        gc.add(self.gifters)
        two.addWidget(gc, 1, Qt.AlignTop)
        tc = Card()
        tc.add(CardHeader("Most active in chat", "message"))
        self.chatters = make_table(["Viewer", "Comments"])
        tc.add(self.chatters)
        two.addWidget(tc, 1, Qt.AlignTop)
        right.addWidget(two_host)
        right.addStretch(1)
        h.addWidget(right_host)
        h.setStretchFactor(1, 1)
        h.setSizes([280, 1000])
        return w

    def _build_supporters(self) -> QWidget:
        c = Card()
        self.sup_search = SearchBox("Find a viewer")
        self.sup_search.setFixedWidth(220)
        self.sup_search.textChanged.connect(lambda _t: self._fill_supporters())
        ex = button("Export CSV", "download", "", "Save this table for a spreadsheet")
        ex.clicked.connect(lambda: self._export("supporters"))
        self.sup_head = CardHeader("Supporters", "heart", "Everyone who gifted or chatted, across every broadcast",
                                   [self.sup_search, ex])
        c.add(self.sup_head)
        self.sup = make_table(["Viewer", "Diamonds", "Est. value", "Gifts", "Comments", "Lives", "Last seen"], row_h=32)
        self.sup.setMinimumHeight(360)
        self.sup.setToolTip("Double-click a viewer for their full history and your private note")
        self.sup.on_double(lambda r, _c: self._open_shown_supporter(r))
        c.add(self.sup, 1)
        self.sup_rows: list[dict] = []
        self.sup_shown: list[dict] = []
        w = QWidget()
        self.sup_box = QVBoxLayout(w)
        self.sup_box.setContentsMargins(0, 0, 0, 0)
        self.sup_box.setSpacing(10)
        self.quiet_holder = QVBoxLayout()
        self.sup_box.addLayout(self.quiet_holder)
        self.sup_box.addWidget(c, 1)
        return w

    def _build_times(self) -> QWidget:
        c = Card()
        self.heat_metric = QComboBox()  # a drop-down: five measures do not fit a narrow window side by side
        for k_, n_ in HEAT + ([HEAT_VIEWER_HOUR] if self.settings.get("analytics.viewer_hour") else []):
            self.heat_metric.addItem(n_, k_)
        self.heat_metric.setToolTip("What the colour of each hour shows")
        self.heat_metric.currentIndexChanged.connect(lambda _i: self._fill_times())
        c.add(CardHeader("Best times to go live", "clock", "Built from your own broadcasts, in your local time",
                         [self.heat_metric]))
        self.best_lbl = label("", "h3", wrap=True)
        c.add(self.best_lbl)
        self.heat = Heatmap()
        self.heat.setFixedHeight(300)
        c.add(self.heat)
        c.lay.addStretch(1)
        self.heat_note = label("", "small", wrap=True)
        c.add(self.heat_note)
        self.times: dict | None = None
        return c

    # -- data ----------------------------------------------------------------------
    def _load(self, b: dict) -> tuple[dict, list[dict]]:
        """(analysis, events) of one broadcast, from the one store every page and the phone share (hostdata):
        this page used to keep a second copy of every live it had shown, for as long as the app ran."""
        from ... import hostdata
        return hostdata.load_broadcast(b)

    def _read_first(self, aid: int, tab: str, bl: list[dict], every: list[dict]) -> bool:
        """Reading a live's chat from disk takes a moment, and a period can hold hundreds of lives. When several
        of the lives about to be shown have not been read yet, they are read on a helper thread while the page
        says so, instead of the window standing still. True: that is under way, and the page is shown by
        _read_done. Asked once per set of lives: whatever is still unread after that is read as before."""
        from ... import hostdata, views
        want = list(bl)
        if tab in VIEW_TABS and self.compare.currentData():
            pr = views.previous_range(self.period.currentData() or "all", time.time())
            want += [b for b in every if pr and pr[0] <= b["start"] < pr[1]]
        newest = {b["key"] for b in every[:hostdata.ALL_LIVES]}
        want = [b for b in want if b["key"] in newest]
        need = views.KEPT.get(tab, "")  # what this view works out from each live's events, also done there
        key = (aid, need, tuple(b["key"] for b in want))
        if key != self._reading:
            if key == self._read_key or not self.engine.loop.is_running() or hostdata.unread(want, need) < READ_AHEAD:
                return False
            self._read_key = self._reading = key

            async def go() -> None:
                try:
                    await asyncio.get_running_loop().run_in_executor(None, hostdata.read_ahead, want, lambda b: views.prepare(b, tab))
                finally:
                    try:
                        self.read_done.emit(key)
                    except RuntimeError:
                        pass  # the page was rebuilt meanwhile

            self.engine.submit(go())
        self.stack.setCurrentWidget(self.viewpanel)
        n = len(want)
        self.viewpanel.show_view(views.View(tab, "Working…", [f"Reading {n:,} saved live{'s' if n != 1 else ''}. "
                                                              "This takes a moment the first time."]))
        return True

    def _read_done(self, key: object) -> None:
        if key == self._reading:
            self._reading = None
            self.refresh(force=True)

    def _rate(self) -> tuple[float, str]:
        aid = self.acc.currentData()
        return self.engine.money(self.db.account(aid) if aid else None)

    def refresh(self, force: bool = False):
        from ... import hostdata
        rows = self.db.sessions(5000)
        with_data = {r["account_id"] for r in rows}
        # Posts and Followers work from stored posts and the follower list, so they need no recorded live
        no_live_needed = self.tab.value() in NO_LIVE_NEEDED
        accs = [a for a in self.db.accounts() if a["id"] in with_data or no_live_needed]
        ids = [a["id"] for a in accs]
        if [self.acc.itemData(i) for i in range(self.acc.count())] != ids:
            cur = self.acc.currentData()
            self.acc.blockSignals(True)
            self.acc.clear()
            for a in accs:
                add_account(self.acc, a)
            if cur in ids:
                self.acc.setCurrentIndex(ids.index(cur))
            self.acc.blockSignals(False)
        aid = self.acc.currentData()
        self.acc.setVisible(len(ids) > 1)
        every = ins.group_broadcasts([r for r in rows if r["account_id"] == aid]) if aid else []
        start, end = self._scope()
        bl = [b for b in every if start <= b["start"] < end]  # every view obeys the period
        tab = self.tab.value()
        for c_ in (self.span, self.step):
            if c_.isVisibleTo(self) != (tab == "giving"):
                c_.setVisible(tab == "giving")
        rate, sym = self._rate()
        text = f" {sym}{rate:g} a diamond"
        if self.rate_btn.text() != text:
            self.rate_btn.setText(text)
        # What is on show is rebuilt when this changes. A view made only from the period's finished lives does not
        # change as the minutes pass, so the minute is left out for those (it used to make every view be worked out
        # again each minute, on the window's thread). A live in progress, and every view that also reads the clock,
        # other accounts, posts or the follower list, keep the minute.
        steady = tab in STEADY_TABS and not any(b["open"] for b in bl)
        also: tuple = ()
        if steady and tab == "length":
            also = (self.settings.get("analytics.length_min_lives"), self.settings.get("analytics.length_tail_pct"))
        elif steady and tab == "topics" and self.compare.currentData():  # compared with the lives of the period before
            from ... import views
            pr = views.previous_range(self.period.currentData() or "all", time.time())
            also = tuple((b["key"], b["open"]) for b in every if pr and pr[0] <= b["start"] < pr[1])
            steady = not any(o for _k, o in also)
        sig = (aid, tab, tuple((b["key"], int(b["end"]), b["open"], b["comments"], len(b["logs"])) for b in bl),
               (len(every), also) if steady else int(time.time() // 60),
               self.period.currentData(), self.compare.currentData(), rate, sym, self.span.currentData(), self.step.currentData())
        if sig == self._sig and not force:
            return
        self._sig = sig
        self.blist = bl
        if tab == "reports":
            self.stack.setCurrentWidget(self.reports_panel)
            return
        if aid and (tab, sig) not in self._view_cache and self._read_first(aid, tab, bl, every):
            return  # shown again, by _read_done, once the lives have been read
        if tab in VIEW_TABS:
            self.stack.setCurrentWidget(self.viewpanel)
            self._show_view(tab, aid, sig)
            return
        if tab in self.panels and (bl or no_live_needed) and aid:
            acc = self.db.account(aid) or {}
            self.stack.setCurrentWidget(self.panels[tab])
            self.panels[tab].load(self, acc, self._hb(aid))
            return
        if not bl:
            self.stack.setCurrentWidget(self.empty)
            return
        self.stack.setCurrentIndex({"broadcasts": 0, "supporters": 1, "times": 2}[tab])
        if tab == "broadcasts":
            keep = self.cur["key"] if self.cur else None
            self.list.blockSignals(True)
            self.list.clear()
            sel = 0
            for i, b in enumerate(bl):
                dur = human_duration((time.time() if b["open"] else b["end"]) - b["start"])
                a = hostdata.load_analysis(b)  # cached; counts here match the report (chat replays removed)
                txt = (time.strftime("%a %d %b %Y · %H:%M", time.localtime(b["start"])) + ("   LIVE" if b["open"] else "")
                       + f"\n{dur} · {a['comments']:,} comments · {a['diamonds']:,} diamonds")
                it = QListWidgetItem(txt)
                it.setSizeHint(QSize(100, 40))
                self.list.addItem(it)
                if b["key"] == keep:
                    sel = i
            self.list.setCurrentRow(sel)
            self.list.blockSignals(False)
            self._pick(sel)
        elif tab == "supporters":
            self.sup_rows = hostdata.supporters([hostdata.loaded(b) for b in bl[:200]])
            self._fill_supporters()
            self._fill_quiet(aid)
        else:
            self.times = ins.best_times([hostdata.load_analysis(b) for b in bl[:200]])
            from ... import hostintel
            hostintel.add_per_viewer_hour(self.times["grid"])  # what an hour of one viewer's attention brought
            self._fill_times()

    def _pick(self, row: int):
        if not (0 <= row < len(self.blist)):
            return
        b = self.blist[row]
        a, ev = self._load(b)
        self.cur, self.cur_a, self.cur_ev = b, a, ev
        rate, sym = self._rate()
        self.b_title.setText(time.strftime("%A %d %B %Y, %H:%M", time.localtime(a["start"])))
        bits = [flatten(b.get("nickname") or "") + f" @{b['handle']}"]
        if b.get("title"):
            bits.append(flatten(b["title"])[:80])
        if a["guests"]:
            named = ["@" + g["handle"] for g in a["guests"] if g["handle"]]
            rest = len(a["guests"]) - len(named[:8])
            n = len(a["guests"])
            bits.append(f"{n} guest{'s' if n != 1 else ''} on screen"
                        + (": " + ", ".join(named[:8]) + (f" and {rest} more" if rest else "") if named else ""))
        self.b_sub.setText(" · ".join(x for x in bits if x.strip()))
        peak = a["peak_viewers"] or b["peak_viewers"]
        self.kpi["duration"].set(human_duration(a["duration"]))
        self.kpi["viewers"].set(human_count(peak) if peak else "–",
                                f"avg {human_count(a['avg_viewers'])}" if a["avg_viewers"] else "")
        self.kpi["comments"].set(f"{a['comments']:,}", f"{a['chatters']} people")
        self.kpi["diamonds"].set(f"{a['diamonds']:,}", f"{a['gifts']} gifts · {a['gifters']} gifters")
        self.kpi["money"].set(ins.money(a["diamonds"], rate, sym), f"at {sym}{rate:g} per diamond")
        self.kpi["follows"].set(f"{a['follows']:,}")
        self._draw_chart()
        acc = self.db.account(b["account_id"]) or {}
        self.cur_recs = ins.recordings_for(self.engine.dp.recordings / safe_name(acc.get("handle") or b["handle"]),
                                           a["start"], a["end"], b["recordings"])
        if self.cur_recs:
            self.rec_lbl.setText("Recording: " + ", ".join(p.name for p, _t in self.cur_recs)
                                 + ". \"Clip\" cuts the moment out of it with ffmpeg.")
        else:
            self.rec_lbl.setText("No recording of this broadcast, so clips cannot be cut. Turn on auto-record in "
                                 "Settings → Live. Markers, chapters and chat exports still work.")
        hl = a["highlights"]
        self.hl.setRowCount(len(hl))
        for r, h in enumerate(hl):
            for c, v in enumerate((ins.clock(h["ts"] - a["start"]), h["label"], h["detail"])):
                self.hl.setItem(r, c, QTableWidgetItem(v))
            cb = button("Clip", "film", "ghost", "Export this moment as a video clip")
            cb.setEnabled(self._rec_for(h) is not None)
            cb.clicked.connect(lambda _=False, hh=h: self._clip(hh))
            self.hl.setCellWidget(r, 3, cb)
        from .. import drill as dr
        dr.rows_are_moments(self.hl, hl)
        row_h = self.hl.rowHeight(0) if hl else 30  # the real row height, so no empty band is left under the table
        self.hl.setFixedHeight(self.hl.horizontalHeader().sizeHint().height() + max(1, min(len(hl), 14)) * row_h + 6)
        self.hl.setVisible(bool(hl))
        self.hl_empty.setVisible(not hl)
        fill(self.gifters, [[person(r), f"{r['diamonds']:,}", r["gifts"]] for r in a["top_gifters"]],
             people=a["top_gifters"], page=self, max_rows=10)
        fill(self.chatters, [[person(r), r["comments"]] for r in a["top_chatters"]],
             people=a["top_chatters"], page=self, max_rows=10)

    def _draw_chart(self):
        a = self.cur_a
        if not a:
            return
        key = self.metric_key.value()
        pts = [(s["t"], s[key]) for s in a["series"] if s[key] is not None]
        self.chart.empty_text = ("Viewer counts are saved from this version on; older broadcasts have none"
                                 if key == "viewers" else "Nothing recorded")
        self.chart.set_points(pts if len(pts) > 1 else [], dict(METRICS)[key])

    def _fill_supporters(self):
        rate, sym = self._rate()
        q = self.sup_search.text().strip().lower()
        rows = [r for r in self.sup_rows if not q or q in r["handle"].lower() or q in r["nickname"].lower()]
        self.sup_shown = rows
        fill(self.sup, [[person(r), f"{r['diamonds']:,}", ins.money(r["diamonds"], rate, sym) if r["diamonds"] else "",
                         r["gifts"] or "", r["comments"] or "", r["lives"],
                         time.strftime("%d %b %Y", time.localtime(r["last"]))] for r in rows], fit=False,
             people=rows, page=self)
        self.sup_head.sub.setText(f"{len(self.sup_rows):,} people across {len(self.blist)} broadcast"
                                  f"{'s' if len(self.blist) != 1 else ''}")

    def _fill_times(self):
        if not self.times:
            return
        self.heat.set(self.times["grid"], self.heat_metric.currentData())
        best = self.times["best"]
        mins = sum(c["minutes"] for row in self.times["grid"] for c in row)
        self.best_lbl.setText(f"Strongest hour so far: {DAYS[best[0]]} {best[1]:02d}:00" if best
                              else "Not enough live time yet to name a best hour")
        self.heat_note.setText(f"Based on {mins / 60:.1f} hours across {len(self.blist)} broadcast"
                               f"{'s' if len(self.blist) != 1 else ''}. An hour needs at least 10 minutes of live time "
                               "to count. Empty squares mean no live was recorded then, not that the hour is bad.")

    # -- clips ---------------------------------------------------------------------
    def _rec_for(self, h: dict) -> tuple[Path, float] | None:
        ok = [r for r in self.cur_recs if r[1] <= h["ts"] + max(1, h["dur"])]
        return ok[-1] if ok else None

    def _hl_menu(self, pos):
        r = self.hl.src(self.hl.rowAt(pos.y()))
        if r < 0 or not self.cur_a:
            return
        h = self.cur_a["highlights"][r]
        m = QMenu(self.hl)
        can = self._rec_for(h) is not None
        m.addAction("Export clip", lambda: self._clip(h)).setEnabled(can)
        m.addAction("Export clip, frame-accurate", lambda: self._clip(h, "exact")).setEnabled(can)
        m.addAction("Export audio only", lambda: self._clip(h, "audio")).setEnabled(can)
        m.exec(self.hl.viewport().mapToGlobal(pos))

    def _clip(self, h: dict, mode: str = ""):
        rec = self._rec_for(h)
        if not rec or not self.cur:
            self.win.toast("No recording covers this moment", "warning")
            return
        mode = mode or str(self.settings.get("insights.clip_mode"))
        off, length = ins.clip_window(h["ts"], h["dur"], rec[1], float(self.settings.get("insights.clip_before")),
                                      float(self.settings.get("insights.clip_after")))
        folder = self.engine.dp.clips / safe_name(self.cur["handle"])
        folder.mkdir(parents=True, exist_ok=True)
        ext = ".m4a" if mode == "audio" else ".mp4"
        out = folder / (f"{safe_name(self.cur['handle'])}_{time.strftime('%Y-%m-%d', time.localtime(h['ts']))}_"
                        f"{ins.clock(h['ts'] - rec[1]).replace(':', '-')}_{h['kind']}{ext}")
        args = ins.clip_args(paths.find_ffmpeg(self.settings.get("live.ffmpeg_path")), rec[0], off, length, out, mode)
        self.win.toast("Cutting clip…")

        async def go():
            code, _o, err = await run_proc(args, timeout=1800)
            return code, err

        def done(fut):
            try:
                code, err = fut.result()
                ok = code == 0 and out.exists() and out.stat().st_size > 0
                res = (str(out) if ok else "", "" if ok else (err.strip()[-200:] or "ffmpeg failed"))
            except Exception as e:  # the worker thread must never raise into Qt
                res = ("", str(e))
            try:
                self.job_done.emit(*res)
            except RuntimeError:
                pass  # the page was rebuilt while the clip was being cut
        self.engine.submit(go()).add_done_callback(done)

    # -- host tools -----------------------------------------------------------------
    def drill_scope(self) -> dict | None:
        """One live on the Broadcasts tab; every saved live of the account on the other tabs."""
        from ..drill import jump_any, one_live
        aid = self.acc.currentData()
        if self.tab.value() == "broadcasts" and self.cur and self.cur_ev:
            return one_live(self.cur, self.cur_ev, jump_any(self.win, aid))
        from ..drill import lives_of
        return lives_of(self.win, aid) if aid else None

    def _scope(self) -> tuple[float, float]:
        """(start, end) of the period picked on the bar."""
        from ... import views
        return views.period_range(self.period.currentData() or "all", time.time())

    def _period_picked(self, i: int) -> None:
        """'Custom dates…' was chosen: ask for the two dates, then show them as the period."""
        from PySide6.QtCore import QDate
        from PySide6.QtWidgets import QDateEdit, QDialog, QDialogButtonBox, QFormLayout
        if not str(self.period.itemData(i) or "").startswith("custom"):
            return
        s0, e0 = self._scope()
        today = QDate.currentDate()
        d = QDialog(self)
        d.setWindowTitle("Custom dates")
        f = QFormLayout(d)
        a, b = QDateEdit(), QDateEdit()
        for w_, ts, fallback in ((a, s0, today.addDays(-30)), (b, e0 - 1 if s0 else 0, today)):
            w_.setCalendarPopup(True)
            w_.setDisplayFormat("d MMM yyyy")
            w_.setMaximumDate(today)
            w_.setDate(QDate(*time.localtime(ts)[:3]) if s0 else fallback)
        f.addRow("From", a)
        f.addRow("To (included)", b)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        f.addRow(bb)
        if d.exec() != QDialog.Accepted:
            if self.period.itemData(i) == "custom":  # never set: go back to all time
                self.period.setCurrentIndex(0)
            return
        lo, hi = sorted((a.date(), b.date()))
        start = time.mktime((lo.year(), lo.month(), lo.day(), 0, 0, 0, 0, 0, -1))
        end = time.mktime((hi.year(), hi.month(), hi.day() + 1, 0, 0, 0, 0, 0, -1))
        self.period.setItemData(i, f"custom:{start:.0f}:{end:.0f}")
        self.period.setItemText(i, f"{lo.toString('d MMM yyyy')} – {hi.toString('d MMM yyyy')}")
        self.refresh(force=True)

    def _hb_all(self, aid: int) -> list[dict]:
        from ... import hostdata
        return hostdata.broadcasts(self.db, aid, hostdata.ALL_LIVES)

    def _hb_in(self, aid: int, start: float, end: float, touching: bool = False) -> list[dict]:
        """views.within (or, touching, views.overlapping) of the account's lives for a range, reading only the
        lives in that range: the chat of every other live stays on disk."""
        from ... import hostdata, views
        keep = views.touching(start, end) if touching else views.in_range((start, end))
        return hostdata.broadcasts(self.db, aid, hostdata.ALL_LIVES, keep=keep)

    def _hb(self, aid: int) -> list[dict]:
        """The account's saved lives in the period picked on the bar, oldest first, with their events."""
        return self._hb_in(aid, *self._scope())

    def _hb_prev(self, aid: int) -> list[dict] | None:
        """The lives of the period before, when the bar asks for a comparison and there is one."""
        from ... import views
        if not self.compare.currentData():
            return None
        pr = views.previous_range(self.period.currentData() or "all", time.time())
        return self._hb_in(aid, *pr) if pr else None

    def _show_view(self, tab: str, aid: int | None, sig: tuple) -> None:
        """Build one of views.py's views for the account and period on the bar, and draw it."""
        from PySide6.QtWidgets import QApplication
        from ... import hostkit, views
        from ..drill import jump_any
        key = (tab, sig)
        v = self._view_cache.get(key)
        if v is None:
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                acc = self.db.account(aid) if aid else None
                rate, sym = self._rate()
                hb = self._hb(aid) if aid else []
                prev = self._hb_prev(aid) if aid else None
                from ... import hostintel as hi
                a_ = dict(acc) if acc else {}
                get = lambda k: self.engine.acc_get(a_, k)  # noqa: E731 - this account's value, else the app's
                cut_p, cut_a = float(get("money.platform_pct")), float(get("money.agency_pct"))
                if tab == "overview":
                    v = views.overview(hb, prev, rate, sym)
                    if get("money.take_home") and v.tiles:
                        d_ = views.headline(hb)["diamonds"]
                        th = hi.take_home(d_, rate, sym, cut_p, cut_a)
                        v.tiles.insert(3, views.Tile("Take-home", views.money(1, th["net"], sym),
                                                     f"after {cut_p:g}% and {cut_a:g}%", "trending-up", "success"))
                        v.answer.append(f"Take-home: {views.money(1, th['net'], sym)} of {views.money(1, th['gross'], sym)} "
                                        f"(platform {views.money(1, th['platform'], sym)}, agency {views.money(1, th['agency'], sym)}).")
                elif tab == "forecast":
                    if not self.settings.get("forecast.on"):
                        v = views.View("forecast", "What can I expect from the hours I plan?",
                                       ["The forecast is switched off (Settings → Goals & reports → Forecast)."])
                    else:
                        v = hi.forecast(self._hb_all(aid) if aid else [], float(get("forecast.hours")), rate, sym,
                                        int(self.settings.get("forecast.lookback")), cut_p if get("money.take_home") else 0.0,
                                        cut_a if get("money.take_home") else 0.0)
                elif tab == "postlive":
                    posts = [dict(r) for r in self.db.posts(aid, limit=2000)] if aid else []
                    v = hi.posts_to_lives(posts, self._hb_all(aid) if aid else [], float(self.settings.get("analytics.post_window_h")),
                                          int(self.settings.get("analytics.post_norm_lives")), int(self.settings.get("analytics.post_min_sample")))
                elif tab == "rival":
                    start, end = self._scope()
                    me = (acc or {}).get("handle", "")
                    others = {a["handle"]: a for a in self.db.accounts() if a["handle"] != me}
                    them = str(get("analytics.rival") or "").lstrip("@").strip().lower()
                    picked = "set in Settings → Goals & reports"
                    if them not in others:  # none chosen: the watched host this one shares most viewers with
                        mine_ev = [e for b in hb for e in b["events"]]
                        best = hostkit.audience_overlap({me: mine_ev, **{h: [e for b in self._hb_in(a["id"], start, end)
                                                                             for e in b["events"]] for h, a in others.items()}}) if mine_ev else []
                        best = [r for r in best if me in (r["a"], r["b"])]
                        them = (best[0]["b"] if best[0]["a"] == me else best[0]["a"]) if best else next(iter(others), "")
                        picked = "chosen because you share the most viewers; set another in Settings → Goals & reports"
                    if not them:
                        v = views.View("rival", "How do I compare with a rival?", ["This needs a second watched host with saved lives."])
                    else:
                        accs = {a["handle"]: a for a in self.db.accounts()}
                        v = hi.rival(me, hb, them, self._hb_in(others[them]["id"], start, end),
                                     lambda h: self.engine.money(accs.get(h)), [x.lower() for x in _items(self.settings.get("analytics.host_measures"))] or None)
                        v.note = f"Rival: @{them} ({picked}). " + v.note
                elif tab == "goals":
                    now = time.time()
                    ms = views.month_start(now)
                    from ... import hostdata
                    gained = hostdata.followers_gained(self.db, aid, ms) if aid else None
                    a = dict(acc) if acc else {}
                    v = views.goals(self._hb_in(aid, ms, now) if aid else [],
                                    int(self.engine.acc_get(a, "goals.diamonds_month")), int(self.engine.acc_get(a, "goals.followers_month")),
                                    gained, now, rate, sym)
                elif tab == "shared":
                    start, end = self._scope()
                    by = {}
                    for a in self.db.accounts():
                        ev = [e for b in self._hb_in(a["id"], start, end) for e in b["events"]]
                        if ev:
                            by[a["handle"]] = ev
                    v = views.shared_audience(hostkit.audience_overlap(by), (acc or {}).get("handle", ""))
                elif tab == "giving":
                    start, end = self._scope()
                    pr = views.previous_range(self.period.currentData() or "all", time.time()) if self.compare.currentData() else None
                    accs = {a["handle"]: a for a in self.db.accounts()}
                    # gifting counts each gift in the period it was given, so it needs every live that touches the period
                    by = {h: self._hb_in(a["id"], start, end, True) for h, a in accs.items()}
                    before = {h: self._hb_in(a["id"], *pr) for h, a in accs.items()} if pr else None
                    v = views.gifting(by, "" if self.span.currentData() else (acc or {}).get("handle", ""), start, end,
                                      lambda h: self.engine.money(accs.get(h)), before, self.step.currentData() or "")
                elif tab == "hosts":
                    start, end = self._scope()
                    pr = views.previous_range(self.period.currentData() or "all", time.time()) if self.compare.currentData() else None
                    accs = {a["handle"]: a for a in self.db.accounts()}
                    by = {h: self._hb_in(a["id"], start, end) for h, a in accs.items()}
                    before = {h: self._hb_in(a["id"], *pr) for h, a in accs.items()} if pr else None
                    v = views.compare_hosts(by, lambda h: self.engine.money(accs.get(h)), before,
                                            [x.lower() for x in _items(self.settings.get("analytics.host_measures"))] or None)
                else:
                    fn = {"repeat": views.repeat, "battles": views.battle_economics,
                          "length": lambda b_: views.length_curve(b_, 10, int(self.settings.get("analytics.length_min_lives")),
                                                                  float(self.settings.get("analytics.length_tail_pct"))),
                          "timing": views.gift_timing, "lifecycle": views.lifecycle, "winback": views.win_back, "funnel": views.funnel,
                          "cohorts": views.cohorts, "followers_back": views.follower_quality}.get(tab)
                    v = views.chat_topics(hb, prev) if tab == "topics" else fn(hb)
            finally:
                QApplication.restoreOverrideCursor()
            if aid and v is not None and tab != "goals":   # a period that reaches further back than the lives loaded says so
                from ... import hostdata
                try:
                    cap = hostdata.cap_note(self.db, aid, self._scope()[0])
                except Exception:  # noqa: BLE001 - a missing note must never cost the view
                    cap = ""
                if cap and cap not in (v.note or ""):
                    v.note = f"{v.note or ''} {cap}".strip()
            if len(self._view_cache) > 40:
                self._view_cache.clear()
            self._view_cache[key] = v
        self.viewpanel.show_view(v, jump_any(self.win, aid) if aid else None)

    def _edit_rate(self) -> None:
        """What one diamond is worth and the currency symbol: for this account, or for every account."""
        from PySide6.QtWidgets import QCheckBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout, QLineEdit
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        rate, sym = self._rate()
        d = QDialog(self)
        d.setWindowTitle("Value of one diamond")
        f = QFormLayout(d)
        f.addRow(label("Every money figure is the diamonds multiplied by this. It is an estimate: TikTok's real payout "
                       "varies by region and programme.", "small", wrap=True))
        sp = QDoubleSpinBox()
        sp.setDecimals(4)
        sp.setRange(0.0, 100.0)
        sp.setSingleStep(0.0005)
        sp.setValue(rate)
        f.addRow("One diamond is worth", sp)
        cur = QLineEdit(sym)
        cur.setMaxLength(6)
        f.addRow("Currency symbol", cur)
        only = QCheckBox(f"Only for @{acc['handle']}" if acc else "Only for this account")
        only.setEnabled(bool(acc))
        only.setChecked(bool(acc) and "insights.diamond_value" in (acc.get("overrides") or {}))
        only.setToolTip("Off: the value applies to every account that has no value of its own")
        f.addRow(only)
        bb = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        f.addRow(bb)
        if d.exec() != QDialog.Accepted:
            return
        vals = {"insights.diamond_value": float(sp.value()), "insights.currency": cur.text().strip() or "$"}
        if acc:
            ov = dict(acc.get("overrides") or {})
            for k in vals:
                ov.pop(k, None)
            if only.isChecked():
                ov.update(vals)
            self.db.update_account(acc["id"], overrides=ov)
        if not (acc and only.isChecked()):
            self.settings.set_many(vals)
        self._view_cache.clear()
        self.refresh(force=True)

    def _edit_goal(self) -> None:
        """This account's monthly goals."""
        from PySide6.QtWidgets import QDialog, QDialogButtonBox, QFormLayout, QSpinBox
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        if not acc:
            self.win.toast("Pick an account first")
            return
        d = QDialog(self)
        d.setWindowTitle(f"Monthly goals for @{acc['handle']}")
        f = QFormLayout(d)
        f.addRow(label("Analytics → Overview → Goals shows your pace against these through the month. 0 means no goal.", "small", wrap=True))
        boxes = {}
        for key, text, step in (("goals.diamonds_month", "Diamonds in a month", 1000), ("goals.followers_month", "New followers in a month", 100)):
            sp = QSpinBox()
            sp.setRange(0, 100000000)
            sp.setSingleStep(step)
            sp.setGroupSeparatorShown(True)
            sp.setValue(int(self.engine.acc_get(dict(acc), key)))
            f.addRow(text, sp)
            boxes[key] = sp
        bb = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        f.addRow(bb)
        if d.exec() != QDialog.Accepted:
            return
        ov = dict(acc.get("overrides") or {})
        ov.update({k: int(sp.value()) for k, sp in boxes.items()})
        self.db.update_account(acc["id"], overrides=ov)
        self._view_cache.clear()
        self.tab.go("goals")

    # -- reports -----------------------------------------------------------------------------
    def _build_reports(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(10)
        c = Card()
        c.add(CardHeader("Reports", "download", "Something to send, keep or post, for the account and period on the bar above"))
        for title, text, btn, fn in (
                ("One-page report", "The period's numbers against the period before, who to win back, when gifts come, how many viewers "
                 "take part, what to repeat and what people talked about. Opens in your browser; print it there to save a PDF.",
                 "Make the report", lambda: self._report("html")),
                ("Report as PDF", "The same report as a PDF file, ready to attach.", "Save as PDF", lambda: self._report("pdf")),
                ("Year in review", "Share cards for the year: the numbers, the top gifters with their pictures, and the biggest live.",
                 "Make the cards", self._year_cards)):
            row = QHBoxLayout()
            row.setSpacing(12)
            tv = QVBoxLayout()
            tv.setSpacing(1)
            tv.addWidget(label(title, "h3"))
            tv.addWidget(label(text, "small", wrap=True))
            row.addLayout(tv, 1)
            b = button(btn, "download", "")
            b.clicked.connect(fn)
            row.addWidget(b, 0, Qt.AlignVCenter)
            c.add(row)
        v.addWidget(c)
        c2 = Card()
        c2.add(CardHeader("Made for you", "clock", "What the app makes without being asked"))
        c2.add(label("•  A monthly report for every host that went live, early in the next month (Settings → Goals & reports).\n"
                     "•  A weekly digest on the day and time you chose (Settings → Weekly digest).\n"
                     "•  A note after a live that was a record, far below your usual, or brought a top gifter back.\n"
                     "Each appears on the Activity page; the files are in the Exports folder.", "", wrap=True))
        v.addWidget(c2)
        v.addStretch(1)
        return w

    def _report(self, kind: str) -> None:
        from ... import hostjobs, views
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        if not acc:
            self.win.toast("Pick an account first")
            return
        start, end = self._scope()
        pr = views.previous_range(self.period.currentData() or "all", time.time()) if self.compare.currentData() else None
        name = self.period.currentText()
        f = hostjobs.build_monthly(self.engine, acc, start, end, pr[0] if pr else None, f"{name} to {time.strftime('%d %b %Y')}")
        if not f:
            self.win.toast("No lives were saved in this period, so there is nothing to report")
            return
        if kind == "pdf":
            from PySide6.QtGui import QPageSize, QPdfWriter, QTextDocument
            pdf = Path(f).with_suffix(".pdf")
            wr = QPdfWriter(str(pdf))
            wr.setPageSize(QPageSize(QPageSize.A4))
            doc = QTextDocument()
            doc.setHtml(Path(f).read_text(encoding="utf-8"))
            doc.print_(wr)
            self.win.toast(f"Saved {pdf.name} to Exports", "success")
            self.win.reveal(pdf)
        else:
            self.win.toast(f"Saved {Path(f).name} to Exports", "success")
            self.win.open_path(f)

    def _year_cards(self) -> None:
        from ... import cards, views
        from .. import cards as draw
        from .. import share
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        if not acc:
            self.win.toast("Pick an account first")
            return
        year = time.localtime().tm_year
        cs = views.year_cards(self._hb_all(aid), year)
        if not cs:
            self.win.toast(f"No lives were saved in {year}")
            return
        br = share.brand_for(self.win, acc)
        size = share.size_of(self.win)
        folder = share.folder_for(self.win, acc) / f"year_{year}"
        folder.mkdir(parents=True, exist_ok=True)
        dp = self.engine.dp
        caps = []
        for c in cs:
            for r in c.get("rows") or []:
                pth = dp.viewer_pic(r["id"]) if r.get("id") else None
                r["avatar_path"] = str(pth) if pth is not None and pth.exists() else ""
            draw.render(c, br, size).save(str(folder / f"{c['kind']}_{year}_{size}.png"), "PNG")
            caps.append(cards.caption(c, br))
        (folder / "captions.txt").write_text("\n\n\n".join(caps) + "\n", encoding="utf-8")
        self.win.toast(f"{len(cs)} year-in-review cards saved", "success")
        self.win.open_path(folder)

    def _fill_quiet(self, aid: int):
        while self.quiet_holder.count():
            it = self.quiet_holder.takeAt(0)
            if it.widget():
                it.widget().hide()
                it.widget().deleteLater()
        card, _n = self.hosttools.quiet_card(self, self._hb(aid))
        self.quiet_holder.addWidget(card)

    def _blist_menu(self, pos) -> None:
        r = self.list.row(self.list.itemAt(pos)) if self.list.itemAt(pos) else -1
        if 0 <= r < len(self.blist):
            from ..dive import broadcast_menu
            broadcast_menu(self.win, self.list, self.blist[r], self.list.viewport().mapToGlobal(pos))

    def open_gifter(self, user: dict):
        """Gifter profile for someone in a table here: over all of this account's lives."""
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        from ..gifter import open_gifter
        open_gifter(self.win, acc, user)

    def _replay(self):
        if self.cur:
            from ..replay import open_replay
            open_replay(self.win, self.cur)

    def _open_shown_supporter(self, row: int):
        if 0 <= row < len(self.sup_shown):
            self.open_supporter(self.sup_shown[row])

    def open_supporter(self, user: dict):
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        if acc:
            self.hosttools.SupporterDialog(self, acc, user, self._hb(aid)).exec()

    def write_export(self, name: str, text: str, bom: bool = False):
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        folder = self.engine.dp.exports / safe_name((acc or {}).get("handle") or "account")
        folder.mkdir(parents=True, exist_ok=True)
        p = folder / name
        p.write_text(text, encoding="utf-8-sig" if bom else "utf-8", newline="")
        self.win.toast(f"Saved {name} to Exports", "success")
        self.win.reveal(p)

    def _open_copilot(self):
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        self.win.open_copilot((acc or {}).get("handle"))

    def _digest_now(self):
        from ... import hostjobs
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        if not acc:
            self.win.toast("Pick an account first")
            return
        try:
            res = hostjobs.build_digest(self.engine, acc)
        except Exception as e:  # noqa: BLE001
            self.win.toast(f"Digest failed: {e}", "danger")
            return
        if res is None:
            self.win.toast("Nothing to report yet for this account")
            return
        folder = self.engine.dp.exports / safe_name(acc["handle"])
        folder.mkdir(parents=True, exist_ok=True)
        f = folder / f"{safe_name(acc['handle'])}_digest_{time.strftime('%Y-%m-%d')}.html"
        f.write_text(res[1], encoding="utf-8")
        self.win.toast(res[0].get("headline") or "Digest ready", "success")
        self.win.open_path(f)

    def _share(self, what: str, kind: str) -> None:
        """A share card, an animated card or the end-of-live pack for the broadcast on show."""
        from .. import share
        acc = self.db.account(self.acc.currentData()) if self.acc.currentData() else None
        cur, cur_a, cur_ev = self.cur, self.cur_a, self.cur_ev
        if not (cur and cur_a) and self.blist:  # no broadcast picked on this visit: use the newest in the period
            cur = self.blist[0]
            cur_a, cur_ev = self._load(cur)
        if not (cur and cur_a and acc):
            self.win.toast("Pick a broadcast first")
            return
        data = share.LiveData(self.win, acc, cur, cur_a, cur_ev)
        if what == "card":
            share.make_card(self.win, data, kind)
        elif what == "video":
            share.make_video(self.win, data, kind)
        else:
            share.make_pack(self.win, data)

    def _reel(self):
        b = self.cur
        if not b:
            return
        from ... import hostjobs
        self.reel_btn.setEnabled(False)
        self.reel_btn.setText(" Making reel…")
        self.win.toast("Making the highlight reel - this can take a minute")

        def done(fut):
            try:
                path, msg = fut.result()
            except Exception as e:  # the worker thread must never raise into Qt
                path, msg = "", str(e)
            try:
                self.reel_done.emit(path, msg)
            except RuntimeError:
                pass  # the page was rebuilt while the reel was being made
        self.engine.submit(hostjobs.make_reel(self.engine, b)).add_done_callback(done)

    def _reel_done(self, path: str, msg: str):
        try:
            self.reel_btn.setEnabled(True)
            self.reel_btn.setText(" Highlight reel")
        except RuntimeError:
            return
        if path:
            self.win.toast(msg, "success")
            self.win.reveal(path)
        else:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self, "Highlight reel", msg)

    def _job_done(self, path: str, err: str):
        if path:
            self.win.toast("Clip saved: " + Path(path).name, "success")
            self.win.reveal(path)
        else:
            self.win.toast("Clip failed: " + err, "danger")

    # -- exports -------------------------------------------------------------------
    def _export(self, what: str):
        b, a = self.cur, self.cur_a
        if what == "supporters":
            b = b or (self.blist[0] if self.blist else None)
        if not b or (what != "supporters" and not a):
            return
        folder = self.engine.dp.exports / safe_name(b["handle"])
        folder.mkdir(parents=True, exist_ok=True)
        rate, sym = self._rate()
        written: list[Path] = []

        def write(name: str, text: str, bom: bool = False):
            p = folder / name
            p.write_text(text, encoding="utf-8-sig" if bom else "utf-8", newline="")
            written.append(p)

        if what == "supporters":
            write(f"{safe_name(b['handle'])}_supporters.csv", ins.supporters_csv(self.sup_rows), bom=True)
        else:
            base = f"{safe_name(b['handle'])}_{time.strftime('%Y-%m-%d_%H-%M', time.localtime(a['start']))}"
            hl = a["highlights"]
            # markers and subtitles line up with the recording when there is one, else with the first minute we saw
            origin = self.cur_recs[0][1] if self.cur_recs else a["start"]
            want = (lambda k: what in (k, "all"))
            if want("report"):
                write(base + "_report.html", ins.report_html(b, a, rate, sym))
            if want("chapters"):
                write(base + "_chapters.txt", ins.chapters_text(hl, origin))
            if want("markers"):
                write(base + "_markers.csv", ins.markers_csv(hl, origin), bom=True)
            if want("edl"):
                write(base + "_markers.edl", ins.markers_edl(hl, origin, base))
            if want("chat"):
                write(base + "_chat.csv", ins.chat_csv(self.cur_ev, origin), bom=True)
            if want("srt"):
                hold = float(self.settings.get("insights.subtitle_hold"))
                if self.cur_recs:
                    for p, t0 in self.cur_recs:  # same name as the video, so players pick it up
                        write(p.stem + ".srt", ins.chat_srt(self.cur_ev, t0, hold))
                else:
                    write(base + "_chat.srt", ins.chat_srt(self.cur_ev, origin, hold))
        if written:
            self.win.toast(f"Saved {len(written)} file{'s' if len(written) != 1 else ''} to Exports", "success")
            if what == "report":
                self.win.open_path(written[0])
            else:
                self.win.reveal(written[0])
