from __future__ import annotations

import threading
import time
import webbrowser

from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtWidgets import (QCheckBox, QDialog, QDialogButtonBox, QFrame, QGridLayout, QHBoxLayout, QListWidget, QListWidgetItem,
                               QMessageBox, QPlainTextEdit, QScrollArea, QSplitter, QVBoxLayout, QWidget)

from ...logic import human_ago, human_count, not_usernames_text, parse_handles, pinned_ids, set_pinned, split_handles
from ...settings_schema import FIELDS, PER_ACCOUNT_KEYS
from ..rows import AccountRow
from .. import theme
from ..widgets import (Doing, Split, AutoList, AreaChart, Avatar, Card, CardHeader, ElideLabel, EmptyState, FlowLayout, Pill, SearchBox, Segmented, Toggle, button,
                       flatten, hsep, label, sync_rows)
from ... import paths
from .base import Page
from .library import LibraryPanel, fmt_size
from .relations import RelationsPanel
from ... import i18n
from ...i18n import tr, ntr, N_
from ...settings_schema import shown_label
from .. import rtl


class AddDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle(tr("Add accounts"))
        self.setMinimumWidth(460)
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 18)
        v.setSpacing(10)
        v.addWidget(label(tr("Add accounts to watch"), "h2"))
        v.addWidget(label(tr("Paste @handles or profile links - one per line or comma-separated. "
                          "Only public accounts can be watched; no login is used."), "muted", wrap=True))
        self.edit = QPlainTextEdit()
        self.edit.setPlaceholderText("@username\nhttps://www.tiktok.com/@username")
        self.edit.setFixedHeight(120)
        self.edit.setAccessibleName(tr("Usernames or profile links to add"))
        v.addWidget(self.edit)
        # what will be added and what will not, said before anything is added: a pasted sentence is seen for what it is
        self.will_add = label("", "small", wrap=True)
        self.will_add.setTextFormat(Qt.PlainText)
        self.will_add.setMinimumHeight(34)
        self.will_add.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.will_add.setAccessibleName(tr("What will be added"))
        v.addWidget(self.will_add)
        self.not_added = label("", "small", wrap=True)
        self.not_added.setTextFormat(Qt.PlainText)
        self.not_added.setStyleSheet(f"color: {theme.current().warning};")
        self.not_added.setAccessibleName(tr("What is not a username"))
        v.addWidget(self.not_added)
        self.not_added.hide()
        bb = QDialogButtonBox()
        ok = button(tr("Add"), "plus", "primary", tr("Start watching these accounts"))
        self.ok = ok
        self.edit.textChanged.connect(self._preview)
        cancel = button(tr("Cancel"), "x", "ghost", tr("Close without changes"))
        bb.addButton(ok, QDialogButtonBox.AcceptRole)
        bb.addButton(cancel, QDialogButtonBox.RejectRole)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
        self._preview()

    def _preview(self) -> None:
        good, bad = split_handles(self.edit.toPlainText())
        if good:
            names = ", ".join("@" + h for h in good[:8])
            if len(good) > 8:   # i18n: {names} is the first eight usernames, {more} how many others there are
                self.will_add.setText(ntr("Will add {n} account: {names} and {more} more", "Will add {n} accounts: {names} and {more} more",
                                          len(good), names=names, more=len(good) - 8))
            else:
                self.will_add.setText(ntr("Will add {n} account: {names}", "Will add {n} accounts: {names}", len(good), names=names))
        else:
            self.will_add.setText("" if not bad else tr("Nothing here can be a TikTok username: letters, digits, _ and . only, "
                                  "2 to 24 characters, or a tiktok.com/@name link."))
        self.not_added.setText(not_usernames_text(bad))
        self.not_added.setVisible(bool(bad))
        self.ok.setEnabled(bool(good))

    def handles(self) -> list[str]:
        return parse_handles(self.edit.toPlainText())

    def rejected(self) -> list[str]:
        """What was typed that cannot be a username, so was not added."""
        return split_handles(self.edit.toPlainText())[1]


