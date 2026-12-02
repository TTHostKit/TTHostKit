"""One menu for a person, used by every list that shows viewers, gifters, followers or guests:
view their profile, copy their username, see their history, start watching. It opens from the ⋯
button at the end of the person's row, from a right-click, or from the Menu key."""
from __future__ import annotations

import webbrowser
from typing import Callable

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QAbstractItemView, QListWidget, QMenu, QTableWidget

from . import icons, theme
from ..i18n import tr

ROLE = Qt.UserRole + 41  # an item's person: {"handle", "nickname", "id"}


def as_person(u: dict | None) -> dict | None:
    """Normalise whatever a list holds into {handle, nickname, id}; None when there is nobody."""
    if not isinstance(u, dict):
        return None
    handle = str(u.get("handle") or u.get("unique_id") or "").lstrip("@").strip()
    nick = str(u.get("nickname") or "").strip()
    uid = str(u.get("id") or u.get("user_id") or "").strip()
    if not (handle or nick or uid):
        return None
    return {"handle": handle, "nickname": nick, "id": uid}


def profile_url(handle: str) -> str:
    return f"https://www.tiktok.com/@{handle.lstrip('@')}"


def person_menu(win, parent, user: dict | None, global_pos: QPoint, history: Callable[[dict], None] | None = None,
                extra: list[tuple[str, str, Callable[[], None]]] | None = None,
                gifter: Callable[[dict], None] | None = None) -> None:
    """Show the menu for one person. `history` opens their supporter history where the list has one;
    `extra` adds list-specific items as (text, icon, action) above the standard ones."""
    m = build_menu(win, parent, user, history, extra, gifter)
    if m is not None:
        m.exec(global_pos)


def build_menu(win, parent, user: dict | None, history: Callable[[dict], None] | None = None,
               extra: list[tuple[str, str, Callable[[], None]]] | None = None,
               gifter: Callable[[dict], None] | None = None) -> QMenu | None:
    u = as_person(user)
    if u is None and not extra:
        return None
    t = theme.current()
    m = QMenu(parent)
    for text, icon, fn in extra or []:
        m.addAction(icons.icon(icon, t.text2, 16), text, fn)
    if extra and u is not None:
        m.addSeparator()
    if u is not None:
        handle = u["handle"]
        title = m.addAction((u["nickname"] or tr("Viewer")) + (f"  @{handle}" if handle else ""))
        title.setEnabled(False)
        a = m.addAction(icons.icon("user", t.text2, 16), tr("View profile"), lambda: win.browse(handle))
        b = m.addAction(icons.icon("external-link", t.text2, 16), tr("Open profile in web browser"),
                        lambda: webbrowser.open(profile_url(handle)))
        c = m.addAction(icons.icon("copy", t.text2, 16), tr("Copy @username"),
                        lambda: (QGuiApplication.clipboard().setText("@" + handle), win.toast(tr("Username copied"))))
        from . import drill as _drill
        what = _drill.person_label(parent)
        if what:  # this screen knows which lives it is showing: the detail behind this person's numbers
            m.addAction(icons.icon("list", t.text2, 16), what, lambda: _drill.open_person(win, parent, u))
        if gifter is not None:
            m.addAction(icons.icon("gift", t.text2, 16), tr("Gifter profile"), lambda: gifter(u))
            m.addAction(icons.icon("message", t.text2, 16), tr("Copy a message for them"), lambda: _copy_message(win, parent, u))
        if history is not None:
            m.addAction(icons.icon("heart", t.text2, 16), tr("Supporter history"), lambda: history(u))
        if hasattr(win, "search_for"):
            who_text = "@" + handle if handle else u["nickname"]
            m.addAction(icons.icon("search", t.text2, 16), tr("Find their comments and gifts"),
                        lambda: win.search_for(who_text))
        watched = bool(handle) and win.db.account(handle=handle.lower()) is not None
        if watched:
            w = m.addAction(icons.icon("users", t.text2, 16), tr("Already watched - open in Accounts"),
                            lambda: _open_account(win, handle))
        else:
            w = m.addAction(icons.icon("user-plus", t.text2, 16), tr("Start watching this account"),
                            lambda: _watch(win, handle))
        if not watched and (u["id"] or handle):  # an account that is watched is removed on the Accounts page instead
            from . import erase as _erase
            m.addSeparator()
            m.addAction(icons.icon("trash", t.text2, 16), tr("Erase this person's data…"), lambda: _erase.open_erase(win, parent, u))
            if _erase.erase.on_list(win.db, u):
                m.addAction(icons.icon("rotate-ccw", t.text2, 16), tr("Store this person's data again…"),
                            lambda: _erase.ask_allow(win, parent, u))
        if not handle:  # TikTok has not told us their username yet (a guest who has not chatted)
            for act in (a, b, c, w):
                act.setEnabled(False)
            note = m.addAction(tr("Username not known yet"))
            note.setEnabled(False)
    return m


