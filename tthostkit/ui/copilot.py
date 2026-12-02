"""Live co-pilot: a small always-on-top window for the host's own live.

Shows first-time chatters, returning supporters, unanswered questions and a goal bar, and holds the
live tools: the giveaway picker, chat polls, voice alerts and the go-live checklist.
It stays readable over a full-screen app (own dark panel in both themes, adjustable opacity), can be
dragged anywhere and remembers where you left it. Updates are batched (4 per second) so a busy chat
never makes it lag. Every panel can be switched on or off from its menu, and an empty panel says what
will appear in it."""
from __future__ import annotations

import json
import time

from PySide6.QtCore import QPoint, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import (QButtonGroup, QHBoxLayout, QListWidget, QListWidgetItem, QMenu, QPushButton,
                               QSizePolicy, QStackedWidget, QVBoxLayout, QWidget)

from .. import erase, hostdata, i18n, plat, voice
from ..hostkit import CoPilot
from ..logic import human_count, human_duration
from . import icons, rtl, theme
from .widgets import ElideLabel, button
from ..i18n import tr, ntr, N_

# The co-pilot is always dark, whatever the app's theme: it sits over a video or a full-screen app.
_D = theme.DARK
BG, PANEL, TEXT, MUTED, HOVER, LINE = _D.bg, _D.surface, _D.text, _D.muted, _D.hover, _D.border_strong
ACCENT, LIVE, GOLD, GREEN, ON_ACCENT = _D.chart, _D.live, _D.warning, _D.success, _D.on_accent
MIN_W, MIN_H = 300, 420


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


# The texts of these three tables are marked for translation here and translated where they are drawn.
PANELS = [("alerts", N_("ALERTS"), N_("Viewers or chat falling, a top supporter arriving, a warn word, the goal")),
          ("questions", N_("UNANSWERED QUESTIONS"), N_("Click a question once you have answered it")),
          ("returning", N_("SUPPORTERS BACK"), N_("People who gifted in your earlier lives")),
          ("first", N_("NEW IN CHAT"), N_("Chatting in your live for the first time"))]

# What an empty panel says: (a few words, the full sentence shown when there is room for it)
EMPTY = {"alerts": (N_("Nothing to flag"), N_("A fall in viewers or chat, a top supporter arriving, a warn word or a reached goal shows here.")),
         "questions": (N_("No open questions"), N_("Comments that end in a question mark wait here until you answer them.")),
         "returning": (N_("No past supporters yet"), N_("People who sent gifts in your earlier lives show here when they chat or gift again.")),
         "first": (N_("Nobody new yet"), N_("People chatting in your lives for the first time show here."))}
MENU_NAMES = {"alerts": N_("Alerts"), "questions": N_("Unanswered questions"), "returning": N_("Supporters back"), "first": N_("New in chat"),
              "goal": N_("Goal bar")}


def panels_shown(settings) -> list[str]:
    """The panels switched on in Settings (Co-pilot panels); all of them when the setting is empty."""
    from ..logic import items
    every = [k for k, _t, _x in PANELS] + ["goal"]
    got = [x.lower() for x in items(settings.get("copilot.panels"))]
    return [k for k in every if k in got] if got else every


