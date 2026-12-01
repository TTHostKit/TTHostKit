from __future__ import annotations

import time
import webbrowser

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFrame, QGridLayout, QHBoxLayout, QListWidget, QListWidgetItem,
                               QMessageBox, QPlainTextEdit, QScrollArea, QSplitter, QVBoxLayout, QWidget)

from ...logic import human_ago, human_count, parse_handles
from ...settings_schema import FIELDS, PER_ACCOUNT_KEYS
from ..rows import AccountRow
from .. import theme
from ..widgets import (Doing, Split, AutoList, AreaChart, Avatar, Card, CardHeader, ElideLabel, EmptyState, FlowLayout, Pill, SearchBox, Segmented, Toggle, button,
                       flatten, hsep, label)
from ... import paths
from .base import Page
from .library import LibraryPanel, fmt_size
from .relations import RelationsPanel


class AddDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Add accounts")
        self.setMinimumWidth(460)
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 18)
        v.setSpacing(10)
        v.addWidget(label("Add accounts to watch", "h2"))
        v.addWidget(label("Paste @handles or profile links - one per line or comma-separated. "
                          "Only public accounts can be watched; no login is used.", "muted", wrap=True))
        self.edit = QPlainTextEdit()
        self.edit.setPlaceholderText("@username\nhttps://www.tiktok.com/@username")
        self.edit.setFixedHeight(120)
        v.addWidget(self.edit)
        bb = QDialogButtonBox()
        ok = button("Add", "plus", "primary", "Start watching these accounts")
        cancel = button("Cancel", "x", "ghost", "Close without changes")
        bb.addButton(ok, QDialogButtonBox.AcceptRole)
        bb.addButton(cancel, QDialogButtonBox.RejectRole)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)

    def handles(self) -> list[str]:
        return parse_handles(self.edit.toPlainText())


OV_GROUPS = [  # (id, title, icon, key prefixes)
    ("monitor", "Monitoring", "activity", ("monitor.",)),
    ("live", "Live & recording", "radio", ("live.",)),
    ("people", "Guests & audience", "users", ("guests.", "audience.")),
    ("posts", "Posts", "film", ("posts.",)),
    ("notify", "Notifications", "bell", ("notify.",)),
]
OV_ICONS = {
    "monitor.profile_interval": "user", "monitor.posts_interval": "film", "monitor.live_interval": "radio",
    "monitor.follower_milestone": "trending-up", "live.auto_connect": "message", "live.auto_open": "play",
    "live.auto_record": "record", "live.save_chat": "message", "guests.detect": "users", "posts.enabled": "film",
    "posts.auto_download": "download", "posts.download_baseline": "library",
    "monitor.stories_interval": "clock", "monitor.relations_interval": "users", "live.keywords": "search",
    "relations.enabled": "users", "relations.followers": "user-plus",
}


def folder_name(handle: str) -> str:
    """The name of an account's folders on disk (the same rule the data folders use)."""
    return "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in handle).strip("._")[:80]


def shares_folders(handle: str, others) -> bool:
    """Does another watched account keep its files in folders of the same name?"""
    mine = folder_name(handle).lower()
    return bool(mine) and any(folder_name(o).lower() == mine for o in others)


def _fmt_value(f, v) -> str:
    if f.type == "bool":
        return "On" if v else "Off"
    if f.type == "choice":
        return dict(f.choices).get(v, str(v))
    if f.type == "int" and f.suffix.strip() == "s":
        v = int(v)
        return f"{v // 3600} h {v % 3600 // 60} min".replace(" 0 min", "") if v >= 3600 else (
            f"{v // 60} min" if v >= 60 and v % 60 == 0 else f"{v} s")
    return f"{v}{f.suffix}"


