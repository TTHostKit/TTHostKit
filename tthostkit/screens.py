"""Screenshot mode (--screenshots DIR): renders every page, the main dialogs and the tray menu to PNG in
both themes, then quits. Used for visual QA.

The run is a list of steps. A step goes somewhere, then the runner waits until that place says it is ready
(its background reads have come back and stayed back for a moment) or a time limit passes, and only then
grabs it under the step's own name. Nothing is grabbed on a timer, so a slow machine makes the run longer,
never a picture of the wrong page under another page's name.

A screenshot run changes nothing that is kept: the settings object stops writing its file for the length of
the run (the theme is switched in memory only), the remembered sizes of panels are not saved, and the
first-run setup is never opened by itself (it is built here only to be photographed, and never finished)."""
from __future__ import annotations

import logging
import os
import time
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QTimer

from . import paths

log = logging.getLogger("tthostkit.screens")

DEMO = bool(os.environ.get("TTHOSTKIT_DEMO") or os.environ.get("TIKTOKWATCH_DEMO"))
# demo mode: no Browse (it would load real tiktok.com) and no live viewer (needs a real stream)
PAGES = [p for p in ["dashboard", "live", "browse", "accounts", "recordings", "activity", "insights", "search", "settings",
                     "logs", "about"] if not (DEMO and p == "browse")]
INSIGHT_TABS = ("supporters", "times", "gifts", "followers", "posts", "guests", "postscore", "postgrowth", "posttimes")

POLL_MS = 120        # how often a step is asked whether it is ready
SETTLE = 3           # it must say yes this many times running (a page that reads twice is not caught in between)
MIN_WAIT = 0.35      # seconds every step waits at least: one frame drawn, queued signals delivered
DIALOG_WAIT = 2.0    # a dialog reads what it shows on a thread of its own and has no flag to ask
TIMEOUT = 15.0       # seconds after which a step is grabbed as it is, and the log says so


# -- is a page ready? -----------------------------------------------------------------------------------
def _dashboard_ready(p) -> bool:
    return getattr(p, "data", True) is not None and not getattr(p, "_busy", False)


def _recordings_ready(p) -> bool:
    probing = getattr(getattr(p, "prober", None), "_pending", None)   # lengths and small pictures still being read
    return bool(getattr(p, "_scanned_once", True)) and not getattr(p, "_scanning", False) and not probing


def _insights_ready(p) -> bool:
    return getattr(p, "_reading", None) is None and getattr(p, "_summing", None) is None


def _lists_ready(p) -> bool:
    """A page that holds lives lists or other helpers with a worker thread: none of them is still reading."""
    try:
        from PySide6.QtWidgets import QWidget
        for w in p.findChildren(QWidget):
            t = getattr(w, "_worker", None)
            if t is not None and hasattr(t, "is_alive") and t.is_alive():
                return False
            if getattr(w, "_busy", False) is True or getattr(w, "_counting", False) is True:
                return False
    except RuntimeError:
        pass
    return True


READY: dict[str, Callable[[object], bool]] = {"dashboard": _dashboard_ready, "recordings": _recordings_ready,
                                              "insights": _insights_ready,
                                              "search": lambda p: not getattr(p, "_searching", False),
                                              "about": lambda p: not getattr(p, "_probing", False)}


def page_ready(win, key: str) -> bool:
    """Whether the page `key` has everything it reads in the background on show."""
    try:
        p = win.page(key)
        return bool(READY.get(key, lambda _p: True)(p)) and _lists_ready(p)
    except Exception:  # noqa: BLE001 - a page that cannot say is photographed after the time limit
        log.exception("asking %s whether it is ready", key)
        return False


# -- a demo run: the live viewer, filled without a network ---------------------------------------------
# (handle, name, what they wrote) and (handle, name, gift, how many, diamonds): made-up people only
DEMO_CHAT = [("mika.demo", "Mika", "that spin!! do it again"), ("leo.demo", "Leo", "first time here, hi from Lisbon"),
             ("maya.demo", "Maya Studio", "love this!!"), ("sam.demo", "Sam", "what song is this?"),
             ("ivy.demo", "Ivy", "requesting the shuffle one"), ("leo.demo", "Leo", "ok that was clean"),
             ("noor.demo", "Noor", "the lighting is so good today"), ("mika.demo", "Mika", "Q: how long did this one take to learn?")]