def sheet(fs: int) -> str:
    """The co-pilot's own look. It names every kind of control it holds, so the app's light theme
    never shows through."""
    small = max(10, fs - 2)
    return (
        f"QWidget {{ background: {BG}; color: {TEXT}; font-size: {fs}px; }}"
        f"QLabel {{ background: transparent; }}"
        f"QLabel[role='h'] {{ color: {MUTED}; font-size: {small}px; font-weight: 700; letter-spacing: 0.6px; }}"
        f"QLabel[role='dim'] {{ color: {MUTED}; font-size: {small}px; }}"
        f"QLabel[role='big'] {{ font-size: {fs + 7}px; font-weight: 700; color: {GOLD}; }}"
        f"QLabel[role='say'] {{ background: {PANEL}; border-radius: 8px; padding: 6px 8px; }}"
        f"QListWidget {{ background: {PANEL}; border: none; border-radius: 10px; padding: 4px; }}"
        f"QListWidget::item {{ padding: 2px 6px; border-radius: 6px; }}"
        f"QListWidget::item:hover {{ background: {HOVER}; }}"
        f"QPushButton {{ background: transparent; border: none; padding: 4px; color: {TEXT}; }}"
        f"QPushButton:hover {{ background: {HOVER}; border-radius: 6px; }}"
        f"QPushButton:focus {{ border: 1px solid {ACCENT}; border-radius: 6px; }}"
        f"QPushButton[tab='true'] {{ padding: 5px 10px; border-radius: 8px; color: {MUTED}; font-weight: 600; }}"
        f"QPushButton[tab='true']:checked {{ background: {PANEL}; color: {TEXT}; }}"
        f"QPushButton[act='main'] {{ background: {ACCENT}; color: {ON_ACCENT}; border-radius: 8px; padding: 6px 12px; font-weight: 600; }}"
        f"QPushButton[act='main']:hover {{ background: {_D.accent}; }}"
        f"QPushButton[act='main']:disabled {{ background: {HOVER}; color: {MUTED}; }}"
        f"QPushButton[act='side'] {{ background: {PANEL}; border: 1px solid {LINE}; border-radius: 8px; padding: 5px 10px; }}"
        f"QPushButton[act='side']:hover {{ background: {HOVER}; }}"
        f"QPushButton[act='side']:disabled {{ color: {MUTED}; }}"
        f"QLineEdit, QSpinBox, QComboBox, QPlainTextEdit {{ background: {PANEL}; color: {TEXT}; border: 1px solid {LINE}; "
        f"border-radius: 7px; padding: 4px 7px; selection-background-color: {ACCENT}; selection-color: {ON_ACCENT}; }}"
        f"QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QPlainTextEdit:focus {{ border: 1px solid {ACCENT}; }}"
        f"QLineEdit:disabled, QSpinBox:disabled, QComboBox:disabled, QCheckBox:disabled {{ color: {MUTED}; }}"
        f"QSpinBox::up-button, QSpinBox::down-button {{ width: 0px; border: none; }}"
        f"QComboBox::drop-down {{ border: none; width: 18px; }}"
        f"QComboBox QAbstractItemView {{ background: {PANEL}; color: {TEXT}; border: 1px solid {LINE}; "
        f"selection-background-color: {HOVER}; selection-color: {TEXT}; outline: none; }}"
        f"QCheckBox {{ spacing: 7px; background: transparent; }}"
        f"QCheckBox::indicator {{ width: 15px; height: 15px; border-radius: 4px; border: 1px solid {LINE}; background: {PANEL}; }}"
        f"QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; }}"
        + (f'QCheckBox::indicator:checked {{ image: url("{theme.tick_url(ON_ACCENT)}"); }}' if theme.tick_url(ON_ACCENT) else "") +
        f"QScrollArea {{ border: none; background: {BG}; }}"
        f"QScrollBar:vertical {{ background: transparent; width: 8px; margin: 0; }}"
        f"QScrollBar::handle:vertical {{ background: {LINE}; border-radius: 4px; min-height: 24px; }}"
        f"QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}"
        f"QMenu {{ background: {PANEL}; color: {TEXT}; border: 1px solid {LINE}; border-radius: 8px; padding: 5px; }}"
        f"QMenu::item {{ padding: 4px 18px 4px 8px; border-radius: 5px; background: transparent; }}"
        f"QMenu::item:selected {{ background: {HOVER}; }}"
        f"QMenu::separator {{ height: 1px; background: {LINE}; margin: 4px 6px; }}"
        f"QToolTip {{ background: {PANEL}; color: {TEXT}; border: 1px solid {LINE}; padding: 4px 6px; }}")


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
                       if str(r.get("segment") or "").lower() in want or gifters.SEGMENT_NAME.get(r["segment"], "").lower() in want
                       or tr(gifters.SEGMENT_NAME.get(r["segment"], "")).lower() in want}   # also the name as the chosen language shows it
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
        self.setAccessibleName(tr("Goal"))

    def set(self, value: int, target: int, kind: str):
        self.pct = min(1.0, value / target) if target else 0.0
        v, t = human_count(value), human_count(target)
        if kind == "diamonds":      # the kind is a stored key: each has its own whole sentence
            text = tr("{value} / {target} diamonds", value=v, target=t)   # i18n: the goal bar: 1.2K / 5K diamonds
            tip = tr("{value} of {target} diamonds", value=i18n.fmt_int(value), target=i18n.fmt_int(target))
        elif kind == "follows":
            text = tr("{value} / {target} follows", value=v, target=t)    # i18n: the goal bar: new followers in this live
            tip = tr("{value} of {target} follows", value=i18n.fmt_int(value), target=i18n.fmt_int(target))
        else:
            text = f"{v} / {t} {kind}"
            tip = f"{i18n.fmt_int(value)} / {i18n.fmt_int(target)} {kind}"
        self.text = text + ("  ✓" if target and value >= target else "")
        self.setToolTip(tip if target else "")
        f = QFont(self.font())
        f.setBold(True)
        from PySide6.QtGui import QFontMetrics
        need = QFontMetrics(f).tightBoundingRect(self.text).height() + 10   # taller scripts (Gujarati, Thai) need a taller bar
        if max(26, need) != self.height():
            self.setFixedHeight(max(26, need))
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
            if rtl.is_rtl(self):            # the bar fills from the start: from the right in Arabic
                fill.moveRight(r.right())
            p.setBrush(QColor(GREEN if self.pct >= 1 else ACCENT))
            p.drawRoundedRect(fill, 9, 9)
        p.setPen(QColor(TEXT))
        f = QFont(self.font())
        f.setBold(True)
        p.setFont(f)
        p.drawText(self.rect(), Qt.AlignCenter, p.fontMetrics().elidedText(self.text, Qt.ElideRight, max(10, self.width() - 16)))


