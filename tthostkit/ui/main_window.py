"""Main window: sidebar navigation, page stack, tray, toast-action routing."""
from __future__ import annotations

import logging
import subprocess
import time
import webbrowser
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QPoint, QSize, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QCloseEvent, QDesktopServices, QGuiApplication, QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
                               QPushButton, QStackedWidget, QToolTip, QVBoxLayout, QWidget)

from .. import APP_NAME, BYLINE, __version__, paths, plat
from . import icons, theme
from .tray import STATE_TEXT, Tray
from .widgets import Toast, fit_to_screen, frozen, label, repolish
from .. import i18n
from ..i18n import N_, ntr, tr
from ..navhistory import NavHistory

log = logging.getLogger("tthostkit.ui")

NAV = [("dashboard", N_("Dashboard"), "dashboard"),
       ("live", N_("Live"), "radio"),  # i18n: the menu item of the page that shows the lives (a noun)
       ("browse", N_("Browse"), "compass"),
       ("accounts", N_("Accounts"), "users"), ("recordings", N_("Recordings"), "video"),
       ("activity", N_("Activity"), "activity"), ("insights", N_("Analytics"), "chart"), ("search", N_("Search"), "search"),
       None,
       ("settings", N_("Settings"), "settings"), ("about", N_("About"), "info")]

# Parts of the app that Settings can hide ("Hide what I don't use"): menu item -> the setting that shows it.
AREAS = {"browse": "areas.browse", "insights": "areas.analytics", "search": "areas.search", "activity": "areas.activity",
         "recordings": "areas.recordings"}
# Pages with no menu item of their own: the menu item that is lit while they are on show.
HOME_OF = {"logs": "about"}
# Ctrl+1 … Ctrl+9 follow the menu from the top, Ctrl+0 is the tenth. A hidden item's number does nothing.
SHORTCUTS = {item[0]: f"Ctrl+{(i + 1) % 10}" for i, item in enumerate(x for x in NAV if x is not None) if i < 10}
SHORTCUTS["logs"] = "Ctrl+Shift+G"


def fit_rect(x: int, y: int, w: int, h: int, ax: int, ay: int, aw: int, ah: int, min_w: int, min_h: int) -> tuple[int, int, int, int]:
    """Where a window of this place and size should be so that all of it is on a screen whose usable area is
    (ax, ay, aw, ah): never larger than the area, never smaller than its smallest size when the area has room
    for that, and moved inside when part of it hangs off an edge. Returns (x, y, w, h)."""
    w = min(max(w, min(min_w, aw)), aw)
    h = min(max(h, min(min_h, ah)), ah)
    x = min(max(x, ax), ax + aw - w)
    y = min(max(y, ay), ay + ah - h)
    return x, y, w, h


QUICK_NAMES = (N_("Pause"), N_("Resume"), N_("Capture"), N_("Quiet"), N_("Light"), N_("Dark"))  # every name a quick button in the sidebar can carry


class InstantTip(QObject):
    """Shows a button's tooltip the moment the pointer is on it (the usual wait is most of a second),
    for buttons that are only a symbol."""

    def eventFilter(self, obj, e) -> bool:
        if e.type() == QEvent.Enter and isinstance(obj, QWidget) and obj.toolTip():
            QToolTip.showText(obj.mapToGlobal(QPoint(0, obj.height() + 4)), obj.toolTip(), obj)
        elif e.type() in (QEvent.Leave, QEvent.MouseButtonPress):
            QToolTip.hideText()
        return False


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
    "dashboard": N_("Overview: who is live, follower trend and the latest activity"),
    "live": N_("Watch lives with chat, gifts, viewers and guests, and record them"),
    "browse": N_("TikTok inside the app - profiles and videos of the people you watch"),
    "accounts": N_("The people you watch: profile, posts, recordings, chat logs and followers"),
    "recordings": N_("Every recording from every account in one list - play, find, keep or delete"),
    "activity": N_("Everything the app noticed, newest first - searchable"),
    "insights": N_("Analytics: how the lives are going, gifters, audience, what to repeat, and reports"),
    "search": N_("Find any comment, gift, follow, guest or battle in any saved live"),
    "settings": N_("Change how TT HostKit works - every option is explained"),
    "logs": N_("What the app is doing behind the scenes - useful for problems"),
    "about": N_("Version, updates, logs, file locations and limitations"),
}


