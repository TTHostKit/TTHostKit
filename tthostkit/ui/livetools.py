"""The screens of the live tools: the go-live checklist and weekly plan, voice alerts, the giveaway
picker and chat polls (two tabs of the co-pilot), and the maker of clips with captions.

Entry points for the rest of the app:
    open_checklist(win, account_id)                 "Before you go live"
    open_voice(win)                                 what is spoken during a live
    open_clip_maker(win, broadcast, start, end)     a clip with the chat burned in as captions

Reading chat logs, asking ffmpeg what it can do and cutting a clip all run on worker threads and come
back through signals. The app only reads a live: nothing here posts to a chat, and the screens say so."""
from __future__ import annotations

import threading
import time
from bisect import bisect_left
from pathlib import Path

from PySide6.QtCore import QRect, QRectF, QSize, Qt, QTime, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QGuiApplication, QPainter
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMessageBox,
                               QPlainTextEdit, QProgressBar, QPushButton, QScrollArea, QSizePolicy, QSlider, QSpinBox,
                               QTimeEdit, QVBoxLayout, QWidget)

from .. import cards, clips, erase, games, hostdata, i18n, overlay, paths, plat, schedule, voice
from .. import insights as ins
from ..logic import who as who_text
from .widgets import (Card, CardHeader, ElideLabel, EmptyState, FlowBox, Segmented, T, Toggle, add_account, button, flatten,
                      label, reflow_row, save_ui_state, ui_state)
from ..i18n import tr, ntr, N_
from . import rtl


def _kept_out(db):
    return lambda uid, h="": erase.kept_out(db, uid, h)


def _raise(dlg: QWidget, on_top: bool) -> None:
    if on_top:  # opened from the co-pilot, which is always on top: the new window must not open behind it
        dlg.setWindowFlag(Qt.WindowStaysOnTopHint, True)


def ask(win, title: str, text: str, yes: str, on_top: bool = False) -> bool:
    """A yes/no question with the safe answer as the default. Returns True for yes."""
    box = QMessageBox(win)
    box.setIcon(QMessageBox.Question)
    box.setWindowTitle(title)
    box.setText(text)
    go = box.addButton(yes, QMessageBox.AcceptRole)
    no = box.addButton(tr("Cancel"), QMessageBox.RejectRole)
    box.setDefaultButton(no)
    _raise(box, on_top)
    box.exec()
    return box.clickedButton() is go


def _scroll_body(dlg: QDialog, margins=(18, 14, 18, 14)) -> QVBoxLayout:
    outer = QVBoxLayout(dlg)
    outer.setContentsMargins(0, 0, 0, 0)
    body = QWidget()
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    sa.setFrameShape(QScrollArea.NoFrame)
    sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    sa.setWidget(body)
    outer.addWidget(sa)
    v = QVBoxLayout(body)
    v.setContentsMargins(*margins)
    v.setSpacing(12)
    return v


class ElideCheck(QCheckBox):
    """A tick box whose long text is shortened with … (the whole text is in the tooltip)."""

    def __init__(self, text: str):
        super().__init__()
        self._full = text
        self.setToolTip(text)
        self.setAccessibleName(text)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.setMinimumWidth(80)
        self._apply()

    def _apply(self) -> None:
        self.setText(self.fontMetrics().elidedText(self._full, Qt.ElideRight, max(20, self.width() - 34)).replace("&", "&&"))

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self._apply()


