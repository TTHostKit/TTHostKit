"""Replay window: a broadcast's recording on the left, its chat, gifts, follows and guests on the
right, moving together. Click a line or a tick on the timeline to jump the video there."""
from __future__ import annotations

import bisect
import time
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QEvent, QModelIndex, QObject, QRectF, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QFont, QKeySequence, QPainter, QShortcut
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QFrame, QHBoxLayout, QHeaderView, QListView,
                               QListWidget, QListWidgetItem, QSlider, QSplitter, QTableWidget, QTableWidgetItem,
                               QTabWidget, QVBoxLayout, QWidget)

from .. import APP_NAME, hostdata, replay
from ..logic import human_count, who
from . import icons, rtl, theme
from .livetools import clip_button
from .people import person_menu
from .tablelook import row_look
from .viewer import VideoSurface
from .pages.accounts import StatBlock
from .widgets import Split, Card, FlowBox, FlowLayout, SearchBox, Segmented, StatCard, TileLayout, button, flatten, label, set_icon
from ..i18n import tr, ntr, N_
from .. import i18n

FILTERS = [("all", N_("Everything")), ("chat", N_("Chat")), ("gifts", N_("Gifts")), ("people", N_("Follows, guests & battles"))]
KINDS = {"all": None, "chat": {"comment"}, "gifts": {"gift"}, "people": {"follow", "guest", "battle"}}
SPEEDS = [("0.5", "0.5×"), ("1", "1×"), ("1.5", "1.5×"), ("2", "2×"), ("4", "4×")]


class ReplayModel(QAbstractListModel):
    """The chat and gift lines. Qt draws only the rows on screen, so a busy three-hour live is fine."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.items: list[dict] = []
        self.pos: list[float] = []
        self.current = -1

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.items)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        it = self.items[index.row()]
        t = theme.current()
        if role == Qt.DisplayRole:
            return replay.line(it)
        if role == Qt.ForegroundRole:
            if index.row() > self.current:
                return QColor(t.muted)  # not happened yet at this point of the video
            return QColor({"gift": t.warning, "follow": t.success, "guest": t.info, "battle": t.live}.get(it["kind"], t.text))
        if role == Qt.FontRole and index.row() == self.current:
            f = QFont()
            f.setBold(True)  # the moment that is playing
            return f
        if role == Qt.ToolTipRole:
            u = it["user"]
            full = replay.line(it)
            at = time.strftime("%H:%M:%S", time.localtime(it["ts"]))
            if len(full) > 70:
                return tr("{line}  ·  {time} · click to jump here; the three dots open more", line=full, time=at)
            if u.get("handle"):
                return tr("{time} · @{handle} · click to jump here; the three dots open the person's menu", time=at, handle=u["handle"])
            return tr("{time} · click to jump here; the three dots open the person's menu", time=at)
        return None

    def set_items(self, items: list[dict]) -> None:
        self.beginResetModel()
        self.items = items
        self.pos = [it["pos"] for it in items]  # kept ready: finding "where are we" must cost nothing
        self.current = -1
        self.endResetModel()

    def row_at(self, pos: float) -> int:
        """The last line at or before this second; -1 before the first."""
        return bisect.bisect_right(self.pos, pos) - 1

    def set_current(self, row: int) -> None:
        if row == self.current:
            return
        lo, hi = sorted((self.current, row))
        self.current = row
        if self.items:
            # only lines near the play head can be on screen; repainting the whole jump is wasted work
            lo, hi = max(0, lo, row - 400), min(len(self.items) - 1, max(0, hi), row + 400)
            if lo <= hi:
                self.dataChanged.emit(self.index(lo, 0), self.index(hi, 0))


class FeedModel(QAbstractListModel):
    """Lines that have happened up to the moment being played, newest first: the same feed the
    live viewer builds as a live goes on."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.items: list[dict] = []
        self.pos: list[float] = []
        self.n = 0

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else self.n

    def item(self, row: int) -> dict:
        return self.items[self.n - 1 - row]

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        it = self.item(index.row())
        if role == Qt.DisplayRole:
            return replay.line(it)
        if role == Qt.ForegroundRole:
            return QColor(theme.current().warning)
        if role == Qt.ToolTipRole:
            return tr("{line}  ·  click to jump here; the three dots open the person's menu", line=replay.line(it))
        return None

    def set_items(self, items: list[dict]) -> None:
        self.beginResetModel()
        self.items, self.pos, self.n = items, [it["pos"] for it in items], 0
        self.endResetModel()

    def set_pos(self, pos: float) -> None:
        n = bisect.bisect_right(self.pos, pos)
        if n > self.n:
            self.beginInsertRows(QModelIndex(), 0, n - self.n - 1)
            self.n = n
            self.endInsertRows()
        elif n < self.n:
            self.beginRemoveRows(QModelIndex(), 0, self.n - n - 1)
            self.n = n
            self.endRemoveRows()