class OverrideRow(QFrame):
    """One setting: icon, name, the global default, a Custom switch and the editor."""

    def __init__(self, f, value, overridden: bool, global_value, on_change):
        super().__init__()
        from ..rows import IconChip
        from .settings_page import make_editor
        self.setProperty("card", "flat")
        h = QHBoxLayout(self)
        h.setContentsMargins(12, 10, 12, 10)
        h.setSpacing(12)
        h.addWidget(IconChip(OV_ICONS.get(f.key, "sliders"), "accent", 32))
        tv = QVBoxLayout()
        tv.setSpacing(1)
        tv.addWidget(label(f.label, "h3"))
        self.default = label(f"Default: {_fmt_value(f, global_value)}", "small")
        tv.addWidget(self.default)
        h.addLayout(tv, 1)
        self.editor, self.getter = make_editor(f, value, on_change)
        h.addWidget(self.editor, 0, Qt.AlignVCenter)
        sep = QFrame()
        sep.setFixedSize(1, 28)
        sep.setStyleSheet(f"background: {theme.current().border_strong};")
        h.addWidget(sep)
        cv = QVBoxLayout()
        cv.setSpacing(2)
        self.custom = Toggle(overridden)
        self.custom.setToolTip("Give this account its own value")
        cl = label("Custom", "small")
        cl.setAlignment(Qt.AlignHCenter)
        cv.addWidget(self.custom, 0, Qt.AlignHCenter)
        cv.addWidget(cl)
        h.addLayout(cv)
        self.custom.toggled.connect(self._sync)
        self.custom.toggled.connect(lambda _v: on_change())
        self._sync(overridden)

    def _sync(self, on: bool):
        self.editor.setEnabled(on)
        self.setStyleSheet("" if on else "QFrame[card=\"flat\"] { background: transparent; }")


