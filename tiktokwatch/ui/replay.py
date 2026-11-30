"""Replay window: a broadcast's recording on the left, its chat, gifts, follows and guests on the
right, moving together. Click a line or a tick on the timeline to jump the video there."""
from __future__ import annotations

import bisect
import time
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QModelIndex, QRectF, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QFont, QKeySequence, QPainter, QShortcut
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QHBoxLayout, QHeaderView, QListView,
                               QListWidget, QListWidgetItem, QSlider, QSplitter, QTableWidget, QTableWidgetItem,
                               QTabWidget, QToolTip, QVBoxLayout, QWidget)

from .. import APP_NAME, hostdata, replay
from ..logic import human_count, who
from . import icons, theme
from .people import person_menu
from .viewer import VideoSurface
from .pages.accounts import StatBlock
from .widgets import Card, FlowBox, FlowLayout, SearchBox, Segmented, StatCard, TileLayout, button, flatten, label, set_icon

FILTERS = [("all", "Everything"), ("chat", "Chat"), ("gifts", "Gifts"), ("people", "Follows, guests & battles")]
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
            if len(full) > 70:
                return full + "  ·  " + time.strftime("%H:%M:%S", time.localtime(it["ts"])) + " · click to jump here"
            return (f"{time.strftime('%H:%M:%S', time.localtime(it['ts']))} · @{u['handle']}" if u.get("handle")
                    else time.strftime("%H:%M:%S", time.localtime(it["ts"]))) + " · click to jump here, right-click for the person"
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
            return replay.line(it) + "  ·  click to jump here, right-click for the person"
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
    """The whole broadcast as one bar: recorded stretches, gift and guest ticks, and the play head."""

    seek = Signal(float)

    def __init__(self):
        super().__init__()
        self.total = 1.0
        self.pos = 0.0
        self.parts: list[dict] = []
        self.marks: list[dict] = []
        self.setFixedHeight(30)
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)

    def set_data(self, total: float, parts: list[dict], marks: list[dict]) -> None:
        self.total, self.parts, self.marks = max(1.0, total), parts, marks
        self.update()

    def set_pos(self, pos: float) -> None:
        self.pos = pos
        self.update()

    def _x(self, pos: float) -> float:
        return 6 + (self.width() - 12) * min(1.0, max(0.0, pos / self.total))

    def _pos_at(self, x: float) -> float:
        return min(self.total, max(0.0, (x - 6) / max(1, self.width() - 12) * self.total))

    def _mark_near(self, x: float) -> dict | None:
        best = min(self.marks, key=lambda m: abs(self._x(m["pos"]) - x), default=None)
        return best if best is not None and abs(self._x(best["pos"]) - x) <= 5 else None

    def paintEvent(self, _e) -> None:
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        y, h = 12.0, 6.0
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(t.border))
        p.drawRoundedRect(QRectF(6, y, self.width() - 12, h), 3, 3)
        rec = QColor(t.accent)
        rec.setAlpha(110)
        p.setBrush(rec)
        for part in self.parts:  # the stretches that have video
            x0 = self._x(part["offset"])
            x1 = self._x(part["offset"] + (part.get("duration") or 0))
            p.drawRoundedRect(QRectF(x0, y, max(2.0, x1 - x0), h), 3, 3)
        for m in self.marks:
            p.setBrush(QColor({"gift": t.warning, "battle": t.live}.get(m["kind"], t.info)))
            p.drawRoundedRect(QRectF(self._x(m["pos"]) - 1.5, 4, 3, 22), 1.5, 1.5)
        p.setBrush(QColor(t.text))
        p.drawEllipse(QRectF(self._x(self.pos) - 6, y + h / 2 - 6, 12, 12))

    def mousePressEvent(self, e) -> None:
        m = self._mark_near(e.position().x())
        self.seek.emit(max(0.0, m["pos"] - 3) if m else self._pos_at(e.position().x()))

    def mouseMoveEvent(self, e) -> None:
        if e.buttons() & Qt.LeftButton:
            self.seek.emit(self._pos_at(e.position().x()))
            return
        m = self._mark_near(e.position().x())
        QToolTip.showText(e.globalPosition().toPoint(),
                          f"{replay.clock(m['pos'])} · {m['label']}" if m else replay.clock(self._pos_at(e.position().x())), self)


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
        when = time.strftime("%a %d %b %Y, %H:%M", time.localtime(b["start"]))
        self.title_text = f"Replay · {name} · {when} - {APP_NAME}"

        _a, events = hostdata.load_broadcast(b)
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
        self.player.setVideoSink(self.video.sink)
        self.player.positionChanged.connect(self._video_pos)
        self.player.durationChanged.connect(self._video_duration)
        self.player.mediaStatusChanged.connect(self._video_status)
        self.player.errorOccurred.connect(lambda _e, m: self.video.set_message(f"Can't play this recording: {m}"))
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
        if not self.parts:
            self.video.set_message("No recording was saved for this live.\nPress play to step through the chat and gifts.")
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
        self._sub_tail = (f"{n_rec} recording{'s' if n_rec != 1 else ''}" if n_rec else "no recording, chat and gifts only")
        self._when = when
        self.sub_lbl = label(f"{when} · {dur} long · {self._sub_tail}", "small")
        tv.addWidget(self.sub_lbl)
        head.addLayout(tv, 1)
        self.stats = {k: StatBlock(c) for k, c in (("viewers", "Watching then"), ("comments", "Comments so far"),
                                                    ("gifts", "Gifts so far"), ("diamonds", "Diamonds so far"),
                                                    ("follows", "Follows so far"))}
        for s in self.stats.values():
            head.addWidget(s)
            head.addSpacing(14)
        if self._header:  # inside the Live page the pane above already names the live, and the
            root.addLayout(head)  # numbers are on the Stats tab: no second header row there

        split = QSplitter(Qt.Horizontal)
        split.setHandleWidth(14)
        split.setChildrenCollapsible(False)
        split.setStyleSheet("QSplitter::handle { background: transparent; }")
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 0, 0)
        lv.setSpacing(8)
        from .viewer import MatchBoard
        self.board = MatchBoard()  # the on-screen standings of a multi-guest game, as in the live viewer
        self.board.hide()
        lv.addWidget(self.board)
        self.video = VideoSurface()
        self.video.setMinimumSize(280, 260)
        self.video.set_message("")
        lv.addWidget(self.video, 1)
        self.timeline = Timeline()
        self.timeline.seek.connect(self.seek)
        self.timeline.setToolTip("The whole live. Purple: recorded. Yellow ticks: biggest gifts. Blue: guests. "
                                 "Red: a battle starts or ends. Click to jump.")
        lv.addWidget(self.timeline)
        self.battle_lbl = label("", "h3")  # the battle score at the moment being played
        self.battle_lbl.hide()
        lv.addWidget(self.battle_lbl)
        ctl = FlowBox(spacing=6)  # reserves a second line when the buttons wrap
        self.play_btn = button("", "play", "primary", "Play / pause (Space)")
        self.play_btn.clicked.connect(self.toggle)
        back = button("10 s", "chevron-left", "", "Back 10 seconds (Left arrow)")
        back.clicked.connect(lambda: self.seek(self.pos - 10))
        fwd = button("10 s", "chevron-right", "", "Forward 10 seconds (Right arrow)")
        fwd.clicked.connect(lambda: self.seek(self.pos + 10))
        self.mute_btn = button("", "volume", "ghost", "Mute / unmute")
        self.mute_btn.clicked.connect(self._mute)
        self.time_lbl = label("0:00 / 0:00", "small")
        self.time_lbl.setMinimumHeight(34)
        self.speed = QComboBox()
        for v, text in SPEEDS:
            self.speed.addItem(text, float(v))
        self.speed.setCurrentIndex(1)
        self.speed.setToolTip("Playback speed")
        self.speed.currentIndexChanged.connect(lambda _i: self.player.setPlaybackRate(float(self.speed.currentData())))
        self.vol = QSlider(Qt.Horizontal)
        self.vol.setRange(0, 100)
        self.vol.setValue(80)
        self.vol.setFixedWidth(90)
        self.vol.setToolTip("Volume")
        self.vol.valueChanged.connect(lambda v: self.audio.setVolume(v / 100))
        for w in (self.play_btn, back, fwd, self.time_lbl, self.speed, self.mute_btn, self.vol):
            ctl.add(w)
        self.clip_btn = button("Open file", "external-link", "ghost", "Open this recording in your video player")
        self.clip_btn.clicked.connect(lambda: 0 <= self.part < len(self.parts) and self.win.open_path(self.parts[self.part]["path"]))
        ctl.add(self.clip_btn)
        lv.addWidget(ctl)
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
        self.filter = Segmented(FILTERS, "all")
        self.filter.changed.connect(lambda _k: self._apply_filter())
        bar.add(self.filter)
        self.search = SearchBox("Search chat, gifts or a person")
        self.search.setMinimumWidth(160)
        self.search.textChanged.connect(lambda _t: self._apply_filter())
        bar.add(self.search)
        self.follow = QCheckBox("Follow the video")
        self.follow.setChecked(True)
        self.follow.setToolTip("Keep the list scrolled to the moment that is playing")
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
        cv.addWidget(self.list, 1)
        self.empty = label("", "muted", wrap=True)
        cv.addWidget(self.empty)
        self.rtabs.addTab(chat, icons.icon("message", t.text2, 16), "Chat")

        gifts = QWidget()
        gv = QVBoxLayout(gifts)
        gv.setContentsMargins(0, 8, 0, 0)
        gv.setSpacing(6)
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
        gv.addWidget(self.gift_list, 1)
        self.rtabs.addTab(gifts, icons.icon("gift", t.text2, 16), "Gifts")

        top = QWidget()
        tv2 = QVBoxLayout(top)
        tv2.setContentsMargins(0, 8, 0, 0)
        tv2.setSpacing(6)
        self.top_lbl = label("", "small", wrap=True)
        tv2.addWidget(self.top_lbl)
        # This table changes all the time while a recording plays, so it is built to be cheap: fixed
        # column widths (nothing to measure) and only the cells that changed are rewritten.
        self.top_table = QTableWidget(0, 5)
        self.top_table.setHorizontalHeaderLabels(["#", "Gifter", "Diamonds", "Gifts", "Share"])
        self.top_table.verticalHeader().hide()
        self.top_table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        self.top_table.verticalHeader().setDefaultSectionSize(30)
        self.top_table.setShowGrid(False)
        self.top_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.top_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.top_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.top_table.setTextElideMode(Qt.ElideRight)
        hh = self.top_table.horizontalHeader()
        hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        for col, wd in ((0, 44), (2, 96), (3, 64), (4, 64)):
            hh.setSectionResizeMode(col, QHeaderView.Fixed)
            hh.resizeSection(col, wd)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        self.top_table.setToolTip("Who has given most up to the moment being played. Right-click for their Gifter profile.")
        from .people import enable_people as _people_menu
        _people_menu(self.top_table, self.win, gifter=self.open_gifter)
        tv2.addWidget(self.top_table, 1)
        self._top_n = 100
        self.top_more = button("Show 100 more", "chevron-right", "ghost", "Show the next 100 gifters")
        self.top_more.clicked.connect(self._top_show_more)
        tv2.addWidget(self.top_more, 0, Qt.AlignLeft)
        self.rtabs.addTab(top, icons.icon("crown", t.text2, 16), "Top gifters")

        self.people_host = QWidget()
        pv = QVBoxLayout(self.people_host)
        pv.setContentsMargins(0, 8, 0, 0)
        self.rtabs.addTab(self.people_host, icons.icon("users", t.text2, 16), "People")

        guests = QWidget()
        uv = QVBoxLayout(guests)
        uv.setContentsMargins(0, 8, 0, 0)
        uv.setSpacing(6)
        self.guest_lbl = label("", "small", wrap=True)
        uv.addWidget(self.guest_lbl)
        self.guest_list = QListWidget()
        from .people import enable_people
        enable_people(self.guest_list, self.win, double_click=True)
        uv.addWidget(self.guest_list, 1)
        self._guests_tab = self.rtabs.addTab(guests, icons.icon("users", t.text2, 16), "Guests")

        stats = QWidget()
        sv = QVBoxLayout(stats)
        sv.setContentsMargins(0, 10, 0, 0)
        sv.setSpacing(10)
        sv.addWidget(label("The live as it stood at the moment being played.", "small"))
        tiles = TileLayout(min_width=140, spacing=10, max_cols=3)
        self.tiles: dict[str, StatCard] = {}
        for k, icon, cap, tone in (("viewers", "eye", "Watching then", "info"), ("peak", "trending-up", "Peak so far", "info"),
                                   ("time", "clock", "Into the live", "accent"), ("comments", "message", "Comments so far", "accent"),
                                   ("gifts", "gift", "Gifts so far", "warning"), ("diamonds", "sparkles", "Diamonds so far", "warning"),
                                   ("gifters", "crown", "Gifters so far", "warning"), ("follows", "user-plus", "Follows so far", "live"),
                                   ("likes", "heart", "Likes so far", "live")):
            c = StatCard(icon, cap, tone)
            self.tiles[k] = c
            tiles.addWidget(c)
        sv.addLayout(tiles)
        sv.addStretch(1)
        self.rtabs.addTab(stats, icons.icon("chart", t.text2, 16), "Stats")
        self.rtabs.currentChanged.connect(lambda _i: self._sync_tabs(force=True))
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
        w = self.rtabs.currentIndex()
        name = self.rtabs.tabText(w).split(" (")[0]
        ts = self.b["start"] + self.pos
        if name == "Gifts":
            self.feed.set_pos(self.pos)
            self.gift_lbl.setText(f"{self.feed.n:,} of {len(self.gift_items):,} gifts so far · newest first")
        elif name == "Top gifters":
            n = bisect.bisect_right(self._gift_pos, self.pos)
            if (n != self._g_shown and now - self._top_at >= 1.0) or force:
                self._g_shown, self._top_at = n, now
                rows = self._gifters_at(self.pos)
                self._fill_top(rows)
                self.top_lbl.setText(f"{len(rows):,} people have gifted {sum(r['diamonds'] for r in rows):,} diamonds up to "
                                     f"{replay.clock(self.pos)}. The list fills as the recording plays.")
        elif name == "People":
            if self._people is None:  # the whole live's audience: built the first time the tab is opened
                from .. import analytics
                from .pages.scorecards import AudiencePanel
                self._people = AudiencePanel(self)
                self._people.max_rows = 18
                self._people.set_rows(analytics.audience(self._events_all), "Everyone seen in the whole live.")
                self.people_host.layout().addWidget(self._people)
        elif name == "Guests":
            i = bisect.bisect_right(self._guest_ts, ts) - 1
            if i != self._guest_shown or force:
                self._guest_shown = i
                on = [g for g in (self._guest_ev[i].get("guests") or []) if isinstance(g, dict) and not g.get("left")] if i >= 0 else []
                self.guest_list.clear()
                from .people import tag
                for g in on:
                    nm = flatten(g.get("nickname") or g.get("handle") or f"Guest #{str(g.get('id', ''))[-6:]}")
                    it = QListWidgetItem(icons.icon("user", theme.current().info, 16),
                                         nm + (f"  (@{g['handle']})" if g.get("handle") else ""))
                    self.guest_list.addItem(tag(it, g))
                self.guest_lbl.setText(f"{len(on)} on screen with the host at {replay.clock(self.pos)}" if on
                                       else "Nobody on screen with the host at this moment.")
        elif name == "Stats":
            tot = self.totals.at(self.pos)
            j = bisect.bisect_right(self._stat_ts, ts) - 1
            tl = self.tiles
            tl["viewers"].set(f"{self._stat_viewers[j]:,}" if j >= 0 else "–")
            tl["peak"].set(f"{self._stat_peak[j]:,}" if j >= 0 else "–")
            tl["likes"].set(human_count(self._stat_likes[j]) if j >= 0 else "–")
            tl["time"].set(replay.clock(self.pos), f"of {replay.clock(self.total)}")
            tl["comments"].set(f"{tot['comments']:,}")
            tl["gifts"].set(f"{tot['gifts']:,}")
            tl["diamonds"].set(f"{tot['diamonds']:,}")
            tl["follows"].set(f"{tot['follows']:,}")
            tl["gifters"].set(f"{len(self._gifters_at(self.pos)):,}")

    def _fill_top(self, rows: list[dict]) -> None:
        """Write the first `_top_n` gifters into the table, touching only what changed."""
        from .pages.insights import person
        from .people import ROLE, as_person
        total = sum(r["diamonds"] for r in rows) or 1
        shown = rows[:self._top_n]
        t = self.top_table
        if t.rowCount() != len(shown):
            t.setRowCount(len(shown))
        right = Qt.AlignRight | Qt.AlignVCenter
        for i, r in enumerate(shown):
            cells = (str(i + 1), flatten(person(r)), f"{r['diamonds']:,}", str(r["gifts"]), f"{r['diamonds'] / total:.0%}")
            for c, text in enumerate(cells):
                it = t.item(i, c)
                if it is None:
                    it = QTableWidgetItem(text)
                    if c != 1:
                        it.setTextAlignment(right)
                    t.setItem(i, c, it)
                elif it.text() != text:
                    it.setText(text)
            first = t.item(i, 0)
            who = as_person(r)
            if first.data(ROLE) != who:  # the right-click menu reads the person from here
                first.setData(ROLE, who)
                t.item(i, 1).setData(ROLE, who)
        left = len(rows) - len(shown)
        self.top_more.setVisible(left > 0)
        if left > 0:
            self.top_more.setText(f" Show {min(100, left)} more  ·  {left:,} not shown")

    def _top_show_more(self) -> None:
        self._top_n += 100
        self._sync_tabs(force=True)

    def _gift_menu(self, pos) -> None:
        ix = self.gift_list.indexAt(pos)
        if ix.isValid():
            it = self.feed.item(ix.row())
            person_menu(self.win, self.gift_list, it["user"], self.gift_list.viewport().mapToGlobal(pos),
                        extra=[("Jump the video here", "play", lambda: self.seek(it["pos"] - 1))],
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
        self.count_lbl.setText(f"{len(shown):,} of {len(self.items):,} moments")
        self.list.setVisible(bool(shown))
        self.empty.setVisible(not shown)
        self.empty.setText("Nothing was logged for this live." if not self.items else "Nothing matches this filter.")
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
        extra = [("Jump the video here", "play", lambda: self.seek(it["pos"] - 1))]
        if u.get("id") or u.get("handle"):
            extra.append(("Show only this person", "search",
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
        self.battle_lbl.setVisible(bs is not None)
        if bs is not None:
            tail = ({"won": "won", "lost": "lost", "draw": "draw"}.get(bs["result"], "ended") if bs["over"]
                    else f"{replay.clock(bs['left'])} left")
            self.battle_lbl.setText(f"Battle against {bs['opponent'] or 'another host'}  ·  "
                                    f"{bs['mine']:,} to {bs['theirs']:,}  ·  {tail}")
        self._sync_tabs()

    def seek(self, pos: float) -> None:
        """Go to this second of the broadcast: the right recording at the right place, or chat only."""
        self.pos = min(self.total, max(0.0, pos))
        hit = replay.part_for(self.parts, self.pos)
        if hit is None:
            if self.parts:
                self.player.pause()
                self.video.clear()
                self.video.set_message("No recording for this part of the live.\nThe chat and gifts carry on.")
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
                self.video.set_message("Loading the recording…")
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
            self.sub_lbl.setText(f"{self._when} · {replay.clock(self.total)} long · {self._sub_tail}")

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
        want = Qt.Horizontal if self.width() >= 720 else Qt.Vertical
        if self.split.orientation() != want:
            self.split.setOrientation(want)
            self.split.setSizes([640, 500] if want == Qt.Horizontal else [460, 400])
        self.video.setMinimumHeight(260 if want == Qt.Horizontal else 170)
        if want == Qt.Vertical:  # the buttons may wrap to two lines: give the video side the room it needs
            QTimer.singleShot(60, self._fit_stack)

    def _fit_stack(self) -> None:
        try:
            if self.split.orientation() != Qt.Vertical:
                return
            left = self.split.widget(0)
            lay = left.layout()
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
        self.resize(1180, 760)
        self.setMinimumSize(760, 520)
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
