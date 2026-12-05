"""The navigation bar along the top of every page: whose numbers the app shows, and Back and Forward.

The bar is one line across the top of the page area. At the start, while one account is chosen in the
account switch, it says so ("Showing @nova only") with a "Show all accounts" link: a choice that narrows
every page must never be easy to miss. At the end: the account switch, then Back with the name of the screen
it returns to and Forward beside it. Right-click Back for the recent pages, as in a web browser. The same
moves are on Alt+Left and Alt+Right and on the mouse's side buttons. Each screen comes back as it was left:
the account, the tab and how far down it was scrolled (see Page.nav_state).

(Until 2.3.1 the start of the bar showed a trail of the last pages. It read as a breadcrumb, "Settings ›
Accounts › Analytics", which suggests one page sits inside another; the recent pages are on Back's menu now.)

Settings → General → "Back and Forward bar" hides Back and Forward only: the account switch is the one way to
choose the account, so it always stays.

The history itself is tthostkit.navhistory (no Qt); this file only draws it."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QMenu

from . import rtl
from .widgets import button, label, set_icon
from ..i18n import tr

RECENT = 8   # how many recent pages Back's menu offers


class NavBar(QFrame):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.setObjectName("NavBar")
        h = QHBoxLayout(self)
        h.setContentsMargins(14, 6, 14, 0)
        h.setSpacing(6)
        # while one account is chosen: say so at the start of the bar, with the way back to all of them
        self.focus_note = label("", "small")
        self.focus_note.setObjectName("FocusNote")
        self.show_all = button(tr("Show all accounts"), "users", "ghost", tr("Show every account on every page again"))
        self.show_all.setAccessibleName(tr("Show all accounts"))
        self.show_all.clicked.connect(lambda: win.set_focus(None))
        h.addWidget(self.focus_note)
        h.addWidget(self.show_all)
        h.addStretch(1)
        # the account focus: every page shows this account only, or all of them (MainWindow.set_focus)
        self.focus = QComboBox()
        self.focus.setObjectName("FocusPick")
        self.focus.setMinimumWidth(170)
        self.focus.setAccessibleName(tr("Account focus"))
        self.focus.setToolTip(tr("Show one account on every page, or all of them"))
        self.focus.activated.connect(lambda i: win.set_focus(self.focus.itemData(i)))
        self.clear_btn = button("", "x", "ghost", tr("Back to all accounts"))
        self.clear_btn.setAccessibleName(tr("Back to all accounts"))
        self.clear_btn.clicked.connect(lambda: win.set_focus(None))
        h.addWidget(self.focus)
        h.addWidget(self.clear_btn)
        h.addSpacing(10)
        self.back_btn = button(tr("Back"), "chevron-left", "ghost")
        self.back_btn.setAccessibleName(tr("Back"))
        self.back_btn.clicked.connect(win.nav_back)
        self.back_btn.setContextMenuPolicy(Qt.CustomContextMenu)
        self.back_btn.customContextMenuRequested.connect(lambda pos: self._recent_menu(self.back_btn.mapToGlobal(pos)))
        self.fwd_btn = button("", "chevron-right", "ghost")
        self.fwd_btn.setAccessibleName(tr("Forward"))
        self.fwd_btn.clicked.connect(win.nav_forward)
        h.addWidget(self.back_btn)
        h.addWidget(self.fwd_btn)
        self.setFixedHeight(36)

    def show_history(self, on: bool) -> None:
        """Back and Forward on show or not (Settings → General → Back and Forward bar). The account switch stays."""
        self.back_btn.setVisible(on)
        self.fwd_btn.setVisible(on)

    def fill_focus(self) -> None:
        """The account focus list: All accounts, then every account in the app's own order (pinned first)."""
        from .widgets import add_account
        accs = self.win.db.accounts()
        want = [None] + [a["id"] for a in accs]
        if [self.focus.itemData(i) for i in range(self.focus.count())] != want:
            self.focus.blockSignals(True)
            self.focus.clear()
            add_account(self.focus, None)
            for a in accs:
                add_account(self.focus, a)
            self.focus.blockSignals(False)
        self.show_focus()

    def show_focus(self) -> None:
        """The pick on show, the highlight and the ✕, and the note at the start of the bar, while one account is
        in focus."""
        fid = self.win.focus_id
        i = self.focus.findData(fid)
        self.focus.blockSignals(True)
        self.focus.setCurrentIndex(i if i >= 0 else 0)
        self.focus.blockSignals(False)
        self.clear_btn.setVisible(fid is not None)
        self.focus.setProperty("focused", "true" if fid is not None else "false")
        from .widgets import repolish
        repolish(self.focus)
        acc = self.win.db.account(fid) if fid is not None else None
        # i18n: at the top of every page while one account is chosen in the account switch
        self.focus_note.setText(tr("Showing @{handle} only", handle=acc["handle"]) if acc else "")
        self.focus_note.setVisible(acc is not None)
        self.show_all.setVisible(acc is not None)

    def retint(self) -> None:
        set_icon(self.back_btn, rtl.icon_name("chevron-left"))
        set_icon(self.fwd_btn, rtl.icon_name("chevron-right"))
        set_icon(self.show_all, "users")

    def update_state(self) -> None:
        """Back and Forward on or off, with what they lead to in their tooltips."""
        hist, win = self.win.history, self.win
        back, ahead = hist.peek_back(), hist.peek_forward()
        self.back_btn.setEnabled(back is not None)
        self.fwd_btn.setEnabled(ahead is not None)
        # i18n: {page} is the name of a page: Dashboard, Analytics...
        self.back_btn.setToolTip(tr("Back to {page} (Alt+Left). Right-click for the recent pages.", page=win.page_name(back["page"]))
                                 if back else tr("Nothing to go back to yet"))
        self.fwd_btn.setToolTip(tr("Forward to {page} (Alt+Right)", page=win.page_name(ahead["page"])) if ahead else tr("Nothing ahead"))
        self.retint()

    def _recent_menu(self, at) -> None:
        """The pages Back passes through, newest first, each a click away (as a web browser's Back menu)."""
        trail = self.win.history.trail(RECENT)
        if not trail:
            return
        m = QMenu(self)
        for steps, e in enumerate(reversed(trail), start=1):
            a = m.addAction(self.win.page_name(e["page"]))
            a.triggered.connect(lambda _=False, n=steps: self.win.nav_jump(n))
        m.exec(at)


__all__ = ["NavBar", "RECENT"]