# ==== Before you go live =========================================================================
class ChecklistDialog(QDialog):
    _best = Signal(int, object)   # account id, schedule.best_time result

    def __init__(self, win, account_id: int | None = None):
        super().__init__(win)
        self.win, self.db, self.engine, self.settings = win, win.db, win.engine, win.settings
        self.setWindowTitle(tr("Before you go live"))
        self.resize(940, 680)
        self.setMinimumSize(560, 440)
        self.acc: dict | None = None
        self.plan: dict = schedule.new_plan()
        self.ticks: dict = {"ids": [], "live": None}
        v = _scroll_body(self)
        head = FlowBox(spacing=12)
        head.add(label(tr("Before you go live"), "title"))
        self.pick = QComboBox()
        self.pick.setMinimumWidth(200)
        self.pick.setToolTip(tr("Each account has its own checklist and weekly plan"))
        self.pick.setAccessibleName(tr("Account"))
        accs = self.db.accounts()
        for a in accs:
            add_account(self.pick, a, flatten(who_text(a.get("nickname"), a["handle"])))
        head.add(self.pick)
        v.addWidget(head)
        if not accs:
            v.addWidget(EmptyState("user-plus", tr("Add an account first"),
                                   tr("The checklist and the weekly plan belong to an account. Add yours on the Accounts page.")))
            v.addStretch(1)
            return
        row, lay = reflow_row(820)
        v.addWidget(row)

        # -- the checklist
        c = Card()
        self.untick = button(tr("Untick all"), "rotate-ccw", "ghost", tr("Clear every tick, ready for the next live"))
        self.untick.clicked.connect(self._untick_all)
        c.add(CardHeader(tr("Checklist"), "check", tr("Ticks clear themselves when the live is over"), [self.untick]))
        self.progress_lbl = label("", "h3")
        c.add(self.progress_lbl)
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(6)
        self.bar.setAccessibleName(tr("Checklist progress"))
        c.add(self.bar)
        self.rows_box = QWidget()
        self.rows = QVBoxLayout(self.rows_box)
        self.rows.setContentsMargins(0, 0, 0, 0)
        self.rows.setSpacing(2)
        c.add(self.rows_box)
        add = QHBoxLayout()
        add.setSpacing(8)
        self.new_item = QLineEdit()
        self.new_item.setPlaceholderText(tr("Add your own line, for example: Ring light on"))
        self.new_item.setMaxLength(schedule.MAX_TEXT)
        self.new_item.setAccessibleName(tr("New checklist line"))
        self.new_item.setToolTip(tr("Type a line and press Enter"))
        self.new_item.returnPressed.connect(self._add_item)
        add.addWidget(self.new_item, 1)
        ab = button(tr("Add"), "plus", "", tr("Add this line to the end of the checklist"))
        ab.clicked.connect(self._add_item)
        add.addWidget(ab)
        c.add(add)
        std = button(tr("Put back the standard list"), "", "ghost", tr("Replace your checklist with the standard lines"))
        std.clicked.connect(self._standard)
        foot = FlowBox()
        foot.add(std)
        c.add(foot)
        c.lay.addStretch(1)
        lay.addWidget(c, 3)

        # -- the weekly plan
        p = Card()
        p.add(CardHeader(tr("Weekly plan"), "clock", tr("The days and times you mean to go live, in your local time")))
        self.next_lbl = label("", "h3", wrap=True)
        p.add(self.next_lbl)
        self.last_lbl = label("", "small", wrap=True)
        p.add(self.last_lbl)
        self.slots_box = QWidget()
        self.slots = QVBoxLayout(self.slots_box)
        self.slots.setContentsMargins(0, 0, 0, 0)
        self.slots.setSpacing(2)
        p.add(self.slots_box)
        form = FlowBox(spacing=8)
        self.day = QComboBox()
        for i, d in enumerate(i18n.weekday_names()):      # Monday first, as schedule.WEEKDAYS
            self.day.addItem(d, i)
        self.day.setCurrentIndex(time.localtime().tm_wday)
        self.day.setToolTip(tr("Day of the week"))
        self.day.setAccessibleName(tr("Day of the week"))
        form.add(self.day)
        self.at = QTimeEdit(QTime(19, 0))
        self.at.setDisplayFormat("HH:mm")
        self.at.setToolTip(tr("Start time, in your local time"))
        self.at.setAccessibleName(tr("Start time"))
        form.add(self.at)
        self.mins = QSpinBox()
        self.mins.setRange(5, 720)
        self.mins.setSingleStep(15)
        self.mins.setValue(60)
        self.mins.setSuffix(tr(" min"))  # i18n: after a number in a box: 60 min (minutes); keep the space
        self.mins.setToolTip(tr("How long you plan to be live"))
        self.mins.setAccessibleName(tr("Planned length in minutes"))
        form.add(self.mins)
        self.note = QLineEdit()
        self.note.setPlaceholderText(tr("Topic (optional)"))
        self.note.setMaxLength(schedule.MAX_TEXT)
        self.note.setMinimumWidth(140)
        self.note.setToolTip(tr("A few words about this slot; shown in its reminder"))
        self.note.setAccessibleName(tr("Topic of this slot"))
        self.note.returnPressed.connect(self._add_slot)
        form.add(self.note)
        sb = button(tr("Add slot"), "plus", "", tr("Add this day and time to the weekly plan"))
        sb.clicked.connect(self._add_slot)
        form.add(sb)
        p.add(form)
        rem = FlowBox(spacing=8)
        rl = label(tr("Remind me"))
        rl.setMinimumHeight(30)
        rem.add(rl)
        self.lead = QSpinBox()
        self.lead.setRange(0, 240)
        self.lead.setSingleStep(5)
        self.lead.setSuffix(tr(" min before"))  # i18n: after "Remind me" and a number in a box: Remind me [15 min before]; keep the space
        self.lead.setSpecialValueText(tr("never"))  # i18n: after "Remind me", in place of the number: Remind me [never]
        self.lead.setValue(int(self.settings.get("schedule.remind_minutes")))
        self.lead.setToolTip(tr("An alert this long before each planned slot. It is the same for every account."))
        self.lead.setAccessibleName(tr("Reminder lead time in minutes"))
        self.lead.valueChanged.connect(lambda n: self.settings.set("schedule.remind_minutes", int(n)))
        rem.add(self.lead)
        p.add(rem)
        best = Card(flat=True)
        best.add(label(tr("Suggested time"), "h3"))
        self.best_lbl = label(tr("Working it out…"), "muted", wrap=True)
        best.add(self.best_lbl)
        self.best_btn = button(tr("Add this time to my plan"), "plus", "ghost", tr("Add the suggested day and hour as a weekly slot"))
        self.best_btn.clicked.connect(self._add_best)
        self.best_btn.hide()
        bf = FlowBox()
        bf.add(self.best_btn)
        best.add(bf)
        p.add(best)
        p.lay.addStretch(1)
        lay.addWidget(p, 2)
        v.addStretch(1)

        self._best_for: dict | None = None
        self._best.connect(self._show_best)
        idx = self.pick.findData(account_id) if account_id else -1
        if idx < 0:
            mine = self.db.account(handle=str(self.settings.get("copilot.my_handle") or "").lstrip("@")) if self.settings.get("copilot.my_handle") else None
            idx = self.pick.findData(mine["id"]) if mine else 0
        self.pick.setCurrentIndex(max(0, idx))
        self.pick.currentIndexChanged.connect(lambda _i: self._load())
        self._load()

    # -- loading -------------------------------------------------------------------------
    def _load(self) -> None:
        aid = self.pick.currentData()
        self.acc = self.db.account(aid) if aid else None
        if not self.acc:
            return
        self.plan = schedule.load(self.db, aid)
        self.ticks = schedule.load_ticks(self.db, self.acc)
        self._draw_items()
        self._draw_plan()
        self.best_lbl.setText(tr("Working it out…"))
        self.best_btn.hide()
        db = self.db

        def work() -> None:
            try:
                bl = [b for b in hostdata.grouped(db, aid)[:200] if not b["open"]]
                res = schedule.best_time([hostdata.load_analysis(b) for b in bl])
            except Exception as e:  # noqa: BLE001 - shown in the window
                res = {"ok": False, "lives": 0, "text": tr("The suggestion could not be worked out: {e}", e=e)}
            try:
                self._best.emit(aid, res)
            except RuntimeError:
                pass  # the window was closed
        threading.Thread(target=work, name="best-time", daemon=True).start()

    def _show_best(self, aid: int, res: dict) -> None:
        if aid != self.pick.currentData():
            return
        self._best_for = res if res.get("ok") else None
        self.best_lbl.setText(res.get("text") or "")
        have = bool(self._best_for) and not any(s["weekday"] == res["weekday"] and s["time"] == f"{res['hour']:02d}:00"
                                                for s in self.plan["slots"])
        self.best_btn.setVisible(have)

    def _save(self) -> None:
        if self.acc:
            schedule.save(self.db, self.acc["id"], self.plan)

    # -- the checklist -------------------------------------------------------------------
    @staticmethod
    def _clear(lay) -> None:
        while lay.count():
            it = lay.takeAt(0)
            w = it.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()

    def _draw_items(self) -> None:
        self._clear(self.rows)
        ticked = set(self.ticks.get("ids") or [])
        items = self.plan["items"]
        if not items:
            self.rows.addWidget(EmptyState("check", tr("The checklist is empty"), tr("Add your own lines below, or put back the standard list."),
                                           compact=True))
        for i, it in enumerate(items):
            row = QWidget()
            h = QHBoxLayout(row)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(2)
            cb = ElideCheck(it["text"])
            cb.setChecked(it["id"] in ticked)
            cb.toggled.connect(lambda on, iid=it["id"]: self._tick(iid, on))
            h.addWidget(cb, 1)
            for text, tip, name, fn, ok in (
                    ("↑", tr("Move this line up"), tr("Move this line up: {text}", text=it["text"]),
                     lambda _=False, iid=it["id"]: self._move(iid, -1), i > 0),
                    ("↓", tr("Move this line down"), tr("Move this line down: {text}", text=it["text"]),
                     lambda _=False, iid=it["id"]: self._move(iid, 1), i < len(items) - 1)):
                b = button(text, "", "ghost", tip)
                b.setFixedWidth(30)
                b.setAccessibleName(name)
                b.setEnabled(ok)
                b.clicked.connect(fn)
                h.addWidget(b)
            eb = button("", "pencil", "ghost", tr("Change the words of this line"))
            eb.setAccessibleName(tr("Change the words of: {text}", text=it['text']))
            eb.clicked.connect(lambda _=False, iid=it["id"], txt=it["text"]: self._rename(iid, txt))
            h.addWidget(eb)
            rb = button("", "trash", "ghost", tr("Remove this line from the checklist"))
            rb.setAccessibleName(tr("Remove the line: {text}", text=it['text']))
            rb.clicked.connect(lambda _=False, iid=it["id"], txt=it["text"]: self._remove(iid, txt))
            h.addWidget(rb)
            self.rows.addWidget(row)
        self._draw_progress()

    def _draw_progress(self) -> None:
        done, total = schedule.progress(self.plan, self.ticks)
        live = bool(self.acc and self.acc.get("is_live"))
        if not total:
            text = tr("Nothing on the list yet")
        elif done == total:
            text = tr("All {total} ticked: you are ready", total=total) if not live else tr("All {total} ticked", total=total)
        else:
            text = tr("{done} of {total} ticked", done=done, total=total)
        self.progress_lbl.setText(" · ".join((text, tr("this live is on now"))) if live else text)
        self.bar.setRange(0, max(1, total))
        self.bar.setValue(done)
        self.untick.setEnabled(done > 0)

    def _tick(self, item_id: str, on: bool) -> None:
        if self.acc:
            self.acc = self.db.account(self.acc["id"]) or self.acc   # is it live by now?
            self.ticks = schedule.save_tick(self.db, self.acc, item_id, on)
            self._draw_progress()

    def _untick_all(self) -> None:
        if self.acc:
            self.ticks = schedule.clear_ticks(self.db, self.acc)
            self._draw_items()

    def _add_item(self) -> None:
        if schedule.add_item(self.plan, self.new_item.text()) is None:
            if self.new_item.text().strip():
                self.win.toast(tr("The checklist is full ({max_items} lines). Remove one first.", max_items=schedule.MAX_ITEMS), "warning")
            return
        self.new_item.clear()
        self._save()
        self._draw_items()

    def _move(self, item_id: str, by: int) -> None:
        if schedule.move_item(self.plan, item_id, by):
            self._save()
            self._draw_items()

    def _rename(self, item_id: str, text: str) -> None:
        new, ok = QInputDialog.getText(self, tr("Change this line"), tr("Checklist line"), QLineEdit.Normal, text)
        if ok and schedule.rename_item(self.plan, item_id, new):
            self._save()
            self._draw_items()

    def _remove(self, item_id: str, text: str) -> None:
        if not ask(self, tr("Remove this line?"), tr("Remove \"{text}\" from the checklist?\n\nYour other lines and your weekly plan stay as they are.", text=text),
                   tr("Remove")):
            return
        if schedule.remove_item(self.plan, item_id):
            self._save()
            self._draw_items()

    def _standard(self) -> None:
        if not ask(self, tr("Put back the standard list?"),
                   tr("This replaces your checklist with the {count} standard lines and clears the ticks.\n\nLines you wrote yourself are removed. Your weekly plan is not changed.", count=len(schedule.DEFAULT_CHECKLIST)), tr("Replace my checklist")):
            return
        self.plan["items"] = schedule.new_plan()["items"]
        self._save()
        self._untick_all()

    # -- the weekly plan -----------------------------------------------------------------
    def _draw_plan(self) -> None:
        self._clear(self.slots)
        now = time.time()
        slots = self.plan["slots"]
        nxt = schedule.next_slot(self.plan, now)
        if nxt:
            self.next_lbl.setText(" · ".join(x for x in (tr("Next: {when}", when=schedule.when_text(nxt[0], now)), nxt[1].get("note")) if x))
        else:
            self.next_lbl.setText(tr("Nothing planned yet"))
        rep = schedule.last_slot_report(self.plan, schedule.live_spans(self.db, self.acc["id"], now - 9 * 86400), now) if self.acc and slots else None
        if rep is None:
            self.last_lbl.setText("")
        else:
            when = schedule.when_text(rep["start"], now)
            if rep["state"] == "happened":
                went = time.strftime("%H:%M", time.localtime(rep["live"][0]))
                self.last_lbl.setText(tr("Last planned slot, {when}: you went live at {went}.", when=when, went=went))
            elif rep["state"] == "running":
                self.last_lbl.setText(tr("The slot planned for {when} is on now, and no live has been seen yet.", when=when))
            else:
                self.last_lbl.setText(tr("Last planned slot, {when}: no live was seen. A live this app did not notice is not counted.", when=when))
        self.last_lbl.setVisible(rep is not None)
        if not slots:
            self.slots.addWidget(EmptyState("clock", tr("No slots yet"), tr("Add the days and times you mean to go live. "
                                            "You get a reminder before each one, and the plan shows whether the last one happened."), compact=True))
        for s in slots:
            row = QWidget()
            h = QHBoxLayout(row)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(6)
            t = ElideLabel(schedule.slot_text(s) + (f" · {s['note']}" if s.get("note") else ""), mode=Qt.ElideRight)
            t.setMinimumHeight(30)
            h.addWidget(t, 1)
            rb = button("", "trash", "ghost", tr("Remove this slot from the weekly plan"))
            rb.setAccessibleName(tr("Remove the slot {slot_text}", slot_text=schedule.slot_text(s)))
            rb.clicked.connect(lambda _=False, sid=s["id"], txt=schedule.slot_text(s): self._remove_slot(sid, txt))
            h.addWidget(rb)
            self.slots.addWidget(row)
        if self._best_for is not None:
            self._show_best(self.pick.currentData(), self._best_for)

    def _add_slot(self) -> None:
        if schedule.add_slot(self.plan, int(self.day.currentData()), self.at.time().toString("HH:mm"), self.mins.value(),
                             self.note.text()) is None:
            self.win.toast(tr("That day and time is already in the plan") if len(self.plan["slots"]) < schedule.MAX_SLOTS
                           else tr("The plan is full. Remove a slot first."), "warning")
            return
        self.note.clear()
        self._save()
        self._draw_plan()

    def _add_best(self) -> None:
        b = self._best_for
        if b and schedule.add_slot(self.plan, b["weekday"], f"{b['hour']:02d}:00", 60) is not None:
            self._save()
            self._draw_plan()

    def _remove_slot(self, slot_id: str, text: str) -> None:
        if not ask(self, tr("Remove this slot?"), tr("Remove {text} from the weekly plan?\n\nNo more reminders are sent for it. Your checklist and your saved lives are not touched.", text=text), tr("Remove")):
            return
        if schedule.remove_slot(self.plan, slot_id):
            self._save()
            self._draw_plan()


def open_checklist(win, account_id: int | None = None, on_top: bool = False) -> ChecklistDialog:
    """Open "Before you go live" for an account (the user's own account, or the first, when None)."""
    dlg = ChecklistDialog(win, account_id)
    dlg.setAttribute(Qt.WA_DeleteOnClose, True)
    _raise(dlg, on_top)
    dlg.show()
    dlg.raise_()
    return dlg


