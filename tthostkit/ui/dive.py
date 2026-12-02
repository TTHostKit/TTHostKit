"""Dive in from anywhere: one right-click menu each for an account, a past live and an activity
event, and the Ctrl+K "jump to anything" search. Every list in the app uses these, so the same
thing always offers the same ways in."""
from __future__ import annotations

import json
import time
import webbrowser
from typing import Callable

from PySide6.QtCore import QPoint, QSize, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QDialog, QLineEdit, QListWidget, QListWidgetItem, QMenu, QVBoxLayout, QWidget

from .. import hostdata
from ..logic import who
from . import icons, theme
from .people import as_person, build_menu as person_build, profile_url
from ..i18n import tr, N_
from .. import i18n


def _act(m: QMenu, icon: str, text: str, fn: Callable[[], None], enabled: bool = True):
    a = m.addAction(icons.icon(icon, theme.current().text2, 16), text, fn)
    a.setEnabled(enabled)
    return a


def _title(m: QMenu, text: str) -> None:
    a = m.addAction(text)
    a.setEnabled(False)


# -- accounts ------------------------------------------------------------------------
def goto_account(win, account_id: int, section: str | None = None) -> None:
    win.show_window()
    win.go("accounts")
    page = win.page("accounts")
    page.select(account_id)
    if section and section in page.section.buttons:
        page.section.buttons[section].click()


def goto_live(win, account_id: int, key: str | None = None, tab: str = "replay") -> None:
    win.show_window()
    win.go("live")
    win.page("live").open_past(account_id, key, tab)


def goto_insights(win, account_id: int, tab: str = "broadcasts") -> None:
    win.show_window()
    win.go("insights")
    page = win.page("insights")
    page.refresh(force=True)
    i = page.acc.findData(account_id)
    if i >= 0:
        page.acc.setCurrentIndex(i)
    if tab in page.tab.buttons:
        page.tab.go(tab)


def account_build(win, parent, acc: dict | None) -> QMenu | None:
    if not acc:
        return None
    acc = win.db.account(acc["id"]) or acc
    aid, handle, live = acc["id"], acc["handle"], bool(acc["is_live"])
    eng = win.engine
    m = QMenu(parent)
    name = who(acc.get("nickname"), handle)
    _title(m, tr("{name}  · LIVE", name=name) if live else name)  # i18n: the title of a menu: the account, and that it is live now
    if live:
        _act(m, "play", tr("Watch live"), lambda: win.watch(handle))
        rec = handle in eng.recorders
        _act(m, "video", tr("Stop recording") if rec else tr("Record this live"), lambda: eng.toggle_recording(handle))
    _act(m, "clock", tr("Past lives and replays"), lambda: goto_live(win, aid))
    m.addSeparator()
    _act(m, "users", tr("Account details"), lambda: goto_account(win, aid, "overview"))
    _act(m, "film", tr("Posts and stories"), lambda: goto_account(win, aid, "posts"))
    _act(m, "user-plus", tr("Followers"), lambda: goto_account(win, aid, "followers"))
    _act(m, "trending-up", tr("Analytics"), lambda: goto_insights(win, aid, "overview"))
    _act(m, "gift", tr("Gift analysis"), lambda: goto_insights(win, aid, "gifts"))
    m.addSeparator()
    _act(m, "user", tr("View profile"), lambda: win.browse(handle))
    _act(m, "external-link", tr("Open profile in web browser"), lambda: webbrowser.open(profile_url(handle)))
    _act(m, "copy", tr("Copy @username"),
         lambda: (QGuiApplication.clipboard().setText("@" + handle), win.toast(tr("Username copied"))))
    m.addSeparator()
    _act(m, "refresh-cw", tr("Check now"), lambda: (eng.check_now(aid), win.toast(tr("Checking @{handle}…", handle=handle))))
    on = bool(acc["enabled"])

    def flip() -> None:
        win.db.update_account(aid, enabled=0 if on else 1)
        eng.accounts_changed.emit()
        win.toast(tr("@{handle}: monitoring paused", handle=handle) if on else tr("@{handle}: monitoring resumed", handle=handle))

    _act(m, "pause" if on else "play", tr("Pause monitoring") if on else tr("Resume monitoring"), flip)
    from ..logic import pinned_ids, set_pinned
    pinned = aid in pinned_ids(win.db)
    _act(m, "pin-off" if pinned else "pin", tr("Unpin") if pinned else tr("Pin to the top of every list"),
         lambda: (set_pinned(win.db, aid, not pinned), eng.accounts_changed.emit()))
    return m


