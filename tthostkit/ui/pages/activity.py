from __future__ import annotations

import time
import webbrowser

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QListWidget, QListWidgetItem, QWidget

from ...db import SEARCH_NEWEST
from ..rows import CATEGORIES, EventRow, kinds_for
from ..fitbar import TabStrip
from ..widgets import add_account, AutoList, Card, EmptyState, SearchBox, Segmented, button, label
from .base import Page
from ...i18n import tr, ntr
from .. import rtl


def dots_icon() -> QIcon:
    """Three dots, for the button that opens a row's menu (the same sign the app's tables use)."""
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QColor, QPainter, QPixmap
    from .. import theme
    pm = QPixmap(32, 32)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(theme.current().text2))
    for dx in (-10, 0, 10):
        p.drawEllipse(QPointF(16 + dx, 16), 3, 3)
    p.end()
    return QIcon(pm)


class ActivityPage(Page):
    PAGE = 80

    def __init__(self, win):
        self.search = SearchBox(tr("Search activity"))
        super().__init__(win, tr("Activity"), tr("Everything noticed, newest first"), [self.search], scroll=False)
        bar = QHBoxLayout()
        bar.setSpacing(10)
        # a TabStrip: its tabs keep their names at any width (what does not fit waits in "More kinds")
        self.cat = TabStrip([(k, tr(t)) for k, t in CATEGORIES], "all", more_text=tr("More kinds"))
        self.cat.setAccessibleName(tr("Kind of activity"))
        self.cat.changed.connect(lambda _k: self.refresh(reset=True))
        bar.addWidget(self.cat)
        bar.addStretch(1)
        self.acc = QComboBox()
        self.acc.setMinimumWidth(150)
        self.acc.setToolTip(tr("Whose activity to show"))
        self.acc.setAccessibleName(tr("Account"))
        self.acc.currentIndexChanged.connect(lambda _i: self.refresh(reset=True))
        self.pick_sets_focus(self.acc)
        bar.addWidget(self.acc)
        self.acc.hide()  # one account picker in the app: the switch at the top (MainWindow.set_focus); this box only follows it
        self.days = QComboBox()
        for d, t in ((1, tr("Last 24 hours")), (7, tr("Last 7 days")), (30, tr("Last 30 days")), (0, tr("All time"))):
            self.days.addItem(t, d)
        self.days.setCurrentIndex(1)
        self.days.setToolTip(tr("How far back to look"))
        self.days.setAccessibleName(tr("Period"))
        self.days.currentIndexChanged.connect(lambda _i: self.refresh(reset=True))
        bar.addWidget(self.days)
        self.body.addLayout(bar)
        self.search.textChanged.connect(lambda _t: self.refresh(reset=True))

        card = Card(pad=8)
        self.list = QListWidget()  # fills the window; older entries load as you ask
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.list.itemDoubleClicked.connect(self._open)
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._menu)
        self.list.setProperty("exportName", "activity")
        self.list.export_rows = self._export_rows
        self.list.setToolTip(tr("Press › at the end of a row (or double-click it) to open its link. ⋯ or a right-click replays "
                             "the moment, shows the person or the account."))
        self.list.setAccessibleName(tr("Activity"))
        card.add(self.list, 1)
        self.empty = EmptyState("activity", tr("Nothing here yet"),
                                tr("Posts, lives, guests, profile changes and alerts will show up in this timeline."))
        card.add(self.empty)
        self.more = button(tr("Load more"), rtl.icon_name("chevron-right"), "ghost", tr("Show older events"))
        self.more.clicked.connect(self._more)
        card.add(self.more)
        self.count = label("", "small")
        card.add(self.count)
        self.body.addWidget(card, 1)
        self.limit = self.PAGE
        self._sig = None

    def _fit(self):
        """Wrapped labels only know their height once they know their width."""
        try:
            width = max(300, self.list.viewport().width())
        except RuntimeError:
            return  # the page was rebuilt (theme switch) before this delayed pass ran
        for i in range(self.list.count()):
            it = self.list.item(i)
            w = self.list.itemWidget(it)
            if w is not None:
                it.setSizeHint(QSize(width, w.maximumHeight()))  # two lines when there is a message, one when not

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._fit()

    def showEvent(self, e):
        super().showEvent(e)
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, self._fit)

    def _more(self):
        self.limit += self.PAGE
        self.refresh()

    def drill_scope(self) -> dict | None:
        from ..drill import lives_of
        return lives_of(self.win, self.acc.currentData())

    def _export_rows(self) -> tuple[list[str], list[list]]:
        """Everything that matches the filters on show, not only the rows loaded so far."""
        d = self.days.currentData() or 0
        evs = self.db.events(kinds_for(self.cat.value()), self.acc.currentData(), self.search.text().strip(),
                             time.time() - d * 86400 if d else 0, 200000)
        return ([tr("Date and time"), tr("Account"), tr("Kind"), tr("What"), tr("Detail"), tr("Link")],
                [[time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(e["ts"])), e["handle"] or "", e["kind"], e["title"] or "",
                  e["body"] or "", e["url"] or ""] for e in evs])

    def _menu(self, pos) -> None:
        it = self.list.itemAt(pos)
        row = self.list.itemWidget(it) if it is not None else None
        if row is not None and getattr(row, "ev", None):
            from ..dive import event_menu
            event_menu(self.win, self.list, row.ev, self.list.viewport().mapToGlobal(pos))

    def _open(self, it: QListWidgetItem):
        url = it.data(Qt.UserRole)
        if url:
            self.win.open_url(url)

    def _add_row(self, e, at: int | None = None):
        it = QListWidgetItem()
        it.setData(Qt.UserRole, e["url"])
        if e["url"]:
            it.setToolTip(tr("Double-click to open {url}", url=e["url"]))
        if at is None:
            self.list.addItem(it)
        else:
            self.list.insertItem(at, it)
        self.list.setItemWidget(it, self._row(dict(e)))

    def _row(self, ev: dict) -> QWidget:
        """The event and, at its end, what can be done with it, in sight: ⋯ is the menu a right-click opens, › opens
        the event's link (the same thing a double-click does)."""
        host = QWidget()
        host.ev = ev
        row = EventRow(ev)
        h = QHBoxLayout(host)
        h.setContentsMargins(0, 0, 6, 0)
        h.setSpacing(2)
        h.addWidget(row, 1)
        more = button("", kind="ghost", tip=tr("Replay the moment, the person, the account and more (the same menu as a right-click)"))
        more.setIcon(dots_icon())
        more.setIconSize(QSize(16, 16))
        more.setAccessibleName(tr("More about this event"))
        more.clicked.connect(lambda _=False, b=more, ev=ev: self._menu_at(ev, b))
        buttons = [more]
        if ev.get("url"):
            go = button("", rtl.icon_name("chevron-right"), "ghost", tr("Open {url}", url=ev["url"]))
            go.setAccessibleName(tr("Open the link of this event"))
            go.clicked.connect(lambda _=False, url=ev["url"]: self.win.open_url(url))
            buttons.append(go)
        for b in buttons:
            b.setFixedSize(26, 22)
            h.addWidget(b, 0, Qt.AlignVCenter)
        host.setToolTip(row.toolTip())
        host.setFixedHeight(row.maximumHeight())
        return host

    def _menu_at(self, ev: dict, b) -> None:
        from ..dive import event_menu
        event_menu(self.win, self.list, ev, b.mapToGlobal(b.rect().bottomLeft()))

    def refresh(self, reset: bool = False):
        if reset:
            self.limit = self.PAGE
        accs = self.db.accounts()
        ids = [None] + [a["id"] for a in accs]
        if [self.acc.itemData(i) for i in range(self.acc.count())] != ids:
            cur = self.acc.currentData()
            self.acc.blockSignals(True)
            self.acc.clear()
            add_account(self.acc, None)
            for a in accs:
                add_account(self.acc, a)
            if cur in ids:
                self.acc.setCurrentIndex(ids.index(cur))
            self.acc.blockSignals(False)
        if self.follow_focus(self.acc):
            self.limit = self.PAGE
        d = self.days.currentData() or 0
        since = time.time() - d * 86400 if d else 0
        # this runs on the window's thread as the box is typed into: with no days picked, the text is looked for in
        # the newest rows only (Export looks through all of them)
        evs = self.db.events(kinds_for(self.cat.value()), self.acc.currentData(), self.search.text().strip(), since,
                             self.limit + 1, search_newest=0 if d else SEARCH_NEWEST)
        sig = (tuple(e["id"] for e in evs[:50]), len(evs), self.limit)
        if sig == self._sig and not reset:
            return
        self._sig = sig
        sb = self.list.verticalScrollBar().value()
        shown = evs[: self.limit]
        ids = [e["id"] for e in shown]
        fkey = (self.cat.value(), self.acc.currentData(), self.search.text().strip(), d, self.limit)
        old = getattr(self, "_ids", [])
        k = ids.index(old[0]) if old and fkey == getattr(self, "_fkey", None) and old[0] in ids else -1
        if 0 < k <= 30 and ids[k:] == old[: len(ids) - k]:
            # only new events arrived: add them at the top instead of rebuilding every row
            for i, e in enumerate(shown[:k]):
                self._add_row(e, i)
            while self.list.count() > len(ids):
                self.list.takeItem(self.list.count() - 1)
        elif ids != old or fkey != getattr(self, "_fkey", None):
            self.list.clear()
            for e in shown:
                self._add_row(e)
        self._ids, self._fkey = ids, fkey
        self._fit()
        self.list.verticalScrollBar().setValue(sb)
        self.empty.setVisible(not evs)
        self.list.setVisible(bool(evs))
        self.more.setVisible(len(evs) > self.limit)
        self.count.setText(ntr("Showing {n} event", "Showing {n} events", min(len(evs), self.limit)) if evs else "")
