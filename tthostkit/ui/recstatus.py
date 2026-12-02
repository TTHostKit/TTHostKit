"""Recording status on screen: is recording armed, the lives that were missed, "Keep for ever" and
"Send to phone". The facts come from tthostkit/recstatus.py; nothing here decides anything.

For other pages to use:

    RecordingStatusCard(win)            a compact card: armed or not, free space, TikTok resting, what is in the
                                        way and a button that fixes it. It keeps itself up to date; call
                                        .refresh() to bring it up to date at once.
    MissedLivesList(win, limit=50)      a card listing the missed lives with their reason, account and time, and
                                        "Mark as read". .refresh() reads the list again; .changed is emitted
                                        when something was marked as read.
    add_recording_actions(menu, win, path, changed=None)
                                        puts "Keep for ever" and "Send to phone…" on a recording's context menu.
    send_to_phone(win, path)            the window with the code a paired phone scans to play one recording.
    confirm_delete(win, paths)          before deleting by hand: asks specifically about files marked Keep for
                                        ever. Returns the files to delete, or None when the user cancelled.

`win` is the main window (it has .db, .engine, .settings, .toast(), .go(), .open_path())."""
from __future__ import annotations

import io
import time
from pathlib import Path

from PySide6.QtCore import QPoint, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPixmap
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QLabel, QMenu, QMessageBox, QScrollArea, QSizePolicy, QVBoxLayout,
                               QWidget)

from .. import i18n, recstatus
from ..logic import human_ago, who
from . import icons, rtl, theme
from .widgets import Card, CardHeader, ElideLabel, Pill, Segmented, button, label
from ..i18n import tr, ntr
from ..settings_schema import shown_label

KIND_TONE = {"not_recorded": "danger", "partial": "warning", "unseen": "neutral"}


def _kind(key: str) -> str:
    """The name of a kind of missed live (recstatus.KINDS, English data), in the language in use."""
    return tr(recstatus.KINDS[key]) if key in recstatus.KINDS else tr("Missed")


def _empty(icon: str, title: str, text: str, action=None) -> QWidget:
    """A designed empty state whose text always has the height it needs, however narrow its place is
    (the sentence fills the width and wraps; it is never cut off)."""
    t = theme.current()
    w = QWidget()
    v = QVBoxLayout(w)
    v.setContentsMargins(12, 16, 12, 16)
    v.setSpacing(8)
    ic = QLabel()
    ic.setFixedSize(40, 40)
    ic.setAlignment(Qt.AlignCenter)
    ic.setStyleSheet(f"background: {t.accent_soft}; border-radius: 20px;")
    ic.setPixmap(icons.pixmap(icon, t.accent, 20))
    v.addWidget(ic, 0, Qt.AlignHCenter)
    tl = label(title, "h3")
    tl.setAlignment(Qt.AlignCenter)
    v.addWidget(tl)
    tx = label(text, "muted", wrap=True)
    tx.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
    tx.setMinimumWidth(120)
    v.addWidget(tx)
    if action is not None:
        v.addSpacing(4)
        v.addWidget(action, 0, Qt.AlignHCenter)
    return w


class DiskBar(QWidget):
    """How full the recordings drive is: one thin bar, in the colour of how much it matters."""

    def __init__(self):
        super().__init__()
        self._used = 0.0
        self._tone = "ok"
        self._known = False
        self.setFixedHeight(8)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setAccessibleName(tr("Space used on the recordings drive"))

    def set(self, free: int | None, total: int | None, tone: str) -> None:
        self._known = bool(total) and free is not None
        self._used = min(1.0, max(0.0, 1 - free / total)) if self._known else 0.0
        self._tone = tone
        self.update()

    def paintEvent(self, _e) -> None:
        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        r = QRectF(self.rect())
        p.setBrush(QColor(t.hover))
        p.drawRoundedRect(r, 4, 4)
        if self._known and self._used > 0:
            p.setBrush(QColor({"full": t.danger, "low": t.warning}.get(self._tone, t.accent)))
            bar = QRectF(0, 0, max(8.0, r.width() * self._used), r.height())
            if rtl.is_rtl(self):   # the bar fills from the start: from the right in a right-to-left language
                bar = QRectF(rtl.visual_rect(self, bar.toAlignedRect()))
            p.drawRoundedRect(bar, 4, 4)