DEMO_GIFTS = [("ivy.demo", "Ivy", "Rose", 5, 5), ("noor.demo", "Noor", "Finger Heart", 2, 10), ("mika.demo", "Mika", "Perfume", 1, 20)]


def demo_picture(t):
    """A still to stand where the video would be: soft shapes in the theme's own colours, nobody's picture."""
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QColor, QImage, QLinearGradient, QPainter
    img = QImage(540, 960, QImage.Format_RGB32)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    g = QLinearGradient(0, 0, 540, 960)
    g.setColorAt(0.0, QColor(t.accent))
    g.setColorAt(1.0, QColor(t.accent2))
    p.fillRect(img.rect(), g)
    p.setPen(Qt.NoPen)
    for x, y, r, a in ((150, 260, 190, 40), (400, 520, 240, 30), (220, 800, 150, 36)):
        c = QColor("#FFFFFF")
        c.setAlpha(a)
        p.setBrush(c)
        p.drawEllipse(QPointF(x, y), r, r)
    p.end()
    return img


def fill_demo_viewer(v, t) -> None:
    """The live viewer as it looks in a busy room, from made-up people. Nothing is connected to and
    nothing is read from the network: a demo account has no room to join, so without this the picture
    was a viewer that said "connecting" for ever."""
    h = v.handle
    v._pending.clear()
    v.chat.clear()
    v.gifts.clear()
    v._on_event(h, "connected", {"room_id": "demo", "title": "Q&A + dance requests", "stream_url": "", "viewers": 1284})
    v.video.image = demo_picture(t)
    v.video.set_message("")
    for handle, name, text in DEMO_CHAT:
        v._on_event(h, "comment", {"user": {"id": handle, "handle": handle, "nickname": name}, "text": text})
    for handle, name, gift, count, diamonds in DEMO_GIFTS:
        v._on_event(h, "gift", {"user": {"id": handle, "handle": handle, "nickname": name}, "gift": gift, "count": count, "diamonds": diamonds})
    top = [{"id": handle, "handle": handle, "nickname": name, "score": diamonds * 12} for handle, name, _g, _c, diamonds in reversed(DEMO_GIFTS)]
    v._on_event(h, "stats", {"viewers": 1284, "peak": 1402, "total_viewers": 9630, "comments": 2148, "gifts": 86, "diamonds": 1935,
                             "follows": 212, "likes": 48200, "gifters_n": 31, "top_viewers": top, "guests": []})
    v._flush_chat()


class Step:
    """One picture: where to go, how to know it is ready, what to grab and what to tidy afterwards."""

    def __init__(self, name: str, go: Callable[[], object], ready: Callable[[], bool] | None = None,
                 after: Callable[[], None] | None = None, timeout: float = TIMEOUT, grab: bool = True, min_wait: float = MIN_WAIT):
        self.name, self.go, self.ready, self.after, self.timeout, self.grab = name, go, ready, after, timeout, grab
        self.min_wait = min_wait   # seconds to wait at least (a dialog that reads on a thread of its own gets longer)
        self.target = None   # the widget to grab (None: the main window), given back by go()


