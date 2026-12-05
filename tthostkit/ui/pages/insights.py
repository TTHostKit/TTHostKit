"""Insights: broadcast reports, highlight moments with clip export, supporters and best times.
Everything is computed from saved chat logs by tthostkit.insights."""
from __future__ import annotations

import asyncio
import threading
import time
from pathlib import Path

from PySide6.QtCore import QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import (QAbstractItemView, QBoxLayout, QComboBox, QGridLayout, QHBoxLayout, QHeaderView, QListWidget,
                               QListWidgetItem, QMenu, QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout,
                               QWidget)

from ... import insights as ins
from ... import paths
from ...logic import human_count, human_duration
from ...logic import items as _items
from ...recorder import safe_name
from ...tiktok import run_proc
from .. import rtl, theme
from ..fitbar import FitRow, TabStrip
from ..widgets import FlowBox, reflow_row, Split, top_box, add_account, FitStack, Reflow, TileLayout, reflow_row, AutoList, AreaChart, Card, CardHeader, EmptyState, SearchBox, Segmented, StatCard, button, flatten, label
from .base import Page
from ... import i18n
from ...i18n import N_, ntr, tr

# The texts of these tables are marked for translation here and translated where they are drawn: tr(name).
METRICS = [("comments", N_("Comments")), ("diamonds", N_("Diamonds")), ("viewers", N_("Viewers"))]
HEAT = [("diamonds_per_hour", N_("Diamonds / hour")), ("comments_per_min", N_("Comments / min")), ("avg_viewers", N_("Viewers")),
        ("minutes", N_("Minutes live"))]
HEAT_VIEWER_HOUR = ("diamonds_per_viewer_hour", N_("Diamonds / viewer hour"))  # shown when its setting is on


def day_names() -> list[str]:
    """Mon to Sun, in the language in use."""
    return i18n.weekday_names(True)


def person(r: dict) -> str:
    nick = flatten(r.get("nickname") or "")[:28]
    h = r.get("handle") or ""
    return f"{nick}  @{h}" if nick and h else (nick or (f"@{h}" if h else tr("viewer")))   # i18n: a person with no name


_MARKS: dict[str, tuple[str, str]] = {}   # language -> (the characters that group digits, the decimal mark)


def _number_marks() -> tuple[str, str]:
    """How the language in use writes a number, read off i18n.fmt_num: (",", ".") in English, (".", ",") in
    German, (a space, ",") in French."""
    lang = i18n.language()
    if lang not in _MARKS:
        s = i18n.fmt_num(1234567.5, 1)
        _MARKS[lang] = ("".join(sorted({ch for ch in s[:-2] if not ch.isdigit()})), s[-2])
    return _MARKS[lang]


def sort_key(text) -> tuple:
    """Order cells the way a person reads them: numbers as numbers (1,234 · 12% · $3.50 · 4.2K),
    times as times (1:02:03), everything else as text. Empty cells always go last. Numbers are read the way
    the language in use writes them (1.234,5 in German); the short counts (4.2K) are the same in every language."""
    s = str(text if text is not None else "").strip()
    if not s or s in ("–", "-"):
        return (2, 0, "")
    group, dec = _number_marks()
    if (group, dec) == (",", ".") or s[-1:] in ("K", "M", "B"):
        t = s.replace(",", "")
    else:
        t = s
        for ch in group:
            t = t.replace(ch, "")
        t = t.replace(dec, ".")
    t = t.replace("%", "").replace("×", "").strip()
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
        hh.setToolTip(tr("Click a heading to sort. Drag the edge of a heading to size the column; double-click it to fit."))

    # -- rows: what is on show against the data it came from ---------------------------------
    def src(self, row: int) -> int:
        """The position in the original data of the row on show (they differ once sorted)."""
        if row < 0 or self._order is None or row >= len(self._order):
            return row
        return self._order[row]

    def on_double(self, fn) -> None:
        """Call fn(row in the data, column) on a double-click."""
        self.cellDoubleClicked.connect(lambda r, c: fn(self.src(r), c))
        look = getattr(self, "_row_look", None)
        if look is not None:   # the rows now end in an arrow: the last column is measured again with room for it
            look.forget()
            self._refit.start()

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
        least: dict[int, int] = {}   # what a column keeps however narrow the card: see _least()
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
                    head, cells_w = hh.sectionSizeHint(i), self.sizeHintForColumn(i)
                    want[i] = max(cells_w, head, 40)
                    it = self.horizontalHeaderItem(i)   # the heading's own words (the hint adds room for a sort arrow)
                    words = hh.fontMetrics().horizontalAdvance(it.text()) + 16 if it is not None else head
                    least[i] = min(want[i], self._least(i, max(cells_w, 0), min(head, words)))
            width = self.viewport().width()
            # the column that takes the rest keeps room for a name, or for less when what it holds is shorter
            keep = 0 if stretch is None else min(self.STRETCH_MIN, max(90, self.sizeHintForColumn(stretch), hh.sectionSizeHint(stretch)))
            # Narrower than every column at its least: the table scrolls sideways inside its card, so no
            # figure is cut, no label is one letter and no value hides under the buttons at the end of a row.
            # (the column that takes the rest gives way first, down to a few letters, before anything scrolls)
            scroll = width >= 50 and used + sum(least.values()) + min(keep, self.STRETCH_LEAST) > width
            if scroll:
                want = dict(least)
            elif width >= 50:  # too wide for the card: the columns with the most to spare give way, their text shortens with ...
                room = width - used - keep
                for _ in range(len(want) * 4):
                    over = sum(want.values()) - room
                    wide = [i for i in want if want[i] > least[i]]
                    if over <= 0 or not wide:
                        break
                    i = max(wide, key=lambda k: want[k] - least[k])
                    want[i] = max(least[i], want[i] - over)
            for i, w in want.items():
                hh.resizeSection(i, w)
            if stretch is not None:  # the name column takes whatever is left
                rest = (width - used - sum(want.values())) if width >= 50 else 0
                hh.resizeSection(stretch, max(keep if scroll else min(keep, self.STRETCH_LEAST), rest, 0) if width >= 50 else
                                 max(self.sizeHintForColumn(stretch), hh.sectionSizeHint(stretch), self.STRETCH_MIN))
            self._set_sideways(scroll)
        finally:
            self._fitting = False

    STRETCH_LEAST = 72
    HEAD_KEEP = 130   # a heading is kept whole up to this width; a longer one shortens with … and says itself in its tooltip
    TEXT_KEEP = 120   # a column of words keeps this much (or all it has, when that is less)
    FIGURE_KEEP = 170

    def _least(self, col: int, natural: int, head: int) -> int:   # natural: what the cells ask for, buttons included
        """The narrowest a column may be made: figures and labels whole (a figure cut to "7.0 …" misleads and a
        label cut to one letter says nothing), words for a few letters, the heading readable, and the last
        column all of that beside the buttons drawn at the end of each row."""
        look = getattr(self, "_row_look", None)
        zone, kind = 0, None
        try:
            if look is not None:
                kind = look.kinds().get(col)
                zone = look._zone_width() if look._last_col() == col else 0
        except RuntimeError:
            pass
        from ... import cells
        body = max(0, natural - zone)
        keep = min(body, self.FIGURE_KEEP if kind in (cells.NUMBER, cells.CHIP) else self.TEXT_KEEP)
        return max(keep, min(head, self.HEAD_KEEP), 40) + zone

    def sideways_extra(self) -> int:
        """Height the sideways scroll bar takes when the columns do not fit (0 when they do)."""
        return self.horizontalScrollBar().sizeHint().height() if getattr(self, "_sideways", False) else 0

    def _set_sideways(self, on: bool) -> None:
        if on == getattr(self, "_sideways", False):
            return
        self._sideways = on
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded if on else Qt.ScrollBarAlwaysOff)
        base = getattr(self, "_fit_h", None)
        if base is not None:   # a table as tall as its rows makes room for the bar, so it covers no row
            self.setFixedHeight(base + self.sideways_extra())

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
    row_h = max(row_h, t.fontMetrics().height() + 6)   # taller scripts (Gujarati, Devanagari, Thai) get the height they need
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
    # A heading longer than its column (a long language over a narrow column of figures) ends in "…" and
    # says itself in full when pointed at, instead of being cut at an edge.
    hh.setTextElideMode(Qt.ElideRight)
    for c, text in enumerate(headers):
        it = t.horizontalHeaderItem(c)
        if it is not None and text:
            it.setToolTip(text)
    from ..tablelook import row_look
    row_look(t)   # an arrow and three dots at the end of each row, labels as chips, figures set to the right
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
    b = button(tr("Show more"), rtl.icon_name("chevron-right"), "ghost", tr("Show the next 100 people"))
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
            b.setText(" " + tr("Show {n} more  ·  {left} not shown", n=min(PAGE, left), left=i18n.fmt_int(left)))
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
        base = t.horizontalHeader().sizeHint().height() + n * t.verticalHeader().defaultSectionSize() + 6
        if isinstance(t, FitTable):
            t._fit_h = base
            base += t.sideways_extra()
        t.setFixedHeight(base)