# ==== Voice alerts ==============================================================================
# Marked for translation here, translated where the window draws them.
VOICE_ROWS = [("gift", N_("A gift arrives"), N_("\"Maya sent a Lion\", for gifts at or above the size below")),
              ("supporter", N_("A top supporter arrives"), N_("\"Maya is here\", for the segments chosen in Settings → Live helpers")),
              ("follower", N_("A new follower"), N_("\"Maya followed\". In a busy live this is a lot of talking")),
              ("question", N_("A question in chat"), N_("The question is read out"))]
VOICE_MODES = [("off", N_("Nothing")),   # i18n: what happens when an alert arrives: nothing is said and no sound is played
               ("speak", N_("Say it")), ("sound", N_("Short sound"))]


class VoiceDialog(QDialog):
    def __init__(self, win, changed=None):
        super().__init__(win)
        self.win, self.settings = win, win.settings
        self._changed = changed
        self.setWindowTitle(tr("Voice alerts"))
        self.resize(560, 640)
        self.setMinimumSize(420, 380)
        s = self.settings
        v = _scroll_body(self)
        v.addWidget(label(tr("Voice alerts"), "title"))
        v.addWidget(label(tr("While the co-pilot is open for a live, this computer can say what happens, so you do not have to look. "
                          "It is only heard here: nothing is said or sent to the live itself."), "muted", wrap=True))
        c = Card()
        self.on = Toggle(bool(s.get("voice.enabled")))
        self.on.setAccessibleName(tr("Speak alerts during a live"))
        self.on.setToolTip(tr("Switch voice and sound alerts on or off"))
        self.on.toggled.connect(lambda on: self._set("voice.enabled", bool(on)))
        self.mute = QCheckBox(tr("Muted for now"))
        self.mute.setChecked(bool(s.get("voice.muted")))
        self.mute.setToolTip(tr("Silences speech and sounds without changing your choices. The speaker button on the co-pilot does the same."))
        self.mute.toggled.connect(lambda on: self._set("voice.muted", bool(on)))
        c.add(CardHeader(tr("Speak alerts during a live"), "volume", "", [self.mute, self.on]))
        self.combos: dict[str, QComboBox] = {}
        for key, title, tip in ((k, tr(a), tr(b)) for k, a, b in VOICE_ROWS):
            row = QHBoxLayout()
            row.setSpacing(10)
            col = QVBoxLayout()
            col.setSpacing(0)
            col.addWidget(label(title, "h3"))
            col.addWidget(label(tip, "small", wrap=True))
            row.addLayout(col, 1)
            cb = QComboBox()
            for k, text in VOICE_MODES:
                cb.addItem(tr(text), k)
            cb.setCurrentIndex(max(0, cb.findData(str(s.get(f"voice.{key}")))))
            cb.setAccessibleName(title)
            cb.setToolTip(tr("Say it aloud, play a short sound, or do nothing"))
            cb.currentIndexChanged.connect(lambda _i, k=key, w=cb: self._set(f"voice.{k}", w.currentData()))
            self.combos[key] = cb
            row.addWidget(cb)
            c.add(row)
            if key == "gift":
                gr = FlowBox(spacing=8)
                gl = label(tr("Only gifts worth at least"), "small")
                gl.setMinimumHeight(30)
                gr.add(gl)
                self.gift_min = QSpinBox()
                self.gift_min.setRange(0, 1000000)
                self.gift_min.setSingleStep(10)
                self.gift_min.setSuffix(tr(" diamonds"))  # i18n: after "Only gifts worth at least" and a number in a box; keep the space
                self.gift_min.setValue(int(s.get("voice.gift_min")))
                self.gift_min.setAccessibleName(tr("Smallest gift that is announced, in diamonds"))
                self.gift_min.setToolTip(tr("Smaller gifts stay silent, so a stream of small gifts does not talk over you"))
                self.gift_min.valueChanged.connect(lambda n: self._set("voice.gift_min", int(n)))
                gr.add(self.gift_min)
                c.add(gr)
        v.addWidget(c)

        vc = Card()
        self.test = button(tr("Test"), "play", "primary", tr("Say a sample line now, even when muted"))
        self.test.clicked.connect(self._test)
        vc.add(CardHeader(tr("The voice"), "sliders", "", [self.test]))
        self.state = label("", "small", wrap=True)
        vc.add(self.state)
        r1 = FlowBox(spacing=10)
        l1 = label(tr("Voice"))
        l1.setMinimumHeight(30)
        r1.add(l1)
        self.voice_pick = QComboBox()
        self.voice_pick.setMinimumWidth(220)
        self.voice_pick.setAccessibleName(tr("Voice"))
        self.voice_pick.setToolTip(tr("The voices installed on this computer"))
        r1.add(self.voice_pick)
        vc.add(r1)
        self.vol = self._slider(vc, tr("Volume"), tr("Volume of the voice"), 0, 100, int(s.get("voice.volume")), "voice.volume", "{} %")
        self.speed = self._slider(vc, tr("Speed"), tr("Speed of the voice"), -10, 10, int(s.get("voice.speed")), "voice.speed", "{:+d}")
        r2 = FlowBox(spacing=10)
        l2 = label(tr("Pause between lines"))
        l2.setMinimumHeight(30)
        r2.add(l2)
        self.gap = QSpinBox()
        self.gap.setRange(0, 30)
        self.gap.setSuffix(tr(" s"))  # i18n: seconds, after a number in a box: 3 s; keep the space
        self.gap.setValue(int(round(float(s.get("voice.gap")))))
        self.gap.setAccessibleName(tr("Pause between spoken lines in seconds"))
        self.gap.setToolTip(tr("Silence left after each line, so alerts never run together"))
        self.gap.valueChanged.connect(lambda n: self._set("voice.gap", float(n)))
        r2.add(self.gap)
        l3 = label(tr("Lines that may wait"))
        l3.setMinimumHeight(30)
        r2.add(l3)
        self.cap = QSpinBox()
        self.cap.setRange(1, 30)
        self.cap.setValue(int(s.get("voice.queue")))
        self.cap.setAccessibleName(tr("Most lines that may wait to be spoken"))
        self.cap.setToolTip(tr("When more lines than this are waiting, the oldest is dropped, so a gift storm never talks for minutes"))
        self.cap.valueChanged.connect(lambda n: self._set("voice.queue", int(n)))
        r2.add(self.cap)
        vc.add(r2)
        vc.add(label(tr("Names are read as the viewer wrote them, without emoji. People you have erased are never named."), "small", wrap=True))
        v.addWidget(vc)
        v.addStretch(1)
        QTimer.singleShot(0, self._fill_voices)

    def _slider(self, card: Card, name: str, tip: str, lo: int, hi: int, value: int, key: str, fmt: str) -> QSlider:
        row = QHBoxLayout()
        row.setSpacing(10)
        nl = label(name)
        nl.setMinimumWidth(60)
        row.addWidget(nl)
        sl = QSlider(Qt.Horizontal)
        sl.setRange(lo, hi)
        sl.setValue(value)
        sl.setAccessibleName(name)
        sl.setToolTip(tip)
        val = label(fmt.format(value), "small")
        val.setMinimumWidth(44)
        val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        sl.valueChanged.connect(lambda n: (val.setText(fmt.format(n)), self._set(key, int(n))))
        row.addWidget(sl, 1)
        row.addWidget(val)
        card.add(row)
        return sl

    def _set(self, key: str, value) -> None:
        self.settings.set(key, value)
        if key == "voice.muted" and value:
            try:
                voice.speaker(self.settings).hush()
            except Exception:  # noqa: BLE001
                pass
        if self._changed is not None:
            try:
                self._changed()
            except RuntimeError:
                self._changed = None   # the co-pilot that asked has been closed

    def _fill_voices(self) -> None:
        sp = voice.speaker(self.settings)
        ok, why = sp.available()
        self.voice_pick.blockSignals(True)
        self.voice_pick.clear()
        self.voice_pick.addItem(tr("Your system's default voice"), "")
        for n in sp.voices():
            self.voice_pick.addItem(n, n)
        self.voice_pick.setCurrentIndex(max(0, self.voice_pick.findData(str(self.settings.get("voice.name") or ""))))
        self.voice_pick.blockSignals(False)
        self.voice_pick.currentIndexChanged.connect(lambda _i: self._set("voice.name", self.voice_pick.currentData() or ""))
        for w in (self.voice_pick, self.vol, self.speed):
            w.setEnabled(ok)
        self.state.setText("" if ok else why)
        self.state.setVisible(not ok)
        self.test.setToolTip(tr("Say a sample line now, even when muted") if ok else tr("Play the sample sound (this computer has no voice)"))

    def _test(self) -> None:
        sp = voice.speaker(self.settings)
        if sp.available()[0]:
            sp.say(voice.gift_line({"nickname": "Maya"}, "Lion"), force=True)
        elif not voice.play_sound("gift"):
            self.win.toast(tr("This computer could not play a sound"), "warning")


def open_voice(win, on_top: bool = False, changed=None) -> VoiceDialog:
    dlg = VoiceDialog(win, changed)
    dlg.setAttribute(Qt.WA_DeleteOnClose, True)
    _raise(dlg, on_top)
    dlg.show()
    dlg.raise_()
    return dlg


# ==== Giveaway and poll: two tabs of the co-pilot =================================================
def current_events(engine, db, account_id: int | None, handle: str) -> tuple[list[dict], str]:
    """Everything read of the live that is on now: (records, where they came from).
    "saved" = the live's saved chat, which holds the whole live; "recent" = only the latest lines the app
    keeps in memory, because saving chat is off; "none" = the app is not connected to this live."""
    if account_id:
        bl = hostdata.grouped(db, account_id)
        if bl and bl[0]["open"]:
            logs = [p for p in bl[0]["logs"] if Path(p).is_file()]
            if logs:
                return ins.load_events(logs, slim=True), "saved"
    buf = engine.chat_buffers.get(handle)
    if buf is None:
        return [], "none"
    from .copilot import to_record
    return [r for r in (to_record(k, p) for k, p in list(buf)) if r], "recent"


