"""Live co-pilot: a small always-on-top window for the host's own live.

Shows first-time chatters, returning supporters, unanswered questions and a goal bar.
It stays readable over a full-screen app (own dark panel, adjustable opacity), can be dragged
anywhere and remembers where you left it. Updates are batched (4 per second) so a busy chat
never makes it lag."""
from __future__ import annotations

import json
import time

from PySide6.QtCore import QPoint, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QVBoxLayout, QWidget

from .. import hostdata, plat
from ..hostkit import CoPilot
from ..logic import human_count, human_duration
from . import icons
from .widgets import button

BG, PANEL, TEXT, MUTED = "#0E1015", "#171B26", "#F2F4F8", "#9AA3B8"
ACCENT, LIVE, GOLD, GREEN = "#8B7DFF", "#FF3D68", "#F5B544", "#2BD48A"


def to_record(kind: str, p: dict) -> dict | None:
    """Engine live-event payload -> chat-log style record for CoPilot.feed."""
    ts = p.get("ts") or time.time()
    if kind == "comment":
        return {"t": "comment", "user": p.get("user"), "text": p.get("text", ""), "ts": ts}
    if kind == "gift":
        return {"t": "gift", "user": p.get("user"), "gift": p.get("gift"), "count": p.get("count", 1),
                "diamonds": p.get("diamonds", 0), "ts": ts}
    if kind == "social" and "follow" in (p.get("action") or ""):
        return {"t": "follow", "user": p.get("user"), "ts": ts}
    if kind == "join":
        return {"t": "join", "user": p.get("user"), "ts": ts}
    if kind == "stats":
        return {"t": "stats", "viewers": p.get("viewers") or 0, "ts": ts}
    return None


PANELS = [("alerts", "ALERTS", "Viewers or chat falling, a top supporter arriving, a warn word, the goal"),
          ("questions", "UNANSWERED QUESTIONS", "Click a question once you have answered it"),
          ("returning", "SUPPORTERS BACK", "People who gifted in your earlier lives"),
          ("first", "NEW IN CHAT", "Chatting in your live for the first time")]


def build_pilot(win, handle: str) -> CoPilot:
    """A co-pilot set up from the settings: every helper is a switch with its own thresholds."""
    from .. import hostintel as hi
    s, eng = win.settings, win.engine
    acc = win.db.account(handle=handle)
    a = dict(acc) if acc else {}
    known, vip = {}, {}
    if acc:
        try:
            # earlier lives only: someone who gifted in the live now running is not "back"
            bl = hostdata.earlier_broadcasts(win.db, acc["id"], 60)
            known = hostdata.known_supporters(bl)
            if s.get("copilot.entry_alert"):
                from .. import analytics
                from .. import gifters
                from ..logic import items
                want = {x.lower() for x in items(s.get("copilot.entry_segments"))}  # by the name shown in Analytics, or its key
                vip = {str(r["id"] or r["handle"]): gifters.SEGMENT_NAME.get(r["segment"], r["segment"])
                       for r in analytics.gifter_board(bl)["rows"]
                       if str(r.get("segment") or "").lower() in want or gifters.SEGMENT_NAME.get(r["segment"], "").lower() in want}
        except Exception:  # noqa: BLE001 - history is a bonus; the overlay must still open
            known, vip = {}, {}
    measures = {"both": ("viewers", "chat"), "viewers": ("viewers",), "chat": ("chat",)}[str(s.get("copilot.drop_measures"))]
    drop = hi.DropWatch(float(s.get("copilot.drop_share")), float(s.get("copilot.drop_window")), float(s.get("copilot.drop_cooldown")),
                        measures) if s.get("copilot.drop_alerts") else None
    spam = hi.RepeatFilter(int(s.get("copilot.spam_repeats")), float(s.get("copilot.spam_window"))) if s.get("copilot.spam_filter") else None
    auto = (float(eng.acc_get(a, "goals.raise_step")), int(eng.acc_get(a, "goals.raise_cap"))) if eng.acc_get(a, "goals.auto_raise") else None
    return CoPilot(known=known, goal_kind=str(s.get("copilot.goal_kind")), goal_target=int(s.get("copilot.goal_target")),
                   question_window_s=int(s.get("copilot.question_window")), host_handle=handle, vip=vip, drop=drop, spam=spam,
                   warn_words=__import__("tthostkit.logic", fromlist=["items"]).items(s.get("copilot.warn_words")), auto_goal=auto)


class GoalBar(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(26)
        self.pct, self.text = 0.0, ""

    def set(self, value: int, target: int, kind: str):
        self.pct = min(1.0, value / target) if target else 0.0
        self.text = f"{human_count(value)} / {human_count(target)} {kind}" + ("  ✓" if target and value >= target else "")
        self.setVisible(bool(target))
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0, 3, 0, -3)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(PANEL))
        p.drawRoundedRect(r, 9, 9)
        if self.pct > 0:
            fill = QRectF(r.left(), r.top(), max(18.0, r.width() * self.pct), r.height())
            p.setBrush(QColor(GREEN if self.pct >= 1 else ACCENT))
            p.drawRoundedRect(fill, 9, 9)
        p.setPen(QColor(TEXT))
        f = QFont(self.font())
        f.setBold(True)
        p.setFont(f)
        p.drawText(self.rect(), Qt.AlignCenter, self.text)