class Timeline(QWidget):
    """The whole broadcast as one bar: recorded stretches, a mark for each big gift, guest and battle, and the
    play head. Pointing anywhere near a mark picks it: the mark grows, and a line above the bar says what it is,
    so nobody has to land on a three-pixel tick. A key underneath says what each colour means."""

    seek = Signal(float)
    REACH = 14          # how near (pixels, sideways) the pointer must be to a mark to pick it; any height counts
    PAD = 10
    CAPTION_H, BAR_Y, BAR_H, MARK_TOP, MARK_H, KEY_Y = 22, 34.0, 10.0, 26, 26, 70
    KINDS = (("gift", N_("Biggest gifts")), ("guest", N_("Guest joined")), ("battle", N_("Battle starts or ends")))

    def __init__(self):
        super().__init__()
        self.total = 1.0
        self.pos = 0.0
        self.parts: list[dict] = []
        self.marks: list[dict] = []
        self._hover_x: float | None = None
        self._hover: dict | None = None
        rtl.keep_ltr(self)   # the timeline of a live: as a video player, never mirrored
        self.setFixedHeight(88)
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleName(tr("Timeline of the whole live"))

    def set_data(self, total: float, parts: list[dict], marks: list[dict]) -> None:
        self.total, self.parts, self.marks = max(1.0, total), parts, marks
        self._hover = None
        self.update()

    def set_pos(self, pos: float) -> None:
        self.pos = pos
        self.update()

    def _x(self, pos: float) -> float:
        return self.PAD + (self.width() - 2 * self.PAD) * min(1.0, max(0.0, pos / self.total))

    def _pos_at(self, x: float) -> float:
        return min(self.total, max(0.0, (x - self.PAD) / max(1, self.width() - 2 * self.PAD) * self.total))

    def _mark_near(self, x: float) -> dict | None:
        best = min(self.marks, key=lambda m: abs(self._x(m["pos"]) - x), default=None)
        return best if best is not None and abs(self._x(best["pos"]) - x) <= self.REACH else None

    def _beside(self, mark: dict) -> int:
        """How many other marks sit so close to this one that they look like the same tick."""
        x = self._x(mark["pos"])
        return sum(1 for m in self.marks if m is not mark and abs(self._x(m["pos"]) - x) <= 3)

    def caption(self) -> str:
        """What the line above the bar says for where the pointer is."""
        if self._hover is not None:
            n = self._beside(self._hover)
            at, what = replay.clock(self._hover["pos"]), self._hover["label"]
            if n:  # i18n: over a mark of the timeline: the time, what happened, and that other marks sit on the same spot
                return tr("{clock}  ·  {label}  ·  and {n} more right here  ·  click to jump", clock=at, label=what, n=n)
            return tr("{clock}  ·  {label}  ·  click to jump", clock=at, label=what)
        if self._hover_x is not None:
            return tr("{clock}  ·  click to jump here", clock=replay.clock(self._pos_at(self._hover_x)))
        return ""

    def _colour(self, kind: str) -> QColor:
        t = theme.current()
        return QColor({"gift": t.warning, "battle": t.live}.get(kind, t.info))

    def paintEvent(self, _e) -> None:
        t = theme.current()
        p = rtl.painter(self)
        p.setRenderHint(QPainter.Antialiasing)
        y, h = self.BAR_Y, self.BAR_H
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(t.border))
        p.drawRoundedRect(QRectF(self.PAD, y, self.width() - 2 * self.PAD, h), 5, 5)
        rec = QColor(t.accent)
        rec.setAlpha(120)
        p.setBrush(rec)
        for part in self.parts:  # the stretches that have video
            x0 = self._x(part["offset"])
            x1 = self._x(part["offset"] + (part.get("duration") or 0))
            p.drawRoundedRect(QRectF(x0, y, max(2.0, x1 - x0), h), 5, 5)
        for m in self.marks:
            if m is self._hover:
                continue
            p.setBrush(self._colour(m["kind"]))
            p.drawRoundedRect(QRectF(self._x(m["pos"]) - 2, self.MARK_TOP, 4, self.MARK_H), 2, 2)
        if self._hover_x is not None and self._hover is None:  # where a click would land
            line = QColor(t.text)
            line.setAlpha(110)
            p.setBrush(line)
            p.drawRect(QRectF(self._hover_x - 0.5, self.MARK_TOP, 1, self.MARK_H))
        p.setBrush(QColor(t.text))
        p.drawEllipse(QRectF(self._x(self.pos) - 7, y + h / 2 - 7, 14, 14))
        if self._hover is not None:  # the picked mark, drawn last and larger so it stands out from its neighbours
            x = self._x(self._hover["pos"])
            glow = self._colour(self._hover["kind"])
            glow.setAlpha(70)
            p.setBrush(glow)
            p.drawRoundedRect(QRectF(x - 8, self.MARK_TOP - 4, 16, self.MARK_H + 8), 6, 6)
            p.setBrush(self._colour(self._hover["kind"]))
            p.drawRoundedRect(QRectF(x - 3.5, self.MARK_TOP - 3, 7, self.MARK_H + 6), 3, 3)

        text = self.caption()
        fm = p.fontMetrics()
        if text:  # the line above the bar: over the pointer where there is room, never off either end
            text = fm.elidedText(text, Qt.ElideRight, self.width() - 2 * self.PAD)
            w = fm.horizontalAdvance(text) + 16
            at = self._x(self._hover["pos"]) if self._hover is not None else (self._hover_x or 0.0)
            left = min(max(float(self.PAD) - 4, at - w / 2), self.width() - w - self.PAD + 4)
            box = QRectF(max(0.0, left), 1, min(w, self.width()), self.CAPTION_H - 2)
            p.setBrush(QColor(t.surface2))
            p.drawRoundedRect(box, 6, 6)
            p.setPen(QColor(t.text))
            p.drawText(box, Qt.AlignCenter, text)
        # the key: what each colour is, and how many of each this live has
        x = float(self.PAD)
        small = QFont(p.font())
        small.setPointSizeF(max(7.0, small.pointSizeF() - 1))
        p.setFont(small)
        fm = p.fontMetrics()
        entries = [(self._colour(k), f"{tr(name)} ({sum(1 for m in self.marks if m['kind'] == k)})")
                   for k, name in self.KINDS if any(m["kind"] == k for m in self.marks)]
        if self.parts:
            entries.append((rec, tr("Recorded")))  # i18n: in the key under the timeline: the stretches of the live that have video
        for colour, name in entries:
            p.setPen(Qt.NoPen)
            p.setBrush(colour)
            p.drawRoundedRect(QRectF(x, self.KEY_Y + 3, 4, 10), 2, 2)
            p.setPen(QColor(t.muted))
            w = fm.horizontalAdvance(name)
            if x + 10 + w > self.width():
                break
            p.drawText(QRectF(x + 9, self.KEY_Y, w + 4, 16), Qt.AlignVCenter | Qt.AlignLeft, name)
            x += w + 28

    def mousePressEvent(self, e) -> None:
        m = self._mark_near(e.position().x())
        self.seek.emit(max(0.0, m["pos"] - 3) if m else self._pos_at(e.position().x()))

    def mouseMoveEvent(self, e) -> None:
        self._hover_x = e.position().x()
        if e.buttons() & Qt.LeftButton:
            self._hover = None
            self.seek.emit(self._pos_at(self._hover_x))
        else:
            self._hover = self._mark_near(self._hover_x)
        self.update()

    def leaveEvent(self, e) -> None:
        super().leaveEvent(e)
        self._hover_x, self._hover = None, None
        self.update()


# The tabs beside the video: (key, name, short name, what it shows). The order and the icons are the live
# viewer's (livetabs.TABS). "Gift feed" is the running list of gifts; the past live's own "Gifts" tab,
# one row up, is the analysis of them, so the two do not share a name.
# i18n: the short names (Feed, Top, Rank, Whole) stand on a tab when the full name (Gift feed, Top gifters,
# Ranking, Whole live) does not fit: one short word each.
TAB_TEXT = {
    "chat": (N_("Chat"), N_("Chat"), N_("Everything said and sent, in order. Click a line to jump there.")),
    "gifts": (N_("Gift feed"), N_("Feed"), N_("Every gift up to the moment being played, newest first.")),
    "gifters": (N_("Top gifters"), N_("Top"), N_("Who has given most, up to this moment or in the whole live.")),
    "ranking": (N_("Ranking"), N_("Rank"), N_("TikTok's own leaderboard for this room.")),
    "people": (N_("People"), N_("People"), N_("Everyone seen in the whole live.")),
    "guests": (N_("Guests"), N_("Guests"), N_("Who is on screen with the host at the moment being played.")),
    "stats": (N_("Stats"), N_("Stats"), N_("The numbers as they stood at the moment being played.")),
    "whole": (N_("Whole live"), N_("Whole"),
              N_("Complete numbers for the whole live: top gifters, how gifting was spread, biggest gifts, "
                 "gift types, battles and chat.")),
}