class Heatmap(QWidget):
    """Seven days by twenty-four hours; the stronger the colour, the better that hour has been."""

    def __init__(self):
        super().__init__()
        self.grid: list[list[dict]] = []
        self.metric_key = "diamonds_per_hour"
        self.setMinimumHeight(250)
        self.setMouseTracking(True)
        rtl.keep_ltr(self)   # the hours of a day run left to right in every language

    def set(self, grid: list[list[dict]], metric: str) -> None:
        self.grid, self.metric_key = grid, metric
        self.update()

    def _geom(self):
        f = QFont(self.font())
        f.setPixelSize(11)
        fm = QFontMetrics(f)   # 44 fits "Wed"; a language with longer day names gets the room they need
        left, top = max(44, max(fm.horizontalAdvance(n) for n in day_names()) + 14), 22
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
            when = f"{day_names()[d]} {h:02d}:00"
            if c["minutes"]:
                bits = [when, tr("{m} min live", m=f"{c['minutes']:.0f}"), tr("{n} comments", n=c['comments']),
                        tr("{n} diamonds", n=i18n.fmt_int(c['diamonds']))]
                if c["avg_viewers"]:
                    bits.append(tr("{n} avg viewers", n=c['avg_viewers']))
                self.setToolTip(" · ".join(bits))
            else:
                self.setToolTip(tr("{when} · no live recorded", when=when))   # i18n: {when} is a day and an hour: "Mon 18:00"

    def paintEvent(self, _e):
        t = theme.current()
        p = rtl.painter(self)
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
        days = day_names()
        for d in range(7):
            p.setPen(QColor(t.muted))
            p.drawText(QRectF(0, top + d * ch, left - 8, ch), Qt.AlignRight | Qt.AlignVCenter, days[d])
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
# The names are marked for translation here and translated where they are drawn (LensTabs): the keys, which are
# what ui_state and every comparison use, stay as they are.
LENSES = [
    ("overview", N_("Overview"), [("overview", N_("Overview")), ("goals", N_("Goals")), ("forecast", N_("Forecast"))]),
    # i18n: the lens of the person who goes live (the host)
    ("host", N_("Host"), [("broadcasts", N_("Broadcasts")), ("scorecard", N_("Scorecard")), ("repeat", N_("What to repeat")),
                          ("length", N_("Length")),  # i18n: how long a live lasts
                          ("times", N_("Best times")), ("battles", N_("Battles")), ("topics", N_("Chat topics"))]),
    ("postlens", N_("Posts"), [("postscore", N_("Scoreboard")), ("postgrowth", N_("Growth")), ("posttimes", N_("Best time to post")),
                               ("posts", N_("Post by post")), ("postlive", N_("Posts and lives"))]),
    ("gifterlens", N_("Gifters"), [("giving", N_("Over time")), ("gifters", N_("Gifters")), ("gifts", N_("Gifts")),
                                   ("timing", N_("Gift timing")), ("lifecycle", N_("Lifecycle")), ("winback", N_("Win back")),
                                   ("supporters", N_("Supporters")), ("thanks", N_("Thank-you list"))]),
    ("audience", N_("Audience"), [("funnel", N_("Funnel")), ("cohorts", N_("Loyalty")), ("followers", N_("Followers")),
                                  ("followers_back", N_("New followers")), ("guests", N_("Guests")),
                                  ("shared", N_("Shared audience")), ("studio", N_("From TikTok Studio"))]),
    ("reports", N_("Reports"), [("reports", N_("Reports")), ("hosts", N_("Hosts side by side")), ("rival", N_("Rival")),
                                ("income", N_("Income by month"))]),
    # i18n: the lens where you slice the lives any way you like (pick what to count, rows and columns)
    ("explore", N_("Explore"), [("explore", N_("Explore"))]),
]
NO_SUMMARY = {"explore"}   # lenses that open straight on their one view: a summary of a slice you build has nothing to say
VIEW_TABS = {"overview", "goals", "repeat", "length", "battles", "topics", "timing", "lifecycle", "winback", "funnel", "cohorts",
             "followers_back", "shared", "hosts", "forecast", "postlive", "rival", "giving", "postscore", "postgrowth", "posttimes"}
VIEWS_KEPT = 120  # views and summaries kept ready (a summary keeps each view of its lens, so 'See more' opens at once)
READ_AHEAD = 3  # this many lives not yet read from disk are read off the window's thread before the page is shown
# views made from nothing but the finished lives of the period on the bar: they are the same a minute later
STEADY_TABS = {"repeat", "length", "battles", "topics", "timing", "lifecycle", "winback", "funnel", "cohorts", "followers_back",
               "explore"}   # made from the saved lives alone: drawn again when they change, not as the minutes pass
NO_LIVE_NEEDED = {"posts", "followers", "reports", "hosts", "goals", "overview", "forecast", "postlive", "rival", "giving",
                  "postscore", "postgrowth", "posttimes"}
POST_TABS = {"postscore", "postgrowth", "posttimes"}  # made from saved posts and their view readings alone (postintel)
NUMBER_TABS = {"thanks", "income", "studio"}  # the thank-you list, income by month and the TikTok Studio import (income.build)
VIEW_TABS |= NUMBER_TABS
NO_LIVE_NEEDED |= {"income", "studio"}


SUMMARY = "sum:"  # the key of a lens's Summary tab: this, then the lens's key (the Summary is made from the lens's views)


def summary_key(lens: str) -> str:
    return SUMMARY + lens


def lens_of_summary(tab: str) -> str:
    """The lens a Summary tab belongs to, or "" when the tab is an ordinary view."""
    return tab[len(SUMMARY):] if tab.startswith(SUMMARY) else ""