def do_fix(win, fix: dict | None) -> None:
    """Carry out the fix a problem offers: open the setting, open the folder, resume checking, open the account."""
    if not fix:
        return
    action, arg = fix.get("action"), fix.get("arg") or ""
    try:
        if action == "setting":
            win.go("settings")
            page = win.page("settings")
            from ..settings_schema import FIELDS
            f = FIELDS.get(arg)
            if f is not None and hasattr(page, "search"):
                page.search.setText(shown_label(f))   # the Settings page's own search brings the setting into view
        elif action == "folder":
            Path(arg).mkdir(parents=True, exist_ok=True)
            win.open_path(arg)
        elif action == "resume":
            win.engine.set_paused(False)
            win.toast(tr("Monitoring resumed"))
        elif action == "account":
            from .dive import goto_account
            goto_account(win, int(arg), "overview")
    except Exception as e:  # noqa: BLE001 - said on screen, never a crash from a helper button
        win.toast(tr("That could not be opened: {e}", e=e), "danger")


class RecordingStatusCard(Card):
    """Recording status at a glance. RecordingStatusCard(win)."""

    def __init__(self, win):
        super().__init__()
        self.win, self.engine, self.settings = win, win.engine, win.settings
        self.setAccessibleName(tr("Recording status"))
        self.pill = Pill("", "neutral", dot=True)
        self.who_btn = button(tr("Accounts"), "users", "ghost", tr("Which accounts are recorded by themselves, and why not the others"))
        self.who_btn.setAccessibleName(tr("Which accounts are recorded"))
        self.who_btn.clicked.connect(self._accounts_menu)
        self.add(CardHeader(tr("Recording status"), "record", "", [self.pill, self.who_btn]))
        self.summary = label("", "", wrap=True)
        self.summary.setMinimumWidth(120)
        self.add(self.summary)
        self.bar = DiskBar()
        self.add(self.bar)
        self.disk = ElideLabel("", "small", Qt.ElideRight)
        self.add(self.disk)
        self.box = QVBoxLayout()
        self.box.setSpacing(6)
        self.add(self.box)
        self._health: dict = {}
        self._sig = None
        self._soon = QTimer(self)
        self._soon.setSingleShot(True)
        self._soon.setInterval(400)
        self._soon.timeout.connect(self.refresh)
        self._tick = QTimer(self)
        self._tick.setInterval(20000)
        self._tick.timeout.connect(self._if_visible)
        self._tick.start()
        for name in ("state_changed", "recording_changed", "accounts_changed", "live_changed"):
            sig = getattr(self.engine, name, None)
            if sig is not None:
                sig.connect(self._later)
        self.refresh()

    def _later(self, *_a) -> None:
        try:
            self._soon.start()
        except RuntimeError:
            pass   # the card was closed

    def _if_visible(self) -> None:
        if self.isVisible():
            self.refresh()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self._later()

    def refresh(self) -> None:
        h = self._health = recstatus.health(self.engine, self.settings, self.engine.dp)
        accounts = h["accounts"]
        on = [a for a in accounts if a["will_record"]]
        # recstatus.health() gives the reason as words, in the language in use: the same two texts, the same way
        chosen = (tr("Recording is off for this account"), tr("Watching is switched off for this account"))
        wanted = [a for a in accounts if a["will_record"] or a["why_not"] not in chosen]
        now = h["recording_now"]
        if now:
            # i18n: a badge: recording is going on now, and of how many lives
            self.pill.set(tr("Recording {n}", n=len(now)) if len(now) > 1 else tr("Recording", ctx="status"), "live")
        elif h["armed"]:
            self.pill.set(tr("Armed"), "success")   # i18n: a badge: lives will be recorded by themselves
        else:
            self.pill.set(tr("Not armed"), "warning" if wanted else "neutral")
        if not accounts:
            text = tr("No account is watched yet. Add one, then switch on Auto-record lives to keep its lives.")
        elif now:
            r = now[0]
            so_far, size = recstatus.length(time.time() - r['since']), recstatus.size(r['bytes'])
            text = (tr("Recording @{handle} and {n} more now: {length} so far, {size}.", handle=r['handle'], n=len(now) - 1,
                       length=so_far, size=size) if len(now) > 1
                    else tr("Recording @{handle} now: {length} so far, {size}.", handle=r['handle'], length=so_far, size=size))
        elif h["armed"]:
            text = (tr("The lives of all {n} accounts are recorded by themselves.", n=len(accounts)) if len(on) == len(accounts) and len(on) > 1
                    else tr("The lives of {on} of {n} accounts are recorded by themselves.", on=len(on), n=len(accounts)) if len(accounts) > 1
                    else tr("The lives of @{handle} are recorded by themselves.", handle=on[0]['handle']))
        elif wanted:
            text = tr("No live will be recorded by itself at the moment. What is in the way is listed below.")
        else:
            text = tr("No account is recorded by itself. Switch on Auto-record lives for the accounts whose lives you want to keep.")
        self.summary.setText(text)
        self.who_btn.setVisible(bool(accounts))

        free, total = h["disk_free"], h["disk_total"]
        self.bar.set(free, total, "full" if h["disk_full"] else "low" if h["disk_low"] else "ok")
        if free is None:
            self.disk.setText(tr("Free space on the recordings drive: unknown"))
        elif total:
            self.disk.setText(tr("{free} free of {total} on the recordings drive", free=recstatus.size(free), total=recstatus.size(total)))
        else:
            self.disk.setText(tr("{free} free on the recordings drive", free=recstatus.size(free)))
        self.bar.setToolTip(h["folder"])

        lines = list(zip(h["problems"], h["fixes"]))
        if not accounts or (not wanted and not now):
            setting = {"action": "setting", "arg": "live.auto_record", "label": tr("Open the setting")}
            lines = lines or ([] if not accounts else [("", setting)])
        sig = (tuple(h["problems"]), tuple(h["notes"]), bool(accounts), bool(wanted), theme.current().name, i18n.language())
        if sig != self._sig:
            self._sig = sig
            self._fill(lines, h["notes"])

    def _fill(self, lines: list, notes: list[str]) -> None:
        while self.box.count():
            it = self.box.takeAt(0)
            if it.widget():
                it.widget().hide()
                it.widget().deleteLater()
        t = theme.current()
        for text, fix in lines:
            row = QWidget()
            h = QHBoxLayout(row)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(8)
            if text:
                ic = QLabel()
                ic.setPixmap(icons.pixmap("alert", t.warning, 15))
                ic.setFixedWidth(18)
                h.addWidget(ic, 0, Qt.AlignTop)
                lb = label(text, "", wrap=True)
                lb.setMinimumWidth(100)
                h.addWidget(lb, 1)
            else:
                h.addStretch(1)
            if fix:
                name = fix.get("label") or tr("Fix")
                b = button(name, rtl.icon_name("chevron-right"), "", text or tr("Open the Auto-record lives setting"))
                b.setAccessibleName(f"{name}: {text}" if text else name)
                b.clicked.connect(lambda _c=False, f=fix: (do_fix(self.win, f), self._later()))
                h.addWidget(b, 0, Qt.AlignTop)
            self.box.addWidget(row)
        for n in notes:
            lb = label(n, "small", wrap=True)
            lb.setMinimumWidth(100)
            self.box.addWidget(lb)

    def _accounts_menu(self) -> None:
        t = theme.current()
        m = QMenu(self)
        for a in self._health.get("accounts", [])[:40]:
            name = who(a.get("nickname"), a["handle"])
            text = tr("{name}: recorded by itself", name=name) if a["will_record"] else tr("{name}: not recorded. {why_not}", name=name, why_not=a['why_not'])
            m.addAction(icons.icon("check" if a["will_record"] else "x", t.success if a["will_record"] else t.muted, 16), text,
                        lambda aid=a["account_id"]: do_fix(self.win, {"action": "account", "arg": str(aid)}))
        at = self.who_btn.mapToGlobal(self.who_btn.rect().bottomLeft())
        if rtl.is_rtl(self.who_btn):   # a menu opens from the start of its button: the two right edges in line
            at = self.who_btn.mapToGlobal(self.who_btn.rect().bottomRight()) - QPoint(m.sizeHint().width() - 1, 0)
        m.exec(at)


