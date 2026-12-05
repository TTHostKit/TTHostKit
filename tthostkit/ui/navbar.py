"""The navigation bar along the top of every page: where you came from, and Back and Forward.

The bar is one line across the top of the page area. At the start it shows the trail (the last screens
Back passes through, then the page on show), each one a click away; at the end, Back with the name of
the screen it returns to and Forward beside it. The same moves are on Alt+Left and Alt+Right and on the
mouse's side buttons, so a user can go back without looking for anything. Each screen comes back as it was
left: the account, the tab and how far down it was scrolled (see Page.nav_state).

The history itself is tthostkit.navhistory (no Qt); this file only draws it."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QLabel, QPushButton

from . import rtl
from .widgets import button, label, set_icon
from ..i18n import tr

TRAIL = 3   # how many earlier screens the trail shows


class NavBar(QFrame):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.setObjectName("NavBar")
        h = QHBoxLayout(self)
        h.setContentsMargins(14, 6, 14, 0)
        h.setSpacing(4)
        self.trail_lay = QHBoxLayout()
        self.trail_lay.setSpacing(2)
        h.addLayout(self.trail_lay)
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
        self.fwd_btn = button("", "chevron-right", "ghost")
        self.fwd_btn.setAccessibleName(tr("Forward"))
        self.fwd_btn.clicked.connect(win.nav_forward)
        h.addWidget(self.back_btn)
        h.addWidget(self.fwd_btn)
        self._crumbs: list = []
        self.setFixedHeight(36)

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
        """The pick on show, and the ✕ and the highlight while one account is in focus."""
        fid = self.win.focus_id
        i = self.focus.findData(fid)
        self.focus.blockSignals(True)
        self.focus.setCurrentIndex(i if i >= 0 else 0)
        self.focus.blockSignals(False)
        self.clear_btn.setVisible(fid is not None)
        self.focus.setProperty("focused", "true" if fid is not None else "false")
        from .widgets import repolish
        repolish(self.focus)

    def retint(self) -> None:
        set_icon(self.back_btn, rtl.icon_name("chevron-left"))
        set_icon(self.fwd_btn, rtl.icon_name("chevron-right"))

    def update_state(self) -> None:
        """Show the history as it is now: the trail, and Back and Forward on or off with what they lead to."""
        hist, win = self.win.history, self.win
        back, ahead = hist.peek_back(), hist.peek_forward()
        self.back_btn.setEnabled(back is not None)
        self.fwd_btn.setEnabled(ahead is not None)
        # i18n: {page} is the name of a page: Dashboard, Analytics...
        self.back_btn.setToolTip(tr("Back to {page} (Alt+Left)", page=win.page_name(back["page"])) if back else tr("Nothing to go back to yet"))
        self.fwd_btn.setToolTip(tr("Forward to {page} (Alt+Right)", page=win.page_name(ahead["page"])) if ahead else tr("Nothing ahead"))
        self.retint()
        for w in self._crumbs:
            self.trail_lay.removeWidget(w)
            w.hide()             # at once: deleteLater alone left the old trail drawn under the new one
            w.deleteLater()      # (kept in the bar until then: taken out of it, a widget is a window of its own)
        self._crumbs = []
        trail = hist.trail(TRAIL)
        for i, e in enumerate(trail):
            steps = len(trail) - i     # how many times Back would be pressed to get there
            b = QPushButton(win.page_name(e["page"]))
            b.setProperty("kind", "crumb")
            b.setCursor(Qt.PointingHandCursor)
            b.setToolTip(tr("Go back to {page}", page=win.page_name(e["page"])))
            b.clicked.connect(lambda _=False, n=steps: win.nav_jump(n))
            self._add(b)
            self._add(label("›", "muted"))
        here = label(win.page_name(win.current_key or ""), "small")
        here.setObjectName("NavHere")
        self._add(here)

    def _add(self, w) -> None:
        self.trail_lay.addWidget(w)
        self._crumbs.append(w)


__all__ = ["NavBar", "TRAIL"]