class _ToolPage(QScrollArea):
    """A scrolling page inside the co-pilot (it takes the co-pilot's own dark look)."""

    def __init__(self, cp):
        super().__init__(cp)
        self.cp, self.win, self.db, self.engine, self.settings = cp, cp.win, cp.db, cp.engine, cp.settings
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        body = QWidget()
        self.setWidget(body)
        self.v = QVBoxLayout(body)
        self.v.setContentsMargins(0, 2, 12, 0)
        self.v.setSpacing(7)

    @staticmethod
    def head(text: str) -> ElideLabel:
        h = ElideLabel(text, mode=Qt.ElideRight)
        h.setProperty("role", "h")
        return h

    @staticmethod
    def dim(text: str = "") -> QLabel:
        d = QLabel(text)
        d.setProperty("role", "dim")
        d.setWordWrap(True)
        d.setTextFormat(Qt.PlainText)
        return d

    @staticmethod
    def act(text: str, tip: str, main: bool = False) -> QPushButton:
        b = QPushButton(text)
        b.setProperty("act", "main" if main else "side")
        b.setToolTip(tip)
        b.setAccessibleName(text)
        b.setCursor(Qt.PointingHandCursor)
        return b

    def fit(self) -> None:
        """Let the page be as narrow as the co-pilot: a long entry in a drop-down must not widen it."""
        for cb in self.findChildren(QComboBox):
            cb.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            cb.setMinimumContentsLength(6)
            cb.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        for w in self.findChildren(QLineEdit) + self.findChildren(QSpinBox):
            w.setMinimumWidth(60)

    def shutdown(self) -> None:
        pass



