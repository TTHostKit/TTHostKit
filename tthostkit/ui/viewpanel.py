"""One panel that draws any analytics view. Every view has the same shape (see views.py), so
they all look and work alike: the question, the answer in sentences, the headline numbers, one
chart, then the tables, each of which sorts, sizes, exports and drills down like any other."""
from __future__ import annotations

from typing import Callable

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QFontMetricsF, QLinearGradient, QPainter, QPainterPath
from PySide6.QtWidgets import QVBoxLayout, QWidget

from .. import cells, views
from . import rtl, theme
from .widgets import AreaChart, Card, CardHeader, StatCard, TileLayout, flatten, label
from ..i18n import tr
from .. import i18n


class Bars(QWidget):
    """A plain bar chart: a value per label. Values are written on the bars when there is room."""

    def __init__(self):
        super().__init__()
        self.points: list[tuple[str, float]] = []
        rtl.keep_ltr(self)   # bars in order of time or rank from the left, in every language
        self.setMinimumHeight(170)
        self.setMouseTracking(True)
        self._hover = -1

    def set_points(self, points: list[tuple]) -> None:
        self.points = [(str(a), float(b or 0)) for a, b in points]
        self.update()

    def _geom(self) -> tuple[float, float, float, float, float]:
        n = max(1, len(self.points))
        left, top, bottom = 8.0, 22.0, 24.0
        w = min(110.0, (self.width() - left * 2) / n)   # a few bars stay slim and sit in the middle
        left = (self.width() - w * n) / 2
        return left, top, bottom, w, max(1.0, self.height() - top - bottom)

    def mouseMoveEvent(self, e) -> None:
        left, _t, _b, w, _h = self._geom()
        i = int((e.position().x() - left) // w) if w else -1
        i = i if 0 <= i < len(self.points) else -1
        if i != self._hover:
            self._hover = i
            self.setToolTip(f"{self.points[i][0]}: {self.points[i][1]:,.6g}" if i >= 0 else "")
            self.update()

    def leaveEvent(self, _e) -> None:
        self._hover = -1
        self.update()

    def paintEvent(self, _e) -> None:
        t = theme.current()
        p = rtl.painter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if not self.points:
            p.setPen(QColor(t.muted))
            p.drawText(self.rect(), Qt.AlignCenter, tr("Nothing to chart"))
            return
        left, top, bottom, w, h = self._geom()
        mx = max(v for _l, v in self.points) or 1.0
        f = QFont(self.font())
        f.setPixelSize(max(9, int(10 * theme._scale)))
        p.setFont(f)
        fm = QFontMetricsF(f)
        gap = min(10.0, w * 0.22)
        show_values = w >= 34
        step = max(1, int(len(self.points) / max(1.0, self.width() / 46)))
        for i, (lab, v) in enumerate(self.points):
            bh = h * (v / mx) if mx else 0
            r = QRectF(left + i * w + gap / 2, top + h - bh, max(2.0, w - gap), max(1.5, bh))
            path = QPainterPath()
            path.addRoundedRect(r, min(5.0, r.width() / 2), min(5.0, r.width() / 2))
            g = QLinearGradient(0, r.top(), 0, r.bottom())
            a, b = QColor(t.accent), QColor(t.info)
            if i == self._hover:
                a = a.lighter(125)
            g.setColorAt(0, a)
            g.setColorAt(1, b)
            p.fillPath(path, QBrush(g))
            if show_values and v:
                txt = i18n.fmt_num(v, 0) if v >= 10 or float(v).is_integer() else i18n.fmt_num(v, 1)
                if fm.horizontalAdvance(txt) <= w + 6:
                    p.setPen(QColor(t.text2))
                    p.drawText(QRectF(left + i * w - 4, r.top() - 16, w + 8, 14), Qt.AlignCenter, txt)
            if i % step == 0:
                p.setPen(QColor(t.muted))
                p.drawText(QRectF(left + i * w - 20, top + h + 4, w + 40, bottom - 4), Qt.AlignHCenter | Qt.AlignTop,
                           fm.elidedText(lab, Qt.ElideRight, max(w * step, 40)))


class ViewPanel(QWidget):
    """Shows one View at a time. page: gives win, open_supporter and open_gifter for the tables' menus."""

    def __init__(self, page):
        super().__init__()
        self.page = page
        self.v = QVBoxLayout(self)
        self.v.setContentsMargins(0, 0, 0, 0)
        self.v.setSpacing(10)
        self._shown = None

    def clear(self) -> None:
        while self.v.count():
            it = self.v.takeAt(0)
            w = it.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
            elif it.layout() is not None:
                self._drop(it.layout())

    def _drop(self, lay) -> None:
        while lay.count():
            it = lay.takeAt(0)
            if it.widget() is not None:
                it.widget().setParent(None)
                it.widget().deleteLater()
            elif it.layout() is not None:
                self._drop(it.layout())

    def show_view(self, view: views.View, jump: Callable[[float], None] | None = None) -> None:
        from .export import export_button
        from .pages.insights import fill, make_table
        from .drill import person_col
        from .tablelook import row_look
        self.clear()
        self._shown = view
        head = Card()
        title = label(view.title, "h2")
        title.setWordWrap(True)
        head.add(title)
        if view.answer:
            ans = label("\n".join("•  " + a for a in view.answer), "", wrap=True, sel=True)
            ans.setTextFormat(Qt.PlainText)
            head.add(ans)
        if getattr(view, "actions", None):   # buttons a view brings: copy a text, save a table, open its import window
            from .studio import action_row
            head.add(action_row(self.page, view))
        self.v.addWidget(head)
        if view.tiles:
            host = QWidget()
            tiles = TileLayout(host, min_width=170, spacing=10, max_cols=4)  # eight numbers sit as two tidy rows
            for tl in view.tiles:
                c = StatCard(tl.icon, tl.label, tl.tone)
                c.set(tl.value, tl.note)
                c.set_status(getattr(tl, "status", "") or cells.status_tone(tl.note))   # "+12% on the period before" is good
                tiles.addWidget(c)
            self.v.addWidget(host)
        def draw(chart) -> None:
            cc = Card()
            cc.add(CardHeader(chart.label or tr("Chart"), "chart"))
            if chart.kind == "line":
                ch = AreaChart()
                ch.setMinimumHeight(170)
                ch.floor = 0
                ch.set_points(chart.points, chart.label)
            else:
                ch = Bars()
                ch.set_points(chart.points)
            cc.add(ch)
            self.v.addWidget(cc)
        if view.chart is not None and view.chart.points:
            draw(view.chart)
        from .pages.insights import rows_that_fit
        shown = [sec for sec in view.tables if sec.rows]
        for sec in view.tables:
            if not sec.rows:
                continue
            # the last table takes the room the window has left; earlier ones stay short so it is in sight
            last = sec is shown[-1]
            room = rows_that_fit(self.page, 300 + (0 if len(shown) > 1 else 0), least=10) if last else 10
            c = Card()
            col = person_col(sec)
            stretch = col if sec.people and any(sec.people) else max(
                range(len(sec.headers)), key=lambda i: max((len(str(r[i])) for r in sec.rows[:60] if i < len(r)), default=0))
            tb = make_table(sec.headers, stretch=stretch)
            tb.setProperty("exportName", f"{view.key} {sec.title}")
            tb.setAccessibleName(sec.title)
            playable = bool(jump and sec.when and any(sec.when))
            people = sec.people if sec.people and any(sec.people) else None
            bits = [tr("{count} rows", count=i18n.fmt_int(len(sec.rows)))]
            if playable:
                bits.append(tr("the arrow at the end of a row plays that moment"))
            if people:
                bits.append(tr("the three dots at the end of a row open that person's profile and more"))
            c.add(CardHeader(sec.title, "list", " · ".join(bits), [export_button(self.page.win, tb)]))
            c.add(tb)
            # what the columns are (people, categories, figures) and the buttons at the end of each row
            look = row_look(tb, kinds=dict(getattr(sec, "kinds", None) or {}))
            if playable:
                tb.on_double(lambda r, _c, sec=sec: jump(sec.when[r]) if r < len(sec.when) and sec.when[r] else None)
                look.row_ok = lambda r, sec=sec, tb=tb: tb.src(r) < len(sec.when) and bool(sec.when[tb.src(r)])
                look.primary_tip = tr("Play this moment in Replay (Enter, or double-click the row)")
            fill(tb, [[flatten(x) if isinstance(x, str) else x for x in r] for r in sec.rows], people=people, page=self.page,
                 person_col=col, max_rows=room)
            look.forget()
            self.v.addWidget(c)
        for chart in view.more:   # further charts (a curve per post) come after the tables, so the tables stay in sight
            if chart.points:
                draw(chart)
        if view.note:
            self.v.addWidget(label(view.note, "small", wrap=True))
        self.v.addStretch(1)
