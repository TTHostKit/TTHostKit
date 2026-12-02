"""The parts the live viewer and Replay share, so both look and behave the same:
a fast table for rankings, the grid of numbers, and the names and order of the tabs."""
from __future__ import annotations

from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QHeaderView, QTableWidget, QTableWidgetItem, QVBoxLayout,
                               QWidget)

from . import rtl
from .people import ROLE, as_person, enable_people
from .widgets import StatCard, TileLayout, button, flatten, label
from ..i18n import tr, N_
from .. import i18n

# The same tabs, in the same order, in the live viewer and in Replay. Whoever draws a name calls tr() on it.
TABS = [("chat", N_("Chat"), "message"), ("gifts", N_("Gifts"), "gift"), ("gifters", N_("Top gifters"), "crown"),
        ("ranking", N_("Ranking"), "trending-up"), ("people", N_("People"), "users"), ("guests", N_("Guests"), "user-plus"),
        ("stats", N_("Stats"), "chart")]

# The same numbers, in the same order. `now` is the caption in a live, `then` in a replay.
TILES = [("viewers", "eye", N_("Watching now"), N_("Watching then"), "info"),
         ("peak", "trending-up", N_("Peak viewers"), N_("Peak so far"), "info"),
         ("total_viewers", "users", N_("Total viewers"), N_("Total viewers so far"), "info"),
         ("time", "clock", N_("Time live"), N_("Into the live"), "accent"),
         ("comments", "message", N_("Comments"), N_("Comments so far"), "accent"),
         ("gifts", "gift", N_("Gifts"), N_("Gifts so far"), "warning"),
         ("diamonds", "sparkles", N_("Diamonds"), N_("Diamonds so far"), "warning"),
         ("gifters", "crown", N_("Gifters"), N_("Gifters so far"), "warning"),
         ("follows", "user-plus", N_("New follows"), N_("Follows so far"), "live"),
         ("likes", "heart", N_("Likes"), N_("Likes so far"), "live")]


def person_text(u: dict) -> str:
    nick = flatten(u.get("nickname") or "")[:28]
    h = u.get("handle") or ""
    return f"{nick}  @{h}" if nick and h else (nick or (f"@{h}" if h else tr("viewer")))


class StatsGrid(QWidget):
    """The grid of numbers on the Stats tab."""

    def __init__(self, replay: bool = False):
        super().__init__()
        lay = TileLayout(self, min_width=140, spacing=10, max_cols=3)
        self.cards: dict[str, StatCard] = {}
        for key, icon, now, then, tone in TILES:
            c = StatCard(icon, tr(then if replay else now), tone)
            self.cards[key] = c
            lay.addWidget(c)

    def set(self, values: dict) -> None:
        """values: {key: text or (text, small note)}. Only what changed is redrawn."""
        for k, v in values.items():
            c = self.cards.get(k)
            if c is None:
                continue
            text, note = (v if isinstance(v, tuple) else (v, ""))
            if c.value.text() != str(text):
                c.value.setText(str(text))
            if c.trend.text() != note:
                c.trend.setText(note)


