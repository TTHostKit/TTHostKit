"""The screens for the numbers views: the buttons a view brings (copy a thank-you text, save the income
table, import from TikTok Studio) and the import window itself.

The import window goes: pick the file, see what was recognised and set what was not, import, result.
Reading the file and writing the numbers both run off the window's thread."""
from __future__ import annotations

import threading
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QDialog, QFileDialog, QHBoxLayout, QHeaderView, QMessageBox,
                               QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from .. import i18n, studio
from .widgets import Card, CardHeader, EmptyState, FlowBox, button, label
from ..i18n import tr, ntr

ICON = {"copy": "copy", "studio_import": "download", "studio_clear": "trash", "income_export": "download"}


def _label(role: str) -> str:
    """What a column is stored as, in words: the names in studio.ALIASES are English data, translated here."""
    return tr(studio.ALIASES[role][0]) if role in studio.ALIASES else studio.label_of(role)


# -- the buttons a view brings ------------------------------------------------------------------------
def action_row(page, view) -> QWidget:
    """A wrapping row with one button per entry of view.actions (see views.View)."""
    box = FlowBox(spacing=8)
    for a in getattr(view, "actions", None) or []:
        what = "copy" if "copy" in a else str(a.get("run") or "")
        b = button(str(a.get("label") or ""), ICON.get(what, ""), "danger" if what == "studio_clear" else "", str(a.get("tip") or ""))
        b.setAccessibleName(str(a.get("label") or ""))
        b.clicked.connect(lambda _c=False, a=a: run_action(page, a))
        box.add(b)
    return box


def _again(page) -> None:
    """Draw the page's view afresh after something behind it changed."""
    cache = getattr(page, "_view_cache", None)
    if cache is not None:
        cache.clear()
    if hasattr(page, "refresh"):
        try:
            page.refresh(force=True)
        except TypeError:
            page.refresh()


def run_action(page, a: dict) -> None:
    win = page.win
    if "copy" in a:
        QGuiApplication.clipboard().setText(str(a["copy"]))
        win.toast(tr("Copied. Paste it where you want it."), "success")
    elif a.get("run") == "studio_import":
        if open_import(win, a.get("account_id")):
            _again(page)
    elif a.get("run") == "studio_clear":
        n = sum(len(v) for v in studio.stored(win.db, a["account_id"]).values())
        msg = (tr("Remove the {n} numbers imported from TikTok for @{handle}?\n\nThis removes only what was imported from files. It does not touch the files themselves, your saved lives, posts, followers or anything the app measured itself. It cannot be undone, but you can import the files again.", n=i18n.fmt_int(n), handle=a.get('handle', '')))
        if n and QMessageBox.question(win, tr("Remove imported numbers"), msg) == QMessageBox.Yes:
            studio.clear(win.db, a["account_id"])
            win.toast(tr("Removed {n} imported numbers", n=i18n.fmt_int(n)), "success")
            _again(page)
    elif a.get("run") == "income_export":
        _export_income(page, a)


