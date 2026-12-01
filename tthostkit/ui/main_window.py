"""Main window: sidebar navigation, page stack, tray, toast-action routing."""
from __future__ import annotations

import logging
import subprocess
import time
import webbrowser
from pathlib import Path

from PySide6.QtCore import QPoint, QSize, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QCloseEvent, QDesktopServices, QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
                               QPushButton, QStackedWidget, QVBoxLayout, QWidget)

from .. import APP_NAME, BYLINE, __version__, paths, plat
from . import icons, theme
from .tray import STATE_TEXT, Tray
from .widgets import Toast, fit_to_screen, frozen, label

log = logging.getLogger("tthostkit.ui")

NAV = [("dashboard", "Dashboard", "dashboard"), ("live", "Live", "radio"), ("browse", "Browse", "compass"),
       ("accounts", "Accounts", "users"),
       ("activity", "Activity", "activity"), ("insights", "Analytics", "chart"), ("search", "Search", "search"),
       None,
       ("settings", "Settings", "settings"), ("logs", "Logs", "logs"), ("about", "About", "info")]


SIDE_OPEN = 232
SIDE_RAIL = 74


class Sidebar(QFrame):
    """Floats over the page so it can slide open on hover without reflowing content."""

    def __init__(self, win: "MainWindow"):
        super().__init__()
        self.win = win
        self.setObjectName("Sidebar")
        self._open_timer = QTimer(self)
        self._open_timer.setSingleShot(True)
        self._open_timer.timeout.connect(lambda: self.win.set_sidebar_open(True))
        self._close_timer = QTimer(self)
        self._close_timer.setSingleShot(True)
        self._close_timer.timeout.connect(lambda: self.win.set_sidebar_open(False))

    def enterEvent(self, e):
        super().enterEvent(e)
        self._close_timer.stop()
        if self.win.sidebar_mode == "auto":
            self._open_timer.start(140)

    def leaveEvent(self, e):
        super().leaveEvent(e)
        self._open_timer.stop()
        if self.win.sidebar_mode == "auto":
            self._close_timer.start(300)


NAV_TIPS = {
    "dashboard": "Overview: who is live, follower trend and the latest activity",
    "live": "Watch lives with chat, gifts, viewers and guests, and record them",
    "browse": "TikTok inside the app - profiles and videos of the people you watch",
    "accounts": "The people you watch: profile, posts, recordings, chat logs and followers",
    "activity": "Everything the app noticed, newest first - searchable",
    "insights": "Analytics: how the lives are going, gifters, audience, what to repeat, and reports",
    "search": "Find any comment, gift, follow, guest or battle in any saved live",
    "settings": "Change how TT HostKit works - every option is explained",
    "logs": "What the app is doing behind the scenes - useful for problems",
    "about": "Version, updates, file locations and limitations",
}


