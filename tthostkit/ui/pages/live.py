"""Live: every watched account on the left (live ones first, then offline). On the right, the
stream of someone who is on now, and for anyone their past lives with replay, numbers,
gifts and people."""
from __future__ import annotations

import time

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QListWidget, QListWidgetItem, QStackedWidget,
                               QVBoxLayout, QWidget)

from ... import hostdata, replay
from ... import insights as ins
from ...logic import human_ago, human_count, human_duration, who
from ...recorder import safe_name
from .. import theme
from ..viewer import LiveViewer
from ..widgets import (Split, Avatar, Card, CardHeader, ElideLabel, EmptyState, FlowLayout, Pill, SearchBox, Segmented,
                       button, flatten, label)
from .base import Page
from .insights import fill, make_table
from .pastlive import BroadcastView, scrolling

HEADER = Qt.UserRole + 7  # marks the "LIVE NOW" / "OFFLINE" rows of the list


class LiveRow(QWidget):
    def __init__(self, a: dict, connected: bool, recording: bool, viewers: int | None):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(6, 1, 8, 1)
        h.setSpacing(8)
        av = Avatar(24, dense=True)
        av.set(a.get("avatar_path"), a["handle"], True, a.get("nickname") or a["handle"])
        h.addWidget(av)
        v = QVBoxLayout()
        v.setSpacing(0)
        v.addWidget(ElideLabel(flatten(a.get("nickname") or a["handle"])[:40], "h3", Qt.ElideRight))
        sub = f"@{a['handle']} · {human_duration(time.time() - (a.get('live_since') or time.time()))}"
        if viewers:
            sub += f" · {human_count(viewers)} watching"
        v.addWidget(ElideLabel(sub, "small", Qt.ElideRight))
        h.addLayout(v, 1)
        if recording:
            h.addWidget(Pill("REC", "live", dot=True))
        elif connected:
            h.addWidget(Pill("connected", "accent"))


class OfflineRow(QWidget):
    def __init__(self, a: dict, info: dict | None):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(6, 1, 8, 1)
        h.setSpacing(8)
        av = Avatar(24, dense=True)
        av.set(a.get("avatar_path"), a["handle"], False, a.get("nickname") or a["handle"])
        h.addWidget(av)
        v = QVBoxLayout()
        v.setSpacing(0)
        v.addWidget(ElideLabel(flatten(a.get("nickname") or a["handle"])[:40], "h3", Qt.ElideRight))
        if info:
            sub = f"last live {human_ago(time.time() - info['last'])} · {info['count']} saved"
        else:
            sub = f"@{a['handle']} · no lives saved yet"
        v.addWidget(ElideLabel(sub, "small", Qt.ElideRight))
        h.addLayout(v, 1)


