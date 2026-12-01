from __future__ import annotations

import time

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QGridLayout, QHBoxLayout, QVBoxLayout, QWidget

from ...logic import human_ago, human_count, human_duration
from ..rows import EventRow
from ..widgets import (Split, add_account, TileLayout, reflow_row, AreaChart, Avatar, Card, CardHeader, EmptyState, Segmented, StatCard, button, flatten, hsep,
                       label)
from ..dive import account_menu, event_menu, on_right_click
from .base import Page


def greeting() -> str:
    h = time.localtime().tm_hour
    return "Good morning" if h < 12 else "Good afternoon" if h < 18 else "Good evening"


class LiveTile(QWidget):
    def __init__(self, page, a: dict):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(4, 2, 4, 2)
        h.setSpacing(10)
        av = Avatar(30)
        av.set(a.get("avatar_path"), a["handle"], True, a.get("nickname") or a["handle"])
        h.addWidget(av)
        v = QVBoxLayout()
        v.setSpacing(1)
        n = label(flatten(a.get("nickname") or a["handle"])[:40], "h3")
        n.setTextFormat(Qt.PlainText)
        v.addWidget(n)
        dur = human_duration(time.time() - (a.get("live_since") or time.time()))
        sess = page.engine.sessions.get(a["handle"])
        extra = ""
        if sess and sess.connected:
            extra = f" · {sess.stats.viewers:,} watching"
        t = label(f"@{a['handle']} · live {dur}{extra}", "small")
        v.addWidget(t)
        if a.get("live_title"):
            tt = label(flatten(a["live_title"])[:70], "muted")
            tt.setTextFormat(Qt.PlainText)
            v.addWidget(tt)
        h.addLayout(v, 1)
        if a["handle"] in page.engine.recorders:
            h.addWidget(label("● REC", "small"))
        b = button("Watch", "play", "live", "Open this live with chat, gifts and guests")
        b.clicked.connect(lambda: page.win.watch(a["handle"]))
        h.addWidget(b)