class _Exporter(QWidget):
    """Adds up the year off the window's thread, then says where the file went."""
    done = Signal(object, str)

    def __init__(self, page, a: dict):
        super().__init__(page)
        self.hide()
        self.page, self.a = page, a
        self.done.connect(self._done)
        win = page.win
        ids = a.get("account_ids") or [x["id"] for x in win.db.accounts()]
        win.toast(tr("Adding up the year…"))
        threading.Thread(target=self._work, args=(win.db, win.engine.dp, win.settings, ids, int(a["year"]), a.get("format") or "csv"),
                         name="income-export", daemon=True).start()

    def _work(self, db, dp, settings, ids, year, fmt) -> None:
        from .. import income
        try:
            rows = income.by_month(db, dp, settings, ids, year)
            assume = income.assumptions(db, settings, ids)
            text = income.as_html(rows, assume, year) if fmt == "html" else income.as_csv(rows, assume, year)
            folder = Path(dp.exports)
            folder.mkdir(parents=True, exist_ok=True)
            who = assume[0]["handle"] if len(assume) == 1 else "all_accounts"
            dest = folder / f"income_estimate_{year}_{who}_{time.strftime('%Y-%m-%d_%H-%M-%S')}.{fmt}"
            dest.write_text(text, encoding="utf-8-sig" if fmt == "csv" else "utf-8", newline="")
            db.close()
            self.done.emit(dest, "")
        except Exception as e:  # noqa: BLE001 - said to the person, not lost on a helper thread
            try:
                self.done.emit(None, f"{type(e).__name__}: {e}")
            except RuntimeError:
                pass

    def _done(self, dest, err: str) -> None:
        win = self.page.win
        if err or dest is None:
            win.toast(tr("The income table could not be saved ({err})", err=err), "danger")
        else:
            win.toast(tr("Saved {name} in Exports. It is an estimate, not TikTok's payout figure.", name=Path(dest).name), "success")
            win.reveal(dest)
        self.deleteLater()


def _export_income(page, a: dict) -> None:
    _Exporter(page, a)


# -- the import window ----------------------------------------------------------------------------------
def open_import(win, account_id) -> bool:
    """Show the import window for one account. True when numbers were stored."""
    acc = win.db.account(int(account_id)) if account_id else None
    if not acc:
        win.toast(tr("Pick an account first"))
        return False
    d = ImportDialog(win, acc)
    d.exec()
    return d.stored_any


