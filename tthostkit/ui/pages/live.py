"""Live: every watched account on the left (live ones first, then offline). On the right, the
stream of someone who is on now, and for anyone their past lives with replay, numbers,
gifts and people. With nobody chosen, a live that is on opens by itself; when nobody is live the
right side lists the latest saved lives of every account, one click from a replay."""
from __future__ import annotations

import time

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics
from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QStackedWidget,
                               QVBoxLayout, QWidget)

from ... import hostdata, replay
from ... import insights as ins
from ...logic import human_ago, human_count, human_duration, pinned_ids, who
from ...recorder import safe_name
from .. import icons, theme
from ..livetools import checklist_button
from ..viewer import LiveViewer
from ..widgets import (Split, Avatar, Card, CardHeader, ElideLabel, EmptyState, FlowLayout, Pill, SearchBox, Segmented,
                       button, flatten, label, sync_rows)
from .base import Page
from .insights import fill, make_table
from .pastlive import BroadcastView, scrolling
from ... import i18n
from ...i18n import tr, ntr

HEADER = Qt.UserRole + 7  # marks the "LIVE NOW" / "OFFLINE" rows of the list


def pin_mark() -> QLabel:
    """The small pin beside a pinned account's name."""
    m = QLabel()
    m.setPixmap(icons.pixmap("pin", theme.current().muted, 12))
    m.setFixedSize(14, 14)
    m.setToolTip(tr("Pinned: stays at the top of every list of accounts"))
    return m


class LiveRow(QWidget):
    def __init__(self, a: dict, connected: bool, recording: bool, viewers: int | None, pinned: bool = False):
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
        parts = [i18n.isolate(f"@{a['handle']}"), human_duration(time.time() - (a.get('live_since') or time.time()))]
        if viewers:
            parts.append(tr("{n} watching", n=human_count(viewers)))   # i18n: {n} people are watching the live
        v.addWidget(ElideLabel(" · ".join(parts), "small", Qt.ElideRight))
        h.addLayout(v, 1)
        if pinned:
            h.addWidget(pin_mark())
        if recording:
            h.addWidget(Pill(tr("REC"), "live", dot=True))   # i18n: short for "recording", on a live that is being recorded
        elif connected:
            h.addWidget(Pill(tr("connected"), "accent"))     # i18n: a badge: the app is reading this live's chat and gifts


class OfflineRow(QWidget):
    def __init__(self, a: dict, info: dict | None, pinned: bool = False):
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
            # i18n: {ago} is "3 h ago"; {count} lives of this account are saved
            sub = tr("last live {ago} · {count} saved", ago=human_ago(time.time() - info['last']), count=info['count'])
        else:
            sub = tr("@{handle} · no lives saved yet", handle=a['handle'])
        v.addWidget(ElideLabel(sub, "small", Qt.ElideRight))
        h.addLayout(v, 1)
        if pinned:
            h.addWidget(pin_mark())