class NavButton(QPushButton):
    def __init__(self, key: str, text: str, icon: str):
        super().__init__("  " + text)
        self.key = key
        self.full_text = text
        self.collapsed = False
        self.icon_name = icon
        self.setObjectName("NavButton")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setIconSize(QSize(18, 18))
        self.badge = QLabel(self)
        self.badge.setObjectName("NavBadge")
        self.badge.hide()
        self.retint()
        self.setToolTip(f"<b>{text}</b><br>{NAV_TIPS.get(key, '')}")

    def retint(self):
        t = theme.current()
        self.setIcon(icons.icon(self.icon_name, t.muted, 18, active_color=t.accent if not t.dark else "#B9B0FF"))

    def set_collapsed(self, c: bool):
        self.collapsed = c
        self.setText("" if c else "  " + self.full_text)
        self.setToolTip(f"<b>{self.full_text}</b><br>{NAV_TIPS.get(self.key, '')}")
        self._place_badge()

    def set_badge(self, n: int):
        self.badge.setText(str(n))
        self.badge.adjustSize()
        self.badge.setVisible(n > 0)
        self._place_badge()

    def _place_badge(self):
        if self.collapsed:  # small counter on the icon's corner
            self.badge.move(26, 2)
        else:
            self.badge.move(self.width() - self.badge.width() - 10, (self.height() - self.badge.height()) // 2)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self.badge.isVisible():
            self._place_badge()


class MainWindow(QMainWindow):
    _settings_moved = Signal(object)  # settings can change on another thread (the phone app); handled on this one

    def __init__(self, app, settings, db, engine):
        super().__init__()
        self.app = app
        self.settings = settings
        self.db = db
        self.engine = engine
        from .widgets import set_people_pictures
        set_people_pictures(engine.dp)  # lists of people draw their saved pictures
        self._quitting = False
        self._hint_shown = False
        self.setWindowTitle(f"{APP_NAME} — {BYLINE}" + (" · Mac beta" if plat.IS_MAC else ""))
        self.setWindowIcon(QIcon(str(paths.APP_ICON)))
        fit_to_screen(self, 1320, 860, 1040, 680)
        self._build()
        self.tray = Tray(self)
        self._wire()
        self.refresh_state()
        self.go("dashboard")

    # -- layout ----------------------------------------------------------------
    PAGE_KEYS = ["dashboard", "live", "browse", "accounts", "activity", "insights", "search", "settings", "logs", "about"]

    def _page_class(self, key: str):
        from .pages.about import AboutPage
        from .pages.accounts import AccountsPage
        from .pages.activity import ActivityPage
        from .pages.browse import BrowsePage
        from .pages.dashboard import DashboardPage
        from .pages.insights import InsightsPage
        from .pages.live import LivePage
        from .pages.logs import LogsPage
        from .pages.search import SearchPage
        from .pages.settings_page import SettingsPage
        return {"search": SearchPage, "dashboard": DashboardPage, "live": LivePage, "browse": BrowsePage, "accounts": AccountsPage,
                "activity": ActivityPage, "insights": InsightsPage, "settings": SettingsPage, "logs": LogsPage,
                "about": AboutPage}[key]

    def page(self, key: str):
        """Pages are built the first time they are shown (fast start-up, low memory)."""
        p = self.pages.get(key)
        if p is None:
            p = self._page_class(key)(self)
            self.pages[key] = p
            self.stack.addWidget(p)
        return p

    def search_for(self, person: str = "", text: str = ""):
        """Open Search on one person's comments and gifts (used by right-click menus)."""
        self.show_window()
        self.go("search")
        page = self.page("search")
        page.q.setText(text)
        page.set_person(person)

    def open_data_manager(self):
        """What is stored and the rules for removing old data, by hand or on a timer."""
        from .datamgr import open_data_manager
        open_data_manager(self)

    def open_palette(self):
        """Ctrl+K: jump to any account, viewer, page or action."""
        from .dive import open_palette
        open_palette(self)

    def open_url(self, url: str):
        """TikTok links open in the in-app browser; anything else in the system browser."""
        if "tiktok.com" in url:
            self.show_window()
            self.go("browse")
            self.page("browse").open_url(url)
        elif url.startswith("http"):
            webbrowser.open(url)

    def open_copilot(self, handle: str | None = None):
        """Always-on-top helper for the host's own live."""
        from ..db import normalize_handle
        accs = self.db.accounts()
        handle = normalize_handle(handle or self.settings.get("copilot.my_handle") or "") or next(
            (a["handle"] for a in accs if a["is_live"]), accs[0]["handle"] if accs else "")
        if not handle:
            self.toast("Add your account first, then open the co-pilot")
            return
        from .copilot import CoPilotWindow
        old = getattr(self, "_copilot", None)
        try:
            if old is not None and old.handle == handle and old.isVisible():
                old.raise_()
                return
            if old is not None:
                old.close()
        except RuntimeError:
            pass  # the old window was already closed and deleted
        if self.db.account(handle=handle) and handle not in self.engine.sessions:
            self.engine.connect_live(handle)  # the co-pilot needs the room's chat
        self._copilot = CoPilotWindow(self, handle)
        self._copilot.show()

    def _maybe_auto_copilot(self, account_id: int, live: bool):
        if not live or not self.settings.get("copilot.auto_open"):
            return
        from ..db import normalize_handle
        mine = normalize_handle(self.settings.get("copilot.my_handle") or "")
        acc = self.db.account(account_id)
        if mine and acc and acc["handle"] == mine:
            self.open_copilot(mine)

    def sign_in(self):
        """Open TikTok's own sign-in page in the in-app browser."""
        self.show_window()
        self.go("browse")
        self.page("browse").open_url("https://www.tiktok.com/login")
        self.toast("Sign in on TikTok's page. Your password goes to TikTok only.")

    def browse(self, handle: str, mode: str = "profile"):
        self.show_window()
        self.go("browse")
        self.page("browse").open_handle(handle, mode)

    def _build(self):

        root = QWidget()
        root.setObjectName("Root")
        h = QHBoxLayout(root)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        # The sidebar floats above the page; a spacer in the layout reserves its pinned/rail width.
        self.sidebar_mode = self.settings.get("general.sidebar") or "pinned"
        self.side_spacer = QWidget()
        self.side_spacer.setFixedWidth(SIDE_OPEN if self.sidebar_mode == "pinned" else SIDE_RAIL)
        h.addWidget(self.side_spacer)
        side = Sidebar(self)
        side.setParent(root)
        self.side = side
        self._side_open = True
        self._side_anim = None
        sv = QVBoxLayout(side)
        sv.setContentsMargins(10, 12, 10, 10)
        sv.setSpacing(1)
        brand = QHBoxLayout()
        logo = QLabel()
        from PySide6.QtGui import QPixmap
        pm = QPixmap(str(paths.ASSETS_DIR / "app_face.png")).scaled(68, 68, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        pm.setDevicePixelRatio(2)
        logo.setPixmap(pm)
        brand.addWidget(logo)
        bt = QVBoxLayout()
        bt.setSpacing(0)
        n = QLabel("TT HostKit")
        n.setObjectName("Brand")
        s = QLabel(BYLINE)
        s.setToolTip(f"Version {__version__}")
        s.setObjectName("BrandSub")
        bt.addWidget(n)
        bt.addWidget(s)
        self.brand_text = [n, s]
        brand.addLayout(bt)
        brand.addStretch(1)
        from .widgets import button
        self.pin_btn = button("", "pin", "ghost", "")
        self.pin_btn.clicked.connect(self.toggle_sidebar_pin)
        brand.addWidget(self.pin_btn, 0, Qt.AlignTop)
        sv.addLayout(brand)
        sv.addSpacing(12)
        self.jump_btn = button("  Jump to…   Ctrl+K", "search", "", "Find any account, viewer, page or action (Ctrl+K)")
        self.jump_btn.clicked.connect(self.open_palette)
        sv.addWidget(self.jump_btn)
        sv.addSpacing(10)
        self.nav_group = QButtonGroup(self)
        self.nav: dict[str, NavButton] = {}
        self.section_labels = []
        sec = QLabel("MONITOR")
        sec.setObjectName("SectionLabel")
        self.section_labels.append(sec)
        sv.addWidget(sec)
        for item in NAV:
            if item is None:
                sv.addSpacing(8)
                sec = QLabel("APP")
                sec.setObjectName("SectionLabel")
                self.section_labels.append(sec)
                sv.addWidget(sec)
                continue
            key, text, ic = item
            b = NavButton(key, text, ic)
            b.clicked.connect(lambda _=False, k=key: self.go(k))
            self.nav_group.addButton(b)
            self.nav[key] = b
            sv.addWidget(b)
        sv.addStretch(1)

        # status card
        self.status_card = QFrame()
        self.status_card.setObjectName("SideStatus")
        sc = QVBoxLayout(self.status_card)
        sc.setContentsMargins(12, 10, 12, 10)
        sc.setSpacing(6)
        row = QHBoxLayout()
        self.status_dot = QLabel()
        self.status_dot.setFixedSize(9, 9)
        row.addWidget(self.status_dot)
        self.status_text = label("Watching", "h3")
        row.addWidget(self.status_text)
        row.addStretch(1)
        sc.addLayout(row)
        self.status_sub = label("", "small", wrap=True)
        sc.addWidget(self.status_sub)
        from .widgets import Doing
        self.doing = Doing()  # what the app is doing in the background right now
        self.doing.hide()
        sc.addWidget(self.doing)
        brow = QHBoxLayout()
        brow.setSpacing(6)
        from .widgets import button
        self.pause_btn = button("Pause", "pause", "ghost", "Pause or resume all monitoring")
        self.pause_btn.clicked.connect(self.toggle_pause)
        self.dnd_btn = button("", "bell-off", "ghost", "Do not disturb", checkable=True)
        self.dnd_btn.clicked.connect(self.toggle_dnd)
        self.theme_btn = button("", "sun", "ghost", "Switch light / dark theme")
        self.theme_btn.clicked.connect(self.flip_theme)
        self.capture_btn = button("", "camera", "ghost", "Capture: screenshot the app (the shortcut works in every window)")
        self.capture_btn.clicked.connect(self._capture_menu)
        brow.addWidget(self.pause_btn, 1)
        brow.addWidget(self.capture_btn)
        brow.addWidget(self.dnd_btn)
        brow.addWidget(self.theme_btn)
        sc.addLayout(brow)
        sv.addWidget(self.status_card)
        # collapsed rail: a status dot stands in for the status card
        self.rail_dot = QLabel()
        self.rail_dot.setFixedSize(10, 10)
        self.rail_dot.hide()
        sv.addWidget(self.rail_dot, 0, Qt.AlignHCenter)

        self.stack = QStackedWidget()
        h.addWidget(self.stack, 1)
        self.pages: dict = {}
        self.setCentralWidget(root)
        # A window that gets its first web view after it is on screen has to be torn down and made again
        # for the graphics the web view needs, which shows as a flash the first time Browse opens. One
        # empty, one-pixel web view from the start means the window is made the right way once.
        # Windows only: on a Mac the window needs no such help, and a web view placed inside it this way stopped the app.
        try:
            if not plat.IS_WIN:
                raise RuntimeError("not needed here")
            from PySide6.QtWebEngineWidgets import QWebEngineView
            self._surface_keeper = QWebEngineView(root)
            self._surface_keeper.setGeometry(0, 0, 1, 1)
            self._surface_keeper.setFocusPolicy(Qt.NoFocus)
            self._surface_keeper.setAttribute(Qt.WA_TransparentForMouseEvents, True)
            self._surface_keeper.lower()
        except Exception:  # noqa: BLE001 - without it the app still works, with the old flash
            self._surface_keeper = None
        self._toast = Toast(self.stack)
        self.root = root
        side.raise_()
        self._apply_sidebar_mode(animate=False)

        for i, key in enumerate(["dashboard", "live", "browse", "accounts", "activity", "insights", "settings", "logs", "about"]):
            QShortcut(QKeySequence(f"Ctrl+{i + 1}"), self, activated=lambda k=key: self.go(k))
        QShortcut(QKeySequence("F5"), self, activated=lambda: (self.engine.check_now(), self.toast("Checking all accounts…")))
        QShortcut(QKeySequence("Ctrl+W"), self, activated=self.hide)
        QShortcut(QKeySequence("Ctrl+K"), self, activated=self.open_palette)
        from .capture import Hotkeys
        self._capture_keys = Hotkeys(self)

    # -- sidebar: pinned open, or auto-hide to an icon rail ---------------------
    def toggle_sidebar_pin(self):
        self.settings.set("general.sidebar", "auto" if self.sidebar_mode == "pinned" else "pinned")

    def _apply_sidebar_mode(self, animate: bool = True):
        pinned = self.sidebar_mode == "pinned"
        self.side_spacer.setFixedWidth(SIDE_OPEN if pinned else SIDE_RAIL)
        from .widgets import set_icon
        set_icon(self.pin_btn, "pin-off" if pinned else "pin")
        self.pin_btn.setToolTip("Auto-hide the sidebar" if pinned else "Pin the sidebar open")
        self.set_sidebar_open(pinned, animate=animate)

    def set_sidebar_open(self, open_: bool, animate: bool = True):
        if self.sidebar_mode == "pinned":
            open_ = True
        self._side_open = open_
        h = self.root.height() if hasattr(self, "root") else self.height()
        target = SIDE_OPEN if open_ else SIDE_RAIL
        if open_:
            self._set_rail(False)
        from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QRect
        end = QRect(0, 0, target, h)
        if not animate:
            self.side.setGeometry(end)
            self._set_rail(not open_)
            return
        a = QPropertyAnimation(self.side, b"geometry", self)
        a.setDuration(170)
        a.setEasingCurve(QEasingCurve.OutCubic)
        a.setStartValue(self.side.geometry())
        a.setEndValue(end)
        if not open_:
            a.finished.connect(lambda: self._set_rail(not self._side_open))
        a.start()
        self._side_anim = a
        # floating sidebar casts a shadow while it overlaps the page
        from PySide6.QtWidgets import QGraphicsDropShadowEffect
        from PySide6.QtGui import QColor
        if open_ and self.sidebar_mode == "auto":
            eff = QGraphicsDropShadowEffect(self.side)
            eff.setBlurRadius(36)
            eff.setOffset(6, 0)
            eff.setColor(QColor(0, 0, 0, 110))
            self.side.setGraphicsEffect(eff)
        else:
            self.side.setGraphicsEffect(None)

    def _set_rail(self, rail: bool):
        for w in self.brand_text + self.section_labels:
            w.setVisible(not rail)
        self.pin_btn.setVisible(not rail)
        self.status_card.setVisible(not rail)
        self.rail_dot.setVisible(rail)
        for b in self.nav.values():
            b.set_collapsed(rail)
        self.jump_btn.setText("" if rail else "  Jump to…   Ctrl+K")

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if hasattr(self, "side"):
            g = self.side.geometry()
            self.side.setGeometry(0, 0, g.width() or SIDE_OPEN, self.root.height())

    def _wire(self):
        e = self.engine
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setSingleShot(True)
        self._refresh_timer.timeout.connect(self._refresh_current)
        for sig in (e.accounts_changed, e.account_updated, e.event_added, e.live_changed, e.recording_changed):
            sig.connect(self.schedule_refresh)
        e.state_changed.connect(self.refresh_state)
        e.live_changed.connect(lambda *_: self.refresh_state())
        e.live_changed.connect(self._maybe_auto_copilot)
        e.recording_changed.connect(lambda *_: self.refresh_state())
        e.toast_action.connect(self.on_toast_action)
        e.open_viewer.connect(self.on_auto_open)
        e.busy.connect(lambda s: s and self.toast(s))
        e.restart_requested.connect(self.restart_app)
        # queued: always after the change has been saved, and on this thread whichever thread made the change
        self._settings_moved.connect(self._settings_changed, Qt.QueuedConnection)
        self.settings.on_change(self._on_settings)
        tick = QTimer(self)
        tick.timeout.connect(self._tick)
        tick.start(15000)

    def _tick(self):
        self.refresh_state()
        if self.isVisible():
            self._refresh_current()

    def schedule_refresh(self, *_):
        if not self._refresh_timer.isActive():
            self._refresh_timer.start(400)

    def _refresh_current(self):
        if not self.isVisible():
            return
        w = self.stack.currentWidget()
        if hasattr(w, "refresh"):
            with frozen(w):
                w.refresh()
        self.refresh_state()

    # -- navigation ----------------------------------------------------------------
    def go(self, key: str):
        if key not in self.PAGE_KEYS:
            return
        self.nav[key].setChecked(True)
        page = self.page(key)
        with frozen(self.stack):  # fill the page before it is shown: no half-drawn frame
            if hasattr(page, "refresh"):
                page.refresh()
            self.stack.setCurrentWidget(page)

    def show_page_named(self, key: str):
        def _f():
            self.show_window()
            self.go(key)
        return _f

    def show_window(self):
        if self.isMinimized():
            self.showNormal()
        self.show()
        self.raise_()
        self.activateWindow()

    def toggle_visible(self):
        if self.isVisible() and not self.isMinimized():
            self.hide()
        else:
            self.show_window()
            self._refresh_current()

    def toast(self, text: str, tone: str = "neutral"):
        self._toast.show_message(text, tone=tone)

    # -- actions ---------------------------------------------------------------------
    def watch(self, handle: str):
        self.show_window()
        self.go("live")
        self.page("live").open_handle(handle)

    def on_auto_open(self, handle: str):
        self.watch(handle)

    def open_post(self, row: dict):
        fp = row.get("file_path")
        if fp and Path(fp).exists():
            self.open_path(fp)
        elif row.get("url"):
            self.open_url(row["url"])

    def open_path(self, p):
        p = Path(p)
        if p.is_dir():
            p.mkdir(parents=True, exist_ok=True)
        if p.exists():
            plat.open_path(p)

    def reveal(self, p):
        p = Path(p)
        if p.exists():
            plat.reveal(p)

    def toggle_pause(self):
        self.engine.set_paused(not self.engine.paused)
        self.toast("Monitoring paused" if self.engine.paused else "Monitoring resumed")
        self.refresh_state()

    def toggle_dnd(self):
        on = not self.settings.get("notify.dnd")
        self.settings.set("notify.dnd", on)
        self.toast("Do not disturb on" if on else "Do not disturb off")
        self.refresh_state()

    def flip_theme(self):
        cur = theme.current().name
        self.settings.set("general.theme", "light" if cur == "dark" else "dark")

    def drill_scope(self) -> dict | None:
        """The fallback for any list in this window whose page does not narrow it: every saved live."""
        from .drill import lives_of
        return lives_of(self, None)

    def _capture_menu(self) -> None:
        from . import capture as cap
        m = cap.build_menu(self, self.capture_btn)
        m.exec(self.capture_btn.mapToGlobal(self.capture_btn.rect().topLeft()) - QPoint(0, m.sizeHint().height() + 4))

    def _on_settings(self, keys) -> None:
        try:
            self._settings_moved.emit(set(keys))
        except RuntimeError:
            pass  # the window is gone

    def _settings_changed(self, keys: set[str]):
        if any(k.startswith("capture.") and k.endswith("hotkey") for k in keys):
            self._capture_keys.apply()
        if "general.sidebar" in keys:
            self.sidebar_mode = self.settings.get("general.sidebar")
            self._apply_sidebar_mode()
        if "general.theme" in keys:
            self.apply_theme()
        if "general.start_with_windows" in keys:
            from ..app import set_autostart
            set_autostart(bool(self.settings.get("general.start_with_windows")))
        if any(k.startswith("companion.") for k in keys):
            self.engine.start_companion()                 # the phone app follows its settings at once
        if "general.log_level" in keys:
            logging.getLogger("tthostkit").setLevel(self.settings.get("general.log_level"))
        self.refresh_state()

    def apply_theme(self):
        with frozen(self):
            self._apply_theme()

    def _apply_theme(self):
        cur = self.stack.currentWidget()
        key = next((k for k, v in self.pages.items() if v is cur), "dashboard")
        # Drop the old pages BEFORE restyling: restyling re-polishes every live widget, so
        # doing it with thousands of soon-to-be-deleted widgets made a theme switch take seconds.
        for p in list(self.pages.values()):
            if hasattr(p, "shutdown"):
                p.shutdown()
            self.stack.removeWidget(p)
            p.setParent(None)
            p.deleteLater()
        self.pages = {}
        from PySide6.QtCore import QCoreApplication, QEvent
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        theme.apply(self.app, self.settings.get("general.theme"))
        icons.pixmap.cache_clear()
        from .tray import tray_icon
        tray_icon.cache_clear()
        for b in self.nav.values():
            b.retint()
        from .widgets import set_icon
        for b, n in ((self.pause_btn, "play" if self.engine.paused else "pause"), (self.dnd_btn, "bell-off"),
                     (self.capture_btn, "camera"),
                     (self.theme_btn, "sun" if theme.current().dark else "moon")):
            set_icon(b, n)
        self._toast.deleteLater()
        self._toast = Toast(self.stack)
        self.go(key)
        self.refresh_state()

    def on_toast_action(self, arg: str):
        kind, _, val = arg.partition(":")
        if kind == "watch":
            self.watch(val)
        elif kind == "record":
            start = getattr(self.engine, "start_recording", None)  # "Record" must never stop one that is running
            start(val) if start is not None else self.engine.toggle_recording(val)
            self.watch(val)
        elif kind == "profile":
            self.browse(val)
        elif kind == "open":
            self.open_url(val)
        elif kind == "openfile":
            self.open_path(val)
        elif kind == "openfolder":
            self.open_path(val)
        elif kind == "mute":
            pass
        elif kind == "update":
            self.engine.submit(self.engine.install_app_update())
            self.toast("Installing update…")
        else:
            self.show_window()

    # -- state -------------------------------------------------------------------------
    def refresh_state(self):
        e = self.engine
        t = theme.current()
        st = e.state()
        accs = self.db.accounts(enabled_only=True)
        live_n = sum(1 for a in accs if a["is_live"])
        self.tray.set_state(st, live_n)
        self.nav["live"].set_badge(live_n)
        col = {"ok": t.success, "live": t.live, "recording": t.live, "paused": t.warning, "offline": t.muted,
               "dnd": t.accent}.get(st, t.success)
        self.status_dot.setStyleSheet(f"background: {col}; border-radius: 4px;")
        self.rail_dot.setStyleSheet(f"background: {col}; border-radius: 5px;")
        self.rail_dot.setToolTip(STATE_TEXT.get(st, ""))
        self.status_text.setText(STATE_TEXT.get(st, ""))
        if st == "offline":
            sub = "TikTok is unreachable. Is NordVPN connected?"
        elif e.paused:
            sub = "No checks run until you resume."
        else:
            last = max([a.get("last_live_ts") or 0 for a in accs] or [0])
            from ..logic import human_ago
            sub = f"{len(accs)} account{'s' if len(accs) != 1 else ''}"
            if live_n:
                sub += f" · {live_n} live"
            if e.recorders:
                sub += f" · {len(e.recorders)} recording"
            if last:
                sub += f" · checked {human_ago(time.time() - last)}"
        self.status_sub.setText(sub)
        act = e.activity()
        self.doing.say(act[0] + (f"  (+{len(act) - 1} more)" if len(act) > 1 else "") if act else "", bool(act))
        self.doing.setToolTip(chr(10).join(act))
        from .widgets import set_icon
        self.pause_btn.setText(" Resume" if e.paused else " Pause")
        set_icon(self.pause_btn, "play" if e.paused else "pause")
        self.dnd_btn.setChecked(bool(self.settings.get("notify.dnd")))
        set_icon(self.dnd_btn, "bell-off", t.accent if self.dnd_btn.isChecked() else None)
        set_icon(self.theme_btn, "sun" if t.dark else "moon")

    # -- close / quit -------------------------------------------------------------------
    def closeEvent(self, e: QCloseEvent):
        if not self._quitting and self.settings.get("general.close_to_tray"):
            e.ignore()
            self.hide()
            if not self._hint_shown:
                self._hint_shown = True
                self.tray.icon.showMessage(APP_NAME, "Still watching in the menu bar. Click the icon for options." if plat.IS_MAC
                                           else "Still watching in the tray. Right-click the icon for options.",
                                           QIcon(str(paths.APP_ICON)), 4000)
            return
        e.ignore()
        self.quit_app()

    def restart_app(self):
        from .. import updater
        updater.spawn_restart()
        self._quitting = True
        from .capture import finish_before_exit
        finish_before_exit(self)  # a recording of the app in progress is saved first
        self.tray.icon.hide()
        self.hide()
        for p in self.pages.values():
            if hasattr(p, "shutdown"):
                p.shutdown()
        self.engine.shutdown()
        QApplication.quit()

    def quit_app(self):
        if self.settings.get("general.confirm_quit"):
            self.show_window()
            r = QMessageBox.question(self, "Quit TT HostKit",
                                     "Stop monitoring and quit? Active recordings will be finalised.")
            if r != QMessageBox.Yes:
                return
        self._quitting = True
        from .capture import finish_before_exit
        finish_before_exit(self)  # a recording of the app in progress is saved first
        self.tray.icon.hide()
        self.hide()
        for p in self.pages.values():
            if hasattr(p, "shutdown"):
                p.shutdown()
        self.engine.shutdown()
        QApplication.quit()