class ImportDialog(QDialog):
    _read = Signal(int, object, str)     # which read this is, the preview, what went wrong
    _stored = Signal(object, str)        # what was stored, what went wrong

    def __init__(self, win, acc: dict, path: str = ""):
        super().__init__(win)
        self.win, self.db, self.acc = win, getattr(win, "db", None), acc
        self.path = ""
        self.pv: studio.Preview | None = None
        self.mapping: dict[int, str] = {}
        self.order = ""
        self.stored_any = False
        self._gen = 0
        self.setWindowTitle(tr("Import from TikTok Studio for @{handle}", handle=acc['handle']))
        self.resize(860, 640)
        self.setMinimumSize(620, 460)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 14, 18, 14)
        outer.setSpacing(10)
        outer.addWidget(label(tr("Import from TikTok Studio"), "title"))
        self.stack = QStackedWidget()
        outer.addWidget(self.stack, 1)
        self.stack.addWidget(self._page_pick())
        self.stack.addWidget(self._page_preview())
        self.stack.addWidget(self._page_done())
        self._read.connect(self._on_read)
        self._stored.connect(self._on_stored)
        self._soon = QTimer(self)
        self._soon.setSingleShot(True)
        self._soon.setInterval(150)
        self._soon.timeout.connect(self._start_read)
        if path:
            self._open(path)

    # -- step 1: pick ------------------------------------------------------------------------------
    def _page_pick(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(10)
        v.addWidget(label(tr("The owner of a TikTok account can download its own analytics from TikTok Studio as a CSV or XLSX file. "
                          "Pick that file here. The app reads it on this computer, shows you what it recognised, and stores nothing until "
                          "you press Import. It does not sign in to TikTok and sends the file nowhere."), "muted", wrap=True))
        self.pick_btn = button(tr("Choose a file…"), "download", "primary", tr("Pick the CSV or XLSX file you downloaded from TikTok Studio"))
        self.pick_btn.setAccessibleName(tr("Choose a file to import"))
        self.pick_btn.clicked.connect(self._choose)
        self.pick_state = EmptyState("chart", tr("No file chosen yet"),
                                     tr("Choose the file you downloaded. Files with one row per day work best: a date column and a column for each number."),
                                     self.pick_btn)
        v.addWidget(self.pick_state, 1)
        self.pick_error = label("", "", wrap=True, sel=True)
        self.pick_error.setVisible(False)
        self.pick_error.setAccessibleName(tr("Why the file could not be read"))
        v.addWidget(self.pick_error)
        row = QHBoxLayout()
        row.addStretch(1)
        c = button(tr("Close"), tip=tr("Close this window without importing"))
        c.setAccessibleName(tr("Close"))
        c.clicked.connect(self.reject)
        row.addWidget(c)
        v.addLayout(row)
        return w

    def _choose(self) -> None:
        path, _f = QFileDialog.getOpenFileName(self, tr("Choose the file from TikTok Studio"), "",
                                               tr("Spreadsheet files (*.csv *.xlsx *.tsv *.txt);;All files (*)"))
        if path:
            self._open(path)

    def _open(self, path: str) -> None:
        self.path, self.mapping, self.order, self.pv = path, {}, "", None
        self.pick_error.setVisible(False)
        self.pick_btn.setEnabled(False)
        self.pick_btn.setText(tr("Reading…"))
        self._start_read()

    def _start_read(self) -> None:
        self._gen += 1
        gen, path, mapping, order = self._gen, self.path, dict(self.mapping), self.order

        def work() -> None:
            try:
                pv, err = studio.preview(path, mapping or None, order), ""
            except studio.StudioError as e:
                pv, err = None, str(e)
            except Exception as e:  # noqa: BLE001 - an odd file must never take the window down
                pv, err = None, tr("This file could not be read ({name}).", name=type(e).__name__)
            try:
                self._read.emit(gen, pv, err)
            except RuntimeError:
                pass  # the window was closed meanwhile

        threading.Thread(target=work, name="studio-read", daemon=True).start()

    def _on_read(self, gen: int, pv, err: str) -> None:
        if gen != self._gen:
            return
        self.pick_btn.setEnabled(True)
        self.pick_btn.setText(tr("Choose a file…"))
        if pv is None:
            self.pick_error.setText(err)
            self.pick_error.setVisible(True)
            self.stack.setCurrentIndex(0)
            return
        first = self.pv is None
        self.pv = pv
        self._fill(first)
        self.stack.setCurrentIndex(1)

    # -- step 2: preview and mapping ---------------------------------------------------------------
    def _page_preview(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(10)
        self.summary = label("", "", wrap=True, sel=True)
        v.addWidget(self.summary)
        self.problems = label("", "small", wrap=True, sel=True)
        self.problems.setAccessibleName(tr("Things to check before importing"))
        v.addWidget(self.problems)
        self.order_row = QWidget()
        orow = QHBoxLayout(self.order_row)
        orow.setContentsMargins(0, 0, 0, 0)
        orow.addWidget(label(tr("Dates like 03/04 are written")))
        self.order_box = QComboBox()
        self.order_box.addItem(tr("day first, then month (3 April)"), "dmy")
        self.order_box.addItem(tr("month first, then day (4 March)"), "mdy")
        self.order_box.setToolTip(tr("How the dates in this file are written. Check against a date you know."))
        self.order_box.setAccessibleName(tr("How dates are written in this file"))
        self.order_box.currentIndexChanged.connect(self._order_changed)
        orow.addWidget(self.order_box)
        orow.addStretch(1)
        v.addWidget(self.order_row)
        card = Card(pad=12, spacing=8)
        card.add(CardHeader(tr("Columns in the file"), "list", tr("Set what each column is. A column left out is not stored.")))
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([tr("Column"), tr("Examples"), tr("Known?"), tr("Store as")])
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(44)
        self.table.setWordWrap(False)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.setTextElideMode(Qt.ElideRight)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.table.setAccessibleName(tr("Columns in the file and what each is stored as"))
        hh = self.table.horizontalHeader()
        hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        # a form, one row per column of the file in the file's order: not sorted, but every column but the
        # first (which takes the room that is left) can be dragged wider or narrower
        hh.setSectionResizeMode(0, QHeaderView.Stretch)
        for c_, w_ in ((1, 280), (2, 90), (3, 230)):
            hh.setSectionResizeMode(c_, QHeaderView.Interactive)
            self.table.setColumnWidth(c_, w_)
        card.add(self.table)
        v.addWidget(card, 1)
        self.first_days = label("", "small", wrap=True, sel=True)
        v.addWidget(self.first_days)
        row = QHBoxLayout()
        back = button(tr("Choose another file"), tip=tr("Go back and pick a different file. Nothing has been stored."))
        back.setAccessibleName(tr("Choose another file"))
        back.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        row.addWidget(back)
        row.addStretch(1)
        cancel = button(tr("Cancel"), tip=tr("Close without storing anything"))
        cancel.setAccessibleName(tr("Cancel"))
        cancel.clicked.connect(self.reject)
        row.addWidget(cancel)
        self.go = button(tr("Import"), "download", "primary", tr("Store these numbers for this account. Importing the same file again changes nothing."))
        self.go.setAccessibleName(tr("Import these numbers"))
        self.go.clicked.connect(self._import)
        row.addWidget(self.go)
        v.addLayout(row)
        return w

    def _choices(self, c: studio.Column) -> list[tuple[str, str]]:
        own = studio.custom_role(c.header)
        out = [(tr("Leave out"), studio.SKIP), (tr("Date"), studio.DATE)]
        out += [(tr(lab), key) for key, (lab, _names) in studio.ALIASES.items()]
        if own:
            out.append((tr("Keep as “{own}”", own=own[2:]), own))
        return out

    def _fill(self, rebuild: bool) -> None:
        pv = self.pv
        assert pv is not None
        days, vals = len(pv.days), pv.values
        kinds = [c for c in pv.columns if c.role and c.role != studio.DATE]
        if pv.ok:
            # i18n: {kinds} is "3 kinds of number" and {days} is "28 days", each in its own right plural form
            text = tr("{name} ({how}). Ready to store {n} numbers: {kinds} over {days}, {first} to {last}.", name=pv.name, how=pv.how,
                      n=i18n.fmt_int(vals), kinds=ntr("{n} kind of number", "{n} kinds of number", len(kinds)),
                      days=ntr("{n} day", "{n} days", days), first=pv.days[0][0], last=pv.days[-1][0])
        else:
            text = tr("{name} ({how}). Nothing can be stored yet: see below.", name=pv.name, how=pv.how)
        self.summary.setText(text)
        self.problems.setText("\n".join("•  " + p for p in pv.problems))
        self.problems.setVisible(bool(pv.problems))
        self.order_row.setVisible(not pv.order_certain or bool(self.order))
        self.order_box.blockSignals(True)
        self.order_box.setCurrentIndex(0 if pv.order == "dmy" else 1)
        self.order_box.blockSignals(False)
        self.go.setEnabled(pv.ok)
        self.go.setToolTip(tr("Store these numbers for this account. Importing the same file again changes nothing.") if pv.ok else
                           tr("Nothing to store yet: the file needs a date column and at least one column of numbers."))
        if rebuild or self.table.rowCount() != len(pv.columns):
            self.table.setRowCount(len(pv.columns))
            wide = 230
            for r, c in enumerate(pv.columns):
                for col, text in ((0, c.header), (1, ",  ".join(c.samples) or tr("(empty)"))):
                    it = QTableWidgetItem(text)
                    it.setToolTip(text)
                    self.table.setItem(r, col, it)
                box = QComboBox()
                for lab, key in self._choices(c):
                    box.addItem(lab, key)
                box.setToolTip(tr("What the column “{header}” is stored as", header=c.header))
                box.setAccessibleName(tr("Store the column {header} as", header=c.header))
                box.currentIndexChanged.connect(lambda _i, c=c, box=box: self._mapped(c.index, box.currentData()))
                self.table.setCellWidget(r, 3, box)
                wide = max(wide, min(360, box.sizeHint().width() + 8))   # room for the longest choice in any language
            self.table.setColumnWidth(3, wide)
        for r, c in enumerate(pv.columns):
            said = tr("Yes") if c.known and c.role else (tr("Set by you") if c.role else tr("No"))
            it = QTableWidgetItem(said)
            it.setToolTip(tr("The app knew this column by its name.") if c.known and c.role else
                          tr("You set what this column is.") if c.role else tr("The app does not know this column name. Set what it is, or leave it out."))
            self.table.setItem(r, 2, it)
            box = self.table.cellWidget(r, 3)
            if box is not None:
                box.blockSignals(True)
                i = box.findData(c.role)
                box.setCurrentIndex(i if i >= 0 else 0)
                box.blockSignals(False)
        if pv.days and kinds:
            lines = []
            for day, v in pv.days[-3:]:
                lines.append(f"{day}: " + ", ".join(f"{_label(k)} {x:,.6g}" for k, x in list(v.items())[:4]))
            self.first_days.setText("\n".join([tr("The newest days as they would be stored:")] + lines))
        else:
            self.first_days.setText("")
        self.first_days.setVisible(bool(self.first_days.text()))

    def _mapped(self, index: int, role) -> None:
        role = str(role or "")
        if role and self.pv is not None:   # a thing can only be one column: the one just chosen takes it
            for c in self.pv.columns:
                if c.index != index and c.role == role:
                    self.mapping[c.index] = studio.SKIP
        self.mapping[index] = role
        self._soon.start()

    def _order_changed(self) -> None:
        self.order = str(self.order_box.currentData() or "")
        self._soon.start()

    def _import(self) -> None:
        pv = self.pv
        if pv is None or not pv.ok:
            return
        self.go.setEnabled(False)
        self.go.setText(tr("Importing…"))
        db, aid = self.db, self.acc["id"]

        def work() -> None:
            try:
                out, err = studio.store(db, aid, pv), ""
                db.close()
            except Exception as e:  # noqa: BLE001
                out, err = None, f"{type(e).__name__}: {e}"
            try:
                self._stored.emit(out, err)
            except RuntimeError:
                pass

        threading.Thread(target=work, name="studio-store", daemon=True).start()

    # -- step 3: result ------------------------------------------------------------------------------
    def _page_done(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(10)
        self.done_text = label("", "", wrap=True, sel=True)
        v.addWidget(self.done_text)
        v.addStretch(1)
        row = QHBoxLayout()
        more = button(tr("Import another file"), tip=tr("Pick another file for the same account"))
        more.setAccessibleName(tr("Import another file"))
        more.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        row.addWidget(more)
        row.addStretch(1)
        ok = button(tr("Done"), kind="primary", tip=tr("Close this window"))
        ok.setAccessibleName(tr("Done"))
        ok.clicked.connect(self.accept)
        row.addWidget(ok)
        v.addLayout(row)
        return w

    def _on_stored(self, out, err: str) -> None:
        self.go.setEnabled(True)
        self.go.setText(tr("Import"))
        if out is None:
            self.problems.setText(tr("•  The numbers could not be stored ({err}). Nothing was changed.", err=err))
            self.problems.setVisible(True)
            return
        self.stored_any = True
        kinds = ", ".join(_label(m) for m in out["metrics"])
        self.done_text.setText("\n\n".join((
            # i18n: {days} is "28 days", in its own right plural form
            tr("Stored {n} numbers for @{handle}: {days}, {first} to {last}.", n=i18n.fmt_int(out['values']), handle=self.acc['handle'],
               days=ntr("{n} day", "{n} days", out['days']), first=out['first'], last=out['last']),
            tr("{new} are new and {replaced} replaced a number that was already stored for the same day.",
               new=i18n.fmt_int(out['new']), replaced=i18n.fmt_int(out['replaced'])),
            tr("Kinds of number: {kinds}.", kinds=kinds),
            tr("They are shown under Analytics → Audience → From TikTok Studio, marked as numbers you imported from TikTok."))))
        self.stack.setCurrentIndex(2)
