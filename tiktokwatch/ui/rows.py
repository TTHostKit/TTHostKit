"""Row widgets reused across pages: activity rows and account rows."""
from __future__ import annotations

import time

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from ..logic import human_ago, human_count
from . import icons, theme
from .widgets import ElideLabel, Avatar, Pill, Sparkline, button, flatten, label

# kind -> (icon, tone, category)
EVENT_STYLE = {
    "digest": ("chart", "accent", "system"),
    "live_start": ("radio", "live", "live"), "live_end": ("radio", "neutral", "live"),
    "recording_start": ("record", "live", "live"), "recording_done": ("film", "success", "live"),
    "new_post": ("film", "accent", "posts"), "new_story": ("clock", "accent", "posts"), "download_done": ("download", "success", "posts"),
    "baseline": ("check", "neutral", "posts"),
    "guest_join": ("users", "info", "people"), "guest_watched": ("star", "warning", "people"),
    "audience_spotted": ("eye", "warning", "people"),
    "chat_keyword": ("message", "accent", "people"),
    "profile_nickname": ("pencil", "accent", "profile"), "profile_bio": ("pencil", "accent", "profile"),
    "profile_avatar": ("image", "accent", "profile"), "followers_milestone": ("trending-up", "success", "profile"),
    "relations_change": ("users", "info", "profile"),
    "error": ("alert", "danger", "system"), "update": ("refresh-cw", "neutral", "system"),
}

CATEGORIES = [("all", "All"), ("live", "Live"), ("posts", "Posts"), ("profile", "Profile"),
              ("people", "Guests & audience"), ("system", "System")]


def kinds_for(category: str) -> list[str] | None:
    if category == "all":
        return None
    return [k for k, v in EVENT_STYLE.items() if v[2] == category]


def tone_color(tone: str) -> str:
    t = theme.current()
    return {"live": t.live, "accent": t.accent if not t.dark else "#A99FFF", "success": t.success,
            "warning": t.warning, "danger": t.danger, "info": t.info, "neutral": t.muted}.get(tone, t.muted)


class IconChip(QLabel):
    def __init__(self, icon: str, tone: str, size: int = 34):
        super().__init__()
        col = QColor(tone_color(tone))
        self.setFixedSize(size, size)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet(f"background: rgba({col.red()},{col.green()},{col.blue()},38); border-radius: {size // 2 - 4}px;")
        self.setPixmap(icons.pixmap(icon, col.name(), int(size * 0.5)))


class EventRow(QWidget):
    def __init__(self, ev: dict, show_handle: bool = True, compact: bool = False):
        super().__init__()
        self.ev = ev
        ic, tone, _cat = EVENT_STYLE.get(ev["kind"], ("bell", "neutral", "system"))
        h = QHBoxLayout(self)
        h.setContentsMargins(6, 5 if compact else 7, 6, 5 if compact else 7)
        h.setSpacing(12)
        h.addWidget(IconChip(ic, tone, 30 if compact else 36), 0, Qt.AlignTop)
        v = QVBoxLayout()
        v.setSpacing(2)
        title = label(flatten(ev.get("title") or ""), "h3", wrap=True)
        title.setTextFormat(Qt.PlainText)
        title.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        v.addWidget(title)
        body = flatten(ev.get("body") or "")
        if body:
            b = label(body[:220], "muted", wrap=True)
            b.setTextFormat(Qt.PlainText)
            b.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
            if compact:
                b.setMaximumHeight(b.fontMetrics().lineSpacing() * 2 + 2)
            v.addWidget(b)
        h.addLayout(v, 1)
        right = QVBoxLayout()
        right.setSpacing(4)
        tl = label(human_ago(time.time() - ev["ts"]), "small")
        tl.setToolTip(time.strftime("%d %b %Y %H:%M:%S", time.localtime(ev["ts"])))
        tl.setAlignment(Qt.AlignRight)
        right.addWidget(tl)
        if not compact and ev.get("notified"):
            n = label("notified · " + ev["notified"], "small")
            n.setAlignment(Qt.AlignRight)
            right.addWidget(n)
        right.addStretch(1)
        h.addLayout(right)


class AccountRow(QWidget):
    def __init__(self, a: dict, history: list[float] | None = None):
        super().__init__()
        self.account_id = a["id"]
        h = QHBoxLayout(self)
        h.setContentsMargins(8, 3, 10, 3)
        h.setSpacing(12)
        av = Avatar(32)
        av.set(a.get("avatar_path"), a["handle"], bool(a["is_live"]), a.get("nickname") or a["handle"])
        h.addWidget(av)
        v = QVBoxLayout()
        v.setSpacing(1)
        nm = ElideLabel(flatten(a.get("nickname") or a["handle"])[:40], "h3", Qt.ElideRight)  # shortens, never clips
        v.addWidget(nm)
        sub = f"@{a['handle']}"
        if a.get("followers") is not None:
            sub += f" · {human_count(a['followers'])} followers"
        v.addWidget(ElideLabel(sub, "small", Qt.ElideRight))
        h.addLayout(v, 1)
        if history and not a["is_live"] and len({v for v in history if v is not None}) > 1:  # flat lines say nothing; a live row needs the room for its name
            sp = Sparkline()
            sp.set(history)
            h.addWidget(sp)
        pill = Pill(dot=True)
        if not a["enabled"]:
            pill.set("Disabled", "neutral")
        elif a["is_live"]:
            pill.set("LIVE", "live")
        elif a.get("last_error"):
            pill.set("Issue", "warning")
            pill.setToolTip(a["last_error"])
        elif not a.get("user_id"):
            pill.set("Pending", "neutral")
        else:
            pill.set("")
        h.addWidget(pill)