def account_menu(win, parent, acc: dict | None, gpos: QPoint) -> None:
    m = account_build(win, parent, acc)
    if m is not None:
        m.exec(gpos)


# -- past lives ------------------------------------------------------------------------
def broadcast_build(win, parent, b: dict | None) -> QMenu | None:
    if not b or not b.get("account_id"):
        return None
    aid, key = b["account_id"], b["key"]
    m = QMenu(parent)
    _title(m, tr("Live of {date}", date=i18n.fmt_date(b["start"], "full_datetime")))
    _act(m, "play", tr("Replay with chat and gifts"), lambda: goto_live(win, aid, key, "replay"))
    _act(m, "trending-up", tr("Numbers and minute-by-minute"), lambda: goto_live(win, aid, key, "stats"))
    _act(m, "gift", tr("Gifts and gifters"), lambda: goto_live(win, aid, key, "gifts"))
    _act(m, "users", tr("People: chatters, guests, followers"), lambda: goto_live(win, aid, key, "people"))
    m.addSeparator()

    def popout() -> None:
        from .replay import open_replay
        open_replay(win, b)

    _act(m, "external-link", tr("Replay in its own window"), popout)
    _act(m, "download", tr("Report, clips and exports (Analytics)"), lambda: goto_insights(win, aid, "broadcasts"))
    from .. import replay as rp
    from ..recorder import safe_name
    end = time.time() if b.get("open") else b.get("end") or b["start"]
    recs = rp.find_recordings(win.engine.dp.recordings / safe_name(b.get("handle") or "x"), b["start"], end,
                              b.get("recordings", []))
    _act(m, "folder-open", tr("Show the recording in its folder"), lambda: win.reveal(recs[0]["path"]), bool(recs))
    return m


def broadcast_menu(win, parent, b: dict | None, gpos: QPoint) -> None:
    m = broadcast_build(win, parent, b)
    if m is not None:
        m.exec(gpos)


def broadcast_at(win, account_id: int, ts: float) -> dict | None:
    """The saved live of an account that was on at this time."""
    for b in hostdata.grouped(win.db, account_id):
        end = time.time() if b["open"] else b["end"]
        if b["start"] - 120 <= ts <= end + 120:
            return b
    return None


# -- activity events -----------------------------------------------------------------------
LIVE_KINDS = {"live_start", "live_end", "guest_join", "guest_watched", "audience_spotted", "chat_keyword",
              "recording_start", "recording_done"}


def event_data(ev: dict) -> dict:
    d = ev.get("data")
    if isinstance(d, dict):
        return d
    try:
        d = json.loads(d or "{}")
    except (TypeError, ValueError):
        d = {}
    return d if isinstance(d, dict) else {}


def event_person(ev: dict) -> dict | None:
    """The viewer or guest an event is about, when it is about one."""
    d = event_data(ev)
    u = d.get("user") if isinstance(d.get("user"), dict) else None
    if u is None and ev.get("kind") in ("guest_join", "guest_watched") and (d.get("handle") or d.get("id")):
        u = d
    return as_person(u)