class CoPilotWindow(QWidget):
    def __init__(self, win, handle: str):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.win, self.engine, self.db, self.settings = win, win.engine, win.db, win.settings
        self.handle = handle
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setWindowTitle("TT HostKit co-pilot")
        self.moderator = bool(self.settings.get("copilot.moderator"))  # no money figures on screen
        from ..logic import items
        shown = [x.lower() for x in items(self.settings.get("copilot.panels"))] or [k for k, _t, _x in PANELS] + ["goal"]
        self._sounded: set = set()
        self.setMinimumSize(300, 360)
        self.resize(340, 560)
        self._drag: QPoint | None = None
        self._dirty = True
        self.started = time.time()
        fs = int(self.settings.get("copilot.font_size"))
        self.setStyleSheet(
            f"QWidget {{ background: {BG}; color: {TEXT}; font-size: {fs}px; }}"
            f"QLabel[role='h'] {{ color: {MUTED}; font-size: {max(10, fs - 2)}px; font-weight: 700; letter-spacing: 0.6px; }}"
            f"QListWidget {{ background: {PANEL}; border: none; border-radius: 10px; padding: 4px; }}"
            f"QListWidget::item {{ padding: 2px 6px; border-radius: 6px; }}"
            f"QListWidget::item:hover {{ background: #232838; }}"
            f"QPushButton {{ background: transparent; border: none; padding: 4px; }}"
            f"QPushButton:hover {{ background: #232838; border-radius: 6px; }}")
        self.pilot = build_pilot(win, handle)

        v = QVBoxLayout(self)
        v.setContentsMargins(12, 10, 12, 12)
        v.setSpacing(8)
        top = QHBoxLayout()
        self.title = QLabel(f"●  @{handle}")
        self.title.setStyleSheet(f"color: {LIVE}; font-weight: 700;")
        top.addWidget(self.title, 1)
        self.counts = QLabel("")
        self.counts.setStyleSheet(f"color: {MUTED};")
        top.addWidget(self.counts)
        x = button("", "x", "ghost", "Close the co-pilot", icon_color=MUTED)
        x.clicked.connect(self.close)
        top.addWidget(x)
        v.addLayout(top)
        self.goal = GoalBar()
        v.addWidget(self.goal)
        # a moderator does not see money, so a diamond goal is hidden for them; a follower goal stays
        self._goal_on = "goal" in shown and not (self.moderator and self.pilot.goal_kind == "diamonds")
        self.goal.setVisible(self._goal_on)
        self.lists: dict[str, QListWidget] = {}
        for key, title, tip in PANELS:
            if key not in shown:
                continue
            h = QLabel(title)
            h.setProperty("role", "h")
            v.addWidget(h)
            lw = QListWidget()
            lw.setToolTip(tip)
            lw.setWordWrap(True)
            lw.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            lw.setFocusPolicy(Qt.NoFocus)
            v.addWidget(lw, 3 if key == "questions" else 2)
            self.lists[key] = lw
        if "questions" in self.lists:
            self.lists["questions"].itemClicked.connect(self._answered)
        self.setWindowOpacity(int(self.settings.get("copilot.opacity")) / 100)
        self._restore()
        self.engine.live_event.connect(self._on_event)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._render)
        self.timer.start(250)

    # -- feeding -------------------------------------------------------------------
    def _on_event(self, handle: str, kind: str, p):
        if handle != self.handle:
            return
        if kind in ("ended", "closed"):
            self.title.setText(f"○  @{self.handle} · ended")
            self.title.setStyleSheet(f"color: {MUTED}; font-weight: 700;")
            return
        rec = to_record(kind, p if isinstance(p, dict) else {})
        if rec:
            self.feed(rec)

    def feed(self, rec: dict):
        for a in self.pilot.feed(rec):
            if a["type"] == "vip_join":
                self._sound()
        self._last_ts = max(getattr(self, "_last_ts", 0.0), float(rec.get("ts") or 0))
        self._dirty = True

    def _sound(self) -> None:
        """The sound chosen for a top supporter arriving. Played on this PC only."""
        kind = str(self.settings.get("copilot.entry_sound"))
        if kind == "none":
            return
        try:
            if kind == "chime":
                plat.beep()
            else:
                from PySide6.QtWidgets import QApplication
                QApplication.beep()
        except Exception:  # noqa: BLE001 - a sound must never break the co-pilot
            pass

    def _now(self) -> float:
        """Wall clock during a live; the log's own clock when replaying a saved chat."""
        last = getattr(self, "_last_ts", 0.0)
        return time.time() if not last or time.time() - last < 900 else last

    def _answered(self, it: QListWidgetItem):
        qid = it.data(Qt.UserRole)
        if qid is not None:
            self.pilot.mark_answered(qid)
            self._dirty = True

    # -- drawing ---------------------------------------------------------------------
    @staticmethod
    def _who(u: dict | None) -> str:
        u = u or {}
        return u.get("nickname") or u.get("handle") or "someone"

    def _fill(self, key: str, rows: list[tuple[str, object]], colour: str):
        lw = self.lists.get(key)
        if lw is None:  # this panel is switched off
            return
        if [lw.item(i).text() for i in range(lw.count())] == [t for t, _d in rows]:
            return
        lw.setUpdatesEnabled(False)
        lw.clear()
        line = lw.fontMetrics().lineSpacing()
        per_line = max(20, (lw.viewport().width() - 16) // max(1, lw.fontMetrics().averageCharWidth()))
        for text, data in rows:
            it = QListWidgetItem(text)
            it.setData(Qt.UserRole, data)
            it.setForeground(QColor(colour))
            lines = min(3, 1 + len(text) // per_line)  # compact rows; long questions wrap to at most 3 lines
            it.setSizeHint(QSize(10, line * lines + 8))
            lw.addItem(it)
        lw.setUpdatesEnabled(True)

    def _render(self):
        if not self.isVisible():
            return
        self._ticks = getattr(self, "_ticks", 0) + 1
        if not self._dirty and self._ticks % 20:  # still refresh every 5 s so old questions age out
            return
        self._dirty = False
        st = self.pilot.state(self._now())
        c = st.get("counts", {})
        self.counts.setText(f"{human_duration(time.time() - self.started)} · {c.get('comments', 0)} 💬"
                            + ("" if self.moderator else f" · {human_count(c.get('diamonds', 0))} 💎")
                            + (f" · {st.get('spam_hidden')} hidden" if st.get("spam_hidden") else ""))
        self.counts.setToolTip(f"{st.get('spam_hidden')} repeated messages were kept out of the lists" if st.get("spam_hidden") else "")
        marks = {"drop": "▼", "vip_join": "★", "warn_word": "⚠", "goal_reached": "✓", "goal_raised": "▲"}
        self._fill("alerts", [(f"{marks.get(a['type'], '•')}  {time.strftime('%H:%M', time.localtime(a['ts']))}  "
                               f"{a.get('plain') if self.moderator and a.get('plain') else a['text']}", None)
                              for a in st.get("alerts", []) if not (self.moderator and a["type"] in ("goal_reached", "goal_raised")
                                                                    and self.pilot.goal_kind == "diamonds")][:40], LIVE)
        g = st.get("goal", {})
        self.goal.set(int(g.get("value") or 0), int(g.get("target") or 0), str(g.get("kind") or ""))
        if not self._goal_on:
            self.goal.hide()  # switched off, or a diamond goal in moderator view
        self._fill("questions", [(f"{self._who(q.get('user'))}:  {q.get('text', '')}", q.get("id"))
                                 for q in st.get("questions", [])][-30:], TEXT)
        # both lists arrive newest first
        self._fill("returning", [(f"{self._who(r.get('user'))}  ·  "
                                  + ("" if self.moderator else f"{human_count(int(r.get('diamonds_before') or 0))} 💎 in ")
                                  + f"{int(r.get('lives_before') or 0)} earlier live(s)", None)
                                 for r in st.get("returning_gifters", [])][:100], GOLD)
        self._fill("first", [(self._who(r.get("user")) + (f"  ·  {r.get('text')}" if r.get("text") else ""), None)
                             for r in st.get("first_timers", [])][:100], GREEN)

    # -- window behaviour ----------------------------------------------------------------
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag is not None and e.buttons() & Qt.LeftButton:
            self.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, _e):
        self._drag = None
        self._save()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        t = getattr(self, "_geo_timer", None)
        if t is None:  # one write when the dragging stops, not one for every step of it
            t = self._geo_timer = QTimer(self)
            t.setSingleShot(True)
            t.timeout.connect(self._save)
        t.start(400)

    def _save(self):
        g = self.geometry()
        self.db.x("INSERT OR REPLACE INTO meta VALUES('copilot_geo', ?)", (json.dumps([g.x(), g.y(), g.width(), g.height()]),))

    def _restore(self):
        from PySide6.QtGui import QGuiApplication
        r = self.db.one("SELECT value FROM meta WHERE key='copilot_geo'")
        try:
            x, y, w, h = json.loads(r["value"]) if r else (None, None, 340, 560)
        except (ValueError, TypeError):
            x, y, w, h = None, None, 340, 560
        self.resize(max(300, w), max(360, h))
        scr = QGuiApplication.primaryScreen().availableGeometry()
        if x is None or not any(s.availableGeometry().contains(QPoint(x + 40, y + 20)) for s in QGuiApplication.screens()):
            x, y = scr.right() - self.width() - 24, scr.top() + 80  # default: top right of the main screen
        self.move(x, y)

    def closeEvent(self, e):
        try:
            self.engine.live_event.disconnect(self._on_event)
        except (RuntimeError, TypeError):
            pass
        self.timer.stop()
        if getattr(self, "_geo_timer", None) is not None:
            self._geo_timer.stop()
        self._save()
        super().closeEvent(e)