class GiveawayPanel(_ToolPage):
    _counted = Signal(int, int, int, str)     # which count, people, entries, where the chat came from
    _drawn = Signal(object, str, str)         # the draw, where the chat came from, error

    def __init__(self, cp):
        super().__init__(cp)
        self.handle, self.account_id = cp.handle, cp.account_id
        self._gen = 0
        self._busy = False
        self.last: dict | None = None
        self._shown = False
        v = self.v
        v.addWidget(self.head(tr("GIVEAWAY")))
        self.source = QComboBox()
        self.source.setAccessibleName(tr("Which live to draw from"))
        self.source.setToolTip(tr("Draw from the live that is on now, or from one of this account's saved lives"))
        self.source.addItem(tr("This live"), None)
        self._saved: list[dict] = []
        if self.account_id:
            for b in hostdata.grouped(self.db, self.account_id)[:40]:
                if b["open"] or not b["logs"]:
                    continue
                self._saved.append(b)
                self.source.addItem(i18n.fmt_date(b["start"], "weekday_time") + (f" · {b['title']}" if b.get("title") else ""),
                                    len(self._saved) - 1)
        v.addWidget(self.source)
        self.keyword = QLineEdit()
        self.keyword.setPlaceholderText(tr("Keyword viewers type, e.g. win (optional)"))
        self.keyword.setMaxLength(60)
        self.keyword.setAccessibleName(tr("Keyword viewers must comment"))
        self.keyword.setToolTip(tr("Only people who wrote this word or phrase in the chat are in. Leave empty for no keyword."))
        v.addWidget(self.keyword)
        g = QHBoxLayout()
        g.setSpacing(6)
        self.gifted = QCheckBox(tr("Sent a gift"))
        self.gifted.setToolTip(tr("Only people who sent a gift during the live are in"))
        g.addWidget(self.gifted)
        self.min_d = QSpinBox()
        self.min_d.setRange(0, 1000000)
        self.min_d.setSingleStep(10)
        # i18n: the three texts below sit in a number box after the tick box "Sent a gift": Sent a gift [of 50 + diamonds]
        self.min_d.setPrefix(tr("of "))  # i18n: before the number, see above; keep the space (may be left empty)
        self.min_d.setSuffix(tr(" + diamonds"))  # i18n: after the number: "50 + diamonds" means 50 diamonds or more; keep the space
        self.min_d.setSpecialValueText(tr("of any size"))  # i18n: in place of the number 0: Sent a gift [of any size]
        self.min_d.setAccessibleName(tr("Fewest diamonds sent in total"))
        self.min_d.setToolTip(tr("The fewest diamonds a person must have sent in total. 0 = any gift counts."))
        g.addWidget(self.min_d, 1)
        v.addLayout(g)
        self.followed = QCheckBox(tr("Followed during the live"))
        self.followed.setToolTip(tr("Only people who pressed Follow while the live was on are in"))
        v.addWidget(self.followed)
        self.match = QComboBox()
        self.match.addItem(tr("Must meet every ticked rule"), "all")
        self.match.addItem(tr("Any one ticked rule is enough"), "any")
        self.match.setAccessibleName(tr("How the rules combine"))
        self.match.setToolTip(tr("With more than one rule: must a person meet all of them, or just one?"))
        v.addWidget(self.match)
        self.weight = QComboBox()
        self.weight.addItem(tr("One entry per person"), "one")
        self.weight.addItem(tr("One entry per action"), "entries")
        self.weight.setAccessibleName(tr("How entries are counted"))
        self.weight.setToolTip(tr("Per person: everyone has the same chance. Per action: each keyword comment, gift and follow is one more entry."))
        v.addWidget(self.weight)
        self.cap = QSpinBox()
        self.cap.setRange(0, 1000)
        # i18n: the three texts below sit in a number box: [at most 10 entries each]
        self.cap.setPrefix(tr("at most "))  # i18n: before the number, see above; keep the space (may be left empty)
        self.cap.setSuffix(tr(" entries each"))  # i18n: after the number, see above; keep the space
        self.cap.setSpecialValueText(tr("no limit on entries"))  # i18n: in place of the number 0
        self.cap.setValue(10)
        self.cap.setAccessibleName(tr("Most entries one person can have"))
        self.cap.setToolTip(tr("The most entries one person can have when entries are counted per action. 0 = no cap."))
        v.addWidget(self.cap)
        self.no_prev = QCheckBox(tr("Leave out earlier winners"))
        self.no_prev.setChecked(True)
        self.no_prev.setToolTip(tr("People who have won one of this account's earlier draws cannot win again"))
        v.addWidget(self.no_prev)
        self.leave = QLineEdit()
        self.leave.setPlaceholderText(tr("Also leave out: @usernames, comma-separated"))
        self.leave.setAccessibleName(tr("Usernames to leave out"))
        self.leave.setToolTip(tr("Moderators, family, yourself on another account… The host is always left out."))
        v.addWidget(self.leave)
        n = QHBoxLayout()
        n.setSpacing(6)
        nl = QLabel(tr("Winners"))
        n.addWidget(nl)
        self.winners = QSpinBox()
        self.winners.setRange(1, 20)
        self.winners.setAccessibleName(tr("How many winners to draw"))
        self.winners.setToolTip(tr("How many different people to draw"))
        n.addWidget(self.winners)
        n.addStretch(1)
        v.addLayout(n)
        self.rule_lbl = QLabel("")
        self.rule_lbl.setProperty("role", "say")
        self.rule_lbl.setWordWrap(True)
        self.rule_lbl.setTextFormat(Qt.PlainText)
        self.rule_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.rule_lbl.setToolTip(tr("The rule in plain words. Read it out before you draw."))
        v.addWidget(self.rule_lbl)
        self.count_lbl = self.dim("")
        v.addWidget(self.count_lbl)
        self.draw_btn = self.act(tr("Draw"), tr("Pick the winner now, at random, from everyone who meets the rule"), main=True)
        self.draw_btn.clicked.connect(lambda: self._draw(""))
        v.addWidget(self.draw_btn)

        self.result = QWidget()
        rv = QVBoxLayout(self.result)
        rv.setContentsMargins(0, 4, 0, 0)
        rv.setSpacing(5)
        self.win_head = self.head(tr("WINNER"))
        rv.addWidget(self.win_head)
        self.win_lbl = QLabel("")
        self.win_lbl.setProperty("role", "big")
        self.win_lbl.setWordWrap(True)
        self.win_lbl.setTextFormat(Qt.PlainText)
        self.win_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        rv.addWidget(self.win_lbl)
        self.proof = self.dim("")
        rv.addWidget(self.proof)
        btns = FlowBox(spacing=6)
        self.redraw = self.act(tr("Re-draw"), tr("Draw again with the same rule. The first result stays in the log; this one is marked as a re-draw."))
        self.redraw.clicked.connect(self._redraw)
        btns.add(self.redraw)
        cp_btn = self.act(tr("Copy proof"), tr("Copy when, the rule, how many entered and the winner, to show your viewers"))
        cp_btn.clicked.connect(self._copy)
        btns.add(cp_btn)
        self.ov_btn = self.act(tr("Show on overlay"), tr("Show the winner's name on the Winner overlay page for your streaming software"))
        self.ov_btn.clicked.connect(self._overlay)
        self.ov_btn.setVisible(getattr(self.engine, "overlay", None) is not None)
        btns.add(self.ov_btn)
        rv.addWidget(btns)
        self.result.hide()
        v.addWidget(self.result)
        log_btn = self.act(tr("Draw log…"), tr("Every draw made for this account: when, the rule, how many entered, who won"))
        log_btn.clicked.connect(self._open_log)
        lf = FlowBox()
        lf.add(log_btn)
        v.addWidget(lf)
        v.addWidget(self.dim(tr("The app cannot write in the chat. Read the rule and the winner out yourself.")))
        v.addStretch(1)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._count)
        for sig in (self.keyword.textChanged, self.leave.textChanged, self.gifted.toggled, self.followed.toggled, self.no_prev.toggled,
                    self.min_d.valueChanged, self.cap.valueChanged, self.match.currentIndexChanged, self.weight.currentIndexChanged,
                    self.source.currentIndexChanged):
            sig.connect(lambda *_a: self._changed())
        self._counted.connect(self._show_count)
        self._drawn.connect(self._show_draw)
        self.fit()
        self._changed()

    # -- the rule ----------------------------------------------------------------------------
    def rule(self) -> dict:
        return games.make_rule(self.keyword.text(), self.gifted.isChecked(), self.min_d.value() if self.gifted.isChecked() else 0,
                               self.followed.isChecked(), self.match.currentData(), self.weight.currentData(), self.cap.value())

    def _changed(self) -> None:
        self.min_d.setEnabled(self.gifted.isChecked())
        self.cap.setEnabled(self.weight.currentData() == "entries")
        n_rules = sum((bool(self.keyword.text().strip()), self.gifted.isChecked(), self.followed.isChecked()))
        self.match.setVisible(n_rules > 1)
        self.rule_lbl.setText(games.rule_text(self.rule()))
        self.count_lbl.setText(tr("Counting…"))
        self._timer.start(500)

    def _job(self) -> dict:
        idx = self.source.currentData()
        b = self._saved[idx] if idx is not None else None
        return {"rule": self.rule(), "b": b, "host": self.handle, "aid": self.account_id,
                "leave": [x for x in self.leave.text().replace(";", ",").split(",") if x.strip()],
                "no_prev": self.no_prev.isChecked(), "winners": self.winners.value(),
                # which live, in words: written into the draw log as it is, in the language of the moment
                "live": (tr("the live on now") if b is None
                         else tr("the live of {date}", date=i18n.strftime("%d %B %Y, %H:%M", b["start"])))}

    def _load(self, job: dict) -> tuple[list[dict], str, list]:
        """On a worker thread: the live's records, where they came from, and who to leave out."""
        if job["b"] is None:
            ev, src = current_events(self.engine, self.db, job["aid"], job["host"])
        else:
            ev, src = ins.load_events(job["b"]["logs"], slim=True), "saved"
        out = list(job["leave"])
        if job["no_prev"] and job["aid"]:
            out += list(games.previous_winners(games.load_log(self.db, job["aid"], _kept_out(self.db))))
        return ev, src, out

    def _count(self) -> None:
        self._gen += 1
        gen, job = self._gen, self._job()

        def work() -> None:
            try:
                ev, src, out = self._load(job)
                rows = games.entrants(ev, job["rule"], job["host"], out, _kept_out(self.db))
                res = (gen, len(rows), sum(r["entries"] for r in rows), src)
            except Exception as e:  # noqa: BLE001 - shown on the page
                res = (gen, -1, 0, str(e) or type(e).__name__)
            try:
                self._counted.emit(*res)
            except RuntimeError:
                pass  # the co-pilot was closed
        threading.Thread(target=work, name="giveaway-count", daemon=True).start()

    @staticmethod
    def _source_note(src: str) -> str:
        """A whole sentence about where the chat came from, or ''. It follows another sentence, after a space."""
        if src == "recent":
            return tr("Saving chat is off for this account, so only the latest chat lines held in memory count.")
        if src == "none":
            return tr("The app is not connected to this live, so there is nobody to count yet.")
        return ""

    def _with_note(self, text: str, src: str) -> str:
        note = self._source_note(src)
        return f"{text} {note}" if note else text

    def _show_count(self, gen: int, people: int, entries: int, src: str) -> None:
        if gen != self._gen:
            return
        if people < 0:
            self.count_lbl.setText(tr("The chat could not be read: {src}", src=src))
        elif people == 0:
            self.count_lbl.setText(self._with_note(tr("Nobody meets this rule yet."), src))
        elif entries != people:
            self.count_lbl.setText(self._with_note(ntr("{n} person is in, with {entries} entries.", "{n} people are in, with {entries} entries.",
                                                       people, entries=i18n.fmt_int(entries)), src))
        else:
            self.count_lbl.setText(self._with_note(ntr("{n} person is in.", "{n} people are in.", people), src))
        self.draw_btn.setEnabled(not self._busy)

    # -- drawing -----------------------------------------------------------------------------
    def _draw(self, redraw_of: str) -> None:
        if self._busy:
            return
        self._busy = True
        self.draw_btn.setEnabled(False)
        self.draw_btn.setText(tr("Drawing…"))
        job = self._job()

        def work() -> None:
            d, src, err = None, "", ""
            try:
                ev, src, out = self._load(job)
                d = games.draw(ev, job["rule"], job["winners"], job["host"], out, _kept_out(self.db), redraw_of, job["live"])
                if job["aid"] and d["entrants"]:
                    games.add_to_log(self.db, job["aid"], d)
            except Exception as e:  # noqa: BLE001 - shown on the page
                err = str(e) or type(e).__name__
            try:
                self._drawn.emit(d, src, err)
            except RuntimeError:
                pass
        threading.Thread(target=work, name="giveaway-draw", daemon=True).start()

    def _show_draw(self, d, src: str, err: str) -> None:
        self._busy = False
        self.draw_btn.setEnabled(True)
        self.draw_btn.setText(tr("Draw"))
        if err or d is None:
            self.count_lbl.setText(tr("The draw could not be made: {err}", err=err))
            return
        if not d["entrants"]:
            self.count_lbl.setText(self._with_note(tr("Nobody meets this rule, so nothing was drawn."), src))
            return
        self.last = d
        self._hide_overlay()
        self.win_lbl.setText("\n".join(games.shown_name(w) for w in d["winners"]))
        n = d["entrants"]
        at, more = time.strftime("%H:%M:%S", time.localtime(d["ts"])), i18n.fmt_int(d["entries"])
        if d["redraw_of"] and d["entries"] != n:
            proof = ntr("Re-draw at {at} from {n} person ({entries} entries). Saved in the draw log.",
                        "Re-draw at {at} from {n} people ({entries} entries). Saved in the draw log.", n, at=at, entries=more)
        elif d["redraw_of"]:
            proof = ntr("Re-draw at {at} from {n} person. Saved in the draw log.", "Re-draw at {at} from {n} people. Saved in the draw log.", n, at=at)
        elif d["entries"] != n:
            proof = ntr("Drawn at {at} from {n} person ({entries} entries). Saved in the draw log.",
                        "Drawn at {at} from {n} people ({entries} entries). Saved in the draw log.", n, at=at, entries=more)
        else:
            proof = ntr("Drawn at {at} from {n} person. Saved in the draw log.", "Drawn at {at} from {n} people. Saved in the draw log.", n, at=at)
        self.proof.setText(proof)
        self.win_head.setText(tr("WINNERS") if len(d["winners"]) > 1 else tr("WINNER"))
        self.result.show()
        self._count()                       # an earlier winner may now be left out
        QTimer.singleShot(0, lambda: self.ensureWidgetVisible(self.result))

    def forget_person(self, hit) -> bool:
        """Take an erased person out of the draw this panel still shows (the last one made while it was open).
        hit(user id, username) says who they are. True when the panel changed."""
        d = self.last
        if d is None:
            return False
        kept = [w for w in d.get("winners") or [] if not hit(w.get("id"), w.get("handle"))]
        if len(kept) == len(d.get("winners") or []):
            return False
        was_shown = self._shown
        self._hide_overlay()                                 # the Winner overlay page must not go on naming them either
        if not kept:
            self.last = None                                 # Re-draw, Copy proof and the overlay have nothing to work from
            self.win_lbl.setText("")
            self.proof.setText("")
            self.result.hide()
            return True
        self.last = {**d, "winners": kept, "removed": int(d.get("removed") or 0) + len(d["winners"]) - len(kept)}
        self.win_lbl.setText("\n".join(games.shown_name(w) for w in kept))
        self.win_head.setText(tr("WINNERS") if len(kept) > 1 else tr("WINNER"))
        if was_shown:
            self._overlay()
        return True

    def _redraw(self) -> None:
        if self.last is None:
            return
        if ask(self.win, tr("Draw again?"), tr("Draw again with the same rule?\n\nThe first result stays in the draw log, and the new one is "
               "marked as a re-draw, so the log shows honestly that the draw was repeated. Nothing is deleted."), tr("Re-draw"), on_top=True):
            self._draw(self.last["id"])

    def _copy(self) -> None:
        if self.last is not None:
            QGuiApplication.clipboard().setText(games.draw_text(self.last))
            self.win.toast(tr("Copied"))

    def _overlay(self) -> None:
        if self.last is None:
            return
        if self._shown:
            self._hide_overlay()
            return
        overlay.set_extra("winner", overlay.winner_view([games.shown_name(w) for w in self.last["winners"]], self.last["entrants"]))
        self._shown = True
        self.ov_btn.setText(tr("Hide from overlay"))

    def _hide_overlay(self) -> None:
        if self._shown:
            overlay.set_extra("winner", None)
            self._shown = False
            self.ov_btn.setText(tr("Show on overlay"))

    def _open_log(self) -> None:
        log = games.load_log(self.db, self.account_id, _kept_out(self.db)) if self.account_id else []
        dlg = QDialog(self.win)
        dlg.setWindowTitle(tr("Draw log"))
        dlg.resize(560, 520)
        dlg.setMinimumSize(380, 300)
        lv = QVBoxLayout(dlg)
        lv.setContentsMargins(18, 14, 18, 14)
        lv.setSpacing(10)
        lv.addWidget(label(tr("Draw log"), "title"))
        lv.addWidget(label(tr("Every draw made for @{handle}, newest first. A re-draw is marked as one. Kept on this PC only.", handle=self.handle), "muted", wrap=True))
        if not log:
            lv.addWidget(EmptyState("gift", tr("No draws yet"), tr("Each draw you make is written here with its time, its rule, how many "
                                    "people entered and who won, so you can show it was fair.")), 1)
        else:
            box = QPlainTextEdit()
            box.setReadOnly(True)
            box.setPlainText("\n\n".join(games.draw_text(d) for d in reversed(log)))
            box.setAccessibleName(tr("Draw log"))
            lv.addWidget(box, 1)
            cb = button(tr("Copy all"), "copy", "", tr("Copy the whole log"))
            cb.clicked.connect(lambda: (QGuiApplication.clipboard().setText(box.toPlainText()), self.win.toast(tr("Copied"))))
            row = QHBoxLayout()
            row.addWidget(cb)
            row.addStretch(1)
            lv.addLayout(row)
        dlg.setAttribute(Qt.WA_DeleteOnClose, True)
        _raise(dlg, True)
        dlg.show()

    def shutdown(self) -> None:
        self._hide_overlay()