def event_build(win, parent, ev: dict | None) -> QMenu | None:
    if not ev:
        return None
    m = QMenu(parent)
    d = event_data(ev)
    kind = ev.get("kind") or ""
    aid = ev.get("account_id")
    acc = win.db.account(aid) if aid else (win.db.account(handle=ev["handle"]) if ev.get("handle") else None)
    _title(m, (ev.get("title") or tr("Event"))[:60])
    if acc and kind in LIVE_KINDS:
        if acc["is_live"]:
            _act(m, "play", tr("Watch the live now"), lambda: win.watch(acc["handle"]))
        b = broadcast_at(win, acc["id"], ev.get("ts") or 0)
        if b is not None:
            pos = max(0.0, (ev.get("ts") or b["start"]) - b["start"])

            def at_moment() -> None:
                goto_live(win, acc["id"], b["key"], "replay")
                view = win.page("live").pane.view if win.page("live").pane else None
                if view is not None:
                    view.jump(pos)

            _act(m, "clock", tr("Replay this moment of the live"), at_moment)
            _act(m, "gift", tr("This live's gifts and people"), lambda: goto_live(win, acc["id"], b["key"], "gifts"))
    if kind in ("new_post", "new_story", "download_done", "post_takeoff") and d.get("post_id"):
        row = win.db.one("SELECT * FROM posts WHERE id=?", (d["post_id"],))
        if row is not None:
            _act(m, "film", tr("Open the post"), lambda: win.open_post(dict(row)))
    if d.get("file"):
        _act(m, "video", tr("Open the file"), lambda: win.open_path(d["file"]))
        _act(m, "folder-open", tr("Show in folder"), lambda: win.reveal(d["file"]))
    if ev.get("url"):
        _act(m, "external-link", tr("Open the link"), lambda: win.open_url(ev["url"]))
    _act(m, "copy", tr("Copy the text"),
         lambda: (QGuiApplication.clipboard().setText(f"{ev.get('title') or ''}\n{ev.get('body') or ''}".strip()),
                  win.toast(tr("Copied"))))
    person = event_person(ev)
    if person is not None:
        sub = person_build(win, m, person)
        if sub is not None:
            sub.setTitle(tr("The person: {name}", name=person["nickname"] or "@" + person["handle"] or tr("viewer")))
            sub.setIcon(icons.icon("user", theme.current().text2, 16))
            m.addSeparator()
            m.addMenu(sub)
    if acc:
        sub = account_build(win, m, acc)
        if sub is not None:
            sub.setTitle(tr("The account: @{handle}", handle=acc["handle"]))
            sub.setIcon(icons.icon("users", theme.current().text2, 16))
            if person is None:
                m.addSeparator()
            m.addMenu(sub)
    return m


def event_menu(win, parent, ev: dict | None, gpos: QPoint) -> None:
    m = event_build(win, parent, ev)
    if m is not None:
        m.exec(gpos)


def on_right_click(widget: QWidget, show: Callable[[QPoint], None]) -> None:
    """Give a row widget a right-click menu; `show(global_pos)` opens it."""
    widget.setContextMenuPolicy(Qt.CustomContextMenu)
    widget.customContextMenuRequested.connect(lambda pos: show(widget.mapToGlobal(pos)))


# -- Ctrl+K: jump to anything ------------------------------------------------------------------
PAGES = [("dashboard", N_("Dashboard"), "dashboard"), ("live", N_("Live and past lives"), "radio"),
         ("browse", N_("Browse TikTok"), "compass"),
         ("accounts", N_("Accounts"), "users"), ("recordings", N_("Recordings of every account"), "video"),
         ("activity", N_("Activity"), "activity"), ("insights", N_("Analytics"), "trending-up"),
         ("search", N_("Search comments, gifts and people"), "search"),
         ("settings", N_("Settings"), "settings"), ("logs", N_("Logs"), "list"), ("about", N_("About and updates"), "info")]


