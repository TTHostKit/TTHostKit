"""The desktop side of sharing the phone app with a team.

Two widgets, both small and self-contained:

``TeamPanel(win)``
    The people who can connect, for Settings → Phone app, under the pairing code. Lists each person (name,
    access, when they were last seen), adds a person (their link and code are shown once), changes their
    access, makes them a new link, and removes them after asking.

``HandoverNote(win, account_id=None)``
    The short shared note on one watched account, "for whoever is on next", with who wrote it and when, and
    its history. Place it on that account's page: ``card = HandoverNote(win, account_id)`` then add the widget
    to a layout; call ``card.set_account(other_id)`` to point it at another account, or ``card.reload()``
    to read the note again. It reads again by itself every 20 seconds while it is on screen and has no unsaved text.

``win`` is the main window: both use ``win.engine.db``, ``win.settings`` and ``win.toast(text)``, nothing else.
The rules about who may connect are in ``tthostkit/team.py`` and the notes in ``tthostkit/notes.py``; no rule lives here.
Names and notes are other people's text: every label that shows one is set to plain text, and every tooltip is escaped."""
from __future__ import annotations

import html
import io
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QGuiApplication, QPixmap
from PySide6.QtWidgets import (QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMessageBox,
                               QPlainTextEdit, QVBoxLayout, QWidget)

from .. import i18n, notes, team
from .widgets import Card, CardHeader, ElideLabel, EmptyState, FlowLayout, T, WrapLabel, button, hsep, label, repolish, set_icon
from ..i18n import tr, ntr

OWNER = team.OWNER["name"]


def ago(ts: float | None, now: float | None = None) -> str:
    """A past moment in a few words: "just now", "5 min ago", "2 h ago", "yesterday", "12 days ago"."""
    if not ts:
        return ""
    d = max(0.0, (now or time.time()) - float(ts))
    if d < 50:
        return tr("just now")
    if d < 3600:
        return tr("{n} min ago", n=round(d / 60))
    if d < 86400:
        return tr("{n} h ago", n=round(d / 3600))
    if d < 172800:
        return tr("yesterday")
    return ntr("{n} day ago", "{n} days ago", round(d / 86400))


def who(author: str | None) -> str:
    """The name to show for whoever wrote a note: the owner's (stored as "Owner") in the language in use."""
    return tr(OWNER) if (author or OWNER) == OWNER else str(author)


def plain(text: str = "", role: str = "", wrap: bool = False) -> QLabel:
    """A label for text someone else typed: never read as markup."""
    l = label("", role, wrap=wrap)
    l.setTextFormat(Qt.PlainText)
    l.setText(text)
    return l


def tip(text: str) -> str:
    """A tooltip that shows `text` as it is, whatever characters are in it."""
    return "<qt>" + html.escape(text) + "</qt>"


def access_combo(current: str, name: str) -> QComboBox:
    c = QComboBox()
    for key in team.ACCESS:
        c.addItem(tr(team.ACCESS_LABEL[key]), key)
    c.setCurrentIndex(max(0, c.findData(current)))
    c.setAccessibleName(name)
    c.setToolTip(tr("Full access: can pause, check, record and write notes, as your own phone can.\nView only: can look, and change nothing."))
    c.setMinimumWidth(118)
    return c