class PollBars(QWidget):
    """Live bars of a poll: one line and one bar per option."""

    ROW = 40   # the least height of one option: 18 for its line of text, the bar under it

    def __init__(self):
        super().__init__()
        self.state: dict | None = None
        self.setAccessibleName(tr("Poll results"))

    def _text_h(self) -> int:
        """The height of an option's line of text: 18 as drawn for Latin letters, more for a taller script or a bigger font."""
        fm = self.fontMetrics()
        h = fm.height()
        for o in (self.state or {}).get("options") or []:      # what the person typed may be in a taller script than the app's own
            h = max(h, fm.boundingRect(str(o.get("label") or "")).height() + 2)
        return max(18, h)

    def set(self, state: dict | None) -> None:
        self.state = state
        n = len((state or {}).get("options") or [])
        self.setFixedHeight(max(1, n) * (self.ROW - 18 + self._text_h()))
        if state:
            self.setAccessibleDescription("; ".join(tr("{label}: {votes} votes", label=o["label"], votes=o["votes"]) for o in state["options"]))
        self.update()

    def paintEvent(self, _e):
        from .copilot import ACCENT, GOLD, MUTED, PANEL, TEXT
        st = self.state
        if not st:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        fm = p.fontMetrics()
        bold = QFont(p.font())
        bold.setBold(True)
        w = self.width()
        th = self._text_h()
        row = self.ROW - 18 + th
        start, end = int(rtl.align_start(self) | Qt.AlignVCenter), int(rtl.align_end(self) | Qt.AlignVCenter)

        def at(x: float, y: float, wd: float, h: float) -> QRect:
            """The rectangle as worked out for left to right, put where it belongs now (mirrored in Arabic)."""
            return rtl.visual_rect(self, QRect(int(x), int(y), int(wd), int(h)))
        for i, o in enumerate(st["options"]):
            y = i * row
            lead = o["key"] in st["leaders"]
            right = f"{i18n.fmt_int(o['votes'])} · {o['pct']:.0f} %"
            rw = fm.horizontalAdvance(right) + 6
            p.setPen(QColor(GOLD if lead else TEXT))
            p.setFont(bold if lead else self.font())
            name = f"{o['key']}  {o['label']}" if o["key"].casefold() != o["label"].casefold() else o["label"]
            p.drawText(at(0, y + 2, max(10, w - rw - 6), th), start,
                       p.fontMetrics().elidedText(name, Qt.ElideRight, max(10, w - rw - 6)))
            p.setFont(self.font())
            p.setPen(QColor(MUTED))
            p.drawText(at(w - rw, y + 2, rw, th), end, right)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(PANEL))
            p.drawRoundedRect(QRectF(at(0, y + th + 5, w, 9)), 4.5, 4.5)
            if o["votes"]:
                p.setBrush(QColor(GOLD if lead else ACCENT))
                fill = QRectF(0, y + th + 5, max(9.0, w * o["pct"] / 100.0), 9)
                if rtl.is_rtl(self):        # the bar grows from the start of the line: from the right in Arabic
                    fill.moveRight(w)
                p.drawRoundedRect(fill, 4.5, 4.5)


class PollPanel(_ToolPage):
    def __init__(self, cp):
        super().__init__(cp)
        self.handle = cp.handle
        self.poll: games.Poll | None = None
        self._shown = False
        v = self.v
        v.addWidget(self.head(tr("POLL")))
        # -- setting it up
        self.setup = QWidget()
        sv = QVBoxLayout(self.setup)
        sv.setContentsMargins(0, 0, 0, 0)
        sv.setSpacing(7)
        self.question = QLineEdit()
        self.question.setPlaceholderText(tr("Question, e.g. What shall we eat tonight?"))
        self.question.setMaxLength(120)
        self.question.setAccessibleName(tr("Poll question"))
        self.question.setToolTip(tr("What you are asking. You say it out loud; the app cannot write in the chat."))
        sv.addWidget(self.question)
        sv.addWidget(self.dim(tr("One option per line. \"1 = Pizza\" means viewers type 1; a line with just a word means they type that word.")))
        self.options = QPlainTextEdit()
        self.options.setPlainText(tr("1 = Yes\n2 = No"))  # i18n: the two options a new poll starts with; keep "1 = " and "2 = " and the line break
        self.options.setFixedHeight(96)
        self.options.setTabChangesFocus(True)
        self.options.setAccessibleName(tr("Poll options, one per line"))
        self.options.setToolTip(tr("Up to {max_options} options. A chat line counts when it holds exactly one option as a whole word.", max_options=games.MAX_OPTIONS))
        sv.addWidget(self.options)
        r = QHBoxLayout()
        r.setSpacing(6)
        self.secs = QSpinBox()
        self.secs.setRange(10, 900)
        self.secs.setSingleStep(10)
        self.secs.setValue(60)
        self.secs.setSuffix(tr(" s"))
        self.secs.setAccessibleName(tr("How long the poll is open, in seconds"))
        self.secs.setToolTip(tr("Votes typed within this long after you press Start are counted"))
        r.addWidget(self.secs)
        self.mode = QComboBox()
        self.mode.addItem(tr("First vote counts"), "first")
        self.mode.addItem(tr("Last vote counts"), "last")
        self.mode.setAccessibleName(tr("Which vote counts when someone votes twice"))
        self.mode.setToolTip(tr("One vote per person: their first one, or their latest if they change their mind"))
        r.addWidget(self.mode, 1)
        sv.addLayout(r)
        self.say_setup = QLabel("")
        self.say_setup.setProperty("role", "say")
        self.say_setup.setWordWrap(True)
        self.say_setup.setTextFormat(Qt.PlainText)
        sv.addWidget(self.say_setup)
        self.start_btn = self.act(tr("Start poll"), tr("Start counting votes from the chat now"), main=True)
        self.start_btn.clicked.connect(self._start)
        sv.addWidget(self.start_btn)
        v.addWidget(self.setup)
        # -- while it runs, and its result
        self.running = QWidget()
        rv = QVBoxLayout(self.running)
        rv.setContentsMargins(0, 0, 0, 0)
        rv.setSpacing(7)
        self.say = QLabel("")
        self.say.setProperty("role", "say")
        self.say.setWordWrap(True)
        self.say.setTextFormat(Qt.PlainText)
        self.say.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.say.setToolTip(tr("The app cannot write in the chat, so you say this to your viewers"))
        rv.addWidget(self.say)
        self.bars = PollBars()
        rv.addWidget(self.bars)
        self.status = self.dim("")
        rv.addWidget(self.status)
        self.outcome = QLabel("")
        self.outcome.setProperty("role", "big")
        self.outcome.setWordWrap(True)
        self.outcome.setTextFormat(Qt.PlainText)
        self.outcome.hide()
        rv.addWidget(self.outcome)
        btns = FlowBox(spacing=6)
        self.end_btn = self.act(tr("End now"), tr("Stop counting votes now and show the result"))
        self.end_btn.clicked.connect(self._end)
        btns.add(self.end_btn)
        self.new_btn = self.act(tr("New poll"), tr("Set up another poll. This result is cleared from the screen."))
        self.new_btn.clicked.connect(self._new)
        btns.add(self.new_btn)
        self.ov_btn = self.act(tr("Show on overlay"), tr("Show the bars on the Poll overlay page for your streaming software"))
        self.ov_btn.clicked.connect(self._overlay)
        self.ov_btn.setVisible(getattr(self.engine, "overlay", None) is not None)
        btns.add(self.ov_btn)
        rv.addWidget(btns)
        self.running.hide()
        v.addWidget(self.running)
        v.addWidget(self.dim(tr("Votes are counted from the chat as it arrives, one per person, so the live must be on and connected.")))
        v.addStretch(1)
        self.tick = QTimer(self)
        self.tick.setInterval(500)
        self.tick.timeout.connect(self._refresh)
        self.options.textChanged.connect(self._preview)
        self.question.textChanged.connect(self._preview)
        self.fit()
        self._preview()

    def _preview(self) -> None:
        opts = games.parse_options(self.options.toPlainText())
        ok = len(opts) >= 2
        self.start_btn.setEnabled(ok)
        self.say_setup.setText(tr("Say this out loud: {text}", text=games.say_text(self.question.text(), opts)) if ok
                               else tr("Write at least two options, one per line."))

    def _start(self) -> None:
        opts = games.parse_options(self.options.toPlainText())
        if len(opts) < 2:
            return
        self.poll = games.Poll(opts, self.secs.value(), self.mode.currentData(), self.question.text(), self.handle, _kept_out(self.db))
        self.say.setText(tr("Say this out loud: {text}", text=games.say_text(self.question.text(), opts)))
        self.outcome.hide()
        self.end_btn.show()
        self.new_btn.hide()
        self.setup.hide()
        self.running.show()
        self.tick.start()
        self._refresh()

    def feed(self, rec: dict) -> None:
        if self.poll is not None and self.poll.feed(rec):
            self._refresh()

    def _refresh(self) -> None:
        if self.poll is None:
            return
        st = self.poll.state()
        self.bars.set(st)
        n = st["total"]
        parts = [ntr("{n} vote", "{n} votes", n)]      # short items, each translated whole, joined with " · "
        if st["open"]:
            parts.append(tr("{n} s left", n=int(st["remaining"])))  # i18n: seconds until the poll closes
            if self.handle not in self.engine.sessions:
                parts.append(tr("not connected to the live: no votes can arrive"))
            self.status.setText(" · ".join(parts))
        else:
            self.tick.stop()
            parts.append(tr("closed"))  # i18n: the poll is closed: no more votes are counted
            if self.poll.ignored:
                parts.append(tr("{n} line(s) named two options and were not counted", n=self.poll.ignored))
            self.status.setText(" · ".join(parts))
            self.outcome.setText(self.poll.result_text())
            self.outcome.show()
            self.end_btn.hide()
            self.new_btn.show()
        if self._shown:
            overlay.set_extra("poll", overlay.poll_view(st))

    def _end(self) -> None:
        if self.poll is not None:
            self.poll.end()
            self._refresh()

    def _new(self) -> None:
        self._hide_overlay()
        self.poll = None
        self.tick.stop()
        self.running.hide()
        self.setup.show()

    def _overlay(self) -> None:
        if self._shown:
            self._hide_overlay()
        elif self.poll is not None:
            self._shown = True
            self.ov_btn.setText(tr("Hide from overlay"))
            overlay.set_extra("poll", overlay.poll_view(self.poll.state()))

    def _hide_overlay(self) -> None:
        if self._shown:
            self._shown = False
            self.ov_btn.setText(tr("Show on overlay"))
            overlay.set_extra("poll", None)

    def shutdown(self) -> None:
        self.tick.stop()
        self._hide_overlay()


