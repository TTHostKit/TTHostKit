from __future__ import annotations

import time

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (QHBoxLayout, QListWidget, QListWidgetItem, QStackedWidget, QVBoxLayout, QWidget)

from ...logic import human_ago, human_count, human_duration
from ..viewer import LiveViewer
from ..widgets import AutoList, Avatar, Card, CardHeader, EmptyState, Pill, button, flatten, hsep, label
from .base import Page


class LiveRow(QWidget):
    def __init__(self, a: dict, connected: bool, recording: bool, viewers: int | None):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(6, 2, 8, 2)
        h.setSpacing(10)
        av = Avatar(32)
        av.set(a.get("avatar_path"), a["handle"], True, a.get("nickname") or a["handle"])
        h.addWidget(av)
        v = QVBoxLayout()
        v.setSpacing(0)
        n = label(flatten(a.get("nickname") or a["handle"])[:28], "h3")
        n.setTextFormat(Qt.PlainText)
        v.addWidget(n)
        sub = f"@{a['handle']} · {human_duration(time.time() - (a.get('live_since') or time.time()))}"
        if viewers:
            sub += f" · {human_count(viewers)} watching"
        v.addWidget(label(sub, "small"))
        h.addLayout(v, 1)
        if recording:
            h.addWidget(Pill("REC", "live", dot=True))
        elif connected:
            h.addWidget(Pill("connected", "accent"))


class LivePage(Page):
    def __init__(self, win):
        super().__init__(win, "Live", "Streams with chat, gifts and guests", scroll=False)
        h = QHBoxLayout()
        h.setSpacing(16)
        left = QVBoxLayout()
        left.setSpacing(16)
        lc = Card(pad=12)
        lc.add(CardHeader("Live now", "radio"))
        self.live_list = AutoList()
        self.live_list.itemClicked.connect(lambda it: self.open_handle(it.data(Qt.UserRole)))
        lc.add(self.live_list)
        self.live_empty = EmptyState("radio", "Nobody is live", "Watched accounts appear here when they go live.",
                                     compact=True)
        lc.add(self.live_empty)
        left.addWidget(lc)
        hc = Card(pad=12)
        hc.add(CardHeader("Recent lives", "clock"))
        self.hist = AutoList()
        self.hist.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.hist.setTextElideMode(Qt.ElideRight)
        self.hist.itemDoubleClicked.connect(lambda _it: self.win.go("insights"))
        hc.add(self.hist)
        self.hist_empty = label("Past live sessions you connected to are listed here.", "small", wrap=True)
        hc.add(self.hist_empty)
        left.addWidget(hc)
        left.addStretch(1)
        lw = QWidget()
        lw.setLayout(left)
        lw.setFixedWidth(320)
        h.addWidget(lw)

        self.stack = QStackedWidget()
        card = Card()
        card.add(EmptyState("video", "Pick a live stream",
                            "Choose someone who is live on the left to watch with chat, gifts, viewers and guests.",
                            compact=True))
        card.setMinimumHeight(230)
        self.placeholder = QWidget()  # card sized to its content; no tall empty box
        pv = QVBoxLayout(self.placeholder)
        pv.setContentsMargins(0, 0, 0, 0)
        pv.addWidget(card)
        pv.addStretch(1)
        self.stack.addWidget(self.placeholder)
        h.addWidget(self.stack, 1)
        self.body.addLayout(h, 1)
        self.viewer: LiveViewer | None = None

    def open_handle(self, handle: str):
        if self.viewer and self.viewer.handle == handle:
            self.stack.setCurrentWidget(self.viewer)
            return
        self._close_viewer(disconnect=False)
        self.viewer = LiveViewer(self.win, handle)
        self.viewer.close_btn.clicked.connect(lambda: self._close_viewer(disconnect=True))
        self.stack.addWidget(self.viewer)
        self.stack.setCurrentWidget(self.viewer)
        self.refresh()

    def _close_viewer(self, disconnect: bool):
        v = self.viewer
        if not v:
            return
        self.viewer = None
        v.shutdown()
        if disconnect and v.handle not in self.engine.recorders:
            acc = self.db.account(handle=v.handle)
            if not acc or not self.settings.get("live.auto_connect", acc.get("overrides")):
                self.engine.disconnect_live(v.handle)
        self.stack.removeWidget(v)
        v.deleteLater()
        self.stack.setCurrentWidget(self.placeholder)

    def refresh(self):
        if self.unchanged((self.viewer.handle if self.viewer else None, tuple((h, s.stats.viewers // 5) for h, s in self.engine.sessions.items()))):
            return
        live = [a for a in self.db.accounts() if a["is_live"]]
        self.live_list.clear()
        for a in live:
            s = self.engine.sessions.get(a["handle"])
            it = QListWidgetItem()
            it.setData(Qt.UserRole, a["handle"])
            w = LiveRow(a, bool(s and s.connected), a["handle"] in self.engine.recorders,
                        s.stats.viewers if s and s.connected else None)
            it.setSizeHint(QSize(100, w.sizeHint().height()))
            self.live_list.addItem(it)
            self.live_list.setItemWidget(it, w)
            if self.viewer and self.viewer.handle == a["handle"]:
                it.setSelected(True)
        self.live_empty.setVisible(not live)
        self.live_list.setVisible(bool(live))
        from ... import insights as ins
        rows = ins.group_broadcasts(self.db.sessions(400))[:20]  # reconnects to one room are one broadcast
        self.hist.clear()
        for r in rows:
            end = time.time() if r["open"] else r["end"]
            txt = (f"@{r['handle']}  ·  {human_ago(time.time() - r['start'])}  ·  {human_duration(end - r['start'])}"
                   f"\npeak {r['peak_viewers']:,} viewers · {r['diamonds']:,} diamonds")
            it = QListWidgetItem(txt)
            it.setToolTip("Double-click for the full report in Insights")
            self.hist.addItem(it)
        self.hist_empty.setVisible(not rows)

    def shutdown(self):
        if self.viewer:
            self.viewer.shutdown()