class NavButton(QPushButton):
    def __init__(self, key: str, text: str, icon: str):
        super().__init__()
        self.key = key
        self.name = text            # the English name: translated every time it is shown
        self.full_text = tr(text)
        self.setText("  " + self.full_text)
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
        self.setAccessibleName(self.full_text)
        self._tip()
        self.toggled.connect(self._mark_chosen)

    def _mark_chosen(self, on: bool) -> None:
        """The chosen page's name is heavier. That weight is given through a property, not through ":checked":
        a button measures the room for its text with its own font, and ":checked" changes only the font it is
        painted with. The heavier name was then wider than its room, and in a right-to-left language the part
        that did not fit was the first letter."""
        if bool(self.property("chosen")) != on:
            self.setProperty("chosen", on)
            repolish(self)

    def retranslate(self) -> None:
        """The language changed: the name, the tooltip and the name for screen readers again."""
        self.full_text = tr(self.name)
        self.setAccessibleName(self.full_text)
        self.set_collapsed(self.collapsed)

    def _tip(self) -> None:
        keys = SHORTCUTS.get(self.key, "")
        self.setToolTip(f"<b>{self.full_text}</b>" + (f" &nbsp; {keys}" if keys else "") + f"<br>{tr(NAV_TIPS.get(self.key, ''))}")

    def retint(self):
        t = theme.current()
        self.setIcon(icons.icon(self.icon_name, t.muted, 18, active_color=t.accent if not t.dark else "#B9B0FF"))

    def set_collapsed(self, c: bool):
        self.collapsed = c
        self.setText("" if c else "  " + self.full_text)
        self._tip()
        self._place_badge()

    def set_badge(self, n: int):
        self.badge.setText(str(n))
        self.badge.adjustSize()
        self.badge.setVisible(n > 0)
        self._place_badge()

    def _place_badge(self):
        x = 26 if self.collapsed else self.width() - self.badge.width() - 10   # on the icon's corner, or at the end of the row
        if self.layoutDirection() == Qt.RightToLeft:   # the end of the row is at the left, where the icon is not
            x = self.width() - self.badge.width() - x
        self.badge.move(x, 2 if self.collapsed else (self.height() - self.badge.height()) // 2)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self.badge.isVisible():
            self._place_badge()


class _SideButtons(QObject):
    """The mouse's back and forward side buttons, in any main window: Back and Forward there. ONE filter for
    the whole app, made once: a filter per window was asked about every event of the app, once per window
    ever made, and a run that made many windows (the tests) slowed to a crawl. Browse keeps the buttons
    for its web page."""
    PRESS = QEvent.MouseButtonPress
    SIDE = (Qt.BackButton, Qt.ForwardButton)

    def eventFilter(self, obj, e) -> bool:
        if e.type() != self.PRESS or e.button() not in self.SIDE:
            return False
        try:
            win = obj.window() if isinstance(obj, QWidget) else None
        except RuntimeError:
            return False
        if isinstance(win, MainWindow) and win.current_key != "browse":
            win.nav_back() if e.button() == Qt.BackButton else win.nav_forward()
            return True
        return False


_SIDE: _SideButtons | None = None


def side_buttons() -> _SideButtons:
    """The one side-button filter, installed on the app the first time it is asked for."""
    global _SIDE
    if _SIDE is None:
        _SIDE = _SideButtons(QApplication.instance())
        QApplication.instance().installEventFilter(_SIDE)
    return _SIDE


class MainWindow(QMainWindow):
    _settings_moved = Signal(object)  # settings can change on another thread (the phone app); handled on this one
    focus_changed = Signal(object)     # the account focus: an account id, or None for all accounts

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
        self.history = NavHistory()      # where the window has been: Back, Forward and the trail (see ui/navbar.py)
        self.current_key: str | None = None
        self._restoring = False
        self.focus_id: int | None = self._saved_focus(db)   # the account every page shows, or None: all of them
        self.setWindowTitle(f"{APP_NAME} — {BYLINE}" + (" · Mac beta" if plat.IS_MAC else ""))
        self.setWindowIcon(QIcon(str(paths.APP_ICON)))
        fit_to_screen(self, 1320, 860, 1040, 680)
        self._build()
        # the TikTok sign-in is read when the app starts, not when Browse or Settings is first opened:
        # checks that use it ("Use my sign-in for checks") need its file from the start
        QTimer.singleShot(4000, self, self._start_sign_in)
        self.tray = Tray(self)
        self._wire()
        self.refresh_state()
        self.go("dashboard")

    # -- layout ----------------------------------------------------------------
    PAGE_KEYS = ["dashboard", "live", "browse", "accounts", "recordings", "activity", "insights", "search", "settings", "logs", "about"]

    PAGE_CLASSES = {"dashboard": ("dashboard", "DashboardPage"), "live": ("live", "LivePage"), "browse": ("browse", "BrowsePage"),
                    "accounts": ("accounts", "AccountsPage"), "recordings": ("recordings", "RecordingsPage"),
                    "activity": ("activity", "ActivityPage"), "insights": ("insights", "InsightsPage"), "search": ("search", "SearchPage"),
                    "settings": ("settings_page", "SettingsPage"), "logs": ("logs", "LogsPage"), "about": ("about", "AboutPage")}

    def _page_class(self, key: str):
        """The class of one page, loaded when that page is first wanted (and only that one)."""
        from importlib import import_module
        module, name = self.PAGE_CLASSES[key]
        return getattr(import_module(f"{__package__}.pages.{module}"), name)

    def page(self, key: str):
        """Pages are built the first time they are shown (fast start-up, low memory)."""
        p = self.pages.get(key)
        if p is None:
            p = self._page_class(key)(self)
            self.pages[key] = p
            self.stack.addWidget(p)
            self._apply_copilot_area()
        return p

    # -- "Hide what I don't use" -------------------------------------------------
    def area_on(self, name: str) -> bool:
        """Is this part of the app on show? name: browse, analytics, search, activity, recordings or copilot.
        A setting that does not exist counts as on."""
        v = self.settings.get("areas." + name)
        return True if v is None else bool(v)

    def page_hidden(self, key: str) -> bool:
        """True for a page the user has hidden in Settings (it is then out of the menu, the shortcuts and Ctrl+K)."""
        setting = AREAS.get(key)
        return bool(setting) and not self.area_on(setting.split(".", 1)[1])

    def _apply_areas(self) -> None:
        for key, b in self.nav.items():
            b.setVisible(not self.page_hidden(key))
        cur = self.stack.currentWidget()
        key = next((k for k, v in self.pages.items() if v is cur), None)
        if key and self.page_hidden(key):
            self.go("dashboard")
        # after leaving it: leaving a hidden page put it in the history again, and Back then did nothing once
        for k in self.nav:
            if self.page_hidden(k):
                self.history.drop_page(k)
        self.navbar.update_state()
        self._apply_copilot_area()

    def _apply_copilot_area(self) -> None:
        """Co-pilot buttons anywhere in the app are on show only while the co-pilot is."""
        on = self.area_on("copilot")
        ins = self.pages.get("insights") if hasattr(self, "pages") else None
        btns = [getattr(ins, "copilot_btn", None)] if ins is not None else []
        try:
            btns += [w for w in QApplication.allWidgets() if isinstance(w, QPushButton) and w.property("area") == "copilot"]
        except RuntimeError:
            pass
        for b in btns:
            try:
                if b is not None and b.isHidden() == on:
                    b.setVisible(on)
            except RuntimeError:
                pass  # the button went with its page

    def _shortcut_go(self, key: str) -> None:
        if not self.page_hidden(key):
            self.go(key)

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
            self.toast(tr("Add your account first, then open the co-pilot"))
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
        if not live or not self.settings.get("copilot.auto_open") or not self.area_on("copilot"):
            return
        from ..db import normalize_handle
        mine = normalize_handle(self.settings.get("copilot.my_handle") or "")
        acc = self.db.account(account_id)
        if mine and acc and acc["handle"] == mine:
            self.open_copilot(mine)

    def _start_sign_in(self):
        from .tiktok_session import get_session
        try:
            get_session(self.settings, self.engine.dp)
        except Exception:  # noqa: BLE001 - no web engine: checks run without the sign-in, as before
            log.exception("TikTok sign-in")

    def sign_in(self):
        """Open TikTok's own sign-in page in the in-app browser."""
        self.show_window()
        self.go("browse")
        self.page("browse").open_url("https://www.tiktok.com/login")
        self.toast(tr("Sign in on TikTok's page. Your password goes to TikTok only."))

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
        s.setToolTip(tr("Version {version}", version=__version__))
        s.setObjectName("BrandSub")
        bt.addWidget(n)
        bt.addWidget(s)
        self.brand_text = [n, s]
        brand.addLayout(bt)
        brand.addStretch(1)
        from .widgets import button
        self.pin_btn = button("", "pin", "ghost", "")
        self.pin_btn.clicked.connect(self.toggle_sidebar_pin)
        # beside the pin: the menu to the other edge of the window (Settings → General → Sidebar side)
        self.side_btn = button("", "panel-left", "ghost", "")
        self.side_btn.setAccessibleName(tr("Move the menu to the other side"))
        self.side_btn.clicked.connect(self.toggle_sidebar_side)
        brand.addWidget(self.side_btn, 0, Qt.AlignTop)
        brand.addWidget(self.pin_btn, 0, Qt.AlignTop)
        sv.addLayout(brand)
        sv.addSpacing(12)
        self.jump_btn = button(tr("  Jump to…   Ctrl+K"), "search", "", tr("Find any account, viewer, page or action (Ctrl+K)"))
        self.jump_btn.clicked.connect(self.open_palette)
        sv.addWidget(self.jump_btn)
        sv.addSpacing(10)
        self.nav_group = QButtonGroup(self)
        self.nav: dict[str, NavButton] = {}
        self.section_labels = []
        sec = QLabel(tr("MONITOR"))  # i18n: heading over the first group of menu items (the pages that watch accounts)
        sec.setObjectName("SectionLabel")
        self.section_labels.append(sec)
        sv.addWidget(sec)
        for item in NAV:
            if item is None:
                sv.addSpacing(8)
                sec = QLabel(tr("APP"))  # i18n: heading over the second group of menu items (Settings, About)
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
        self.status_row = row
        self.status_dot = QLabel()
        self.status_dot.setFixedSize(9, 9)
        row.addWidget(self.status_dot)
        self.status_text = label(tr("Watching"), "h3")
        row.addWidget(self.status_text)
        row.addStretch(1)
        sc.addLayout(row)
        self.status_sub = label("", "small", wrap=True)
        sc.addWidget(self.status_sub)
        from .widgets import Doing
        self.doing = Doing()  # what the app is doing in the background right now
        self.doing.hide()
        sc.addWidget(self.doing)
        from .widgets import button
        # Four quick buttons. With the sidebar open each has its name beside its symbol, two to a line; in the
        # narrow rail they are symbols only, one under the other. Either way the tooltip comes up at once.
        self.pause_btn = button(tr("Pause"), "pause", "ghost", tr("Pause or resume all monitoring"))
        self.pause_btn.clicked.connect(self.toggle_pause)
        self.dnd_btn = button(tr("Quiet"), "bell-off", "ghost", tr("Do not disturb: no pop-ups or sounds until you switch it off"), checkable=True)
        self.dnd_btn.clicked.connect(self.toggle_dnd)
        self.theme_btn = button(tr("Light"), "sun", "ghost", tr("Switch light / dark theme"))
        self.theme_btn.clicked.connect(self.flip_theme)
        self.capture_btn = button(tr("Capture"), "camera", "ghost", tr("Capture: screenshot the app (the shortcut works in every window)"))
        self.capture_btn.clicked.connect(self._capture_menu)
        self.quick = (self.pause_btn, self.capture_btn, self.dnd_btn, self.theme_btn)
        self._tips = InstantTip(self)
        for b, name in zip(self.quick, (tr("Pause or resume monitoring"), tr("Capture the app"), tr("Do not disturb"), tr("Switch light or dark theme"))):
            b.setAccessibleName(name)
            b.installEventFilter(self._tips)
        self.quick_grid = QGridLayout()
        self.quick_grid.setContentsMargins(0, 0, 0, 0)
        self.quick_grid.setSpacing(4)
        sc.addLayout(self.quick_grid)
        self._rail = False
        self._place_quick(False)
        sv.addWidget(self.status_card)
        # kept for callers of the earlier sidebar: the dot of the status card now shows in the rail too
        self.rail_dot = QLabel()
        self.rail_dot.setFixedSize(10, 10)
        self.rail_dot.hide()

        # the page area: the navigation bar (trail, Back, Forward) over the page on show
        content = QWidget()
        cv = QVBoxLayout(content)
        cv.setContentsMargins(0, 0, 0, 0)
        cv.setSpacing(0)
        from .navbar import NavBar
        self.navbar = NavBar(self)
        cv.addWidget(self.navbar)   # in its place before it is shown: shown first, it flashed up as a window of its own
        self.navbar.show_history(bool(self.settings.get("general.nav_bar")))   # the account switch always stays
        self.navbar.fill_focus()
        self.stack = QStackedWidget()
        cv.addWidget(self.stack, 1)
        h.addWidget(content, 1)
        self.root_lay = h
        self.pages: dict = {}
        self.setCentralWidget(root)
        # A window that gets its first web view after it is on screen has to be torn down and made again
        # for the graphics the web view needs, which shows as a flash the first time Browse opens. One
        # one-pixel Qt Quick view from the start means the window is made the right way once, before it is
        # shown. (Up to 2.3.1 this was an empty web view: its graphics came seconds after the window was up,
        # so the window vanished and came back just after the app opened.)
        # Windows only: on a Mac the window needs no such help, and a web view placed inside it this way stopped the app.
        try:
            if not plat.IS_WIN:
                raise RuntimeError("not needed here")
            from PySide6.QtQuickWidgets import QQuickWidget
            self._surface_keeper = QQuickWidget(root)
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

        for key, keys in SHORTCUTS.items():
            QShortcut(QKeySequence(keys), self, activated=lambda k=key: self._shortcut_go(k))
        self._apply_areas_quietly()
        QShortcut(QKeySequence("F5"), self, activated=lambda: (self.engine.check_now(), self.toast(tr("Checking all accounts…"))))
        QShortcut(QKeySequence("Ctrl+W"), self, activated=self.hide)
        QShortcut(QKeySequence("Ctrl+K"), self, activated=self.open_palette)
        QShortcut(QKeySequence("Alt+Left"), self, activated=self.nav_back)
        QShortcut(QKeySequence("Alt+Right"), self, activated=self.nav_forward)
        QShortcut(QKeySequence(QKeySequence.Back), self, activated=self.nav_back)
        QShortcut(QKeySequence(QKeySequence.Forward), self, activated=self.nav_forward)
        side_buttons()   # the mouse's side buttons go back and forward (one filter for the whole app)
        from .capture import Hotkeys
        self._capture_keys = Hotkeys(self)

    # -- sidebar: pinned open, or auto-hide to an icon rail ---------------------
    def toggle_sidebar_side(self):
        """The button beside the pin: the menu to the other edge. Saved as Settings → General → Sidebar side."""
        self.settings.set("general.sidebar_side", "left" if self.side_right() else "right")

    def toggle_sidebar_pin(self):
        self.settings.set("general.sidebar", "auto" if self.sidebar_mode == "pinned" else "pinned")

    def _apply_sidebar_mode(self, animate: bool = True):
        self._apply_side()
        pinned = self.sidebar_mode == "pinned"
        self.side_spacer.setFixedWidth(SIDE_OPEN if pinned else SIDE_RAIL)
        from .widgets import set_icon
        set_icon(self.pin_btn, "pin-off" if pinned else "pin")
        self.pin_btn.setToolTip(tr("Auto-hide the sidebar") if pinned else tr("Pin the sidebar open"))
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
        end = QRect(self._side_x(target), 0, target, h)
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
            eff.setOffset(-6 if self.side_right() else 6, 0)
            eff.setColor(QColor(0, 0, 0, 110))
            self.side.setGraphicsEffect(eff)
        else:
            self.side.setGraphicsEffect(None)

    def _apply_areas_quietly(self) -> None:
        """Hidden menu items at start-up, before there is a page to leave."""
        for key, b in self.nav.items():
            b.setVisible(not self.page_hidden(key))

    def _place_quick(self, rail: bool) -> None:
        """Lay the four quick buttons out for the open sidebar (names, two to a line) or the rail (symbols, in a column)."""
        from .widgets import repolish
        self._rail = rail
        for b in self.quick:
            self.quick_grid.removeWidget(b)
        # Two to a line when every name fits half the card; with an unusually wide font, one to a line instead.
        half = (SIDE_OPEN - 20 - 24 - 2 - self.quick_grid.spacing()) // 2
        widest = max(self.pause_btn.fontMetrics().horizontalAdvance(" " + tr(n)) for n in QUICK_NAMES)
        per_line = 2 if widest + 16 + 4 + 14 <= half else 1
        for i, b in enumerate(self.quick):
            b.setProperty("icononly", "true" if rail else "false")
            b.setStyleSheet("" if rail else f"text-align: {theme.text_align_start()}; padding: 4px 6px;")
            repolish(b)
            if rail:
                self.quick_grid.addWidget(b, i, 0, Qt.AlignHCenter)
            else:
                self.quick_grid.addWidget(b, i // per_line, i % per_line)
        self.quick_grid.setColumnStretch(0, 1)
        self.quick_grid.setColumnStretch(1, 1 if not rail and per_line == 2 else 0)
        self._quick_labels()

    def _quick_labels(self) -> None:
        """The names on the quick buttons (none in the rail) and the tooltips that say what a press does now."""
        dark = theme.current().dark
        paused = self.engine.paused
        dnd = bool(self.settings.get("notify.dnd"))
        names = (tr("Resume") if paused else tr("Pause"), tr("Capture"), tr("Quiet"), tr("Light") if dark else tr("Dark"))
        for b, name in zip(self.quick, names):
            b.setText("" if self._rail else " " + name)
        self.pause_btn.setToolTip(tr("Resume: start checking the accounts again") if paused else tr("Pause: stop all checks until you resume"))
        self.dnd_btn.setToolTip(tr("Quiet is on (do not disturb): no pop-ups or sounds. Click to switch it off") if dnd
                                else tr("Quiet (do not disturb): no pop-ups or sounds until you switch it off"))
        self.theme_btn.setToolTip(tr("Switch to the light theme") if dark else tr("Switch to the dark theme"))

    def _set_rail(self, rail: bool):
        for w in self.brand_text + self.section_labels:
            w.setVisible(not rail)
        self.pin_btn.setVisible(not rail)
        self.side_btn.setVisible(not rail)
        self.status_text.setVisible(not rail)
        self.status_sub.setVisible(not rail)
        if rail:
            self.doing.hide()
        m = 4 if rail else 12
        self.status_card.layout().setContentsMargins(m, 8 if rail else 10, m, 8 if rail else 10)
        self.status_row.setContentsMargins((SIDE_RAIL - 20 - 2 * m - 9) // 2 if rail else 0, 0, 0, 0)  # the dot sits over the symbols
        if rail != self._rail:
            self._place_quick(rail)
        for b in self.nav.values():
            b.set_collapsed(rail)
        self.jump_btn.setText("" if rail else tr("  Jump to…   Ctrl+K"))
        self.jump_btn.setAccessibleName(tr("Jump to"))
        if not rail and hasattr(self, "tray"):
            self.refresh_state()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._fit_sidebar()

    def side_right(self) -> bool:
        """Is the sidebar at the right edge of the window? Settings → General → Sidebar side: left, right, or
        following the language (the right edge in a right-to-left language, the left in every other)."""
        from . import rtl
        side = self.settings.get("general.sidebar_side") or "auto"
        if side in ("left", "right"):
            return side == "right"
        return rtl.is_rtl()

    def _apply_side(self) -> None:
        """Put the sidebar, and the room the page leaves for it, at the side the setting asks for."""
        if not hasattr(self, "root_lay"):
            return
        from . import rtl
        right = self.side_right()
        lay = self.root_lay
        lay.removeWidget(self.side_spacer)
        # a layout runs from the start of the reading direction: index 0 is the left edge, or the right one
        # in a right-to-left language
        lay.insertWidget(0 if right == rtl.is_rtl() else lay.count(), self.side_spacer)
        self.side.setProperty("edge", "right" if right else "left")
        repolish(self.side)
        self.side_btn.setToolTip(tr("Move the menu to the left") if right else tr("Move the menu to the right"))
        self._fit_sidebar()

    def _side_x(self, width: int) -> int:
        """Where the sidebar starts: the left edge, or the right edge (see side_right)."""
        if self.side_right() and hasattr(self, "root"):
            return max(0, self.root.width() - width)
        return 0

    def _fit_sidebar(self) -> None:
        """The sidebar is as tall as the window and as wide as its state says (open, or the rail)."""
        if not hasattr(self, "side") or not hasattr(self, "root"):
            return
        anim = self._side_anim
        try:
            moving = anim is not None and anim.state() == anim.State.Running
        except RuntimeError:
            moving = False
        w = self.side.width() if moving else (SIDE_OPEN if self._side_open else SIDE_RAIL)
        self.side.setGeometry(self._side_x(w or SIDE_OPEN), 0, w or SIDE_OPEN, self.root.height())

    # -- the window is always whole on a screen, and comes back from the tray as it was ---------
    def keep_on_screen(self) -> None:
        """Move and size the window so none of it is off the screen (a screen was unplugged, the scale
        changed, or the place it remembered no longer exists). A maximised window is left alone."""
        if self.isMaximized() or self.isFullScreen() or self.isMinimized():
            return
        fg, g = self.frameGeometry(), self.geometry()
        scr = QGuiApplication.screenAt(fg.center()) or self.screen() or QApplication.primaryScreen()
        if scr is None:
            return
        a = scr.availableGeometry()
        if a.width() < 300 or a.height() < 300:
            return
        fw, fh = max(0, fg.width() - g.width()), max(0, fg.height() - g.height())   # the frame and title bar
        room_w, room_h = a.width() - fw, a.height() - fh
        if self.minimumWidth() > room_w or self.minimumHeight() > room_h:
            self.setMinimumSize(min(self.minimumWidth(), room_w), min(self.minimumHeight(), room_h))
        x, y, w, h = fit_rect(fg.x(), fg.y(), g.width(), g.height(), a.x(), a.y(), room_w, room_h,
                              self.minimumWidth(), self.minimumHeight())
        if (w, h) != (g.width(), g.height()):
            self.resize(w, h)
        if (x, y) != (fg.x(), fg.y()):
            self.move(x, y)

    def showEvent(self, e):
        super().showEvent(e)
        QTimer.singleShot(0, self._settle)

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.WindowStateChange and not self.isMinimized() and hasattr(self, "side"):
            QTimer.singleShot(0, self._settle)

    def _settle(self) -> None:
        """After the window is shown or comes back from being minimised: on the screen, sidebar in place."""
        try:
            self.keep_on_screen()
            if self.sidebar_mode == "auto" and self._side_open and not self.side.underMouse():
                self.set_sidebar_open(False, animate=False)
            self._fit_sidebar()
        except RuntimeError:
            pass  # the window went meanwhile

    def _wire(self):
        e = self.engine
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setSingleShot(True)
        self._refresh_timer.timeout.connect(self._refresh_current)
        for sig in (e.accounts_changed, e.account_updated, e.event_added, e.live_changed, e.recording_changed):
            sig.connect(self.schedule_refresh)
        e.accounts_changed.connect(self._accounts_changed)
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

    def _accounts_changed(self) -> None:
        """An account was added or removed: the focus list follows, and a removed account in focus ends the focus."""
        if self.focus_id is not None and not self.db.account(self.focus_id):
            self.set_focus(None)
        self.navbar.fill_focus()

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
        if not self._restoring and self.current_key and self.current_key != key:
            self.history.leave(self._snapshot())     # Back comes here again, as it was left
        self.nav[HOME_OF.get(key, key)].setChecked(True)
        page = self.page(key)
        with frozen(self.stack):  # fill the page before it is shown: no half-drawn frame
            if hasattr(page, "refresh"):
                page.refresh()
            self.stack.setCurrentWidget(page)
        self.current_key = key
        self.navbar.update_state()

    # -- the account focus: one account on every page, or all of them -------------------------
    @staticmethod
    def _saved_focus(db) -> int | None:
        from .widgets import ui_state
        fid = ui_state().get("account_focus")
        try:
            return fid if isinstance(fid, int) and db.account(fid) else None
        except Exception:  # noqa: BLE001 - a focus that cannot be checked is no focus
            return None

    def set_focus(self, account_id) -> None:
        """Show this account on every page (None: all accounts). Remembered between runs."""
        from .widgets import save_ui_state, ui_state
        fid = account_id if isinstance(account_id, int) and self.db.account(account_id) else None
        if fid == self.focus_id:
            self.navbar.show_focus()
            return
        self.focus_id = fid
        ui_state()["account_focus"] = fid
        save_ui_state()
        self.navbar.show_focus()
        self.focus_changed.emit(fid)
        w = self.stack.currentWidget()
        if hasattr(w, "refresh"):
            with frozen(w):
                w.refresh()

    def focus_accounts(self, accounts: list) -> list:
        """The accounts a page shows: the one in focus, or all of them."""
        if self.focus_id is None:
            return list(accounts)
        return [a for a in accounts if a["id"] == self.focus_id]

    # -- Back and Forward -------------------------------------------------------------
    def page_name(self, key: str) -> str:
        """A page's name as the menu shows it."""
        name = next((n for item in NAV if item is not None for k, n, _i in [item] if k == key), None)
        return tr(name) if name else {"logs": tr("Logs")}.get(key, key)

    def _snapshot(self) -> dict | None:
        """The screen on show as a history entry: its page and what the page needs to come back as it is now."""
        if not self.current_key:
            return None
        page = self.pages.get(self.current_key)
        try:
            state = page.nav_state() if page is not None and hasattr(page, "nav_state") else None
        except Exception:  # noqa: BLE001 - a page that cannot say comes back as it is
            log.debug("nav_state of %s", self.current_key, exc_info=True)
            state = None
        return self.history.entry(self.current_key, state)

    def _restore(self, e: dict | None) -> None:
        if not e or e.get("page") not in self.PAGE_KEYS or self.page_hidden(e["page"]):
            self.navbar.update_state()
            return
        self._restoring = True
        try:
            self.go(e["page"])
            page = self.pages.get(e["page"])
            if page is not None and e.get("state") is not None and hasattr(page, "restore_nav"):
                try:
                    page.restore_nav(e["state"])
                except Exception:  # noqa: BLE001 - the page is on show; only its old place is lost
                    log.debug("restore_nav of %s", e["page"], exc_info=True)
        finally:
            self._restoring = False
        self.navbar.update_state()

    def nav_back(self) -> None:
        self._restore(self.history.back(self._snapshot()))

    def nav_forward(self) -> None:
        self._restore(self.history.forward(self._snapshot()))

    def nav_jump(self, steps: int) -> None:
        """Go back several screens at once (a click on the trail)."""
        self._restore(self.history.jump(steps, self._snapshot()))


    def show_page_named(self, key: str):
        def _f():
            self.show_window()
            self.go(key)
        return _f

    def show_window(self):
        if self.isMinimized():  # back to what it was before (maximised stays maximised)
            self.setWindowState(self.windowState() & ~Qt.WindowMinimized)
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
        self.page("live").open_handle(handle)  # chosen before the page fills, so the page does not pick someone else first
        self.go("live")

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
        self.toast(tr("Monitoring paused") if self.engine.paused else tr("Monitoring resumed"))
        self.refresh_state()

    def toggle_dnd(self):
        on = not self.settings.get("notify.dnd")
        self.settings.set("notify.dnd", on)
        self.toast(tr("Do not disturb on") if on else tr("Do not disturb off"))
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
        if any(k.startswith("areas.") for k in keys):
            self._apply_areas()
        if "general.sidebar" in keys or "general.sidebar_side" in keys:
            self.sidebar_mode = self.settings.get("general.sidebar")
            self._apply_sidebar_mode()
        if "general.nav_bar" in keys:
            self.navbar.show_history(bool(self.settings.get("general.nav_bar")))
        if "general.language" in keys:
            self.apply_language()
        elif "general.theme" in keys:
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

    def apply_language(self) -> None:
        """Follow the Language setting at once: the menu, every page, the tray and the direction of the layout.
        Pages are built again as they are on a change of theme. A window that is already open on its own
        (a replay, the co-pilot, the viewer) keeps its text until it is opened again."""
        from . import langpick, rtl
        code = langpick.resolve(self.settings)
        if code == i18n.language() and rtl.direction() == self.app.layoutDirection():
            return
        i18n.set_language(code)
        with frozen(self):
            rtl.apply(self.app)
            for b in self.nav.values():
                b.retranslate()
            for lab, text in zip(self.section_labels, ("MONITOR", "APP")):
                lab.setText(tr(text))
            self.jump_btn.setText(tr("  Jump to…   Ctrl+K"))
            self.jump_btn.setToolTip(tr("Find any account, viewer, page or action (Ctrl+K)"))
            self.capture_btn.setToolTip(tr("Capture: screenshot the app (the shortcut works in every window)"))
            for b, name in zip(self.quick, (tr("Pause or resume monitoring"), tr("Capture the app"), tr("Do not disturb"), tr("Switch light or dark theme"))):
                b.setAccessibleName(name)
            self._apply_theme()          # the font of the language, and every page built again
            self._place_quick(self._rail)
            self._apply_sidebar_mode(animate=False)
            self.tray.rebuild()
            self.tray.set_state(*self._tray_state) if getattr(self, "_tray_state", None) else None
        if any(w is not self and w.isVisible() and not w.inherits("QMenu") for w in self.app.topLevelWidgets() if w.windowTitle()):
            self.toast(tr("Language changed. A window that is already open shows it when it is opened again."))
        for fn in list(getattr(self, "_language_listeners", [])):
            try:
                fn(code)
            except Exception:  # noqa: BLE001 - one window failing to follow must not stop the change
                log.exception("a window could not follow the change of language")

    def on_language(self, fn) -> None:
        """Call ``fn(code)`` after the window has changed language (for dialogs that rebuild themselves)."""
        if not hasattr(self, "_language_listeners"):
            self._language_listeners = []
        self._language_listeners.append(fn)

    def off_language(self, fn) -> None:
        if fn in getattr(self, "_language_listeners", []):
            self._language_listeners.remove(fn)

    def _apply_theme(self):
        cur = self.stack.currentWidget()
        key = next((k for k, v in self.pages.items() if v is cur), "dashboard")
        here = self._snapshot()   # the pages are built again: the one on show comes back where it was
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
        set_icon(self.pin_btn, "pin-off" if self.sidebar_mode == "pinned" else "pin")
        set_icon(self.side_btn, "panel-left")
        set_icon(self.jump_btn, "search")
        self._toast.deleteLater()
        self._toast = Toast(self.stack)
        self.navbar.back_btn.setText(tr("Back"))
        if here and here.get("page") == key:
            self._restore(here)
        else:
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
            self.toast(tr("Installing update…"))
        else:
            self.show_window()

    # -- state -------------------------------------------------------------------------
    def refresh_state(self):
        e = self.engine
        t = theme.current()
        st = e.state()
        accs = self.db.accounts(enabled_only=True)
        live_n = sum(1 for a in accs if a["is_live"])
        self._tray_state = (st, live_n)
        self.tray.set_state(st, live_n)
        self.nav["live"].set_badge(live_n)
        col = {"ok": t.success, "live": t.live, "recording": t.live, "paused": t.warning, "offline": t.muted,
               "dnd": t.accent}.get(st, t.success)
        self.status_dot.setStyleSheet(f"background: {col}; border-radius: 4px;")
        self.rail_dot.setStyleSheet(f"background: {col}; border-radius: 5px;")
        self.rail_dot.setToolTip(tr(STATE_TEXT.get(st, "")))
        self.status_dot.setToolTip(tr(STATE_TEXT.get(st, "")))
        self.status_text.setText(tr(STATE_TEXT.get(st, "")))
        if st == "offline":
            sub = tr("TikTok is unreachable. Check your internet or VPN connection.")
        elif e.paused:
            sub = tr("No checks run until you resume.")
        else:
            last = max([a.get("last_live_ts") or 0 for a in accs] or [0])
            from ..logic import human_ago
            # short items joined with " · ": each is a whole unit of its own
            parts = [ntr("{n} account", "{n} accounts", len(accs))]
            if live_n:
                parts.append(tr("{live_n} live", live_n=live_n))  # i18n: how many watched accounts are live now, in a row of short facts
            if e.recorders:
                parts.append(tr("{count} recording", count=len(e.recorders)))  # i18n: how many recordings are running now, in a row of short facts
            if last:
                parts.append(tr("checked {ago}", ago=human_ago(time.time() - last)))  # i18n: {ago} is "5 min ago"
            sub = " · ".join(parts)
        self.status_sub.setText(sub)
        act = e.activity()
        self.doing.say((tr("{doing}  (+{n} more)", doing=act[0], n=len(act) - 1) if len(act) > 1 else act[0]) if act else "", bool(act))
        self.doing.setToolTip(chr(10).join(act))
        if self._rail:
            self.doing.hide()
        from .widgets import set_icon
        self._quick_labels()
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
                self.tray.icon.showMessage(APP_NAME, tr("Still watching in the menu bar. Click the icon for options.") if plat.IS_MAC
                                           else tr("Still watching in the tray. Right-click the icon for options."),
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
            r = QMessageBox.question(self, tr("Quit TT HostKit"),
                                     tr("Stop monitoring and quit? Active recordings will be finalised."))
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