# ==== A clip with captions =========================================================================
class CaptionPreview(QWidget):
    """A small 9:16 picture: where TikTok's own buttons and caption sit, and where the captions go."""

    def __init__(self):
        super().__init__()
        self.style: dict = clips.style()
        self.lines: list[tuple[str, str]] = []
        rtl.keep_ltr(self)   # a picture of the video: TikTok's buttons stay on the side they are on
        self.setMinimumSize(170, 300)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setAccessibleName(tr("Preview of where the captions sit"))
        self.setToolTip(tr("The shaded edges are where TikTok draws its own buttons and caption. Captions stay clear of them."))

    def set(self, style: dict, lines: list[tuple[str, str]]) -> None:
        self.style, self.lines = style, lines
        self.update()

    def sizeHint(self) -> QSize:
        return QSize(230, 409)

    def paintEvent(self, _e):
        from . import theme
        t = theme.DARK   # it stands for a video frame, which is dark whatever the app's theme
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        k = min(self.width() / clips.W, self.height() / clips.H)
        w, h = clips.W * k, clips.H * k
        x0, y0 = (self.width() - w) / 2, (self.height() - h) / 2
        frame = QRectF(x0, y0, w, h)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(t.surface2))
        p.drawRoundedRect(frame, 10, 10)
        left, top, right, bottom = cards.SAFE_9x16
        shade = QColor(t.warning)
        shade.setAlpha(46)
        p.setBrush(shade)
        p.setClipRect(frame)
        for r in (QRectF(x0, y0, w, top * k), QRectF(x0, y0 + h - bottom * k, w, bottom * k),
                  QRectF(x0 + w - right * k, y0 + top * k, right * k, h - (top + bottom) * k),
                  QRectF(x0, y0 + top * k, left * k, h - (top + bottom) * k)):
            p.drawRect(r)
        st = self.style
        f = QFont(self.font())
        f.setPixelSize(max(7, int(st["font_px"] * k)))
        f.setBold(True)
        p.setFont(f)
        fm = p.fontMetrics()
        area_w = w - (st["margin_l"] + st["margin_r"]) * k
        ax = x0 + st["margin_l"] * k
        lines = self.lines or [("comment", tr("Maya: this is where the chat appears")), ("gift", tr("Leo sent Lion"))]
        shown = [(kind, fm.elidedText(text, Qt.ElideRight, int(area_w))) for kind, text in lines[:4]]
        lh = fm.height() + 4
        total = lh * len(shown)
        if st["position"] == "top":
            y = y0 + st["margin_v"] * k
        elif st["position"] == "middle":
            y = y0 + (h - total) / 2
        else:
            y = y0 + h - st["margin_v"] * k - total
        for kind, text in shown:
            tw = fm.horizontalAdvance(text)
            if st["box"]:
                bg = QColor(t.shadow)
                bg.setAlpha(150)
                p.setBrush(bg)
                p.setPen(Qt.NoPen)
                p.drawRect(QRectF(ax + (area_w - tw) / 2 - 3, y, tw + 6, lh - 1))
            p.setPen(QColor(t.warning if kind == "gift" else t.text))
            p.drawText(QRectF(ax, y, area_w, lh), int(Qt.AlignCenter), text)
            y += lh
        p.setClipping(False)
        p.setPen(QColor(T().border_strong))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(frame.adjusted(0.5, 0.5, -0.5, -0.5), 10, 10)


