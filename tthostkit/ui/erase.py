"""Erase one person's data: the question, with a count of what the app holds about them, and the work.
Counting and erasing read every chat log, so both run off the screen's thread (as Data management does)."""
from __future__ import annotations

import logging
import threading

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QCheckBox, QDialog, QHBoxLayout, QMessageBox, QScrollArea, QVBoxLayout, QWidget

from .. import erase, i18n
from ..logic import who as who_text
from .widgets import Card, CardHeader, button, flatten, label
from ..i18n import tr, ntr


log = logging.getLogger("tthostkit.ui.erase")


def _name(u: dict) -> str:
    if u.get("handle"):
        return flatten(who_text(u.get("nickname"), u["handle"]))
    return flatten(u.get("nickname") or tr("Viewer"))


def _warnings(res: dict) -> list[str]:
    out = []
    n = len(res.get("open_logs") or [])
    if n:
        out.append(tr("One live is still on; erase again after it ends.") if n == 1
                   else ntr("{n} live is still on; erase again after it ends.", "{n} lives are still on; erase again after they end.", n))
    if res.get("failed"):
        out.append(ntr("{n} file was in use and could not be changed. Erase again in a moment.", "{n} files were in use and could not be changed. Erase again in a moment.", len(res['failed'])))
    if res.get("backups_failed"):
        out.append(tr("{n} database copy(ies) could not be opened and were left as they are.", n=i18n.fmt_int(len(res['backups_failed']))))
    return out


class EraseDialog(QDialog):
    _counted = Signal(object, str)  # the preview, error
    _erased = Signal(object, str)   # what was removed, error

    def __init__(self, win, parent, user: dict):
        super().__init__(parent or win)
        self.win, self.db, self.engine, self.settings = win, win.db, win.engine, win.settings
        self.user = dict(user)
        self.found: dict | None = None
        self._working = False
        self.setWindowTitle(tr("Erase this person's data"))
        self.resize(600, 640)
        self.setMinimumSize(420, 360)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 14)
        outer.setSpacing(10)
        body = QWidget()
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QScrollArea.NoFrame)
        sa.setWidget(body)
        outer.addWidget(sa, 1)
        v = QVBoxLayout(body)
        v.setContentsMargins(18, 14, 18, 4)
        v.setSpacing(12)
        v.addWidget(label(tr("Erase this person's data"), "title"))
        nm = label(_name(self.user), "h3")
        nm.setTextFormat(Qt.PlainText)
        v.addWidget(nm)
        v.addWidget(label(tr("For a viewer who asks you to remove what this app has saved about them. "
                          "It is deleted for good: it does not go to the Recycle Bin and cannot be restored."), "muted", wrap=True))
        card = Card()
        card.add(CardHeader(tr("What will be erased"), "trash", tr("Everything the app holds about them, on this PC")))
        self.lines = label(tr("Counting…"), "", wrap=True)
        self.lines.setTextFormat(Qt.PlainText)
        card.add(self.lines)
        self.warn = label("", "small", wrap=True)
        self.warn.setTextFormat(Qt.PlainText)
        self.warn.hide()
        card.add(self.warn)
        v.addWidget(card)
        self.keep = QCheckBox(tr("Do not store this person again"))
        self.keep.setChecked(True)
        self.keep.setToolTip(tr("Leave them out of the chat logs, lists and alerts of every live from now on"))
        v.addWidget(self.keep)
        self.keep_help = label(tr("Without this they are saved again the next time they are in a live. The app keeps only a "
                               "scrambled mark of their TikTok ID to know them by, not their name."), "small", wrap=True)
        v.addWidget(self.keep_help)
        self.kept = label(tr(erase.NOT_ERASED), "small", wrap=True)
        self.kept.setTextFormat(Qt.PlainText)
        v.addWidget(self.kept)
        v.addStretch(1)
        bottom = QHBoxLayout()
        bottom.setContentsMargins(18, 0, 18, 0)
        bottom.setSpacing(10)
        self.go = button(tr("Erase"), "trash", "danger", tr("Delete what is listed above for good"))
        self.go.setEnabled(False)
        self.go.clicked.connect(self._erase)
        bottom.addWidget(self.go)
        self.close_btn = button(tr("Cancel"), "x", "ghost")
        self.close_btn.clicked.connect(self.reject)
        self.close_btn.setDefault(True)
        bottom.addWidget(self.close_btn)
        bottom.addStretch(1)
        outer.addLayout(bottom)
        self._counted.connect(self._show_count)
        self._erased.connect(self._show_erased)
        self._count()

    def _count(self) -> None:
        db, dp, user, busy, settings = self.db, self.engine.dp, self.user, self.engine.busy_files(), self.settings

        def work() -> None:
            res, err = None, ""
            try:
                res = erase.preview(db, dp, user, busy, settings)
            except Exception as e:  # noqa: BLE001 - shown in the window
                err = str(e) or type(e).__name__
            try:
                self._counted.emit(res, err)
            except RuntimeError:
                pass  # the window was closed
        threading.Thread(target=work, name="erase-count", daemon=True).start()

    def _show_count(self, res, err: str) -> None:
        if res is None:
            self.lines.setText(tr("Could not count what is stored: {err}", err=err))
            return
        self.found = res
        if res["watched"]:
            self.lines.setText(tr("This is an account you watch. To remove it and its data, remove the account on the Accounts page."))
            for w in (self.keep, self.keep_help, self.kept):
                w.hide()
            return
        found = erase.summary(res)
        if found:
            self.lines.setText("\n".join("•  " + x for x in found))
        elif res["kept_out"]:
            self.lines.setText(tr("Nothing is stored about them, and they are already on the list of people who are not stored."))
        else:
            self.lines.setText(tr("Nothing is stored about them yet. You can still keep them from being stored."))
        self._show_warnings(res)
        if res["exports"]:
            n = len(res["exports"])
            example = flatten(res['exports'][0].replace(chr(92), '/').rsplit('/', 1)[-1])
            self.kept.setText("\n\n".join((tr(erase.NOT_ERASED), ntr(
                "{n} exported file in your Exports folder names them, for example {example}.",
                "{n} exported files in your Exports folder name them, for example {example}.", n, example=example))))
        self.go.setEnabled(True)

    def _show_warnings(self, res: dict) -> None:
        w = _warnings(res)
        self.warn.setText("\n".join(w))
        self.warn.setVisible(bool(w))

    def _erase(self) -> None:
        if self._working or self.found is None:
            return
        self._working = True
        self.go.setEnabled(False)
        self.keep.setEnabled(False)
        self.lines.setText(tr("Working…"))
        db, dp, user, busy, settings = self.db, self.engine.dp, self.user, self.engine.busy_files(), self.settings
        remember = self.keep.isChecked()

        def work() -> None:
            res, err = None, ""
            try:
                res = erase.erase(db, dp, user, busy, settings, remember)
            except Exception as e:  # noqa: BLE001 - shown in the window
                err = str(e) or type(e).__name__
            try:
                self._erased.emit(res, err)
            except RuntimeError:
                pass  # the app is closing
        threading.Thread(target=work, name="erase-person", daemon=True).start()

    def _show_erased(self, res, err: str) -> None:
        self._working = False
        if res is None:
            self.lines.setText(tr("The erasing stopped: {err}", err=err))
            self.win.toast(tr("The erasing stopped: {err}", err=err), "danger")
            self.go.setEnabled(True)
            return
        after_erase(self.win, self.user)
        done = erase.summary(res)
        text = "\n".join([tr("Erased:")] + ["•  " + x for x in done]) if done else tr("There was nothing to erase.")
        if res["kept_out"]:
            text = "\n\n".join((text, tr("They will not be stored again.")))
        self.lines.setText(text)
        self._show_warnings(res)
        self.go.hide()
        self.close_btn.setText(tr("Close"))
        left = bool(res["open_logs"] or res["failed"])
        self.win.toast(tr("Erased, but not everything yet: see the window") if left else tr("This person's data was erased"),
                       "danger" if left else "success")
        if res["total"]:  # the note in Activity says that it happened, never who it was
            self.db.add_event("cleanup", tr("A person's data was erased on request"), tr("{n} entries and chat lines removed", n=i18n.fmt_int(res['total'])))


