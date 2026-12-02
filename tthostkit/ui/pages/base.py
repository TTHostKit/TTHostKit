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

    def data_signature(self, extra=()) -> tuple:
        """Cheap fingerprint of what pages show; refresh() skips the rebuild when it has not changed."""
        import time
        accs = tuple((a["id"], a["enabled"], a["is_live"], a.get("followers"), a.get("nickname"), a.get("avatar_path"),
                      a.get("last_error"), int((a.get("last_live_ts") or 0) // 60), a.get("signature"))
                     for a in self.db.accounts())
        last_ev = self.db.one("SELECT COALESCE(MAX(id),0) m FROM events")["m"]
        posts = self.db.one("SELECT COUNT(*) n, COALESCE(SUM(downloaded),0) d FROM posts")
        return (accs, last_ev, posts["n"], posts["d"], tuple(sorted(self.engine.recorders)),
                self.engine.paused, self.engine.offline, int(time.time() // 30), i18n.language(), tuple(extra))   # (what a page shows is in one language)

    def unchanged(self, extra=()) -> bool:
        sig = self.data_signature(extra)
        if sig == getattr(self, "_data_sig", None):
            return True
        self._data_sig = sig
        return False