class DashboardPage(Page):
    def __init__(self, win):
        self.check_btn = button("Check all", "refresh-cw", "primary", "Check every account now (F5)")
        add = button("Add account", "user-plus", "", "Watch a new public TikTok account")
        super().__init__(win, greeting(), "", [add, self.check_btn], scroll=False)  # everything fits the window: no page scroll
        self.check_btn.clicked.connect(lambda: (self.engine.check_now(), self.win.toast("Checking all accounts…")))
        add.clicked.connect(lambda: (self.win.go("accounts"), self.win.page("accounts").add_dialog()))

        grid = TileLayout(min_width=170, spacing=10, max_cols=4)  # 4 across, 2 x 2 when narrow
        self.s_acc = StatCard("users", "Accounts watched", "accent", inline=True)
        self.s_live = StatCard("radio", "Live right now", "live", inline=True)
        self.s_posts = StatCard("film", "New posts · 7 days", "info", inline=True)
        self.s_events = StatCard("activity", "Events · 24 hours", "success", inline=True)
        for i, c in enumerate((self.s_acc, self.s_live, self.s_posts, self.s_events)):
            grid.addWidget(c)
        self.body.addLayout(grid)

        cols_host = cols = Split("dashboard", need=820)  # side by side, stacked when narrow
        left_host = QWidget()
        left = QVBoxLayout(left_host)
        left.setContentsMargins(0, 0, 0, 0)
        left.setSpacing(10)
        self.live_card = Card()
        self.live_card.add(CardHeader("Live now", "radio"))
        self.live_box = QVBoxLayout()
        self.live_box.setSpacing(2)
        self.live_card.add(self.live_box)
        left.addWidget(self.live_card)

        self.chart_card = Card()
        self.acc_combo = QComboBox()
        self.acc_combo.setMinimumWidth(180)
        self.acc_combo.currentIndexChanged.connect(self._chart)
        self.range = Segmented([("1", "24h"), ("7", "7d"), ("30", "30d"), ("0", "All")], "7")
        self.range.changed.connect(lambda _k: self._chart())
        self.chart_card.add(CardHeader("Follower trend", "trending-up", "", [self.range, self.acc_combo]))
        self.chart_delta = label("", "muted")
        self.chart_card.add(self.chart_delta)
        self.chart = AreaChart()
        self.chart.setMinimumHeight(110)  # it takes the height that is left, however short the window
        self.chart_card.add(self.chart, 1)
        left.addWidget(self.chart_card, 1)
        cols.addWidget(left_host)

        self.act_card = Card()
        allb = button("View all", "chevron-right", "ghost", "Open the full Activity timeline")
        allb.clicked.connect(lambda: self.win.go("activity"))
        self.act_card.add(CardHeader("Recent activity", "activity", "", [allb]))
        from PySide6.QtWidgets import QScrollArea
        inner = QWidget()
        self.act_box = QVBoxLayout(inner)
        self.act_box.setContentsMargins(0, 0, 0, 0)
        self.act_box.setSpacing(0)
        sa = QScrollArea()  # the list scrolls inside its card, so the page itself never does
        sa.setWidgetResizable(True)
        sa.setFrameShape(QScrollArea.NoFrame)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sa.setWidget(inner)
        self.act_card.add(sa, 1)
        cols.addWidget(self.act_card)
        cols.setStretchFactor(0, 3)
        cols.setStretchFactor(1, 2)
        cols.setSizes([600, 400])
        self.body.addWidget(cols_host, 1)
        self._acc_ids: list[int] = []

    def _clear(self, lay):
        while lay.count():
            it = lay.takeAt(0)
            if it.widget():
                it.widget().hide()
                it.widget().deleteLater()

    def refresh(self):
        if self.unchanged(()):
            return
        self.header.title.setText(greeting())
        accs = self.db.accounts()
        enabled = [a for a in accs if a["enabled"]]
        live = [a for a in enabled if a["is_live"]]
        n_posts = self.db.one("SELECT COUNT(*) n FROM posts WHERE baseline=0 AND seen_ts>=?",
                              (time.time() - 7 * 86400,))["n"]
        n_ev = self.db.count_events(time.time() - 86400)
        self.s_acc.set(len(enabled), f"{len(accs) - len(enabled)} paused" if len(accs) != len(enabled) else "")
        self.s_live.set(len(live), "recording " + str(len(self.engine.recorders)) if self.engine.recorders else "")
        self.s_posts.set(n_posts)
        self.s_events.set(n_ev)
        st = self.engine.state()
        last = max([a.get("last_live_ts") or 0 for a in enabled] or [0])
        sub = {"paused": "Monitoring is paused.", "offline": "TikTok is unreachable right now - check that NordVPN is connected."}.get(st)
        if not sub:
            sub = (f"Watching {len(enabled)} account{'s' if len(enabled) != 1 else ''}"
                   + (f" · last check {human_ago(time.time() - last)}" if last else "")
                   + (f" · {len(live)} live now" if live else ""))
        self.header.subtitle.setText(sub)

        self._clear(self.live_box)
        if live:
            for i, a in enumerate(live):
                if i:
                    self.live_box.addWidget(hsep())
                tile = LiveTile(self, a)
                on_right_click(tile, lambda gp, a=a, tile=tile: account_menu(self.win, tile, a, gp))
                tile.setToolTip("Right-click for every way in")
                self.live_box.addWidget(tile)
        else:
            self.live_box.addWidget(EmptyState("radio", "Nobody is live right now",
                                               "You'll get an alert the moment a watched account starts streaming.",
                                               compact=True))

        ids = [a["id"] for a in accs]
        if ids != self._acc_ids:
            cur = self.acc_combo.currentData()
            self.acc_combo.blockSignals(True)
            self.acc_combo.clear()
            for a in accs:
                add_account(self.acc_combo, a)
            if cur in ids:
                self.acc_combo.setCurrentIndex(ids.index(cur))
            self.acc_combo.blockSignals(False)
            self._acc_ids = ids
        self.chart_card.setVisible(bool(accs))
        self._chart()

        self._clear(self.act_box)
        evs = self.db.events(limit=60)
        if not evs:
            if not accs:
                b = button("Add your first account", "user-plus", "primary", "Paste an @username or profile link to start")
                b.clicked.connect(lambda: (self.win.go("accounts"), self.win.page("accounts").add_dialog()))
                self.act_box.addWidget(EmptyState("users", "Start watching", "Add a public TikTok account to begin. "
                                                  "No login needed.", b))
            else:
                self.act_box.addWidget(EmptyState("activity", "No activity yet", "Changes, posts and lives appear here.",
                                                  compact=True))
        for e in evs:
            row = EventRow(dict(e), compact=True)
            on_right_click(row, lambda gp, row=row: event_menu(self.win, row, row.ev, gp))
            self.act_box.addWidget(row)
        self.act_box.addStretch(1)

    def _chart(self):
        aid = self.acc_combo.currentData()
        if not aid:
            self.chart.set_points([])
            return
        days = int(self.range.value() or 7)
        since = time.time() - days * 86400 if days else 0
        rows = self.db.history(aid, since)
        pts = [(r["ts"], r["followers"]) for r in rows if r["followers"] is not None]
        self.chart.set_points(pts)
        if len(pts) >= 2:
            d = pts[-1][1] - pts[0][1]
            sign = "+" if d >= 0 else ""
            self.chart_delta.setText(f"{human_count(int(pts[-1][1]))} followers · {sign}{int(d):,} in this range")
        elif pts:
            self.chart_delta.setText(f"{human_count(int(pts[-1][1]))} followers")
        else:
            self.chart_delta.setText("")
