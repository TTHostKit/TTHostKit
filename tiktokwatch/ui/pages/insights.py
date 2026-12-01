"""Insights: broadcast reports, highlight moments with clip export, supporters and best times.
Everything is computed from saved chat logs by tiktokwatch.insights."""
from __future__ import annotations

import os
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
from ...recorder import safe_name
from ...tiktok import run_proc
from .. import theme
from ..widgets import FlowBox, reflow_row, Split, top_box, add_account, FitStack, Reflow, TileLayout, reflow_row, AutoList, AreaChart, Card, CardHeader, EmptyState, SearchBox, Segmented, StatCard, button, flatten, label
from .base import Page

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
METRICS = [("comments", "Comments"), ("diamonds", "Diamonds"), ("viewers", "Viewers")]
HEAT = [("diamonds_per_hour", "Diamonds / hour"), ("comments_per_min", "Comments / min"), ("avg_viewers", "Viewers"),
        ("minutes", "Minutes live")]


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
            if isinstance(v, (int, float)) or (isinstance(v, str) and v[:1].isdigit() and c > 0):
                it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            t.setItem(r, c, it)
        if people is not None and r < len(people) and t.item(r, person_col) is not None:
            from ..people import tag
            tag(t.item(r, person_col), people[r])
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


class InsightsPage(Page):
    job_done = Signal(str, str)  # (output path or "", error text)
    reel_done = Signal(str, str)  # (output path or "", message)

    def __init__(self, win):
        self.acc = QComboBox()
        self.acc.setMinimumWidth(200)
        self.tab = Segmented([("broadcasts", "Broadcasts"), ("scorecard", "Scorecard"), ("supporters", "Supporters"),
                              ("gifters", "Gifters"), ("gifts", "Gifts"),
                              ("followers", "Followers"), ("posts", "Posts"), ("guests", "Guests"),
                              ("times", "Best times")], "broadcasts")
        self.digest_btn = button("Weekly digest", "chart", "", "Make this week's one-page summary now and open it")
        self.copilot_btn = button("Co-pilot", "eye", "", "Open the always-on-top helper for your own live: new chatters, "
                                  "returning supporters, unanswered questions and your goal")
        super().__init__(win, "Insights", "Broadcast reports, clip tools, supporters and your best hours",
                         [self.acc, self.digest_btn, self.copilot_btn])
        self.digest_btn.clicked.connect(self._digest_now)
        self.copilot_btn.clicked.connect(self._open_copilot)
        tabrow = QHBoxLayout()
        tabrow.addWidget(self.tab)
        tabrow.addStretch(1)
        self.body.addLayout(tabrow)
        self._cache: dict[str, tuple] = {}
        self._sig = None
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
        self.empty = Card()
        self.empty.add(EmptyState("chart", "No broadcasts recorded yet",
                                  "A report appears here after TikTok Watch has been connected to a live with "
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
        self.heat_metric = Segmented(HEAT, "diamonds_per_hour")
        self.heat_metric.changed.connect(lambda _k: self._fill_times())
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
        sig = tuple((p, os.path.getmtime(p) if os.path.exists(p) else 0) for p in b["logs"]) + (b["end"], b["open"])
        hit = self._cache.get(b["key"])
        if hit and hit[0] == sig:
            return hit[1], hit[2]
        ev = ins.load_events(b["logs"])
        a = ins.analyse(ev, b["start"], time.time() if b["open"] else b["end"])
        self._cache[b["key"]] = (sig, a, ev)
        return a, ev

    def _rate(self) -> tuple[float, str]:
        return float(self.settings.get("insights.diamond_value")), str(self.settings.get("insights.currency") or "$")

    def refresh(self, force: bool = False):
        rows = self.db.sessions(5000)
        with_data = {r["account_id"] for r in rows}
        # Posts and Followers work from stored posts and the follower list, so they need no recorded live
        no_live_needed = self.tab.value() in ("posts", "followers")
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
        bl = ins.group_broadcasts([r for r in rows if r["account_id"] == aid]) if aid else []
        tab = self.tab.value()
        sig = (aid, tab, tuple((b["key"], int(b["end"]), b["open"], b["comments"]) for b in bl), int(time.time() // 60))
        if sig == self._sig and not force:
            return
        self._sig = sig
        self.blist = bl
        if tab in self.panels and (bl or no_live_needed) and aid:
            from ... import hostdata
            acc = self.db.account(aid) or {}
            self.stack.setCurrentWidget(self.panels[tab])
            self.panels[tab].load(self, acc, hostdata.broadcasts(self.db, aid))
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
                a = self._load(b)[0]  # cached; counts here match the report (chat replays removed)
                txt = (time.strftime("%a %d %b %Y · %H:%M", time.localtime(b["start"])) + ("   LIVE" if b["open"] else "")
                       + f"\n{dur} · {a['comments']:,} comments · {a['diamonds']:,} diamonds")
                it = QListWidgetItem(txt)
                it.setSizeHint(QSize(100, 52))
                self.list.addItem(it)
                if b["key"] == keep:
                    sel = i
            self.list.setCurrentRow(sel)
            self.list.blockSignals(False)
            self._pick(sel)
        elif tab == "supporters":
            self.sup_rows = ins.supporters([self._load(b)[1] for b in bl[:200]])
            self._fill_supporters()
            self._fill_quiet(aid)
        else:
            self.times = ins.best_times([self._load(b)[0] for b in bl[:200]])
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
        self.heat.set(self.times["grid"], self.heat_metric.value())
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
                self.job_done.emit(str(out) if ok else "", "" if ok else (err.strip()[-200:] or "ffmpeg failed"))
            except Exception as e:  # the worker thread must never raise into Qt
                self.job_done.emit("", str(e))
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

    def _hb(self, aid: int) -> list[dict]:
        from ... import hostdata
        return hostdata.broadcasts(self.db, aid)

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
        if not (self.cur and self.cur_a and acc):
            self.win.toast("Pick a broadcast first")
            return
        data = share.LiveData(self.win, acc, self.cur, self.cur_a, self.cur_ev)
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
            self.reel_done.emit(path, msg)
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
