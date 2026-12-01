"""Data management window: what is stored, a rule for each kind of data, a preview of what the
rules would remove, and two ways to run them: now, by hand, or automatically on a timer."""
from __future__ import annotations

import time

from PySide6.QtCore import QFile, Qt, QTimer
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QGridLayout, QMessageBox, QScrollArea, QSpinBox,
                               QVBoxLayout, QWidget)

from .. import cleanup
from ..logic import human_ago, who
from .widgets import add_account, Card, CardHeader, FlowLayout, Toggle, button, label


class DataDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.db, self.engine, self.settings = win, win.db, win.engine, win.settings
        self.setWindowTitle("Data management")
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
        v.addWidget(label("Data management", "title"))
        v.addWidget(label("Choose how long to keep each kind of data. Nothing is removed until you press Clean up now, or "
                          "switch on the automatic clean-up. Files go to the Recycle Bin, so they can be restored; "
                          "temporary files, logs and database entries are deleted for good.", "muted", wrap=True))

        top = FlowLayout(spacing=10)
        top.addWidget(label("Apply to", "h3"))
        self.acc = QComboBox()
        self.acc.setMinimumWidth(220)
        add_account(self.acc, None)
        for a in self.db.accounts():
            add_account(self.acc, a, who(a.get("nickname"), a["handle"]))
        self.acc.setToolTip("Clean up everything, or only one account's data")
        self.acc.currentIndexChanged.connect(lambda _i: self._soon(0))
        top.addWidget(self.acc)
        self.cap = QSpinBox()
        self.cap.setRange(0, 10000)
        self.cap.setSingleStep(5)
        self.cap.setSuffix(" GB at most for recordings")
        self.cap.setSpecialValueText("no size limit for recordings")
        self.cap.setValue(int(self.settings.get("storage.max_recordings_gb") or 0))
        self.cap.setToolTip("When recordings take more space than this, the oldest are removed first")
        self.cap.valueChanged.connect(lambda _v: self._soon())
        top.addWidget(self.cap)
        v.addLayout(top)

        card = Card()
        card.add(CardHeader("Rules", "sliders", "Tick a kind of data and say how old it may get. Unticked means keep for ever."))
        g = QGridLayout()
        g.setHorizontalSpacing(14)
        g.setVerticalSpacing(6)
        for c, t in enumerate(("Remove", "Kind of data", "Stored now", "When older than", "Would be removed")):
            g.addWidget(label(t, "small"), 0, c)
        self.rows: dict[str, dict] = {}
        for r, (kind, name, about, setting, _where) in enumerate(cleanup.KINDS, start=1):
            days = int(self.settings.get(setting) or 0)
            on = QCheckBox()
            on.setChecked(days > 0)
            on.setToolTip(f"Remove old {name.lower()}")
            nv = QWidget()
            nl = QVBoxLayout(nv)
            nl.setContentsMargins(0, 2, 0, 2)
            nl.setSpacing(0)
            nl.addWidget(label(name, "h3"))
            ab = label(about, "small", wrap=True)
            ab.setMinimumWidth(180)
            nl.addWidget(ab)
            stored = label("…", "small", wrap=True)
            stored.setMinimumWidth(110)
            spin = QSpinBox()
            spin.setRange(1, 3650)
            spin.setSuffix(" days")
            spin.setValue(days if days > 0 else 90)
            spin.setEnabled(days > 0)
            spin.setFixedWidth(104)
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
        auto.add(CardHeader("Automatic clean-up", "clock", "Runs these rules by itself a few times a day, for all accounts"))
        ar = FlowLayout(spacing=10)
        self.auto = Toggle(bool(self.settings.get("storage.auto_clean")))
        self.auto.toggled.connect(self._auto_changed)
        ar.addWidget(self.auto)
        self.auto_lbl = label("", "", wrap=True)
        self.auto_lbl.setMinimumWidth(320)
        ar.addWidget(self.auto_lbl)
        save = button("Save these rules", "check", "", "Remember the rules above for the automatic clean-up")
        save.clicked.connect(self._save_rules)
        ar.addWidget(save)
        auto.add(ar)
        v.addWidget(auto)

        bottom = FlowLayout(spacing=10)
        self.total = label("", "h3")
        self.total.setMinimumHeight(30)
        bottom.addWidget(self.total)
        self.go = button("Clean up now", "trash", "danger", "Remove what the rules above select, for the chosen account(s)")
        self.go.clicked.connect(self._clean)
        bottom.addWidget(self.go)
        close = button("Close", "x", "ghost")
        close.clicked.connect(self.accept)
        bottom.addWidget(close)
        v.addLayout(bottom)
        v.addStretch(1)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._preview)
        self.plan: dict = {}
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

    def _preview(self) -> None:
        acc = self._account()
        inv = cleanup.inventory(self.engine.dp, self.db, acc)
        self.plan = cleanup.plan(self.engine.dp, self.db, self._days(), acc, float(self.cap.value()),
                                 self.engine.busy_files())
        for kind, r in self.rows.items():
            i = inv.get(kind, {})
            if i.get("na"):
                r["stored"].setText("not kept per account")
                r["would"].setText("")
                r["on"].setEnabled(False)
                continue
            r["on"].setEnabled(True)
            bits = [f"{i.get('count', 0):,}"]
            if i.get("bytes"):
                bits.append(cleanup.fmt_size(i["bytes"]))
            if i.get("oldest"):
                bits.append("oldest " + human_ago(time.time() - i["oldest"]))
            r["stored"].setText(" · ".join(bits))
            e = self.plan.get(kind)
            if e is None:
                r["would"].setText("nothing" if r["on"].isChecked() or (kind == "recordings" and self.cap.value()) else "")
            elif e["files"]:
                r["would"].setText(f"{len(e['files']):,} files · {cleanup.fmt_size(e['bytes'])}")
            else:
                r["would"].setText(f"{e['rows']:,} entries")
        t = cleanup.totals(self.plan)
        if t["files"] or t["rows"]:
            self.total.setText(f"Would remove {t['files']:,} files ({cleanup.fmt_size(t['bytes'])}) and {t['rows']:,} entries")
        else:
            self.total.setText("Nothing to remove with these rules")
        self.go.setEnabled(bool(t["files"] or t["rows"]))

    # -- actions --------------------------------------------------------------------
    def _clean(self) -> None:
        self._preview()  # what is about to go is exactly what was just counted
        t = cleanup.totals(self.plan)
        if not (t["files"] or t["rows"]):
            return
        acc = self._account()
        whose = f"for {who(acc.get('nickname'), acc['handle'])}" if acc else "for all accounts"
        lines = []
        for kind, e in self.plan.items():
            lines.append(f"•  {cleanup.NAME[kind]}: " + (f"{len(e['files']):,} files, {cleanup.fmt_size(e['bytes'])}"
                                                          if e["files"] else f"{e['rows']:,} entries"))
        msg = (f"Remove this {whose}?\n\n" + "\n".join(lines) +
               "\n\nFiles go to the Recycle Bin. Temporary files, logs and database entries cannot be restored.")
        if QMessageBox.question(self, "Clean up now", msg) != QMessageBox.Yes:
            return
        done = cleanup.apply(self.plan, self.db, QFile.moveToTrash)
        text = f"Removed {done['files']:,} files ({cleanup.fmt_size(done['bytes'])}) and {done['rows']:,} entries"
        if done["failed"]:
            text += f" · {len(done['failed'])} could not be moved"
        self.win.toast(text, "danger" if done["failed"] else "success")
        self.db.add_event("cleanup", "Clean-up by hand", text)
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
        self.win.toast("Rules saved for the automatic clean-up", "success")
        self._auto_text()

    def _auto_changed(self, on: bool) -> None:
        if on:
            self._save_rules()
        self.settings.set_many({"storage.auto_clean": bool(on)})
        self._auto_text()

    def _auto_text(self) -> None:
        on = bool(self.settings.get("storage.auto_clean"))
        days, cap = cleanup.rules_from_settings(self.settings)
        active = [f"{cleanup.NAME[k].lower()} after {d} days" for k, d in days.items() if d]
        if cap:
            active.append(f"recordings above {cap:g} GB")
        self.auto_lbl.setText(("On. " if on else "Off. ") + ("Saved rules: " + "; ".join(active) + "." if active
                                                              else "No rules saved yet."))


def open_data_manager(win) -> None:
    DataDialog(win).exec()