class AccountPane(QWidget):
    """Everything about one account on the Live page."""

    def __init__(self, page: "LivePage", acc: dict):
        super().__init__()
        self.page, self.win, self.acc = page, page.win, acc
        self.handle = acc["handle"]
        self.viewer: LiveViewer | None = None
        self.view: BroadcastView | None = None
        self.blist: list[dict] = []
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(12)
        head = FlowLayout(spacing=12)
        av = Avatar(40)
        av.set(acc.get("avatar_path"), acc["handle"], bool(acc["is_live"]), acc.get("nickname") or acc["handle"])
        head.addWidget(av)
        nm = label(who(acc.get("nickname"), acc["handle"]), "h2")
        nm.setTextFormat(Qt.PlainText)
        nm.setMinimumHeight(40)
        head.addWidget(nm)
        self.pill = Pill(dot=True)
        head.addWidget(self.pill)
        self.mode = Segmented([("watch", "Watch live"), ("past", "Past lives")], "watch")
        self.mode.changed.connect(self.show_mode)
        self.mode.setVisible(bool(acc["is_live"]))
        head.addWidget(self.mode)
        prof = button("Profile", "user", "ghost", "Open their TikTok profile in the in-app browser")
        prof.clicked.connect(lambda: self.win.browse(self.handle))
        head.addWidget(prof)
        v.addLayout(head)
        self.stack = QStackedWidget()
        v.addWidget(self.stack, 1)
        self.past = self._build_past()
        self.stack.addWidget(self.past)
        self.pill.set("LIVE" if acc["is_live"] else "Offline", "live" if acc["is_live"] else "neutral")
        self.show_mode("watch" if acc["is_live"] else "past")

    def _build_past(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 6, 0)
        v.setSpacing(12)
        c = Card()
        self.past_head = CardHeader("Past lives", "clock", "Click one to replay it with its chat, gifts and numbers")
        c.add(self.past_head)
        self.table = make_table(["When", "Length", "Peak viewers", "Comments", "Diamonds", "Recording"])
        self.table.setCursor(Qt.PointingHandCursor)
        self.table.on_click(lambda r, _c: self.open_broadcast(r))
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._past_menu)
        self.table.setToolTip("Click to replay. Right-click for numbers, gifts, people, exports and the recording.")
        c.add(self.table)
        self.past_empty = EmptyState("clock", "No lives saved yet",
                                     "When this account goes live and the app connects, the live is saved here with "
                                     "its chat and gifts. Turn on auto-record in Settings → Live to keep the video too.",
                                     compact=True)
        c.add(self.past_empty)
        v.addWidget(c)
        v.addStretch(1)
        self.fill_past()
        return scrolling(w)

    def _past_menu(self, pos) -> None:
        r = self.table.src(self.table.rowAt(pos.y()))
        if 0 <= r < len(self.blist):
            from ..dive import broadcast_menu
            broadcast_menu(self.win, self.table, self.blist[r], self.table.viewport().mapToGlobal(pos))

    def fill_past(self) -> None:
        self.blist = hostdata.grouped(self.page.db, self.acc["id"])[:80]
        folder = self.page.engine.dp.recordings / safe_name(self.handle)
        rows = []
        for b in self.blist:
            end = time.time() if b["open"] else b["end"]
            recs = replay.find_recordings(folder, b["start"], end, b.get("recordings", []))
            rows.append([time.strftime("%a %d %b %Y, %H:%M", time.localtime(b["start"]))
                         + ("  · on now" if b["open"] and self.acc["is_live"] else ""),
                         human_duration(end - b["start"]), f"{b['peak_viewers']:,}" if b["peak_viewers"] else "–",
                         f"{b['comments']:,}", f"{b['diamonds']:,}",
                         (f"{len(recs)} file{'s' if len(recs) != 1 else ''}" if recs else "chat only")])
        from .insights import rows_that_fit
        fill(self.table, rows, max_rows=rows_that_fit(self, 300))  # as many as the window has room for
        self.table.setVisible(bool(rows))
        self.past_empty.setVisible(not rows)
        n = len(self.blist)
        self.past_head.sub.setText(f"{n} saved · click one to replay it with its chat, gifts and numbers" if n else "")

    def show_mode(self, key: str) -> None:
        if key == "watch" and self.acc["is_live"]:
            if self.viewer is None:
                self.viewer = LiveViewer(self.win, self.handle)
                self.viewer.close_btn.clicked.connect(self.close_viewer)
                self.stack.addWidget(self.viewer)
            self.mode.set("watch")
            self.stack.setCurrentWidget(self.viewer)
        else:
            self.mode.set("past")
            self.stack.setCurrentWidget(self.view if self.view is not None else self.past)

    def close_viewer(self) -> None:
        """Stop watching (and disconnect unless the app keeps the room open for alerts or recording)."""
        v, self.viewer = self.viewer, None
        if v is None:
            return
        v.shutdown()
        if v.handle not in self.page.engine.recorders:
            acc = self.page.db.account(handle=v.handle)
            if not acc or not self.page.settings.get("live.auto_connect", acc.get("overrides")):
                self.page.engine.disconnect_live(v.handle)
        self.stack.removeWidget(v)
        v.deleteLater()
        self.show_mode("past")

    def open_broadcast(self, row: int, tab: str = "replay") -> None:
        if not (0 <= row < len(self.blist)):
            return
        self._drop_view()
        self.view = BroadcastView(self.page, self.acc, self.blist[row], self.back)
        self.stack.addWidget(self.view)
        self.mode.set("past")
        self.stack.setCurrentWidget(self.view)
        if tab != "replay":
            self.view.show_tab(tab)

    def back(self) -> None:
        self._drop_view()
        self.fill_past()
        self.stack.setCurrentWidget(self.past)

    def _drop_view(self) -> None:
        v, self.view = self.view, None
        if v is not None:
            v.shutdown()
            self.stack.removeWidget(v)
            v.deleteLater()

    def shutdown(self) -> None:
        self._drop_view()
        if self.viewer is not None:
            self.viewer.shutdown()


