"""First-run setup: four short steps shown once, when the app has no accounts and setup was never shown.

Every switch here is an existing setting and saves as it is changed, exactly like the Settings page. Nothing is
asked about who the person is. `open(win)` shows it again at any time (Settings → Essentials → "Run setup again").
"""
from __future__ import annotations

import shutil
import threading
from pathlib import Path

from PySide6.QtCore import QDir, Qt, QTimer, Signal
from PySide6.QtWidgets import (QDialog, QFileDialog, QFrame, QHBoxLayout, QLineEdit, QPushButton, QStackedWidget,
                               QVBoxLayout, QWidget)

from .. import paths
from ..logic import not_usernames_text, split_handles
from ..settings_schema import FIELDS
from . import rtl, theme
from .widgets import Card, ElideLabel, button, hsep, label
from .. import i18n
from ..i18n import N_, tr

STEPS = [  # (title, one line under it)
    (N_("Add an account"), N_("Paste an @username or a profile link. Only public accounts can be watched, and no TikTok login is used.")),
    (N_("What to record"), N_("Choose what is saved to this computer by itself. Each account can have its own choice later.")),
    (N_("Alerts"), N_("Choose what this computer tells you about, and when it stays quiet.")),
    (N_("On your phone"), N_("TT HostKit can also open in your phone's browser: who is live, replays with chat, gifters and analytics.\n"
                             "It works on your own Wi-Fi only, and stays off until you switch it on.")),
]
WIDTH, HEIGHT = 680, 600


def should_show(settings, db) -> bool:
    """Shown once: only when setup was never shown, there are no accounts, and this is not a demo run."""
    if paths.env("DEMO") or settings.setup_done():
        return False
    try:
        return not db.accounts()
    except Exception:  # noqa: BLE001 - a setup that cannot tell must not get in the way of starting
        return False


def maybe_open(win) -> None:
    """Called once at start-up. Does nothing when the window started hidden in the tray: it waits for a start
    the person can see."""
    if win.isVisible() and should_show(win.settings, win.db):
        QTimer.singleShot(500, win, lambda: open(win))


def open(win) -> "SetupDialog":  # noqa: A001 - the name the rest of the app calls
    """Show the setup over the main window (again, if it is already open)."""
    old = getattr(win, "_firstrun", None)
    if old is not None:
        try:
            if old.isVisible():
                old.raise_()
                old.activateWindow()
                return old
        except RuntimeError:
            pass  # closed and deleted
    d = SetupDialog(win)
    win._firstrun = d
    d.open()
    return d


def free_space_text(folder) -> str:
    """"12.4 GB free of 238 GB" for the drive a folder is (or will be) on; says so when it cannot be read."""
    p = Path(str(folder))
    for cand in (p, *p.parents):   # the folder may not exist yet: its nearest existing parent is on the same drive
        try:
            if cand.exists():
                u = shutil.disk_usage(cand)
                return tr("{free} GB free of {total} GB", free=i18n.fmt_num(u.free / 1e9, 1), total=i18n.fmt_num(u.total / 1e9, 0))
        except OSError:
            break
    return tr("Free space unknown")