class _MissedRow(QWidget):
    def __init__(self, owner: "MissedLivesList", m: dict, name: str):
        super().__init__()
        t = theme.current()
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 5, 0, 5)
        h.setSpacing(10)
        read = bool(m["seen"])
        v = QVBoxLayout()
        v.setSpacing(2)
        top = QHBoxLayout()
        top.setSpacing(8)
        top.addWidget(Pill(_kind(m["kind"]), "neutral" if read else KIND_TONE.get(m["kind"], "neutral")))
        nm = ElideLabel(name, "muted" if read else "h3", Qt.ElideRight)
        top.addWidget(nm, 1)
        when = label(human_ago(time.time() - m["ts"]), "small")
        when.setToolTip(i18n.fmt_date(m["ts"], "long_datetime"))
        top.addWidget(when)
        v.addLayout(top)
        reason = label(m["reason"], "muted" if read else "", wrap=True, sel=True)
        reason.setMinimumWidth(100)
        v.addWidget(reason)
        if m["detail"]:
            v.addWidget(ElideLabel(m["detail"], "small", Qt.ElideRight))
        h.addLayout(v, 1)
        if not read:
            b = button("", "check", "ghost", tr("Mark as read"))
            b.setAccessibleName(tr("Mark as read: {name}, {reason}", name=name, reason=m['reason']))
            b.clicked.connect(lambda: owner.mark([m["id"]]))
            h.addWidget(b, 0, Qt.AlignTop)
        self.setAccessibleName(f"{_kind(m['kind'])}: {name}. {m['reason']}")
        self._line = QColor(t.border)

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setPen(self._line)
        p.drawLine(0, self.height() - 1, self.width(), self.height() - 1)