class Palette(QDialog):
    """Type a few letters to jump to an account, a viewer, a page or an action.
    Enter opens it; right-click (or the Menu key) shows every way in."""

    def __init__(self, win):
        super().__init__(win, Qt.Popup | Qt.FramelessWindowHint)
        self.win = win
        t = theme.current()
        self.setStyleSheet(
            f"QDialog {{ background: {t.surface}; border: 1px solid {t.border_strong}; border-radius: 14px; }}"
            f"QLineEdit {{ border: none; background: transparent; font-size: 17px; padding: 14px 16px; color: {t.text}; }}"
            f"QListWidget {{ border: none; border-top: 1px solid {t.border}; background: transparent; padding: 6px; }}"
            f"QListWidget::item {{ padding: 8px 10px; border-radius: 8px; color: {t.text}; }}"
            f"QListWidget::item:selected {{ background: {t.accent_soft}; }}")
        v = QVBoxLayout(self)
        v.setContentsMargins(1, 1, 1, 1)
        v.setSpacing(0)
        self.edit = QLineEdit()
        self.edit.setPlaceholderText(tr("Jump to an account, a viewer, a page or an action…"))
        self.edit.textChanged.connect(self.fill)
        v.addWidget(self.edit)
        self.list = QListWidget()
        self.list.setProperty("noExport", True)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setIconSize(QSize(24, 24))
        self.list.itemActivated.connect(self._run)
        self.list.itemClicked.connect(self._run)
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._menu)
        v.addWidget(self.list)
        self.resize(620, 440)
        self.fill("")

    def entries(self, q: str) -> list[dict]:
        win, db = self.win, self.win.db
        q = q.strip().lower().lstrip("@")
        out: list[dict] = []
        for a in db.accounts():
            if not q or q in a["handle"].lower() or q in (a.get("nickname") or "").lower():
                live = bool(a["is_live"])
                out.append({"icon": "radio" if live else "user", "kind": "account", "acc": a,
                            "text": who(a.get("nickname"), a["handle"]),
                            "hint": tr("live now · watch") if live else tr("account · past lives"),
                            "run": (lambda a=a: win.watch(a["handle"])) if live else (lambda a=a: goto_live(win, a["id"])),
                            "rank": 0 if live else 1})
        hidden = getattr(win, "page_hidden", lambda _k: False)  # pages switched off under "Hide what I don't use"
        for key, text, icon in PAGES:
            if hidden(key):
                continue
            shown = tr(text)  # found by its name in the language in use, and by its English name too
            if not q or q in shown.lower() or q in text.lower() or q in key:
                # i18n: in the Ctrl+K list, after the name of a page of the app: what kind of thing the line is
                out.append({"icon": icon, "kind": "page", "text": shown, "hint": tr("page"), "run": lambda k=key: win.go(k), "rank": 3})
        actions = [(tr("Check every account now"), "refresh-cw", lambda: (win.engine.check_now(), win.toast(tr("Checking all accounts…")))),
                   (tr("Add an account"), "user-plus", lambda: (win.go("accounts"), win.page("accounts").add_dialog())),
                   (tr("Resume monitoring") if win.engine.paused else tr("Pause monitoring"), "pause",
                    lambda: win.engine.set_paused(not win.engine.paused)),
                   (tr("Open the data folder"), "folder-open", lambda: win.open_path(win.engine.dp.root)),
                   (tr("Manage data: clean up old recordings, chats and more"), "trash", lambda: win.open_data_manager())]
        for text, icon, fn in actions:
            if not q or q in text.lower():
                # i18n: in the Ctrl+K list, after something the app can do ("Add an account"): what kind of thing the line is
                out.append({"icon": icon, "kind": "action", "text": text, "hint": tr("action"), "run": fn, "rank": 4})
        if len(q) >= 2:  # viewers seen in any live
            watched = {a["handle"].lower() for a in db.accounts()}
            for r in db.q("SELECT user_id, handle, nickname FROM users_cache WHERE handle LIKE ? OR nickname LIKE ? "
                          "ORDER BY last_seen DESC LIMIT 25", (f"%{q}%", f"%{q}%")):
                if not r["handle"] or r["handle"].lower() in watched:
                    continue
                u = {"id": r["user_id"], "handle": r["handle"], "nickname": r["nickname"] or ""}
                out.append({"icon": "eye", "kind": "person", "user": u, "text": who(u["nickname"], u["handle"]),
                            "hint": tr("viewer · profile"), "run": lambda u=u: win.browse(u["handle"]), "rank": 2})
            seen = {e["user"]["handle"].lower() for e in out if e["kind"] == "person"}
            by_id = {a["id"]: a["handle"] for a in db.accounts()}
            for r in db.q("SELECT account_id, kind, user_id, handle, nickname FROM relations WHERE gone_ts IS NULL AND "
                          "(handle LIKE ? OR nickname LIKE ?) ORDER BY first_seen DESC LIMIT 25", (f"%{q}%", f"%{q}%")):
                h = (r["handle"] or "").lower()
                if not h or h in seen or h in watched:
                    continue
                seen.add(h)
                u = {"id": r["user_id"], "handle": r["handle"], "nickname": r["nickname"] or ""}
                of = by_id.get(r["account_id"], "?")
                out.append({"icon": "user-plus", "kind": "person", "user": u, "text": who(u["nickname"], u["handle"]),
                            "hint": (tr("follower of @{handle} · profile", handle=of) if r["kind"] == "followers"
                                     else tr("followed by @{handle} · profile", handle=of)),
                            "run": lambda u=u: win.browse(u["handle"]), "rank": 2})
        out.sort(key=lambda e: e["rank"])
        return out[:60]

    def fill(self, q: str) -> None:
        t = theme.current()
        self.rows = self.entries(q)
        self.list.clear()
        for e in self.rows:
            if e["kind"] in ("account", "person"):  # people are shown by their picture, not a symbol
                from .widgets import person_icon
                ic = person_icon(dict(e["acc"]) if e["kind"] == "account" else e["user"], 44)
            else:
                ic = icons.icon(e["icon"], t.accent if e["rank"] == 0 else t.text2, 18)
            name = i18n.isolate(e["text"]) if e["kind"] in ("account", "person") else e["text"]
            it = QListWidgetItem(ic, f"{name}    ·    {e['hint']}")
            self.list.addItem(it)
        if self.rows:
            self.list.setCurrentRow(0)

    def _run(self, it: QListWidgetItem | None = None) -> None:
        row = self.list.currentRow() if it is None else self.list.row(it)
        if 0 <= row < len(self.rows):
            fn = self.rows[row]["run"]
            self.close()
            fn()

    def _menu(self, pos: QPoint | None = None) -> None:
        row = self.list.currentRow() if pos is None else self.list.row(self.list.itemAt(pos)) if self.list.itemAt(pos) else -1
        if not (0 <= row < len(self.rows)):
            return
        e = self.rows[row]
        m = account_build(self.win, self, e["acc"]) if e["kind"] == "account" else (
            person_build(self.win, self, e["user"]) if e["kind"] == "person" else None)
        if m is None:
            return
        gpos = self.list.viewport().mapToGlobal(self.list.visualItemRect(self.list.item(row)).center())
        chosen = m.exec(gpos)
        if chosen is not None:
            self.close()

    def keyPressEvent(self, e) -> None:
        k = e.key()
        if k in (Qt.Key_Down, Qt.Key_Up):
            n = self.list.count()
            if n:
                self.list.setCurrentRow((self.list.currentRow() + (1 if k == Qt.Key_Down else -1)) % n)
        elif k in (Qt.Key_Return, Qt.Key_Enter):
            self._run()
        elif k == Qt.Key_Menu or (k == Qt.Key_Right and self.edit.cursorPosition() == len(self.edit.text())):
            self._menu()
        elif k == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(e)

    def open_centered(self) -> None:
        g = self.win.geometry()
        self.move(g.x() + (g.width() - self.width()) // 2, g.y() + max(60, g.height() // 6))
        self.show()
        self.edit.setFocus()


def open_palette(win) -> Palette:
    p = Palette(win)
    win._palette = p
    p.open_centered()
    return p