class ScreenshotRunner:
    def __init__(self, app, win, out: Path, wait: int):
        self.app = app
        self.win = win
        self.out = Path(out)
        self.wait = wait
        self.steps: list[Step] = []
        self.saved: list[str] = []
        self.late: list[str] = []      # steps that were grabbed at the time limit
        self._step: Step | None = None
        self._began = 0.0
        self._yes = 0
        self._timer = QTimer()
        self._timer.setInterval(POLL_MS)
        self._timer.timeout.connect(self._poll)
        self._undo: list[Callable[[], None]] = []
        self._keep: list = []          # dialogs built for a picture, kept until the run ends

    # -- nothing that is kept is changed ------------------------------------------------------------
    def _protect(self) -> None:
        """For the length of the run the settings are changed in memory only, and panel sizes are not saved."""
        s = self.win.settings
        if "save" not in vars(s):
            s.save = lambda: None                       # the theme is switched without writing settings.json
            self._undo.append(lambda: vars(s).pop("save", None))
        s.mark_setup_done = lambda *a, **k: None        # a setup dialog built for its picture marks nothing
        self._undo.append(lambda: vars(s).pop("mark_setup_done", None))
        engine = getattr(self.win, "engine", None)
        if DEMO and engine is not None:
            engine.connect_live = lambda *_a, **_k: None    # a demo account has no room: nothing is ever dialled
            self._undo.append(lambda: vars(engine).pop("connect_live", None))
        from .ui import widgets
        old = widgets.save_ui_state
        widgets.save_ui_state = lambda: None
        self._undo.append(lambda: setattr(widgets, "save_ui_state", old))

    # -- the list of pictures -----------------------------------------------------------------------
    def plan(self) -> list[Step]:
        win = self.win
        steps: list[Step] = []
        for th in ("dark", "light"):
            steps.append(Step(f"{th}_theme", lambda th=th: win.settings.set("general.theme", th), grab=False))
            for p in PAGES:
                ready = (lambda: page_ready(win, "live") and self._demo_viewer()) if DEMO and p == "live" else (lambda p=p: page_ready(win, p))
                steps.append(Step(f"{th}_{p}", lambda p=p: win.go(p), ready))
            steps += self._more(th)
        steps.append(Step("viewer", self._viewer, grab=False, timeout=40.0))
        steps.append(Step("tray_menu", self._tray_open, after=self._tray_close))
        return steps

    def _more(self, th: str) -> list[Step]:
        win = self.win
        out: list[Step] = []

        def settings_row(sid: str | None, find: str = "") -> None:
            from .settings_schema import SCHEMA
            win.go("settings")
            sp = win.page("settings")
            sp.nav.setCurrentRow(0 if sid is None else [s.id for s in SCHEMA].index(sid) + 1)   # row 0 is "Essentials"
            if find:
                from PySide6.QtWidgets import QScrollArea, QWidget
                hit = next((w for w in sp.findChildren(QWidget) if type(w).__name__ == find and w.isVisibleTo(sp)), None)
                if hit is not None:
                    for sa in sp.findChildren(QScrollArea):
                        if sa.isAncestorOf(hit):
                            sa.ensureWidgetVisible(hit, 0, 40)
        out.append(Step(f"{th}_settings_essentials", lambda: settings_row(None), lambda: page_ready(win, "settings")))
        out.append(Step(f"{th}_settings_general", lambda: settings_row("general"), lambda: page_ready(win, "settings")))   # the Language list
        out.append(Step(f"{th}_settings_notifications", lambda: settings_row("notify"), lambda: page_ready(win, "settings")))
        out.append(Step(f"{th}_settings_phone_team", lambda: settings_row("phone", "TeamPanel"), lambda: page_ready(win, "settings")))

        def account_tab(key: str) -> None:
            win.go("accounts")
            win.page("accounts").open_library(key)
        for key in ("posts", "followers", "chat"):
            out.append(Step(f"{th}_accounts_{key}", lambda key=key: account_tab(key), lambda: page_ready(win, "accounts")))
        out.append(Step(f"{th}_accounts_back", lambda: account_tab("overview"), grab=False))

        def recordings_status() -> None:
            win.go("recordings")
            page = win.page("recordings")
            if hasattr(page, "_show_tab"):
                page._show_tab("status")
        out.append(Step(f"{th}_recordings_status", recordings_status, lambda: page_ready(win, "recordings"),
                        after=lambda: win.page("recordings")._show_tab("list") if hasattr(win.page("recordings"), "_show_tab") else None))

        def insight(key: str, bottom: bool = False) -> None:
            win.go("insights")
            ip = win.page("insights")
            ip.tab.set(key)
            ip.scroll_top()
            ip.refresh(force=True)
            if bottom:
                from PySide6.QtWidgets import QScrollArea
                sa = ip.findChild(QScrollArea)
                if sa is not None:
                    self.app.processEvents()
                    sa.verticalScrollBar().setValue(sa.verticalScrollBar().maximum())

        def insight_keys() -> list[str]:
            try:
                return list(getattr(win.page("insights").tab, "buttons", {}) or {})
            except Exception:  # noqa: BLE001
                return []
        ready = lambda: page_ready(win, "insights")  # noqa: E731
        known = insight_keys()
        for key in [k for k in known if k.startswith("sum:")]:              # the summary of each lens, when the app has them
            out.append(Step(f"{th}_insights_summary_{key[4:]}", lambda key=key: insight(key), ready))
        for key in ([k for k in known if not k.startswith("sum:")] or INSIGHT_TABS):   # every view the app has
            out.append(Step(f"{th}_insights_{key}", lambda key=key: insight(key), ready))
        if not known or "broadcasts" in known:
            out.append(Step(f"{th}_insights_lower", lambda: insight("broadcasts", bottom=True), ready))

        # dialogs: built to be photographed, never shown as windows and never finished
        out.append(Step(f"{th}_dialog_first_run", self._first_run, after=self._drop_dialogs))
        for name, make in (("before_you_go_live", self._checklist), ("clip_maker", self._clip), ("report", self._report)):
            out.append(Step(f"{th}_dialog_{name}", make, self._dialogs_ready, after=self._drop_dialogs, min_wait=DIALOG_WAIT))
        return out + self._docs(th)

    # -- what the documents show that is neither a page nor one of the dialogs above -----------------
    def _docs(self, th: str) -> list[Step]:
        """A past live (its list, its tabs, Replay), the windows opened from a row, the co-pilot and
        presentation mode. Nothing here is shown as a window of its own, and nothing is played."""
        win = self.win
        a, b = self._past_live()
        if not b:
            return []
        live = lambda: win.page("live")  # noqa: E731
        ready = lambda: page_ready(win, "live")  # noqa: E731

        def past(tab: str = "") -> None:
            win.go("live")
            live().open_past(a["id"], b["key"] if tab else None, tab or "replay")

        def replay(tab: str = "chat", hover: bool = False) -> None:
            if live().pane is None or live().pane.view is None:
                past("replay")
            view = live().pane.view
            view.show_tab("replay")
            p = view.replay
            p.rtabs.setCurrentIndex(p._tab_keys.index(tab))
            p.seek(p.total * 0.45)
            p._sync_list(force=True)             # the chat at that moment (nothing plays, so no tick brings it there)
            tl = p.timeline                     # as with the pointer over a mark: its caption above the bar
            tl._hover = min(tl.marks, key=lambda m: abs(m["pos"] - p.total * 0.6), default=None) if hover else None
            tl._hover_x = tl._x(tl._hover["pos"]) if tl._hover else None
            tl.update()

        def leave() -> None:                     # back to the live viewer, where the next theme expects the page
            live().pane.back()
            live().select(a["id"], "watch")
        out = [Step(f"{th}_live_past", past, ready),
               Step(f"{th}_pastlive_stats", lambda: past("stats"), ready),
               Step(f"{th}_pastlive_people", lambda: past("people"), ready),
               Step(f"{th}_replay", replay, ready, min_wait=DIALOG_WAIT),
               Step(f"{th}_replay_timeline", lambda: replay(hover=True), ready),
               Step(f"{th}_replay_gifters", lambda: replay("gifters"), ready),
               Step(f"{th}_replay_whole", lambda: replay("whole"), ready, after=leave, min_wait=DIALOG_WAIT)]
        for name, make in (("jump", self._jump), ("details", self._details), ("gifter_profile", self._gifter),
                           ("supporter", self._supporter), ("manage_data", self._data), ("copilot", self._copilot),
                           ("copilot_tools", lambda: self._copilot("giveaway"))):
            out.append(Step(f"{th}_dialog_{name}", make, self._dialogs_ready, after=self._drop_dialogs, min_wait=DIALOG_WAIT))

        def present() -> None:
            from .ui import capture
            win.go("insights")
            ip = win.page("insights")
            ip.tab.set("broadcasts")
            ip.scroll_top()
            ip.refresh(force=True)
            capture.presentation(win).enter()
            toast = getattr(win, "_toast", None)
            if toast is not None:
                toast.hide()                     # the "Esc to leave" note would cover part of the page

        def present_over() -> None:
            from .ui import capture
            capture.presentation(win).leave()
        out.append(Step(f"{th}_presentation", present, lambda: page_ready(win, "insights"), after=present_over, min_wait=DIALOG_WAIT))
        return out

    def _top_gifter(self) -> tuple[dict | None, dict | None, list[dict], dict | None]:
        """(account, past live, its events, who gave most in it): the person the windows below are about."""
        from . import hostdata
        a, b = self._past_live()
        if not b:
            return None, None, [], None
        events = hostdata.load_broadcast(b)[1]
        gave: dict[str, list] = {}
        for e in events:
            u = e.get("user") or {}
            if e.get("t") == "gift" and u.get("id"):
                gave.setdefault(str(u["id"]), [0, u])[0] += int(e.get("diamonds") or 0)
        return a, b, events, max(gave.values(), key=lambda x: x[0], default=[0, None])[1]

    def _jump(self):
        from .ui.dive import Palette
        return self._hold(Palette(self.win))

    def _details(self):
        from . import drill
        from .ui import drill as drill_ui
        _a, b, events, who = self._top_gifter()
        if not who:
            return None
        scope = drill_ui.one_live(b, events)
        return self._hold(drill_ui.DetailWindow(self.win, drill.person(scope["load"](), who), scope))

    def _gifter(self):
        from .ui.gifter import GifterWindow
        a, _b, _e, who = self._top_gifter()
        return self._hold(GifterWindow(self.win, a, who)) if who else None

    def _supporter(self):
        a, _b, _e, who = self._top_gifter()
        if not who:
            return None
        ip = self.win.page("insights")
        return self._hold(ip.hosttools.SupporterDialog(ip, a, who, ip._hb(a["id"])))

    def _data(self):
        from .ui.datamgr import DataDialog
        return self._hold(DataDialog(self.win))

    def _copilot(self, tab: str = ""):
        from PySide6.QtCore import Qt
        from .ui.copilot import CoPilotWindow
        a = self._account()
        if not a:
            return None
        w = self._hold(CoPilotWindow(self.win, a["handle"]))
        w.setAttribute(Qt.WA_DontShowOnScreen, True)     # it draws its lists only while it counts as on show
        w.show()
        if DEMO:
            known = [{"id": k, "handle": "", "nickname": v.get("nickname")} for k, v in list(w.pilot.known.items())[:3]]
            said = [(u, text) for u, (_h, _n, text) in zip(known, DEMO_CHAT)]
            said += [({"id": h, "handle": h, "nickname": n}, text) for h, n, text in DEMO_CHAT]
            for u, text in said:
                w._on_event(a["handle"], "comment", {"user": u, "text": text})
            for h, n, gift, count, diamonds in DEMO_GIFTS:
                w._on_event(a["handle"], "gift", {"user": {"id": h, "handle": h, "nickname": n}, "gift": gift, "count": count, "diamonds": diamonds})
        if tab:
            w.show_tab(tab)
        w._dirty = True
        w._render()
        return w

    # -- dialogs ------------------------------------------------------------------------------------
    def _hold(self, d):
        self._keep.append(d)
        d.ensurePolished()
        return d

    def _dialogs_ready(self) -> bool:
        return all(_lists_ready(d) for d in self._keep)

    def _drop_dialogs(self) -> None:
        for d in self._keep:
            try:
                pairing = getattr(d, "pairing", None)
                if pairing is not None and hasattr(pairing, "shutdown"):
                    pairing.shutdown()
                d.setParent(None)
                d.deleteLater()            # never done(): nothing is accepted, rejected or remembered
            except RuntimeError:
                pass
        self._keep = []

    def _first_run(self):
        from .ui import firstrun
        return self._hold(firstrun.SetupDialog(self.win))

    def _account(self) -> dict | None:
        accs = self.win.db.accounts()
        return accs[0] if accs else None

    def _past_live(self) -> tuple[dict | None, dict | None]:
        from . import hostdata
        for a in self.win.db.accounts():
            for b in hostdata.grouped(self.win.db, a["id"]):
                if not b.get("open"):
                    return a, b
        return None, None

    def _checklist(self):
        from .ui.livetools import ChecklistDialog
        a = self._account()
        return self._hold(ChecklistDialog(self.win, a["id"] if a else None))

    def _clip(self):
        from .ui.livetools import ClipDialog
        _a, b = self._past_live()
        return self._hold(ClipDialog(self.win, b, round((b["end"] - b["start"]) * 0.3), None)) if b else None   # well inside a recording, if there is one

    def _report(self):
        from .ui.share import ReportDialog
        a, b = self._past_live()
        return self._hold(ReportDialog(self.win, a, b)) if b else None

    # -- running ------------------------------------------------------------------------------------
    def start(self):
        self.out.mkdir(parents=True, exist_ok=True)
        self._protect()
        self.orig_theme = self.win.settings.get("general.theme")
        try:                                  # TTHOSTKIT_SHOT_SIZE=1040x650 checks another window size
            sw, sh = (int(x) for x in (paths.env("SHOT_SIZE") or "1400x900").lower().split("x"))
        except ValueError:
            sw, sh = 1400, 900
        self.win.resize(sw, sh)
        self.win.show_window()
        self.steps = self.plan()
        QTimer.singleShot(max(1500, self.wait * 1000), self._next)

    def _next(self) -> None:
        if not self.steps:
            self._done()
            return
        st = self._step = self.steps.pop(0)
        self._began, self._yes = time.monotonic(), 0
        try:
            st.target = st.go()
        except Exception:  # noqa: BLE001 - one picture that cannot be set up must not end the run
            log.exception("screenshot step %s could not be set up", st.name)
            st.grab = False
        self._timer.start()

    def _poll(self) -> None:
        st = self._step
        if st is None:
            self._timer.stop()
            return
        waited = time.monotonic() - self._began
        try:
            ok = st.ready() if st.ready is not None else True
        except Exception:  # noqa: BLE001
            log.exception("screenshot step %s: asking whether it is ready", st.name)
            ok = False
        self._yes = self._yes + 1 if ok else 0
        late = waited >= st.timeout
        if not late and (waited < st.min_wait or self._yes < SETTLE):
            return
        self._timer.stop()
        self._step = None
        if late and not ok:
            self.late.append(st.name)
            log.warning("screenshot step %s was not ready after %.0f s: grabbed as it is", st.name, st.timeout)
        if st.grab:
            self._grab(st)
        if st.after is not None:
            try:
                st.after()
            except Exception:  # noqa: BLE001
                log.exception("screenshot step %s: tidying up", st.name)
        QTimer.singleShot(0, self._next)

    def _grab(self, st: Step) -> None:
        from PySide6.QtWidgets import QWidget
        self.app.processEvents()
        w = st.target if isinstance(st.target, QWidget) else self.win
        if st.target is None and st.name.startswith(("dark_dialog_", "light_dialog_")):
            log.info("screenshot %s: nothing to show in this data, skipped", st.name)
            return
        path = self.out / f"{st.name}.png"
        try:
            ok = w.grab().save(str(path))
        except RuntimeError:
            ok = False
        if ok:
            self.saved.append(st.name)
            log.info("grab %s: %s", st.name, type(self.win.stack.currentWidget()).__name__ if w is self.win else type(w).__name__)
            print("saved", path, flush=True)
        else:
            log.warning("screenshot %s could not be saved", st.name)

    # -- the live viewer and the tray menu -----------------------------------------------------------
    def _demo_viewer(self) -> bool:
        """In a demo run: the viewer the Live page opened is filled (again after a change of theme, whose
        colours the chat lines carry). False until the page has opened it."""
        v = self.win.page("live").viewer
        if v is None:
            return False
        from .ui import theme
        t = theme.current()
        if getattr(v, "_demo_filled", None) != t.name:
            fill_demo_viewer(v, t)
            v._demo_filled = t.name
        return True

    def _viewer(self) -> None:
        """With a real live on (never in a demo run): the viewer after it has had time to connect, on three tabs."""
        if DEMO or not self.win.engine._started:
            return
        live = [a for a in self.win.db.accounts() if a["is_live"]]
        if not live:
            print("no live account for viewer screenshot", flush=True)
            return
        win = self.win
        win.watch(live[0]["handle"])

        def viewer():
            return win.page("live").viewer

        def tab(i: int) -> None:
            v = viewer()
            if v is not None:
                v.tabs.setCurrentIndex(i)
        began = time.monotonic()
        connected = lambda: time.monotonic() - began > 25 or bool(getattr(getattr(viewer(), "live_pill", None), "text", lambda: "")().endswith("LIVE"))  # noqa: E731
        more = [Step("viewer_chat", lambda: None, connected, timeout=30.0),
                Step("viewer_stats", lambda: tab(4)), Step("viewer_topviewers", lambda: tab(2))]
        self.steps[0:0] = more

    def _tray_open(self):
        m = self.win.tray.menu
        self.win.tray.rebuild()
        m.adjustSize()
        m.popup(self.win.mapToGlobal(self.win.rect().center()))
        return m

    def _tray_close(self) -> None:
        self.win.tray.menu.hide()

    def _done(self) -> None:
        self._timer.stop()
        self._drop_dialogs()
        # (the settings stay unwritten to the very end: closing the app must not save what this run changed)
        if self.late:
            print("not ready in time:", ", ".join(self.late), flush=True)
        print(f"screenshots: {len(self.saved)} saved", flush=True)
        self.win.settings.set("general.confirm_quit", False)   # in memory, like every change of this run: quitting asks nothing
        self.win.quit_app()
