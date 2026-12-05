from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QScrollArea, QVBoxLayout, QWidget

from ... import i18n
from ..widgets import PageHeader


class Page(QWidget):
    """A page with a header and either a scrolling or fixed body."""

    def __init__(self, win, title: str, subtitle: str = "", actions=None, scroll: bool = True):
        super().__init__()
        self.win = win
        self.engine = win.engine
        self.db = win.db
        self.settings = win.settings
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        body = QWidget()
        self.body = QVBoxLayout(body)
        self.body.setContentsMargins(14, 10, 14, 10)
        self.body.setSpacing(8)
        self.header = PageHeader(title, subtitle, actions)
        self.body.addWidget(self.header)
        if scroll:
            sa = QScrollArea()
            sa.setWidgetResizable(True)
            sa.setFrameShape(QScrollArea.NoFrame)
            sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)  # last resort: nothing is ever out of reach
            sa.setWidget(body)
            outer.addWidget(sa)
            self.scroll_area = sa
        else:
            outer.addWidget(body)

    def scroll_top(self) -> None:
        sa = getattr(self, "scroll_area", None)
        if sa is not None:
            sa.verticalScrollBar().setValue(0)

    def refresh(self) -> None:  # pragma: no cover - overridden
        pass

    # -- the account focus (MainWindow.set_focus): one account on every page, or all of them ----------------
    def focus_moved(self) -> bool:
        """True once each time the account focus has changed since this page last asked. A page follows the
        focus only then: following it at every refresh pulled a page back to the focused account while
        someone was looking at another one they had opened on purpose (a toast's Watch, a right-click)."""
        fid = getattr(self.win, "focus_id", None)
        if fid == getattr(self, "_focus_seen", object()):
            return False
        self._focus_seen = fid
        return True

    def follow_focus(self, combo) -> bool:
        """Show the account in focus in this page's own account drop-down (items keyed by account id, None for
        all). True when that changed what the drop-down shows. Quietly: no change signal goes out."""
        fid = getattr(self.win, "focus_id", None)
        i = combo.findData(fid)
        if i < 0 or i == combo.currentIndex():
            return False
        combo.blockSignals(True)
        combo.setCurrentIndex(i)
        combo.blockSignals(False)
        return True

    def pick_sets_focus(self, combo) -> None:
        """An account picked in this page's drop-down becomes the focus of every page."""
        combo.activated.connect(lambda i: self.win.set_focus(combo.itemData(i)))

    # -- Back and Forward (see ui/navbar.py): what this page needs to come back as it was left ----------
    def nav_state(self) -> dict:
        """What Back needs to show this page again as it is now. Every page keeps how far down it was
        scrolled; a page with its own choices (an account, a tab) adds them."""
        sa = getattr(self, "scroll_area", None)
        return {"scroll": sa.verticalScrollBar().value() if sa is not None else 0}

    def restore_nav(self, state: dict) -> None:
        """Show this page as nav_state() described it. The scroll waits for the page to be laid out."""
        sa = getattr(self, "scroll_area", None)
        y = int((state or {}).get("scroll") or 0)
        if sa is not None and y:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, lambda: sa.verticalScrollBar().setValue(y))

    def data_signature(self, extra=()) -> tuple:
        """Cheap fingerprint of what pages show; refresh() skips the rebuild when it has not changed."""
        import time
        accs = tuple((a["id"], a["enabled"], a["is_live"], a.get("followers"), a.get("nickname"), a.get("avatar_path"),
                      a.get("last_error"), int((a.get("last_live_ts") or 0) // 60), a.get("signature"))
                     for a in self.db.accounts())
        last_ev = self.db.one("SELECT COALESCE(MAX(id),0) m FROM events")["m"]
        posts = self.db.one("SELECT COUNT(*) n, COALESCE(SUM(downloaded),0) d FROM posts")
        return (accs, last_ev, posts["n"], posts["d"], tuple(sorted(self.engine.recorders)),
                self.engine.paused, self.engine.offline, int(time.time() // 30), i18n.language(),
                getattr(self.win, "focus_id", None), tuple(extra))   # the account focus: a page shows only that account   # (what a page shows is in one language)

    def unchanged(self, extra=()) -> bool:
        sig = self.data_signature(extra)
        if sig == getattr(self, "_data_sig", None):
            return True
        self._data_sig = sig
        return False
