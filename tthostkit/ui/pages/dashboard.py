"""The home screen: a strip of numbers that change, then a set of sections. A section is there only when
it has something to say; the user can hide sections and put them in another order (Customise).

What the sections say comes from `tthostkit.home` (no Qt there), read on a helper thread, so the page is on
screen at once and fills in. Nothing here remembers a size: every card is placed afresh from the width the
page has, at its own readable height, and the page scrolls. So there is nothing that could come back
squashed after the window was small, minimised or in the tray."""
from __future__ import annotations

import logging
import threading
import time
from pathlib import Path

from PySide6.QtCore import QRect, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QComboBox, QDialog, QFrame, QHBoxLayout, QLayout, QListWidget, QListWidgetItem,
                               QProgressBar, QToolTip, QVBoxLayout, QWidget)

from ... import home
from ...logic import human_ago
from ..dive import account_menu, event_menu, goto_live, on_right_click
from ..rows import EventRow, IconChip
from ..widgets import (AreaChart, Avatar, Card, CardHeader, ElideLabel, EmptyState, FlowLayout, Pill, Segmented, StatCard,
                       T, TileLayout, add_account, button, flatten, frozen, label)
from .base import Page
from ... import i18n
from ...i18n import tr, ntr
from .. import rtl

log = logging.getLogger("dashboard")

CARD_MIN = 320     # the narrowest a section is ever drawn: below this its rows would not read
MAX_COLS = 3


def greeting() -> str:
    h = time.localtime().tm_hour
    return tr("Good morning") if h < 12 else tr("Good afternoon") if h < 18 else tr("Good evening")


def _set(lbl, text: str) -> None:
    if lbl.text() != text:
        lbl.setText(text)