class LensTabs(QWidget):
    """Two rows that stand in for one tab bar: the lens (whose question is this?) and the views
    under it. It answers value() and set() like a single tab bar, so the page need not know.

    Everything is made from LENSES. Each lens opens on its Summary, a tab this class adds in front of the
    lens's own views. The first row never wraps (see FitRow: what does not fit goes into "More"); the second
    never shortens a tab to an icon (see TabStrip: what does not fit goes into "More views")."""

    changed = Signal(str)

    def __init__(self, current: str = ""):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)
        self.top = FitRow(spacing=8)
        # a TabStrip, not a Segmented: its tabs keep their names at any width (a Segmented shortens them to icons)
        self.lens = TabStrip([(k, tr(n)) for k, n, _t in LENSES], LENSES[0][0], more_text=tr("More lenses"))
        self.lens.setToolTip(tr("Whose question is it? Each lens opens on its summary and has its own views underneath."))
        self.lens.setAccessibleName(tr("Lens"))
        self.lens.changed.connect(self._lens_changed)
        self.top.add(self.lens, keep=True)
        v.addWidget(self.top)
        self.rows: dict[str, TabStrip] = {}
        self.buttons: dict[str, object] = {}
        for k, n, tabs in LENSES:
            if k in NO_SUMMARY:
                seg = TabStrip([(t_, tr(n_)) for t_, n_ in tabs], tabs[0][0])
                seg.setAccessibleName(tr("Views of {lens}", lens=tr(n)))
                seg.changed.connect(lambda tab, lens=k: self._picked(lens, tab))
                seg.setVisible(False)
                self.rows[k] = seg
                self.buttons.update(seg.buttons)
                row = QHBoxLayout()
                row.setContentsMargins(0, 0, 0, 0)
                row.addWidget(seg)
                row.addStretch(1)
                v.addLayout(row)
                continue
            seg = TabStrip([(summary_key(k), tr("Summary"))] + [(t_, tr(n_)) for t_, n_ in tabs], summary_key(k),
                           icons_for={summary_key(k): "sparkles"})
            # i18n: {lens} is the name of a lens: Overview, Host, Posts, Gifters, Audience, Reports
            seg.setAccessibleName(tr("Views of {lens}", lens=tr(n)))
            seg.buttons[summary_key(k)].setToolTip(tr("The headline answers of {lens}, each with a link to its full view", lens=tr(n)))
            seg.changed.connect(lambda tab, lens=k: self._picked(lens, tab))
            seg.setVisible(False)
            self.rows[k] = seg
            self.buttons.update(seg.buttons)
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            row.addWidget(seg)
            row.addStretch(1)
            v.addLayout(row)
        self.set(current or summary_key(LENSES[0][0]))

    def _shows_row(self, k: str, lens: str) -> bool:
        """A lens's row of views is on show while it is the lens; a lens with one view and no summary needs none."""
        return k == lens and not (k in NO_SUMMARY and len(self.rows[k].buttons) <= 1)

    def _picked(self, lens: str, tab: str) -> None:
        """A view was chosen: make sure its lens is the one on show, then say so."""
        if self.lens.value() != lens:
            self.lens.set(lens)
            for k, seg in self.rows.items():
                seg.setVisible(self._shows_row(k, lens))
        self.changed.emit(tab)

    def _lens_changed(self, key: str) -> None:
        first = next(iter(self.rows[key].buttons)) if key in NO_SUMMARY else summary_key(key)
        self.rows[key].set(first)   # a lens opens on its summary (a lens without one, on its first view)
        for k, seg in self.rows.items():
            seg.setVisible(self._shows_row(k, key))
        self.changed.emit(self.value())

    def value(self) -> str:
        return self.rows[self.lens.value()].value()

    def lens_of(self, tab: str) -> str:
        if lens_of_summary(tab) in self.rows:
            return lens_of_summary(tab)
        return next((k for k, _n, tabs in LENSES if any(t == tab for t, _x in tabs)), LENSES[0][0])

    def tabs_of(self, lens: str) -> list[tuple[str, str]]:
        """The lens's own views (without its Summary), as LENSES lists them: (key, name in the language in use)."""
        return next(([(t, tr(n)) for t, n in tabs] for k, _n, tabs in LENSES if k == lens), [])

    def name_of(self, lens: str) -> str:
        """The lens's name in the language in use."""
        return next((tr(n) for k, n, _t in LENSES if k == lens), lens)

    def set(self, tab: str) -> None:
        """Show this view (and the lens it belongs to) without announcing a change."""
        k = self.lens_of(tab)
        self.lens.set(k)
        for kk, seg in self.rows.items():
            seg.setVisible(self._shows_row(kk, k))
        self.rows[k].set(tab)

    def go(self, tab: str) -> None:
        self.set(tab)
        self.changed.emit(self.value())


