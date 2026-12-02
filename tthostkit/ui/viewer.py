"""In-app live viewer: video + Chat / Gifts / Viewers / Guests / Stats tabs."""
from __future__ import annotations

import html
import time
import webbrowser

from PySide6.QtCore import Qt, QTimer, QUrl

from .people import enable_people, person_menu, tag
from PySide6.QtGui import QColor
from PySide6.QtGui import QImage, QPainter, QPainterPath
from PySide6.QtCore import QRectF
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer, QVideoSink
from PySide6.QtWidgets import (QAbstractItemView, QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel, QListWidget,
                               QListWidgetItem, QSlider, QSplitter, QStackedLayout, QTabWidget, QTableWidget,
                               QTableWidgetItem, QTextBrowser, QVBoxLayout, QWidget)

from ..logic import human_count, human_duration
from . import icons, rtl, theme
from .widgets import Split, Avatar, Card, ElideLabel, EmptyState, Pill, button, flatten, label, set_icon
from ..i18n import tr, ntr, N_
from .. import i18n

# What a watched account was spotted doing in the room (the "kind" of a "spotted" event), as the chat says it.
SPOT_KINDS = {"comment": N_("comment"), "follow": N_("follow"), "share": N_("share"), "join": N_("join"),
              "gift": N_("gift"), "like": N_("like"), "guest": N_("guest")}


class VideoSurface(QWidget):
    """Paints frames from a QVideoSink (rounded, aspect-fit) with a status overlay.
    Unlike QVideoWidget it can be grabbed for screenshots and draws text on top."""

    def __init__(self):
        super().__init__()
        self.sink = QVideoSink(self)
        self.sink.videoFrameChanged.connect(self._frame)
        self.image = QImage()
        self.message = tr("Connecting to the live room…")
        self.frames = 0
        rtl.keep_ltr(self)   # the video picture
        self.setMinimumSize(300, 420)

    def _frame(self, f):
        if not self.isVisible() or not self.window().isVisible():
            return  # nobody is looking: skip the costly frame conversion
        img = f.toImage()
        if not img.isNull():
            self.image = img
            self.frames += 1
            if self.message and self.frames > 2:
                self.message = ""
            self.update()

    def set_message(self, text: str):
        self.message = text
        self.update()

    def clear(self):
        self.image = QImage()
        self.update()

    def paintEvent(self, _e):
        p = rtl.painter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect())
        clip = QPainterPath()
        clip.addRoundedRect(r, 14, 14)
        p.setClipPath(clip)
        p.fillRect(r, QColor("#000000"))
        if not self.image.isNull():
            iw, ih = self.image.width(), self.image.height()
            s = min(r.width() / iw, r.height() / ih)
            w, h = iw * s, ih * s
            p.drawImage(QRectF(r.center().x() - w / 2, r.center().y() - h / 2, w, h), self.image)
        if self.message:
            p.fillRect(r, QColor(0, 0, 0, 120 if not self.image.isNull() else 0))
            p.setPen(QColor("#C3C8D4"))
            f = p.font()
            f.setPixelSize(13)
            p.setFont(f)
            p.drawText(r.adjusted(20, 0, -20, 0), Qt.AlignCenter | Qt.TextWordWrap, self.message)


class StatTile(QFrame):
    def __init__(self, icon: str, caption: str):
        super().__init__()
        self.setProperty("card", "flat")
        v = QVBoxLayout(self)
        v.setContentsMargins(14, 12, 14, 12)
        v.setSpacing(2)
        top = QHBoxLayout()
        ic = QLabel()
        ic.setPixmap(icons.pixmap(icon, theme.current().muted, 14))
        top.addWidget(ic)
        top.addWidget(label(caption, "small"))
        top.addStretch(1)
        v.addLayout(top)
        self.value = label("0", "h2")
        v.addWidget(self.value)


