"""Analytics → Explore: slice and dice the saved lives (the maths is tthostkit.explore, no Qt).

One screen, top to bottom: the saved views (and a few starters), the pickers (what to count, how to add it
up, rows, columns, how to show it), the filters, the result (a heat map for two dimensions, bars for one,
or the table), and the drill list: the gifts, comments or follows behind the cell you clicked, each with a
double-click that plays that moment in Replay. The slice on show is remembered between runs."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QInputDialog, QLineEdit, QMenu, QPushButton, QSpinBox, QWidget)

from .. import explore as ex
from .. import i18n
from ..i18n import ntr, tr
from . import rtl, theme
from .pages.hosttools import Panel
from .widgets import Card, CardHeader, FlowLayout, button, label, save_ui_state, ui_state

SAVED = "explore_views"     # ui_state: [{"name", "spec"}], the user's own views
LAST = "explore_last"       # ui_state: the slice on show when the app last closed
SHOW = [("auto", "Automatic"), ("heatmap", "Heat map"), ("bars", "Bars"), ("table", "Table")]
CELL_H = 26
KEY_H = 30   # the colour key under the grid
# The heat scale: neighbouring colours from deep indigo to amber, each step brighter than the last (OKLab
# lightness 0.30 -> 0.92 in dark, the same colours 0.93 -> 0.33 in light), so a bigger number always reads
# as more and the low end sits back against the page. A rainbow would not: its yellow middle shouts louder
# than its dark top. The colour only repeats the figure written in every cell; the key says which way it runs.
HEAT_DARK = ["#2a2263", "#4b2a8c", "#7a2f9b", "#b03b8f", "#e0567a", "#f7805f", "#fdb05a", "#fde68a"]
HEAT_LIGHT = ["#fde7a6", "#fcb45e", "#f8875a", "#e85d6e", "#c03e8a", "#8a2fa0", "#5a2a96", "#3b1f6e"]


def heat(k: float, dark: bool) -> QColor:
    """The heat colour for k in 0..1 (0: the smallest value, 1: the biggest), between the steps of the scale."""
    ramp = HEAT_DARK if dark else HEAT_LIGHT
    x = max(0.0, min(1.0, k)) * (len(ramp) - 1)
    i = min(int(x), len(ramp) - 2)
    a, b, f = QColor(ramp[i]), QColor(ramp[i + 1]), x - i
    return QColor(round(a.red() + (b.red() - a.red()) * f), round(a.green() + (b.green() - a.green()) * f),
                  round(a.blue() + (b.blue() - a.blue()) * f))


def ink_on(c: QColor) -> QColor:
    """Near-black or white, whichever reads better on this colour."""
    def ch(v: float) -> float:
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    lum = 0.2126 * ch(c.red()) + 0.7152 * ch(c.green()) + 0.0722 * ch(c.blue())
    return QColor("#14121f") if (lum + 0.05) / 0.05 > 1.05 / (lum + 0.05) else QColor("#ffffff")


class HeatGrid(QWidget):
    """A heat map of a slice: one row per row label, one column per column label, plus the totals. The
    darker the cell, the bigger its value; the figure is written in every cell. A click picks a cell
    (a row or column label picks the whole row or column)."""
    picked = Signal(object, object)    # (row label or None, column label or None)

    def __init__(self):
        super().__init__()
        rtl.keep_ltr(self)   # a grid of figures read like a table from the left, as the time axes are
        self.setMouseTracking(True)
        self.s: ex.Slice | None = None
        self.sym = "$"
        self.sel: tuple | None = None
        self._hover: tuple | None = None
        self._geo = (0.0, 0.0, 0.0)     # label width, column width, top

    def set_slice(self, s: ex.Slice, sym: str) -> None:
        self.s, self.sym, self.sel = s, sym, None
        self.setMinimumHeight(int(CELL_H * (len(s.rows) + 2) + KEY_H + 8))
        self.update()

    def _layout(self) -> tuple[float, float, float]:
        fm = QFontMetrics(self.font())
        s = self.s
        lab = min(240.0, max([fm.horizontalAdvance(r) for r in s.rows] + [60]) + 16.0)
        n = len(s.cols) + 1     # the columns and their total
        col = min(150.0, max(54.0, (self.width() - lab) / n))   # a few columns stay cell-sized, not stretched bars
        return lab, col, float(CELL_H)

    def _at(self, x: float, y: float) -> tuple | None:
        if not self.s:
            return None
        lab, col, top = self._layout()
        ri = int((y - top) // CELL_H)
        ci = int((x - lab) // col) if x >= lab else -1
        r = self.s.rows[ri] if 0 <= ri < len(self.s.rows) else None
        c = self.s.cols[ci] if 0 <= ci < len(self.s.cols) else None
        if y < top and c is not None:
            return (None, c)
        if r is None:
            return None
        return (r, c) if ci >= 0 and c is not None else (r, None)

    def mouseMoveEvent(self, e) -> None:
        at = self._at(e.position().x(), e.position().y())
        if at != self._hover:
            self._hover = at
            self.setCursor(Qt.PointingHandCursor if at else Qt.ArrowCursor)
            if at and at[0] is not None and at[1] is not None:
                self.setToolTip(f"{at[0]} · {at[1]}: {ex.fmt(self.s.cell(*at), self.s.measure, self.sym)}" if at[1] else at[0])
            self.update()

    def leaveEvent(self, _e) -> None:
        self._hover = None
        self.update()

    def mousePressEvent(self, e) -> None:
        at = self._at(e.position().x(), e.position().y())
        if at:
            self.sel = at
            self.update()
            self.picked.emit(*at)

    def paintEvent(self, _e) -> None:
        if not self.s:
            return
        t = theme.current()
        p = rtl.painter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s = self.s
        lab, col, top = self._layout()
        mx = max([v for v in s.cells.values()] + [0]) or 1
        lo = min([v for v in s.cells.values() if v > 0] + [mx])
        small = QFont(self.font())
        small.setPixelSize(max(10, small.pixelSize() if small.pixelSize() > 0 else 11))
        p.setFont(small)
        # column heads
        p.setPen(QColor(t.muted))
        for ci, c in enumerate(s.cols):
            p.drawText(QRectF(lab + ci * col, 0, col - 4, top), Qt.AlignRight | Qt.AlignVCenter, c or tr("All"))
        p.drawText(QRectF(lab + len(s.cols) * col, 0, col - 4, top), Qt.AlignRight | Qt.AlignVCenter, tr("Total"))
        for ri, r in enumerate(s.rows):
            y = top + ri * CELL_H
            p.setPen(QColor(t.text2))
            fm = QFontMetrics(small)
            p.drawText(QRectF(4, y, lab - 10, CELL_H), Qt.AlignLeft | Qt.AlignVCenter, fm.elidedText(r, Qt.ElideRight, int(lab - 12)))
            for ci, c in enumerate(s.cols):
                v = s.cell(r, c)
                box = QRectF(lab + ci * col + 1.5, y + 1.5, col - 3, CELL_H - 3)
                k = ((v - lo) / (mx - lo)) ** 0.6 if v > 0 and mx > lo else (1.0 if v > 0 else 0.0)
                if v > 0:
                    fill = heat(k, t.dark)
                else:   # nothing here: a faint empty cell, not the low end of the scale
                    fill = QColor(t.hover)
                p.setPen(Qt.NoPen)
                p.setBrush(fill)
                p.drawRoundedRect(box, 5, 5)
                if self.sel in ((r, c), (r, None), (None, c)) or self._hover == (r, c):
                    p.setPen(QColor(t.text))
                    p.setBrush(Qt.NoBrush)
                    p.drawRoundedRect(box, 5, 5)
                p.setPen(ink_on(fill) if v > 0 else QColor(t.muted))
                p.drawText(box.adjusted(0, 0, -6, 0), Qt.AlignRight | Qt.AlignVCenter, ex.fmt(v, s.measure, self.sym) if v else "")
            tb = QRectF(lab + len(s.cols) * col + 1.5, y + 1.5, col - 3, CELL_H - 3)
            p.setPen(QColor(t.text2))
            p.drawText(tb.adjusted(0, 0, -6, 0), Qt.AlignRight | Qt.AlignVCenter, ex.fmt(s.row_totals.get(r, 0), s.measure, self.sym))
        y = top + len(s.rows) * CELL_H
        p.setPen(QColor(t.muted))
        p.drawText(QRectF(4, y, lab - 10, CELL_H), Qt.AlignLeft | Qt.AlignVCenter, tr("Total"))
        for ci, c in enumerate(s.cols):
            p.drawText(QRectF(lab + ci * col, y, col - 7, CELL_H), Qt.AlignRight | Qt.AlignVCenter, ex.fmt(s.col_totals.get(c, 0), s.measure, self.sym))
        f = QFont(small)
        f.setWeight(QFont.DemiBold)
        p.setFont(f)
        p.setPen(QColor(t.text))
        p.drawText(QRectF(lab + len(s.cols) * col, y, col - 7, CELL_H), Qt.AlignRight | Qt.AlignVCenter, ex.fmt(s.total, s.measure, self.sym))
        # the colour key: which way the scale runs, from the smallest figure to the biggest
        p.setFont(small)
        ky = y + CELL_H + 8
        fm = QFontMetrics(small)
        low_t, high_t = ex.fmt(lo, s.measure, self.sym), ex.fmt(mx, s.measure, self.sym)
        x0 = lab
        p.setPen(QColor(t.muted))
        p.drawText(QRectF(4, ky, lab - 10, 14), Qt.AlignLeft | Qt.AlignVCenter, tr("Colour key"))
        p.drawText(QRectF(x0, ky, fm.horizontalAdvance(low_t) + 4, 14), Qt.AlignLeft | Qt.AlignVCenter, low_t)
        bx = x0 + fm.horizontalAdvance(low_t) + 10
        bw = min(220.0, max(80.0, col * len(s.cols) - (bx - x0) - fm.horizontalAdvance(high_t) - 16))
        steps = 40
        for i in range(steps):
            p.setPen(Qt.NoPen)
            p.setBrush(heat(i / (steps - 1), t.dark))
            p.drawRect(QRectF(bx + bw * i / steps, ky + 3, bw / steps + 0.6, 8))
        p.setPen(QColor(t.muted))
        p.drawText(QRectF(bx + bw + 6, ky, fm.horizontalAdvance(high_t) + 4, 14), Qt.AlignLeft | Qt.AlignVCenter, high_t)
        p.end()


def _bars(on_pick):
    from .viewpanel import Bars

    class _Bars(Bars):
        def mousePressEvent(self, e) -> None:
            left, _t, _b, w, _h = self._geom()
            i = int((e.position().x() - left) // w) if w else -1
            if 0 <= i < len(self.points):
                on_pick(i)

    b = _Bars()
    b.setCursor(Qt.PointingHandCursor)
    return b


DATED = {"day", "week", "month", "live"}   # a row of these is a date: the period before has none of the same, so no change is shown


def _combo(items: list[tuple[str, str]], tip: str, name: str) -> QComboBox:
    c = QComboBox()
    for k, n in items:
        c.addItem(tr(n), k)
    c.setToolTip(tip)
    c.setAccessibleName(name)
    return c


def _set(c: QComboBox, key) -> None:
    i = c.findData(key)
    if i >= 0 and i != c.currentIndex():
        c.setCurrentIndex(i)


class ExplorePanel(Panel):
    def __init__(self):
        super().__init__()
        self.page = None
        self.acc: dict = {}
        self.hb: list[dict] = []
        self.fs: list[ex.Fact] = []
        self.prev_fs: list[ex.Fact] | None = None   # the period before, when the bar compares
        self.prev: ex.Slice | None = None
        self.seg: dict = {}
        self.s: ex.Slice | None = None
        self._busy = False
        st = ui_state().get(LAST)
        self.spec = ex.check(st if isinstance(st, dict) else ex.DEFAULT)

        # saved views and starters
        vc = Card()
        self.views_row = FlowLayout(spacing=6)
        vc.add(CardHeader(tr("Views"), "star", tr("Starters, and the slices you saved. Right-click one of yours to rename or delete it.")))
        vc.add(self.views_row)
        self.v.addWidget(vc)

        # pickers and filters
        pc = Card()
        self.subject = _combo([(k, ex.KINDS[k]) for k in ex.SUBJECTS], tr("What to count"), tr("Count"))
        self.measure = QComboBox()
        self.measure.setToolTip(tr("How to add it up"))
        self.measure.setAccessibleName(tr("Measure"))
        self.rows = QComboBox()
        self.rows.setToolTip(tr("What each row is"))
        self.rows.setAccessibleName(tr("Rows"))
        self.cols = QComboBox()
        self.cols.setToolTip(tr("What each column is, or none for one column"))
        self.cols.setAccessibleName(tr("Columns"))
        self.show_as = _combo(SHOW, tr("How to show the result"), tr("Show as"))
        row1 = FlowLayout(spacing=8)
        for cap, w in ((tr("Count"), self.subject), (tr("Measure"), self.measure), (tr("Rows"), self.rows), (tr("Columns"), self.cols),
                       (tr("Show as"), self.show_as)):
            row1.addWidget(self._labelled(cap, w))
        pc.add(row1)
        self.battle = _combo([("", "Battle: any"), ("yes", "During a battle"), ("no", "Outside battles")], tr("Only gifts, comments or follows during a battle, or outside one"), tr("Battle"))
        self.guest = _combo([("", "Guest: any"), ("yes", "With a guest on screen"), ("no", "With no guest")], tr("Only what happened with a guest on screen, or with none"), tr("Guest"))
        self.min_d = QSpinBox()
        self.min_d.setRange(0, 1_000_000)
        self.min_d.setSingleStep(10)
        self.min_d.setPrefix(tr("Gift ≥ "))
        self.min_d.setSuffix(" " + tr("diamonds"))
        self.min_d.setToolTip(tr("Only gifts of at least this many diamonds (0: every gift)"))
        self.min_d.setAccessibleName(tr("Smallest gift"))
        self.person = QLineEdit()
        self.person.setPlaceholderText(tr("Person: name or @username"))
        self.person.setClearButtonEnabled(True)
        self.person.setAccessibleName(tr("Person"))
        self.gift = QComboBox()
        self.gift.setToolTip(tr("Only one kind of gift"))
        self.gift.setAccessibleName(tr("Gift"))
        self.reset_btn = button(tr("Clear filters"), "x", "ghost", tr("Show everything again"))
        self.save_btn = button(tr("Save view"), "star", "", tr("Keep this slice as a view of your own, one click away"))
        row2 = FlowLayout(spacing=8)
        for w in (self.battle, self.guest, self.min_d, self.person, self.gift, self.reset_btn, self.save_btn):
            row2.addWidget(w)
        pc.add(row2)
        self.v.addWidget(pc)

        # the result
        rc = Card()
        self.export_btn = button(tr("Export"), "download", "ghost", tr("Save this slice as a spreadsheet file (CSV)"))
        self.export_btn.clicked.connect(self._export)
        self.res_head = CardHeader(" ", "chart", "", [self.export_btn])
        rc.add(self.res_head)
        self.say = label("", "", wrap=True, sel=True)
        rc.add(self.say)
        self.grid = HeatGrid()
        self.grid.picked.connect(self._picked)
        rc.add(self.grid)
        self.bars = _bars(self._pick_row)
        rc.add(self.bars)
        from .pages.insights import make_table
        self.table = make_table([""])
        self.table.setProperty("exportName", "explore")
        self.table.on_double(lambda r, _c: self._pick_row(r))
        rc.add(self.table)
        self.v.addWidget(rc)
        self.result_card = rc

        # the drill list
        dc = Card()
        self.drill_head = CardHeader(tr("Behind the numbers"), "list", tr("Click a cell, a row or a column above to list what is behind it"))
        dc.add(self.drill_head)
        self.drill = make_table([tr("When"), tr("Live"), tr("Who"), tr("What"), tr("Diamonds")])
        self.drill.setProperty("exportName", "explore details")
        self.drill.on_double(self._play)
        dc.add(self.drill)
        self.v.addWidget(dc)
        self.v.addStretch(1)   # spare height goes under the last card, not into a card's heading
        self.drill_rows: list[ex.Fact] = []

        for c in (self.subject, self.measure, self.rows, self.cols, self.show_as, self.battle, self.guest, self.gift):
            c.currentIndexChanged.connect(lambda _i: self._changed())
        self.min_d.valueChanged.connect(lambda _v: self._changed())
        self.person.editingFinished.connect(self._changed)
        self.reset_btn.clicked.connect(self._clear)
        self.save_btn.clicked.connect(self._save)
        self._fill_pickers()
        self._fill_views()

    # -- building the controls -------------------------------------------------------------------
    @staticmethod
    def _labelled(cap: str, w: QWidget) -> QWidget:
        host = QWidget()
        h = QHBoxLayout(host)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(6)
        h.addWidget(label(cap, "muted"))
        h.addWidget(w)
        return host

    def _fill_pickers(self) -> None:
        """Measure, rows and columns offer what the subject has; the values on show follow self.spec."""
        self._busy = True
        try:
            sp = self.spec
            subj = sp["subject"]
            _set(self.subject, subj)
            for c, items, val in ((self.measure, [(m, ex.MEASURES[m]) for m in ex.MEASURES_OF[subj]], sp["measure"]),
                                  (self.rows, [(d, ex.DIMS[d]) for d in ex.DIMS_OF[subj]], sp["rows"]),
                                  (self.cols, [("", "None")] + [(d, ex.DIMS[d]) for d in ex.DIMS_OF[subj]], sp["cols"])):
                if [c.itemData(i) for i in range(c.count())] != [k for k, _n in items]:
                    c.clear()
                    for k, n in items:
                        c.addItem(tr(n), k)
                _set(c, val)
            _set(self.battle, sp["battle"])
            _set(self.guest, sp["guest"])
            self.min_d.setValue(int(sp["min_diamonds"] or 0))
            self.min_d.setEnabled(subj in ("gift", "live"))
            if self.person.text() != sp["person"]:
                self.person.setText(sp["person"])
            gifts = sorted({f.gift for f in self.fs if f.kind == "gift" and f.gift}, key=str.lower)
            want = [""] + gifts
            if [self.gift.itemData(i) for i in range(self.gift.count())] != want:
                self.gift.clear()
                self.gift.addItem(tr("Gift: any"), "")
                for g in gifts:
                    self.gift.addItem(g, g)
            _set(self.gift, sp["gift"])
            self.gift.setEnabled(subj == "gift")
        finally:
            self._busy = False

    def _fill_views(self) -> None:
        while self.views_row.count():
            it = self.views_row.takeAt(0)
            w = it.widget() if it else None
            if w is not None:
                w.hide()
                w.deleteLater()
        cur = ex.check(self.spec)
        for name, spec in ex.STARTERS:
            self.views_row.addWidget(self._view_chip(tr(name), spec, mine=False, on=ex.check(spec) == cur))
        for i, v in enumerate(self._saved()):
            self.views_row.addWidget(self._view_chip(v["name"], v["spec"], mine=True, on=ex.check(v["spec"]) == cur, index=i))

    def _view_chip(self, name: str, spec: dict, mine: bool, on: bool, index: int = -1) -> QPushButton:
        b = button(name, "star" if mine else "", "seg", tr("Your view: {name}", name=name) if mine else tr("Starter: {name}", name=name), checkable=True)
        b.setChecked(on)
        b.clicked.connect(lambda _=False, sp=spec: self._use(sp))
        if mine:
            b.setContextMenuPolicy(Qt.CustomContextMenu)
            b.customContextMenuRequested.connect(lambda pos, i=index, w=b: self._view_menu(i, w.mapToGlobal(pos)))
        return b

    # -- saved views -------------------------------------------------------------------------------------
    @staticmethod
    def _saved() -> list[dict]:
        got = ui_state().get(SAVED)
        return [v for v in got if isinstance(v, dict) and isinstance(v.get("spec"), dict) and v.get("name")] if isinstance(got, list) else []

    def _store(self, views: list[dict]) -> None:
        ui_state()[SAVED] = views
        save_ui_state()
        self._fill_views()

    def _save(self) -> None:
        name, ok = QInputDialog.getText(self, tr("Save view"), tr("Name of this view:"), text=ex.title_of(self.spec))
        name = " ".join(str(name or "").split())[:60]
        if not ok or not name:
            return
        views = [v for v in self._saved() if v["name"] != name] + [{"name": name, "spec": dict(self.spec)}]
        self._store(views)

    def _view_menu(self, i: int, at) -> None:
        views = self._saved()
        if not 0 <= i < len(views):
            return
        m = QMenu(self)
        ren = m.addAction(tr("Rename…"))
        rep = m.addAction(tr("Replace with the slice on show"))
        dele = m.addAction(tr("Delete this view"))
        got = m.exec(at)
        if got is ren:
            name, ok = QInputDialog.getText(self, tr("Rename view"), tr("New name:"), text=views[i]["name"])
            name = " ".join(str(name or "").split())[:60]
            if ok and name:
                views[i]["name"] = name
                self._store(views)
        elif got is rep:
            views[i]["spec"] = dict(self.spec)
            self._store(views)
        elif got is dele:
            del views[i]
            self._store(views)

    # -- reacting ---------------------------------------------------------------------------------------
    def _use(self, spec: dict) -> None:
        self.spec = ex.check(spec)
        self._fill_pickers()
        self._redraw()

    def _clear(self) -> None:
        self._use(dict(self.spec, battle="", guest="", min_diamonds=0, person="", gift=""))

    def _changed(self) -> None:
        if self._busy:
            return
        subj = self.subject.currentData() or "gift"
        sp = {"subject": subj, "measure": self.measure.currentData(), "rows": self.rows.currentData(), "cols": self.cols.currentData() or "",
              "battle": self.battle.currentData() or "", "guest": self.guest.currentData() or "", "min_diamonds": self.min_d.value(),
              "person": self.person.text().strip(), "gift": self.gift.currentData() or ""}
        if subj != self.spec["subject"]:   # a new subject keeps what it can and picks sensible defaults for the rest
            sp = dict(sp, measure=ex.MEASURES_OF[subj][0])
        self.spec = ex.check(sp)
        self._fill_pickers()
        self._redraw()

    # -- loading and drawing ------------------------------------------------------------------------------
    def load(self, page, acc: dict, hb: list[dict]) -> None:
        """Analytics hands over the account's lives in the period. The same lives as last time (Analytics asks
        again while a live is in progress, and after a change of tab): nothing is worked out or drawn again,
        so the cell being read and the list under it stay as they are."""
        from .. import gifters
        sig = (dict(acc or {}).get("id"), tuple((b.get("key"), b.get("end"), len(b.get("events") or ())) for b in hb),
               page._bar("period") if hasattr(page, "_bar") else None, page._bar("compare") if hasattr(page, "_bar") else None,  # noqa: SLF001
               page._rate())   # noqa: SLF001
        if sig == getattr(self, "_loaded_sig", None) and self.page is page:
            return
        self._loaded_sig = sig
        self.page, self.acc, self.hb = page, dict(acc or {}), hb
        self.fs = [f for b in hb for f in ex.facts_of(b)]
        self.seg = gifters.segments(hb)["people"] if hb else {}
        prev = page._hb_prev(self.acc["id"]) if self.acc.get("id") else None   # noqa: SLF001 - the bar's period before
        self.prev_fs = None if prev is None else [f for b in prev for f in ex.facts_of(b)]
        self._fill_pickers()
        self._redraw()

    def _redraw(self) -> None:
        if not self.page:
            return
        rate, sym = self.page._rate()   # noqa: SLF001 - the page's one value of a diamond
        self.sym = sym
        self.s = s = ex.slice_(self.fs, self.spec, rate, self.seg)
        self.spec = s.spec
        self.prev = ex.slice_(self.prev_fs, self.spec, rate, self.seg) if self.prev_fs is not None else None
        if ui_state().get(LAST) != self.spec:     # written only when the slice changed, not at every redraw
            ui_state()[LAST] = dict(self.spec)
            save_ui_state()
        kind = tr(ex.KINDS[s.spec["subject"]]).lower()
        self.res_head.title.setText(ex.title_of(s.spec))
        if not s.count:
            self.say.setText(tr("Nothing matches in this period. Clear the filters, or pick a longer period on the bar above."))
        else:
            bits = [ntr("{n} live", "{n} lives", s.lives, n=i18n.fmt_int(s.lives)),
                    f"{i18n.fmt_int(s.count)} {kind}", tr("total {total}", total=ex.fmt(s.total, s.measure, sym))]
            if self.prev is not None:
                from ..views import change
                c = change(s.total, self.prev.total) if self.prev.count else ""
                if c:
                    # i18n: {change} is "+12%", "new" or "no change"
                    bits.append(tr("{change} on the period before", change=c))
            text = " · ".join(bits)
            so = ex.standout(s)
            if so and so[2] >= 1.5:
                where = f"{so[0]} · {so[1]}" if so[1] else so[0]
                text += "\n" + tr("Stands out: {where}, {times} times the middle cell.", where=where, times=i18n.fmt_num(so[2], 1))
            self.say.setText(text)
        how = self.show_as.currentData() or "auto"
        two = bool(s.spec["cols"])
        if how == "auto":
            how = "heatmap" if two else "bars"
        self.grid.setVisible(how == "heatmap" and bool(s.count))
        self.bars.setVisible(how == "bars" and bool(s.count))
        self.table.setVisible(how == "table" or not s.count)
        if how == "heatmap":
            self.grid.set_slice(s, sym)
        if how == "bars":
            self.bars.set_points([(r[:18], s.row_totals.get(r, 0)) for r in s.rows])
        self._fill_table()
        # the cell being read stays chosen when the slice is drawn again with new lives (a live in progress)
        keep = getattr(self, "_drilled", None)
        if keep and keep[0] == self.spec and (keep[1] is None or keep[1] in s.rows) and (keep[2] in (None, "") or keep[2] in s.cols):
            self._show_drill(keep[1], keep[2])
            self.grid.sel = (keep[1], keep[2]) if two else None
        else:
            self._show_drill(None, None)

    def _fill_table(self) -> None:
        from .pages.insights import fill
        s = self.s
        compare = self.prev is not None and not s.spec["cols"] and s.spec["rows"] not in DATED and s.measure != "share"
        heads = ([tr(ex.DIMS[s.spec["rows"]])] + ([c for c in s.cols] if s.spec["cols"] else [tr(ex.MEASURES[s.measure])])
                 + ([tr("Total")] if s.spec["cols"] else []) + ([tr("Period before"), tr("Change")] if compare else []))
        self.table.setColumnCount(len(heads))
        self.table.setHorizontalHeaderLabels(heads)
        rows = []
        for r in s.rows:
            line = [r] + [ex.fmt(s.cell(r, c), s.measure, self.sym) for c in s.cols]
            if s.spec["cols"]:
                line.append(ex.fmt(s.row_totals.get(r, 0), s.measure, self.sym))
            if compare:
                from ..views import change
                before = self.prev.row_totals.get(r)
                line += [ex.fmt(before, s.measure, self.sym) if before is not None else "–",
                         change(s.row_totals.get(r, 0), before) if before is not None else tr("new")]
            rows.append(line)
        if s.rows:
            last = [tr("Total")] + [ex.fmt(s.col_totals.get(c, 0), s.measure, self.sym) for c in s.cols] + ([ex.fmt(s.total, s.measure, self.sym)] if s.spec["cols"] else [])
            if compare:
                from ..views import change
                last += [ex.fmt(self.prev.total, s.measure, self.sym), change(s.total, self.prev.total) or "–"]
            rows.append(last)
        fill(self.table, rows, max_rows=14)

    # -- drill ------------------------------------------------------------------------------------------
    def _pick_row(self, r: int) -> None:
        if self.s and 0 <= r < len(self.s.rows):
            self._show_drill(self.s.rows[r], None)

    def _picked(self, r, c) -> None:
        self._show_drill(r, c if (self.s and self.s.spec["cols"]) else (c if c else None))

    def _show_drill(self, r, c) -> None:
        from .pages.insights import fill
        s = self.s
        self._drilled = (dict(self.spec), r, c) if s and (r is not None or c is not None) else None
        if not s or (r is None and c is None):
            self.drill_rows = []
            fill(self.drill, [])
            self.drill_head.sub.setText(tr("Click a cell, a row or a column above to list what is behind it"))
            return
        cc = c if s.spec["cols"] else ("" if c is not None else None)
        xs = ex.drill(s, r, cc)
        self.drill_rows = xs
        where = " · ".join(x for x in (r, c if s.spec["cols"] else None) if x)
        self.drill_head.sub.setText(tr("{where}: {n} · double-click a row to play that moment", where=where, n=i18n.fmt_int(len(xs))))
        rows, people = [], []
        for f in xs[:2000]:
            what = (f"{f.gift} ×{f.items}" if f.items > 1 else f.gift) if f.kind == "gift" else (f.text[:80] if f.kind == "comment" else tr(ex.KINDS[f.kind]))
            if f.kind == "live":
                what = tr("{h} hours live", h=i18n.fmt_num(f.hours, 1))
            rows.append([i18n.strftime("%a %d %b %H:%M:%S", f.ts), i18n.strftime("%d %b %H:%M", f.live_start), ex._uname(f.user) if f.user else "–",   # noqa: SLF001
                         what, i18n.fmt_int(f.diamonds) if f.diamonds else "–"])
            people.append(f.user or None)
        fill(self.drill, rows, max_rows=12, people=people, page=self.page, person_col=2)

    def _export(self) -> None:
        if self.page is not None:
            from .export import export_view
            export_view(self.page.win, self.table)

    def _play(self, r: int, _c: int) -> None:
        src = self.drill.src(r) if hasattr(self.drill, "src") else r
        if not (0 <= src < len(self.drill_rows)) or not self.page:
            return
        from .drill import jump_any
        go = jump_any(self.page.win, self.acc.get("id"))
        if go:
            go(self.drill_rows[src].ts)


__all__ = ["ExplorePanel", "HeatGrid"]