# -- layout ------------------------------------------------------------------------------------------
class ColumnsLayout(QLayout):
    """Cards in as many equal columns as fit (never narrower than `min_width` each, at most `max_cols`), each
    card at the height its own content needs. The cards are shared out so that the columns end as near to
    level as these cards allow (the tallest column is as short as it can be), each column keeping the order
    given to `set_order` from top to bottom and the first card staying top left. One column when
    the page is narrow. Hidden cards take no room.
    Everything is worked out from the width at hand each time: no size is remembered."""

    def __init__(self, parent=None, min_width: int = CARD_MIN, spacing: int = 10, max_cols: int = MAX_COLS):
        super().__init__(parent)
        self._items: list = []
        self._order: list[QWidget] | None = None
        self._min, self._gap, self._max = min_width, spacing, max_cols
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item) -> None:
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, i: int):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i: int):
        return self._items.pop(i) if 0 <= i < len(self._items) else None

    def set_order(self, widgets: list[QWidget]) -> None:
        self._order = list(widgets)
        self.invalidate()

    def hasHeightForWidth(self) -> bool:
        return True

    def expandingDirections(self):
        return Qt.Horizontal

    def _live(self) -> list:
        items = [i for i in self._items if not i.isEmpty()]
        if self._order is not None:
            place = {id(w): n for n, w in enumerate(self._order)}
            items.sort(key=lambda i: place.get(id(i.widget()), len(place)))
        return items

    def columns(self, width: int) -> int:
        n = len(self._live())
        c = max(1, (width + self._gap) // (self._min + self._gap))
        return max(1, min(c, self._max, n or 1))

    @staticmethod
    def _height(item, width: int) -> int:
        w = item.widget()
        if w is None:
            return item.sizeHint().height()
        h = w.heightForWidth(width) if w.hasHeightForWidth() else w.sizeHint().height()
        return max(h, w.minimumSizeHint().height(), w.minimumHeight())

    @staticmethod
    def share_out(heights: list[int], cols: int, gap: int) -> list[int]:
        """The column of each card. Putting each card in the column that is shortest so far (what this layout
        did before) can leave one column ending far above another, with a large empty area under it. So with
        few cards every way of sharing them out is tried, and the one whose tallest column is shortest wins;
        between equals, the one whose shortest column is tallest, then the one nearest to reading order."""
        n = len(heights)
        if cols <= 1 or n <= 1:
            return [0] * n
        greedy, tops = [], [0] * cols
        for h in heights:
            c = min(range(cols), key=lambda k: tops[k])
            greedy.append(c)
            tops[c] += h + gap
        if cols ** (n - 1) > 20000:        # more cards than a home screen has: the simple way is good enough
            return greedy
        best, best_key = greedy, None
        pick = [0] * n                     # the first card stays top left

        def walk(i: int, tops: list[int]) -> None:
            nonlocal best, best_key
            if best_key is not None and max(tops) > best_key[0]:
                return                     # already taller than the best found
            if i == n:
                key = (max(tops), -min(tops), tuple(pick))
                if best_key is None or key < best_key:
                    best, best_key = list(pick), key
                return
            for c in range(cols):
                pick[i] = c
                tops[c] += heights[i] + gap
                walk(i + 1, tops)
                tops[c] -= heights[i] + gap
        first = [0] * cols
        first[0] = heights[0] + gap
        walk(1, first)
        return best

    def _place(self, rect: QRect, dry: bool) -> int:
        live = self._live()
        if not live:
            return 0
        cols = self.columns(rect.width())
        wd = max(1, (rect.width() - (cols - 1) * self._gap) // cols)
        heights = [self._height(it, wd) for it in live]
        tops = [0] * cols
        for it, h, c in zip(live, heights, self.share_out(heights, cols, self._gap)):
            if not dry:
                it.setGeometry(QRect(rect.x() + c * (wd + self._gap), rect.y() + tops[c], wd, h))
            tops[c] += h + self._gap
        return max(0, max(tops) - self._gap)

    def heightForWidth(self, width: int) -> int:
        return self._place(QRect(0, 0, width, 0), dry=True)

    def sizeHint(self) -> QSize:
        return QSize(self._min * 2 + self._gap, self.heightForWidth(self._min * 2 + self._gap))

    def minimumSize(self) -> QSize:
        return QSize(self._min, max((self._height(i, self._min) for i in self._live()), default=0))

    def setGeometry(self, rect: QRect) -> None:
        super().setGeometry(rect)
        self._place(rect, dry=False)


class RowList(QWidget):
    """Rows kept by a key: when the list is given again, a row that has not changed is left exactly as it
    is, one that changed is told its new values (or made anew), and only rows that have gone are removed."""

    def __init__(self, spacing: int = 2):
        super().__init__()
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(spacing)
        self._w: dict = {}
        self._d: dict = {}

    def widgets(self) -> list[QWidget]:
        return [self.lay.itemAt(i).widget() for i in range(self.lay.count())]

    def sync(self, rows: list[dict], key, make) -> None:
        keys = [key(r) for r in rows]
        for k in [k for k in self._w if k not in keys]:
            w = self._w.pop(k)
            self._d.pop(k, None)
            self.lay.removeWidget(w)
            w.hide()
            w.deleteLater()
        for i, (k, r) in enumerate(zip(keys, rows)):
            w = self._w.get(k)
            if w is not None and self._d.get(k) != r:
                if hasattr(w, "set_row"):
                    w.set_row(r)
                else:   # a row that cannot be told new values is made again, in the same place
                    self.lay.removeWidget(w)
                    w.hide()
                    w.deleteLater()
                    w = None
            if w is None:
                w = self._w[k] = make(r)
            self._d[k] = r
            if self.lay.indexOf(w) != i:
                self.lay.removeWidget(w)
                self.lay.insertWidget(i, w)
        self.setVisible(bool(rows))


class Clickable(QWidget):
    """A row that does something when it is clicked anywhere (its button does the same from the keyboard)."""
    clicked = Signal()

    def mouseReleaseEvent(self, e) -> None:
        if e.button() == Qt.LeftButton and self.rect().contains(e.position().toPoint()):
            self.clicked.emit()
        super().mouseReleaseEvent(e)


def _icon_button(icon: str, tip: str, name: str):
    b = button("", icon, "ghost", tip)
    b.setAccessibleName(name)
    return b


# -- rows ----------------------------------------------------------------------------------------------
class LiveRow(QWidget):
    def __init__(self, page, r: dict):
        super().__init__()
        self.page, self.handle = page, r["handle"]
        h = QHBoxLayout(self)
        h.setContentsMargins(2, 2, 2, 2)
        h.setSpacing(8)
        self.av = Avatar(30)
        h.addWidget(self.av)
        v = QVBoxLayout()
        v.setSpacing(0)
        self.name = ElideLabel("", "h3", Qt.ElideRight)
        self.name.setTextFormat(Qt.PlainText)
        self.sub = ElideLabel("", "small", Qt.ElideRight)
        self.title = ElideLabel("", "muted", Qt.ElideRight)
        self.title.setTextFormat(Qt.PlainText)
        for w in (self.name, self.sub, self.title):
            v.addWidget(w)
        h.addLayout(v, 1)
        self.rec = label("● " + tr("REC"), "small")   # i18n: short for "recording", on a live that is being recorded
        self.rec.setToolTip(tr("This live is being recorded"))
        h.addWidget(self.rec)
        b = button(tr("Watch"), "play", "live", tr("Open this live with chat, gifts and guests"))
        b.setAccessibleName(tr("Watch the live of @{handle}", handle=self.handle))
        b.clicked.connect(lambda: page.win.watch(self.handle))
        h.addWidget(b)
        self.setToolTip(tr("Right-click for every way in"))
        on_right_click(self, lambda gp: account_menu(page.win, self, page.account(r["account_id"]), gp))
        self.set_row(r)

    def set_row(self, r: dict) -> None:
        acc = self.page.account(r["account_id"]) or {}
        self.av.set(acc.get("avatar_path"), r["handle"], True, r.get("nickname") or r["handle"])
        _set(self.name, flatten(r.get("nickname") or r["handle"]))
        mins = r.get("minutes")
        parts = [i18n.isolate(f"@{r['handle']}")]
        if mins is not None:
            # i18n: how long the account has been live: "live 1 h 05 min", "live 12 min"
            parts.append(tr("live {h} h {m} min", h=mins // 60, m=f"{mins % 60:02d}") if mins >= 60 else tr("live {m} min", m=mins))
        if r.get("viewers") is not None:
            parts.append(tr("{n} watching", n=i18n.fmt_int(r['viewers'])))   # i18n: {n} people are watching the live
        _set(self.sub, " · ".join(parts))
        _set(self.title, r.get("title") or "")
        self.title.setVisible(bool(r.get("title")))
        self.rec.setVisible(bool(r.get("recording")))


class RecRow(Clickable):
    def __init__(self, page, r: dict):
        super().__init__()
        self.page, self.path = page, r["path"]
        h = QHBoxLayout(self)
        h.setContentsMargins(2, 2, 2, 2)
        h.setSpacing(8)
        h.addWidget(IconChip("video", "accent", 24), 0, Qt.AlignVCenter)
        v = QVBoxLayout()
        v.setSpacing(0)
        self.top = ElideLabel("", "h3", Qt.ElideRight)
        self.sub = ElideLabel("", "small", Qt.ElideRight)
        v.addWidget(self.top)
        v.addWidget(self.sub)
        h.addLayout(v, 1)
        b = _icon_button("play", tr("Play this recording with its chat and gifts"), tr("Play the recording {name}", name=r['name']))
        b.clicked.connect(self._play)
        h.addWidget(b)
        self.clicked.connect(self._play)
        self.setCursor(Qt.PointingHandCursor)
        self.set_row(r)

    def _play(self) -> None:
        self.page.play_recording(self.path)

    def set_row(self, r: dict) -> None:
        _set(self.top, tr("@{handle} · {when}", handle=r["handle"], when=r["when"]))
        _set(self.sub, f"{r['length_text']} · {r['size_text']}")
        self.setToolTip(r["name"])


class MissedRow(QWidget):
    def __init__(self, r: dict):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(2, 2, 2, 2)
        h.setSpacing(8)
        h.addWidget(IconChip("alert", "warning", 24), 0, Qt.AlignTop)
        v = QVBoxLayout()
        v.setSpacing(0)
        self.top = ElideLabel("", "h3", Qt.ElideRight)
        self.why = label("", "small", wrap=True)
        self.why.setTextFormat(Qt.PlainText)
        v.addWidget(self.top)
        v.addWidget(self.why)
        h.addLayout(v, 1)
        self.set_row(r)

    def set_row(self, r: dict) -> None:
        _set(self.top, tr("@{handle} · {when} · {what}", handle=r["handle"], when=r["when"], what=r["what"]))
        _set(self.why, r.get("reason") or tr("The reason was not noted."))


VERDICT_TONE = {"above": "success", "below": "warning", "usual": "neutral", "not_enough": "neutral", "unknown": "neutral"}


class Measure(QWidget):
    """One number of a live with how it stands against the account's usual."""

    def __init__(self):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(5)
        self.name = label("", "small")
        self.value = label("", "h3")
        self.pill = Pill()
        for w in (self.name, self.value, self.pill):
            h.addWidget(w)

    def set(self, m: dict, compared: int) -> None:
        _set(self.name, m["label"])
        _set(self.value, m["value_text"])
        words = "" if m["verdict"] == "not_enough" else m["words"]   # said once for the row, not three times
        if self.pill.text() != words:
            self.pill.set(words, VERDICT_TONE.get(m["verdict"], "neutral"))
        if m["usual_text"]:
            tip = tr("Usual: about {usual}, the middle of the {n} lives before.", usual=m["usual_text"], n=compared)
        elif m["verdict"] == "not_enough":
            tip = tr("A usual needs at least {n} earlier lives of this account.", n=home.USUAL_MIN)
        else:
            tip = tr("This was not noted for this live.")
        self.setToolTip(tip)


class UsualRow(Clickable):
    def __init__(self, page, r: dict):
        super().__init__()
        self.page, self.r = page, r
        v = QVBoxLayout(self)
        v.setContentsMargins(2, 3, 2, 3)
        v.setSpacing(3)
        top = QHBoxLayout()
        top.setSpacing(6)
        self.name = ElideLabel("", "h3", Qt.ElideRight)
        self.name.setTextFormat(Qt.PlainText)
        top.addWidget(self.name, 1)
        self.when = label("", "small")
        top.addWidget(self.when)
        b = _icon_button(rtl.icon_name("chevron-right"), tr("Open this live"), tr("Open the last live of @{handle}", handle=r['handle']))
        b.clicked.connect(self._open)
        top.addWidget(b)
        v.addLayout(top)
        flow = FlowLayout(spacing=12)
        self.measures = [Measure() for _ in r["measures"]]
        for m in self.measures:
            flow.addWidget(m)
        v.addLayout(flow)
        self.early = label(tr("Not enough earlier lives yet to say what is usual."), "small", wrap=True)
        v.addWidget(self.early)
        self.clicked.connect(self._open)
        self.setCursor(Qt.PointingHandCursor)
        self.set_row(r)

    def _open(self) -> None:
        goto_live(self.page.win, self.r["account_id"], self.r["key"], "replay")

    def set_row(self, r: dict) -> None:
        self.r = r
        _set(self.name, flatten(r.get("nickname") or "") or f"@{r['handle']}")
        self.name.setToolTip(f"@{r['handle']}")
        _set(self.when, r["when"])
        for w, m in zip(self.measures, r["measures"]):
            w.set(m, r["compared_with"])
        self.early.setVisible(all(m["verdict"] == "not_enough" for m in r["measures"]))


class WeekRow(QWidget):
    def __init__(self, r: dict):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(2, 2, 2, 2)
        h.setSpacing(8)
        left = QVBoxLayout()
        left.setSpacing(0)
        self.name = ElideLabel("", "h3", Qt.ElideRight)
        self.name.setTextFormat(Qt.PlainText)
        self.sub = ElideLabel("", "small", Qt.ElideRight)
        left.addWidget(self.name)
        left.addWidget(self.sub)
        h.addLayout(left, 1)
        right = QVBoxLayout()
        right.setSpacing(0)
        self.diamonds = label("", "h3")
        self.diamonds.setAlignment(Qt.AlignRight)
        self.money = label("", "small")
        self.money.setAlignment(Qt.AlignRight)
        right.addWidget(self.diamonds)
        right.addWidget(self.money)
        h.addLayout(right)
        self.set_row(r)

    def set_row(self, r: dict) -> None:
        _set(self.name, flatten(r.get("nickname") or "") or f"@{r['handle']}")
        _set(self.sub, ntr("@{handle} · {n} live", "@{handle} · {n} lives", r["lives"], handle=r["handle"]))
        _set(self.diamonds, tr("{n} diamonds", n=i18n.fmt_int(r["diamonds"])))
        # i18n: {value} is money worked out from the diamonds, {net} what is left after TikTok's and the agency's part
        _set(self.money, tr("{value} · take-home {net}", value=r["value_text"], net=r["take_home_text"])
             if r["take_home_text"] else tr("about {value}", value=r["value_text"]))
        self.setToolTip(r.get("take_home_note") or tr("Estimated from what one diamond is worth in Settings."))


class ThanksLive(QWidget):
    """The people to thank from one live."""

    def __init__(self, r: dict):
        super().__init__()
        self.v = QVBoxLayout(self)
        self.v.setContentsMargins(2, 2, 2, 4)
        self.v.setSpacing(2)
        self.head = ElideLabel("", "small", Qt.ElideRight)
        self.v.addWidget(self.head)
        self.people = RowList(spacing=1)
        self.v.addWidget(self.people)
        self.back = label("", "small", wrap=True)
        self.back.setTextFormat(Qt.PlainText)
        self.v.addWidget(self.back)
        self.set_row(r)

    @staticmethod
    def _person(p: dict) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 1, 0, 1)
        h.setSpacing(6)
        n = ElideLabel(p["name"], "h3", Qt.ElideRight)
        n.setTextFormat(Qt.PlainText)
        h.addWidget(n, 1)
        if p["returning"]:
            pill = Pill(tr("back again"), "accent")   # i18n: a supporter who has given in an earlier live too
            pill.setToolTip(tr("Has given in an earlier live too"))
            h.addWidget(pill)
        h.addWidget(label(tr("{n} diamonds", n=i18n.fmt_int(p["diamonds"])), "small"))
        return w

    def set_row(self, r: dict) -> None:
        _set(self.head, tr("@{handle} · {when}", handle=r["handle"], when=r["when"]))
        self.people.sync(r["people"], lambda p: (p["id"] or p["handle"] or p["name"], p["diamonds"], p["returning"]), self._person)
        names = ", ".join(p["name"] for p in r["returning"])
        _set(self.back, tr("Back again: {names}", names=names) if names else "")
        self.back.setVisible(bool(names))


# -- sections ------------------------------------------------------------------------------------------
class SectionCard(Card):
    """One section of the home screen. `set_data` does nothing when it is given what it already shows."""
    sid = ""

    def __init__(self, page, actions: list[QWidget] | None = None):
        super().__init__()
        self.page = page
        self._data: dict | None = None
        self.setMinimumWidth(CARD_MIN - 40)
        self.setAccessibleName(tr(home.TITLES[self.sid]))
        self.add(CardHeader(tr(home.TITLES[self.sid]), home.ICONS[self.sid], "", actions))
        self.summary = label("", "small", wrap=True)
        self.summary.hide()
        self.add(self.summary)

    def set_data(self, s: dict) -> bool:
        if s == self._data:
            return False
        self._data = s
        _set(self.summary, s.get("summary") or "")
        self.summary.setVisible(bool(s.get("summary")))
        self.fill(s)
        self.updateGeometry()
        return True

    def fill(self, s: dict) -> None:  # pragma: no cover - overridden
        pass


class LiveCard(SectionCard):
    sid = "live"

    def __init__(self, page):
        super().__init__(page)
        self.rows = RowList(spacing=4)
        self.add(self.rows)

    def fill(self, s: dict) -> None:
        self.rows.sync(s["rows"], lambda r: r["account_id"], lambda r: LiveRow(self.page, r))


class RecordedCard(SectionCard):
    sid = "recorded"

    def __init__(self, page):
        super().__init__(page)
        self.problems = label("", "", wrap=True)
        self.problems.setTextFormat(Qt.PlainText)
        self.problems.setStyleSheet(f"color: {T().warning};")
        self.problems.hide()
        self.add(self.problems)
        self.rows = RowList()
        self.add(self.rows)
        self.missed_head = label(tr("Not recorded"), "h3")
        self.missed_head.hide()
        self.add(self.missed_head)
        self.missed = RowList()
        self.add(self.missed)

    def fill(self, s: dict) -> None:
        _set(self.problems, "\n".join(s["problems"]))
        self.problems.setVisible(bool(s["problems"]))
        self.rows.sync(s["rows"], lambda r: r["path"], lambda r: RecRow(self.page, r))
        self.missed_head.setVisible(bool(s["missed"]))
        self.missed.sync(s["missed"], lambda r: (r["id"], r["account_id"], r["ts"]), MissedRow)


class UsualCard(SectionCard):
    sid = "usual"

    def __init__(self, page):
        super().__init__(page)
        self.rows = RowList(spacing=6)
        self.add(self.rows)

    def fill(self, s: dict) -> None:
        self.rows.sync(s["rows"], lambda r: r["account_id"], lambda r: UsualRow(self.page, r))


class WeekCard(SectionCard):
    sid = "week"

    def __init__(self, page):
        super().__init__(page)
        self.total = label("", "stat")
        self.add(self.total)
        self.money = label("", "small", wrap=True)
        self.add(self.money)
        self.rows = RowList()
        self.add(self.rows)

    def fill(self, s: dict) -> None:
        _set(self.total, tr("{n} diamonds", n=i18n.fmt_int(s["diamonds"])))
        _set(self.money, tr("About {value} · take-home {net}", value=s["value_text"], net=s["take_home_text"])
             if s["take_home_text"] else tr("About {value}", value=s["value_text"]))
        self.rows.sync(s["rows"], lambda r: r["account_id"], WeekRow)
        self.rows.setVisible(len(s["rows"]) > 1 or bool(s["rows"] and s["rows"][0]["take_home_note"]))


class ThanksCard(SectionCard):
    sid = "thanks"

    def __init__(self, page):
        self.copy = button(tr("Copy thank-you list"), "copy", "", tr("Copy the names as plain text, ready to paste"))
        self.copy.setAccessibleName(tr("Copy thank-you list"))
        super().__init__(page, [self.copy])
        self.copy.clicked.connect(self._copy)
        self.rows = RowList(spacing=4)
        self.add(self.rows)

    def _copy(self) -> None:
        QGuiApplication.clipboard().setText((self._data or {}).get("text") or "")
        self.page.win.toast(tr("Thank-you list copied"))

    def fill(self, s: dict) -> None:
        self.rows.sync(s["lives"], lambda r: r["key"], ThanksLive)


class DiskRow(QWidget):
    def __init__(self, r: dict):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(2, 2, 2, 2)
        v.setSpacing(3)
        top = QHBoxLayout()
        top.setSpacing(6)
        self.name = label("", "h3")
        top.addWidget(self.name)
        self.text = ElideLabel("", "small", Qt.ElideRight)
        top.addWidget(self.text, 1)
        self.pill = Pill()
        top.addWidget(self.pill)
        v.addLayout(top)
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(6)
        self.bar.setRange(0, 1000)
        v.addWidget(self.bar)
        self.set_row(r)

    def set_row(self, r: dict) -> None:
        _set(self.name, r["label"])
        _set(self.text, r["text"])
        self.pill.set(tr("Low") if r["low"] else "", "warning")   # i18n: little free space left on this disk
        self.bar.setValue(round(1000 * (1 - r["free"] / r["total"])) if r["total"] else 0)
        self.bar.setStyleSheet(f"QProgressBar::chunk {{ background: {T().warning}; }}" if r["low"] else "")
        self.bar.setToolTip(tr("How full this disk is"))


class DiskCard(SectionCard):
    sid = "disk"

    def __init__(self, page):
        manage = button(tr("Manage data"), "sliders", "ghost", tr("See what is stored and clean up old data"))
        manage.setAccessibleName(tr("Manage data"))
        manage.clicked.connect(lambda: page.win.open_data_manager())
        super().__init__(page, [manage])
        self.rows = RowList(spacing=4)
        self.add(self.rows)
        self.note = label("", "", wrap=True)
        self.note.setStyleSheet(f"color: {T().warning};")
        self.note.hide()
        self.add(self.note)

    def set_data(self, s: dict) -> bool:
        changed = super().set_data(s)
        self.summary.hide()   # the rows say it already
        return changed

    def fill(self, s: dict) -> None:
        self.rows.sync(s["rows"], lambda r: r["label"], DiskRow)
        _set(self.note, s.get("note") or "")
        self.note.setVisible(bool(s.get("note")))


class TrendCard(SectionCard):
    sid = "trend"
    CHART_H = 190

    def __init__(self, page):
        self.acc = QComboBox()
        self.acc.setMinimumWidth(150)
        self.acc.setToolTip(tr("Whose followers to show"))
        self.acc.setAccessibleName(tr("Account for the follower trend"))
        self.range = Segmented([("1", tr("24h")), ("7", tr("7d")), ("30", tr("30d")), ("0", tr("All"))], "7")
        self.range.setToolTip(tr("How far back the chart goes"))
        self.range.setAccessibleName(tr("Range of the follower trend"))
        super().__init__(page, [self.acc])
        self.delta = ElideLabel("", "muted", Qt.ElideRight)
        self.add(self.delta)
        line = QHBoxLayout()
        line.addWidget(self.range)
        line.addStretch(1)
        self.add(line)
        self.chart = AreaChart()
        self.chart.setFixedHeight(self.CHART_H)   # always tall enough to read, never the whole screen
        self.add(self.chart)
        self._ids: list[int] = []
        self.acc.currentIndexChanged.connect(lambda _i: page.load_trend())
        self.range.changed.connect(lambda _k: page.load_trend())

    def selection(self) -> tuple[int | None, int]:
        return self.acc.currentData(), int(self.range.value() or 0)

    def fill(self, s: dict) -> None:
        self.summary.hide()   # it stands beside the range instead
        _set(self.delta, s.get("text") or tr("History builds up as checks run"))
        if self.range.value() != str(s.get("days", 7)):
            self.range.set(str(s.get("days", 7)))
        ids = [a["account_id"] for a in s["accounts"]]
        if ids != self._ids:
            self.acc.blockSignals(True)
            self.acc.clear()
            for a in s["accounts"]:
                add_account(self.acc, self.page.account(a["account_id"]) or {"id": a["account_id"], "handle": a["handle"]})
            self.acc.blockSignals(False)
            self._ids = ids
        if s.get("account_id") in ids and self.acc.currentData() != s["account_id"]:
            self.acc.blockSignals(True)
            self.acc.setCurrentIndex(ids.index(s["account_id"]))
            self.acc.blockSignals(False)
        self.acc.setVisible(len(ids) > 1)   # one account in focus at the top: nothing to pick here
        self.chart.set_points([(t, v) for t, v in s["points"]])

    def show_trend(self, t: dict) -> None:
        """The answer to a change of account or range: the rest of the section stays as it is."""
        if self._data is not None:
            self.set_data({**self._data, **t, "summary": t["text"]})


class ActivityCard(SectionCard):
    sid = "activity"

    def __init__(self, page):
        allb = button(tr("View all"), rtl.icon_name("chevron-right"), "ghost", tr("Open the full Activity timeline"))
        allb.setAccessibleName(tr("View all activity"))
        allb.clicked.connect(lambda: page.win.go("activity"))
        super().__init__(page, [allb])
        self.rows = RowList(spacing=0)
        self.add(self.rows)

    def _row(self, r: dict) -> QWidget:
        row = EventRow(r, compact=True)
        row.setMinimumWidth(CARD_MIN - 80)
        on_right_click(row, lambda gp, row=row: event_menu(self.page.win, row, row.ev, gp))
        return row

    def fill(self, s: dict) -> None:
        now = time.time()   # "5 min ago" is part of what a row shows: a row whose wording moved on is made again
        rows = [{**r, "ago": human_ago(now - r["ts"])} for r in s["rows"]]
        self.rows.sync(rows, lambda r: r["id"], self._row)


CARDS = {c.sid: c for c in (LiveCard, RecordedCard, UsualCard, WeekCard, ThanksCard, DiskCard, TrendCard, ActivityCard)}


class SkeletonCard(Card):
    """What stands in a section's place for the moment its numbers are being read."""

    def __init__(self, lines: int = 4):
        super().__init__()
        self.add(label(tr("Reading your lives and recordings…"), "small"))
        for i in range(lines):
            row = QHBoxLayout()
            bar = QFrame()
            bar.setFixedHeight(12)
            bar.setStyleSheet(f"background: {T().hover}; border-radius: 6px;")
            row.addWidget(bar, 5 - i % 3)
            row.addStretch(1 + i % 3)
            self.add(row)
        self.setMinimumHeight(40 + lines * 20)


# -- customise -----------------------------------------------------------------------------------------
class CustomiseDialog(QDialog):
    """Which sections the home screen shows and in what order."""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.setWindowTitle(tr("Customise the home screen"))
        self.setMinimumSize(380, 420)
        v = QVBoxLayout(self)
        v.setContentsMargins(16, 14, 16, 14)
        v.setSpacing(10)
        v.addWidget(label(tr("Customise the home screen"), "title"))
        v.addWidget(label(tr("Untick a section to hide it. Move a section up or down, or drag it, to change the order. "
                          "A section only appears when it has something to show."), "muted", wrap=True))
        self.list = QListWidget()
        self.list.setAccessibleName(tr("Sections of the home screen"))
        self.list.setToolTip(tr("Space ticks or unticks the selected section"))
        self.list.setDragDropMode(QListWidget.InternalMove)
        v.addWidget(self.list, 1)
        row = FlowLayout(spacing=8)
        self.up = button(tr("Move up"), "", "", tr("Move the selected section up"))
        self.down = button(tr("Move down"), "", "", tr("Move the selected section down"))
        reset = button(tr("Reset"), "rotate-ccw", "ghost", tr("Show every section, in the usual order"))
        for b, name in ((self.up, tr("Move section up")), (self.down, tr("Move section down")), (reset, tr("Reset the home screen"))):
            b.setAccessibleName(name)
            row.addWidget(b)
        v.addLayout(row)
        bottom = QHBoxLayout()
        bottom.addStretch(1)
        cancel = button(tr("Cancel"), "x", "ghost", tr("Close without changing anything"))
        done = button(tr("Done"), "check", "primary", tr("Use this arrangement"))
        done.setDefault(True)
        bottom.addWidget(cancel)
        bottom.addWidget(done)
        v.addLayout(bottom)
        self.up.clicked.connect(lambda: self._move(-1))
        self.down.clicked.connect(lambda: self._move(1))
        reset.clicked.connect(lambda: self._fill(home.clean_layout(None, None)))
        cancel.clicked.connect(self.reject)
        done.clicked.connect(self.accept)
        self._fill(home.layout(page.db))

    def _fill(self, lay: dict) -> None:
        self.list.clear()
        for sid in lay["order"]:
            it = QListWidgetItem(tr(home.TITLES[sid]))
            it.setData(Qt.UserRole, sid)
            it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsUserCheckable | Qt.ItemIsDragEnabled)
            it.setCheckState(Qt.Unchecked if sid in lay["hidden"] else Qt.Checked)
            self.list.addItem(it)
        self.list.setCurrentRow(0)

    def _move(self, by: int) -> None:
        i = self.list.currentRow()
        j = i + by
        if i < 0 or not 0 <= j < self.list.count():
            return
        it = self.list.takeItem(i)
        self.list.insertItem(j, it)
        self.list.setCurrentRow(j)

    def chosen(self) -> tuple[list[str], list[str]]:
        items = [self.list.item(i) for i in range(self.list.count())]
        return ([it.data(Qt.UserRole) for it in items],
                [it.data(Qt.UserRole) for it in items if it.checkState() != Qt.Checked])


# -- the page ------------------------------------------------------------------------------------------
class DashboardPage(Page):
    _loaded = Signal(int, object)    # which read this is, what home.overview answered (None: it failed)
    _trended = Signal(int, object)   # which read this is, what home.trend answered

    def __init__(self, win):
        # not the loudest button: the page keeps itself up to date (it was the purple primary until 2.3.1)
        self.check_btn = button(tr("Check all"), "refresh-cw", "", tr("Check every account now (F5)"))
        add = button(tr("Add account"), "user-plus", "", tr("Watch a new public TikTok account"))
        self.custom_btn = button(tr("Customise"), "sliders", "ghost", tr("Choose which sections this screen shows, and their order"))
        self.custom_btn.setAccessibleName(tr("Customise the home screen"))
        super().__init__(win, greeting(), "", [self.custom_btn, add, self.check_btn], scroll=True)
        self.check_btn.clicked.connect(lambda: (self.engine.check_now(), self.win.toast(tr("Checking all accounts…"))))
        add.clicked.connect(self._add_account)
        self.custom_btn.clicked.connect(self.customise)

        strip = TileLayout(min_width=170, spacing=10, max_cols=4)  # 4 across, 2 x 2 when narrow
        self.tiles: dict[str, StatCard] = {}
        for tid, icon, title, tone, tip in (
                ("live", "radio", tr("Live right now"), "live", tr("Watched accounts that are live at this moment")),
                ("recorded", "video", tr("Recorded · 7 days"), "accent", tr("Recordings saved in the last 7 days")),
                ("posts", "film", tr("New posts · 7 days"), "info", tr("Posts first seen in the last 7 days")),
                ("attention", "alert", tr("Needs attention"), "warning", tr("Nothing needs your attention."))):
            c = self.tiles[tid] = StatCard(icon, title, tone, inline=True)
            c.setToolTip(tip)
            c.setAccessibleName(title)
            strip.addWidget(c)
        self.body.addLayout(strip)
        att = self.tiles["attention"]
        att.setCursor(Qt.PointingHandCursor)
        att.mousePressEvent = lambda e: QToolTip.showText(e.globalPosition().toPoint(), att.toolTip(), att)  # a click says what
        # the other counters open the page that lists what they count
        for tid, key in (("live", "live"), ("recorded", "recordings"), ("posts", "activity")):
            c = self.tiles[tid]
            c.setCursor(Qt.PointingHandCursor)
            c.mousePressEvent = (lambda e, k=key: self.win.go(k) if e.button() == Qt.LeftButton else None)

        self.grid = ColumnsLayout()
        self.body.addLayout(self.grid)
        self.skeletons = [SkeletonCard(n) for n in (4, 6, 3)]
        for s in self.skeletons:
            self.grid.addWidget(s)
        self.cards: dict[str, SectionCard] = {}
        self.empty_box = QVBoxLayout()
        self.body.addLayout(self.empty_box)
        self._empty: QWidget | None = None
        self._empty_kind = ""
        self.body.addStretch(1)

        self._accs: dict[int, dict] = {}
        self.data: dict | None = None
        self._gen = self._trend_gen = 0
        self._busy = self._again = self._closed = False
        self._layout_ver = 0
        self._loaded.connect(self._show)
        self._trended.connect(self._show_trend)

    # -- helpers the rows use ------------------------------------------------------------------------
    def account(self, account_id) -> dict | None:
        return self._accs.get(account_id)

    def play_recording(self, path: str) -> None:
        """Replay a recording together with its chat and gifts; plain playback when no saved live matches."""
        if not Path(path).exists():
            self.win.toast(tr("That recording is no longer on the disk"))
            self.reload()
            return
        from ..replay import open_replay_for_file
        if open_replay_for_file(self.win, path) is None:
            self.win.toast(tr("No saved chat for this recording - opening the video on its own"))
            self.win.open_path(path)

    def _add_account(self) -> None:
        self.win.go("accounts")
        self.win.page("accounts").add_dialog()

    def customise(self) -> None:
        d = CustomiseDialog(self)
        if d.exec() == QDialog.Accepted:
            home.set_layout(self.db, *d.chosen())
            self._layout_ver += 1
            self.reload()

    def shutdown(self) -> None:
        self._closed = True

    # -- reading, off this thread --------------------------------------------------------------------
    def refresh(self):
        _set(self.header.title, greeting())
        changed = not self.unchanged((self._layout_ver,))
        if changed or (self.data is None and not self._busy):
            self.reload()

    def reload(self) -> None:
        if self._closed:
            return
        if self._busy:
            self._again = True   # what is being read may already be old: read once more when it is back
            return
        self._busy = True
        self._gen += 1
        gen = self._gen
        card = self.cards.get("trend")
        aid, days = card.selection() if card is not None else (None, 7)
        db, dp, settings, engine = self.db, self.engine.dp, self.settings, self.engine
        focus = getattr(self.win, "focus_id", None)   # the account focus: every card shows only that account
        if focus is not None:
            aid = focus

        def work() -> None:
            try:
                data = home.overview(db, dp, settings, engine, trend_account=aid, trend_days=days, focus=focus)
            except Exception:  # noqa: BLE001 - shown as "could not be read", and tried again at the next tick
                log.exception("the home screen could not be read")
                data = None
            try:
                self._loaded.emit(gen, data)
            except RuntimeError:  # the page was closed meanwhile (a change of theme builds the pages anew)
                pass

        threading.Thread(target=work, name="home-read", daemon=True).start()

    def load_trend(self) -> None:
        card = self.cards.get("trend")
        if card is None or self._closed:
            return
        aid, days = card.selection()
        self._trend_gen += 1
        gen, db = self._trend_gen, self.db

        def work() -> None:
            try:
                t = home.trend(db, aid, days)
                self._trended.emit(gen, t)
            except RuntimeError:
                pass
            except Exception:  # noqa: BLE001
                log.exception("the follower trend could not be read")

        threading.Thread(target=work, name="home-trend", daemon=True).start()

    def _show_trend(self, gen: int, t: dict) -> None:
        card = self.cards.get("trend")
        if gen == self._trend_gen and card is not None and not self._closed:
            card.show_trend(t)

    def _show(self, gen: int, data) -> None:
        self._busy = False
        if self._closed:
            return
        if self._again:
            self._again = False
            QTimer.singleShot(0, self.reload)
        if data is None:
            if self.data is None:
                self._data_sig = None   # so the next tick tries again
                self._say("error")
            return
        with frozen(self):
            self._apply(data)

    # -- drawing -------------------------------------------------------------------------------------
    def _apply(self, data: dict) -> None:
        self.data = data
        self._accs = {a["id"]: a for a in self.db.accounts()}
        for t in data["tiles"]:
            c = self.tiles.get(t["id"])
            if c is not None:
                _set(c.value, str(t["value"]))
                _set(c.trend, t["note"])
                c.trend.setVisible(bool(t["note"]))   # an empty note must not take half the tile from the caption
                c.set_status(t.get("status"))          # good, to look at, or wrong: a coloured edge and number
        self.tiles["attention"].setToolTip("\n".join(data["attention"]) or tr("Nothing needs your attention."))
        self._subtitle(data)
        for s in self.skeletons:
            self.grid.removeWidget(s)
            s.hide()
            s.deleteLater()
        self.skeletons = []
        shown: list[QWidget] = []
        for s in data["sections"] if data["accounts"] else []:
            card = self.cards.get(s["id"])
            if card is None:
                card = self.cards[s["id"]] = CARDS[s["id"]](self)
                self.grid.addWidget(card)
            card.set_data(s)
            if card.isHidden():
                card.show()
            shown.append(card)
        for card in self.cards.values():
            if card not in shown and not card.isHidden():
                card.hide()
        self.grid.set_order(shown)
        self._say("" if shown else ("start" if not data["accounts"] else "hidden"))

    def _subtitle(self, data: dict) -> None:
        st = self.engine.state()
        sub = {"paused": tr("Monitoring is paused."),
               "offline": tr("TikTok is unreachable right now - check your internet or VPN connection.")}.get(st)
        if not sub:
            n = data["enabled"]
            live = next((t["value"] for t in data["tiles"] if t["id"] == "live"), 0)
            last = max([a.get("last_live_ts") or 0 for a in self._accs.values() if a.get("enabled")] or [0])
            parts = [ntr("Watching {n} account", "Watching {n} accounts", n)]
            if last:
                parts.append(tr("last check {ago}", ago=human_ago(time.time() - last)))   # i18n: {ago} is "5 min ago"
            if live:
                parts.append(tr("{n} live now", n=live))   # i18n: {n} accounts are live at this moment
            sub = " · ".join(parts)
        _set(self.header.subtitle, sub)

    def _say(self, kind: str) -> None:
        """What stands in place of the sections when there are none: why, and what to do about it."""
        if kind == self._empty_kind:
            return
        self._empty_kind = kind
        if self._empty is not None:
            self.empty_box.removeWidget(self._empty)
            self._empty.hide()
            self._empty.deleteLater()
            self._empty = None
        if not kind:
            return
        if kind == "start":
            b = button(tr("Add your first account"), "user-plus", "primary", tr("Paste an @username or profile link to start"))
            b.clicked.connect(self._add_account)
            w = EmptyState("users", tr("Start watching"), tr("Add a public TikTok account to begin. No login needed."), b)
        elif kind == "hidden":
            b = button(tr("Customise"), "sliders", "primary", tr("Choose which sections this screen shows"))
            b.clicked.connect(self.customise)
            w = EmptyState("sliders", tr("Every section is hidden"),
                           tr("Lives, recordings, supporters and activity appear here. Choose which ones to show."), b)
        else:
            b = button(tr("Try again"), "refresh-cw", "primary", tr("Read the home screen again"))
            b.clicked.connect(self.reload)
            w = EmptyState("alert", tr("This screen could not be read"), tr("The details are in Logs. It is tried again by itself."), b)
            for s in self.skeletons:
                s.hide()
        card = Card()
        card.add(w)
        self._empty = card
        self.empty_box.addWidget(card)