class Scoreboard(QWidget):
    """The battle score, like the bar TikTok draws over the video.

    Two sides (two hosts, or two teams): a split bar with both scores, the time left, the hosts
    of each team with their own points, and each side's top supporters.
    More than two sides: a ranked list, one line per host or team."""

    def __init__(self):
        super().__init__()
        self.st: dict | None = None
        rtl.keep_ltr(self)   # battle scores, left and right as on TikTok's own screen
        self.setFixedHeight(76)
        self._tick = QTimer(self)
        self._tick.setInterval(1000)
        self._tick.timeout.connect(self._count)
        self._got = 0.0
        self.setToolTip(tr("Battle score from TikTok. In a team battle each host's own points are listed under the team."))

    # -- sizing ----------------------------------------------------------------------
    def _fit(self) -> None:
        sides = (self.st or {}).get("sides") or []
        if len(sides) > 2:
            h = 30 + min(8, len(sides)) * 22 + 6
        else:
            teams = any(len(s.get("members") or []) > 1 for s in sides)
            h = 96 if teams else 76
        if self.height() != h:
            self.setFixedHeight(h)

    def set_state(self, st: dict | None) -> None:
        if not st or len(st.get("sides") or []) < 2:
            return
        self.st = dict(st)
        self._got = time.time()
        self._fit()
        self.show()
        if st["status"] == "running":
            self._tick.start()
        else:
            self._tick.stop()
            QTimer.singleShot(90_000, self._hide_if_over)  # keep the result on screen for a while
        self.update()

    def show_at(self, st: dict | None) -> None:
        """Replay: draw the bar as it stood at one moment (no clock of its own); None hides it."""
        if not st or len(st.get("sides") or []) < 2:
            if self.isVisible():
                self.hide()
            return
        self._tick.stop()
        changed = st != self.st
        self.st = st
        self._fit()
        if not self.isVisible():
            self.show()
        if changed:
            self.update()

    def _hide_if_over(self) -> None:
        if self.st and self.st["status"] != "running":
            self.hide()

    def _count(self) -> None:
        if self.st and self.st["status"] == "running" and self.st.get("ends") and time.time() > self.st["ends"] + 3:
            self.st["status"] = "ended"
            self._tick.stop()
        self.update()

    # -- words -----------------------------------------------------------------------
    @staticmethod
    def _name(s: dict) -> str:
        from ..battle import side_name
        return flatten(side_name(s))

    def _clock(self) -> str:
        st = self.st
        if not st.get("ends"):
            return tr("BATTLE")  # i18n: in the middle of the score bar while a battle with no end time runs
        left = (int(st.get("left") or 0) if st.get("replay")  # a replay carries the time left at that moment
                else max(0, int(st["ends"] - time.time())))
        return f"{left // 60}:{left % 60:02d}"

    @staticmethod
    def _members(s: dict) -> str:
        from ..battle import host_name
        return "   ".join(f"{flatten(host_name(m))[:14]} {i18n.fmt_int(m['score'])}" for m in (s.get("members") or []))

    @staticmethod
    def _tops(s: dict) -> str:
        return "   ".join(f"{flatten(x.get('nickname') or tr('viewer'))[:14]} {i18n.fmt_int(x['score'])}" for x in (s.get("top") or [])[:3])

    # -- drawing ---------------------------------------------------------------------
    def paintEvent(self, _e) -> None:
        st = self.st
        if not st:
            return
        t = theme.current()
        p = rtl.painter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        card = QPainterPath()
        card.addRoundedRect(QRectF(0, 0, w, self.height()), 12, 12)
        p.fillPath(card, QColor(t.surface))
        if len(st["sides"]) > 2:
            self._paint_many(p, t, w)
        else:
            self._paint_two(p, t, w)

    def _paint_two(self, p: QPainter, t, w: int) -> None:
        st = self.st
        a, b = st["sides"][0], st["sides"][1]
        total = a["score"] + b["score"]
        share = a["score"] / total if total else 0.5
        bar = QRectF(12, 30, w - 24, 14)
        p.setPen(Qt.NoPen)
        clip = QPainterPath()
        clip.addRoundedRect(bar, 7, 7)
        p.setClipPath(clip)
        p.fillRect(bar, QColor(t.info))
        p.fillRect(QRectF(bar.x(), bar.y(), bar.width() * max(0.03, min(0.97, share)), bar.height()), QColor(t.live))
        p.setClipping(False)
        f = p.font()
        f.setBold(True)
        f.setPointSizeF(10.5)
        p.setFont(f)
        p.setPen(QColor(t.text))
        fm = p.fontMetrics()
        half = (w - 24) // 2 - 60
        p.drawText(QRectF(12, 6, half, 20), Qt.AlignLeft | Qt.AlignVCenter,
                   fm.elidedText(f"{i18n.fmt_int(a['score'])}  {self._name(a)}", Qt.ElideRight, half))
        p.drawText(QRectF(w - 12 - half, 6, half, 20), Qt.AlignRight | Qt.AlignVCenter,
                   fm.elidedText(f"{self._name(b)}  {i18n.fmt_int(b['score'])}", Qt.ElideLeft, half))
        running = st["status"] == "running"
        if running:
            mid = self._clock()
        else:
            lead = a["score"] - b["score"]
            # i18n: in the middle of the score bar when a battle is over: one short word in capitals
            mid = (tr("WON") if lead > 0 else tr("LOST") if lead < 0 else tr("DRAW")) if a.get("mine") else tr("ENDED")
            mid = p.fontMetrics().elidedText(mid, Qt.ElideRight, 120)
        p.setPen(QColor(t.warning if running else t.text))
        p.drawText(QRectF(w / 2 - 60, 6, 120, 20), Qt.AlignCenter, mid)
        f.setBold(False)
        f.setPointSizeF(8.5)
        p.setFont(f)
        fm = p.fontMetrics()
        y = 50
        if any(len(s.get("members") or []) > 1 for s in (a, b)):  # a team battle: each host's own points
            p.setPen(QColor(t.text2))
            p.drawText(QRectF(12, y, half + 40, 18), Qt.AlignLeft | Qt.AlignVCenter,
                       fm.elidedText(self._members(a), Qt.ElideRight, half + 40))
            p.drawText(QRectF(w - 52 - half, y, half + 40, 18), Qt.AlignRight | Qt.AlignVCenter,
                       fm.elidedText(self._members(b), Qt.ElideRight, half + 40))
            y += 20
        p.setPen(QColor(t.muted))
        p.drawText(QRectF(12, y, half + 40, 18), Qt.AlignLeft | Qt.AlignVCenter,
                   fm.elidedText(self._tops(a), Qt.ElideRight, half + 40))
        p.drawText(QRectF(w - 52 - half, y, half + 40, 18), Qt.AlignRight | Qt.AlignVCenter,
                   fm.elidedText(self._tops(b), Qt.ElideRight, half + 40))

    def _paint_many(self, p: QPainter, t, w: int) -> None:
        """Three or more hosts or teams: a ranked list."""
        st = self.st
        rows = sorted(st["sides"], key=lambda s: -s["score"])[:8]
        running = st["status"] == "running"
        f = p.font()
        f.setBold(True)
        f.setPointSizeF(9.5)
        p.setFont(f)
        p.setPen(QColor(t.warning if running else t.text))
        n = len(st["sides"])
        if st.get("team"):
            head = ntr("Battle · {n} team · {clock} left", "Battle · {n} teams · {clock} left", n, clock=self._clock()) if running else ntr("Battle · {n} team · ended", "Battle · {n} teams · ended", n)
        else:
            head = ntr("Battle · {n} host · {clock} left", "Battle · {n} hosts · {clock} left", n, clock=self._clock()) if running else ntr("Battle · {n} host · ended", "Battle · {n} hosts · ended", n)
        p.drawText(QRectF(12, 6, w - 24, 18), Qt.AlignLeft | Qt.AlignVCenter, head)
        top = max(1, rows[0]["score"])
        name_w = min(240, max(110, w // 2 - 60))
        for i, s in enumerate(rows):
            y = 28 + i * 22
            f.setBold(bool(s.get("mine")) or i == 0)
            f.setPointSizeF(9.0)
            p.setFont(f)
            fm = p.fontMetrics()
            p.setPen(QColor(t.text))
            p.drawText(QRectF(12, y, 18, 20), Qt.AlignLeft | Qt.AlignVCenter, str(i + 1))
            nm = tr("{name}  (you)", name=self._name(s)) if s.get("mine") else self._name(s)
            p.drawText(QRectF(30, y, name_w, 20), Qt.AlignLeft | Qt.AlignVCenter, fm.elidedText(nm, Qt.ElideRight, name_w))
            bx = 38 + name_w
            bw = max(20, w - bx - 92)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(t.border))
            p.drawRoundedRect(QRectF(bx, y + 7, bw, 7), 3.5, 3.5)
            p.setBrush(QColor(t.live if s.get("mine") else t.info))
            p.drawRoundedRect(QRectF(bx, y + 7, max(3.0, bw * s["score"] / top), 7), 3.5, 3.5)
            p.setPen(QColor(t.text))
            p.drawText(QRectF(w - 88, y, 76, 20), Qt.AlignRight | Qt.AlignVCenter, i18n.fmt_int(s["score"]))


class MatchBoard(QWidget):
    """The standings of a multi-guest game: everyone on screen with their points, best first,
    each with a bar against the leader."""

    ROW = 20

    def __init__(self):
        super().__init__()
        self.st: dict | None = None
        self._fade = QTimer(self)
        self._fade.setSingleShot(True)
        self._fade.timeout.connect(self.hide)  # scores stopped arriving: the game is over
        rtl.keep_ltr(self)   # the sides of a game, as on TikTok's own screen
        self.setToolTip(tr("Points of everyone on screen, as TikTok sends them. The host is marked."))

    def set_state(self, st: dict | None) -> None:
        if not st or len(st.get("rows") or []) < 2 or not st.get("active", True):
            return
        self.st = st
        self.setFixedHeight(12 + min(9, len(st["rows"])) * self.ROW + 18)
        self.show()
        self._fade.start(180_000)
        self.update()

    def paintEvent(self, _e) -> None:
        st = self.st
        if not st:
            return
        t = theme.current()
        p = rtl.painter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        card = QPainterPath()
        card.addRoundedRect(QRectF(0, 0, w, self.height()), 12, 12)
        p.fillPath(card, QColor(t.surface))
        rows = st["rows"][:9]
        top = max(1, rows[0]["score"])
        f = p.font()
        f.setPointSizeF(9.0)
        name_w = min(170, max(90, w // 3))
        for i, r in enumerate(rows):
            y = 8 + i * self.ROW
            f.setBold(i == 0)
            p.setFont(f)
            fm = p.fontMetrics()
            name = flatten(r.get("nickname") or (("@" + r["handle"]) if r.get("handle") else tr("Guest {id}", id=r["id"][-4:])))
            if r.get("host"):
                name = tr("{name}  (host)", name=name)
            p.setPen(QColor(t.text))
            p.drawText(QRectF(10, y, 18, self.ROW - 2), Qt.AlignLeft | Qt.AlignVCenter, str(r.get("place", i + 1)))
            p.drawText(QRectF(28, y, name_w, self.ROW - 2), Qt.AlignLeft | Qt.AlignVCenter,
                       fm.elidedText(name, Qt.ElideRight, name_w))
            bar_x = 36 + name_w
            bar_w = max(20, w - bar_x - 86)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(t.border))
            p.drawRoundedRect(QRectF(bar_x, y + 6, bar_w, 7), 3.5, 3.5)
            p.setBrush(QColor(t.live if i == 0 else t.accent))
            p.drawRoundedRect(QRectF(bar_x, y + 6, max(3.0, bar_w * r["score"] / top), 7), 3.5, 3.5)
            p.setPen(QColor(t.text))
            p.drawText(QRectF(w - 82, y, 72, self.ROW - 2), Qt.AlignRight | Qt.AlignVCenter, i18n.fmt_int(r["score"]))
        f.setBold(False)
        f.setPointSizeF(8.0)
        p.setFont(f)
        p.setPen(QColor(t.muted))
        more = len(st["rows"]) - len(rows)
        p.drawText(QRectF(10, self.height() - 18, w - 20, 14), Qt.AlignLeft | Qt.AlignVCenter,
                   tr("Points on screen · total {total} · {more} more not shown", total=i18n.fmt_int(st.get("total", 0)), more=more)
                   if more > 0 else tr("Points on screen · total {total}", total=i18n.fmt_int(st.get("total", 0))))


class LiveViewer(QWidget):
    def __init__(self, win, handle: str):
        super().__init__()
        self.win = win
        self.engine = win.engine
        self.handle = handle
        self.stream_url = ""
        self.started = time.time()
        self._retry = 0
        t = theme.current()
        acc = self.engine.db.account(handle=handle) or {"handle": handle}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)
        # header
        hdr = Card(pad=14)
        hh = QHBoxLayout()
        hh.setSpacing(12)
        self.avatar = Avatar(40)
        self.avatar.set(acc.get("avatar_path"), handle, bool(acc.get("is_live")), acc.get("nickname") or handle)
        hh.addWidget(self.avatar)
        tv = QVBoxLayout()
        tv.setSpacing(1)
        nm = QHBoxLayout()
        n = ElideLabel("", "h2", Qt.ElideRight)   # gives way (with …) before anything in the header overlaps
        n.setTextFormat(Qt.PlainText)
        n.setText(flatten(acc.get("nickname") or handle)[:40])
        n.setMinimumWidth(48)
        n.setMaximumWidth(n.fontMetrics().horizontalAdvance(n.text()) + 28)   # (the heading font is larger than the one measured)
        nm.addWidget(n, 100)
        self.name_lbl = n
        self.live_pill = Pill(tr("CONNECTING"), "neutral", dot=True)
        nm.addWidget(self.live_pill)
        self.rec_pill = Pill("", "live", dot=True)
        nm.addWidget(self.rec_pill)
        nm.addStretch(1)
        tv.addLayout(nm)
        self.title = ElideLabel("", "small", Qt.ElideRight)   # a long live title shortens; it is whole in the tooltip
        self.title.setTextFormat(Qt.PlainText)
        self.title.setText(f"@{handle}")
        tv.addWidget(self.title)
        hh.addLayout(tv, 1)
        self.viewers_lbl = label("", "h3")
        hh.addWidget(self.viewers_lbl)
        self.mute_btn = button("", "volume-x", "ghost", tr("Mute / unmute"))
        self.mute_btn.setAccessibleName(tr("Mute or unmute"))
        self.mute_btn.clicked.connect(self._toggle_mute)
        hh.addWidget(self.mute_btn)
        self.vol = QSlider(Qt.Horizontal)
        self.vol.setFixedWidth(90)
        self.vol.setRange(0, 100)
        self.vol.setValue(int(self.engine.settings.get("live.viewer_volume")))
        self.vol.setAccessibleName(tr("Volume"))
        self.vol.setToolTip(tr("Volume"))
        self.vol.valueChanged.connect(self._vol)
        hh.addWidget(self.vol)
        self.rec_btn = button(tr("Record"), "record", "", tr("Start or stop recording with ffmpeg"),
                              icon_color=theme.current().live)
        self.rec_btn.setMinimumWidth(118)
        self.rec_btn.clicked.connect(self._rec_clicked)
        self._rec_pending = False
        self._rec_blink = False
        hh.addWidget(self.rec_btn)
        mk = button(tr("Mark"), "pin", "", tr("Mark this moment (Ctrl+M). It shows up under Analytics → Host → Broadcasts → Highlights, ready to clip."))
        mk.setShortcut("Ctrl+M")
        mk.clicked.connect(self._mark)
        hh.addWidget(mk)
        cp = button("", "eye", "ghost", tr("Open the co-pilot: a small always-on-top window with new chatters, "
                    "returning supporters, unanswered questions and your goal"))
        cp.clicked.connect(lambda: self.win.open_copilot(handle))
        cp.setProperty("area", "copilot")  # the main window hides it while the co-pilot is switched off in Settings
        cp.setAccessibleName(tr("Open the co-pilot"))
        ob = button("", "compass", "ghost", tr("Open this live in the in-app browser"))
        ob.setAccessibleName(tr("Open this live in the in-app browser"))
        ob.clicked.connect(lambda: self.win.browse(handle, "live"))
        # The two that matter least sit in a box of their own: in a narrow pane the box and the volume slider go,
        # and "More" offers the same two, so Record and Mark never end up under one another.
        self.extras = QWidget()
        eh = QHBoxLayout(self.extras)
        eh.setContentsMargins(0, 0, 0, 0)
        eh.setSpacing(12)
        eh.addWidget(cp)
        eh.addWidget(ob)
        if not getattr(self.win, "area_on", lambda _a: True)("copilot"):
            cp.hide()
        hh.addWidget(self.extras)
        self.more_btn = button("", "chevron-down", "ghost", tr("More: volume, the co-pilot and the in-app browser"))
        self.more_btn.setAccessibleName(tr("More actions for this live"))
        self.more_btn.clicked.connect(self._more_menu)
        hh.addWidget(self.more_btn)
        self.more_btn.hide()
        self.close_btn = button("", "x", "ghost", tr("Disconnect and close viewer"))
        self.close_btn.setAccessibleName(tr("Disconnect and close the viewer"))
        hh.addWidget(self.close_btn)
        hdr.add(hh)
        root.addWidget(hdr)
        self._hdr_narrow = False

        split = Split("viewer", handle=12)
        # video
        self.video = VideoSurface()
        self.video.setMinimumSize(230, 300)
        vbox = QWidget()
        vl = QVBoxLayout(vbox)
        vl.setContentsMargins(0, 0, 0, 0)
        vl.setSpacing(8)
        self.scoreboard = Scoreboard()
        self.scoreboard.hide()  # appears when the host is in a battle
        vl.addWidget(self.scoreboard)
        self.gap_lbl = QLabel("")  # the battle gap and scoring rates; its last seconds are highlighted
        self.gap_lbl.setAlignment(Qt.AlignCenter)
        self.gap_lbl.setWordWrap(True)
        self.gap_lbl.hide()
        vl.addWidget(self.gap_lbl)
        self._gap_series: list[tuple[float, int, int]] = []
        self._gap_id = None
        self.matchboard = MatchBoard()
        self.matchboard.hide()  # appears in a multi-guest game, when the people on screen have points
        vl.addWidget(self.matchboard)
        vl.addWidget(self.video, 1)
        split.addWidget(vbox)
        # tabs
        self.tabs = QTabWidget()
        self._pending: list[str] = []
        self._watched: set[str] = set()
        self._watched_at = 0.0
        self._say_timer = QTimer(self)
        self._say_timer.setSingleShot(True)
        self._say_timer.timeout.connect(self._flush_chat)
        self.chat = QTextBrowser()
        self.chat.document().setMaximumBlockCount(int(self.engine.settings.get("live.chat_buffer")))
        self.chat.setOpenLinks(False)
        self._chat_people: dict[str, dict] = {}
        self.chat.setContextMenuPolicy(Qt.CustomContextMenu)
        self.chat.customContextMenuRequested.connect(self._chat_menu)
        self.chat.anchorClicked.connect(self._chat_click)
        self.chat.setToolTip(tr("Click a name for their profile and more"))
        self.chat.setStyleSheet("QTextBrowser { padding: 8px; }")
        from . import livetabs as lt
        self.gifts = QListWidget()
        gf = QWidget()
        gfl = QVBoxLayout(gf)
        gfl.setContentsMargins(0, 8, 0, 0)
        gfl.setSpacing(6)
        self.gift_lbl = label(tr("Every gift as it arrives, newest first."), "small")
        gfl.addWidget(self.gift_lbl)
        gfl.addWidget(self.gifts, 1)

        tg = QWidget()
        tgl = QVBoxLayout(tg)
        tgl.setContentsMargins(0, 8, 0, 0)
        tgl.setSpacing(6)
        self.top_lbl = label(tr("Everyone who has gifted since this app connected, biggest first."), "small", wrap=True)
        tgl.addWidget(self.top_lbl)
        self.gifters = lt.gifter_table(self.win, self.open_gifter)
        tgl.addWidget(self.gifters, 1)

        rk = QWidget()
        rl = QVBoxLayout(rk)
        rl.setContentsMargins(0, 8, 0, 0)
        rl.setSpacing(6)
        rl.addWidget(lt.note(tr(lt.RANK_NOTE)))
        self.viewers = lt.rank_table(self.win, self.open_gifter)
        rl.addWidget(self.viewers, 1)

        from .pages.scorecards import AudiencePanel
        self.people = AudiencePanel(self, fills=True)  # everyone seen since the app connected, with what they did
        self.people.max_rows = 18

        self.guests = QListWidget()
        self.guests_empty = EmptyState("users", tr("No guests"), tr("People who join the host on screen appear here."),
                                       compact=True)
        gw = QWidget()
        gl = QVBoxLayout(gw)
        gl.addWidget(self.guests)
        gl.addWidget(self.guests_empty)

        pages = {"chat": self._wrap(self.chat), "gifts": gf, "gifters": tg, "ranking": rk,
                 "people": self._wrap(self.people), "guests": gw, "stats": self._stats_tab()}
        tips = {"gifters": tr("Everyone who has gifted since this app connected, with diamonds, gifts and share."),
                "ranking": tr("TikTok's own leaderboard for this room, in TikTok's points."),
                "people": tr("Everyone this app has seen in the room since it connected: gifters, chatters, likers and "
                          "people who only watched.")}
        self._tab_keys = []
        for key, text, icon in lt.TABS:  # the same tabs in the same order as Replay
            i = self.tabs.addTab(pages[key], icons.icon(icon, t.text2, 16), tr(text))
            self._tab_keys.append(key)
            if key in tips:
                self.tabs.setTabToolTip(i, tips[key])
        self._guests_tab = self._tab_keys.index("guests")
        self._people_timer = QTimer(self)
        self._people_timer.setInterval(2500)
        self._people_timer.timeout.connect(self._refresh_people)
        self._people_timer.start()
        self.tabs.currentChanged.connect(lambda _i: self._refresh_people())
        split.addWidget(self.tabs)
        split.setSizes([440, 560])
        self.split = split
        self.tabs.setMinimumWidth(330)  # fits beside the video in a narrow pane; the tab bar scrolls if it must
        # every tab stays in sight at any width and in any language (full names, then short ones, then icons with
        # the open tab named), as in Replay: no scroll arrows and no tab cut down to its icon at the edge
        from .replay import TAB_TEXT, FitTabs
        short = {key: TAB_TEXT[key][1] for key in ("gifters", "ranking")}   # Replay's own short names for the two long ones
        self.tab_fit = FitTabs(self.tabs, [(tr(text), tr(short.get(key, text)), tips.get(key, "")) for key, text, _icon in lt.TABS])
        root.addWidget(split, 1)

        # player
        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.audio.setVolume(self.vol.value() / 100)
        self.audio.setMuted(bool(self.engine.settings.get("live.viewer_muted")))
        self.player.setAudioOutput(self.audio)
        from . import screenrec
        screenrec.register_player(self.player, self.audio)   # so a Mac recording can carry this player's sound
        self.player.setVideoSink(self.video.sink)
        self.player.errorOccurred.connect(self._player_error)
        self.player.mediaStatusChanged.connect(self._status)
        self._update_mute_icon()

        self.engine.live_event.connect(self._on_event)
        for lst in (self.gifts, self.guests):  # the ranking and gifter tables bring their own menus
            enable_people(lst, self.win, double_click=True)
        sess = self.engine.sessions.get(handle)  # opened in the middle of a battle: show the score at once
        if sess is not None and getattr(sess, "battles", None) is not None:
            st = sess.battles.state(time.time())
            if st and st["status"] == "running":
                self.scoreboard.set_state(st)
        if sess is not None and getattr(sess, "scores", None) is not None and sess.scores.cur:
            self.matchboard.set_state(sess.scores.cur)
        self.engine.recording_changed.connect(self._on_rec)
        self._on_rec(handle, handle in self.engine.recorders)
        self.clock = QTimer(self)
        self.clock.timeout.connect(self._tick)
        self.clock.start(1000)
        # attach to existing session or connect
        s = self.engine.sessions.get(handle)
        if s and s.connected:
            self._connected({"room_id": s.room_id, "title": s.title, "stream_url": s.stream_url,
                             "viewers": s.stats.viewers})
            for kind, p in list(self.engine.chat_buffers.get(handle, []))[-300:]:
                self._on_event(handle, kind, p)
            self._stats(s.stats.as_dict() | {"guests": [g for g in s.guests.values() if not g.get("left")]})
        elif not s:
            self.engine.connect_live(handle)

    def _wrap(self, w):
        c = QWidget()
        v = QVBoxLayout(c)
        v.setContentsMargins(0, 8, 0, 0)
        v.addWidget(w)
        return c

    def _table(self, t: QTableWidget):
        t.verticalHeader().hide()
        t.setShowGrid(False)
        t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectRows)
        t.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        t.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        t.verticalHeader().setDefaultSectionSize(32)

    HEADER_FULL = 880   # below this width the header keeps Record, Mark and Close, and puts the rest under "More"

    def _fit_header(self) -> None:
        narrow = self.width() < self.HEADER_FULL
        if narrow != self._hdr_narrow:
            self._hdr_narrow = narrow
            self.extras.setVisible(not narrow)
            self.vol.setVisible(not narrow)
            self.more_btn.setVisible(narrow)

    def _more_menu(self) -> None:
        from PySide6.QtWidgets import QMenu, QWidgetAction
        t = theme.current()
        m = QMenu(self)
        box = QWidget()                                  # the volume slider, which has no room in the header now
        bh = QHBoxLayout(box)
        bh.setContentsMargins(12, 6, 12, 6)
        bh.addWidget(label(tr("Volume"), "small"))
        s = QSlider(Qt.Horizontal)
        s.setRange(0, 100)
        s.setValue(self.vol.value())
        s.setFixedWidth(120)
        s.setAccessibleName(tr("Volume"))
        s.valueChanged.connect(self.vol.setValue)
        bh.addWidget(s)
        wa = QWidgetAction(m)
        wa.setDefaultWidget(box)
        m.addAction(wa)
        m.addSeparator()
        if getattr(self.win, "area_on", lambda _a: True)("copilot"):
            m.addAction(icons.icon("eye", t.text2, 16), tr("Open the co-pilot"), lambda: self.win.open_copilot(self.handle))
        m.addAction(icons.icon("compass", t.text2, 16), tr("Open this live in the in-app browser"), lambda: self.win.browse(self.handle, "live"))
        m.exec(self.more_btn.mapToGlobal(self.more_btn.rect().bottomLeft()))

    def resizeEvent(self, e) -> None:
        """Video and tabs side by side when there is room; the tabs go under the video in a narrow pane."""
        super().resizeEvent(e)
        self._fit_header()
        want = Qt.Horizontal if self.width() >= 640 else Qt.Vertical
        if self.split.orientation() != want:
            self.split.setOrientation(want)
            self.split.setSizes([440, 560] if want == Qt.Horizontal else [380, 420])
            if want == Qt.Horizontal:
                self.split.restore()  # where the user left the divider
            self.video.setMinimumSize(230, 300 if want == Qt.Horizontal else 200)

    def _stats_tab(self):
        from . import livetabs as lt
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 10, 0, 0)
        v.setSpacing(10)
        v.addWidget(label(tr("The live right now. The same numbers appear in Replay for any moment."), "small"))
        self.grid = lt.StatsGrid(replay=False)
        v.addWidget(self.grid)
        v.addStretch(1)
        return w

    # -- player ---------------------------------------------------------------------
    def _play(self, url: str):
        if not url:
            self.video.set_message(tr("No playable stream URL for this room."))
            return
        self.stream_url = url
        self.video.set_message(tr("Buffering…"))
        self.player.setSource(QUrl(url))
        self.player.play()

    def _status(self, st):
        if st in (QMediaPlayer.BufferedMedia, QMediaPlayer.LoadedMedia):
            self.video.set_message("")
            self._retry = 0
        elif st == QMediaPlayer.EndOfMedia:
            self.video.set_message(tr("Stream ended."))

    def _player_error(self, _err, msg):
        self._retry += 1
        if self._retry <= 4:
            self.video.set_message(tr("Stream hiccup - retrying ({retry}/4)…", retry=self._retry))
            QTimer.singleShot(3000 * self._retry, self, self._reload)
        else:
            self.video.set_message(tr("Can't play this stream: {msg}", msg=msg))

    def _reload(self):
        s = self.engine.sessions.get(self.handle)
        url = s.stream_url if s and s.stream_url else self.stream_url
        self.player.stop()
        self._play(url)

    def _mark(self):
        off = self.engine.mark_moment(self.handle)
        if off is None:
            self.win.toast(tr("Not connected to the live yet"), "warning")
        else:
            from ..logic import human_duration
            self.win.toast(tr("Moment marked at {duration}", duration=human_duration(off)), "success")

    def _toggle_mute(self):
        self.audio.setMuted(not self.audio.isMuted())
        self._update_mute_icon()

    def _update_mute_icon(self):
        set_icon(self.mute_btn, "volume-x" if self.audio.isMuted() else "volume")

    def _vol(self, v):
        self.audio.setVolume(v / 100)
        if v and self.audio.isMuted():
            self.audio.setMuted(False)
            self._update_mute_icon()

    def _tick(self):
        dur = human_duration(time.time() - self.started)
        self.grid.set({"time": dur})
        r = self.engine.recorders.get(self.handle)
        if r is not None:
            # live counter on the button and a blinking REC dot: the state can't be missed
            self._rec_blink = not self._rec_blink
            mb = r.size / 1024 ** 2
            # i18n: on the Record button while it records: press to stop; how long it has run and the size of the file
            self.rec_btn.setText(" " + tr("Stop  {duration} · {mb} MB", duration=human_duration(time.time() - r.started), mb=f"{mb:.0f}"))
            # i18n: REC = recording, as on a camera: a short badge, with how long it has run
            self.rec_pill.set(tr("REC {duration}", duration=human_duration(time.time() - r.started)), "live" if self._rec_blink else "danger")

    def _rec_clicked(self):
        recording = self.handle in self.engine.recorders
        self._rec_pending = True
        self.rec_btn.setEnabled(False)
        self.rec_btn.setText(" " + (tr("Stopping…") if recording else tr("Starting…")))
        self.engine.toggle_recording(self.handle)
        QTimer.singleShot(15000, self, self._rec_timeout)

    def _rec_timeout(self):
        if self._rec_pending:  # nothing came back: restore the real state
            self._rec_pending = False
            self._on_rec(self.handle, self.handle in self.engine.recorders)
            if self.handle not in self.engine.recorders:
                self.win.toast(tr("Recording did not start - see Logs"), "danger")

    # -- events ------------------------------------------------------------------------
    def _connected(self, p: dict):
        t = theme.current()
        self.live_pill.set(tr("LIVE"), "live")  # i18n: a badge: this account is live now
        acc = self.engine.db.account(handle=self.handle) or {}
        self.started = acc.get("live_since") or time.time()
        self.avatar.set(acc.get("avatar_path"), self.handle, True, acc.get("nickname") or self.handle)
        self.title.setText(f"@{self.handle}" + (f"  ·  {flatten(p.get('title'))}" if p.get("title") else ""))
        self.viewers_lbl.setText(tr("{viewers} watching", viewers=i18n.fmt_int(p.get("viewers", 0))))
        self._play(p.get("stream_url", ""))
        self._say(f"<div style='color:{t.muted}'>{html.escape(tr('Connected to room {room}', room=p.get('room_id')))}</div>")

    def _on_rec(self, handle: str, on: bool):
        if handle != self.handle:
            return
        self._rec_pending = False
        self.rec_btn.setEnabled(True)
        t = theme.current()
        self.rec_pill.set(tr("REC") if on else "", "live")  # i18n: REC = recording, as on a camera: a short badge
        self.rec_btn.setProperty("kind", "live" if on else "")
        self.rec_btn.setText(" " + (tr("Stop") if on else tr("Record")))
        self.rec_btn.setToolTip(tr("Recording - click to stop and save") if on else tr("Start recording with ffmpeg"))
        set_icon(self.rec_btn, "stop" if on else "record", "white" if on else t.live)
        self.rec_btn.style().unpolish(self.rec_btn)
        self.rec_btn.style().polish(self.rec_btn)

    def _say(self, html_line: str) -> None:
        """Queue a chat line. Lines are drawn together a few times a second, so a busy room
        (hundreds of messages a minute) never holds up the window."""
        if i18n.is_rtl() and html_line.startswith("<div "):   # every line starts at the right, as the app does
            html_line = "<div dir='rtl' " + html_line[5:]
        self._pending.append(html_line)
        if len(self._pending) > 400:  # far more than anyone can read: keep the newest
            del self._pending[:-400]
        if not self._say_timer.isActive():
            self._say_timer.start(150)

    def _flush_chat(self) -> None:
        if not self._pending:
            return
        lines, self._pending = self._pending, []
        bar = self.chat.verticalScrollBar()
        at_end = bar.value() >= bar.maximum() - 4
        self.chat.setUpdatesEnabled(False)
        try:
            self.chat.append("".join(lines))
        finally:
            self.chat.setUpdatesEnabled(True)
        if at_end:
            bar.setValue(bar.maximum())

    def _watched_handles(self) -> set[str]:
        now = time.time()
        if now - self._watched_at > 30:
            self._watched = {a["handle"] for a in self.engine.db.accounts()}
            self._watched_at = now
        return self._watched

    def _who(self, u: dict | None, color: str = "") -> str:
        """The person's name as a link: click or right-click it in the chat for their menu. `color` is the
        colour of the line the name stands in: a link in Qt's rich text does not take the colour around it
        (and "inherit" is drawn as black, unreadable on the dark theme), so it is written on the link."""
        if not u:
            return html.escape(tr("someone"))
        name = html.escape(flatten(u.get("nickname") or u.get("handle") or tr("someone")))
        key = str(u.get("id") or u.get("handle") or "")
        if not key:
            return name
        self._chat_people[key] = u
        if len(self._chat_people) > 4000:
            self._chat_people.pop(next(iter(self._chat_people)))
        return f"<a href='u:{html.escape(key, quote=True)}' style='color:{color or theme.current().text}; text-decoration:none'>{name}</a>"

    def _refresh_people(self) -> None:
        """People and Top gifters come straight from the room's running tally, for the tab on show."""
        key = self._tab_keys[self.tabs.currentIndex()] if self.tabs.count() else ""
        if key not in ("people", "gifters") or not self.isVisible():
            return
        sess = self.engine.sessions.get(self.handle)
        if sess is None:
            return
        from . import livetabs as lt
        from .. import analytics
        rows = []
        for r in sess.stats.people_rows():
            u = r["user"]
            row = {"id": str(u.get("id") or ""), "handle": u.get("handle") or "", "nickname": u.get("nickname") or "",
                   **{k: r[k] for k in analytics.FIELDS}, "first": r["first"], "last": r["last"]}
            if key == "people" or row["diamonds"] > 0:
                rows.append(row)
        rows.sort(key=lambda r: (-r["diamonds"], -r["comments"], -r["likes"], -r["joins"]))
        if key == "people":
            for row in rows:
                row["role"] = analytics.role_of(row)
            self.people.set_rows(rows, tr("Since this app connected."))
        else:
            self.gifters.set_rows(lt.gifter_rows(rows))
            self.top_lbl.setText(tr("{people} people have gifted {diamonds} diamonds since "
                                    "this app connected.", people=i18n.fmt_int(len(rows)),
                                    diamonds=i18n.fmt_int(sum(r["diamonds"] for r in rows))))
            self.tab_fit.set_label(self._tab_keys.index("gifters"), tr("Top gifters ({count})", count=len(rows)) if rows else tr("Top gifters"))

    def open_supporter(self, user: dict) -> None:
        self.win.go("live")
        self.win.page("live").open_supporter(user)

    def open_gifter(self, user: dict) -> None:
        from .gifter import open_gifter
        open_gifter(self.win, self.engine.db.account(handle=self.handle), user)

    def _chat_person(self, href: str) -> dict | None:
        return self._chat_people.get(href[2:]) if href.startswith("u:") else None

    def drill_scope(self) -> dict | None:
        """The live being watched, as saved so far, for Details on any list here."""
        from .. import hostdata
        from .drill import one_live
        acc = self.engine.db.account(handle=self.handle)
        if not acc:
            return None
        b = next((x for x in hostdata.grouped(self.engine.db, acc["id"]) if x["open"]), None)
        if b is None:
            return None
        return {"lives": 1, "jump": None,
                "load": lambda: one_live(b, hostdata.load_broadcast(b)[1], None)["load"]()}

    def _show_gap(self, st: dict | None) -> None:
        """Under the battle bar: how far ahead or behind, how fast each side is scoring, and what it
        takes to draw level. The closing seconds (a setting) are highlighted."""
        from .. import hostintel as hi
        s = self.engine.settings
        if not st or st.get("status") != "running" or not s.get("battle.gap_tracker") or len(st.get("sides") or []) < 2:
            self.gap_lbl.hide()
            return
        if st.get("id") != self._gap_id:
            self._gap_id, self._gap_series = st.get("id"), []
        mine = max((x["score"] for x in st["sides"] if x.get("mine")), default=0)
        theirs = max((x["score"] for x in st["sides"] if not x.get("mine")), default=0)
        now = time.time()
        self._gap_series.append((now, int(mine), int(theirs)))
        del self._gap_series[:-600]
        g = hi.battle_gap(self._gap_series, now, st.get("ends") or 0, float(s.get("battle.final_window")), float(s.get("battle.rate_window")))
        t = theme.current()
        text = hi.gap_text(g)
        if g["final"]:
            # i18n: under the battle score in its closing seconds; {text} is the line about the gap between the sides
            text = ntr("LAST {n} SECOND  ·  {text}", "LAST {n} SECONDS  ·  {text}", int(g["left"]), text=text)
            self.gap_lbl.setStyleSheet(f"background: {t.live}; color: white; border-radius: 6px; padding: 3px 8px; font-weight: 600;")
        else:
            col = t.success if g["leading"] else (t.warning if g["leading"] is False else t.text2)
            self.gap_lbl.setStyleSheet(f"color: {col}; padding: 1px 8px;")
        self.gap_lbl.setText(text)
        self.gap_lbl.show()

    def _chat_menu(self, pos) -> None:
        u = self._chat_person(self.chat.anchorAt(pos))
        if u is not None:
            person_menu(self.win, self.chat, u, self.chat.viewport().mapToGlobal(pos))
        else:
            self.chat.createStandardContextMenu().exec(self.chat.viewport().mapToGlobal(pos))

    def _chat_click(self, url) -> None:
        u = self._chat_person(url.toString())
        if u is not None:
            from PySide6.QtGui import QCursor
            person_menu(self.win, self.chat, u, QCursor.pos())

    def _on_event(self, handle: str, kind: str, p):
        if handle != self.handle:
            return
        t = theme.current()
        if kind == "connected":
            self._connected(p)
        elif kind == "comment":
            u = p.get("user") or {}
            spot = u.get("handle", "").lower() in self._watched_handles()
            name_col = t.warning if spot else t.accent2
            body = html.escape(p.get("text", ""))
            for em in p.get("emotes") or []:
                f = self.engine.emote_file(em["id"])
                if f.exists():
                    body += f" <img src='{QUrl.fromLocalFile(str(f)).toString()}' height='26'>"
                else:
                    self.engine.fetch_emote(em["id"], em["url"])
                    body += f" <span style='color:{t.muted}'>{html.escape(tr('[sticker]'))}</span>"
            if not body:
                body = f"<span style='color:{t.muted}'>{html.escape(tr('[sticker]'))}</span>"
            self._say(f"<div style='margin:2px 0'><b style='color:{name_col}' title='@{html.escape(u.get('handle',''))}'>"
                             f"{i18n.own(self._who(u, name_col))}</b>&nbsp; {i18n.own(body)}</div>")
        elif kind == "gift":
            u = p.get("user") or {}
            it = QListWidgetItem(icons.icon("gift", t.warning, 16),
                                 tr("{name}  sent  {gift} ×{count}   ·  {diamonds} 💎", gift=p["gift"], count=p["count"],
                                    name=flatten(u.get("nickname") or u.get("handle") or tr("someone")), diamonds=p["diamonds"]))
            self.gifts.insertItem(0, tag(it, u))
            if self.gifts.count() > 5000:  # the saved log keeps every gift; this is only the on-screen feed
                self.gifts.takeItem(5000)
            said = tr("<b>{name}</b> sent {gift} ×{count}", name=self._who(u, t.warning), gift=html.escape(p["gift"]), count=p["count"])
            self._say(f"<div style='margin:2px 0;color:{t.warning}'>{said}</div>")
        elif kind == "social":
            self._say(f"<div style='margin:2px 0;color:{t.muted}'>{self._who(p.get('user'), t.muted)} "
                             f"{html.escape(tr(p.get('action', '')))}</div>")   # the action is a text marked in live.py
        elif kind == "join":
            said = tr("{name} joined", name=self._who(p.get("user"), t.muted))
            self._say(f"<div style='margin:1px 0;color:{t.muted};font-size:11px'>{said}</div>")
        elif kind == "stats":
            self._stats(p)
        elif kind == "battle":
            self.scoreboard.set_state(p)
            self._show_gap(p)
            if p.get("status") == "running":
                self.matchboard.hide()  # a battle has its own score bar; two boards would only confuse
        elif kind == "scores":
            in_battle = self.scoreboard.isVisible() and (self.scoreboard.st or {}).get("status") == "running"
            if not in_battle:
                self.matchboard.set_state(p)
        elif kind == "guest_join":
            gi = p["guest"]
            if not gi.get("initial"):
                nm = gi.get("nickname") or tr("Guest #{id}", id=str(gi.get("id", ""))[-6:])
                said = tr("<b>{name}</b> joined on screen", name=html.escape(nm))
                self._say(f"<div style='margin:2px 0;color:{t.info}'>{said}</div>")
        elif kind == "guest_named":
            gi = p["guest"]
            said = tr("Guest #{id} is <b>{name}</b> (@{handle})", id=str(gi.get("id", ""))[-6:],
                      name=html.escape(gi.get("nickname") or ""), handle=html.escape(gi.get("handle") or ""))
            self._say(f"<div style='margin:2px 0;color:{t.info}'>{said}</div>")
        elif kind == "spotted":
            u = p["user"]
            # i18n: in the chat of a live: an account you watch is in this room; {kind} is what it did (comment, gift, join…)
            said = tr("★ Spotted @{handle} ({kind})", handle=html.escape(u.get("handle", "")),
                      kind=html.escape(tr(SPOT_KINDS.get(p["kind"], p["kind"]))))
            self._say(f"<div style='margin:2px 0;color:{t.warning}'>{said}</div>")
        elif kind == "status":
            None if self.stream_url else self.video.set_message(p.get("text", ""))
            self.live_pill.set(p.get("text", "").upper()[:18], "warning")
        elif kind in ("ended", "closed"):
            if kind == "ended" or p.get("ended"):
                self.live_pill.set(tr("ENDED"), "neutral")
                self.video.set_message(tr("The live has ended."))
                self.player.stop()
            else:
                self.live_pill.set(tr("DISCONNECTED"), "neutral")
        elif kind == "error":
            self._say(f"<div style='color:{t.danger}'>{html.escape(p.get('message', ''))[:300]}</div>")

    def _stats(self, s: dict):
        from . import livetabs as lt
        self.grid.set({k: (human_count(s[k]) if isinstance(s.get(k), int) else str(s.get(k, "–")))
                       for k in ("viewers", "peak", "total_viewers", "comments", "gifts", "diamonds", "follows", "likes")
                       if k in s})
        if "gifters_n" in s:
            self.grid.set({"gifters": i18n.fmt_int(s["gifters_n"])})
        self.viewers_lbl.setText(tr("{viewers} watching", viewers=i18n.fmt_int(s.get("viewers", 0))))
        tv = s.get("top_viewers") or []
        sig = tuple((u.get("id"), u.get("score")) for u in tv)
        if sig != getattr(self, "_rank_sig", None):  # only when the ranking moved: no needless redraws
            self._rank_sig = sig
            self.viewers.set_rows(lt.rank_rows(tv))
            self.tab_fit.set_label(self._tab_keys.index("ranking"), tr("Ranking ({count})", count=len(tv)) if tv else tr("Ranking"))
        gs = s.get("guests") or []
        self.guests.clear()
        for g in gs:
            if g.get("resolved"):
                name = flatten(g.get("nickname") or g.get("handle") or tr("Guest"))
                if g.get("handle"):
                    name += f"  (@{g['handle']})"
            else:
                name = tr("Guest #{id}  · name shows when they chat, like or rank", id=str(g.get('id', ''))[-6:])
            since = human_duration(time.time() - (g.get("joined") or time.time()))
            it = QListWidgetItem(icons.icon("user", theme.current().info, 16), tr("{name}   ·  on for {since}", name=name, since=since))
            it.setToolTip(tr("TikTok user ID {id} · right-click to view their profile", id=g.get('id', '')))
            self.guests.addItem(tag(it, g))
        self.guests_empty.setVisible(not gs)
        self.guests.setVisible(bool(gs))
        self.tab_fit.set_label(self._guests_tab, tr("Guests ({count})", count=len(gs)) if gs else tr("Guests"),
                               tr("Guests ({count})", count=len(gs)) if gs else tr("Guests"))  # by position, not a fixed number

    def shutdown(self):
        self._people_timer.stop()
        try:
            self.engine.live_event.disconnect(self._on_event)
            self.engine.recording_changed.disconnect(self._on_rec)
        except (RuntimeError, TypeError):
            pass
        self.player.stop()
        self.player.setSource(QUrl())