class OverridesDialog(QDialog):
    """Per-account overrides, generated from schema fields marked per_account."""

    def __init__(self, parent, settings, account: dict):
        super().__init__(parent)
        from PySide6.QtWidgets import QStackedWidget
        from ...logic import who
        from ...settings_schema import EVENT_KINDS
        from ..rows import EVENT_STYLE, IconChip
        from .. import icons
        self.settings = settings
        t = theme.current()
        self.setWindowTitle(f"Overrides · {who(account.get('nickname'), account['handle'])}")
        self.resize(900, 680)
        ov = account.get("overrides") or {}
        self.rows: dict = {}
        self.event_rows: dict = {}
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 18)
        root.setSpacing(10)

        hdr = QHBoxLayout()
        hdr.setSpacing(10)
        av = Avatar(48)
        av.set(account.get("avatar_path"), account["handle"], bool(account.get("is_live")),
               account.get("nickname") or account["handle"])
        hdr.addWidget(av)
        hv = QVBoxLayout()
        hv.setSpacing(2)
        title = label(f"Overrides for {flatten(account.get('nickname') or account['handle'])}", "h2")
        title.setTextFormat(Qt.PlainText)
        hv.addWidget(title)
        hv.addWidget(label(f"@{account['handle']} · settings switched to Custom apply to this account only", "small"))
        hdr.addLayout(hv, 1)
        self.count = Pill("", "accent")
        hdr.addWidget(self.count, 0, Qt.AlignVCenter)
        hear = button("Hear its alert", "bell", "ghost", "Show a test pop-up with the sound chosen for this account under Notifications")
        hear.clicked.connect(lambda: self._hear(account))
        hdr.addWidget(hear)
        reset = button("Reset all", "rotate-ccw", "ghost", "Turn every override off")
        reset.clicked.connect(self._reset)
        hdr.addWidget(reset)
        root.addLayout(hdr)

        body = QHBoxLayout()
        body.setSpacing(10)
        self.nav = QListWidget()
        self.nav.setProperty("noExport", True)
        self.nav.setFixedWidth(220)
        self.nav.setIconSize(QSize(18, 18))
        body.addWidget(self.nav)
        self.stack = QStackedWidget()
        body.addWidget(self.stack, 1)
        root.addLayout(body, 1)

        for gid, gtitle, gicon, prefixes in OV_GROUPS:
            keys = [k for k in PER_ACCOUNT_KEYS if k.startswith(prefixes)]
            if not keys:
                continue
            it = QListWidgetItem(icons.icon(gicon, t.text2, 18), "  " + gtitle)
            it.setSizeHint(QSize(200, 30))
            it.setData(Qt.UserRole, (gtitle, keys))
            self.nav.addItem(it)
            sa = QScrollArea()
            sa.setWidgetResizable(True)
            sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            inner = QWidget()
            v = QVBoxLayout(inner)
            v.setContentsMargins(0, 0, 6, 0)
            v.setSpacing(8)
            v.addWidget(label(gtitle, "h2"))
            if gid == "notify":
                for k in keys:  # the sound this account's alerts play, above the list of events
                    if k.startswith("notify.ev."):
                        continue
                    f = FIELDS[k]
                    row = OverrideRow(f, ov.get(k, settings.get(k)), k in ov, settings.get(k), self._update_counts)
                    self.rows[k] = row
                    v.addWidget(row)
                v.addWidget(label("Switch an event to Custom to change how this account notifies you.", "small",
                                  wrap=True))
                grid = QGridLayout()
                grid.setHorizontalSpacing(18)
                grid.setVerticalSpacing(6)
                for c, txt in enumerate(("", "Event", "Toast", "Phone", "Custom")):
                    if txt:
                        grid.addWidget(label(txt, "small"), 0, c, Qt.AlignLeft if c == 1 else Qt.AlignCenter)
                for r, (kind, lab) in enumerate(EVENT_KINDS, start=1):
                    kt, kn = f"notify.ev.{kind}.toast", f"notify.ev.{kind}.ntfy"
                    if kt not in PER_ACCOUNT_KEYS:
                        continue
                    ic, tone, _c = EVENT_STYLE.get(kind, ("bell", "neutral", ""))
                    grid.addWidget(IconChip(ic, tone, 30), r, 0)
                    grid.addWidget(label(lab), r, 1)
                    tg = Toggle(bool(ov.get(kt, settings.get(kt))))
                    ng = Toggle(bool(ov.get(kn, settings.get(kn))))
                    cu = Toggle(kt in ov or kn in ov)
                    for w in (tg, ng):
                        w.setEnabled(cu.isChecked())
                        cu.toggled.connect(w.setEnabled)
                        w.toggled.connect(lambda _v: self._update_counts())
                    cu.toggled.connect(lambda _v: self._update_counts())
                    grid.addWidget(tg, r, 2, Qt.AlignCenter)
                    grid.addWidget(ng, r, 3, Qt.AlignCenter)
                    grid.addWidget(cu, r, 4, Qt.AlignCenter)
                    self.event_rows[kind] = (cu, tg, ng)
                grid.setColumnStretch(1, 1)
                card = Card(pad=14)
                card.add(grid)
                v.addWidget(card)
            else:
                for k in keys:
                    f = FIELDS[k]
                    row = OverrideRow(f, ov.get(k, settings.get(k)), k in ov, settings.get(k), self._update_counts)
                    self.rows[k] = row
                    v.addWidget(row)
            v.addStretch(1)
            sa.setWidget(inner)
            self.stack.addWidget(sa)
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav.setCurrentRow(0)

        bb = QHBoxLayout()
        bb.addStretch(1)
        cancel = button("Cancel", "x", "ghost", "Close without changes")
        cancel.clicked.connect(self.reject)
        ok = button("Save overrides", "check", "primary", "Save these settings for this account only")
        ok.clicked.connect(self.accept)
        ok.setDefault(True)
        bb.addWidget(cancel)
        bb.addWidget(ok)
        root.addLayout(bb)
        self._update_counts()

    def _hear(self, account: dict) -> None:
        """A test pop-up with this account's sound, as chosen in the dialog right now (saved or not)."""
        ov = self.overrides()
        engine = getattr(self.parent(), "engine", None)
        if engine is None:
            return
        try:
            engine.notifier.toast(f"@{account['handle']}", "This is how alerts for this account sound.", image=account.get("avatar_path") or "",
                                  sound=str(self.settings.get("notify.sound", ov)), sound_file=str(self.settings.get("notify.sound_file", ov)))
        except Exception as e:  # noqa: BLE001 - a failed test must not close the dialog
            log_ = __import__("logging").getLogger("tthostkit.ui")
            log_.warning("test alert failed: %s", e)

    def overrides(self) -> dict:
        out = {k: r.getter() for k, r in self.rows.items() if r.custom.isChecked()}
        for kind, (cu, tg, ng) in self.event_rows.items():
            if cu.isChecked():
                out[f"notify.ev.{kind}.toast"] = tg.isChecked()
                out[f"notify.ev.{kind}.ntfy"] = ng.isChecked()
        return out

    def _update_counts(self):
        ov = self.overrides()
        n = len({k.rsplit(".", 1)[0] if k.startswith("notify.ev.") else k for k in ov})
        self.count.set(f"{n} custom" if n else "Using defaults", "accent" if n else "neutral")
        for i in range(self.nav.count()):
            it = self.nav.item(i)
            gtitle, keys = it.data(Qt.UserRole)
            c = len({k.rsplit(".", 1)[0] if k.startswith("notify.ev.") else k for k in ov if k in keys})
            it.setText(f"  {gtitle}" + (f"   ·  {c}" if c else ""))

    def _reset(self):
        for r in self.rows.values():
            r.custom.setChecked(False)
        for cu, _t, _n in self.event_rows.values():
            cu.setChecked(False)
        self._update_counts()