class Hint(QWidget):
    """What an empty panel says. The full sentence when there is room for it (wrapped, centred); the
    short form on one line, shortened with … when even that is too wide. Never clipped."""

    def __init__(self, short: str, full: str):
        super().__init__()
        self.short, self.full = short, full
        self.setToolTip(full)
        self.setAccessibleName(short)
        self.setAccessibleDescription(full)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(PANEL))
        p.drawRoundedRect(QRectF(self.rect()), 10, 10)
        r = self.rect().adjusted(10, 4, -10, -4)
        fm = p.fontMetrics()
        if r.width() < 20 or r.height() < fm.height():
            return
        bold = QFont(p.font())
        bold.setBold(True)
        flags = int(Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap)
        need = fm.boundingRect(r, flags, self.full).height()
        line = fm.lineSpacing()
        if need + line + 2 <= r.height():      # the short line in bold, the sentence under it
            top = r.top() + (r.height() - need - line - 2) // 2
            p.setFont(bold)
            p.setPen(QColor(TEXT))
            p.drawText(r.left(), top, r.width(), line, int(Qt.AlignHCenter | Qt.AlignVCenter),
                       p.fontMetrics().elidedText(self.short, Qt.ElideRight, r.width()))
            p.setFont(self.font())
            p.setPen(QColor(MUTED))
            p.drawText(r.left(), top + line + 2, r.width(), need, flags, self.full)
        else:
            p.setPen(QColor(MUTED))
            p.drawText(r, int(Qt.AlignCenter), fm.elidedText(self.short, Qt.ElideRight, r.width()))


class Panel(QWidget):
    """One titled list of the co-pilot, with its empty state."""

    def __init__(self, key: str, title: str, tip: str):
        super().__init__()
        self.key = key
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(3)
        self.head = ElideLabel(title, mode=Qt.ElideRight)
        self.head.setProperty("role", "h")
        v.addWidget(self.head)
        self.stack = QStackedWidget()
        self.list = QListWidget()
        self.list.setToolTip(tip)
        self.list.setAccessibleName(tr(MENU_NAMES[key]))
        self.list.setWordWrap(True)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setFocusPolicy(Qt.TabFocus)
        self.list.setMinimumHeight(30)
        self.hint = Hint(*(tr(x) for x in EMPTY[key]))
        self.hint.setMinimumHeight(30)
        self.stack.addWidget(self.hint)
        self.stack.addWidget(self.list)
        v.addWidget(self.stack, 1)

    def show_rows(self, has_rows: bool) -> None:
        want = self.list if has_rows else self.hint
        if self.stack.currentWidget() is not want:
            self.stack.setCurrentWidget(want)