class LivePage(Page):
    def __init__(self, win):
        self.search = SearchBox("Search accounts")
        super().__init__(win, "Live", "Watch who is on now, and replay past lives with chat, gifts and numbers",
                         [self.search], scroll=False)
        self.search.textChanged.connect(lambda _t: self.refresh(force=True))
        h = Split("live", need=640, stacked_first=170)  # the list moves above the live when the window is narrow
        lc = Card(pad=10, spacing=6)
        self.people = QListWidget()
        self.people.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.people.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.people.setSpacing(1)
        self.people.currentItemChanged.connect(self._picked)
        self.people.setContextMenuPolicy(Qt.CustomContextMenu)
        self.people.customContextMenuRequested.connect(self._people_menu)
        self.people.setToolTip("Right-click an account for every way in")
        lc.add(self.people, 1)
        self.none = EmptyState("users", "No accounts yet", "Add an account on the Accounts page to see it here.",
                               compact=True)
        lc.add(self.none)
        lc.setMinimumWidth(200)
        lc.setMaximumWidth(560)
        h.addWidget(lc)
        self.stack = QStackedWidget()
        card = Card()
        card.add(EmptyState("video", "Pick an account",
                            "Choose someone on the left. If they are live you can watch with chat, gifts and guests; "
                            "for anyone you can replay their past lives.", compact=True))
        card.setMinimumHeight(230)
        self.placeholder = QWidget()  # card sized to its content; no tall empty box
        pv = QVBoxLayout(self.placeholder)
        pv.setContentsMargins(0, 0, 0, 0)
        pv.addWidget(card)
        pv.addStretch(1)
        self.stack.addWidget(self.placeholder)
        h.addWidget(self.stack)
        h.setStretchFactor(1, 1)
        h.setSizes([300, 1000])
        self.body.addWidget(h, 1)
        self.pane: AccountPane | None = None
        self.selected: int | None = None
        self._filling = False

    @property
    def viewer(self) -> LiveViewer | None:
        """The live viewer of the selected account (kept for callers of the earlier page)."""
        return self.pane.viewer if self.pane else None

    def open_supporter(self, user: dict) -> None:
        """Supporter history for someone in a table here (asked for by the right-click menu)."""
        if self.pane is None:
            return
        ip = self.win.page("insights")
        ip.refresh(force=True)
        i = ip.acc.findData(self.pane.acc["id"])
        if i >= 0:
            ip.acc.setCurrentIndex(i)
            ip.open_supporter(user)

    def open_gifter(self, user: dict) -> None:
        """Gifter profile from a table here; opens on the live being looked at, if any."""
        if self.pane is None:
            return
        from ..gifter import open_gifter
        key = self.pane.view.b["key"] if self.pane.view is not None else None
        open_gifter(self.win, self.pane.acc, user, key)

    def open_handle(self, handle: str) -> None:
        """Show this account, on its stream when it is live (used by Watch buttons and alerts)."""
        acc = self.db.account(handle=handle)
        if not acc:
            return
        if self.search.text():
            self.search.clear()
        self.select(acc["id"], mode="watch")

    def open_past(self, account_id: int, key: str | None = None, tab: str = "replay") -> None:
        """Show an account's past lives, or one of them (by broadcast key) on the given tab."""
        self.select(account_id, mode="past")
        if self.pane is not None and key:
            row = next((i for i, b in enumerate(self.pane.blist) if b["key"] == key), -1)
            self.pane.open_broadcast(row, tab)

    def select(self, account_id: int, mode: str | None = None) -> None:
        acc = self.db.account(account_id)
        if not acc:
            return
        if self.pane is None or self.pane.acc["id"] != account_id or bool(self.pane.acc["is_live"]) != bool(acc["is_live"]):
            self._drop_pane()
            self.pane = AccountPane(self, acc)
            self.stack.addWidget(self.pane)
        self.selected = account_id
        self.stack.setCurrentWidget(self.pane)
        if mode:
            self.pane.show_mode(mode)
        self.refresh(force=True)

    def _drop_pane(self) -> None:
        p, self.pane = self.pane, None
        if p is not None:
            p.shutdown()
            self.stack.removeWidget(p)
            p.deleteLater()

    def _picked(self, cur, _prev) -> None:
        if self._filling or cur is None or cur.data(HEADER):
            return
        aid = cur.data(Qt.UserRole)
        if aid is not None and aid != self.selected:
            self.select(aid)

    def _people_menu(self, pos) -> None:
        it = self.people.itemAt(pos)
        if it is not None and not it.data(HEADER):
            from ..dive import account_menu
            account_menu(self.win, self.people, self.db.account(it.data(Qt.UserRole)),
                         self.people.viewport().mapToGlobal(pos))

    def _header(self, text: str) -> None:
        it = QListWidgetItem(text)
        it.setData(HEADER, True)
        it.setFlags(Qt.NoItemFlags)
        f = QFont()
        f.setBold(True)
        f.setPointSizeF(max(7.5, f.pointSizeF() - 1.5))
        it.setFont(f)
        it.setForeground(QColor(theme.current().muted))
        it.setSizeHint(QSize(100, 22))
        self.people.addItem(it)

    def refresh(self, force: bool = False) -> None:
        sig = (self.selected, self.search.text(),
               tuple((h, s.stats.viewers // 5, s.connected) for h, s in self.engine.sessions.items()))
        if self.unchanged(sig) and not force:
            return
        q = self.search.text().strip().lower().lstrip("@")
        accs = [a for a in self.db.accounts()
                if not q or q in a["handle"].lower() or q in (a.get("nickname") or "").lower()]
        info: dict[int, dict] = {}
        live_now = {a["id"]: a.get("room_id") or "" for a in accs if a["is_live"]}   # only these can have a live in progress
        for b in ins.group_broadcasts(self.db.sessions(3000), live=live_now):
            d = info.setdefault(b["account_id"], {"count": 0, "last": 0.0})
            d["count"] += 1
            d["last"] = max(d["last"], b["end"] or b["start"])
        live = [a for a in accs if a["is_live"]]
        off = sorted((a for a in accs if not a["is_live"]), key=lambda a: -(info.get(a["id"], {}).get("last") or 0))
        self._filling = True
        try:
            bar = self.people.verticalScrollBar().value()
            self.people.clear()
            for title, group in ((f"LIVE NOW · {len(live)}", live), (f"OFFLINE · {len(off)}", off)):
                if not group:
                    continue
                self._header(title)
                for a in group:
                    it = QListWidgetItem()
                    it.setData(Qt.UserRole, a["id"])
                    if a["is_live"]:
                        s = self.engine.sessions.get(a["handle"])
                        w = LiveRow(a, bool(s and s.connected), a["handle"] in self.engine.recorders,
                                    s.stats.viewers if s and s.connected else None)
                    else:
                        w = OfflineRow(a, info.get(a["id"]))
                    it.setSizeHint(QSize(100, w.sizeHint().height()))
                    self.people.addItem(it)
                    self.people.setItemWidget(it, w)
                    if a["id"] == self.selected:
                        self.people.setCurrentItem(it)
            self.people.verticalScrollBar().setValue(bar)
        finally:
            self._filling = False
        self.none.setVisible(not accs)
        self.people.setVisible(bool(accs))
        # the selected account went live or ended: rebuild its pane so the right tabs show
        if self.pane is not None:
            now = self.db.account(self.pane.acc["id"])
            if now is None:
                self._drop_pane()
                self.selected = None
                self.stack.setCurrentWidget(self.placeholder)
            elif bool(now["is_live"]) != bool(self.pane.acc["is_live"]) and self.pane.view is None:
                self.select(now["id"])

    def shutdown(self) -> None:
        if self.pane is not None:
            self.pane.shutdown()
