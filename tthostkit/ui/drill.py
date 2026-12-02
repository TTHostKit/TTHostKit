"""Drill-down on screen: a Details window for a row, opened from the row's ⋯ menu (or a right-click).

Any screen that knows which lives it is showing gives a `drill_scope()`; any table whose rows
stand for something that has detail behind it (a kind of gift, a size band, a highlight, a
battle) gives a `drill(row)`. The right-click menus pick both up by themselves, so a new list
gets drill-down by saying what its rows are, not by building menus."""
from __future__ import annotations

from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QTabWidget, QVBoxLayout, QWidget

from .. import APP_NAME, drill
from . import theme
from ..i18n import tr, ntr
from .. import i18n


def person_col(sec) -> int:
    """The column of a table that names the person its rows are about."""
    # the headings arrive translated (tthostkit/drill.py and the views build them with tr()), so the same texts are asked for here
    for name in (tr("From"), tr("Gifter"), tr("Viewer"), tr("Supporter"), tr("Who"), tr("First asked by"), tr("Side"), tr("Top gifter"), tr("Person"), tr("Name"), tr("Follower"), tr("Guest"), tr("Host")):
        if name in sec.headers:
            return sec.headers.index(name)
    return 0


def scope_of(widget) -> dict | None:
    """The lives the widget's screen is showing:
    {"lives": how many, "load": fn() -> the broadcasts with their events, "jump": fn(ts) or None}.

    Found by walking up from the widget to the first screen that has a drill_scope(). Asking is
    cheap (a menu asks every time it opens); the chat logs are only read by load()."""
    w = widget
    for _ in range(40):
        if w is None:
            return None
        fn = getattr(w, "drill_scope", None)
        if callable(fn):
            try:
                sc = fn()
            except Exception:  # noqa: BLE001 - a screen that cannot say is the same as one with no scope
                sc = None
            if sc and sc.get("lives"):
                return sc
        w = w.parentWidget() if isinstance(w, QWidget) else None
    return None


def one_live(b: dict, events: list[dict], jump: Callable[[float], None] | None = None) -> dict:
    """A scope of a single live whose events are already in memory."""
    import time
    end = time.time() if b.get("open") else (b.get("end") or b.get("start") or 0)
    bl = [{"start": b["start"], "end": end, "key": b.get("key") or "", "events": events, "account_id": b.get("account_id")}]
    return {"lives": 1, "load": lambda: bl, "jump": jump}


def lives_of(win, account_id: int | None) -> dict | None:
    """A scope of every saved live of one account, or of all watched accounts when account_id is None."""
    from .. import hostdata
    ids = [account_id] if account_id else [a["id"] for a in win.db.accounts()]
    n = sum(len(hostdata.grouped(win.db, i)[:400]) for i in ids)
    if not n:
        return None

    def load() -> list[dict]:
        out: list[dict] = []
        for i in ids:
            for b in hostdata.broadcasts(win.db, i, 400):
                out.append(dict(b, account_id=i))
        return out
    return {"lives": n, "load": load, "jump": jump_any(win, account_id, ids)}


def jump_any(win, account_id: int | None, ids: list[int] | None = None) -> Callable[[float], None] | None:
    """A 'play this moment' for scopes of many lives: opens the Replay of whichever live it was in."""
    ids = [account_id] if account_id else list(ids or [])
    if not ids:
        return None

    def go(ts: float) -> None:
        from .dive import broadcast_at
        from .replay import open_replay
        b = next((x for x in (broadcast_at(win, i, ts) for i in ids) if x is not None), None)
        if b is None:
            win.toast(tr("That live is no longer saved"))
            return
        open_replay(win, b).seek(max(0.0, ts - b["start"] - 3))
    return go