OV_GROUPS = [  # (id, title, icon, key prefixes)
    ("monitor", N_("Monitoring"), "activity", ("monitor.",)),
    ("live", N_("Live & recording"), "radio", ("live.",)),
    ("people", N_("Guests & audience"), "users", ("guests.", "audience.")),
    ("posts", N_("Posts"), "film", ("posts.",)),
    ("notify", N_("Notifications"), "bell", ("notify.",)),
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


class RemoveAccountBox(QMessageBox):
    """The question asked before an account is removed. Counting the account's files can take a long
    time on a big library, so it runs off the screen's thread (as the Data management window does) and
    the box says "Counting…" until the answer is in. Closing the box stops the count."""
    _counted = Signal(int, int)  # files, bytes

    def __init__(self, parent, handle: str, folders, shared: bool):
        super().__init__(parent)
        self.shared = bool(shared)
        self.files: int | None = None  # None until the count is in
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.setIcon(QMessageBox.Question)
        self.setWindowTitle(tr("Remove account"))
        self.setText(tr("Stop watching @{handle}?", handle=handle))
        self.setInformativeText(tr("Its follower history, post list, live sessions, activity entries and guest records are deleted from the app."))
        self.also: QCheckBox | None = None
        self.rm = self.addButton(tr("Remove"), QMessageBox.DestructiveRole)
        self.addButton(QMessageBox.Cancel)
        self.setDefaultButton(QMessageBox.Cancel)
        self._counted.connect(self._show_count)
        folders = list(folders)
        if not folders:
            self._show_count(0, 0)
            return
        self.also = QCheckBox(tr("Counting…"))
        self.also.setEnabled(False)  # nothing can be ticked before it says what would go
        self.setCheckBox(self.also)
        stop = self._stop

        def work() -> None:
            try:
                n, size = paths.folder_stats(folders, stop)
            except Exception:  # noqa: BLE001 - a count that failed offers nothing to remove
                n, size = 0, 0
            if stop.is_set():
                return  # the box was closed: nobody is waiting for the answer
            try:
                self._counted.emit(n, size)
            except RuntimeError:
                pass  # the box is gone
        self._thread = threading.Thread(target=work, name="remove-count", daemon=True)
        self._thread.start()

    def _show_count(self, n: int, size: int) -> None:
        if self._stop.is_set() or self.files is not None:
            return  # closed meanwhile, or already shown
        self.files = n
        if not n:
            if self.also is not None:
                self.setCheckBox(None)
                self.also = None
            self.setInformativeText(tr("Its follower history, post list, live sessions, activity entries and guest records are deleted "
                                       "from the app. It has no saved files."))
            return
        self.also.setText(ntr("Also remove its library: {n} file, {size} of posts, "
                              "stories, recordings, chat logs, clips and exports (moved to the Recycle Bin)",
                              "Also remove its library: {n} files, {size} of posts, "
                              "stories, recordings, chat logs, clips and exports (moved to the Recycle Bin)", n, size=fmt_size(size)))
        if self.shared:  # removing them would take the other account's files too
            self.also.setChecked(False)
            self.setInformativeText(tr("Its follower history, post list, live sessions, activity entries and guest records are deleted "
                                       "from the app. Another account shares these folders, so they are kept."))
        else:
            self.also.setEnabled(True)
            self.setInformativeText(self.informativeText())  # the box takes the size of the longer line

    def also_remove(self) -> bool:
        """Did the user ask for the library to go as well? Never before the count was shown."""
        return bool(self.files and self.also is not None and self.also.isEnabled() and self.also.isChecked() and not self.shared)

    def stop_counting(self, wait: float = 0.0) -> None:
        """End the count; its answer is no longer shown. wait: seconds to give the thread to end."""
        self._stop.set()
        if wait and self._thread is not None:
            self._thread.join(wait)

    def done(self, r: int) -> None:
        self._stop.set()
        super().done(r)


def _fmt_value(f, v) -> str:
    if f.type == "bool":
        return tr("On") if v else tr("Off")
    if f.type == "choice":
        return tr(dict(f.choices).get(v, str(v)))   # the choices are the schema's English texts: translated here, where shown
    if f.type == "int" and f.suffix.strip() == "s":
        v = int(v)
        if v >= 3600:
            h, m = v // 3600, v % 3600 // 60
            return tr("{h} h {m} min", h=h, m=m) if m else tr("{h} h", h=h)
        return tr("{m} min", m=v // 60) if v >= 60 and v % 60 == 0 else tr("{s} s", s=v)
    return f"{v}{tr(f.suffix)}"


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
        tv.addWidget(label(shown_label(f), "h3"))
        self.default = label(tr("Default: {value}", value=_fmt_value(f, global_value)), "small")   # i18n: the value every account has unless it is given its own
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
        self.custom.setToolTip(tr("Give this account its own value"))
        cl = label(tr("Custom"), "small")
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
        self.setWindowTitle(tr("Overrides · {who}", who=who(account.get('nickname'), account['handle'])))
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
        title = label(tr("Overrides for {name}", name=flatten(account.get('nickname') or account['handle'])), "h2")
        title.setTextFormat(Qt.PlainText)
        hv.addWidget(title)
        hv.addWidget(label(tr("@{handle} · settings switched to Custom apply to this account only", handle=account['handle']), "small"))
        hdr.addLayout(hv, 1)
        self.count = Pill("", "accent")
        hdr.addWidget(self.count, 0, Qt.AlignVCenter)
        hear = button(tr("Hear its alert"), "bell", "ghost", tr("Show a test pop-up with the sound chosen for this account under Notifications"))
        hear.clicked.connect(lambda: self._hear(account))
        hdr.addWidget(hear)
        reset = button(tr("Reset all"), "rotate-ccw", "ghost", tr("Turn every override off"))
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
            it = QListWidgetItem(icons.icon(gicon, t.text2, 18), "  " + tr(gtitle))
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
            v.addWidget(label(tr(gtitle), "h2"))
            if gid == "notify":
                for k in keys:  # the sound this account's alerts play, above the list of events
                    if k.startswith("notify.ev."):
                        continue
                    f = FIELDS[k]
                    row = OverrideRow(f, ov.get(k, settings.get(k)), k in ov, settings.get(k), self._update_counts)
                    self.rows[k] = row
                    v.addWidget(row)
                v.addWidget(label(tr("Switch an event to Custom to change how this account notifies you."), "small",
                                  wrap=True))
                grid = QGridLayout()
                grid.setHorizontalSpacing(18)
                grid.setVerticalSpacing(6)
                # i18n: headings of the table of alerts: "Toast" is a pop-up on this computer, "Phone" an alert sent to the phone
                for c, txt in enumerate(("", tr("Event"), tr("Toast"), tr("Phone"), tr("Custom"))):
                    if txt:
                        grid.addWidget(label(txt, "small"), 0, c, Qt.AlignLeft if c == 1 else Qt.AlignCenter)
                for r, (kind, lab) in enumerate(EVENT_KINDS, start=1):
                    kt, kn = f"notify.ev.{kind}.toast", f"notify.ev.{kind}.ntfy"
                    if kt not in PER_ACCOUNT_KEYS:
                        continue
                    ic, tone, _c = EVENT_STYLE.get(kind, ("bell", "neutral", ""))
                    grid.addWidget(IconChip(ic, tone, 30), r, 0)
                    grid.addWidget(label(tr(lab)), r, 1)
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
        fm = self.nav.fontMetrics()   # the list is as wide as English needs, and wider by what a longer language adds
        self.nav.setFixedWidth(220 + max(0, max(fm.horizontalAdvance(tr(g[1])) for g in OV_GROUPS)
                                         - max(fm.horizontalAdvance(g[1]) for g in OV_GROUPS)))
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav.setCurrentRow(0)

        bb = QHBoxLayout()
        bb.addStretch(1)
        cancel = button(tr("Cancel"), "x", "ghost", tr("Close without changes"))
        cancel.clicked.connect(self.reject)
        ok = button(tr("Save overrides"), "check", "primary", tr("Save these settings for this account only"))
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
            engine.notifier.toast(f"@{account['handle']}", tr("This is how alerts for this account sound."), image=account.get("avatar_path") or "",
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
        # i18n: how many settings this account has its own value for
        self.count.set(tr("{n} custom", n=n) if n else tr("Using defaults"), "accent" if n else "neutral")
        for i in range(self.nav.count()):
            it = self.nav.item(i)
            gtitle, keys = it.data(Qt.UserRole)
            c = len({k.rsplit(".", 1)[0] if k.startswith("notify.ev.") else k for k in ov if k in keys})
            it.setText(f"  {tr(gtitle)}" + (f"   ·  {c}" if c else ""))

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
    LIST_MIN = 300   # the narrowest the list of accounts goes, for the panel and for the card in it alike

    def __init__(self, win):
        self.search = SearchBox(tr("Search accounts"))
        add = button(tr("Add account"), "user-plus", "primary", tr("Watch a new public TikTok account - paste an @username or profile link"))
        super().__init__(win, tr("Accounts"), tr("People you watch"), [self.search, add], scroll=False)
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
        self.list.setToolTip(tr("Right-click an account for every way in: live, past lives, posts, followers, insights"))
        lc.add(self.list)
        self.list_empty = EmptyState("users", tr("No accounts yet"), tr("Add a public @handle to start watching."),
                                     self._add_btn())
        lc.add(self.list_empty)
        lcw = QWidget()  # card sized to its rows, empty space stays outside the box
        lcv = QVBoxLayout(lcw)
        lcv.setContentsMargins(0, 0, 0, 0)
        lcv.addWidget(lc)
        lcv.addStretch(1)
        lcw.setMinimumWidth(self.LIST_MIN)   # never narrower than the card in it: at 220 the card (300) ran on under
        lcw.setMaximumWidth(600)             # the account beside it, and the end of each row (the LIVE badge) was cut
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
        lc.setMinimumWidth(self.LIST_MIN)
        lc.setMaximumWidth(420)
        self.body.addWidget(split, 1)
        self._build_detail()

    def _add_btn(self):
        b = button(tr("Add account"), "user-plus", "primary", tr("Watch a new public TikTok account"))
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
        self.b_pin = button(tr("Pin"), "pin", "ghost", "", checkable=True)   # i18n: the verb: keep this account at the top of every list
        self.b_pin.setAccessibleName(tr("Pin this account to the top of every list"))
        self.b_pin.clicked.connect(self._toggle_pin)
        nm.addWidget(self.b_pin, 0, Qt.AlignTop)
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
        self.st = {k: StatBlock(c) for k, c in (("followers", tr("Followers")), ("following", tr("Following", ctx="list")),
                                                 ("hearts", tr("Likes")), ("videos", tr("Posts")))}
        for w in self.st.values():
            stats.addWidget(w)
        stats.addStretch(1)
        hero.add(stats)
        hero.add(hsep())
        acts = FlowLayout(spacing=8)  # wraps to a second line when the pane is narrow
        self.b_check = button(tr("Check now"), "refresh-cw", "", tr("Check this account right away instead of waiting for the next scheduled check"))
        self.b_open = button(tr("Browse"), "compass", "", tr("Open their TikTok in the in-app browser"))
        self.b_watch = button(tr("Watch live"), "play", "live", tr("Open their live with chat, gifts and guests"))
        self.b_over = button(tr("Overrides"), "sliders", "", tr("Give this account its own check times, recording and alert settings"))
        self.b_remove = button("", "trash", "danger", tr("Stop watching and remove"))
        # One main action (Watch live, while the account is live), one everyday one (Check now), the Monitoring
        # switch, and the rest under More: six buttons of the same weight made the row hard to read, and the
        # remove bin sat next to the switch, one slip away. Browse, Overrides and Remove are in More's menu.
        self.b_watch.setProperty("kind", "primary")
        self.b_more = button(tr("More"), "chevron-down", "ghost", tr("Browse their TikTok, give the account its own settings, or remove it"))
        self.b_more.setAccessibleName(tr("More actions for this account"))
        self.b_more.clicked.connect(self._more_menu)
        for b in (self.b_watch, self.b_check, self.b_more):
            acts.addWidget(b)
        for b in (self.b_open, self.b_over, self.b_remove):   # reached through More: kept in the page, never on show
            b.setParent(self.detail)
            b.hide()
        mon = QWidget()
        mh = QHBoxLayout(mon)
        mh.setContentsMargins(8, 0, 0, 0)
        mh.setSpacing(8)
        mh.addWidget(label(tr("Monitoring"), "muted"))
        self.d_enabled = Toggle()
        mh.addWidget(self.d_enabled)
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
                                                                 self.win.toast(tr("Checking…"))))
        self.b_open.clicked.connect(lambda: self._acc() and self.win.browse(self._acc()["handle"]))
        self.b_watch.clicked.connect(lambda: self._acc() and self.win.watch(self._acc()["handle"]))
        self.b_over.clicked.connect(self._overrides)
        self.b_remove.clicked.connect(self._remove)
        self.d_enabled.toggled.connect(self._toggle_enabled)

        self.section = Segmented([("overview", tr("Overview")), ("posts", tr("Posts & stories")),
                                  ("recordings", tr("Recordings")), ("chat", tr("Chat logs")),
                                  ("followers", tr("Followers")), ("following", tr("Following", ctx="list"))], "overview")
        self.section.changed.connect(lambda _k: self._show_section())
        srow = QHBoxLayout()
        srow.addWidget(self.section)
        srow.addStretch(1)
        self.section_row = QWidget()
        self.section_row.setLayout(srow)
        srow.setContentsMargins(0, 0, 0, 0)
        self.dv.addWidget(self.section_row)

        # the note for whoever looks after this account next: first thing on its Overview, short, never in the header's way
        self.handover = None
        try:
            from ..team import HandoverNote
            self.handover = HandoverNote(self.win)
            self.dv.addWidget(self.handover)
        except Exception:  # noqa: BLE001 - the account page opens without the note rather than not at all
            self.handover = None

        cc = Card()
        self.chart_card = cc
        self.range = Segmented([("1", tr("24h")), ("7", tr("7d")), ("30", tr("30d")), ("0", tr("All"))], "30")
        self.range.changed.connect(lambda _k: self._fill_chart())
        cc.add(CardHeader(tr("Follower history"), "trending-up", "", [self.range]))
        self.chart = AreaChart()
        self.chart.setMinimumHeight(170)
        cc.add(self.chart)
        self.dv.addWidget(cc)

        pc = Card()
        self.posts_card = pc
        lib = button(tr("All posts"), rtl.icon_name("chevron-right"), "ghost", tr("See every saved post and story for this account"))
        lib.clicked.connect(lambda: self.open_library("posts"))
        from .library import LatestPosts
        self.latest = LatestPosts(self.win)
        self.latest_view = Segmented([("grid", tr("Grid")), ("list", tr("List"))], self.latest.mode())
        self.latest_view.setToolTip(tr("Small tiles, or one line a post"))
        self.latest_view.changed.connect(lambda m: self.latest.set_mode(m))
        pc.add(CardHeader(tr("Latest posts"), "film", tr("Newest first"), [self.latest_view, lib]))
        self.latest_none = label(tr("No posts recorded yet. The first check records existing posts silently as a baseline."), "muted", wrap=True)
        pc.add(self.latest_none)
        pc.add(self.latest)
        more_row = QHBoxLayout()
        self.latest_count = label("", "small")
        self.latest_more = button(tr("More"), "chevron-down", "ghost", tr("Show the next posts of this account"))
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
        self.detail_empty = EmptyState("user", tr("Select an account"), tr("Pick an account on the left to see its details."))
        self.dv.insertWidget(0, self.detail_empty)

    def open_library(self, key: str = "posts", account_id: int | None = None):
        if account_id is not None:
            self.selected = account_id
            self._data_sig = None
            self.refresh()
        self.section.set(key)
        self._show_section()

    def _show_section(self, refreshing: bool = False):
        """Show the section picked. refreshing: a background refresh of the same account and section: the
        section brings its own list up to date and nothing moves (no reload from the start, no scroll back to
        the tabs, which pulled a person reading down a follower list back up at every refresh)."""
        key = self.section.value()
        has = self._acc() is not None

        def vis(w, on: bool) -> None:
            if w is not None and w.isHidden() == on:   # only a real change: setting it again could repaint
                w.setVisible(on)
        vis(self.chart_card, has and key == "overview")
        vis(self.posts_card, has and key == "overview")
        vis(self.handover, has and key == "overview")
        rel = key in ("followers", "following")
        vis(self.library, has and key in ("posts", "recordings", "chat"))
        vis(self.relations, has and rel)
        same = refreshing and getattr(self, "_shown_section", None) == (key, self.selected)
        self._shown_section = (key, self.selected) if has else None
        if same:
            if has and rel:
                self.relations.refresh()            # its own check: unchanged lists stay as they are
            elif has and key != "overview":
                self.library.refresh()
            return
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
                self._tabs_to_top()
                QTimer.singleShot(0, self._tabs_to_top)   # once the page has taken the list's new height
        except RuntimeError:
            pass

    def _tabs_to_top(self) -> None:
        try:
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
            left = not_usernames_text(d.rejected())
            if left:   # i18n: {left} is a sentence about what was typed and is not a username
                msg = ntr("Added {n} account - first check starting. {left}", "Added {n} accounts - first check starting. {left}", len(hs), left=left)
            else:
                msg = ntr("Added {n} account - first check starting", "Added {n} accounts - first check starting", len(hs))
            self.win.toast(msg, "success")
            self._data_sig = None
            self.refresh()

    def _overrides(self):
        a = self._acc()
        if not a:
            return
        d = OverridesDialog(self, self.settings, a)
        if d.exec() == QDialog.Accepted:
            self.db.update_account(a["id"], overrides=d.overrides())
            self.win.toast(tr("Overrides saved"), "success")
            self._data_sig = None
            self.refresh()

    def _remove(self):
        a = self._acc()
        if not a:
            return
        others = [x["handle"] for x in self.db.accounts() if x["id"] != a["id"]]
        box = RemoveAccountBox(self, a["handle"], self.engine.dp.account_folders(a["handle"]), shares_folders(a["handle"], others))
        try:
            box.exec()
            remove, also, had_files = box.clickedButton() is box.rm, box.also_remove(), box.files != 0
        finally:
            box.stop_counting()
            box.deleteLater()
        if remove:
            if a["handle"] in self.engine.recorders:
                self.engine.toggle_recording(a["handle"])  # stop the recording before its folder goes
            self.engine.disconnect_live(a["handle"])
            # What the box showed was read when it opened. What is removed is decided on what is true now:
            # the accounts watched at this moment, and the folders there are at this moment.
            others = [x["handle"] for x in self.db.accounts() if x["id"] != a["id"]]
            shared = shares_folders(a["handle"], others) or paths.shares_folder(a["handle"], others)
            folders = [] if shared else self.engine.dp.account_folders(a["handle"], others)
            self.db.remove_account(a["id"])
            self.db.purge_orphans()  # and anything an earlier removal left behind
            if also and not shared:
                from PySide6.QtCore import QFile
                from ... import recstatus
                held = recstatus.kept_under(self.db, folders)   # recordings marked "Keep for ever" are never swept away with a library
                folders = [f for f in folders if not recstatus.kept_under(self.db, [f])]
                failed = [f for f in folders if not QFile.moveToTrash(str(f))]
                if held and not failed:
                    self.win.toast(tr("@{handle} removed. {count} of its recordings are marked Keep for ever, so their folder stays where it is.", handle=a['handle'], count=len(held)))
                elif failed:
                    self.win.toast(tr("Could not move to the Recycle Bin: {names}", names=", ".join(f.parent.name for f in failed)), "danger")
                else:
                    self.win.toast(tr("@{handle} removed; library moved to the Recycle Bin", handle=a['handle']), "success")
            elif had_files:
                self.win.toast(tr("@{handle} removed; its files stay in the data folder", handle=a['handle']))
            self.selected = None
            self.engine.accounts_changed.emit()
            self._data_sig = None
            self.refresh()

    def _toggle_pin(self) -> None:
        """Pin the account on show to the top of every list and picker of accounts, or let it go again."""
        a = self._acc()
        if not a:
            return
        on = a["id"] not in pinned_ids(self.db)
        set_pinned(self.db, a["id"], on)
        self.win.toast(tr("@{handle} pinned: it now leads every list of accounts", handle=a['handle']) if on else tr("@{handle} unpinned", handle=a['handle']), "success" if on else "neutral")
        self.engine.accounts_changed.emit()
        self._data_sig = None
        self.refresh()

    def _show_pin(self, a: dict) -> None:
        from ..widgets import set_icon
        on = a["id"] in pinned_ids(self.db)
        self.b_pin.setChecked(on)
        self.b_pin.setText(" " + (tr("Pinned") if on else tr("Pin")))   # the space keeps the word off the picture
        set_icon(self.b_pin, "pin", theme.current().accent if on else None)
        self.b_pin.setToolTip(tr("Pinned to the top of every list and picker of accounts. Click to unpin.") if on
                              else tr("Pin this account to the top of every list and picker of accounts"))

    def _toggle_enabled(self, on: bool):
        a = self._acc()
        if a and bool(a["enabled"]) != on:
            self.db.update_account(a["id"], enabled=int(on))
            self.win.toast(tr("@{handle} monitoring on", handle=a["handle"]) if on else tr("@{handle} paused", handle=a["handle"]))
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

    def nav_state(self) -> dict:
        it = self.list.currentItem()
        return dict(super().nav_state(), account=it.data(Qt.UserRole) if it is not None else None, section=self.section.value())

    def restore_nav(self, state: dict) -> None:
        if state.get("account") is not None:
            self.select(state["account"])
        sec = state.get("section")
        if sec and sec in self.section.buttons and sec != self.section.value():
            self.section.buttons[sec].click()
        super().restore_nav(state)

    def _more_menu(self) -> None:
        """More's menu: Browse, Overrides, and Remove at the end, apart from the rest."""
        from PySide6.QtWidgets import QMenu
        m = QMenu(self)
        m.addAction(tr("Browse their TikTok"), self.b_open.click)
        m.addAction(tr("Overrides…"), self.b_over.click)
        m.addSeparator()
        m.addAction(tr("Stop watching and remove…"), self.b_remove.click)
        m.exec(self.b_more.mapToGlobal(self.b_more.rect().bottomLeft()))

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
        # The account focus picks the account shown, but only when the focus CHANGES: applied at every refresh,
        # it pulled the page back to that account while someone was reading another one (5 December 2026).
        fid = getattr(self.win, "focus_id", None)
        if self.focus_moved() and fid is not None and fid != self.selected and self.db.account(fid):
            self.selected = fid
        if self.unchanged((self.search.text(), self.selected)):
            if self.selected and self.isVisible() and (self.detail_empty.isVisible() or not self.d_name.isVisible()):
                self._fill_detail()  # nothing changed, but the right side is empty: fill it
            return
        q = self.search.text().strip().lower().lstrip("@")
        accs = self.db.accounts()  # pinned accounts come first, in the order they were pinned
        pins = set(pinned_ids(self.db))
        self.list_empty.setVisible(not accs)
        self.list.setVisible(bool(accs))
        self.list.blockSignals(True)
        rows = []
        for a in accs:
            if q and q not in a["handle"] and q not in (a.get("nickname") or "").lower():
                continue
            hist = [r["followers"] for r in self.db.history(a["id"], time.time() - 7 * 86400)]

            def make(a=dict(a), hist=hist, pinned=a["id"] in pins):
                w = AccountRow(a, hist)
                if pinned:
                    from .live import pin_mark
                    w.layout().insertWidget(2, pin_mark())  # after the picture and the name
                return w
            # everything the row shows: an equal one is left as it is on screen (no blink, no lost place)
            sig = (a.get("nickname"), a["handle"], a.get("avatar_path"), bool(a["is_live"]), a.get("followers"), bool(a["enabled"]),
                   a.get("last_error"), bool(a.get("user_id")), a["id"] in pins, tuple(hist), i18n.language())
            rows.append((a["id"], sig, make, None))
        sync_rows(self.list, rows)
        ids = [r[0] for r in rows]
        sel_row = ids.index(self.selected) if self.selected in ids else None
        if sel_row is None and self.list.count():
            sel_row = 0
            self.selected = self.list.item(0).data(Qt.UserRole)
        if sel_row is not None and self.list.currentRow() != sel_row:
            self.list.setCurrentRow(sel_row)
        self.list.blockSignals(False)
        self._fill_detail(refreshing=True)

    def _fill_detail(self, refreshing: bool = False):
        a = self._acc()
        has = a is not None
        if self.detail_empty.isHidden() != has:     # hidden exactly when an account is shown
            self.detail_empty.setVisible(not has)
        # the cards of the sections (shown one at a time by _show_section) are left to it: showing them all here
        # and hiding all but one there put every section on screen for a moment at each refresh (a blink)
        sections = {self.chart_card, self.posts_card, self.handover, self.library, self.relations}
        for i in range(1, self.dv.count()):
            w = self.dv.itemAt(i).widget()
            if w and w not in sections and w.isHidden() == has:
                w.setVisible(has)
        self._show_section(refreshing=refreshing)
        if not has:
            return
        self.d_avatar.set(a.get("avatar_path"), a["handle"], bool(a["is_live"]), a.get("nickname") or a["handle"])
        self.d_name.setText(flatten(a.get("nickname") or a["handle"]))
        self._show_pin(a)
        if self.handover is not None and self.handover.account_id != a["id"]:
            if self.handover.account_id is not None and self.handover.text.document().isModified():
                self.handover.save()             # what was typed for the account being left is kept, not dropped
            self.handover.set_account(a["id"])   # only when the account changes: never pull the text from under someone typing
        badges = []
        if a.get("verified"):
            badges.append(tr("verified"))   # i18n: a TikTok account with the blue tick
        if a.get("private"):
            badges.append(tr("private"))    # i18n: a TikTok account only its followers can see
        self.d_handle.setText(i18n.isolate(f"@{a['handle']}") + ("  ·  " + ", ".join(badges) if badges else ""))
        bio = flatten(a.get("signature") or "")
        self.d_bio.setText((bio[:120] + ("…" if len(bio) > 120 else "")) if bio else
                           (tr("Waiting for first check…") if not a.get("user_id") else tr("No bio")))
        self.d_bio.setToolTip(a.get("signature") or "")
        if a["is_live"]:
            self.d_pill.set(tr("LIVE"), "live")         # i18n: a badge: this account is live now
        elif not a["enabled"]:
            self.d_pill.set(tr("Paused"), "neutral")    # i18n: a badge: this account is not being checked
        elif a.get("last_error"):
            self.d_pill.set(tr("Issue"), "warning")     # i18n: a badge: the last check of this account went wrong
        else:
            self.d_pill.set(tr("Watching"), "success")  # i18n: a badge: this account is being checked
        for k, w in self.st.items():
            v = a.get(k)
            w.value.setText(human_count(v))
            w.value.setToolTip(i18n.fmt_int(v) if isinstance(v, int) else "")
        self.b_watch.setVisible(bool(a["is_live"]))
        self.d_enabled.blockSignals(True)
        self.d_enabled.setChecked(bool(a["enabled"]))
        self.d_enabled.blockSignals(False)
        parts = []
        # i18n: when each kind of check last ran for this account; {ago} is "5 min ago"
        if a.get("last_profile_ts"):
            parts.append(tr("profile checked {ago}", ago=human_ago(time.time() - a["last_profile_ts"])))
        if a.get("last_posts_ts"):
            parts.append(tr("posts checked {ago}", ago=human_ago(time.time() - a["last_posts_ts"])))
        if a.get("last_live_ts"):
            parts.append(tr("live checked {ago}", ago=human_ago(time.time() - a["last_live_ts"])))
        ov = a.get("overrides") or {}
        if ov:
            parts.append(ntr("{n} override", "{n} overrides", len(ov)))
        if a.get("last_error"):
            parts.append(tr("last issue: {error}", error=a["last_error"][:160]))
        self._show_doing()
        self.d_status.setText(" · ".join(parts) or tr("Queued for the first check."))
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
        self.latest_count.setText(tr("Showing {count} of {total}", count=i18n.fmt_int(len(posts)), total=i18n.fmt_int(total)))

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
