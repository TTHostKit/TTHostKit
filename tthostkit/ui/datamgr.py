"""Data management window: what is stored, a rule for each kind of data, a preview of what the
rules would remove, and two ways to run them: now, by hand, or automatically on a timer."""
from __future__ import annotations

import threading
import time

from PySide6.QtCore import QFile, Qt, QTimer, Signal
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QGridLayout, QMessageBox, QScrollArea, QSpinBox,
                               QVBoxLayout, QWidget)

from .. import cleanup, i18n
from ..logic import human_ago, who
from .widgets import add_account, Card, CardHeader, FlowLayout, Toggle, button, label
from ..i18n import tr


def _in_sentence(name: str) -> str:
    """The name of a kind of data (cleanup.KINDS, English data) as it reads inside a sentence: in English without
    its capital letter, in every other language as its translator wrote it (a German noun keeps its capital)."""
    text = tr(name)
    return text.lower() if i18n.language() == i18n.SOURCE else text


class DataDialog(QDialog):
    # Counting and removing files can take a long time on a big library, so both run off the screen's
    # thread and come back through these.
    _counted = Signal(int, object, object, str)  # which count this is, what is stored, what would go, error
    _cleaned = Signal(object, str)               # what was removed, error

    def __init__(self, win):
        super().__init__(win)
        self.win, self.db, self.engine, self.settings = win, win.db, win.engine, win.settings
        self.setWindowTitle(tr("Data management"))
        self.resize(900, 720)
        self.setMinimumSize(640, 480)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        body = QWidget()
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QScrollArea.NoFrame)
        sa.setWidget(body)
        outer.addWidget(sa)
        v = QVBoxLayout(body)
        v.setContentsMargins(18, 14, 18, 14)
        v.setSpacing(12)
        v.addWidget(label(tr("Data management"), "title"))
        v.addWidget(label(tr("Choose how long to keep each kind of data. Nothing is removed until you press Clean up now, or "
                          "switch on the automatic clean-up. Files go to the Recycle Bin, so they can be restored; "
                          "temporary files, logs and database entries are deleted for good."), "muted", wrap=True))

        top = FlowLayout(spacing=10)
        top.addWidget(label(tr("Apply to"), "h3"))
        self.acc = QComboBox()
        self.acc.setMinimumWidth(220)
        add_account(self.acc, None)
        for a in self.db.accounts():
            add_account(self.acc, a, who(a.get("nickname"), a["handle"]))
        self.acc.setToolTip(tr("Clean up everything, or only one account's data"))
        self.acc.currentIndexChanged.connect(lambda _i: self._soon(0))
        top.addWidget(self.acc)
        self.cap = QSpinBox()
        self.cap.setRange(0, 10000)
        self.cap.setSingleStep(5)
        self.cap.setSuffix(tr(" GB at most for recordings"))   # i18n: follows a number in a box: "50 GB at most for recordings"
        self.cap.setSpecialValueText(tr("no size limit for recordings"))
        self.cap.setValue(int(self.settings.get("storage.max_recordings_gb") or 0))
        self.cap.setToolTip(tr("When recordings take more space than this, the oldest are removed first"))
        self.cap.valueChanged.connect(lambda _v: self._soon())
        top.addWidget(self.cap)
        v.addLayout(top)

        card = Card()
        card.add(CardHeader(tr("Rules"), "sliders", tr("Tick a kind of data and say how old it may get. Unticked means keep for ever.")))
        g = QGridLayout()
        g.setHorizontalSpacing(14)
        g.setVerticalSpacing(6)
        for c, t in enumerate((tr("Remove"), tr("Kind of data"), tr("Stored now"), tr("When older than"), tr("Would be removed"))):
            g.addWidget(label(t, "small"), 0, c)
        self.rows: dict[str, dict] = {}
        for r, (kind, name, about, setting, _where) in enumerate(cleanup.KINDS, start=1):
            days = int(self.settings.get(setting) or 0)
            on = QCheckBox()
            on.setChecked(days > 0)
            on.setToolTip(tr("Remove old {name}", name=_in_sentence(name)))   # i18n: {name} is a kind of data, "recordings of lives"
            nv = QWidget()
            nl = QVBoxLayout(nv)
            nl.setContentsMargins(0, 2, 0, 2)
            nl.setSpacing(0)
            nl.addWidget(label(tr(name), "h3"))
            ab = label(tr(about), "small", wrap=True)
            ab.setMinimumWidth(180)
            nl.addWidget(ab)
            stored = label("…", "small", wrap=True)
            stored.setMinimumWidth(110)
            spin = QSpinBox()
            spin.setRange(1, 3650)
            spin.setSuffix(tr(" days"))   # i18n: follows a number in a box: "90 days"
            spin.setValue(days if days > 0 else 90)
            spin.setEnabled(days > 0)
            spin.setFixedWidth(max(104, spin.sizeHint().width()))   # wider when the word for "days" is longer
            would = label("", "small", wrap=True)
            would.setMinimumWidth(130)
            on.toggled.connect(spin.setEnabled)
            on.toggled.connect(lambda _c: self._soon(0))
            spin.valueChanged.connect(lambda _v: self._soon())
            for c, wdg in enumerate((on, nv, stored, spin, would)):
                g.addWidget(wdg, r, c, Qt.AlignTop if c != 1 else Qt.Alignment())
            self.rows[kind] = {"on": on, "spin": spin, "stored": stored, "would": would}
        g.setColumnStretch(1, 1)
        card.add(g)
        v.addWidget(card)

        auto = Card()
        auto.add(CardHeader(tr("Automatic clean-up"), "clock", tr("Runs these rules by itself a few times a day, for all accounts")))
        ar = FlowLayout(spacing=10)
        self.auto = Toggle(bool(self.settings.get("storage.auto_clean")))
        self.auto.toggled.connect(self._auto_changed)
        ar.addWidget(self.auto)
        self.auto_lbl = label("", "", wrap=True)
        self.auto_lbl.setMinimumWidth(320)
        ar.addWidget(self.auto_lbl)
        save = button(tr("Save these rules"), "check", "", tr("Remember the rules above for the automatic clean-up"))
        save.clicked.connect(self._save_rules)
        ar.addWidget(save)
        auto.add(ar)
        v.addWidget(auto)

        bottom = FlowLayout(spacing=10)
        self.total = label("", "h3")
        self.total.setMinimumHeight(30)
        bottom.addWidget(self.total)
        self.go = button(tr("Clean up now"), "trash", "danger", tr("Remove what the rules above select, for the chosen account(s)"))
        self.go.clicked.connect(self._clean)
        bottom.addWidget(self.go)
        close = button(tr("Close"), "x", "ghost")
        close.clicked.connect(self.accept)
        bottom.addWidget(close)
        v.addLayout(bottom)
        v.addStretch(1)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._preview)
        self.plan: dict = {}
        self._gen = 0             # the newest count asked for; answers to older ones are ignored
        self._counting = False
        self._cleaning = False
        self._then_clean = False  # "Clean up now" was pressed: ask and remove once the count is in
        self._counted.connect(self._show_count)
        self._cleaned.connect(self._show_cleaned)
        self._auto_text()
        self._soon(0)

    # -- rules ---------------------------------------------------------------------
    def _days(self) -> dict[str, int]:
        return {k: (r["spin"].value() if r["on"].isChecked() else 0) for k, r in self.rows.items()}

    def _account(self) -> dict | None:
        aid = self.acc.currentData()
        return self.db.account(aid) if aid else None

    def _soon(self, ms: int = 350) -> None:
        self._timer.start(ms)

    def _preview(self, then_clean: bool = False) -> None:
        """Count what is stored and what the rules would remove, without holding up the window."""
        if self._cleaning:
            return  # the count is taken again when the clean-up ends
        self._then_clean = then_clean
        self._gen += 1
        gen, acc, days, cap = self._gen, self._account(), self._days(), float(self.cap.value())
        dp, db, busy = self.engine.dp, self.db, self.engine.busy_files()
        self._counting = True
        self.go.setEnabled(False)
        self.total.setText(tr("Working…"))

        def work() -> None:
            inv, pl, err = {}, {}, ""
            try:
                inv = cleanup.inventory(dp, db, acc)
                pl = cleanup.plan(dp, db, days, acc, cap, busy)
            except Exception as e:  # noqa: BLE001 - shown in the window
                err = str(e) or type(e).__name__
            try:
                self._counted.emit(gen, inv, pl, err)
            except RuntimeError:
                pass  # the window was closed
        threading.Thread(target=work, name="data-count", daemon=True).start()

    def _show_count(self, gen: int, inv: dict, pl: dict, err: str) -> None:
        if gen != self._gen or self._cleaning:
            return  # the rules changed since: a newer count is on its way
        self._counting = False
        then_clean, self._then_clean = self._then_clean, False
        if err:
            self.plan = {}
            self.total.setText(tr("Could not count the files: {err}", err=err))
            return
        self.plan = pl
        for kind, r in self.rows.items():
            i = inv.get(kind, {})
            if i.get("na"):
                r["stored"].setText(tr("not kept per account"))
                r["would"].setText("")
                r["on"].setEnabled(False)
                continue
            r["on"].setEnabled(True)
            bits = [i18n.fmt_int(i.get('count', 0))]
            if i.get("bytes"):
                bits.append(cleanup.fmt_size(i["bytes"]))
            if i.get("oldest"):
                bits.append(tr("oldest {ago}", ago=human_ago(time.time() - i["oldest"])))   # i18n: "oldest 3 days ago"
            r["stored"].setText(" · ".join(bits))
            e = self.plan.get(kind)
            if e is None:
                # i18n: in the column "Would be removed"
                r["would"].setText(tr("nothing") if r["on"].isChecked() or (kind == "recordings" and self.cap.value()) else "")
            elif e["files"]:
                r["would"].setText(tr("{n} files · {size}", n=i18n.fmt_int(len(e['files'])), size=cleanup.fmt_size(e['bytes'])))
            else:
                r["would"].setText(tr("{n} entries", n=i18n.fmt_int(e['rows'])))
        t = cleanup.totals(self.plan)
        if t["files"] or t["rows"]:
            self.total.setText(tr("Would remove {files} files ({size}) and {rows} entries", files=i18n.fmt_int(t['files']),
                                  size=cleanup.fmt_size(t['bytes']), rows=i18n.fmt_int(t['rows'])))
        else:
            self.total.setText(tr("Nothing to remove with these rules"))
        kept_n, kept_b = self.plan.kept_total() if hasattr(self.plan, "kept_total") else (0, 0)
        if kept_n:  # what "Keep for ever" protects is said, so it is clear the rules did not simply overlook it
            self.total.setText(" · ".join((self.total.text(), tr("{n} kept for ever ({size}) stay", n=i18n.fmt_int(kept_n),
                                                                  size=cleanup.fmt_size(kept_b)))))
        for kind in getattr(self.plan, "incomplete", []):
            self.rows[kind]["would"].setText(tr("could not be read to the end: nothing removed this time"))
        self.total.setToolTip(tr("Recordings marked Keep for ever, and the chat and gifts of their lives, are never removed by a clean-up."))
        self.go.setEnabled(bool(t["files"] or t["rows"]))
        if then_clean and self.isVisible():
            self._ask_and_clean()

    # -- actions --------------------------------------------------------------------
    def _clean(self) -> None:
        if self._cleaning:
            return
        self._timer.stop()  # this count takes in any rule that was just changed
        self._preview(then_clean=True)  # what is about to go is exactly what was just counted

    def _ask_and_clean(self) -> None:
        t = cleanup.totals(self.plan)
        if not (t["files"] or t["rows"]):
            return
        acc = self._account()
        ask = (tr("Remove this for {name}?", name=who(acc.get('nickname'), acc['handle'])) if acc
               else tr("Remove this for all accounts?"))
        lines = []
        for kind, e in self.plan.items():
            lines.append(tr("•  {name}: {n} files, {size}", name=tr(cleanup.NAME[kind]), n=i18n.fmt_int(len(e['files'])),
                            size=cleanup.fmt_size(e['bytes'])) if e["files"]
                         else tr("•  {name}: {n} entries", name=tr(cleanup.NAME[kind]), n=i18n.fmt_int(e['rows'])))
        msg = "\n\n".join((ask, "\n".join(lines),
                           tr("Files go to the Recycle Bin. Temporary files, logs and database entries cannot be restored.")))
        if QMessageBox.question(self, tr("Clean up now"), msg) != QMessageBox.Yes:
            return
        if self._counting or self._cleaning:
            return  # a rule was changed while the question was open: count again first
        pl, db = self.plan, self.db
        self._cleaning = True
        self.go.setEnabled(False)
        self.total.setText(tr("Working…"))

        def work() -> None:
            done, err = None, ""
            try:
                done = cleanup.apply(pl, db, QFile.moveToTrash)
            except Exception as e:  # noqa: BLE001 - shown in the window
                err = str(e) or type(e).__name__
            try:
                self._cleaned.emit(done, err)
            except RuntimeError:
                pass  # the app is closing
        threading.Thread(target=work, name="data-clean", daemon=True).start()

    def _show_cleaned(self, done, err: str) -> None:
        self._cleaning = False
        if done is None:
            self.win.toast(tr("The clean-up stopped: {err}", err=err), "danger")
            self._preview()
            return
        text = tr("Removed {files} files ({size}) and {rows} entries", files=i18n.fmt_int(done['files']),
                  size=cleanup.fmt_size(done['bytes']), rows=i18n.fmt_int(done['rows']))
        if done["failed"]:
            text = " · ".join((text, tr("{n} could not be moved", n=len(done['failed']))))
        self.win.toast(text, "danger" if done["failed"] else "success")
        self.db.add_event("cleanup", tr("Clean-up by hand"), text)
        self.engine.accounts_changed.emit()
        self._preview()

    def _save_rules(self) -> None:
        values = {cleanup.SETTING[k]: d for k, d in self._days().items()}
        # these three always have a limit: their own minimum is one day (seven for Activity)
        for k, low, default in (("storage.log_keep_days", 1, 14), ("storage.cache_keep_days", 1, 30),
                                ("storage.activity_keep_days", 7, 365)):
            values[k] = max(low, values[k]) if values[k] else default
        values["storage.max_recordings_gb"] = int(self.cap.value())
        self.settings.set_many(values)
        self.win.toast(tr("Rules saved for the automatic clean-up"), "success")
        self._auto_text()

    def _auto_changed(self, on: bool) -> None:
        if on:
            self._save_rules()
        self.settings.set_many({"storage.auto_clean": bool(on)})
        self._auto_text()

    def _auto_text(self) -> None:
        on = bool(self.settings.get("storage.auto_clean"))
        days, cap = cleanup.rules_from_settings(self.settings)
        # i18n: one saved rule, in a list after "Saved rules:"; {name} is a kind of data: "recordings of lives after 90 days"
        active = [tr("{name} after {d} days", name=_in_sentence(cleanup.NAME[k]), d=d) for k, d in days.items() if d]
        if cap:
            active.append(tr("recordings above {cap} GB", cap=f"{cap:g}"))
        rules = "; ".join(active)
        if active:
            text = tr("On. Saved rules: {rules}.", rules=rules) if on else tr("Off. Saved rules: {rules}.", rules=rules)
        else:
            text = tr("On. No rules saved yet.") if on else tr("Off. No rules saved yet.")
        self.auto_lbl.setText(text)


def open_data_manager(win) -> None:
    DataDialog(win).exec()