class SetupDialog(QDialog):
    _space = Signal(str, str)   # (which folder row, text): free space is read off the UI thread

    def __init__(self, win):
        super().__init__(win)
        self.win, self.settings, self.db, self.engine = win, win.settings, win.db, win.engine
        self.setWindowTitle(tr("Set up TT HostKit"))
        self.setModal(True)
        self.setFixedSize(WIDTH, HEIGHT)
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self._getters: dict[str, callable] = {}
        self._folder_rows: dict[str, tuple] = {}
        self._space.connect(self._show_space)
        t = theme.current()

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 20, 24, 16)
        outer.setSpacing(10)
        # The language, before any other text: shown on the first step only.
        from .langpick import LanguagePicker
        self.lang_row = QWidget()
        lr = QHBoxLayout(self.lang_row)
        lr.setContentsMargins(0, 0, 0, 0)
        lr.addStretch(1)
        self.language_picker = LanguagePicker(self.settings)
        lr.addWidget(self.language_picker)
        outer.addWidget(self.lang_row)
        win.on_language(self._language_changed)
        top = QHBoxLayout()
        top.setSpacing(10)
        self.title = label("", "title")
        self.title.setStyleSheet("font-size: 18px; font-weight: 600;")
        top.addWidget(self.title, 1)
        self.step_text = label("", "small")
        self.step_text.setAccessibleName(tr("Progress"))
        top.addWidget(self.step_text, 0, Qt.AlignVCenter)
        outer.addLayout(top)
        bars = QHBoxLayout()
        bars.setSpacing(6)
        self._bars: list[QFrame] = []
        for _ in STEPS:
            b = QFrame()
            b.setFixedHeight(4)
            self._bars.append(b)
            bars.addWidget(b, 1)
        outer.addLayout(bars)
        self._bar_on = f"background: {t.accent}; border-radius: 2px;"
        self._bar_off = f"background: {t.border_strong}; border-radius: 2px;"
        self.sub = label("", "muted", wrap=True)
        self.sub.setMinimumHeight(self.sub.fontMetrics().lineSpacing() * 2 + 2)
        self.sub.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        outer.addWidget(self.sub)

        self.stack = QStackedWidget()
        for build in (self._step_account, self._step_record, self._step_alerts, self._step_phone):
            self.stack.addWidget(build())
        outer.addWidget(self.stack, 1)

        outer.addWidget(hsep())
        foot = QHBoxLayout()
        foot.setSpacing(8)
        self.skip_btn = button(tr("Skip setup"), "", "ghost", tr("Close the setup. Everything here can be changed later in Settings"))
        self.back_btn = button(tr("Back"), rtl.icon_name("chevron-left"), "", tr("Go back one step. Nothing is undone"))
        self.next_btn = button(tr("Next"), "", "primary", tr("Go to the next step"))
        for b, name in ((self.skip_btn, tr("Skip setup")), (self.back_btn, tr("Back")), (self.next_btn, tr("Next"))):
            b.setAccessibleName(name)
            b.setAutoDefault(False)   # Enter is handled in keyPressEvent, so it can add an account on step 1
        self.skip_btn.clicked.connect(self.reject)
        self.back_btn.clicked.connect(lambda: self._go(self.stack.currentIndex() - 1))
        self.next_btn.clicked.connect(self._next)
        foot.addWidget(self.skip_btn)
        foot.addStretch(1)
        foot.addWidget(self.back_btn)
        foot.addWidget(self.next_btn)
        outer.addLayout(foot)
        self.setTabOrder(self.next_btn, self.back_btn)
        self.setTabOrder(self.back_btn, self.skip_btn)
        self._go(0)

    # -- moving between steps -----------------------------------------------------
    def _go(self, i: int) -> None:
        i = max(0, min(len(STEPS) - 1, i))
        self.stack.setCurrentIndex(i)
        title, sub = STEPS[i]
        self.title.setText(tr(title))
        self.sub.setText(tr(sub))
        self.lang_row.setVisible(i == 0)
        self.step_text.setText(tr("Step {i} of {count}", i=i + 1, count=len(STEPS)))
        for n, b in enumerate(self._bars):
            b.setStyleSheet(self._bar_on if n <= i else self._bar_off)
        last = i == len(STEPS) - 1
        self.back_btn.setEnabled(i > 0)
        self.next_btn.setText(tr("Finish") if last else tr("Next"))
        self.next_btn.setAccessibleName(tr("Finish") if last else tr("Next"))
        self.next_btn.setToolTip(tr("Close the setup and start using TT HostKit") if last else tr("Go to the next step"))
        self.skip_btn.setVisible(not last)
        if i == 0:
            self.handle_edit.setFocus()
        else:
            self.next_btn.setFocus()
        if i == 1:
            self._read_space()

    def _next(self) -> None:
        i = self.stack.currentIndex()
        if i == 0 and self.handle_edit.text().strip() and not self._add():
            return   # what was typed is not a username: say so instead of moving on without it
        if i == len(STEPS) - 1:
            self.accept()
        else:
            self._go(i + 1)

    def keyPressEvent(self, e) -> None:
        if e.key() in (Qt.Key_Return, Qt.Key_Enter):
            f = self.focusWidget()
            if isinstance(f, QPushButton):
                f.click()
            elif f is self.handle_edit and self.handle_edit.text().strip():
                self._add()
            else:
                self._next()
            return
        super().keyPressEvent(e)   # Esc closes, like "Skip setup"

    def done(self, r: int) -> None:
        """Finished, skipped or closed: either way it has been shown, and it is not shown by itself again."""
        self.settings.mark_setup_done()
        self.win.off_language(self._language_changed)
        pairing = getattr(self, "pairing", None)
        if pairing is not None:
            pairing.shutdown()
        super().done(r)

    # -- small pieces ---------------------------------------------------------------
    def _setting_row(self, key: str, title: str, help_text: str = "", show_help: bool = True) -> QWidget:
        """One existing setting as a row: its question, its usual help, and its usual editor. Saves on change."""
        from .pages.settings_page import make_editor
        f = FIELDS[key]
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(12, 7, 12, 7)
        h.setSpacing(14)
        tv = QVBoxLayout()
        tv.setSpacing(1)
        name = label(title, wrap=True)
        name.setStyleSheet("font-weight: 600;")
        tv.addWidget(name)
        if show_help and (help_text or f.help):
            tv.addWidget(label(help_text or tr(f.help), "small", wrap=True))
        h.addLayout(tv, 1)
        ed, getter = make_editor(f, self.settings.get(key), lambda key=key: self._save(key))
        ed.setAccessibleName(title)
        ed.setToolTip(tr(f.help) or title)
        h.addWidget(ed, 0, Qt.AlignRight | Qt.AlignVCenter)
        self._getters[key] = getter
        w.editor = ed
        return w

    def _save(self, key: str) -> None:
        self.settings.set(key, self._getters[key]())
        if key == "notify.quiet_enabled":
            self._quiet_state()

    def _card(self, rows: list[QWidget]) -> Card:
        c = Card(pad=4, spacing=0)
        for i, r in enumerate(rows):
            if i:
                c.add(hsep())
            c.add(r)
        return c

    @staticmethod
    def _page(*widgets) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 4, 0, 0)
        v.setSpacing(10)
        for x in widgets:
            v.addWidget(x)
        v.addStretch(1)
        return w

    def _language_changed(self, _code: str) -> None:
        """The language was changed here: this window is made again in the new language, at the same step."""
        typed, step, win = self.handle_edit.text(), self.stack.currentIndex(), self.win
        self.close()

        def again() -> None:
            win._firstrun = None
            d = open(win)
            d.handle_edit.setText(typed)
            d._go(step)
        QTimer.singleShot(0, win, again)

    # -- step 1: an account -----------------------------------------------------------
    def _step_account(self) -> QWidget:
        row = QWidget()
        h = QHBoxLayout(row)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)
        self.handle_edit = QLineEdit()
        self.handle_edit.setPlaceholderText("@username  ·  https://www.tiktok.com/@username")
        self.handle_edit.setAccessibleName(tr("Username or profile link"))
        self.handle_edit.setToolTip(tr("An @username or a profile link. Several can be separated by commas"))
        self.handle_edit.setClearButtonEnabled(True)
        self.handle_edit.textChanged.connect(self._preview)
        h.addWidget(self.handle_edit, 1)
        self.add_btn = button(tr("Add"), "plus", "", tr("Start watching this account"))
        self.add_btn.setAccessibleName(tr("Add account"))
        self.add_btn.setAutoDefault(False)
        self.add_btn.clicked.connect(self._add)
        h.addWidget(self.add_btn)
        self.add_note = label("", "small", wrap=True)
        self.watching = label("", "", wrap=True)
        self.watching.setAccessibleName(tr("Accounts being watched"))
        hint = label(tr("You can add more accounts at any time on the Accounts page. Leave this empty to add one later."),
                     "small", wrap=True)
        self._show_watching()
        return self._page(row, self.add_note, self.watching, hint)

    def _add(self) -> bool:
        """The same three steps as "Add accounts" on the Accounts page: read the handles, add each, tell the engine."""
        handles, rejected = split_handles(self.handle_edit.text())
        left = not_usernames_text(rejected)
        if not handles:
            note = tr("That does not look like a username. Paste something like @username or a profile link.")
            self.add_note.setText(note + (" " + tr("{text}.", text=left) if left else ""))  # i18n: a full stop after a sentence
            return False
        for hnd in handles:
            self.db.add_account(hnd)
        self.engine.accounts_changed.emit()
        self.handle_edit.clear()
        self.add_note.setText(tr("Added. The first check is starting.") + (" " + tr("{text}.", text=left) if left else ""))
        self._show_watching()
        try:
            self.win.schedule_refresh()
        except Exception:  # noqa: BLE001 - the pages refresh on their own timer as well
            pass
        return True

    def _preview(self, _text: str = "") -> None:
        """While typing: what would be added and what would not, when it is more than one plain username."""
        handles, rejected = split_handles(self.handle_edit.text())
        if not rejected and len(handles) < 2:
            self.add_note.setText("")
            return
        names = ", ".join("@" + h for h in handles[:6])
        will = ""
        if handles:
            will = (tr("Will add: {names} and {n} more.", names=names, n=len(handles) - 6) if len(handles) > 6
                    else tr("Will add: {names}.", names=names)) + " "
        left = not_usernames_text(rejected)
        self.add_note.setText(will + (tr("{text}.", text=left) if left else ""))

    def _show_watching(self) -> None:
        names = ["@" + str(a.get("handle") or "") for a in self.db.accounts()]
        if not names:
            self.watching.setText(tr("No accounts yet."))
        elif len(names) <= 6:
            self.watching.setText(tr("Watching now: {names}", names=", ".join(names)))
        else:
            self.watching.setText(tr("Watching now: {names} and {more} more", names=", ".join(names[:6]), more=len(names) - 6))

    # -- step 2: what to record -------------------------------------------------------
    def _step_record(self) -> QWidget:
        switches = self._card([
            self._setting_row("live.auto_record", tr("Record lives automatically")),
            self._setting_row("posts.auto_download", tr("Save new posts")),
        ])
        folders = self._card([
            self._folder_row("storage.recordings", tr("Recorded lives go to")),
            self._folder_row("storage.downloads", tr("Saved posts go to")),
        ])
        self.folder_note = label("", "small", wrap=True)
        return self._page(switches, folders, self.folder_note)

    def _folder_of(self, key: str) -> str:
        dp = self.settings.data_paths()
        return str({"storage.recordings": dp.recordings, "storage.downloads": dp.downloads}[key])

    def _folder_row(self, key: str, title: str) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(12, 7, 12, 7)
        h.setSpacing(14)
        tv = QVBoxLayout()
        tv.setSpacing(1)
        name = label(title)
        name.setStyleSheet("font-weight: 600;")
        tv.addWidget(name)
        path = ElideLabel(self._folder_of(key), "mono", Qt.ElideMiddle)
        path.setAccessibleName(title)
        tv.addWidget(path)
        space = label(tr("Reading free space…"), "small")
        tv.addWidget(space)
        h.addLayout(tv, 1)
        change = button(tr("Change…"), "folder-open", "", tr("Choose another folder. It is used the next time TT HostKit starts"))
        change.setAccessibleName(tr("Change the folder: {title}", title=title))
        change.setAutoDefault(False)
        change.clicked.connect(lambda _c=False, key=key: self._choose(key))
        h.addWidget(change, 0, Qt.AlignRight | Qt.AlignVCenter)
        self._folder_rows[key] = (path, space)
        return w

    def _choose(self, key: str) -> None:
        p = QFileDialog.getExistingDirectory(self, FIELDS[key].label, self._folder_of(key))
        if not p:
            return
        self.settings.set(key, QDir.toNativeSeparators(p))
        self._folder_rows[key][0].setText(self._folder_of(key))
        self.folder_note.setText(tr("The new folder is used the next time TT HostKit starts. Files already saved are not moved."))
        self._read_space()

    def _read_space(self) -> None:
        todo = {k: self._folder_of(k) for k in self._folder_rows}

        def work() -> None:   # a drive that has gone away can take seconds to answer
            for k, folder in todo.items():
                try:
                    self._space.emit(k, free_space_text(folder))
                except RuntimeError:
                    return  # the dialog was closed
        threading.Thread(target=work, daemon=True).start()

    def _show_space(self, key: str, text: str) -> None:
        row = self._folder_rows.get(key)
        if row is not None:
            row[1].setText(text)

    # -- step 3: alerts ---------------------------------------------------------------
    def _step_alerts(self) -> QWidget:
        events = self._card([
            self._setting_row("notify.ev.live_start.toast", tr("Tell me when someone goes live"), tr("A pop-up on this computer when an account you watch starts a live.")),
            self._setting_row("notify.ev.new_post.toast", tr("Tell me about new posts"), tr("A pop-up on this computer when an account you watch posts a video or photo.")),
        ])
        self._quiet_rows = [self._setting_row("notify.quiet_start", tr("Quiet from"), show_help=False),
                            self._setting_row("notify.quiet_end", tr("Quiet until"), show_help=False)]
        quiet = self._card([self._setting_row("notify.quiet_enabled", tr("Quiet hours"), tr("For example overnight. Everything is still listed in Activity."))]
                           + self._quiet_rows)
        self._quiet_state()
        note = label(tr("What happens during quiet hours, alerts on your phone and every other kind of alert are in Settings → Notifications."),
                     "small", wrap=True)
        return self._page(events, quiet, note)

    def _quiet_state(self) -> None:
        on = bool(self.settings.get("notify.quiet_enabled"))
        from PySide6.QtWidgets import QGraphicsOpacityEffect
        for r in self._quiet_rows:
            r.setEnabled(on)
            if on:
                r.setGraphicsEffect(None)
            else:   # the two times are plainly out of use while quiet hours are off
                fade = QGraphicsOpacityEffect(r)
                fade.setOpacity(0.4)
                r.setGraphicsEffect(fade)

    # -- step 4: the phone ------------------------------------------------------------
    def _step_phone(self) -> QWidget:
        from .pages.settings_page import PhonePairing
        switch = self._card([self._setting_row("companion.enabled", tr("Phone app"),
                                               tr("Lets a phone you pair open TT HostKit in its browser. Off: nothing is served."))])
        box = Card(pad=14)
        self.pairing = PhonePairing(self.settings, self.engine, self.win.toast, steps=False, switch_above=True)
        box.add(self.pairing)
        return self._page(switch, box)