class FitTabs(QObject):
    """Keeps every tab of a tab bar in sight, whatever the width: full names when they fit, then short
    names, then icons with only the open tab named. No scroll arrows, nothing cut off; the full name
    and what the tab shows are always in its tooltip (and given to screen readers)."""

    TIGHT = "QTabBar::tab { padding: 4px 1px; margin-right: 0px; }"
    SNUG = "QTabBar::tab { padding: 4px 4px; margin-right: 0px; }"

    def __init__(self, tabs: QTabWidget, entries: list[tuple[str, str, str]]):
        super().__init__(tabs)
        self.tabs = tabs
        self.entries = [list(e) for e in entries]
        self.mode = 0
        self._busy = False
        bar = tabs.tabBar()
        bar.setUsesScrollButtons(False)
        bar.setElideMode(Qt.ElideNone)
        bar.setExpanding(False)
        for i in range(len(self.entries)):
            self._describe(i)
        tabs.installEventFilter(self)
        tabs.currentChanged.connect(lambda _i: self.fit())
        self.fit()

    def _describe(self, i: int) -> None:
        full, _short, tip = self.entries[i]
        self.tabs.setTabToolTip(i, f"{full}: {tip}" if tip else full)
        self.tabs.tabBar().setAccessibleTabName(i, full)

    def set_label(self, i: int, full: str, short: str | None = None) -> None:
        if 0 <= i < len(self.entries) and (self.entries[i][0] != full or (short is not None and self.entries[i][1] != short)):
            self.entries[i][0] = full
            self.entries[i][1] = short if short is not None else self.entries[i][1]
            self._describe(i)
            self.fit()

    def texts(self, mode: int) -> list[str]:
        cur = self.tabs.currentIndex()
        return [full if mode == 0 else short if mode == 1 else (short if mode == 2 and i == cur else "")
                for i, (full, short, _tip) in enumerate(self.entries)]

    def fit(self) -> None:
        if self._busy:
            return
        self._busy = True
        try:
            bar = self.tabs.tabBar()
            room = self.tabs.width()
            mode = 0
            # (mode, spacing): short names are tried once more a little closer together before any name is dropped
            for mode, tight in ((0, ""), (1, ""), (1, self.SNUG), (2, ""), (3, ""), (4, self.TIGHT)):   # last resort: icons only, close together
                if bar.styleSheet() != tight:
                    bar.setStyleSheet(tight)
                for i, text in enumerate(self.texts(mode)):
                    if bar.tabText(i) != text:
                        bar.setTabText(i, text)
                if bar.sizeHint().width() <= room:
                    break
            self.mode = mode
        finally:
            self._busy = False

    def eventFilter(self, obj, e) -> bool:
        if e.type() == QEvent.Resize:
            self.fit()
        return False


class NoRecording(QFrame):
    """What stands where the video would be when a live has no recording: a short banner, so the
    chat, the gifts and the numbers get the room a black box would have taken."""

    def __init__(self):
        super().__init__()
        self.setProperty("card", "flat")
        self.setAccessibleName(tr("No recording was saved for this live"))
        t = theme.current()
        h = QHBoxLayout(self)
        h.setContentsMargins(12, 9, 12, 9)
        h.setSpacing(10)
        ic = label()
        ic.setPixmap(icons.pixmap("video", t.muted, 20))
        h.addWidget(ic, 0, Qt.AlignTop)
        v = QVBoxLayout()
        v.setSpacing(1)
        v.addWidget(label(tr("No recording was saved for this live"), "h3"))
        self.text = label(tr("The chat, gifts and numbers are all here and follow the timeline. Press play to step through "
                          "them, or click anywhere on the timeline to jump."), "small", wrap=True)
        v.addWidget(self.text)
        h.addLayout(v, 1)