class LinkDialog(QDialog):
    """A person's pairing code and link, shown once: only a scrambled form of the key is kept, so it cannot be shown again."""

    def __init__(self, win, person: dict, key: str, parent=None):
        super().__init__(parent)
        from .. import companion
        self.win = win
        self.setWindowTitle(tr("Pairing link"))
        self.setMinimumWidth(420)
        self.url = companion.pair_url(int(win.settings.get("companion.port")), key)
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 18)
        v.setSpacing(10)
        head = plain(tr("Pairing link for {name}", name=person['name']), "h2", wrap=True)
        v.addWidget(head)
        v.addWidget(label(tr("They scan this code with their phone's camera, on the same Wi-Fi as this PC. Or send them the link."), "", wrap=True))
        qr = QLabel()
        qr.setFixedSize(236, 236)
        qr.setAlignment(Qt.AlignCenter)
        qr.setWordWrap(True)   # the words shown when the code cannot be drawn, in any language
        qr.setStyleSheet("background: white; color: #555; border-radius: 12px; padding: 8px;")   # a code is read on white, in either theme
        qr.setAccessibleName(tr("Pairing code for {name}", name=person['name']))
        try:
            import qrcode
            buf = io.BytesIO()
            qrcode.make(self.url, box_size=8, border=1).save(buf, "PNG")
            pm = QPixmap()
            pm.loadFromData(buf.getvalue())
            qr.setPixmap(pm.scaled(220, 220, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        except Exception:  # noqa: BLE001 - the link below still works
            qr.setText(tr("The code could not be drawn.\nUse the link below."))
        v.addWidget(qr, 0, Qt.AlignHCenter)
        link = ElideLabel(self.url.split("?")[0] + "?k=…", "mono")
        link.setTextFormat(Qt.PlainText)
        link.setToolTip(tr("The whole link is copied by the button below"))
        v.addWidget(link)
        access = tr("They can look and change nothing.") if person["access"] == "view" else tr("They can pause, check, record and write notes, as your own phone can.")
        v.addWidget(label(access, "small", wrap=True))
        warn = tr("This is shown only now. If it is lost, use “New link” beside their name. It is a key: send it only to them.")
        if not win.settings.get("companion.enabled"):
            warn = " ".join((tr("The phone app is switched off, so this link will not open yet: switch on “Phone app” below."), warn))
        v.addWidget(label(warn, "small", wrap=True))
        row = QHBoxLayout()
        row.setSpacing(8)
        copy = button(tr("Copy link"), "copy", "", tr("Copy the whole pairing link, to send to this person"))
        copy.setAccessibleName(tr("Copy pairing link"))
        copy.clicked.connect(self._copy)
        done = button(tr("Done"), "check", "primary", tr("Close. The link cannot be shown again"))
        done.setAccessibleName(tr("Done"))
        done.clicked.connect(self.accept)
        done.setDefault(True)
        row.addWidget(copy)
        row.addStretch(1)
        row.addWidget(done)
        v.addLayout(row)

    def _copy(self) -> None:
        QGuiApplication.clipboard().setText(self.url)
        self.win.toast(tr("Pairing link copied. Send it only to this person"))


class TeamPanel(Card):
    """Settings → Phone app: the people who can connect besides the owner's own code."""

    def __init__(self, win, parent=None):
        super().__init__(parent, pad=20)
        self.win = win
        self.team = team.Team(win.engine.db)
        self.rows: list[QWidget] = []
        self.add(CardHeader(tr("People who can connect"), "users",
                            tr("Give each helper a link of their own, with their name on it. The code above stays yours.")))
        self.add(label(tr("Full access can do what your own phone can. View only can look, and change nothing. "
                       "Nobody can delete anything from a phone."), "small", wrap=True))
        self.list = QVBoxLayout()
        self.list.setSpacing(6)
        self.add(self.list)
        self.add(hsep())
        form = QHBoxLayout()
        form.setSpacing(8)
        self.name = QLineEdit()
        self.name.setPlaceholderText(tr("Name, for example Maya"))
        self.name.setMaxLength(team.NAME_MAX)
        self.name.setAccessibleName(tr("Name of the person to add"))
        self.name.setToolTip(tr("The name shown in the phone app and beside the notes this person writes"))
        self.name.setMinimumWidth(120)
        self.name.returnPressed.connect(self._add)
        self.access = access_combo("view", tr("Access for the person to add"))
        self.add_btn = button(tr("Add a person"), "user-plus", "primary", tr("Make a pairing link for this person. It is shown once"))
        self.add_btn.setAccessibleName(tr("Add a person"))
        self.add_btn.clicked.connect(self._add)
        form.addWidget(self.name, 1)
        form.addWidget(self.access)
        form.addWidget(self.add_btn)
        self.add(form)
        self.reads = label("", "small", wrap=True)   # what the people on the list can read: follows the two Notes switches
        self.add(self.reads)
        self._notes_line()
        self._timer = QTimer(self)
        self._timer.setInterval(30000)
        self._timer.timeout.connect(self.reload)
        self.reload()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self.reload()
        self._timer.start()

    def hideEvent(self, e) -> None:
        super().hideEvent(e)
        self._timer.stop()

    # ---- the list --------------------------------------------------------------------------------
    def _notes_line(self) -> None:
        """Say what the people on the list can read and write, as the Notes switches stand now."""
        s = self.win.settings
        if s.get("companion.notes"):
            text = tr("People you add can read the notes about viewers and the handover notes. “New key” above changes "
                      "only your own code: to stop a person, remove them here.")
        else:
            text = tr("People you add can read the handover notes. Notes about viewers stay on this PC. “New key” above changes "
                      "only your own code: to stop a person, remove them here.")
        if s.get("companion.view_notes") and s.get("companion.control"):
            text = " ".join((text, tr("View-only people can also write the notes they can read: that is switched on in the settings.")))
        if text != self.reads.text():
            self.reads.setText(text)

    def reload(self) -> None:
        self._notes_line()
        try:
            people = self.team.people()
        except Exception:  # noqa: BLE001 - the database is busy or closing: keep what is shown
            return
        sig = [(p["id"], p["name"], p["access"], ago(p["last_seen"])) for p in people]
        if sig == getattr(self, "_sig", None):
            return
        self._sig = sig
        while self.list.count():
            w = self.list.takeAt(0).widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        self.rows = []
        if not people:
            self.list.addWidget(label(tr("Nobody added yet"), "h3"))
            self.list.addWidget(WrapLabel(tr("Add a person below to give them a link of their own, with their name on it. "
                                          "Until then only your own code, above, opens the phone app."), "muted"))
            return
        for p in people:
            row = self._row(p)
            self.rows.append(row)
            self.list.addWidget(row)

    def _row(self, p: dict) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 2, 0, 2)
        h.setSpacing(8)
        col = QVBoxLayout()
        col.setSpacing(0)
        name = ElideLabel("", "", Qt.ElideRight)
        name.setTextFormat(Qt.PlainText)
        name.setText(p["name"])
        name.setToolTip(tip(p["name"]))
        name.setStyleSheet("font-weight: 600;")
        seen = ElideLabel("", "small", Qt.ElideRight)
        seen.setTextFormat(Qt.PlainText)
        seen.setText(tr("Last seen {ago}", ago=ago(p['last_seen'])) if p["last_seen"] else tr("Has not connected yet"))
        when = i18n.strftime("%a %d %b %Y %H:%M", p["last_seen"]) if p["last_seen"] else ""
        last = (tr("Last seen {when} from {address}", when=when, address=p["last_ip"]) if p["last_ip"]
                else tr("Last seen {when} from an unknown address", when=when))
        seen.setToolTip(tip(last) if when else tr("This person has not opened their link yet"))
        col.addWidget(name)
        col.addWidget(seen)
        h.addLayout(col, 1)
        combo = access_combo(p["access"], tr("Access for {name}", name=p['name']))
        combo.currentIndexChanged.connect(lambda _i, pid=p["id"], c=combo: self._set_access(pid, c.currentData()))
        new = button(tr("New link"), "refresh-cw", "", tr("Make a new pairing link for this person. The one they have stops working at once"))
        new.setAccessibleName(tr("New link for {name}", name=p['name']))
        new.clicked.connect(lambda _=False, person=p: self._reissue(person))
        rm = button("", "trash", "ghost", tr("Remove this person. Their link stops working and their phone is cut off"))
        rm.setAccessibleName(tr("Remove {name}", name=p['name']))
        rm.clicked.connect(lambda _=False, person=p: self._remove(person))
        for b in (combo, new, rm):
            h.addWidget(b, 0, Qt.AlignVCenter)
        return w

    # ---- what the owner does ---------------------------------------------------------------------
    def _add(self) -> None:
        try:
            person, key = self.team.add(self.name.text(), self.access.currentData())
        except ValueError as e:
            self.win.toast(str(e), "danger")
            self.name.setFocus()
            return
        self.name.clear()
        self.reload()
        LinkDialog(self.win, person, key, self).exec()

    def _set_access(self, pid: int, access: str) -> None:
        try:
            self.team.set_access(pid, access)
        except ValueError as e:
            self.win.toast(str(e), "danger")
            return
        self._sig = None
        self.win.toast(tr("View only from now on. It applies to their next tap") if access == "view" else tr("Full access from now on"))

    def _reissue(self, p: dict) -> None:
        box = QMessageBox(QMessageBox.Question, tr("New link"), "", QMessageBox.Cancel, self)
        box.setTextFormat(Qt.PlainText)
        box.setText(tr("Make a new pairing link for {name}?", name=p['name']))
        box.setInformativeText(tr("The link they have now stops working at once, and a phone they have open is cut off within seconds. "
                               "Their name, access and notes stay as they are. Nobody else is affected."))
        go = box.addButton(tr("Make a new link"), QMessageBox.AcceptRole)
        box.exec()
        if box.clickedButton() is not go:
            return
        try:
            key = self.team.reissue(p["id"])
        except ValueError as e:
            self.win.toast(str(e), "danger")
            self.reload()
            return
        LinkDialog(self.win, p, key, self).exec()

    def _remove(self, p: dict) -> None:
        box = QMessageBox(QMessageBox.Question, tr("Remove a person"), "", QMessageBox.Cancel, self)
        box.setTextFormat(Qt.PlainText)
        box.setText(tr("Remove {name} from the phone app?", name=p['name']))
        box.setInformativeText(tr("Their link stops working and a phone they have open is cut off within seconds. "
                               "The notes they wrote are kept, with their name. Nobody else is affected, and nothing is deleted from your data."))
        go = box.addButton(tr("Remove"), QMessageBox.DestructiveRole)
        box.setDefaultButton(QMessageBox.Cancel)
        box.exec()
        if box.clickedButton() is not go:
            return
        self.team.remove(p["id"])
        self.reload()
        self.win.toast(tr("Removed. Their link no longer works"))


class HistoryDialog(QDialog):
    """Every saved version of a note, newest first."""

    def __init__(self, title: str, rows: list[dict], parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(460, 420)
        v = QVBoxLayout(self)
        v.setContentsMargins(18, 16, 18, 14)
        v.setSpacing(10)
        v.addWidget(label(title, "h2"))
        if rows:
            lst = QListWidget()
            lst.setWordWrap(True)
            lst.setAccessibleName(title)
            lst.setSelectionMode(QListWidget.NoSelection)
            for r in rows:
                by = who(r["author"]) if r.get("author") else tr("the owner, on the PC")
                when = i18n.strftime("%a %d %b %Y %H:%M", r["ts"]) if r.get("ts") else ""
                note = r.get("note") or tr("(cleared the note)")
                it = QListWidgetItem(f"{by} · {when}\n{note}")   # an item's text is always plain
                lst.addItem(it)
            v.addWidget(lst, 1)
        else:
            v.addWidget(EmptyState("clock", tr("No history yet"), tr("Each time the note is saved, the version before it is kept here."), compact=True), 1)
        close = button(tr("Close"), "x", "", tr("Close"))
        close.setAccessibleName(tr("Close"))
        close.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(close)
        v.addLayout(row)


class HandoverNote(Card):
    """One account's handover note. See the top of this file for how to place it."""

    def __init__(self, win, account_id: int | None = None, parent=None):
        super().__init__(parent, pad=18)
        self.win, self.db = win, win.engine.db
        self.account_id: int | None = None
        self._ts = 0.0
        self.add(CardHeader(tr("Handover note"), "pencil", tr("For whoever is on next. Everyone paired with the phone app can read it.")))
        self.text = QPlainTextEdit()
        self.text.setPlaceholderText(tr("What the next person should know: what is planned, what was promised, what to watch for…"))
        self.text.setAccessibleName(tr("Handover note"))
        self.text.setToolTip(tr("A short plain note about this account, shared with the people paired with the phone app"))
        self.text.setTabChangesFocus(True)
        self.text.textChanged.connect(self._typed)
        self._fit()
        self.add(self.text)
        foot = FlowLayout(spacing=8)
        self.edited = plain("", "small")
        self.edited.setMinimumWidth(60)
        self.count = label("", "small")
        self.hist = button(tr("History"), "clock", "ghost", tr("Every saved version of this note, with who wrote it"))
        self.hist.setAccessibleName(tr("History of the handover note"))
        self.hist.clicked.connect(self._history)
        self.save_btn = button(tr("Save note"), "check", "primary", tr("Save the note. The version before it is kept in History"))
        self.save_btn.setAccessibleName(tr("Save the handover note"))
        self.save_btn.clicked.connect(self.save)
        for w in (self.edited, self.count, self.hist, self.save_btn):
            foot.addWidget(w)
        self.add(foot)
        self._timer = QTimer(self)
        self._timer.setInterval(20000)
        self._timer.timeout.connect(self._poll)
        self.set_account(account_id)

    LINES_EMPTY, LINES_MOST = 2, 8

    def box_height(self, lines: int) -> int:
        """How tall the box is to show this many lines of the note, held between the fewest and the most."""
        lines = max(self.LINES_EMPTY, min(self.LINES_MOST, int(lines)))
        self.text.ensurePolished()                    # so the border and padding the theme gives are known
        edge = self.text.contentsMargins()
        frame = edge.top() + edge.bottom() + 2 * int(self.text.document().documentMargin())
        return lines * self.text.fontMetrics().lineSpacing() + frame

    def _fit(self) -> None:
        """The box is as tall as its note: two lines when empty, growing to eight, and scrolling inside after that."""
        h = self.box_height(self.text.document().size().height())   # a plain-text document's height is in lines, wrapped ones too
        if h != self.text.height() or self.text.minimumHeight() != self.text.maximumHeight():
            self.text.setFixedHeight(h)

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self._fit()                                   # a narrower card wraps the note onto more lines

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self._fit()
        self._poll()
        self._timer.start()

    def hideEvent(self, e) -> None:
        super().hideEvent(e)
        self._timer.stop()

    def set_account(self, account_id: int | None) -> None:
        self.account_id = int(account_id) if account_id else None
        self.reload()

    def reload(self) -> None:
        """Read the note again, replacing what is in the box."""
        on = self.account_id is not None
        n = notes.handover(self.db, self.account_id) if on else {"note": "", "author": "", "ts": 0.0}
        self._ts = n["ts"]
        self.text.blockSignals(True)
        self.text.setPlainText(n["note"])
        self.text.document().setModified(False)
        self.text.blockSignals(False)
        self.text.setEnabled(on)
        self.hist.setEnabled(on)
        line = notes.edited_line(n | {"author": who(n["author"])}, ago(n["ts"])) if n["ts"] else tr("No note yet.")
        self.edited.setText(line if on else tr("Choose an account to see its note."))
        self._typed()

    def _poll(self) -> None:
        if self.account_id is None or self.text.document().isModified():
            return                                    # never pull the text from under someone who is typing
        try:
            if abs(notes.handover(self.db, self.account_id)["ts"] - self._ts) > 0.001 or self._ts:
                self.reload()                         # also keeps "2 h ago" true
        except Exception:  # noqa: BLE001 - the database is busy or closing
            pass

    def _typed(self) -> None:
        text = self.text.toPlainText()
        if len(text) > notes.HANDOVER_MAX:            # the limit is kept as it is typed, not found out on saving
            cur = self.text.textCursor()
            at = min(cur.position(), notes.HANDOVER_MAX)
            self.text.blockSignals(True)
            self.text.setPlainText(text[:notes.HANDOVER_MAX])
            self.text.document().setModified(True)
            self.text.blockSignals(False)
            cur = self.text.textCursor()
            cur.setPosition(at)
            self.text.setTextCursor(cur)
            text = text[:notes.HANDOVER_MAX]
        # i18n: letters typed, of the most a note may hold: "120 of 600"
        self.count.setText(tr("{count} of {handover_max}", count=len(text), handover_max=notes.HANDOVER_MAX))
        self._fit()
        ready = self.account_id is not None and self.text.document().isModified()
        if ready != self.save_btn.isEnabled() or self.save_btn.property("kind") != ("primary" if ready else ""):
            self.save_btn.setEnabled(ready)
            self.save_btn.setProperty("kind", "primary" if ready else "")   # so a button that cannot be pressed does not look as if it can
            set_icon(self.save_btn, "check", T().on_accent if ready else T().muted)
            repolish(self.save_btn)

    def save(self) -> None:
        if self.account_id is None:
            return
        try:
            out = notes.save_handover(self.db, self.account_id, self.text.toPlainText(), OWNER, base=self._ts)
        except Exception:  # noqa: BLE001
            self.win.toast(tr("The note could not be saved. Your text is still in the box"), "danger")
            return
        prev = out.get("previous") or {}
        self.reload()
        if out.get("changed"):
            if prev.get("author"):
                self.win.toast(tr("{author} changed this note while you were writing. Yours is saved; theirs is in History",
                                  author=who(prev["author"])))
            else:
                self.win.toast(tr("Someone changed this note while you were writing. Yours is saved; theirs is in History"))
        else:
            self.win.toast(tr("Handover note saved"))

    def _history(self) -> None:
        if self.account_id is not None:
            HistoryDialog(tr("Handover note: history"), notes.handover_history(self.db, self.account_id), self).exec()