def after_erase(win, user: dict) -> None:
    """Nothing on screen or in memory may go on showing the person from before."""
    erase.forget_caches()
    erase.forget_in_engine(win.engine, win.db, user)
    try:   # the co-pilot's giveaway tab keeps its last draw in memory while it is open: a winner who was erased leaves it
        who = erase.find(win.db, user)
        panel = (getattr(getattr(win, "_copilot", None), "_tab_pages", None) or {}).get("giveaway")
        if panel is not None and who:
            panel.forget_person(who.hit)
    except Exception:  # noqa: BLE001 - a co-pilot that is closing has nothing to forget
        log.exception("taking an erased person out of the co-pilot's last draw")
    try:
        page = win.page("insights")
        cache = getattr(page, "_view_cache", None)
        if isinstance(cache, dict):
            cache.clear()
    except Exception:  # noqa: BLE001 - a page that is not built yet has nothing to forget
        pass
    win.engine.accounts_changed.emit()  # every open page reads its data again


def open_erase(win, parent, user: dict) -> None:
    EraseDialog(win, parent.window() if parent is not None else None, user).exec()


def ask_allow(win, parent, user: dict) -> None:
    """Take a person off the list of people who are not stored, after asking."""
    box = parent.window() if parent is not None else win
    if QMessageBox.question(box, tr("Store this person's data again"),
                            tr("Store what {name} does in lives again?\n\nWhat was erased does not come back. From now on their comments, gifts and visits are saved like everyone else's.", name=_name(user))) != QMessageBox.Yes:
        return
    erase.allow_again(win.db, user)
    win.toast(tr("They are stored again from now on"), "success")
