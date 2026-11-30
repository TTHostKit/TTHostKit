from __future__ import annotations

import time
import webbrowser

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QListWidget, QListWidgetItem

from ..rows import CATEGORIES, EventRow, kinds_for
from ..widgets import AutoList, Card, EmptyState, SearchBox, Segmented, button, label
from .base import Page


class ActivityPage(Page):
    PAGE = 200

    def __init__(self, win):
        self.search = SearchBox("Search activity")
        super().__init__(win, "Activity", "Everything noticed, newest first", [self.search], scroll=False)
        bar = QHBoxLayout()
        bar.setSpacing(10)
        self.cat = Segmented(CATEGORIES, "all")
        self.cat.changed.connect(lambda _k: self.refresh(reset=True))
        bar.addWidget(self.cat)
        bar.addStretch(1)
        self.acc = QComboBox()
        self.acc.setMinimumWidth(180)
        self.acc.currentIndexChanged.connect(lambda _i: self.refresh(reset=True))
        bar.addWidget(self.acc)
        self.days = QComboBox()
        for d, t in ((1, "Last 24 hours"), (7, "Last 7 days"), (30, "Last 30 days"), (0, "All time")):
            self.days.addItem(t, d)
        self.days.setCurrentIndex(1)
        self.days.currentIndexChanged.connect(lambda _i: self.refresh(reset=True))
        bar.addWidget(self.days)
        self.body.addLayout(bar)
        self.search.textChanged.connect(lambda _t: self.refresh(reset=True))

        card = Card(pad=8)
        self.list = AutoList()
        self.list.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.list.itemDoubleClicked.connect(self._open)
        card.add(self.list)
        self.empty = EmptyState("activity", "Nothing here yet",
                                "Posts, lives, guests, profile changes and alerts will show up in this timeline.")
        card.add(self.empty)
        self.more = button("Load more", "chevron-right", "ghost", "Show older events")
        self.more.clicked.connect(self._more)
        card.add(self.more)
        self.count = label("", "small")
        card.add(self.count)
        self.body.addWidget(card)
        self.body.addStretch(1)
        self.limit = self.PAGE
        self._sig = None

    def _fit(self):
        """Wrapped labels only know their height once they know their width."""
        width = max(300, self.list.viewport().width())
        for i in range(self.list.count()):
            it = self.list.item(i)
            w = self.list.itemWidget(it)
            if w is not None:
                h = w.layout().totalHeightForWidth(width) if w.layout().hasHeightForWidth() else w.sizeHint().height()
                it.setSizeHint(QSize(width, max(52, h)))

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

    def _open(self, it: QListWidgetItem):
        url = it.data(Qt.UserRole)
        if url:
            self.win.open_url(url)

    def refresh(self, reset: bool = False):
        if reset:
            self.limit = self.PAGE
        accs = self.db.accounts()
        ids = [None] + [a["id"] for a in accs]
        if [self.acc.itemData(i) for i in range(self.acc.count())] != ids:
            cur = self.acc.currentData()
            self.acc.blockSignals(True)
            self.acc.clear()
            self.acc.addItem("All accounts", None)
            for a in accs:
                self.acc.addItem(f"@{a['handle']}", a["id"])
            if cur in ids:
                self.acc.setCurrentIndex(ids.index(cur))
            self.acc.blockSignals(False)
        d = self.days.currentData() or 0
        since = time.time() - d * 86400 if d else 0
        evs = self.db.events(kinds_for(self.cat.value()), self.acc.currentData(), self.search.text().strip(), since,
                             self.limit + 1)
        sig = (tuple(e["id"] for e in evs[:50]), len(evs), self.limit)
        if sig == self._sig and not reset:
            return
        self._sig = sig
        sb = self.list.verticalScrollBar().value()
        self.list.clear()
        for e in evs[: self.limit]:
            it = QListWidgetItem()
            it.setData(Qt.UserRole, e["url"])
            w = EventRow(dict(e))
            if e["url"]:
                it.setToolTip("Double-click to open " + e["url"])
            self.list.addItem(it)
            self.list.setItemWidget(it, w)
        self._fit()
        self.list.verticalScrollBar().setValue(sb)
        self.empty.setVisible(not evs)
        self.list.setVisible(bool(evs))
        self.more.setVisible(len(evs) > self.limit)
        self.count.setText(f"Showing {min(len(evs), self.limit)} event{'s' if len(evs) != 1 else ''}" if evs else "")