class DetailWindow(QWidget):
    """The detail behind one row: a summary line and a tab per table. Every table sorts, sizes,
    exports and has the person menu like any other, and a row with a time plays that moment."""

    def __init__(self, win, detail: drill.Detail, scope: dict):
        super().__init__(None, Qt.Window)
        self.win, self.scope = win, scope
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setObjectName("Root")
        t = theme.current()
        self.setStyleSheet(f"QWidget#Root {{ background: {t.bg}; }}")
        self.setWindowTitle(tr("{title} · Details - {app_name}", title=detail.title, app_name=APP_NAME))
        self.resize(720, 560)
        self.setMinimumSize(420, 320)
        from .pages.insights import fill, make_table
        from .tablelook import row_look
        from .widgets import SearchBox, flatten, label
        v = QVBoxLayout(self)
        v.setContentsMargins(14, 12, 14, 12)
        v.setSpacing(8)
        title = label(flatten(detail.title), "title")
        title.setTextFormat(Qt.PlainText)
        v.addWidget(title)
        v.addWidget(label(detail.summary, "small", wrap=True))
        jump = scope.get("jump")
        if jump:
            hint = tr("The arrow at the end of a row plays that moment. Click a heading to sort. The three dots at the end "
                      "of a row look someone up or export the list.")
        else:
            hint = tr("Click a heading to sort. The three dots at the end of a row look someone up or export the list.")
        self.search = SearchBox(tr("Filter these rows"))
        self.search.textChanged.connect(lambda _t: self._refill())
        v.addWidget(self.search)
        self.tabs = QTabWidget()
        v.addWidget(self.tabs, 1)
        v.addWidget(label(hint, "small", wrap=True))
        self._parts: list[tuple] = []
        for sec in detail.sections:
            if not sec.rows:
                continue
            host = QWidget()
            hv = QVBoxLayout(host)
            hv.setContentsMargins(0, 8, 0, 0)
            stretch = max(range(len(sec.headers)), key=lambda c: max((len(str(r[c])) for r in sec.rows[:60]), default=0))
            tb = make_table(sec.headers, stretch=stretch)
            tb.setProperty("exportName", f"{detail.title} {sec.title}")
            tb.setAccessibleName(sec.title)
            look = row_look(tb, kinds=dict(getattr(sec, "kinds", None) or {}))
            hv.addWidget(tb, 1)
            self.tabs.addTab(host, f"{sec.title} ({i18n.fmt_int(len(sec.rows))})")
            self._parts.append((sec, tb, {"shown": list(range(len(sec.rows)))}))
            if jump and sec.when:
                tb.on_double(lambda r, _c, sec=sec, tb=tb: self._play(sec, tb, r))
                look.row_ok = lambda r, sec=sec, tb=tb: self._when(sec, tb, tb.src(r)) is not None
                look.primary_tip = tr("Play this moment (Enter, or double-click the row)")
        self._fill, self._flatten = fill, flatten
        self._refill()
        if not self._parts:
            v.insertWidget(2, label(tr("Nothing was saved for this."), "muted"))
            self.tabs.hide()
            self.search.hide()
        QShortcut(QKeySequence("Esc"), self, activated=self.close)

    # -- used by the right-click menus of the tables in this window: drilling goes on from here
    def drill_scope(self) -> dict:
        return self.scope

    def open_supporter(self, user: dict) -> None:
        open_person(self.win, self, user)

    def _refill(self) -> None:
        q = self.search.text().strip().lower()
        for sec, tb, st in self._parts:
            keep = [i for i, r in enumerate(sec.rows) if not q or any(q in str(c).lower() for c in r)]
            st["shown"] = keep
            people = [sec.people[i] if i < len(sec.people) else None for i in keep] if sec.people else None
            self._fill(tb, [[self._flatten(str(c)) if isinstance(c, str) else c for c in sec.rows[i]] for i in keep],
                       people=people, page=self, person_col=self._person_col(sec), max_rows=400, fit=False)

    @staticmethod
    def _person_col(sec: drill.Section) -> int:
        return person_col(sec)

    def _when(self, sec: drill.Section, tb, row: int) -> float | None:
        """When the row (counted in the rows the filter left) happened; None when it has no time."""
        st = next((s for s_, t_, s in self._parts if t_ is tb), None)
        if st is None or not (0 <= row < len(st["shown"])):
            return None
        i = st["shown"][row]
        return (sec.when[i] or None) if i < len(sec.when) else None

    def _play(self, sec: drill.Section, tb, row: int) -> None:
        ts = self._when(sec, tb, row)
        if ts and self.scope.get("jump"):
            self.scope["jump"](ts)


def show(win, detail: drill.Detail | None, scope: dict | None) -> DetailWindow | None:
    """Open (and keep alive) a Details window."""
    if detail is None or scope is None:
        return None
    w = DetailWindow(win, detail, scope)
    keep = getattr(win, "_details", [])
    keep.append(w)
    win._details = keep
    w.destroyed.connect(lambda *_: keep.remove(w) if w in keep else None)
    w.show()
    w.raise_()
    w.activateWindow()
    return w


def open_person(win, widget, user: dict) -> DetailWindow | None:
    """What one person did in the lives the widget's screen is showing."""
    sc = scope_of(widget)
    if sc is None:
        return None
    return show(win, drill.person(sc["load"](), user), sc)


def person_label(widget) -> str:
    """The menu text for a person's details here, or '' when this screen has no lives in scope."""
    sc = scope_of(widget)
    if sc is None:
        return ""
    n = sc["lives"]
    return tr("Details: their gifts and comments in this live") if n == 1 else ntr(
        "Details: their gifts and comments across {n} live", "Details: their gifts and comments across {n} lives", n)


def open_row(win, view, row: int) -> DetailWindow | None:
    """The detail behind one row of a table that has said what its rows are (view.drill)."""
    fn = getattr(view, "drill", None)
    sc = scope_of(view)
    if not callable(fn) or sc is None or row < 0:
        return None
    try:
        detail = fn(row, sc["load"]())
    except Exception:  # noqa: BLE001 - a row with nothing behind it
        detail = None
    return show(win, detail, sc)


# -- saying what a table's rows are -------------------------------------------------------------
def rows_are_gift_types(table, names: list[str]) -> None:
    """Each row is one kind of gift: Details shows who sent it and every time."""
    table.drill = lambda r, bl: drill.gift_type(bl, names[r]) if 0 <= r < len(names) else None
    table.drill_label = tr("Details: who sent this gift")


def rows_are_gift_sizes(table, bands: list[tuple]) -> None:
    """Each row is a size band (label, low, high): Details lists the gifts in it."""
    table.drill = lambda r, bl: drill.gift_size(bl, bands[r][1], bands[r][2], bands[r][0]) if 0 <= r < len(bands) else None
    table.drill_label = tr("Details: the gifts of this size")


def rows_are_moments(table, moments: list[dict]) -> None:
    """Each row is a stretch of time {ts, dur, label}: Details shows everything that happened in it."""
    def one(r: int, bl: list[dict]):
        if not (0 <= r < len(moments)):
            return None
        m = moments[r]
        return drill.moment(bl, m["ts"], max(60, m.get("dur") or 0), m.get("label") or "")
    table.drill = one
    table.drill_label = tr("Details: everything in this moment")


def rows_are_battles(table, battles: list[dict]) -> None:
    table.drill = lambda r, bl: drill.battle(bl, battles[r]) if 0 <= r < len(battles) else None
    table.drill_label = tr("Details: sides, supporters and gifts")