class CoPilotWindow(QWidget):
    def __init__(self, win, handle: str):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.win, self.engine, self.db, self.settings = win, win.engine, win.db, win.settings
        self.handle = handle
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setWindowTitle(tr("TT HostKit co-pilot"))
        self.moderator = bool(self.settings.get("copilot.moderator"))  # no money figures on screen
        self._sounded: set = set()
        self.setMinimumSize(MIN_W, MIN_H)
        self.resize(340, 580)
        self._drag: QPoint | None = None
        self._dirty = True
        self.started = time.time()
        fs = int(self.settings.get("copilot.font_size"))
        self.setStyleSheet(sheet(fs))
        self.pilot = build_pilot(win, handle)
        acc = self.db.account(handle=handle)
        self.account_id = acc["id"] if acc else None
        self.announcer = voice.Announcer(self.settings, lambda uid, h="": erase.kept_out(self.db, uid, h), handle)

        v = QVBoxLayout(self)
        v.setContentsMargins(12, 10, 12, 12)
        v.setSpacing(6)
        top = QHBoxLayout()
        top.setSpacing(2)
        self.title = ElideLabel(f"●  @{handle}", mode=Qt.ElideRight)
        self.title.setStyleSheet(f"color: {LIVE}; font-weight: 700;")
        top.addWidget(self.title, 1)
        self.voice_btn = button("", "volume", "ghost", "", icon_color=MUTED)
        self.voice_btn.setAccessibleName(tr("Voice alerts"))
        self.voice_btn.clicked.connect(self._voice_clicked)
        top.addWidget(self.voice_btn)
        self.menu_btn = button("", "sliders", "ghost", tr("Choose the panels to show, and open the checklist and the voice alerts"), icon_color=MUTED)
        self.menu_btn.setAccessibleName(tr("Co-pilot menu"))
        self.menu_btn.clicked.connect(self._menu)
        top.addWidget(self.menu_btn)
        x = button("", "x", "ghost", tr("Close the co-pilot"), icon_color=MUTED)
        x.setAccessibleName(tr("Close the co-pilot"))
        x.clicked.connect(self.close)
        top.addWidget(x)
        v.addLayout(top)
        self.counts = ElideLabel("", mode=Qt.ElideRight)
        self.counts.setProperty("role", "dim")
        v.addWidget(self.counts)

        tabs = QHBoxLayout()
        tabs.setSpacing(2)
        self.tab_group = QButtonGroup(self)
        self.tab_btns: dict[str, QPushButton] = {}
        for key, text, tip in (("chat", tr("Chat"), tr("Alerts, questions, supporters back and new chatters")),
                               ("giveaway", tr("Giveaway"), tr("Pick a winner fairly from the people in a live")),
                               ("poll", tr("Poll"), tr("Count votes typed in the chat"))):
            b = QPushButton(text)
            b.setProperty("tab", "true")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setToolTip(tip)
            b.setAccessibleName(tr("{text} tab", text=text))
            b.clicked.connect(lambda _=False, k=key: self.show_tab(k))
            self.tab_group.addButton(b)
            self.tab_btns[key] = b
            tabs.addWidget(b)
        tabs.addStretch(1)
        v.addLayout(tabs)
        # in a language with longer words the three tabs must still fit: the window is then a little wider
        self.setMinimumWidth(max(MIN_W, sum(b.sizeHint().width() for b in self.tab_btns.values()) + 3 * tabs.spacing() + 24))

        self.pages = QStackedWidget()
        v.addWidget(self.pages, 1)
        chat = QWidget()
        cv = QVBoxLayout(chat)
        cv.setContentsMargins(0, 0, 0, 0)
        cv.setSpacing(6)
        self.goal = GoalBar()
        cv.addWidget(self.goal)
        self.panels: dict[str, Panel] = {}
        self.lists: dict[str, QListWidget] = {}
        for key, title, tip in PANELS:
            pn = Panel(key, tr(title), tr(tip))
            cv.addWidget(pn, 3 if key == "questions" else 2)
            self.panels[key] = pn
        self.none = Hint(tr("All panels are hidden"), tr("Every panel is switched off. Choose the ones to show from the menu at the top."))
        cv.addWidget(self.none, 1)
        self.panels["questions"].list.itemClicked.connect(self._answered)
        self.panels["questions"].list.itemActivated.connect(self._answered)
        self.pages.addWidget(chat)
        self._tab_pages: dict[str, QWidget] = {"chat": chat}
        self._apply_panels()
        self.show_tab("chat")

        self.setWindowOpacity(int(self.settings.get("copilot.opacity")) / 100)
        self._restore()
        self._voice_look()
        self.engine.live_event.connect(self._on_event)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._render)
        self.timer.start(250)
        if self.settings.get("voice.enabled") and voice.Rules.from_settings(self.settings).any_speech():
            QTimer.singleShot(1200, self._warm_voice)   # the first line is then spoken without a pause

    # -- tabs and panels -------------------------------------------------------------
    def show_tab(self, key: str) -> None:
        """Chat, Giveaway or Poll. The two tools are built the first time they are opened."""
        if key not in self._tab_pages:
            from . import livetools
            page = livetools.GiveawayPanel(self) if key == "giveaway" else livetools.PollPanel(self)
            self._tab_pages[key] = page
            self.pages.addWidget(page)
        self.tab_btns[key].setChecked(True)
        self.pages.setCurrentWidget(self._tab_pages[key])
        self._dirty = True

    def _apply_panels(self) -> None:
        """Show the panels chosen in the settings; the lists of hidden panels are not filled."""
        shown = panels_shown(self.settings)
        # a moderator does not see money, so a diamond goal is hidden for them; a follower goal stays
        self._goal_on = "goal" in shown and not (self.moderator and self.pilot.goal_kind == "diamonds")
        self.goal.setVisible(self._goal_on and bool(self.pilot.goal_target))
        self.lists = {}
        for key, pn in self.panels.items():
            pn.setVisible(key in shown)
            if key in shown:
                self.lists[key] = pn.list
        self.none.setVisible(not self.lists)
        self._dirty = True

    def _toggle_panel(self, key: str, on: bool) -> None:
        shown = [k for k in panels_shown(self.settings) if k != key] + ([key] if on else [])
        order = [k for k, _t, _x in PANELS] + ["goal"]
        # an empty setting means "all", so "none" is written as a word that names no panel
        self.settings.set("copilot.panels", ", ".join(k for k in order if k in shown) or "none")
        self._apply_panels()

    def _menu(self) -> None:
        m = QMenu(self)
        shown = panels_shown(self.settings)
        for key in [k for k, _t, _x in PANELS] + ["goal"]:
            a = m.addAction(tr(MENU_NAMES[key]))
            a.setCheckable(True)
            a.setChecked(key in shown)
            a.toggled.connect(lambda on, k=key: self._toggle_panel(k, on))
        m.addSeparator()
        from . import livetools
        m.addAction(tr("Before you go live…"), lambda: livetools.open_checklist(self.win, self.account_id, on_top=True))
        m.addAction(tr("Voice alerts…"), lambda: livetools.open_voice(self.win, on_top=True, changed=self._voice_look))
        m.exec(self.menu_btn.mapToGlobal(QPoint(0, self.menu_btn.height() + 2)))

    # -- voice -------------------------------------------------------------------------
    def _warm_voice(self) -> None:
        try:
            ok, why = voice.speaker(self.settings).available()
            if not ok:
                self.voice_btn.setToolTip(why)
        except Exception:  # noqa: BLE001 - the co-pilot works without a voice
            pass

    def _voice_look(self) -> None:
        on = bool(self.settings.get("voice.enabled"))
        muted = bool(self.settings.get("voice.muted"))
        self.voice_btn.setIcon(icons.icon("volume" if on and not muted else "volume-x", GREEN if on and not muted else MUTED, 16))
        if not on:
            tip = tr("Voice alerts are off. Click to choose what is spoken during a live.")
        elif muted:
            tip = tr("Voice alerts are muted. Click to hear them again.")
        else:
            tip = tr("Voice alerts are on: gifts, supporters and more are spoken on this computer. Click to mute.")
        self.voice_btn.setToolTip(tip)

    def _voice_clicked(self) -> None:
        if not self.settings.get("voice.enabled"):
            from . import livetools
            livetools.open_voice(self.win, on_top=True, changed=self._voice_look)
            return
        muted = not self.settings.get("voice.muted")
        self.settings.set("voice.muted", muted)
        if muted:
            try:
                voice.speaker(self.settings).hush()
            except Exception:  # noqa: BLE001
                pass
        self._voice_look()

    # -- feeding -------------------------------------------------------------------
    def _on_event(self, handle: str, kind: str, p):
        if handle != self.handle:
            return
        if kind in ("ended", "closed"):
            self.title.setText(tr("○  @{handle} · ended", handle=self.handle))
            self.title.setStyleSheet(f"color: {MUTED}; font-weight: 700;")
            return
        rec = to_record(kind, p if isinstance(p, dict) else {})
        if rec:
            self.feed(rec)

    def feed(self, rec: dict):
        for a in self.pilot.feed(rec):
            if a["type"] == "vip_join":
                if self._announce("vip_join", a) is None:
                    self._sound()
            elif a["type"] == "question":
                self._announce("question", a)
        if rec.get("t") == "gift":
            self._announce("gift", rec)
        elif rec.get("t") == "follow":
            self._announce("follow", rec)
        poll = self._tab_pages.get("poll")
        if poll is not None and rec.get("t") == "comment":
            poll.feed(rec)
        self._last_ts = max(getattr(self, "_last_ts", 0.0), float(rec.get("ts") or 0))
        self._dirty = True

    def _announce(self, kind: str, payload: dict):
        try:
            return self.announcer.handle(kind, payload)
        except Exception:  # noqa: BLE001 - a voice must never break the co-pilot
            return None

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
        return u.get("nickname") or u.get("handle") or tr("someone")  # i18n: a viewer whose name is not known

    def _fill(self, key: str, rows: list[tuple[str, object]], colour: str):
        lw = self.lists.get(key)
        if lw is None:  # this panel is switched off
            return
        self.panels[key].show_rows(bool(rows))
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
            it.setToolTip(text)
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
        parts = [human_duration(time.time() - self.started), f"{c.get('comments', 0)} 💬"]
        if not self.moderator:
            parts.append(f"{human_count(c.get('diamonds', 0))} 💎")
        if st.get("spam_hidden"):
            parts.append(tr("{n} hidden", n=st.get("spam_hidden")))   # i18n: repeated chat messages kept out of the lists
        self.counts.setText(" · ".join(parts))
        if st.get("spam_hidden"):
            self.counts.setToolTip(tr("{spam_hidden} repeated messages were kept out of the lists", spam_hidden=st.get('spam_hidden')))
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
        self._fill("returning", [(ntr("{who}  ·  {n} earlier live", "{who}  ·  {n} earlier lives", int(r.get("lives_before") or 0), who=self._who(r.get("user")))
                                  if self.moderator else
                                  ntr("{who}  ·  {diamonds} 💎 in {n} earlier live", "{who}  ·  {diamonds} 💎 in {n} earlier lives", int(r.get("lives_before") or 0),
                                      who=self._who(r.get("user")), diamonds=human_count(int(r.get("diamonds_before") or 0))), None)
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

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(e)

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
            x, y, w, h = json.loads(r["value"]) if r else (None, None, 340, 580)
        except (ValueError, TypeError):
            x, y, w, h = None, None, 340, 580
        self.resize(max(MIN_W, w), max(MIN_H, h))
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
        for page in self._tab_pages.values():
            stop = getattr(page, "shutdown", None)
            if stop is not None:
                stop()
        self._save()
        super().closeEvent(e)