class ReplayPanel(QWidget):
    """The replay itself: usable as a window's content or embedded in a page (header=False)."""

    def __init__(self, win, b: dict, start_file: str | None = None, header: bool = True):
        super().__init__()
        self.win, self.engine, self.db = win, win.engine, win.db
        self.b = b
        self._header = header
        acc = self.db.account(b["account_id"]) if b.get("account_id") else None
        self.handle = b.get("handle") or (acc["handle"] if acc else "")
        name = who(acc.get("nickname") if acc else b.get("nickname"), self.handle)
        when = i18n.fmt_date(b["start"], "full_datetime")
        self.title_text = tr("Replay · {name} · {when} - {app_name}", name=name, when=when, app_name=APP_NAME)

        _a, events = hostdata.load_broadcast(b)
        self._a = _a
        self._whole = None
        self._g_full = None
        self.items = replay.build_timeline(events, b["start"])
        from ..battle import battles_from_events
        self.battles = battles_from_events(events)
        self._score_ev = [e for e in events if e.get("t") == "scores"]
        self._score_ts = [e["ts"] for e in self._score_ev]
        self._events_all = events
        self.gift_items = [it for it in self.items if it["kind"] == "gift"]
        self._gift_pos = [it["pos"] for it in self.gift_items]
        self._g_applied, self._g_tot, self._g_shown = 0, {}, -1
        self._guest_ev = [e for e in events if e.get("t") == "guests"]
        self._guest_ts = [e["ts"] for e in self._guest_ev]
        self._guest_shown = -2
        st = [e for e in events if e.get("t") == "stats"]
        self._stat_ts = [e["ts"] for e in st]
        self._stat_viewers = [int(e.get("viewers") or 0) for e in st]
        self._stat_likes = [int(e.get("likes") or 0) for e in st]
        self._stat_total = [int(e.get("total_viewers") or 0) for e in st]
        from ..battle import battle_records
        self._battle_recs = battle_records(events)
        self._battle_ts = [r["ts"] for r in self._battle_recs]
        self._rank_ev = sorted((e for e in events if e.get("t") == "rank"), key=lambda e: e["ts"])
        self._rank_ts = [e["ts"] for e in self._rank_ev]
        self._rank_shown = -1
        self._stat_peak, hi = [], 0
        for v in self._stat_viewers:
            hi = max(hi, v)
            self._stat_peak.append(hi)
        self._people = None
        self._tabs_at = 0.0
        self._top_at = 0.0
        self._board_for = None
        self.totals = replay.Totals(self.items)
        end = time.time() if b.get("open") else (b.get("end") or b["start"])
        self.total = max(end - b["start"], self.items[-1]["pos"] if self.items else 0, 1.0)
        from ..recorder import safe_name
        folder = self.engine.dp.recordings / safe_name(self.handle or "unknown")
        recs = replay.find_recordings(folder, b["start"], end, b.get("recordings", []))
        self.parts: list[dict] = []
        for i, r in enumerate(recs):
            off = r["start"] - b["start"]
            nxt = recs[i + 1]["start"] - b["start"] if i + 1 < len(recs) else self.total
            self.parts.append({"path": r["path"], "offset": off, "duration": max(1.0, nxt - off), "known": False})
        self.part = -1          # index of the recording that is loaded
        self.pos = 0.0          # where we are, in seconds from the start of the broadcast
        self.playing = False
        self._pending: float | None = None  # seconds into the file to jump to once it has loaded
        self._last_tick = time.time()
        self._shown_at = 0.0

        self._build(name, when)
        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.audio.setVolume(0.8)
        self.player.setAudioOutput(self.audio)
        from . import screenrec
        screenrec.register_player(self.player, self.audio)   # so a Mac recording can carry this player's sound
        self.player.setVideoSink(self.video.sink)
        self.player.positionChanged.connect(self._video_pos)
        self.player.durationChanged.connect(self._video_duration)
        self.player.mediaStatusChanged.connect(self._video_status)
        self.player.errorOccurred.connect(lambda _e, m: self.video.set_message(tr("Can't play this recording: {m}", m=m)))
        self.clock = QTimer(self)  # moves the chat on when there is no video for this moment
        self.clock.setInterval(200)
        self.clock.timeout.connect(self._tick)
        self.timeline.set_data(self.total, self.parts, replay.markers(self.items))
        for key, fn in (("Space", self.toggle), ("Left", lambda: self.seek(self.pos - 10)),
                        ("Right", lambda: self.seek(self.pos + 10))):
            sc = QShortcut(QKeySequence(key), self, activated=fn)
            sc.setContext(Qt.WidgetWithChildrenShortcut)  # only while this replay has the keyboard
        self._apply_filter()
        first = 0.0
        if start_file:
            hit = next((p for p in self.parts if Path(p["path"]) == Path(start_file)), None)
            first = hit["offset"] if hit else 0.0
        elif self.parts:
            first = max(0.0, self.parts[0]["offset"])
        self.seek(first)

    # -- layout ------------------------------------------------------------------
    def _build(self, name: str, when: str) -> None:
        t = theme.current()
        root = QVBoxLayout(self)
        root.setContentsMargins(*((18, 16, 18, 16) if self._header else (0, 0, 0, 0)))
        root.setSpacing(12)
        head = QHBoxLayout()
        tv = QVBoxLayout()
        tv.setSpacing(2)
        if self._header:
            tv.addWidget(label(name, "h2"))
        dur = replay.clock(self.total)
        n_rec = len(self.parts)
        self._sub_tail = (ntr("{n} recording", "{n} recordings", n_rec) if n_rec else tr("no recording, chat and gifts only"))
        self._when = when
        self.sub_lbl = label(tr("{when} · {dur} long · {sub_tail}", when=when, dur=dur, sub_tail=self._sub_tail), "small")
        tv.addWidget(self.sub_lbl)
        head.addLayout(tv, 1)
        self.stats = {k: StatBlock(c) for k, c in (("viewers", tr("Watching then")), ("comments", tr("Comments so far")),
                                                    ("gifts", tr("Gifts so far")), ("diamonds", tr("Diamonds so far")),
                                                    ("follows", tr("Follows so far")))}
        for s in self.stats.values():
            head.addWidget(s)
            head.addSpacing(14)
        if self._header:  # inside the Live page the pane above already names the live, and the
            root.addLayout(head)  # numbers are on the Stats tab: no second header row there

        split = Split("replay", handle=12)
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 0, 0)
        lv.setSpacing(8)
        from .viewer import MatchBoard, Scoreboard
        self.battle_bar = Scoreboard()  # the battle score at the moment being played, as in the live viewer
        self.battle_bar.hide()
        lv.addWidget(self.battle_bar)
        self.board = MatchBoard()  # the on-screen standings of a multi-guest game, as in the live viewer
        self.board.hide()
        lv.addWidget(self.board)
        self.video = VideoSurface()
        self.video.setMinimumSize(280, 260)
        self.video.set_message("")
        lv.addWidget(self.video, 1)
        self.no_rec = NoRecording()   # no recording at all: a short banner instead of an empty black box
        lv.addWidget(self.no_rec)
        self.video.setVisible(bool(self.parts))
        self.no_rec.setVisible(not self.parts)
        self.timeline = Timeline()
        self.timeline.seek.connect(self.seek)
        lv.addWidget(self.timeline)
        self.battle_lbl = label("", "h3")  # the battle score at the moment being played
        self.battle_lbl.hide()
        lv.addWidget(self.battle_lbl)
        ctl = FlowBox(spacing=6)  # reserves a second line when the buttons wrap
        self.play_btn = button("", "play", "primary", tr("Play / pause (Space)"))
        self.play_btn.clicked.connect(self.toggle)
        rtl.keep_ltr(ctl)   # play, back, forward and the time: in the order of a video player in every language
        back = button(i18n.fmt_duration(10), "chevron-left", "", tr("Back 10 seconds (Left arrow)"))
        back.clicked.connect(lambda: self.seek(self.pos - 10))
        fwd = button(i18n.fmt_duration(10), "chevron-right", "", tr("Forward 10 seconds (Right arrow)"))
        fwd.clicked.connect(lambda: self.seek(self.pos + 10))
        self.mute_btn = button("", "volume", "ghost", tr("Mute / unmute"))
        self.mute_btn.clicked.connect(self._mute)
        self.time_lbl = label("0:00 / 0:00", "small")
        self.time_lbl.setMinimumHeight(34)
        self.speed = QComboBox()
        for v, text in SPEEDS:
            self.speed.addItem(text, float(v))
        self.speed.setCurrentIndex(1)
        self.speed.setToolTip(tr("Playback speed"))
        self.speed.currentIndexChanged.connect(lambda _i: self.player.setPlaybackRate(float(self.speed.currentData())))
        self.vol = QSlider(Qt.Horizontal)
        self.vol.setRange(0, 100)
        self.vol.setValue(80)
        self.vol.setFixedWidth(90)
        self.vol.setToolTip(tr("Volume"))
        self.vol.valueChanged.connect(lambda v: self.audio.setVolume(v / 100))
        for w in (self.play_btn, back, fwd, self.time_lbl, self.speed, self.mute_btn, self.vol):
            ctl.add(w)
        self.clip_btn = button(tr("Open file"), "external-link", "ghost", tr("Open this recording in your video player"))
        self.clip_btn.clicked.connect(lambda: 0 <= self.part < len(self.parts) and self.win.open_path(self.parts[self.part]["path"]))
        ctl.add(self.clip_btn)
        ctl.add(clip_button(self))  # "Clip with captions…" (hidden without a recording)
        if not self.parts:   # nothing to hear or open: only the buttons that do something
            for w in (self.mute_btn, self.vol, self.clip_btn):
                w.hide()
            self.speed.setToolTip(tr("How fast the chat and gifts step forward"))
        lv.addWidget(ctl)
        if not self.parts:
            lv.addStretch(1)
        self._left = left
        split.addWidget(left)

        # The right side mirrors the live viewer: Chat, Gifts, Top gifters, People, Guests, Stats.
        # Everything shows the live as it stood at the moment being played.
        self.rtabs = QTabWidget()
        self.rtabs.setMinimumWidth(300)
        chat = QWidget()
        cv = QVBoxLayout(chat)
        cv.setContentsMargins(0, 8, 0, 0)
        cv.setSpacing(8)
        bar = FlowBox(spacing=8)
        self.filter = Segmented([(k, tr(text)) for k, text in FILTERS], "all")
        self.filter.changed.connect(lambda _k: self._apply_filter())
        bar.add(self.filter)
        self.search = SearchBox(tr("Search chat, gifts or a person"))
        self.search.setMinimumWidth(160)
        self.search.textChanged.connect(lambda _t: self._apply_filter())
        bar.add(self.search)
        self.follow = QCheckBox(tr("Follow the video"))
        self.follow.setChecked(True)
        self.follow.setToolTip(tr("Keep the list scrolled to the moment that is playing"))
        bar.add(self.follow)
        cv.addWidget(bar)
        self.count_lbl = label("", "small")
        cv.addWidget(self.count_lbl)
        self.model = ReplayModel(self)
        self.list = QListView()
        self.list.setModel(self.model)
        # One line per moment, all the same height: a busy live has over 100,000 of them, and a list
        # that must measure each one freezes on every jump. Long messages show in full in the tooltip.
        self._fast_list(self.list)
        self.list.clicked.connect(lambda ix: self.seek(self.model.items[ix.row()]["pos"] - 1))
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._row_menu)
        self.list.setAccessibleName(tr("Chat, gifts and everything else in this live, in order"))
        # one click on a line jumps there (so does Enter); the ⋯ at its end opens the person's menu
        row_look(self.list, click_acts=True, primary=lambda r: self.seek(self.model.items[r]["pos"] - 1) if 0 <= r < len(self.model.items) else None,
                 menu_tip=tr("Jump here, show only this person, their profile and more (the same menu as a right-click)"))
        cv.addWidget(self.list, 1)
        self.empty = label("", "muted", wrap=True)
        cv.addWidget(self.empty)
        from . import livetabs as lt
        from .people import enable_people

        def box() -> tuple[QWidget, QVBoxLayout]:
            w = QWidget()
            lay = QVBoxLayout(w)
            lay.setContentsMargins(0, 8, 0, 0)
            lay.setSpacing(6)
            return w, lay

        gifts, gv = box()
        self.gift_lbl = label("", "small")
        gv.addWidget(self.gift_lbl)
        self.feed = FeedModel(self)
        self.feed.set_items(self.gift_items)
        self.gift_list = QListView()
        self.gift_list.setModel(self.feed)
        self._fast_list(self.gift_list)
        self.gift_list.clicked.connect(lambda ix: self.seek(self.feed.item(ix.row())["pos"] - 1))
        self.gift_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.gift_list.customContextMenuRequested.connect(self._gift_menu)
        self.gift_list.setAccessibleName(tr("Gifts up to the moment being played, newest first"))
        row_look(self.gift_list, click_acts=True, primary=lambda r: self.seek(self.feed.item(r)["pos"] - 1) if 0 <= r < self.feed.n else None,
                 menu_tip=tr("Jump here, the gifter's profile and more (the same menu as a right-click)"))
        gv.addWidget(self.gift_list, 1)

        top, tv2 = box()
        self.top_scope = Segmented([("now", tr("Up to this moment")), ("whole", tr("Whole live"))], "now")
        self.top_scope.setToolTip(tr("Up to this moment: the ranking as it stood at the moment being played. "
                                  "Whole live: the final ranking for the whole live."))
        self.top_scope.changed.connect(lambda _k: self._sync_tabs(force=True))
        tv2.addWidget(self.top_scope, 0, Qt.AlignLeft)
        self.top_lbl = label("", "small", wrap=True)
        tv2.addWidget(self.top_lbl)
        self.top = lt.gifter_table(self.win, self.open_gifter)
        tv2.addWidget(self.top, 1)

        rank, rv = box()
        self.rank_lbl = lt.note(tr(lt.RANK_NOTE))
        rv.addWidget(self.rank_lbl)
        self.rank = lt.rank_table(self.win, self.open_gifter)
        rv.addWidget(self.rank, 1)

        self.people_host, _pv = box()

        guests, uv = box()
        self.guest_lbl = label("", "small", wrap=True)
        uv.addWidget(self.guest_lbl)
        self.guest_list = QListWidget()
        self.guest_list.setAccessibleName(tr("Guests on screen with the host"))
        enable_people(self.guest_list, self.win, double_click=True)
        uv.addWidget(self.guest_list, 1)

        stats, sv = box()
        sv.setSpacing(10)
        sv.addWidget(label(tr("The live as it stood at the moment being played."), "small"))
        self.grid = lt.StatsGrid(replay=True)
        sv.addWidget(self.grid)
        sv.addStretch(1)

        pages = {"chat": chat, "gifts": gifts, "gifters": top, "ranking": rank, "people": self.people_host,
                 "guests": guests, "stats": stats}
        self._tab_keys = []
        for key, text, icon in lt.TABS:  # the same tabs in the same order as the live viewer
            self.rtabs.addTab(pages[key], icons.icon(icon, t.text2, 16), tr(TAB_TEXT.get(key, (text,))[0]))
            self._tab_keys.append(key)
        self.whole_host, _wv = box()  # Replay only: the whole live, start to finish; built when first opened
        self.rtabs.addTab(self.whole_host, icons.icon("sparkles", t.text2, 16), tr(TAB_TEXT["whole"][0]))
        self._tab_keys.append("whole")
        self.rtabs.setAccessibleName(tr("What to show beside the video"))
        # every tab stays in sight at any width: names shorten, then give way to their icons
        self.tab_fit = FitTabs(self.rtabs, [tuple(tr(x) for x in TAB_TEXT.get(k, (k.title(), k.title(), ""))) for k in self._tab_keys])
        self.rtabs.currentChanged.connect(lambda _i: self._sync_tabs(force=True))
        self.list.setProperty("exportName", "replay_chat_and_gifts")
        self.list.export_rows = lambda: self._export_items(self.model.items)
        self.gift_list.setProperty("exportName", "replay_gifts")
        self.gift_list.export_rows = lambda: self._export_items(self.gift_items)
        right = self.rtabs
        split.addWidget(right)
        split.setSizes([640, 500])
        root.addWidget(split, 1)
        self.split = split
        self._bg = t.bg

    @staticmethod
    def _fast_list(v: QListView) -> None:
        v.setUniformItemSizes(True)
        v.setWordWrap(False)
        v.setTextElideMode(Qt.ElideRight)
        v.setLayoutMode(QListView.Batched)
        v.setBatchSize(500)
        v.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        v.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        v.setSelectionMode(QAbstractItemView.NoSelection)
        v.setStyleSheet("QListView::item { padding: 2px 8px; border-radius: 6px; border: none; }")

    def drill_scope(self) -> dict:
        """The live this replay is showing, for Details on any list in it."""
        from .drill import one_live
        return one_live(self.b, self._events_all, lambda ts: self.seek(max(0.0, ts - self.b["start"] - 3)))

    def _export_items(self, items: list[dict]) -> tuple[list[str], list[list]]:
        """Moments of the live as spreadsheet rows (the whole list, whatever the video position)."""
        heads = [tr("Time into live"), tr("Date and time"), tr("Kind"), tr("Name"), tr("Username"), tr("What"), tr("Diamonds"), tr("Viewers then")]
        return heads, [[replay.clock(it["pos"]), time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(it["ts"])), it["kind"],
                        it["user"].get("nickname") or "", it["user"].get("handle") or "", it["text"],
                        it["diamonds"] or "", it.get("viewers") or ""] for it in items]

    def _gifters_whole(self) -> list[dict]:
        """Top gifters of the whole live (worked out once)."""
        if self._g_full is None:
            tot: dict[str, dict] = {}
            for it in self.gift_items:
                u = it["user"]
                k = u.get("id") or u.get("handle") or u.get("nickname") or "?"
                r = tot.get(k)
                if r is None:
                    r = tot[k] = {"id": u.get("id") or "", "handle": u.get("handle") or "",
                                  "nickname": u.get("nickname") or "", "diamonds": 0, "gifts": 0}
                r["diamonds"] += it["diamonds"]
                r["gifts"] += 1
                r["handle"] = r["handle"] or u.get("handle") or ""
            self._g_full = sorted(tot.values(), key=lambda r: -r["diamonds"])
        return self._g_full

    # -- the tabs: each shows the live as it stood at the moment being played ------------------
    def _gifters_at(self, pos: float) -> list[dict]:
        """Top gifters up to `pos`. Moving forward adds only the new gifts; moving back starts again."""
        n = bisect.bisect_right(self._gift_pos, pos)
        if n < self._g_applied:
            self._g_applied, self._g_tot = 0, {}
        for it in self.gift_items[self._g_applied:n]:
            u = it["user"]
            k = u.get("id") or u.get("handle") or u.get("nickname") or "?"
            r = self._g_tot.get(k)
            if r is None:
                r = self._g_tot[k] = {"id": u.get("id") or "", "handle": u.get("handle") or "",
                                      "nickname": u.get("nickname") or "", "diamonds": 0, "gifts": 0}
            r["diamonds"] += it["diamonds"]
            r["gifts"] += 1
            r["handle"] = r["handle"] or u.get("handle") or ""
        self._g_applied = n
        return sorted(self._g_tot.values(), key=lambda r: -r["diamonds"])

    def _sync_tabs(self, force: bool = False) -> None:
        """Bring the tab on show up to the moment being played. Only that tab, and not on every tick."""
        now = time.time()
        if not force and now - self._tabs_at < 0.5:
            return
        self._tabs_at = now
        from . import livetabs as lt
        name = self._tab_keys[self.rtabs.currentIndex()]
        ts = self.b["start"] + self.pos
        if name == "gifts":
            self.feed.set_pos(self.pos)
            self.gift_lbl.setText(tr("{n} of {count} gifts so far · newest first", n=i18n.fmt_int(self.feed.n),
                                     count=i18n.fmt_int(len(self.gift_items))))
        elif name == "gifters" and self.top_scope.value() == "whole":
            if self._g_shown != -9 or force:
                self._g_shown = -9
                rows = self._gifters_whole()
                self.top.set_rows(lt.gifter_rows(rows))
                self.top_lbl.setText(tr("{people} people gifted {diamonds} diamonds in the "
                                        "whole live. The Whole live tab has the full analysis.", people=i18n.fmt_int(len(rows)),
                                        diamonds=i18n.fmt_int(sum(r["diamonds"] for r in rows))))
        elif name == "whole":
            if self._whole is None:
                from .wholelive import WholeLive
                self._whole = WholeLive(self, self.b, self._a, self._events_all, lambda pos: self.seek(max(0.0, pos - 3)))
                self.whole_host.layout().addWidget(self._whole)
        elif name == "gifters":
            n = bisect.bisect_right(self._gift_pos, self.pos)
            if (n != self._g_shown and now - self._top_at >= 1.0) or force:
                self._g_shown, self._top_at = n, now
                rows = self._gifters_at(self.pos)
                self.top.set_rows(lt.gifter_rows(rows))
                self.top_lbl.setText(tr("{people} people have gifted {diamonds} diamonds up to "
                                        "{clock}. The list fills as the recording plays.", people=i18n.fmt_int(len(rows)),
                                        diamonds=i18n.fmt_int(sum(r["diamonds"] for r in rows)), clock=replay.clock(self.pos)))
        elif name == "ranking":
            i = bisect.bisect_right(self._rank_ts, ts)
            if i != self._rank_shown or force:
                self._rank_shown = i
                from ..battle import ranking_at
                rows = ranking_at(self._rank_ev, self._rank_ts, ts)
                self.rank.set_rows(lt.rank_rows(rows))
                self.rank_lbl.setText(tr(lt.RANK_NOTE) if self._rank_ev else
                                      tr("TikTok's ranking was not saved for this live. It is saved from version 1.5.0 on."))
        elif name == "people":
            if self._people is None:  # the whole live's audience: built the first time the tab is opened
                from .. import analytics
                from .pages.scorecards import AudiencePanel
                self._people = AudiencePanel(self, fills=True)
                self._people.max_rows = 18
                self._people.set_rows(analytics.audience(self._events_all), tr("Everyone seen in the whole live."))
                self.people_host.layout().addWidget(self._people)
        elif name == "guests":
            i = bisect.bisect_right(self._guest_ts, ts) - 1
            if i != self._guest_shown or force:
                self._guest_shown = i
                on = [g for g in (self._guest_ev[i].get("guests") or []) if isinstance(g, dict) and not g.get("left")] if i >= 0 else []
                self.guest_list.clear()
                from .people import tag
                for g in on:
                    nm = flatten(g.get("nickname") or g.get("handle") or tr("Guest #{id}", id=str(g.get("id", ""))[-6:]))
                    it = QListWidgetItem(icons.icon("user", theme.current().info, 16),
                                         nm + (f"  (@{g['handle']})" if g.get("handle") else ""))
                    self.guest_list.addItem(tag(it, g))
                self.guest_lbl.setText(tr("{count} on screen with the host at {clock}", count=len(on), clock=replay.clock(self.pos)) if on
                                       else tr("Nobody on screen with the host at this moment."))
                name = tr("Guests ({n})", n=len(on)) if on else tr("Guests")
                self.tab_fit.set_label(self._tab_keys.index("guests"), name, name)
        elif name == "stats":
            tot = self.totals.at(self.pos)
            j = bisect.bisect_right(self._stat_ts, ts) - 1
            self.grid.set({
                "viewers": i18n.fmt_int(self._stat_viewers[j]) if j >= 0 else "–",
                "peak": i18n.fmt_int(self._stat_peak[j]) if j >= 0 else "–",
                "total_viewers": human_count(self._stat_total[j]) if j >= 0 and self._stat_total[j] else "–",
                # i18n: under the time into a live: the length of the whole live, "of 1:02:03"
                "time": (replay.clock(self.pos), tr("of {total}", total=replay.clock(self.total))),
                "comments": i18n.fmt_int(tot["comments"]),
                "gifts": i18n.fmt_int(tot["gifts"]), "diamonds": i18n.fmt_int(tot["diamonds"]),
                "gifters": i18n.fmt_int(len(self._gifters_at(self.pos))), "follows": i18n.fmt_int(tot["follows"]),
                "likes": human_count(self._stat_likes[j]) if j >= 0 else "–"})

    def _gift_menu(self, pos) -> None:
        ix = self.gift_list.indexAt(pos)
        if ix.isValid():
            it = self.feed.item(ix.row())
            person_menu(self.win, self.gift_list, it["user"], self.gift_list.viewport().mapToGlobal(pos),
                        extra=[(tr("Jump the video here"), "play", lambda: self.seek(it["pos"] - 1))],
                        gifter=self.open_gifter)

    def open_gifter(self, user: dict) -> None:
        from .gifter import open_gifter
        acc = self.db.account(self.b["account_id"]) if self.b.get("account_id") else None
        open_gifter(self.win, acc, user, self.b["key"])

    def open_supporter(self, user: dict) -> None:
        self.open_gifter(user)

    # -- the list ------------------------------------------------------------------
    def _apply_filter(self) -> None:
        shown = replay.filtered(self.items, KINDS[self.filter.value()], self.search.text())
        self.model.set_items(shown)
        self.count_lbl.setText(tr("{shown} of {total} moments", shown=i18n.fmt_int(len(shown)), total=i18n.fmt_int(len(self.items))))
        self.list.setVisible(bool(shown))
        self.empty.setVisible(not shown)
        self.empty.setText(tr("Nothing was logged for this live.") if not self.items else tr("Nothing matches this filter."))
        self._sync_list(force=True)

    def _sync_list(self, force: bool = False) -> None:
        row = self.model.row_at(self.pos)
        if row == self.model.current and not force:
            return
        self.model.set_current(row)
        if self.follow.isChecked() and row >= 0:
            self.list.scrollTo(self.model.index(row, 0), QAbstractItemView.PositionAtCenter)

    def _row_menu(self, pos) -> None:
        ix = self.list.indexAt(pos)
        if not ix.isValid():
            return
        it = self.model.items[ix.row()]
        u = it["user"]
        extra = [(tr("Jump the video here"), "play", lambda: self.seek(it["pos"] - 1))]
        if u.get("id") or u.get("handle"):
            extra.append((tr("Show only this person"), "search",
                          lambda: self.search.setText("@" + u["handle"] if u.get("handle") else u.get("nickname", ""))))
        person_menu(self.win, self.list, u, self.list.viewport().mapToGlobal(pos), extra=extra)

    # -- the clock -------------------------------------------------------------------
    def _show(self, now: bool = True) -> None:
        if not now:  # called on every tick of the player: redraw at most about eight times a second
            t = time.time()
            if t - self._shown_at < 0.12:
                return
        self._shown_at = time.time()
        self.timeline.set_pos(self.pos)
        self.time_lbl.setText(f"{replay.clock(self.pos)} / {replay.clock(self.total)}")
        now = self.totals.at(self.pos)
        for k, s in self.stats.items():
            s.value.setText(human_count(now[k]))
        from ..battle import state_at
        bs = state_at(self.battles, self.b["start"] + self.pos) if self.battles else None
        sc = None
        if self._score_ts:  # the standings saved at or before this moment, found without walking the log
            i = bisect.bisect_right(self._score_ts, self.b["start"] + self.pos) - 1
            if i >= 0 and self.b["start"] + self.pos - self._score_ts[i] <= 120:
                sc = self._score_ev[i]
        if bs is None and sc is not None:  # a multi-guest game: the same board the live viewer shows
            if sc is not self._board_for:
                self._board_for = sc
                rows = sorted((dict(r) for r in sc.get("rows") or []), key=lambda r: -(r.get("score") or 0))
                for k, r in enumerate(rows, 1):
                    r["place"] = k
                self.board.set_state({"rows": rows, "total": sc.get("total") or sum(r.get("score") or 0 for r in rows),
                                      "active": True})
        elif self.board.isVisible():
            self.board.hide()
            self._board_for = None
        from ..battle import board_at
        self.battle_bar.show_at(board_at(self._battle_recs, self._battle_ts, self.b["start"] + self.pos)
                                if self._battle_recs else None)
        self._sync_tabs()

    def seek(self, pos: float) -> None:
        """Go to this second of the broadcast: the right recording at the right place, or chat only."""
        self.pos = min(self.total, max(0.0, pos))
        hit = replay.part_for(self.parts, self.pos)
        if hit is None:
            if self.parts:
                self.player.pause()
                self.video.clear()
                self.video.set_message(tr("No recording for this part of the live.\nThe chat and gifts carry on."))
            self._last_tick = time.time()
            if self.playing:
                self.clock.start()
        else:
            self.clock.stop()
            i, into = hit
            if i != self.part:
                self.part = i
                self._pending = into
                self.video.clear()
                self.video.set_message(tr("Loading the recording…"))
                self.player.setSource(QUrl.fromLocalFile(self.parts[i]["path"]))
            else:
                self.video.set_message("")
                self.player.setPosition(int(into * 1000))
            if self.playing:
                self.player.play()
        self._show()
        self._sync_tabs(force=True)  # a jump shows the new moment at once

    def toggle(self) -> None:
        self.playing = not self.playing
        set_icon(self.play_btn, "pause" if self.playing else "play")
        if self.pos >= self.total - 0.5 and self.playing:
            self.pos = 0.0
        if self.playing:
            self.seek(self.pos)
        else:
            self.player.pause()
            self.clock.stop()

    def _tick(self) -> None:
        """No video here: move the chat forward at the chosen speed until a recording begins."""
        now = time.time()
        step = (now - self._last_tick) * float(self.speed.currentData())
        self._last_tick = now
        nxt = self.pos + step
        if nxt >= self.total:
            self.pos = self.total
            self.playing = False
            set_icon(self.play_btn, "play")
            self.clock.stop()
            self._show()
        elif replay.part_for(self.parts, nxt) is not None:
            self.seek(nxt)
        else:
            self.pos = nxt
            self._show()

    def _video_pos(self, ms: int) -> None:
        if not (0 <= self.part < len(self.parts)) or self._pending is not None:
            return
        self.pos = self.parts[self.part]["offset"] + ms / 1000
        self._show(now=False)

    def _video_duration(self, ms: int) -> None:
        if ms > 0 and 0 <= self.part < len(self.parts):
            self.parts[self.part].update(duration=ms / 1000, known=True)
            self.total = max(self.total, self.parts[self.part]["offset"] + ms / 1000)
            self.timeline.set_data(self.total, self.parts, self.timeline.marks)
            self.sub_lbl.setText(tr("{when} · {dur} long · {sub_tail}", when=self._when, dur=replay.clock(self.total), sub_tail=self._sub_tail))

    def _video_status(self, st) -> None:
        if st in (QMediaPlayer.LoadedMedia, QMediaPlayer.BufferedMedia) and self._pending is not None:
            into, self._pending = self._pending, None
            self.video.set_message("")
            self.player.setPosition(int(into * 1000))
            if self.playing:
                self.player.play()
            else:
                self.player.pause()  # shows the frame at this point
        elif st == QMediaPlayer.EndOfMedia and 0 <= self.part < len(self.parts):
            p = self.parts[self.part]
            self.seek(p["offset"] + p["duration"] + 0.05)  # carry on: the next recording, or chat only

    def _mute(self) -> None:
        self.audio.setMuted(not self.audio.isMuted())
        set_icon(self.mute_btn, "volume-x" if self.audio.isMuted() else "volume")

    def resizeEvent(self, e) -> None:
        """Side by side when there is room; the tabs go under the video when the pane is narrow."""
        super().resizeEvent(e)
        # with no recording there is no video to sit beside: the timeline and buttons go on top, the lists get the rest
        want = Qt.Horizontal if self.width() >= 720 and self.parts else Qt.Vertical
        if self.split.orientation() != want:
            self.split.setOrientation(want)
            self.split.setSizes([640, 500] if want == Qt.Horizontal else [460, 400])
            if want == Qt.Horizontal:
                self.split.restore()  # where the user left the divider
        # a short window (1000x650 with the page around it) keeps the timeline, the buttons and the lists in sight
        self.video.setMinimumHeight((260 if self.height() >= 560 else 190) if want == Qt.Horizontal else 170)
        if want == Qt.Vertical:  # the buttons may wrap to two lines: give the video side the room it needs
            if not self.parts:
                self._fit_stack()
            QTimer.singleShot(60, self._fit_stack)

    def _fit_stack(self) -> None:
        try:
            if self.split.orientation() != Qt.Vertical:
                return
            left = self.split.widget(0)
            lay = left.layout()
            if not self.parts:   # no video: the top is exactly as tall as the banner, the timeline and the buttons
                need = lay.totalHeightForWidth(left.width()) if lay.hasHeightForWidth() else lay.minimumSize().height()
                need = max(need, lay.minimumSize().height())
                left.setMaximumHeight(need)
                a, b = self.split.sizes()
                if a != need:
                    self.split.setSizes([need, max(120, a + b - need)])
                return
            need = sum(lay.itemAt(i).minimumSize().height() for i in range(lay.count())
                       if not lay.itemAt(i).isEmpty()) + lay.spacing() * max(0, lay.count() - 1) + 40
            a, b = self.split.sizes()
            if a < need:
                self.split.setSizes([need, max(180, a + b - need)])
        except RuntimeError:
            pass

    def pause(self) -> None:
        if self.playing:
            self.toggle()

    def hideEvent(self, e) -> None:  # another tab or page: do not keep playing unseen
        self.pause()
        super().hideEvent(e)

    def shutdown(self) -> None:
        self.clock.stop()
        self.player.stop()
        self.player.setSource(QUrl())