class InsightsPage(Page):
    job_done = Signal(str, str)  # (output path or "", error text)
    reel_done = Signal(str, str)  # (output path or "", message)
    read_done = Signal(object)    # (the lives that were read ahead: _read_first's key)
    sum_done = Signal(object, object)  # (which summary, the summary): worked out on a helper thread (_show_summary)

    def __init__(self, win):
        self.acc = QComboBox()
        self.acc.setMinimumWidth(200)
        # which account this page shows when the switch at the top says All accounts (the views need one)
        self.acc_note = label("", "small")
        self.tab = LensTabs()
        self.digest_btn = button(tr("Weekly digest"), "chart", "", tr("Make this week's one-page summary now and open it"))
        self.copilot_btn = button(tr("Co-pilot"), "eye", "", tr("Open the always-on-top helper for your own live: new chatters, "
                                  "returning supporters, unanswered questions and your goal"))
        super().__init__(win, tr("Analytics"), tr("How the lives are going, who gives, who comes back, and what to do next"),
                         [self.acc, self.acc_note, self.digest_btn, self.copilot_btn])
        self.digest_btn.clicked.connect(self._digest_now)
        self.copilot_btn.clicked.connect(self._open_copilot)
        # one bar every view obeys: when, and compared with what; and what a diamond is worth
        from ... import views as _views
        self.period = QComboBox()
        for k, n in _views.PERIODS:
            self.period.addItem(tr(n), k)
        self.period.setToolTip(tr("The period every view on this page covers"))
        self.period.currentIndexChanged.connect(lambda _i: self.refresh(force=True))
        self.period.activated.connect(self._period_picked)
        # Gifters > Over time only: whose gifting, and in what steps
        self.span = QComboBox()
        self.span.addItem(tr("This account"), False)
        self.span.addItem(tr("All accounts together"), True)
        self.span.setToolTip(tr("Show the gifting of the account picked at the top, or of every account added to the app, added up"))
        self.step = QComboBox()
        for k_, n_ in (("", tr("Steps: automatic")), ("day", tr("By day")), ("week", tr("By week")), ("month", tr("By month"))):
            self.step.addItem(n_, k_)
        self.step.setToolTip(tr("How the period is cut up. Automatic uses days for a few weeks, weeks for a few months, months beyond."))
        for c_ in (self.span, self.step):
            c_.currentIndexChanged.connect(lambda _i: self.refresh(force=True))
        self.compare = QComboBox()
        self.compare.addItem(tr("Compared with the period before"), True)
        self.compare.addItem(tr("No comparison"), False)
        self.compare.setToolTip(tr("Show each number's change against the period just before, of the same length"))
        self.compare.currentIndexChanged.connect(lambda _i: self.refresh(force=True))
        self.rate_btn = button("", "sparkles", "ghost", tr("What one diamond is worth, used for every money figure. Click to change it."))
        self.rate_btn.clicked.connect(self._edit_rate)
        self.goal_btn = button(tr("Goal"), "star", "ghost", tr("Set a monthly diamond or follower goal for this account"))
        self.goal_btn.clicked.connect(self._edit_goal)
        # One row that never wraps: when the window is too narrow for all of it, the controls with the lowest
        # priority wait in the row's "More" menu (the lens and the period always stay on the row).
        for w_, pri_, keep_, title_ in ((self.period, 9, True, tr("Period")), (self.span, 6, False, tr("Whose gifting")),
                                        (self.step, 5, False, tr("Steps")), (self.compare, 4, False, tr("Compare")),
                                        (self.rate_btn, 3, False, ""), (self.goal_btn, 2, False, "")):
            self.tab.top.add(w_, pri_, keep_, title_)
        for w_, name_ in ((self.acc, tr("Account")), (self.period, tr("Period")), (self.span, tr("Whose gifting")), (self.step, tr("Steps")),
                          (self.compare, tr("Compare")), (self.rate_btn, tr("Value of a diamond")), (self.goal_btn, tr("Goal"))):
            w_.setAccessibleName(name_)
        for c_ in (self.span, self.step):
            self.tab.top.want(c_, False)
        self.body.addWidget(self.tab)
        self._tl = threading.local()          # .bar: the bar's values, for a helper thread working out a summary
        self._summing: tuple | None = None    # the summary being worked out right now
        self.sum_done.connect(self._sum_done)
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
        self.pick_sets_focus(self.acc)   # an account picked here is the focus of every page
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
        from ..explore import ExplorePanel
        self.panels["explore"] = ExplorePanel()
        for w in self.panels.values():
            self.stack.addWidget(w)
        from ..viewpanel import ViewPanel
        self.viewpanel = ViewPanel(self)
        self.stack.addWidget(self.viewpanel)
        self.reports_panel = self._build_reports()
        self.stack.addWidget(self.reports_panel)
        self._view_cache: dict[tuple, object] = {}
        from ..lenssummary import SummaryPanel
        self.sumpanel = SummaryPanel()        # a lens's Summary: the first thing shown when a lens is picked
        self.stack.addWidget(self.sumpanel)
        self.empty = SummaryPanel()           # what a view says when it has nothing to show yet (_show_empty)
        self._empty_is: tuple | None = None
        self.stack.addWidget(self.empty)
        self.body.addWidget(self.stack.fitted(), 1)

    # -- building ----------------------------------------------------------------
    def _build_broadcasts(self) -> QWidget:
        from ..liveslist import LivesList
        w = QWidget()
        h = QVBoxLayout(w)   # the lives list, and under it the report of the live picked in it
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(10)
        self.lives = LivesList(self.win, filters=("search",), title=tr("Broadcasts"), rows_visible=5,
                               subtitle=tr("The lives of the account and period on the bar above"))
        self.lives.selected.connect(self._pick_live)
        self._pick_mark: tuple | None = None
        h.addWidget(self.lives)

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
        self.export_btn = button(tr("Export"), "download", "primary", tr("Report, markers, chapters and chat for editing"))
        m = QMenu(self.export_btn)
        for key, text in (("report", tr("Broadcast report (HTML)")), ("chapters", tr("Chapter list (.txt)")),
                          ("markers", tr("Highlight markers (.csv)")), ("edl", tr("DaVinci Resolve markers (.edl)")),
                          ("srt", tr("Chat as subtitles (.srt)")), ("chat", tr("Chat and gifts (.csv)"))):
            m.addAction(text, lambda k=key: self._export(k))
        m.addSeparator()
        m.addAction(tr("Export everything"), lambda: self._export("all"))
        m.addSeparator()  # for posting: pictures and short videos made from this live's numbers
        from .. import share
        sm = m.addMenu(tr("Share card"))
        for key, text in share.CARD_NAMES:
            sm.addAction(tr(text), lambda k=key: self._share("card", k))
        am = m.addMenu(tr("Animated card"))
        for key, text in share.VIDEO_NAMES:
            am.addAction(tr(text), lambda k=key: self._share("video", k))
        m.addAction(tr("End-of-live pack"), lambda: self._share("pack", ""))
        m.addAction(tr("Report to send to the host…"), lambda: share.open_report(self.win, None, self.cur))  # preview, Save HTML, Copy text
        self.export_btn.setMenu(m)
        self.reel_btn = button(tr("Highlight reel"), "film", "", tr("Cut this broadcast's best moments into one video. "
                               "Needs a recording of the broadcast."))
        self.reel_btn.clicked.connect(self._reel)
        self.replay_btn = button(tr("Replay"), "play", "", tr("Watch the recording with the chat and gifts moving in step. "
                                 "Without a recording it steps through the chat and gifts on their own."))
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
                ("duration", "clock", tr("Time live"), "accent"), ("viewers", "eye", tr("Peak viewers"), "info"),
                ("comments", "message", tr("Comments"), "accent"), ("diamonds", "gift", tr("Diamonds"), "warning"),
                ("money", "trending-up", tr("Estimated earnings"), "success"), ("follows", "user-plus", tr("New followers"), "live"))):
            c = StatCard(icon, title, tone)
            self.kpi[key] = c
            g.addWidget(c)
        right.addLayout(g)

        cc = Card()
        self.metric_key = Segmented([(k, tr(n)) for k, n in METRICS], "comments")
        self.metric_key.changed.connect(lambda _k: self._draw_chart())
        cc.add(CardHeader(tr("Minute by minute"), "activity", "", [self.metric_key]))
        self.chart = AreaChart()
        self.chart.floor = 0
        self.chart.setMinimumHeight(210)
        cc.add(self.chart)
        right.addWidget(cc)

        hc = Card()
        hc.add(CardHeader(tr("Highlights"), "sparkles", tr("Moments worth clipping, found from chat, gifts and viewers")))
        self.rec_lbl = label("", "small", wrap=True)
        hc.add(self.rec_lbl)
        self.hl = make_table([tr("Time"), tr("Moment"), tr("Detail"), ""], stretch=2, row_h=32)
        clip_w = max(96, self.hl.fontMetrics().horizontalAdvance(tr("Clip")) + 64)   # 96 fits the English word
        self.hl.fixed_cols = {3: clip_w}  # room for the Clip button
        self.hl.fit_columns()
        self.hl.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self.hl.setColumnWidth(3, clip_w)
        self.hl.setContextMenuPolicy(Qt.CustomContextMenu)
        self.hl.customContextMenuRequested.connect(self._hl_menu)
        hc.add(self.hl)
        self.hl_empty = label(tr("No stand-out moments in this broadcast. Use \"Mark\" in the live viewer to flag your own."),
                              "muted", wrap=True)
        hc.add(self.hl_empty)
        right.addWidget(hc)

        two_host, two = reflow_row(need=560, spacing=10)
        gc = Card()
        gc.add(CardHeader(tr("Top gifters"), "gift"))
        self.gifters = make_table([tr("Viewer"), tr("Diamonds"), tr("Gifts")])
        gc.add(self.gifters)
        two.addWidget(gc, 1, Qt.AlignTop)
        tc = Card()
        tc.add(CardHeader(tr("Most active in chat"), "message"))
        self.chatters = make_table([tr("Viewer"), tr("Comments")])
        tc.add(self.chatters)
        two.addWidget(tc, 1, Qt.AlignTop)
        right.addWidget(two_host)
        right.addStretch(1)
        h.addWidget(right_host, 1)
        return w

    def _build_supporters(self) -> QWidget:
        c = Card()
        self.sup_search = SearchBox(tr("Find a viewer"))
        # 220 fits the English words; a language with longer ones gets the room they need
        self.sup_search.setFixedWidth(max(220, self.sup_search.fontMetrics().horizontalAdvance(tr("Find a viewer")) + 48))
        self.sup_search.textChanged.connect(lambda _t: self._fill_supporters())
        ex = button(tr("Export CSV"), "download", "", tr("Save this table for a spreadsheet"))
        ex.clicked.connect(lambda: self._export("supporters"))
        self.sup_head = CardHeader(tr("Supporters"), "heart", tr("Everyone who gifted or chatted, across every broadcast"),
                                   [self.sup_search, ex])
        c.add(self.sup_head)
        self.sup = make_table([tr("Viewer"), tr("Diamonds"), tr("Est. value"), tr("Gifts"), tr("Comments"), tr("Lives"), tr("Last seen")], row_h=32)
        self.sup.setMinimumHeight(360)
        self.sup.setToolTip(tr("The arrow at the end of a row opens that viewer's full history and your private note"))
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
            self.heat_metric.addItem(tr(n_), k_)
        self.heat_metric.setToolTip(tr("What the colour of each hour shows"))
        self.heat_metric.currentIndexChanged.connect(lambda _i: self._fill_times())
        c.add(CardHeader(tr("Best times to go live"), "clock", tr("Built from your own broadcasts, in your local time"),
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
        self.viewpanel.show_view(views.View(tab, tr("Working…"), [
            ntr("Reading {n} saved live. This takes a moment the first time.",
                "Reading {n} saved lives. This takes a moment the first time.", n)]))
        return True

    def _read_done(self, key: object) -> None:
        if key == self._reading:
            self._reading = None
            self.refresh(force=True)

    def _rate(self) -> tuple[float, str]:
        aid = self._bar("acc")
        return self.engine.money(self.db.account(aid) if aid else None)

    def _bar(self, name: str):
        """What a control of the bar says: acc, period, compare, span or step. A helper thread working out a
        summary is given the values the bar had when it was started, so it never reads the window's controls."""
        snap = getattr(self._tl, "bar", None)
        if snap is not None:
            return snap[name]
        return getattr(self, name).currentData()

    def _sig_for(self, tab: str, aid, bl: list[dict], every: list[dict], rate: float, sym: str) -> tuple:
        """What is on show is rebuilt when this changes. A view made only from the period's finished lives does not
        change as the minutes pass, so the minute is left out for those (it used to make every view be worked out
        again each minute, on the window's thread). A live in progress, and every view that also reads the clock,
        other accounts, posts or the follower list, keep the minute. A lens's Summary is made of several views, on
        a helper thread: it is made again every five minutes while a live is on, and every hour otherwise."""
        if lens_of_summary(tab):
            live = any(b["open"] for b in bl)
            return (aid, tab, tuple((b["key"], b["open"], 0 if b["open"] else int(b["end"]), len(b["logs"])) for b in bl),
                    (len(every), int(time.time() // (300 if live else 3600))),
                    self.period.currentData(), self.compare.currentData(), rate, sym, self.span.currentData(), self.step.currentData(),
                    i18n.language())   # a view holds built text: one made in another language is not this one
        steady = tab in STEADY_TABS and not any(b["open"] for b in bl)
        also: tuple = ()
        if steady and tab == "length":
            also = (self.settings.get("analytics.length_min_lives"), self.settings.get("analytics.length_tail_pct"))
        elif steady and tab == "topics" and self.compare.currentData():  # compared with the lives of the period before
            from ... import views
            pr = views.previous_range(self.period.currentData() or "all", time.time())
            also = tuple((b["key"], b["open"]) for b in every if pr and pr[0] <= b["start"] < pr[1])
            steady = not any(o for _k, o in also)
        return (aid, tab, tuple((b["key"], int(b["end"]), b["open"], b["comments"], len(b["logs"])) for b in bl),
                (len(every), also) if steady else int(time.time() // 60),
                self.period.currentData(), self.compare.currentData(), rate, sym, self.span.currentData(), self.step.currentData(),
                i18n.language())   # a view holds built text: one made in another language is not this one

    def nav_state(self) -> dict:
        return dict(super().nav_state(), account=self.acc.currentData(), tab=self.tab.value())

    def restore_nav(self, state: dict) -> None:
        """The account and the view that were on show, as dive.goto_insights opens them."""
        self.refresh(force=True)
        i = self.acc.findData(state.get("account"))
        if i >= 0 and i != self.acc.currentIndex():
            self.acc.setCurrentIndex(i)
        tab = state.get("tab")
        if tab and tab != self.tab.value() and tab in self.tab.buttons:
            self.tab.go(tab)
        super().restore_nav(state)

    def refresh(self, force: bool = False):
        from ... import hostdata
        rows = self.db.sessions(5000)
        with_data = {r["account_id"] for r in rows}
        tab = self.tab.value()
        lens = lens_of_summary(tab)
        # Posts and Followers work from stored posts and the follower list, so they need no recorded live
        # (a lens's Summary: when any of the lens's views is one of those)
        no_live_needed = tab in NO_LIVE_NEEDED or any(t in NO_LIVE_NEEDED for t, _n in (self.tab.tabs_of(lens) if lens else ()))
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
        if self.focus_moved():
            self.follow_focus(self.acc)   # a new focus picks the account here (under All, the last one stays); a
            #                               link to another account (right-click → Insights, Back) is not undone
        aid = self.acc.currentData()
        self.acc.setVisible(False)   # one account picker in the app: the switch at the top; this box only follows it
        acc_now = self.db.account(aid) if aid else None
        all_on = getattr(self.win, "focus_id", None) is None and len(ids) > 1
        # i18n: shown on Analytics while the switch at the top says All accounts: which account the views are about
        self.acc_note.setText(tr("Showing @{handle} · pick an account at the top", handle=acc_now["handle"]) if all_on and acc_now else "")
        self.acc_note.setVisible(bool(self.acc_note.text()))
        every = ins.group_broadcasts([r for r in rows if r["account_id"] == aid]) if aid else []
        start, end = self._scope()
        bl = [b for b in every if start <= b["start"] < end]  # every view obeys the period
        for c_ in (self.span, self.step):
            self.tab.top.want(c_, tab == "giving")
        rate, sym = self._rate()
        text = " " + tr("{price} a diamond", price=f"{sym}{rate:g}")   # i18n: what one diamond is worth: "$0.005 a diamond"
        if self.rate_btn.text() != text:
            self.rate_btn.setText(text)
        sig = self._sig_for(tab, aid, bl, every, rate, sym)
        if sig == self._sig and not force:
            return
        self._sig = sig
        self.blist = bl
        if lens:
            self._show_summary(lens, aid, bl, every, rate, sym, sig)
            return
        if tab == "reports":
            self.stack.setCurrentWidget(self.reports_panel)
            return
        # nothing to show yet: say what will appear and how to get it, instead of a blank or half-empty view
        if not aid:
            self._show_empty(*self._no_account())
            return
        if tab in POST_TABS and not self.db.posts(aid, limit=1):
            from ..lenssummary import LENS_EMPTY
            self._show_empty(*LENS_EMPTY["postlens"])
            return
        if not bl and tab not in NO_LIVE_NEEDED:
            self._show_empty(*self._no_lives(aid, every))
            return
        if aid and tab not in POST_TABS and (tab, sig) not in self._view_cache and self._read_first(aid, tab, bl, every):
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
            self._show_empty(*self._no_lives(aid, every))
            return
        own = {"broadcasts": 0, "supporters": 1, "times": 2}
        if tab not in own:   # a view named in LENSES that this page does not know how to draw yet
            self._show_empty("chart", tr("This view is not ready yet"), tr("It is listed, but there is nothing to draw for it in this version."))
            return
        self.stack.setCurrentIndex(own[tab])
        if tab == "broadcasts":
            keep = self.cur["key"] if self.cur else None
            self.lives.set_lives(bl)
            if not (keep and self.lives.select(keep)) and self.lives.current() is None:
                self.lives.select(bl[0]["key"])
            self._pick_live(self.lives.current() or bl[0])
        elif tab == "supporters":
            self.sup_rows = hostdata.supporters([hostdata.loaded(b) for b in bl[:200]])
            self._fill_supporters()
            self._fill_quiet(aid)
        else:
            self.times = ins.best_times([hostdata.load_analysis(b) for b in bl[:200]])
            from ... import hostintel
            hostintel.add_per_viewer_hour(self.times["grid"])  # what an hour of one viewer's attention brought
            self._fill_times()

    # -- nothing to show yet ----------------------------------------------------------------------
    def _period_name(self) -> str:
        return self.period.currentText().strip()

    def _no_account(self) -> tuple:
        """(icon, title, text, button) for when no account can be shown."""
        if not self.db.accounts():
            b = button(tr("Open Accounts"), "users", "primary", tr("Go to the Accounts page to add an account"))
            b.setAccessibleName(tr("Open Accounts"))
            b.clicked.connect(lambda: self.win.go("accounts"))
            return ("users", tr("No account added yet"),
                    tr("Add the account you want to follow on the Accounts page. Its lives, posts and followers are then "
                    "saved on this computer, and Analytics fills in from them."), b)
        return ("radio", tr("No lives saved yet"),
                tr("A live is saved when an account you watch goes live while the app is running with \"Save chat logs\" on. "
                "Analytics fills in after the first one; the Posts lens works from saved posts and needs no live."), None)

    def _no_lives(self, aid, every: list[dict]) -> tuple:
        """(icon, title, text, button) for an account with no saved live in the period on the bar."""
        acc = self.db.account(aid) or {}
        handle = acc.get("handle") or ""
        if every:
            n = len(every)
            b = button(tr("Show all time"), "clock", "primary", tr("Set the period on the bar to All time"))
            b.setAccessibleName(tr("Show all time"))
            b.clicked.connect(lambda: self.period.setCurrentIndex(max(0, self.period.findData("all"))))
            return ("clock", tr("No lives in this period"),
                    ntr("@{handle} has {n} saved live, none in \"{period}\". Pick a longer period on the bar above.",
                        "@{handle} has {n} saved lives, none in \"{period}\". Pick a longer period on the bar above.",
                        n, handle=handle, period=self._period_name()), b)
        return ("radio", tr("No lives saved yet for @{handle}", handle=handle) if handle else tr("No lives saved yet"),
                tr("When this account goes live and the app connects, the live is saved with its chat, gifts and viewers, "
                "and this view fills in. Keep \"Save chat logs\" on; turn on auto-record in Settings → Live to keep the video too."),
                None)

    def _show_empty(self, icon: str, title: str, text: str, action=None) -> None:
        self.stack.setCurrentWidget(self.empty)
        if self._empty_is == (icon, title, text):
            return   # already saying this (its button stays the one the user may be about to press)
        self._empty_is = (icon, title, text)
        self.empty.show_empty(icon, title, text, action)

    # -- a lens's Summary -------------------------------------------------------------------------
    def _show_summary(self, lens: str, aid, bl: list[dict], every: list[dict], rate: float, sym: str, sig: tuple) -> None:
        """The Summary of a lens: the headline answers of its views, each with a link to the view. The views are
        worked out on a helper thread (and kept, so 'See more' opens at once); the page says so meanwhile."""
        from ..lenssummary import EMPTY_FALLBACK, LENS_EMPTY, summarise
        self.stack.setCurrentWidget(self.sumpanel)
        name, tabs = self.tab.name_of(lens), self.tab.tabs_of(lens)
        keys = [t for t, _n in tabs]
        if not aid:
            self.sumpanel.show_empty(*self._no_account())
            return
        from_posts = any(t in POST_TABS for t in keys)   # a lens made from saved posts needs no live
        if from_posts and not self.db.posts(aid, limit=1):
            self.sumpanel.show_empty(*LENS_EMPTY.get(lens, EMPTY_FALLBACK))
            return
        if not from_posts and not bl:
            self.sumpanel.show_empty(*(self._no_lives(aid, every) if every else LENS_EMPTY.get(lens, EMPTY_FALLBACK)))
            return
        key = (summary_key(lens), sig)
        s = self._view_cache.get(key)
        if s is not None:
            if self.sumpanel.shown is not s:
                self._draw_summary(s, aid)
            return
        if self.sumpanel.state != "summary" or self.sumpanel.shown_for != (aid, lens):   # else: the one on show stays until the new one is ready
            n = len(bl)
            # i18n: {name} is the name of a lens: Overview, Host, Posts, Gifters, Audience, Reports
            self.sumpanel.show_loading(tr("{name} summary", name=name), tr("Working out the headline answers from the saved posts.")
                                       if from_posts else
                                       ntr("Working out the headline answers from {n} saved live. This takes a moment the first time.",
                                           "Working out the headline answers from {n} saved lives. This takes a moment the first time.", n))
        if self._summing == key:
            return
        self._summing = key
        snap = {k: getattr(self, k).currentData() for k in ("acc", "period", "compare", "span", "step")}
        sigs = {t: self._sig_for(t, aid, bl, every, rate, sym) for t in keys if t in VIEW_TABS}

        def work():
            self._tl.bar = snap
            try:
                built: dict[str, object] = {}
                for t in keys:
                    if t not in sigs:
                        continue   # one of the page's own panels: the summary says what it holds
                    try:
                        built[t] = self._show_view(t, aid, sigs[t], draw=False)
                    except Exception as e:  # noqa: BLE001 - one view failing must not cost the summary
                        built[t] = e
                return summarise(lens, name, tabs, built)
            finally:
                self._tl.bar = None

        if not self.engine.loop.is_running():   # no helper to hand it to (tests, screenshots): worked out here
            self._sum_done(key, work())
            return

        async def go() -> None:
            try:
                s_ = await asyncio.get_running_loop().run_in_executor(None, work)
            except Exception as e:  # noqa: BLE001
                s_ = e
            try:
                self.sum_done.emit(key, s_)
            except RuntimeError:
                pass  # the page was rebuilt meanwhile

        self.engine.submit(go())

    def _sum_done(self, key: object, s: object) -> None:
        if key == self._summing:
            self._summing = None
        on_show = (self.tab.value(), self._sig) == key
        if isinstance(s, BaseException):
            if on_show:
                self.sumpanel.show_empty("alert", tr("The summary could not be worked out"),
                                         tr("{name}: {error}. The views underneath still open one by one.", name=type(s).__name__, error=s))
            return
        if len(self._view_cache) > VIEWS_KEPT:
            self._view_cache.clear()
        self._view_cache[key] = s
        if on_show:
            self._draw_summary(s, key[1][0])
        elif lens_of_summary(self.tab.value()):
            self._sig = None
            self.refresh()   # the bar changed while it was being worked out: start on what is asked for now

    def _draw_summary(self, s, aid) -> None:
        from ..lenssummary import EMPTY_FALLBACK, LENS_EMPTY
        acc = self.db.account(aid) or {}
        sub = " · ".join(x for x in ((flatten(acc.get("nickname") or "") + f" @{acc.get('handle') or ''}").strip(),
                                     self._period_name()) if x)
        self.sumpanel.show_summary(s, self.tab.go, sub, mark=(aid, s.lens), empty=LENS_EMPTY.get(s.lens, EMPTY_FALLBACK))

    def _pick(self, row: int):
        if 0 <= row < len(self.blist):
            self._pick_live(self.blist[row])

    def _pick_live(self, b: dict | None) -> None:
        """Show the report of this live (the one picked in the lives list)."""
        if not b or (b["key"], self._sig) == self._pick_mark:
            return
        self._pick_mark = (b["key"], self._sig)
        a, ev = self._load(b)
        self.cur, self.cur_a, self.cur_ev = b, a, ev
        rate, sym = self._rate()
        self.b_title.setText(i18n.strftime("%A %d %B %Y, %H:%M", a["start"]))
        bits = [flatten(b.get("nickname") or "") + f" @{b['handle']}"]
        if b.get("title"):
            bits.append(flatten(b["title"])[:80])
        if a["guests"]:
            named = ["@" + g["handle"] for g in a["guests"] if g["handle"]]
            rest = len(a["guests"]) - len(named[:8])
            n = len(a["guests"])
            names = ", ".join(i18n.isolate(x) for x in named[:8])
            if not named:
                bits.append(ntr("{n} guest on screen", "{n} guests on screen", n))
            elif rest:
                bits.append(ntr("{n} guest on screen: {names} and {rest} more", "{n} guests on screen: {names} and {rest} more",
                                n, names=names, rest=rest))
            else:
                bits.append(ntr("{n} guest on screen: {names}", "{n} guests on screen: {names}", n, names=names))
        self.b_sub.setText(" · ".join(x for x in bits if x.strip()))
        peak = a["peak_viewers"] or b["peak_viewers"]
        self.kpi["duration"].set(human_duration(a["duration"]))
        self.kpi["viewers"].set(human_count(peak) if peak else "–",
                                # i18n: average viewers, under the peak: "avg 1.2K"
                                tr("avg {n}", n=human_count(a['avg_viewers'])) if a["avg_viewers"] else "")
        self.kpi["comments"].set(i18n.fmt_int(a['comments']), tr("{n} people", n=a['chatters']))
        self.kpi["diamonds"].set(i18n.fmt_int(a['diamonds']), tr("{gifts} gifts · {gifters} gifters", gifts=a['gifts'], gifters=a['gifters']))
        self.kpi["money"].set(ins.money(a["diamonds"], rate, sym), tr("at {price} per diamond", price=f"{sym}{rate:g}"))
        self.kpi["follows"].set(i18n.fmt_int(a['follows']))
        self._draw_chart()
        acc = self.db.account(b["account_id"]) or {}
        self.cur_recs = ins.recordings_for(self.engine.dp.recordings / safe_name(acc.get("handle") or b["handle"]),
                                           a["start"], a["end"], b["recordings"])
        if self.cur_recs:
            self.rec_lbl.setText(tr("Recording: {names}. \"Clip\" cuts the moment out of it with ffmpeg.",
                                    names=", ".join(p.name for p, _t in self.cur_recs)))
        else:
            self.rec_lbl.setText(tr("No recording of this broadcast, so clips cannot be cut. Turn on auto-record in "
                                 "Settings → Live. Markers, chapters and chat exports still work."))
        hl = a["highlights"]
        self.hl.setRowCount(len(hl))
        for r, h in enumerate(hl):
            for c, v in enumerate((ins.clock(h["ts"] - a["start"]), ins.label_of(h), ins.detail_of(h))):
                self.hl.setItem(r, c, QTableWidgetItem(v))
            cb = button(tr("Clip"), "film", "ghost", tr("Export this moment as a video clip"))
            cb.setEnabled(self._rec_for(h) is not None)
            cb.clicked.connect(lambda _=False, hh=h: self._clip(hh))
            self.hl.setCellWidget(r, 3, cb)
        from .. import drill as dr
        dr.rows_are_moments(self.hl, hl)
        row_h = self.hl.rowHeight(0) if hl else 30  # the real row height, so no empty band is left under the table
        self.hl.setFixedHeight(self.hl.horizontalHeader().sizeHint().height() + max(1, min(len(hl), 14)) * row_h + 6)
        self.hl.setVisible(bool(hl))
        self.hl_empty.setVisible(not hl)
        fill(self.gifters, [[person(r), i18n.fmt_int(r['diamonds']), r["gifts"]] for r in a["top_gifters"]],
             people=a["top_gifters"], page=self, max_rows=10)
        fill(self.chatters, [[person(r), r["comments"]] for r in a["top_chatters"]],
             people=a["top_chatters"], page=self, max_rows=10)

    def _draw_chart(self):
        a = self.cur_a
        if not a:
            return
        key = self.metric_key.value()
        pts = [(s["t"], s[key]) for s in a["series"] if s[key] is not None]
        self.chart.empty_text = (tr("Viewer counts are saved from this version on; older broadcasts have none")
                                 if key == "viewers" else tr("Nothing recorded"))
        self.chart.set_points(pts if len(pts) > 1 else [], tr(dict(METRICS)[key]))

    def _fill_supporters(self):
        rate, sym = self._rate()
        q = self.sup_search.text().strip().lower()
        rows = [r for r in self.sup_rows if not q or q in r["handle"].lower() or q in r["nickname"].lower()]
        self.sup_shown = rows
        fill(self.sup, [[person(r), i18n.fmt_int(r['diamonds']), ins.money(r["diamonds"], rate, sym) if r["diamonds"] else "",
                         r["gifts"] or "", r["comments"] or "", r["lives"],
                         i18n.strftime("%d %b %Y", r["last"])] for r in rows], fit=False,
             people=rows, page=self)
        self.sup_head.sub.setText(ntr("{people} people across {n} broadcast", "{people} people across {n} broadcasts",
                                      len(self.blist), n=len(self.blist), people=i18n.fmt_int(len(self.sup_rows))))

    def _fill_times(self):
        if not self.times:
            return
        self.heat.set(self.times["grid"], self.heat_metric.currentData())
        best = self.times["best"]
        mins = sum(c["minutes"] for row in self.times["grid"] for c in row)
        # i18n: {when} is a day and an hour: "Mon 18:00"
        self.best_lbl.setText(tr("Strongest hour so far: {when}", when=f"{day_names()[best[0]]} {best[1]:02d}:00") if best
                              else tr("Not enough live time yet to name a best hour"))
        self.heat_note.setText(ntr(
            "Based on {hours} hours across {n} broadcast. An hour needs at least 10 minutes of live time "
            "to count. Empty squares mean no live was recorded then, not that the hour is bad.",
            "Based on {hours} hours across {n} broadcasts. An hour needs at least 10 minutes of live time "
            "to count. Empty squares mean no live was recorded then, not that the hour is bad.",
            len(self.blist), n=len(self.blist), hours=i18n.fmt_num(mins / 60, 1)))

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
        m.addAction(tr("Export clip"), lambda: self._clip(h)).setEnabled(can)
        m.addAction(tr("Export clip, frame-accurate"), lambda: self._clip(h, "exact")).setEnabled(can)
        m.addAction(tr("Export audio only"), lambda: self._clip(h, "audio")).setEnabled(can)
        m.exec(self.hl.viewport().mapToGlobal(pos))

    def _clip(self, h: dict, mode: str = ""):
        rec = self._rec_for(h)
        if not rec or not self.cur:
            self.win.toast(tr("No recording covers this moment"), "warning")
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
        self.win.toast(tr("Cutting clip…"))

        async def go():
            code, _o, err = await run_proc(args, timeout=1800)
            return code, err

        def done(fut):
            try:
                code, err = fut.result()
                ok = code == 0 and out.exists() and out.stat().st_size > 0
                res = (str(out) if ok else "", "" if ok else (err.strip()[-200:] or tr("ffmpeg failed")))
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
        return views.period_range(self._bar("period") or "all", time.time())

    def _period_picked(self, i: int) -> None:
        """'Custom dates…' was chosen: ask for the two dates, then show them as the period."""
        from PySide6.QtCore import QDate
        from PySide6.QtWidgets import QDateEdit, QDialog, QDialogButtonBox, QFormLayout
        if not str(self.period.itemData(i) or "").startswith("custom"):
            return
        s0, e0 = self._scope()
        today = QDate.currentDate()
        d = QDialog(self)
        d.setWindowTitle(tr("Custom dates"))
        f = QFormLayout(d)
        a, b = QDateEdit(), QDateEdit()
        for w_, ts, fallback in ((a, s0, today.addDays(-30)), (b, e0 - 1 if s0 else 0, today)):
            w_.setCalendarPopup(True)
            w_.setDisplayFormat("d MMM yyyy")
            w_.setMaximumDate(today)
            w_.setDate(QDate(*time.localtime(ts)[:3]) if s0 else fallback)
        f.addRow(tr("From"), a)
        f.addRow(tr("To (included)"), b)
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
        self.period.setItemText(i, f"{i18n.strftime('%-d %b %Y', start)} – {i18n.strftime('%-d %b %Y', end - 1)}")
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
        if not self._bar("compare"):
            return None
        pr = views.previous_range(self._bar("period") or "all", time.time())
        return self._hb_in(aid, *pr) if pr else None

    def _show_view(self, tab: str, aid: int | None, sig: tuple, draw: bool = True):
        """Build one of views.py's views for the account and period on the bar, and draw it. draw=False: only build
        and keep it (a lens's Summary does, on a helper thread: nothing of the window is touched then, and the
        bar is read through _bar)."""
        from PySide6.QtWidgets import QApplication
        from ... import hostkit, views
        from ..drill import jump_any
        key = (tab, sig)
        v = self._view_cache.get(key)
        if v is None:
            if draw:
                QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                acc = self.db.account(aid) if aid else None
                rate, sym = self._rate()
                hb = self._hb(aid) if aid and tab not in POST_TABS else []   # the post views read no live
                prev = self._hb_prev(aid) if aid and tab not in POST_TABS else None
                from ... import hostintel as hi
                a_ = dict(acc) if acc else {}
                get = lambda k: self.engine.acc_get(a_, k)  # noqa: E731 - this account's value, else the app's
                cut_p, cut_a = float(get("money.platform_pct")), float(get("money.agency_pct"))
                if tab == "overview":
                    v = views.overview(hb, prev, rate, sym)
                    if get("money.take_home") and v.tiles:
                        d_ = views.headline(hb)["diamonds"]
                        th = hi.take_home(d_, rate, sym, cut_p, cut_a)
                        v.tiles.insert(3, views.Tile(tr("Take-home"), views.money(1, th["net"], sym),
                                                     # i18n: what is left after the platform's cut and the agency's cut
                                                     tr("after {platform}% and {agency}%", platform=f"{cut_p:g}", agency=f"{cut_a:g}"), "trending-up", "success"))
                        v.answer.append(tr("Take-home: {net} of {gross} (platform {platform}, agency {agency}).",
                                           net=views.money(1, th['net'], sym), gross=views.money(1, th['gross'], sym),
                                           platform=views.money(1, th['platform'], sym), agency=views.money(1, th['agency'], sym)))
                elif tab == "forecast":
                    if not self.settings.get("forecast.on"):
                        v = views.View("forecast", tr("What can I expect from the hours I plan?"),
                                       [tr("The forecast is switched off (Settings → Goals & reports → Forecast).")])
                    else:
                        v = hi.forecast(self._hb_all(aid) if aid else [], float(get("forecast.hours")), rate, sym,
                                        int(self.settings.get("forecast.lookback")), cut_p if get("money.take_home") else 0.0,
                                        cut_a if get("money.take_home") else 0.0)
                elif tab == "postlive":
                    posts = [dict(r) for r in self.db.posts(aid, limit=2000)] if aid else []
                    v = hi.posts_to_lives(posts, self._hb_all(aid) if aid else [], float(self.settings.get("analytics.post_window_h")),
                                          int(self.settings.get("analytics.post_norm_lives")), int(self.settings.get("analytics.post_min_sample")))
                elif tab in NUMBER_TABS:
                    from ... import income
                    start, end = self._scope()
                    v = income.build(tab, self.db, self.engine.dp, self.settings, a_, time.time(), start, end)
                elif tab in POST_TABS:
                    from ... import postintel
                    start, end = self._scope()
                    v = postintel.build(tab, self.db.posts(aid, limit=5000) if aid else [], self.db.post_samples(aid) if aid else [],
                                        time.time(), start, end, get)
                elif tab == "rival":
                    start, end = self._scope()
                    me = (acc or {}).get("handle", "")
                    others = {a["handle"]: a for a in self.db.accounts() if a["handle"] != me}
                    them = str(get("analytics.rival") or "").lstrip("@").strip().lower()
                    chosen = False   # the rival was set by the user, not chosen here
                    if them not in others:  # none chosen: the watched host this one shares most viewers with
                        mine_ev = [e for b in hb for e in b["events"]]
                        best = hostkit.audience_overlap({me: mine_ev, **{h: [e for b in self._hb_in(a["id"], start, end)
                                                                             for e in b["events"]] for h, a in others.items()}}) if mine_ev else []
                        best = [r for r in best if me in (r["a"], r["b"])]
                        them = (best[0]["b"] if best[0]["a"] == me else best[0]["a"]) if best else next(iter(others), "")
                        chosen = True
                    if not them:
                        v = views.View("rival", tr("How do I compare with a rival?"), [tr("This needs a second watched host with saved lives.")])
                    else:
                        accs = {a["handle"]: a for a in self.db.accounts()}
                        v = hi.rival(me, hb, them, self._hb_in(others[them]["id"], start, end),
                                     lambda h: self.engine.money(accs.get(h)), [x.lower() for x in _items(self.settings.get("analytics.host_measures"))] or None)
                        v.note = (tr("Rival: @{them} (chosen because you share the most viewers; set another in Settings → Goals & reports).",
                                     them=them) if chosen else
                                  tr("Rival: @{them} (set in Settings → Goals & reports).", them=them)) + " " + v.note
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
                    pr = views.previous_range(self._bar("period") or "all", time.time()) if self._bar("compare") else None
                    accs = {a["handle"]: a for a in self.db.accounts()}
                    # gifting counts each gift in the period it was given, so it needs every live that touches the period
                    by = {h: self._hb_in(a["id"], start, end, True) for h, a in accs.items()}
                    before = {h: self._hb_in(a["id"], *pr) for h, a in accs.items()} if pr else None
                    v = views.gifting(by, "" if self._bar("span") else (acc or {}).get("handle", ""), start, end,
                                      lambda h: self.engine.money(accs.get(h)), before, self._bar("step") or "")
                elif tab == "hosts":
                    start, end = self._scope()
                    pr = views.previous_range(self._bar("period") or "all", time.time()) if self._bar("compare") else None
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
                if draw:
                    QApplication.restoreOverrideCursor()
            if aid and v is not None and tab != "goals" and tab not in POST_TABS and tab not in ("income", "studio"):   # a period that reaches further back than the lives loaded says so
                from ... import hostdata
                try:
                    cap = hostdata.cap_note(self.db, aid, self._scope()[0])
                except Exception:  # noqa: BLE001 - a missing note must never cost the view
                    cap = ""
                if cap and cap not in (v.note or ""):
                    v.note = f"{v.note or ''} {cap}".strip()
            if len(self._view_cache) > VIEWS_KEPT:
                self._view_cache.clear()
            self._view_cache[key] = v
        if draw:
            self.viewpanel.show_view(v, jump_any(self.win, aid) if aid else None)
        return v

    def _edit_rate(self) -> None:
        """What one diamond is worth and the currency symbol: for this account, or for every account."""
        from PySide6.QtWidgets import QCheckBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout, QLineEdit
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        rate, sym = self._rate()
        d = QDialog(self)
        d.setWindowTitle(tr("Value of one diamond"))
        f = QFormLayout(d)
        f.addRow(label(tr("Every money figure is the diamonds multiplied by this. It is an estimate: TikTok's real payout "
                       "varies by region and programme."), "small", wrap=True))
        sp = QDoubleSpinBox()
        sp.setDecimals(4)
        sp.setRange(0.0, 100.0)
        sp.setSingleStep(0.0005)
        sp.setValue(rate)
        f.addRow(tr("One diamond is worth"), sp)
        cur = QLineEdit(sym)
        cur.setMaxLength(6)
        f.addRow(tr("Currency symbol"), cur)
        only = QCheckBox(tr("Only for @{handle}", handle=acc['handle']) if acc else tr("Only for this account"))
        only.setEnabled(bool(acc))
        only.setChecked(bool(acc) and "insights.diamond_value" in (acc.get("overrides") or {}))
        only.setToolTip(tr("Off: the value applies to every account that has no value of its own"))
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
            self.win.toast(tr("Pick an account first"))
            return
        d = QDialog(self)
        d.setWindowTitle(tr("Monthly goals for @{handle}", handle=acc['handle']))
        f = QFormLayout(d)
        f.addRow(label(tr("Analytics → Overview → Goals shows your pace against these through the month. 0 means no goal."), "small", wrap=True))
        boxes = {}
        for key, text, step in (("goals.diamonds_month", tr("Diamonds in a month"), 1000), ("goals.followers_month", tr("New followers in a month"), 100)):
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
        c.add(CardHeader(tr("Reports"), "download", tr("Something to send, keep or post, for the account and period on the bar above")))
        for title, text, btn, fn in (
                (tr("One-page report"), tr("The period's numbers against the period before, who to win back, when gifts come, how many viewers "
                 "take part, what to repeat and what people talked about. Opens in your browser; print it there to save a PDF."),
                 tr("Make the report"), lambda: self._report("html")),
                (tr("Report as PDF"), tr("The same report as a PDF file, ready to attach."), tr("Save as PDF"), lambda: self._report("pdf")),
                (tr("Year in review"), tr("Share cards for the year: the numbers, the top gifters with their pictures, and the biggest live."),
                 tr("Make the cards"), self._year_cards)):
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
        c2.add(CardHeader(tr("Made for you"), "clock", tr("What the app makes without being asked")))
        c2.add(label(tr("•  A monthly report for every host that went live, early in the next month (Settings → Goals & reports).\n"
                     "•  A weekly digest on the day and time you chose (Settings → Weekly digest).\n"
                     "•  A note after a live that was a record, far below your usual, or brought a top gifter back.\n"
                     "Each appears on the Activity page; the files are in the Exports folder."), "", wrap=True))
        v.addWidget(c2)
        v.addStretch(1)
        return w

    def _report(self, kind: str) -> None:
        from ... import hostjobs, views
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        if not acc:
            self.win.toast(tr("Pick an account first"))
            return
        start, end = self._scope()
        pr = views.previous_range(self.period.currentData() or "all", time.time()) if self.compare.currentData() else None
        name = self.period.currentText()
        f = hostjobs.build_monthly(self.engine, acc, start, end, pr[0] if pr else None, tr("{period} to {date}", period=name, date=i18n.strftime('%d %b %Y')))   # i18n: the heading of a report: "This month to 05 Mar 2026"
        if not f:
            self.win.toast(tr("No lives were saved in this period, so there is nothing to report"))
            return
        if kind == "pdf":
            from PySide6.QtGui import QPageSize, QPdfWriter, QTextDocument
            pdf = Path(f).with_suffix(".pdf")
            wr = QPdfWriter(str(pdf))
            wr.setPageSize(QPageSize(QPageSize.A4))
            doc = QTextDocument()
            doc.setHtml(Path(f).read_text(encoding="utf-8"))
            doc.print_(wr)
            self.win.toast(tr("Saved {name} to Exports", name=pdf.name), "success")
            self.win.reveal(pdf)
        else:
            self.win.toast(tr("Saved {name} to Exports", name=Path(f).name), "success")
            self.win.open_path(f)

    def _year_cards(self) -> None:
        from ... import cards, views
        from .. import cards as draw
        from .. import share
        aid = self.acc.currentData()
        acc = self.db.account(aid) if aid else None
        if not acc:
            self.win.toast(tr("Pick an account first"))
            return
        year = time.localtime().tm_year
        cs = views.year_cards(self._hb_all(aid), year)
        if not cs:
            self.win.toast(tr("No lives were saved in {year}", year=year))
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
        self.win.toast(tr("{count} year-in-review cards saved", count=len(cs)), "success")
        self.win.open_path(folder)

    def _fill_quiet(self, aid: int):
        while self.quiet_holder.count():
            it = self.quiet_holder.takeAt(0)
            if it.widget():
                it.widget().hide()
                it.widget().deleteLater()
        card, _n = self.hosttools.quiet_card(self, self._hb(aid))
        self.quiet_holder.addWidget(card)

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
        self.win.toast(tr("Saved {name} to Exports", name=name), "success")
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
            self.win.toast(tr("Pick an account first"))
            return
        try:
            res = hostjobs.build_digest(self.engine, acc)
        except Exception as e:  # noqa: BLE001
            self.win.toast(tr("Digest failed: {error}", error=e), "danger")
            return
        if res is None:
            self.win.toast(tr("Nothing to report yet for this account"))
            return
        folder = self.engine.dp.exports / safe_name(acc["handle"])
        folder.mkdir(parents=True, exist_ok=True)
        f = folder / f"{safe_name(acc['handle'])}_digest_{time.strftime('%Y-%m-%d')}.html"
        f.write_text(res[1], encoding="utf-8")
        self.win.toast(res[0].get("headline") or tr("Digest ready"), "success")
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
            self.win.toast(tr("Pick a broadcast first"))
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
        self.reel_btn.setText(" " + tr("Making reel…"))
        self.win.toast(tr("Making the highlight reel - this can take a minute"))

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
            self.reel_btn.setText(" " + tr("Highlight reel"))
        except RuntimeError:
            return
        if path:
            self.win.toast(msg, "success")
            self.win.reveal(path)
        else:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self, tr("Highlight reel"), msg)

    def _job_done(self, path: str, err: str):
        if path:
            self.win.toast(tr("Clip saved: {name}", name=Path(path).name), "success")
            self.win.reveal(path)
        else:
            self.win.toast(tr("Clip failed: {error}", error=err), "danger")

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
            self.win.toast(ntr("Saved {n} file to Exports", "Saved {n} files to Exports", len(written)), "success")
            if what == "report":
                self.win.open_path(written[0])
            else:
                self.win.reveal(written[0])