class ClipDialog(QDialog):
    _loaded = Signal(object, str)    # the live's records, error
    _checked = Signal(object)        # whether ffmpeg can burn in subtitles (True, False, or None: no ffmpeg)
    _progress = Signal(float)
    _done = Signal(str, str)         # the clip, error

    def __init__(self, win, b: dict, start: float, end: float | None):
        super().__init__(win)
        self.win, self.db, self.engine, self.settings = win, win.db, win.engine, win.settings
        self.b = b
        self.setWindowTitle(tr("Make a clip with captions"))
        self.resize(820, 660)
        self.setMinimumSize(560, 460)
        acc = self.db.account(b["account_id"]) if b.get("account_id") else None
        self.handle = b.get("handle") or (acc["handle"] if acc else "")
        self.events: list[dict] | None = None
        self._ts: list[float] = []
        self.job: clips.Job | None = None
        self.out_path = ""
        self.can: bool | None = None
        self._checked_done = False
        b_end = time.time() if b.get("open") else (b.get("end") or b["start"])
        self.total = max(1.0, b_end - b["start"])
        from ..recorder import safe_name
        from .. import replay
        recs = replay.find_recordings(self.engine.dp.recordings / safe_name(self.handle or "unknown"), b["start"], b_end, b.get("recordings", []))
        self.parts: list[dict] = []
        for i, r in enumerate(recs):
            off = r["start"] - b["start"]
            nxt = recs[i + 1]["start"] - b["start"] if i + 1 < len(recs) else max(self.total, off + 1)
            self.parts.append({"path": r["path"], "offset": off, "duration": max(1.0, nxt - off)})
        saved = ui_state().get("clip_style") if isinstance(ui_state().get("clip_style"), dict) else {}

        v = _scroll_body(self)
        v.addWidget(label(tr("Make a clip with captions"), "title"))
        note = label(tr(clips.NOT_SPEECH), "muted", wrap=True)
        v.addWidget(note)
        row, lay = reflow_row(640)
        v.addWidget(row, 1)
        self.preview = CaptionPreview()
        lay.addWidget(self.preview, 2)
        c = Card()
        c.add(CardHeader(tr("The stretch to cut"), "film", tr("Times count from the start of the live")))
        rng = FlowBox(spacing=8)
        fl = label(tr("From"))  # i18n: before a time: From [0:10:00] to [0:10:30]
        fl.setMinimumHeight(30)
        rng.add(fl)
        self.t0 = QTimeEdit()
        self.t1 = QTimeEdit()
        for w, name, tip in ((self.t0, tr("Start of the clip"), tr("Start of the clip, as hours:minutes:seconds into the live")),
                             (self.t1, tr("End of the clip"), tr("End of the clip, as hours:minutes:seconds into the live"))):
            w.setDisplayFormat("H:mm:ss")
            w.setAccessibleName(name)
            w.setToolTip(tip)
            w.setMinimumWidth(92)
        rng.add(self.t0)
        tl = label(tr("to"))  # i18n: between two times: From [0:10:00] to [0:10:30]
        tl.setMinimumHeight(30)
        rng.add(tl)
        rng.add(self.t1)
        self.len_lbl = label("", "small")
        self.len_lbl.setMinimumHeight(30)
        rng.add(self.len_lbl)
        c.add(rng)
        self.range_note = label("", "small", wrap=True)
        c.add(self.range_note)
        c.add(label(tr("Captions"), "h3"))
        self.pos = Segmented([("top", tr("Top")), ("middle", tr("Middle")), ("bottom", tr("Bottom"))], str(saved.get("position") or "bottom"))
        self.pos.setToolTip(tr("Where the captions sit. Top and bottom stay clear of TikTok's own buttons and caption."))
        self.pos.setAccessibleName(tr("Caption position"))
        self.size = Segmented([("small", tr("Small")), ("medium", tr("Medium")), ("large", tr("Large"))], str(saved.get("size") or "medium"))
        self.size.setToolTip(tr("How big the caption text is"))
        self.size.setAccessibleName(tr("Caption size"))
        opts = FlowBox(spacing=8)
        opts.add(self.pos)
        opts.add(self.size)
        c.add(opts)
        self.box = self._toggle(c, tr("Dark box behind each line"), tr("Easier to read over a bright picture"), bool(saved.get("box", True)))
        self.gifts = self._toggle(c, tr("Gifts as highlighted lines"), tr("\"Maya sent Lion\" in gold, between the chat lines"), bool(saved.get("gifts", True)))
        self.emoji = self._toggle(c, tr("Keep emoji"), tr("Off: emoji are left out. On: they are drawn if the font has them, and show as empty boxes if not."),
                                  bool(saved.get("emoji", False)))
        ln = FlowBox(spacing=8)
        ll = label(tr("Lines on screen at once"))
        ll.setMinimumHeight(30)
        ln.add(ll)
        self.max_lines = QSpinBox()
        self.max_lines.setRange(1, 6)
        self.max_lines.setValue(int(saved.get("lines") or 3))
        self.max_lines.setAccessibleName(tr("Most caption lines on screen at once"))
        self.max_lines.setToolTip(tr("When the chat is fast, older lines make way so no more than this many show together"))
        ln.add(self.max_lines)
        c.add(ln)
        self.count_lbl = label(tr("Reading the chat of this live…"), "small", wrap=True)
        c.add(self.count_lbl)
        self.problem = label("", "small", wrap=True)
        self.problem.hide()
        c.add(self.problem)
        c.lay.addStretch(1)
        lay.addWidget(c, 3)

        self.bar = QProgressBar()
        self.bar.setRange(0, 1000)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(6)
        self.bar.setAccessibleName(tr("Progress of the clip"))
        self.bar.hide()
        v.addWidget(self.bar)
        self.result = ElideLabel("", "small")
        self.result.hide()
        v.addWidget(self.result)
        foot = FlowBox(spacing=10)
        self.go = button(tr("Make clip"), "film", "primary", tr("Cut this stretch and burn the captions in. The recording itself is not changed."))
        self.go.clicked.connect(self._make)
        self.go.setEnabled(False)
        foot.add(self.go)
        self.cancel = button(tr("Close"), "x", "ghost", tr("Close this window"))
        self.cancel.clicked.connect(self._cancel_or_close)
        foot.add(self.cancel)
        self.show_btn = button(tr("Show in folder"), "folder-open", "", tr("Show the clip in its folder"))
        self.show_btn.clicked.connect(lambda: self.out_path and self.win.reveal(self.out_path))
        self.show_btn.hide()
        foot.add(self.show_btn)
        self.open_btn = button(tr("Play"), "play", "", tr("Open the clip in your video player"))
        self.open_btn.clicked.connect(lambda: self.out_path and self.win.open_path(self.out_path))
        self.open_btn.hide()
        foot.add(self.open_btn)
        v.addWidget(foot)

        start = max(0.0, min(float(start or 0), self.total - 1))
        end = float(end) if end is not None and end > start else start + 30
        self._set_time(self.t0, start)
        self._set_time(self.t1, min(end, max(start + 1, self.total)))
        for w in (self.t0, self.t1):
            w.timeChanged.connect(lambda _t: self._range_changed())
        for sig in (self.pos.changed, self.size.changed):
            sig.connect(lambda _k: self._style_changed())
        for w in (self.box, self.gifts, self.emoji):
            w.toggled.connect(lambda _on: self._style_changed())
        self.max_lines.valueChanged.connect(lambda _n: self._style_changed())
        self._loaded.connect(self._on_loaded)
        self._checked.connect(self._on_checked)
        self._progress.connect(lambda f: self.bar.setValue(int(f * 1000)))
        self._done.connect(self._on_done)
        self._range_changed()
        self._start_loading()

    @staticmethod
    def _toggle(card: Card, text: str, tip: str, on: bool) -> Toggle:
        row = QHBoxLayout()
        row.setSpacing(10)
        col = QVBoxLayout()
        col.setSpacing(0)
        col.addWidget(label(text))
        col.addWidget(label(tip, "small", wrap=True))
        row.addLayout(col, 1)
        t = Toggle(on)
        t.setAccessibleName(text)
        t.setToolTip(tip)
        row.addWidget(t)
        card.add(row)
        return t

    @staticmethod
    def _set_time(w: QTimeEdit, seconds: float) -> None:
        s = int(max(0, min(seconds, 23 * 3600 + 59 * 60 + 59)))
        w.setTime(QTime(s // 3600, s % 3600 // 60, s % 60))

    @staticmethod
    def _secs(w: QTimeEdit) -> float:
        t = w.time()
        return t.hour() * 3600 + t.minute() * 60 + t.second()

    # -- background work ------------------------------------------------------------------
    def _start_loading(self) -> None:
        b = self.b
        ffmpeg = paths.find_ffmpeg(self.settings.get("live.ffmpeg_path"))

        def load() -> None:
            ev, err = None, ""
            try:
                _a, ev = hostdata.load_broadcast(b)
            except Exception as e:  # noqa: BLE001 - shown in the window
                err = str(e) or type(e).__name__
            try:
                self._loaded.emit(ev, err)
            except RuntimeError:
                pass

        def check() -> None:
            got = clips.has_subtitles_filter(ffmpeg)
            try:
                self._checked.emit(got)
            except RuntimeError:
                pass
        threading.Thread(target=load, name="clip-chat", daemon=True).start()
        threading.Thread(target=check, name="clip-ffmpeg", daemon=True).start()

    def _on_loaded(self, ev, err: str) -> None:
        self.events = sorted((e for e in ev or [] if isinstance(e.get("ts"), (int, float)) and e.get("t") in ("comment", "gift")),
                             key=lambda e: e["ts"])
        self._ts = [e["ts"] for e in self.events]
        if err:
            self.count_lbl.setText(tr("The chat of this live could not be read: {err}", err=err))
        self._range_changed()

    def _on_checked(self, got) -> None:
        self.can, self._checked_done = got, True
        self._range_changed()

    # -- what the window says ---------------------------------------------------------------
    def style(self) -> dict:
        return clips.style(self.pos.value(), self.size.value(), self.box.isChecked())

    def _cues(self, a: float, z: float) -> list[dict]:
        if self.events is None:
            return []
        s, e = self.b["start"] + a, self.b["start"] + z
        chunk = self.events[bisect_left(self._ts, s):bisect_left(self._ts, e)]
        cs = clips.cues(chunk, s, e, float(self.settings.get("insights.subtitle_hold")), self.gifts.isChecked(), self.emoji.isChecked(),
                        _kept_out(self.db))
        return clips.limit_lines(cs, self.max_lines.value())

    def _style_changed(self) -> None:
        ui_state()["clip_style"] = {"position": self.pos.value(), "size": self.size.value(), "box": self.box.isChecked(),
                                    "gifts": self.gifts.isChecked(), "emoji": self.emoji.isChecked(), "lines": self.max_lines.value()}
        save_ui_state()
        self._range_changed()

    def _range_changed(self) -> None:
        a, z = self._secs(self.t0), self._secs(self.t1)
        length = z - a
        problem, note, ok = "", "", True
        hit = clips.pick_part(self.parts, a, z) if length > 0 else None
        if not self.parts:
            problem, ok = (tr("This live has no recording, so there is no video to cut. Switch on recording (Settings → Live) "
                           "or press Record in the live viewer next time.")), False
        elif length <= 0:
            problem, ok = tr("The end must be after the start."), False
        elif length > clips.MAX_CLIP_S:
            problem, ok = tr("A clip can be up to {max_clip_s} minutes long. Choose a shorter stretch.", max_clip_s=int(clips.MAX_CLIP_S // 60)), False
        elif hit is None:
            problem, ok = tr("No recording covers the start of this stretch. Choose a time that was recorded."), False
        else:
            note = hit[3]
        if self._checked_done and self.can is False:
            problem, ok = tr(clips.NO_FILTER), False
        elif self._checked_done and self.can is None:
            problem, ok = " ".join((tr("ffmpeg was not found, so the clip cannot be made."), plat.ffmpeg_hint())), False   # two whole sentences
        self.len_lbl.setText(tr("{s} s", s=int(length)) if length > 0 else "")
        self.range_note.setText(note)
        self.range_note.setVisible(bool(note))
        self.problem.setText(problem)
        self.problem.setVisible(bool(problem))
        cs = self._cues(a, z) if length > 0 else []
        if self.events is not None:
            n_chat, n_gift = sum(1 for c in cs if c["kind"] == "comment"), sum(1 for c in cs if c["kind"] == "gift")
            if not cs:
                self.count_lbl.setText(tr("No chat was saved for this stretch, so the clip will have no captions."))
            elif n_gift:
                # i18n: {gifts} is "1 gift" or "5 gifts", translated on its own (the text "{n} gift")
                self.count_lbl.setText(ntr("{n} chat line and {gifts} will be shown as captions.", "{n} chat lines and {gifts} will be shown as captions.",
                                           n_chat, gifts=ntr("{n} gift", "{n} gifts", n_gift)))
            else:
                self.count_lbl.setText(ntr("{n} chat line will be shown as captions.", "{n} chat lines will be shown as captions.", n_chat))
        self.preview.set(self.style(), [(c["kind"], c["text"]) for c in cs[:self.max_lines.value()]])
        self.go.setEnabled(ok and self._checked_done and self.events is not None and self.job is None)

    # -- making the clip --------------------------------------------------------------------
    def _make(self) -> None:
        a, z = self._secs(self.t0), self._secs(self.t1)
        hit = clips.pick_part(self.parts, a, z)
        if hit is None or self.job is not None:
            return
        part, a, z, _note = hit
        from ..recorder import safe_name
        out = self.engine.dp.clips / safe_name(self.handle or "account") / clips.clip_name(self.handle, self.b["start"], a)
        ffmpeg = paths.find_ffmpeg(self.settings.get("live.ffmpeg_path"))
        cs, st = self._cues(a, z), self.style()
        src, off, length = part["path"], a - part["offset"], z - a
        job = self.job = clips.Job()
        self.out_path = ""
        self.bar.setValue(0)
        self.bar.show()
        self.result.hide()
        self.show_btn.hide()
        self.open_btn.hide()
        self.go.setEnabled(False)
        self.go.setText(tr("Making the clip…"))
        self.cancel.setText(tr("Cancel"))
        self.cancel.setToolTip(tr("Stop making this clip. Nothing is kept."))

        def work() -> None:
            def tell(f: float) -> None:
                try:
                    self._progress.emit(f)
                except RuntimeError:
                    job.cancel()   # the window is gone
            try:
                got = clips.run(ffmpeg, src, off, length, cs, st, out, job, tell)
            except Exception as e:  # noqa: BLE001 - shown in the window
                got = ("", str(e) or type(e).__name__)
            try:
                self._done.emit(*got)
            except RuntimeError:
                pass
        threading.Thread(target=work, name="clip-make", daemon=True).start()

    def _on_done(self, path: str, err: str) -> None:
        self.job = None
        self.go.setText(tr("Make clip"))
        self.cancel.setText(tr("Close"))
        self.cancel.setToolTip(tr("Close this window"))
        self.bar.hide()
        if path:
            self.out_path = path
            self.result.setText(tr("Saved: {path}", path=path))
            self.show_btn.show()
            self.open_btn.show()
            self.win.toast(tr("The clip is ready"))
        elif err == "cancelled":
            self.result.setText(tr("Cancelled. Nothing was saved."))
        else:
            self.result.setText(tr("The clip could not be made: {err}", err=err))
        self.result.show()
        self._range_changed()

    def _cancel_or_close(self) -> None:
        if self.job is not None:
            self.job.cancel()
        else:
            self.close()

    def closeEvent(self, e) -> None:
        if self.job is not None:
            self.job.cancel()
        super().closeEvent(e)


def open_clip_maker(win, broadcast: dict, start: float = 0.0, end: float | None = None) -> ClipDialog:
    """Open the clip maker for a past live. `broadcast` is a row of the past-lives list (as the replay
    holds it); `start` and `end` are seconds from the start of the live (end None = 30 seconds on)."""
    dlg = ClipDialog(win, broadcast, start, end)
    dlg.setAttribute(Qt.WA_DeleteOnClose, True)
    dlg.show()
    dlg.raise_()
    return dlg


# ==== One-line hooks for screens owned by other parts of the app ====================================
def clip_button(panel) -> QPushButton:
    """The replay's "Clip with captions…" button: opens the clip maker at the moment being played.
    `panel` is the replay panel (it has win, b, pos and parts). Hidden when the live has no recording."""
    b = button(tr("Clip with captions…"), "film", "ghost", tr("Make a clip with captions: cut from here, with this stretch's chat burned in as captions"))
    b.setAccessibleName(tr("Make a clip with captions"))
    b.clicked.connect(lambda: open_clip_maker(panel.win, panel.b, float(getattr(panel, "pos", 0.0) or 0.0), None))
    b.setVisible(bool(getattr(panel, "parts", None)))
    return b


def checklist_button(win, account_id: int | None) -> QPushButton:
    """The Live page's "Before you go live" button for one account."""
    b = button(tr("Before you go live"), "check", "ghost", tr("Your go-live checklist and weekly plan for this account"))
    b.setAccessibleName(tr("Before you go live"))
    b.clicked.connect(lambda: open_checklist(win, account_id))
    return b