def _copy_message(win, parent, user: dict) -> None:
    """Put a ready message for this supporter on the clipboard, from the host's own template.
    Nothing is sent: the app has no sign-in, so the user pastes it where they choose."""
    from .. import hostintel
    from .capture import account_of
    handle = account_of(parent.window()) or account_of(win)
    acc = win.db.account(handle=handle.lower()) if handle else None
    a = dict(acc) if acc else {}
    text = hostintel.winback_message(str(win.engine.acc_get(a, "winback.template")), user, a.get("nickname") or a.get("handle") or "my")
    QGuiApplication.clipboard().setText(text)
    win.toast(tr("Message copied. Paste it where you want to send it."))


def _watch(win, handle: str) -> None:
    aid = win.db.add_account(handle)
    win.engine.accounts_changed.emit()
    win.engine.check_now(aid)
    win.toast(tr("Now watching @{handle}", handle=handle), "success")


def _open_account(win, handle: str) -> None:
    acc = win.db.account(handle=handle.lower())
    win.show_window()
    win.go("accounts")
    page = win.page("accounts")
    if acc and hasattr(page, "select"):
        page.select(acc["id"])


def enable_people(view, win, getter: Callable[[int], dict | None] | None = None,
                  history: Callable[[dict], None] | None = None, double_click: bool = False,
                  gifter: Callable[[dict], None] | None = None) -> None:
    """Give a table or list the person menu, with its ⋯ button at the end of every row.

    The person comes from `getter(row)` when given, otherwise from the ROLE data stored on the
    clicked item (or the first item of its row). double_click=True also opens the profile on a
    double-click (and on the row's chevron, and on Enter), for lists that have no other
    double-click action."""
    def person_at(pos: QPoint) -> dict | None:
        ix = view.indexAt(pos)
        if not ix.isValid():
            return None
        if getter is not None:
            return getter(ix.row())
        u = ix.data(ROLE)
        if u is None and isinstance(view, QTableWidget):
            first = view.item(ix.row(), 0)
            u = first.data(ROLE) if first is not None else None
        return u

    def menu(pos: QPoint) -> None:
        u = person_at(pos)
        if as_person(u) is not None:
            person_menu(win, view, u, view.viewport().mapToGlobal(pos), history, gifter=gifter)

    view.setContextMenuPolicy(Qt.CustomContextMenu)
    view.customContextMenuRequested.connect(menu)
    if not view.toolTip():
        view.setToolTip(tr("The three dots at the end of a row (or a right-click) open that person's profile and more"))
    if double_click and isinstance(view, QAbstractItemView):
        def dbl(ix) -> None:
            u = as_person(getter(ix.row()) if getter is not None else (ix.data(ROLE) or (
                view.item(ix.row(), 0).data(ROLE) if isinstance(view, QTableWidget) and view.item(ix.row(), 0) else None)))
            if u and u["handle"]:
                win.browse(u["handle"])
        view.doubleClicked.connect(dbl)
    if isinstance(view, QAbstractItemView):   # the buttons at the end of each row, and people drawn as people
        from .tablelook import row_look
        look = row_look(view, menu_tip=tr("Profile, username, history and more for this person (the same menu as a right-click)"))
        if double_click and not look.primary_tip:
            look.primary_tip = tr("View this person's profile (Enter, or double-click the row)")


def tag(item, user: dict | None):
    """Remember who a list or table item is about, for the person menu. Returns the item."""
    u = as_person(user)
    if u is not None and item is not None:
        item.setData(ROLE, u)
    return item


__all__ = ["ROLE", "as_person", "enable_people", "person_menu", "profile_url", "tag", "QListWidget"]