class StatBlock(QWidget):
    def __init__(self, caption: str):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        self.value = label("–", "h2")
        v.addWidget(self.value)
        v.addWidget(label(caption, "small"))


class AccountsPage(Page):
    def __init__(self, win):
        self.search = SearchBox("Search accounts")
        add = button("Add account", "user-plus", "primary", "Watch a new public TikTok account - paste an @username or profile link")
        super().__init__(win, "Accounts", "People you watch", [self.search, add], scroll=False)
        add.clicked.connect(self.add_dialog)
        self.search.textChanged.connect(self.refresh)
        self.selected: int | None = None

        split = Split("accounts", need=700, stacked_first=190)  # the list moves above the account when the window is narrow
        lc = Card(pad=10, spacing=6)
        self.list = AutoList()
        self.list.setSpacing(1)
        self.list.currentItemChanged.connect(self._sel)
        # A click always shows that account, even when the list already counts it as the current one
        # (it does after the list is rebuilt, and then "current item changed" never fires for it).
        self.list.itemPressed.connect(self._pressed)
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._list_menu)
        self.list.setToolTip("Right-click an account for every way in: live, past lives, posts, followers, insights")
        lc.add(self.list)
        self.list_empty = EmptyState("users", "No accounts yet", "Add a public @handle to start watching.",
                                     self._add_btn())
        lc.add(self.list_empty)
        lcw = QWidget()  # card sized to its rows, empty space stays outside the box
        lcv = QVBoxLayout(lcw)
        lcv.setContentsMargins(0, 0, 0, 0)
        lcv.addWidget(lc)
        lcv.addStretch(1)
        lcw.setMinimumWidth(220)
        lcw.setMaximumWidth(600)
        split.addWidget(lcw)

        self.detail_scroll = QScrollArea()
        self.detail_scroll.setWidgetResizable(True)
        self.detail_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.detail = QWidget()
        self.dv = QVBoxLayout(self.detail)
        self.dv.setContentsMargins(0, 0, 4, 0)
        self.dv.setSpacing(10)
        self.detail_scroll.setWidget(self.detail)
        split.addWidget(self.detail_scroll)
        split.setSizes([330, 800])
        lc.setMinimumWidth(300)
        lc.setMaximumWidth(420)
        self.body.addWidget(split, 1)
        self._build_detail()

    def _add_btn(self):
        b = button("Add account", "user-plus", "primary", "Watch a new public TikTok account")
        b.clicked.connect(self.add_dialog)
        return b

    def _build_detail(self):
        hero = Card(pad=22)
        top = QHBoxLayout()
        top.setSpacing(10)
        self.d_avatar = Avatar(56)
        top.addWidget(self.d_avatar, 0, Qt.AlignTop)
        nv = QVBoxLayout()
        nv.setSpacing(3)
        nm = QHBoxLayout()
        self.d_name = label("", "title")
        self.d_name.setTextFormat(Qt.PlainText)
        nm.addWidget(self.d_name)
        self.d_pill = Pill(dot=True)
        nm.addWidget(self.d_pill)
        nm.addStretch(1)
        nv.addLayout(nm)
        self.d_handle = label("", "muted")
        nv.addWidget(self.d_handle)
        self.d_bio = label("", "", wrap=True, sel=True)
        self.d_bio.setTextFormat(Qt.PlainText)
        nv.addWidget(self.d_bio)
        top.addLayout(nv, 1)
        hero.add(top)
        stats = QHBoxLayout()
        stats.setSpacing(26)
        self.st = {k: StatBlock(c) for k, c in (("followers", "Followers"), ("following", "Following"),
                                                 ("hearts", "Likes"), ("videos", "Posts"))}
        for w in self.st.values():
            stats.addWidget(w)
        stats.addStretch(1)
        hero.add(stats)
        hero.add(hsep())
        acts = FlowLayout(spacing=8)  # wraps to a second line when the pane is narrow
        self.b_check = button("Check now", "refresh-cw", "", "Check this account right away instead of waiting for the next scheduled check")
        self.b_open = button("Browse", "compass", "", "Open their TikTok in the in-app browser")
        self.b_watch = button("Watch live", "play", "live", "Open their live with chat, gifts and guests")
        self.b_over = button("Overrides", "sliders", "", "Give this account its own check times, recording and alert settings")
        self.b_remove = button("", "trash", "danger", "Stop watching and remove")
        for b in (self.b_check, self.b_watch, self.b_open, self.b_over):
            acts.addWidget(b)
        mon = QWidget()
        mh = QHBoxLayout(mon)
        mh.setContentsMargins(8, 0, 0, 0)
        mh.setSpacing(8)
        mh.addWidget(label("Monitoring", "muted"))
        self.d_enabled = Toggle()
        mh.addWidget(self.d_enabled)
        mh.addWidget(self.b_remove)
        acts.addWidget(mon)
        hero.add(acts)
        self.d_status = label("", "small", wrap=True)
        hero.add(self.d_status)
        self.d_doing = Doing()  # a spinner and a line while this account is being checked or its lists read
        self.d_doing.hide()
        hero.add(self.d_doing)
        self.engine.state_changed.connect(self._show_doing)
        self.dv.addWidget(hero)

        self.b_check.clicked.connect(lambda: self.selected and (self.engine.check_now(self.selected),
                                                                 self.win.toast("Checking…")))
        self.b_open.clicked.connect(lambda: self._acc() and self.win.browse(self._acc()["handle"]))
        self.b_watch.clicked.connect(lambda: self._acc() and self.win.watch(self._acc()["handle"]))
        self.b_over.clicked.connect(self._overrides)
        self.b_remove.clicked.connect(self._remove)
        self.d_enabled.toggled.connect(self._toggle_enabled)

        self.section = Segmented([("overview", "Overview"), ("posts", "Posts & stories"),
                                  ("recordings", "Recordings"), ("chat", "Chat logs"),
                                  ("followers", "Followers"), ("following", "Following")], "overview")
        self.section.changed.connect(lambda _k: self._show_section())
        srow = QHBoxLayout()
        srow.addWidget(self.section)
        srow.addStretch(1)
        self.section_row = QWidget()
        self.section_row.setLayout(srow)
        srow.setContentsMargins(0, 0, 0, 0)
        self.dv.addWidget(self.section_row)

        cc = Card()
        self.chart_card = cc
        self.range = Segmented([("1", "24h"), ("7", "7d"), ("30", "30d"), ("0", "All")], "30")
        self.range.changed.connect(lambda _k: self._fill_chart())
        cc.add(CardHeader("Follower history", "trending-up", "", [self.range]))
        self.chart = AreaChart()
        self.chart.setMinimumHeight(170)
        cc.add(self.chart)
        self.dv.addWidget(cc)

        pc = Card()
        self.posts_card = pc
        lib = button("All posts", "chevron-right", "ghost", "See every saved post and story for this account")
        lib.clicked.connect(lambda: self.open_library("posts"))
        from .library import LatestPosts
        self.latest = LatestPosts(self.win)
        self.latest_view = Segmented([("grid", "Grid"), ("list", "List")], self.latest.mode())
        self.latest_view.setToolTip("Small tiles, or one line a post")
        self.latest_view.changed.connect(lambda m: self.latest.set_mode(m))
        pc.add(CardHeader("Latest posts", "film", "Newest first", [self.latest_view, lib]))
        self.latest_none = label("No posts recorded yet. The first check records existing posts silently as a baseline.", "muted", wrap=True)
        pc.add(self.latest_none)
        pc.add(self.latest)
        more_row = QHBoxLayout()
        self.latest_count = label("", "small")
        self.latest_more = button("More", "chevron-down", "ghost", "Show the next posts of this account")
        self.latest_more.clicked.connect(self._more_posts)
        more_row.addWidget(self.latest_count)
        more_row.addStretch(1)
        more_row.addWidget(self.latest_more)
        pc.add(more_row)
        self._extra_posts: dict[int, int] = {}  # account id -> how many more than the usual number are on show
        self.dv.addWidget(pc)
        self.library = LibraryPanel(self.win)
        self.library.setMinimumHeight(520)
        self.dv.addWidget(self.library, 10)
        self.relations = RelationsPanel(self.win)
        self.dv.addWidget(self.relations, 10)
        self.dv.addStretch(1)
        self.detail_empty = EmptyState("user", "Select an account", "Pick an account on the left to see its details.")
        self.dv.insertWidget(0, self.detail_empty)

    def open_library(self, key: str = "posts", account_id: int | None = None):
        if account_id is not None:
            self.selected = account_id
            self._data_sig = None
            self.refresh()
        self.section.set(key)
        self._show_section()

    def _show_section(self):
        key = self.section.value()
        has = self._acc() is not None
        self.chart_card.setVisible(has and key == "overview")
        self.posts_card.setVisible(has and key == "overview")
        rel = key in ("followers", "following")
        self.library.setVisible(has and key in ("posts", "recordings", "chat"))
        self.relations.setVisible(has and rel)
        if has and rel:
            self.relations.show_section(key, self.selected)
        elif has and key != "overview":
            self.library.show_section(key, self.selected)
        if has and key != "overview":
            QTimer.singleShot(0, self._focus_section)

    def _focus_section(self) -> None:
        """Bring the tabs to the top of the pane and size the list to the room below them, so a
        long list (followers, posts) and its own scroll bar are on screen together."""
        try:
            room = self.detail_scroll.viewport().height() - self.section_row.height() - self.dv.spacing() - 8
            self.relations.set_room(room)
            if self.section.value() != "overview":
                self.detail_scroll.verticalScrollBar().setValue(max(0, self.section_row.y() - 4))
        except RuntimeError:
            pass

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        QTimer.singleShot(0, self._focus_section)

    def _acc(self):
        return self.db.account(self.selected) if self.selected else None

    def add_dialog(self):
        d = AddDialog(self)
        if d.exec() != QDialog.Accepted:
            return
        hs = d.handles()
        last = None
        for h in hs:
            last = self.db.add_account(h)
        if hs:
            self.engine.accounts_changed.emit()
            self.selected = last
            self.win.toast(f"Added {len(hs)} account{'s' if len(hs) != 1 else ''} - first check starting", "success")
            self._data_sig = None
            self.refresh()

    def _overrides(self):
        a = self._acc()
        if not a:
            return
        d = OverridesDialog(self, self.settings, a)
        if d.exec() == QDialog.Accepted:
            self.db.update_account(a["id"], overrides=d.overrides())
            self.win.toast("Overrides saved", "success")
            self._data_sig = None
            self.refresh()

    def _remove(self):
        a = self._acc()
        if not a:
            return
        folders = self.engine.dp.account_folders(a["handle"])
        shared = shares_folders(a["handle"], [x["handle"] for x in self.db.accounts() if x["id"] != a["id"]])
        n, size = paths.folder_stats(folders)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Question)
        box.setWindowTitle("Remove account")
        box.setText(f"Stop watching @{a['handle']}?")
        box.setInformativeText("Its follower history, post list, live sessions, activity entries and guest records are deleted from the app."
                               + ("" if n else " It has no saved files."))
        also = None
        if n:
            from PySide6.QtWidgets import QCheckBox
            also = QCheckBox(f"Also remove its library: {n:,} file{'s' if n != 1 else ''}, {fmt_size(size)} of posts, "
                             "stories, recordings, chat logs, clips and exports (moved to the Recycle Bin)")
            box.setCheckBox(also)
            if shared:  # removing them would take the other account's files too
                also.setChecked(False)
                also.setEnabled(False)
                box.setInformativeText(box.informativeText() + " Another account shares these folders, so they are kept.")
        rm = box.addButton("Remove", QMessageBox.DestructiveRole)
        box.addButton(QMessageBox.Cancel)
        box.setDefaultButton(QMessageBox.Cancel)
        box.exec()
        if box.clickedButton() is rm:
            if a["handle"] in self.engine.recorders:
                self.engine.toggle_recording(a["handle"])  # stop the recording before its folder goes
            self.engine.disconnect_live(a["handle"])
            self.db.remove_account(a["id"])
            self.db.purge_orphans()  # and anything an earlier removal left behind
            if also is not None and also.isChecked() and not shared:
                from PySide6.QtCore import QFile
                failed = [f for f in folders if not QFile.moveToTrash(str(f))]
                if failed:
                    self.win.toast("Could not move to the Recycle Bin: " + ", ".join(f.parent.name for f in failed), "danger")
                else:
                    self.win.toast(f"@{a['handle']} removed; library moved to the Recycle Bin", "success")
            elif n:
                self.win.toast(f"@{a['handle']} removed; its files stay in the data folder")
            self.selected = None
            self.engine.accounts_changed.emit()
            self._data_sig = None
            self.refresh()

    def _toggle_enabled(self, on: bool):
        a = self._acc()
        if a and bool(a["enabled"]) != on:
            self.db.update_account(a["id"], enabled=int(on))
            self.win.toast(f"@{a['handle']} " + ("monitoring on" if on else "paused"))
            self._data_sig = None
            self.refresh()

    def drill_scope(self) -> dict | None:
        """The saved lives of the account on show (so a follower's Details are what they did in its lives)."""
        from ..drill import lives_of
        return lives_of(self.win, self.selected) if self.selected else None

    def _show_doing(self) -> None:
        """What is being checked or read for the account on show, right now."""
        doing = self.engine.doing_for(self.selected) if self.selected else []
        self.d_doing.say(" · ".join(doing), bool(doing))

    def _list_menu(self, pos) -> None:
        it = self.list.itemAt(pos)
        if it is not None:
            from ..dive import account_menu
            account_menu(self.win, self.list, self.db.account(it.data(Qt.UserRole)), self.list.viewport().mapToGlobal(pos))

    def select(self, account_id: int) -> None:
        """Show this account (used by 'open in Accounts' from other pages)."""
        if self.search.text():
            self.search.clear()
        self._data_sig = None
        self.refresh()
        for i in range(self.list.count()):
            it = self.list.item(i)
            if it.data(Qt.UserRole) == account_id:
                self.list.setCurrentItem(it)
                self.list.scrollToItem(it)
                return

    def _sel(self, cur, _prev):
        if cur is not None:
            self.selected = cur.data(Qt.UserRole)
            self._fill_detail()

    def _pressed(self, it) -> None:
        aid = it.data(Qt.UserRole) if it is not None else None
        if aid is None:
            return
        shown = self.d_name.isVisible() and not self.detail_empty.isVisible()
        if aid != self.selected or not shown:
            self.selected = aid
            self._fill_detail()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        if self.selected and (self.detail_empty.isVisible() or not self.d_name.isVisible()):
            self._fill_detail()  # the page was filled while hidden: make sure the chosen account is on show

    def refresh(self):
        if self.unchanged((self.search.text(), self.selected)):
            if self.selected and self.isVisible() and (self.detail_empty.isVisible() or not self.d_name.isVisible()):
                self._fill_detail()  # nothing changed, but the right side is empty: fill it
            return
        q = self.search.text().strip().lower().lstrip("@")
        accs = self.db.accounts()
        self.list_empty.setVisible(not accs)
        self.list.setVisible(bool(accs))
        self.list.blockSignals(True)
        self.list.clear()
        sel_row = None
        for a in accs:
            if q and q not in a["handle"] and q not in (a.get("nickname") or "").lower():
                continue
            hist = [r["followers"] for r in self.db.history(a["id"], time.time() - 7 * 86400)]
            it = QListWidgetItem()
            it.setData(Qt.UserRole, a["id"])
            w = AccountRow(a, hist)
            it.setSizeHint(QSize(100, w.sizeHint().height()))
            self.list.addItem(it)
            self.list.setItemWidget(it, w)
            if a["id"] == self.selected:
                sel_row = self.list.count() - 1
        if sel_row is None and self.list.count():
            sel_row = 0
            self.selected = self.list.item(0).data(Qt.UserRole)
        if sel_row is not None:
            self.list.setCurrentRow(sel_row)
        self.list.blockSignals(False)
        self._fill_detail()

    def _fill_detail(self):
        a = self._acc()
        has = a is not None
        self.detail_empty.setVisible(not has)
        for i in range(1, self.dv.count()):
            w = self.dv.itemAt(i).widget()
            if w:
                w.setVisible(has)
        self._show_section()
        if not has:
            return
        self.d_avatar.set(a.get("avatar_path"), a["handle"], bool(a["is_live"]), a.get("nickname") or a["handle"])
        self.d_name.setText(flatten(a.get("nickname") or a["handle"]))
        badges = []
        if a.get("verified"):
            badges.append("verified")
        if a.get("private"):
            badges.append("private")
        self.d_handle.setText(f"@{a['handle']}" + ("  ·  " + ", ".join(badges) if badges else ""))
        bio = flatten(a.get("signature") or "")
        self.d_bio.setText((bio[:120] + ("…" if len(bio) > 120 else "")) if bio else
                           ("Waiting for first check…" if not a.get("user_id") else "No bio"))
        self.d_bio.setToolTip(a.get("signature") or "")
        if a["is_live"]:
            self.d_pill.set("LIVE", "live")
        elif not a["enabled"]:
            self.d_pill.set("Paused", "neutral")
        elif a.get("last_error"):
            self.d_pill.set("Issue", "warning")
        else:
            self.d_pill.set("Watching", "success")
        for k, w in self.st.items():
            v = a.get(k)
            w.value.setText(human_count(v))
            w.value.setToolTip(f"{v:,}" if isinstance(v, int) else "")
        self.b_watch.setVisible(bool(a["is_live"]))
        self.d_enabled.blockSignals(True)
        self.d_enabled.setChecked(bool(a["enabled"]))
        self.d_enabled.blockSignals(False)
        parts = []
        for k, nm in (("last_profile_ts", "profile"), ("last_posts_ts", "posts"), ("last_live_ts", "live")):
            if a.get(k):
                parts.append(f"{nm} checked {human_ago(time.time() - a[k])}")
        ov = a.get("overrides") or {}
        if ov:
            parts.append(f"{len(ov)} override{'s' if len(ov) != 1 else ''}")
        if a.get("last_error"):
            parts.append("last issue: " + a["last_error"][:160])
        self._show_doing()
        self.d_status.setText(" · ".join(parts) or "Queued for the first check.")
        self._fill_chart()
        step = max(1, int(self.engine.acc_get(a, "posts.latest_count")))
        want = step + self._extra_posts.get(a["id"], 0)
        posts = [dict(p) for p in self.db.posts(a["id"], limit=want + 1)]
        more = len(posts) > want                       # one extra was asked for, only to know whether More has anything to show
        posts = posts[:want]
        total = self.db.one("SELECT COUNT(*) FROM posts WHERE account_id=?", (a["id"],))[0]
        self.latest_none.setVisible(not posts)
        self.latest.set_posts(posts)
        self.latest_more.setVisible(more)
        self.latest_count.setVisible(bool(posts))
        self.latest_count.setText(f"Showing {len(posts):,} of {total:,}")

    def _more_posts(self) -> None:
        """Show the next lot of this account's posts (as many again as its usual number)."""
        a = self._acc()
        if not a:
            return
        step = max(1, int(self.engine.acc_get(a, "posts.latest_count")))
        self._extra_posts[a["id"]] = self._extra_posts.get(a["id"], 0) + step
        self._fill_detail()

    def _fill_chart(self):
        if not self.selected:
            return
        days = int(self.range.value() or 0)
        since = time.time() - days * 86400 if days else 0
        rows = self.db.history(self.selected, since)
        self.chart.set_points([(r["ts"], r["followers"]) for r in rows if r["followers"] is not None])