class QuickTable(QWidget):
    """A ranking that changes all the time (top gifters, TikTok's ranking) and may be thousands long.

    Built to be cheap: fixed column widths so nothing is measured, 100 rows at a time with
    'Show more', and on each update only the cells whose text changed are rewritten."""

    def __init__(self, win, headers: list[str], widths: dict[int, int], stretch: int = 1,
                 gifter: Callable[[dict], None] | None = None, tip: str = ""):
        super().__init__()
        self.rows: list[tuple[tuple, dict | None]] = []
        self.shown = 100
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)
        t = QTableWidget(0, len(headers))
        self.table = t
        t.setHorizontalHeaderLabels(headers)
        t.verticalHeader().hide()
        t.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        # 25 px a row, more when the words of the language in use are taller than that leaves room for (Thai, Devanagari)
        t.verticalHeader().setDefaultSectionSize(max(25, t.fontMetrics().boundingRect(" ".join(headers)).height() + 6))
        t.setShowGrid(False)
        t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectRows)
        t.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        t.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        t.setTextElideMode(Qt.ElideRight)
        hh = t.horizontalHeader()
        hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        for col in range(len(headers)):
            if col == stretch:
                hh.setSectionResizeMode(col, QHeaderView.Stretch)
            else:  # set widths, never measured (cheap), but the user can drag them
                hh.setSectionResizeMode(col, QHeaderView.Interactive)
                w = widths.get(col, 80)
                if i18n.language() != i18n.SOURCE:   # the widths were set for the English headings: a longer one gets its room
                    w = max(w, hh.fontMetrics().horizontalAdvance(headers[col]) + 26)
                hh.resizeSection(col, w)
        hh.setSectionsClickable(True)
        hh.setToolTip(tr("Click a heading to sort. Drag the edge of a heading to size the column."))
        hh.sectionClicked.connect(self._sort_by)
        self._sort: tuple[int, bool] | None = None  # (column, ascending); None = best first, as given
        self._stretch = stretch
        if tip:
            t.setToolTip(tip)
        enable_people(t, win, gifter=gifter, double_click=True)
        v.addWidget(t, 1)
        self.more = button(tr("Show 100 more"), rtl.icon_name("chevron-right"), "ghost", tr("Show the next 100"))
        self.more.clicked.connect(self._more)
        self.more.hide()
        from .export import export_button
        foot = QHBoxLayout()
        foot.setSpacing(8)
        foot.addWidget(self.more)
        foot.addStretch(1)
        foot.addWidget(export_button(win, t))
        v.addLayout(foot)
        self.headers = headers
        self.export_name = ""

    def export_rows(self) -> tuple[list[str], list[tuple]]:
        """The whole ranking, not only the rows on show."""
        return self.headers, [cells for cells, _p in self.rows]

    def _more(self) -> None:
        self.shown += 100
        self._draw()

    def set_rows(self, rows: list[tuple[tuple, dict | None]]) -> None:
        """rows: [(cells, person)], best first. person is who the row is about, for the right-click menu."""
        self.rows = rows
        self._draw()

    def _sort_by(self, col: int) -> None:
        first_asc = col == self._stretch  # names A to Z, numbers biggest first
        if self._sort is None or self._sort[0] != col:
            self._sort = (col, first_asc)
        elif self._sort[1] == first_asc:
            self._sort = (col, not first_asc)
        else:
            self._sort = None
        hh = self.table.horizontalHeader()
        hh.setSortIndicatorShown(self._sort is not None)
        if self._sort:
            hh.setSortIndicator(self._sort[0], Qt.AscendingOrder if self._sort[1] else Qt.DescendingOrder)
        self._draw()

    def _ordered(self) -> list[tuple[tuple, dict | None]]:
        if self._sort is None:
            return self.rows
        from .pages.insights import sort_key
        col, asc = self._sort
        return sorted(self.rows, key=lambda r: sort_key(r[0][col]) if col < len(r[0]) else (2, 0, ""), reverse=not asc)

    def _draw(self) -> None:
        t = self.table
        shown = self._ordered()[:self.shown]
        if t.rowCount() != len(shown):
            t.setRowCount(len(shown))
        right = Qt.AlignRight | Qt.AlignVCenter
        for i, (cells, person) in enumerate(shown):
            for c, text in enumerate(cells):
                text = str(text)
                it = t.item(i, c)
                if it is None:
                    it = QTableWidgetItem(text)
                    if c != self._stretch:
                        it.setTextAlignment(right)
                    t.setItem(i, c, it)
                elif it.text() != text:
                    it.setText(text)
            who = as_person(person)
            first = t.item(i, 0)
            if first is not None and first.data(ROLE) != who:
                for c in range(len(cells)):
                    t.item(i, c).setData(ROLE, who)
        left = len(self.rows) - len(shown)
        self.more.setVisible(left > 0)
        if left > 0:
            self.more.setText(" " + tr("Show {n} more  ·  {left} not shown", n=min(100, left), left=i18n.fmt_int(left)))


def gifter_rows(rows: list[dict]) -> list[tuple[tuple, dict]]:
    """rows: [{id, handle, nickname, diamonds, gifts}] best first -> table rows with rank and share."""
    total = sum(r["diamonds"] for r in rows) or 1
    return [((i, person_text(r), i18n.fmt_int(r["diamonds"]), r.get("gifts") or "", f"{r['diamonds'] / total:.0%}"), r)
            for i, r in enumerate(rows, 1)]


def rank_rows(rows: list[dict]) -> list[tuple[tuple, dict]]:
    """rows: [{id, handle, nickname, score}] best first -> table rows."""
    return [((i, person_text(r), i18n.fmt_int(int(r.get("score") or 0)) if r.get("score") else ""), r)
            for i, r in enumerate(rows, 1)]


def gifter_table(win, gifter: Callable[[dict], None] | None = None) -> QuickTable:
    q = QuickTable(win, ["#", tr("Gifter"), tr("Diamonds"), tr("Gifts"), tr("Share")], {0: 44, 2: 96, 3: 64, 4: 64}, 1, gifter,
                   tr("Who has given most. The arrow at the end of a row opens their profile; the three dots open their Gifter profile and more."))
    q.export_name = "top_gifters"
    return q


def rank_table(win, gifter: Callable[[dict], None] | None = None) -> QuickTable:
    q = QuickTable(win, ["#", tr("Viewer"), tr("TikTok points")], {0: 44, 2: 120}, 1, gifter,
                   tr("TikTok's own leaderboard for this room, in TikTok's points."))
    q.export_name = "tiktok_ranking"
    return q


RANK_NOTE = N_("TikTok's own leaderboard for this room. TikTok sends only its current top few; everyone it has ranked is "
               "kept here, best score first. It can count giving from before this app connected, so it differs from Top gifters.")


def note(text: str) -> QWidget:
    return label(text, "small", wrap=True)