class MissedLivesList(Card):
    """The lives that were not recorded, recorded only in part, or may not have been seen, each with its
    reason. MissedLivesList(win, limit=50)."""

    changed = Signal()

    def __init__(self, win, limit: int = 50):
        super().__init__()
        self.win, self.db, self.limit = win, win.db, limit
        self.setAccessibleName(tr("Missed lives"))
        self.mode = Segmented([("new", tr("New")), ("all", tr("All"))], "new")
        self.mode.setToolTip(tr("New: not yet marked as read. All: everything from the last six months."))
        self.mode.setAccessibleName(tr("Show new or all missed lives"))
        self.mode.changed.connect(lambda _k: self.refresh())
        self.all_btn = button(tr("Mark all as read"), "check", "ghost", tr("Mark every missed live as read. Nothing is deleted."))
        self.all_btn.setAccessibleName(tr("Mark all missed lives as read"))
        self.all_btn.clicked.connect(lambda: self.mark(None))
        self.count = Pill("", "warning")
        self.add(CardHeader(tr("Missed lives"), "alert", "", [self.count, self.mode, self.all_btn]))
        inner = QWidget()
        self.rows = QVBoxLayout(inner)
        self.rows.setContentsMargins(0, 0, 6, 0)
        self.rows.setSpacing(0)
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QScrollArea.NoFrame)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sa.setWidget(inner)
        sa.setMinimumHeight(120)
        self.add(sa, 1)
        self._sig = None
        ev = getattr(win.engine, "event_added", None)
        if ev is not None:
            ev.connect(self._on_event)
        self.refresh()

    def _on_event(self, ev) -> None:
        try:
            if (ev or {}).get("kind") == "missed_live" and self.isVisible():
                self.refresh()
        except RuntimeError:
            pass

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self.refresh()

    def mark(self, ids) -> None:
        try:
            recstatus.mark_seen(self.db, ids)
        except Exception as e:  # noqa: BLE001
            self.win.toast(tr("That could not be saved: {e}", e=e), "danger")
            return
        self.refresh()
        self.changed.emit()

    def refresh(self) -> None:
        new_only = self.mode.value() == "new"
        rows = recstatus.missed(self.db, self.limit, unread_only=new_only)
        n = recstatus.unread(self.db)
        self.count.set(tr("{n} new", n=n) if n else "", "warning")   # i18n: a badge: how many missed lives are not marked as read yet
        self.all_btn.setEnabled(n > 0)
        sig = (new_only, tuple((m["id"], m["seen"], m["ts"], m["reason"]) for m in rows), int(time.time() // 600), theme.current().name,
               i18n.language())
        if sig == self._sig:
            return
        self._sig = sig
        while self.rows.count():
            it = self.rows.takeAt(0)
            if it.widget():
                it.widget().hide()
                it.widget().deleteLater()
        if not rows:
            if new_only:
                self.rows.addWidget(_empty("check", tr("Nothing new was missed"), tr("A live that is not recorded, is recorded only in part, or "
                                           "could not be seen because the app was closed is listed here, with the reason.")))
            else:
                self.rows.addWidget(_empty("check", tr("No missed lives"), tr("A live that is not recorded, is recorded only in part, or could "
                                           "not be seen because the app was closed is listed here, with the reason.")))
            self.rows.addStretch(1)
            return
        names = {a["id"]: who(a.get("nickname"), a["handle"]) for a in self.db.accounts()}
        for m in rows:
            self.rows.addWidget(_MissedRow(self, m, names.get(m["account_id"]) or f"@{m['handle']}"))
        self.rows.addStretch(1)


# -- keep for ever, send to phone, delete by hand -----------------------------------------------------
def toggle_keep(win, path, changed=None) -> bool:
    """Mark a recording "Keep for ever", or take the mark away. Returns the new state."""
    on = not recstatus.is_kept(win.db, path)
    try:
        recstatus.set_kept(win.db, path, on)
    except Exception as e:  # noqa: BLE001
        win.toast(tr("The mark could not be saved: {e}", e=e), "danger")
        return not on
    win.toast(tr("Kept for ever: no clean-up will remove this recording, its chat or its gifts") if on
              else tr("Keep for ever removed: the clean-up rules apply to this recording again"), "success" if on else "neutral")
    if changed is not None:
        changed()
    return on


def add_recording_actions(menu: QMenu, win, path, changed=None) -> None:
    """Put "Keep for ever" and "Send to phone…" on the context menu of one recording or clip.
    changed: called after the mark was switched, so the list can draw it."""
    t = theme.current()
    is_on = recstatus.is_kept(win.db, path)
    a = menu.addAction(icons.icon("pin-off" if is_on else "pin", t.text2, 16), tr("Remove Keep for ever") if is_on else tr("Keep for ever"),
                       lambda: toggle_keep(win, path, changed))
    a.setToolTip(tr("A recording kept for ever is never removed by a clean-up, and neither are the chat and gifts of its live"))
    b = menu.addAction(icons.icon("smartphone", t.text2, 16), tr("Send to phone…"), lambda: send_to_phone(win, path))
    b.setToolTip(tr("Shows a code a paired phone scans to play or save this recording"))


class SendToPhoneDialog(QDialog):
    """A code that a paired phone scans to play or save one recording."""

    def __init__(self, win, path):
        super().__init__(win if isinstance(win, QWidget) else None)
        self.win = win
        self.setWindowTitle(tr("Send to phone"))
        self.setMinimumWidth(380)
        v = QVBoxLayout(self)
        v.setContentsMargins(18, 16, 18, 16)
        v.setSpacing(10)
        v.addWidget(label(tr("Send to phone"), "title"))
        v.addWidget(ElideLabel(Path(path).name, "muted"))
        self.url = recstatus.phone_link(win.engine, path)
        if not self.url:
            on = bool(win.settings.get("companion.enabled"))
            inside = any(_inside(path, getattr(win.engine.dp, a)) for a in recstatus.SHARE_ROOTS.values())
            why = (tr("Only a video in the Recordings or Clips folder can be sent to a phone.") if on and inside is False
                   else tr("The phone app is switched off. Switch it on in Settings, pair your phone once, then send the recording.")
                   if not on else tr("The phone app is not running at the moment. Look at Settings, Phone app."))
            fix = button(tr("Open the setting"), rtl.icon_name("chevron-right"), "primary", tr("Open the Phone app setting"))
            fix.clicked.connect(lambda: (self.reject(), do_fix(win, {"action": "setting", "arg": "companion.enabled"})))
            v.addWidget(_empty("smartphone", tr("Not ready to send"), why, None if (on and inside is False) else fix))
        else:
            import qrcode
            buf = io.BytesIO()
            qrcode.make(self.url, box_size=8, border=2).save(buf, "PNG")
            pm = QPixmap()
            pm.loadFromData(buf.getvalue())
            qr = QLabel()
            qr.setPixmap(pm.scaled(220, 220, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            qr.setAlignment(Qt.AlignCenter)
            qr.setAccessibleName(tr("Code for the phone to scan"))
            v.addWidget(qr, 0, Qt.AlignHCenter)
            tip = label(tr("Scan this with a phone that is paired with the app and on the same Wi-Fi: the recording plays there, and the "
                        "phone's browser can save it. There is no key in this code; a phone that is not paired is asked to pair first."),
                        "muted", wrap=True)
            v.addWidget(tip)
            row = QHBoxLayout()
            link = ElideLabel(self.url, "small")
            row.addWidget(link, 1)
            cp = button(tr("Copy link"), "copy", "", tr("Copy the link, to open it on the phone another way"))
            cp.clicked.connect(self._copy)
            row.addWidget(cp)
            v.addLayout(row)
        close = button(tr("Close"), "x", "ghost")
        close.clicked.connect(self.accept)
        v.addWidget(close, 0, Qt.AlignRight)

    def _copy(self) -> None:
        QGuiApplication.clipboard().setText(self.url or "")
        self.win.toast(tr("Link copied"), "success")


def _inside(path, folder) -> bool:
    try:
        Path(path).resolve().relative_to(Path(folder).resolve())
        return True
    except (ValueError, OSError, RuntimeError):
        return False


def send_to_phone(win, path) -> None:
    SendToPhoneDialog(win, path).exec()


def confirm_delete(win, paths, parent=None) -> list[Path] | None:
    """Before deleting by hand. Files marked "Keep for ever" are asked about specifically: the answer is
    the list to delete (the kept ones only when the user said so in as many words), or None when cancelled.
    Files that are not kept are returned without a question: the caller asks its own."""
    files = [Path(p) for p in paths]
    keep = recstatus.kept(win.db)
    marked = [f for f in files if f in keep]
    if not marked:
        return files
    others = [f for f in files if f not in keep]
    n = len(marked)
    box = QMessageBox(parent or (win if isinstance(win, QWidget) else None))
    box.setIcon(QMessageBox.Warning)
    box.setWindowTitle(tr("Marked Keep for ever"))
    names = "\n".join(["•  " + f.name for f in marked[:6]] + ([tr("•  and {n} more", n=n - 6)] if n > 6 else []))
    if n == 1:
        head = tr("This recording is marked Keep for ever:")
        tail = tr("You marked it so that nothing would remove it. Deleting sends it to the Recycle Bin and takes the mark away. "
                  "The chat and gifts of the live are not deleted.")
    else:
        head = ntr("{n} of these is marked Keep for ever:", "{n} of these are marked Keep for ever:", n)
        tail = tr("You marked them so that nothing would remove them. Deleting sends them to the Recycle Bin and takes the mark away. "
                  "The chat and gifts of the live are not deleted.")
    box.setText("\n\n".join((head, names, tail)))
    spare = box.addButton(tr("Leave it alone") if n == 1 and not others else tr("Delete only the others") if others else tr("Leave them alone"),
                          QMessageBox.AcceptRole)
    every = box.addButton(tr("Delete it anyway") if n == 1 else tr("Delete the kept ones too"), QMessageBox.DestructiveRole)
    cancel = box.addButton(QMessageBox.Cancel)
    box.setDefaultButton(spare)
    box.setEscapeButton(cancel)
    box.exec()
    hit = box.clickedButton()
    if hit is every:
        for f in marked:
            try:
                recstatus.set_kept(win.db, f, False)
            except Exception:  # noqa: BLE001 - then it stays marked, and stays
                files = [x for x in files if x != f]
        return files
    if hit is spare:
        return others
    return None


__all__ = ["RecordingStatusCard", "MissedLivesList", "SendToPhoneDialog", "add_recording_actions", "confirm_delete",
           "do_fix", "send_to_phone", "toggle_keep"]