class IdlePanel(QWidget):
    """What the right side shows while no account is chosen: who is on (or that nobody is), and the latest
    saved lives of every account, each one click from its replay."""

    def __init__(self, page: "LivePage"):
        super().__init__()
        self.page = page
        self.rows: list[dict] = []
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 6, 0)
        v.setSpacing(12)
        top = Card(pad=16)
        th = QHBoxLayout()
        th.setSpacing(12)
        t = theme.current()
        ic = QLabel()
        ic.setFixedSize(40, 40)
        ic.setAlignment(Qt.AlignCenter)
        ic.setStyleSheet(f"background: {t.accent_soft}; border-radius: 20px;")
        ic.setPixmap(icons.pixmap("radio", t.accent if not t.dark else "#B9B0FF", 20))
        th.addWidget(ic, 0, Qt.AlignTop)
        tv = QVBoxLayout()
        tv.setSpacing(3)
        self.title = label(tr("Nobody is live right now"), "h2")
        self.text = label("", "muted", wrap=True)
        tv.addWidget(self.title)
        tv.addWidget(self.text)
        th.addLayout(tv, 1)
        top.add(th)
        v.addWidget(top)
        c = Card()
        self.card = c
        self.head = CardHeader(tr("Latest lives"), "clock", tr("Every account, newest first"))
        c.add(self.head)
        self.table = make_table([tr("Account"), tr("When"), tr("Length"), tr("Viewers"), tr("Diamonds")])
        self.table.setCursor(Qt.PointingHandCursor)
        self.table.setAccessibleName(tr("Latest lives"))
        self.table.setToolTip(tr("Click a live to replay it with its chat, gifts and numbers. The three dots at the end of a row open more."))
        self.table.on_click(lambda r, _c: self._open(r))
        self.table.cellActivated.connect(lambda r, _c: self._open(self.table.src(r)))  # Enter on the chosen row
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._menu)
        c.add(self.table)
        add = button(tr("Add account"), "user-plus", "primary", tr("Watch a public TikTok account - paste an @username or profile link"))
        add.setAccessibleName(tr("Add account"))
        add.clicked.connect(self._add)
        self.no_accounts = EmptyState("users", tr("Nobody to watch yet"),
                                      tr("Add a public TikTok account. When it goes live, the live opens here with its chat, "
                                      "gifts and guests, and every live is saved so you can replay it later."), add, compact=True)
        c.add(self.no_accounts)
        self.no_lives = EmptyState("clock", tr("No lives saved yet"),
                                   tr("The first live of an account you watch is saved here with its chat and gifts, ready to "
                                   "replay. Turn on auto-record in Settings → Live to keep the video too."), compact=True)
        c.add(self.no_lives)
        v.addWidget(c)
        v.addStretch(1)

    def _add(self) -> None:
        self.page.win.go("accounts")
        self.page.win.page("accounts").add_dialog()

    def _open(self, row: int) -> None:
        if 0 <= row < len(self.rows):
            b = self.rows[row]
            self.page.open_past(b["account_id"], b["key"])

    def _menu(self, pos) -> None:
        r = self.table.src(self.table.rowAt(pos.y()))
        if 0 <= r < len(self.rows):
            from ..dive import broadcast_menu
            broadcast_menu(self.page.win, self.table, self.rows[r], self.table.viewport().mapToGlobal(pos))

    def fill(self, accounts: list[dict], broadcasts: list[dict], live: list[dict]) -> None:
        names = {a["id"]: who(a.get("nickname"), a["handle"]) for a in accounts}
        if live:
            n = len(live)
            self.title.setText(ntr("{n} account is live now", "{n} accounts are live now", n))
            self.text.setText(tr("Choose one on the left to watch it with its chat, gifts and guests."))
        else:
            self.title.setText(tr("Nobody is live right now"))
            self.text.setText(tr("When someone you watch goes live, their live opens here by itself. Until then, "
                              "replay a saved live below, or choose an account on the left to see all of its lives.")
                              if accounts else tr("Add an account to watch and its lives will show here."))
        done = [b for b in broadcasts if b.get("account_id") in names and not b.get("open")]
        from .insights import rows_that_fit
        self.rows = done[:max(8, min(60, rows_that_fit(self, 330)))]
        year = time.localtime().tm_year

        def when(ts: float) -> str:  # the year only when it is not this one: the date must fit a narrow panel whole
            return i18n.fmt_date(ts, "weekday_time" if time.localtime(ts).tm_year == year else "datetime")

        fill(self.table, [[names[b["account_id"]], when(b["start"]),
                           human_duration((b.get("end") or b["start"]) - b["start"]),
                           i18n.fmt_int(b['peak_viewers']) if b.get("peak_viewers") else "–",
                           i18n.fmt_int(b.get('diamonds') or 0)] for b in self.rows],
             max_rows=len(self.rows) or 1)
        self.table.horizontalHeaderItem(3).setToolTip(tr("The most people watching at one moment"))
        self.table.setVisible(bool(self.rows))
        self.no_accounts.setVisible(not accounts)
        self.no_lives.setVisible(bool(accounts) and not self.rows)
        more = len(done) - len(self.rows)
        if not self.rows:
            self.head.sub.setText("")
        elif more > 0:
            self.head.sub.setText(tr("Every account, newest first · click one to replay it · {n} older ones are under each account",
                                     n=i18n.fmt_int(more)))
        else:
            self.head.sub.setText(tr("Every account, newest first · click one to replay it"))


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
        self.mode = Segmented([("watch", tr("Watch live")), ("past", tr("Past lives"))], "watch")
        self.mode.changed.connect(self.show_mode)
        if not acc["is_live"]:
            self.mode.hide()  # (never "show" here: it has no parent yet, and would flash up as a window of its own)
        head.addWidget(self.mode)
        prof = button(tr("Profile"), "user", "ghost", tr("Open their TikTok profile in the in-app browser"))
        prof.clicked.connect(lambda: self.win.browse(self.handle))
        head.addWidget(prof)
        head.addWidget(checklist_button(self.win, acc["id"]))  # "Before you go live"
        v.addLayout(head)
        self.stack = QStackedWidget()
        v.addWidget(self.stack, 1)
        self.past = self._build_past()
        self.stack.addWidget(self.past)
        # i18n: a badge beside the account's name: it is live now, or it is not
        self.pill.set(tr("LIVE") if acc["is_live"] else tr("Offline"), "live" if acc["is_live"] else "neutral")
        self.show_mode("watch" if acc["is_live"] else "past")

    def _build_past(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 6, 0)
        v.setSpacing(12)
        c = Card()
        self.past_head = CardHeader(tr("Past lives"), "clock", tr("Click one to replay it with its chat, gifts and numbers"))
        c.add(self.past_head)
        self.table = make_table([tr("When"), tr("Length"), tr("Peak viewers"), tr("Comments"), tr("Diamonds"), tr("Recording")])
        self.table.setCursor(Qt.PointingHandCursor)
        self.table.on_click(lambda r, _c: self.open_broadcast(r))
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._past_menu)
        self.table.setToolTip(tr("Click to replay. The three dots at the end of a row open numbers, gifts, people, exports and the recording."))
        c.add(self.table)
        self.past_empty = EmptyState("clock", tr("No lives saved yet"),
                                     tr("When this account goes live and the app connects, the live is saved here with "
                                     "its chat and gifts. Turn on auto-record in Settings → Live to keep the video too."),
                                     compact=True)
        c.add(self.past_empty)
        v.addWidget(c)
        v.addStretch(1)
        self.fill_past()
        return scrolling(w)

    LISTED = 80   # rows in the Past lives table

    def _past_menu(self, pos) -> None:
        r = self.table.src(self.table.rowAt(pos.y()))
        if 0 <= r < len(self.blist):
            from ..dive import broadcast_menu
            broadcast_menu(self.win, self.table, self.blist[r], self.table.viewport().mapToGlobal(pos))

    def fill_past(self) -> None:
        # Every saved live can be opened here (open_past finds any of them by its key); the table lists the
        # newest LISTED, because each row looks in the recordings folder for its files.
        self.blist = hostdata.grouped(self.page.db, self.acc["id"])
        folder = self.page.engine.dp.recordings / safe_name(self.handle)
        rows = []
        for b in self.blist[:self.LISTED]:
            end = time.time() if b["open"] else b["end"]
            recs = replay.find_recordings(folder, b["start"], end, b.get("recordings", []))
            when = i18n.fmt_date(b["start"], "full_datetime")
            if b["open"] and self.acc["is_live"]:
                when = tr("{when}  · on now", when=when)   # i18n: {when} is the date and time a live began; it is still going on
            rows.append([when,
                         human_duration(end - b["start"]), i18n.fmt_int(b['peak_viewers']) if b["peak_viewers"] else "–",
                         i18n.fmt_int(b['comments']), i18n.fmt_int(b['diamonds']),
                         # i18n: in the Recording column: how many video files this live has, or that only its chat was saved
                         (ntr("{n} file", "{n} files", len(recs)) if recs else tr("chat only"))])
        from .insights import rows_that_fit
        fill(self.table, rows, max_rows=rows_that_fit(self, 300))  # as many as the window has room for
        self.table.setVisible(bool(rows))
        self.past_empty.setVisible(not rows)
        n = len(self.blist)
        if n > self.LISTED:
            self.past_head.sub.setText(tr("{n} saved · the newest {listed} are listed here; every one is under Analytics → Host → Broadcasts", n=i18n.fmt_int(n), listed=self.LISTED))
        else:
            self.past_head.sub.setText(tr("{n} saved · click one to replay it with its chat, gifts and numbers", n=n) if n else "")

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
        self.search = SearchBox(tr("Search accounts"))
        super().__init__(win, tr("Live"), tr("Watch who is on now, and replay past lives with chat, gifts and numbers"),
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
        self.people.setToolTip(tr("Right-click an account for every way in"))
        lc.add(self.people, 1)
        self.none = EmptyState("users", tr("No accounts yet"), tr("Add an account on the Accounts page to see it here."),
                               compact=True)
        lc.add(self.none)
        lc.setMinimumWidth(200)
        lc.setMaximumWidth(560)
        h.addWidget(lc)
        self.stack = QStackedWidget()
        self.idle = IdlePanel(self)       # nobody chosen: who is on, and the latest saved lives of every account
        self.placeholder = scrolling(self.idle)
        self.stack.addWidget(self.placeholder)
        h.addWidget(self.stack)
        h.setStretchFactor(1, 1)
        h.setSizes([300, 1000])
        self.body.addWidget(h, 1)
        self.pane: AccountPane | None = None
        self.selected: int | None = None
        self._filling = False
        self._auto_wait = False  # a look for a live to open by itself is on its way

    def _auto_pick(self) -> None:
        """Nobody is chosen and someone is live: open that live (the first one when several are on).
        Never when an account is already chosen - the user's own choice is not taken away."""
        self._auto_wait = False
        try:
            if self.selected is not None or self.search.text().strip():
                return
            live = [a for a in self.win.focus_accounts(self.db.accounts()) if a["is_live"] and a["enabled"]]
            if live:
                self.select(live[0]["id"], mode="watch")
        except RuntimeError:
            pass  # the page went meanwhile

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
        self._header_look(it, text)
        self.people.addItem(it)

    def _header_look(self, it: QListWidgetItem, text: str) -> None:
        """A group heading of the list (LIVE NOW · 2): bold, small, not selectable."""
        it.setText(text)
        it.setData(HEADER, True)
        it.setFlags(Qt.NoItemFlags)
        f = QFont()
        f.setBold(True)
        f.setPointSizeF(max(7.5, f.pointSizeF() - 1.5))
        it.setFont(f)
        it.setForeground(QColor(theme.current().muted))
        it.setSizeHint(QSize(100, max(22, QFontMetrics(f).height() + 4)))   # taller for a script that stands taller than Latin

    def refresh(self, force: bool = False) -> None:
        sig = (self.selected, self.search.text(),
               tuple((h, s.stats.viewers // 5, s.connected) for h, s in self.engine.sessions.items()))
        if self.unchanged(sig) and not force:
            return
        q = self.search.text().strip().lower().lstrip("@")
        fid = getattr(self.win, "focus_id", None)
        if self.focus_moved() and fid is not None and self.selected is not None and self.selected != fid:
            self.selected = None   # the account focus moved on: this page shows the account in focus
        shown = self.win.focus_accounts(self.db.accounts())   # the account focus: only that account, or all of them
        accs = [a for a in shown if not q or q in a["handle"].lower() or q in (a.get("nickname") or "").lower()]
        info: dict[int, dict] = {}
        live_now = {a["id"]: a.get("room_id") or "" for a in accs if a["is_live"]}   # only these can have a live in progress
        every = shown if q else accs
        blist = ins.group_broadcasts(self.db.sessions(3000), live=live_now)
        for b in blist:
            d = info.setdefault(b["account_id"], {"count": 0, "last": 0.0})
            d["count"] += 1
            d["last"] = max(d["last"], b["end"] or b["start"])
        live = [a for a in accs if a["is_live"]]
        pins = {aid: i for i, aid in enumerate(pinned_ids(self.db))}  # pinned accounts lead each group, in pin order
        off = sorted((a for a in accs if not a["is_live"]),
                     key=lambda a: (pins.get(a["id"], len(pins)), -(info.get(a["id"], {}).get("last") or 0)))
        self._filling = True
        try:
            # rows brought up to date in place (sync_rows): a refresh no longer throws the list away and builds it
            # again, which blinked every 30 seconds
            rows = []
            for title, group in ((tr("LIVE NOW · {count}", count=len(live)), live), (tr("OFFLINE · {count}", count=len(off)), off)):
                if not group:
                    continue
                # a heading carries no account id (None), as before: everything that reads a row's id skips it
                rows.append((None, title, None, lambda it, t=title: self._header_look(it, t)))
                for a in group:
                    if a["is_live"]:
                        s = self.engine.sessions.get(a["handle"])
                        conn, rec = bool(s and s.connected), a["handle"] in self.engine.recorders
                        viewers = s.stats.viewers if s and s.connected else None
                        sig = ("live", a.get("nickname"), a["handle"], a.get("avatar_path"), conn, rec, viewers, a["id"] in pins)
                        make = (lambda a=dict(a), c=conn, r=rec, v=viewers, p=a["id"] in pins: LiveRow(a, c, r, v, p))
                    else:
                        d = info.get(a["id"])
                        # the row says "3 h ago": its words are part of what it shows
                        ago = human_ago(time.time() - d["last"]) if d else ""
                        sig = ("off", a.get("nickname"), a["handle"], a.get("avatar_path"), ago, d and d["count"], a["id"] in pins)
                        make = (lambda a=dict(a), d=d, p=a["id"] in pins: OfflineRow(a, d, p))
                    rows.append((a["id"], sig + (i18n.language(),), make, None))
            sync_rows(self.people, rows)
            want = next((i for i in range(self.people.count()) if self.people.item(i).data(Qt.UserRole) == self.selected), None)
            if want is not None and self.people.currentRow() != want:
                self.people.setCurrentRow(want)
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
        if self.selected is None:
            on_now = [a for a in every if a["is_live"] and a["enabled"]]
            self.idle.fill(every, blist, on_now)
            if on_now and not q and not self._auto_wait:
                self._auto_wait = True
                QTimer.singleShot(0, self._auto_pick)  # after whoever asked for this page has said which account they want

    def shutdown(self) -> None:
        if self.pane is not None:
            self.pane.shutdown()