class ReplayWindow(QWidget):
    """A replay in its own window."""

    def __init__(self, win, b: dict, start_file: str | None = None):
        super().__init__(None, Qt.Window)
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setObjectName("Root")
        self.panel = ReplayPanel(win, b, start_file)
        self.b = b
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.addWidget(self.panel)
        self.setWindowTitle(self.panel.title_text)
        from .widgets import fit_to_screen
        fit_to_screen(self, 1180, 760, 760, 520)
        self.setStyleSheet(f"QWidget#Root {{ background: {self.panel._bg}; }}")
        QShortcut(QKeySequence("Esc"), self, activated=self.close)

    def __getattr__(self, name):  # the window stands in for its panel (items, seek, toggle, ...)
        if name == "panel":
            raise AttributeError(name)
        return getattr(self.panel, name)

    def closeEvent(self, e) -> None:
        self.panel.shutdown()
        super().closeEvent(e)


def open_replay(win, b: dict, start_file: str | None = None) -> ReplayWindow:
    """Open (and keep alive) a replay window for one broadcast."""
    w = ReplayWindow(win, b, start_file)
    keep = getattr(win, "_replays", [])
    keep.append(w)
    win._replays = keep
    w.destroyed.connect(lambda *_: keep.remove(w) if w in keep else None)
    w.show()
    w.raise_()
    w.activateWindow()
    return w


def open_replay_for_file(win, path: str) -> ReplayWindow | None:
    """Replay the broadcast a recording file belongs to; None when no saved live matches it."""
    b = replay.broadcast_for_recording(hostdata.grouped(win.db), path)
    if b is None:
        return None
    return open_replay(win, b, path)
