"""Row widgets reused across pages: activity rows and account rows."""
from __future__ import annotations

import time

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from ..logic import human_ago, human_count
from . import icons, theme
from .widgets import ElideLabel, Avatar, Pill, Sparkline, button, flatten, label
from ..i18n import tr, N_
from .. import i18n

# kind -> (icon, tone, category)
EVENT_STYLE = {
    "missed_live": ("alert", "warning", "live"), "live_reminder": ("clock", "accent", "live"),
    "digest": ("chart", "accent", "system"), "report": ("chart", "accent", "system"), "postlive": ("chart", "accent", "live"),
    "record_live": ("trending-up", "success", "live"), "gifter_back": ("heart", "live", "people"), "low_live": ("alert", "warning", "live"),
    "live_start": ("radio", "live", "live"), "live_end": ("radio", "neutral", "live"),
    "recording_start": ("record", "live", "live"), "recording_done": ("film", "success", "live"),
    "new_post": ("film", "accent", "posts"), "new_story": ("clock", "accent", "posts"), "download_done": ("download", "success", "posts"),
    "baseline": ("check", "neutral", "posts"), "post_takeoff": ("trending-up", "success", "posts"),
    "guest_join": ("users", "info", "people"), "guest_watched": ("star", "warning", "people"),
    "audience_spotted": ("eye", "warning", "people"),
    "chat_keyword": ("message", "accent", "people"),
    "profile_nickname": ("pencil", "accent", "profile"), "profile_bio": ("pencil", "accent", "profile"),
    "profile_avatar": ("image", "accent", "profile"), "followers_milestone": ("trending-up", "success", "profile"),
    "relations_change": ("users", "info", "profile"),
    "error": ("alert", "danger", "system"), "update": ("refresh-cw", "neutral", "system"),
    "app_update": ("download", "accent", "system"), "cleanup": ("trash", "neutral", "system"),
}

# The kinds of activity, as filter tabs. Whoever draws a name calls tr() on it.
CATEGORIES = [("all", N_("All")), ("live", N_("Live")), ("posts", N_("Posts")), ("profile", N_("Profile")),
              ("people", N_("Guests & audience")), ("system", N_("System"))]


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
    """One thing that happened, on two tight lines: what happened, and under it the message or
    detail, so it can be read without opening anything. Text too long for the row shortens with …
    and is in the tooltip in full."""

    HEIGHT = 40        # with a message under the headline
    HEIGHT_ONE = 26    # a headline alone

    def __init__(self, ev: dict, show_handle: bool = True, compact: bool = False):
        super().__init__()
        self.ev = ev
        ic, tone, _cat = EVENT_STYLE.get(ev["kind"], ("bell", "neutral", "system"))
        text = flatten(ev.get("title") or "")
        body = flatten(ev.get("body") or "")
        h = QHBoxLayout(self)
        h.setContentsMargins(6, 2, 8, 2)
        h.setSpacing(9)
        h.addWidget(IconChip(ic, tone, 24 if body else 20), 0, Qt.AlignVCenter)
        v = QVBoxLayout()
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        title = ElideLabel(text, "h3", Qt.ElideRight)
        title.setTextFormat(Qt.PlainText)
        v.addWidget(title)
        if body:
            b = ElideLabel(body[:300], "muted", Qt.ElideRight)
            b.setTextFormat(Qt.PlainText)
            v.addWidget(b)
        h.addLayout(v, 1)
        if not compact and ev.get("notified"):
            n = label(tr("notified"), "small")  # i18n: beside a line of the activity list: a notification was sent for it
            n.setToolTip(tr("Sent as: {how}", how=ev["notified"]))
            h.addWidget(n, 0, Qt.AlignTop)
        tl = label(human_ago(time.time() - ev["ts"]), "small")
        tl.setMinimumWidth(64)
        tl.setAlignment(Qt.AlignRight | Qt.AlignTop)
        h.addWidget(tl, 0, Qt.AlignTop)
        when = i18n.strftime("%d %b %Y %H:%M:%S", ev["ts"])
        self.setToolTip(text + (chr(10) + body if body else "") + chr(10) + when)
        # the set height, and more when the words need it: a taller script (Thai, Devanagari, Gujarati) is not cut off
        need = title.sizeHint().height() + (b.sizeHint().height() if body else 0) + 4
        self.setFixedHeight(max(self.HEIGHT if body else self.HEIGHT_ONE, need))


class AccountRow(QWidget):
    def __init__(self, a: dict, history: list[float] | None = None):
        super().__init__()
        self.account_id = a["id"]
        h = QHBoxLayout(self)
        h.setContentsMargins(6, 1, 8, 1)
        h.setSpacing(8)
        av = Avatar(24, dense=True)
        av.set(a.get("avatar_path"), a["handle"], bool(a["is_live"]), a.get("nickname") or a["handle"])
        h.addWidget(av)
        v = QVBoxLayout()
        v.setSpacing(1)
        nm = ElideLabel(flatten(a.get("nickname") or a["handle"])[:40], "h3", Qt.ElideRight)  # shortens, never clips
        v.addWidget(nm)
        sub = f"@{a['handle']}"
        if a.get("followers") is not None:
            sub = tr("@{handle} · {followers} followers", handle=a["handle"], followers=human_count(a["followers"]))
        v.addWidget(ElideLabel(sub, "small", Qt.ElideRight))
        h.addLayout(v, 1)
        if history and not a["is_live"] and len({v for v in history if v is not None}) > 1:  # flat lines say nothing; a live row needs the room for its name
            sp = Sparkline()
            sp.set(history)
            h.addWidget(sp)
        pill = Pill(dot=True)
        if not a["enabled"]:
            pill.set(tr("Disabled"), "neutral")  # i18n: an account that is not being checked
        elif a["is_live"]:
            pill.set(tr("LIVE"), "live")  # i18n: a badge: this account is live now
        elif a.get("last_error"):
            pill.set(tr("Issue"), "warning")  # i18n: a badge: the last check of this account failed
            pill.setToolTip(a["last_error"])
        elif not a.get("user_id"):
            pill.set(tr("Pending"), "neutral")  # i18n: a badge: this account has not been checked yet
        else:
            pill.set("")
        h.addWidget(pill)
