"""Move data to another PC: the two windows (make the file, import a file) and the card on the Storage
settings page that opens them. Counting folders, writing the file and unpacking one all run on worker
threads with a progress bar and a Cancel button; the screen's thread only shows what they report."""
from __future__ import annotations

import threading
import time
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QCheckBox, QDialog, QFileDialog, QGridLayout, QHBoxLayout, QMessageBox, QProgressBar, QScrollArea,
                               QVBoxLayout, QWidget)

from .. import APP_NAME, i18n, transfer
from .widgets import Card, CardHeader, ElideLabel, FlowLayout, button, fit_to_screen, label
from ..i18n import tr, ntr, N_

# shown with tr() where they are drawn
COUNT_NAMES = [("accounts", N_("Accounts")), ("lives", N_("Live sessions")), ("posts", N_("Posts")), ("activity", N_("Activity entries")),
               ("people", N_("People seen in lives"))]
PART_NAMES = [("chatlogs", N_("Chat and gifts of lives")), ("downloads", N_("Saved posts and stories")), ("recordings", N_("Recordings of lives"))]
PART_HELP = {"chatlogs": N_("Without these, past lives keep their date and totals but lose Replay, Search and the numbers in Analytics."),
             "downloads": N_("The videos and pictures of posts and stories the app saved."),
             "recordings": N_("The videos of recorded lives. Often the biggest part by far.")}


def _cancelled() -> str:
    """What transfer says when the person cancelled, in the language in use: that one is not an error to show."""
    return str(transfer.Cancelled())


def _plain(text: str = "", role: str = "", wrap: bool = True):
    lb = label(text, role, wrap=wrap)
    lb.setTextFormat(Qt.PlainText)
    return lb


def _body(dialog: QDialog) -> tuple[QVBoxLayout, QHBoxLayout]:
    """A dialog whose content scrolls when the window is small, with a row of buttons that always stays in view."""
    outer = QVBoxLayout(dialog)
    outer.setContentsMargins(0, 0, 0, 12)
    outer.setSpacing(8)
    inner = QWidget()
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    sa.setFrameShape(QScrollArea.NoFrame)
    sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    sa.setWidget(inner)
    outer.addWidget(sa, 1)
    v = QVBoxLayout(inner)
    v.setContentsMargins(18, 14, 18, 4)
    v.setSpacing(10)
    bottom = QHBoxLayout()
    bottom.setContentsMargins(18, 0, 18, 0)
    bottom.setSpacing(8)
    outer.addLayout(bottom)
    return v, bottom


class _Work(QDialog):
    """What the two windows share: a worker thread, a progress bar fed at most ten times a second, Cancel."""
    _progress = Signal(float, float, str)
    _done = Signal(object, str)

    def _setup_work(self) -> None:
        self._stop = threading.Event()
        self._busy = False
        self._last = 0.0
        self.bar = QProgressBar()
        self.bar.setRange(0, 1000)
        self.bar.setTextVisible(False)
        self.bar.setAccessibleName(tr("Progress"))
        self.bar.hide()
        self.state = _plain("", "small")
        self.state.hide()
        self._progress.connect(self._show_progress)
        self._done.connect(self._finished)

    def _tick(self, done: int, total: int, what: str) -> None:   # on the worker thread
        now = time.monotonic()
        if now - self._last >= 0.1 or done >= total:
            self._last = now
            try:
                self._progress.emit(float(done), float(total), str(what))
            except RuntimeError:
                pass

    def _show_progress(self, done: float, total: float, what: str) -> None:
        self.bar.setValue(int(1000 * done / total) if total > 0 else 0)
        name = what.replace("\\", "/").rsplit("/", 1)[-1]
        self.state.setText(tr("{done} of {total} · {name}", done=transfer.human(done), total=transfer.human(total), name=name))

    def _run(self, fn) -> None:
        self._busy = True
        self._stop.clear()
        self.bar.setValue(0)
        self.bar.show()
        self.state.show()

        def work() -> None:
            res, err = None, ""
            try:
                res = fn()
            except transfer.TransferError as e:
                err = str(e)
            except Exception as e:  # noqa: BLE001 - said in the window
                transfer.log.exception("moving data")
                err = tr("It stopped: {name}. The details are in the log. Nothing was replaced.", name=type(e).__name__)
            try:
                self._done.emit(res, err)
            except RuntimeError:
                pass  # the window is gone
        threading.Thread(target=work, name="move-data", daemon=True).start()

    def _finished(self, res, err: str) -> None:
        self._busy = False
        self.bar.hide()
        self.finished_work(res, err)

    def finished_work(self, res, err: str) -> None:  # pragma: no cover - each window has its own
        raise NotImplementedError

    def reject(self) -> None:
        if self._busy:   # closing while it works means Cancel: the worker tidies up and then the window can close
            self._stop.set()
            self.state.setText(tr("Stopping…"))
            return
        super().reject()


class ExportDialog(_Work):
    _sized = Signal(object)

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.setWindowTitle(tr("Move to another PC: make the file - {app_name}", app_name=APP_NAME))
        fit_to_screen(self, 640, 680, 440, 380)
        self._setup_work()
        self.sizes: dict | None = None
        self.out: Path | None = None
        v, bottom = _body(self)
        v.addWidget(label(tr("Make a file to take to another PC"), "title"))
        v.addWidget(_plain(" ".join((tr("One file with your accounts, the history of their lives and posts, your settings and whatever you tick below. "
                                        "Copy it to the other PC (a USB stick, a shared drive) and choose Import there."), tr(transfer.ONCE)))))
        card = Card()
        card.add(CardHeader(tr("What goes in the file"), "hard-drive"))
        self.always = _plain(tr("Always: the database and your settings. Counting the rest…"))
        card.add(self.always)
        self.checks: dict[str, QCheckBox] = {}
        for key, name in PART_NAMES:
            cb = QCheckBox(tr(name))
            cb.setChecked(key == "chatlogs")
            cb.setToolTip(tr(PART_HELP[key]))
            cb.setAccessibleName(tr(name))
            cb.toggled.connect(self._total)
            self.checks[key] = cb
            card.add(cb)
            card.add(_plain(tr(PART_HELP[key]), "small"))
        v.addWidget(card)
        keys = Card()
        keys.add(CardHeader(tr("Alert keys"), "shield"))
        self.keys = QCheckBox(tr("Include my alert keys"))
        self.keys.setAccessibleName(tr("Include my alert keys"))
        self.keys.setToolTip(tr("The ntfy topic and token, the Discord webhook link and the Telegram bot token and chat"))
        keys.add(self.keys)
        keys.add(_plain(tr("Off: the other PC keeps its own. On: the file carries your ntfy topic and token, your Discord webhook link and your "
                        "Telegram bot token, so anyone who gets the file can send to them. The phone app's pairing key is never included: "
                        "pair the phone again on the other PC."), "small"))
        v.addWidget(keys)
        where = Card()
        pick = button(tr("Choose…"), "folder-open", "", tr("Choose where the file is saved and what it is called"))
        pick.setAccessibleName(tr("Choose where the file is saved"))
        pick.clicked.connect(self._pick)
        where.add(CardHeader(tr("Where to save it"), "download", "", [pick]))
        self.path = ElideLabel(tr("No place chosen yet"), "mono")
        where.add(self.path)
        self.total = _plain("", "small")
        where.add(self.total)
        v.addWidget(where)
        v.addWidget(_plain(tr(transfer.PRIVACY), "small"))
        v.addWidget(self.bar)
        v.addWidget(self.state)
        v.addStretch(1)
        self.go = button(tr("Make the file"), "download", "primary", tr("Write the file. The app keeps working meanwhile."))
        self.go.setAccessibleName(tr("Make the file"))
        self.go.setEnabled(False)
        self.go.clicked.connect(self._start)
        self.show_btn = button(tr("Show in folder"), "folder-open", "", tr("Open the folder the file was saved in"))
        self.show_btn.setAccessibleName(tr("Show the file in its folder"))
        self.show_btn.clicked.connect(lambda: self.win.reveal(self.out))
        self.show_btn.hide()
        self.close_btn = button(tr("Cancel"), "x", "ghost", tr("Stop and close. A half-written file is removed."))
        self.close_btn.setAccessibleName(tr("Cancel or close"))
        self.close_btn.clicked.connect(self.reject)
        for b in (self.go, self.show_btn, self.close_btn):
            bottom.addWidget(b)
        bottom.addStretch(1)
        self._sized.connect(self._show_sizes)
        dp, stop = win.engine.dp, self._stop

        def count() -> None:
            try:
                res = transfer.sizes(dp)
            except Exception:  # noqa: BLE001 - the sizes are a help, not a need
                res = None
            try:
                if not stop.is_set():
                    self._sized.emit(res)
            except RuntimeError:
                pass
        threading.Thread(target=count, name="move-count", daemon=True).start()

    def _show_sizes(self, res) -> None:
        self.sizes = res
        if res is None:
            self.always.setText(tr("Always: the database and your settings. The other parts could not be counted."))
            return
        n, b = res.get(transfer.AVATARS, (0, 0))
        self.always.setText(tr("Always: the database ({database}), your settings and the watched accounts' pictures ({n} files, {size}).",
                                   database=transfer.human(res['database']), n=i18n.fmt_int(n), size=transfer.human(b)))
        for key, name in PART_NAMES:
            n, b = res.get(key, (0, 0))
            self.checks[key].setText(tr("{name}  ·  {n} files, {size}", name=tr(name), n=i18n.fmt_int(n), size=transfer.human(b)) if n
                                    else tr("{name}  ·  nothing saved yet", name=tr(name)))
            if not n:
                self.checks[key].setChecked(False)
                self.checks[key].setEnabled(False)
        self._total()

    def _need(self) -> int:
        if not self.sizes:
            return 0
        return (self.sizes["database"] + self.sizes.get(transfer.AVATARS, (0, 0))[1]
                + sum(self.sizes.get(k, (0, 0))[1] for k, cb in self.checks.items() if cb.isChecked()))

    def _total(self, *_a) -> None:
        if not self.sizes:
            return
        need = self._need()
        text = [tr("The file will be about {need} at most.", need=transfer.human(need))]   # whole sentences, joined with a space
        ok = True
        if self.out is not None:
            free = transfer.free_space(self.out.parent)
            room = need + self.sizes["database"] + transfer.MARGIN
            ok = free >= room
            text.append(tr("Free on that drive: {free}.", free=transfer.human(free)))
            if not ok:
                text.append(tr("That is not enough: choose another drive or untick a part."))
        self.total.setText(" ".join(text))
        self.go.setEnabled(self.out is not None and ok and not self._busy)

    def _pick(self) -> None:
        start = self.out or (Path.home() / "Downloads" if (Path.home() / "Downloads").is_dir() else Path.home()) / \
            f"TTHostKit-data-{time.strftime('%Y-%m-%d')}.zip"
        name, _f = QFileDialog.getSaveFileName(self, tr("Save the data file"), str(start), tr("TT HostKit data (*.zip)"))
        if not name:
            return
        self.out = Path(name if name.lower().endswith(".zip") else name + ".zip")
        self.path.setText(str(self.out))
        self._total()

    def _start(self) -> None:
        if self.out is None or self._busy:
            return
        what = {k: cb.isChecked() for k, cb in self.checks.items()} | {"alert_keys": self.keys.isChecked()}
        for w in list(self.checks.values()) + [self.keys, self.go]:
            w.setEnabled(False)
        self.show_btn.hide()
        win, out, stop = self.win, self.out, self._stop
        self._run(lambda: transfer.export_bundle(win.engine.dp, win.settings, out, what, self._tick, stop, db=win.db))

    def finished_work(self, man, err: str) -> None:
        for key, cb in self.checks.items():
            cb.setEnabled(bool(self.sizes and self.sizes.get(key, (0, 0))[0]))
        self.keys.setEnabled(True)
        if man is None:
            self.state.setText(err)
            self._total()
            if not isinstance(err, str) or not err.startswith(_cancelled()):
                self.win.toast(tr("The file was not made: {err}", err=err), "danger")
            return
        left = len(man.get("skipped") or [])
        text = [tr("Saved {name} ({size}, {n} files inside).", name=self.out.name, size=transfer.human(self.out.stat().st_size),
                   n=i18n.fmt_int(len(man['files']))),
                tr("Copy it to the other PC and choose Import there, under Settings, Storage.")]
        if left:
            text.append(ntr("{n} file was in use and was left out.", "{n} files were in use and were left out.", int(left)))
        self.state.setText(" ".join(text))
        self.show_btn.show()
        self.close_btn.setText(tr("Close"))
        self.go.setEnabled(True)
        self.win.toast(tr("Data file saved: {name}", name=self.out.name), "success")


class ImportDialog(_Work):
    _looked = Signal(object, object, str)

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.setWindowTitle(tr("Move to another PC: import a file - {app_name}", app_name=APP_NAME))
        fit_to_screen(self, 640, 660, 440, 380)
        self._setup_work()
        self.file: Path | None = None
        self.man: dict | None = None
        self.stage = "choose"
        v, bottom = _body(self)
        v.addWidget(label(tr("Import a file from another PC"), "title"))
        v.addWidget(_plain(" ".join((tr("Choose the file made on the other PC with “Make a file to take to another PC”."), tr(transfer.ONCE)))))
        src = Card()
        pick = button(tr("Choose the file…"), "folder-open", "", tr("Choose the data file from the other PC"))
        pick.setAccessibleName(tr("Choose the data file"))
        pick.clicked.connect(self._pick)
        self.pick = pick
        src.add(CardHeader(tr("The file"), "download", "", [pick]))
        self.path = ElideLabel(tr("No file chosen yet"), "mono")
        src.add(self.path)
        self.about = _plain(tr("When you choose a file, what is in it is shown here next to what is on this PC, before anything is changed."), "small")
        src.add(self.about)
        v.addWidget(src)
        self.cmp = Card()
        self.cmp.add(CardHeader(tr("What will be replaced"), "alert"))
        self.grid = QGridLayout()
        self.grid.setHorizontalSpacing(22)
        self.grid.setVerticalSpacing(4)
        self.cmp.add(self.grid)
        self.parts = _plain("", "small")
        self.cmp.add(self.parts)
        self.cmp.add(_plain(tr(transfer.NO_MERGE)))
        self.cmp.add(_plain(tr("Before the lists are replaced, a copy of this PC's database is put in the Backups folder of the data folder. "
                            "This PC's folders, proxy and phone pairing are never changed by an import."), "small"))
        self.keys_note = _plain("", "small")
        self.cmp.add(self.keys_note)
        self.cmp.hide()
        v.addWidget(self.cmp)
        v.addWidget(self.bar)
        v.addWidget(self.state)
        v.addStretch(1)
        self.go = button(tr("Import"), "download", "danger", tr("Unpack the file and replace this PC's lists with the ones in it, after asking once more"))
        self.go.setAccessibleName(tr("Import the file"))
        self.go.setEnabled(False)
        self.go.clicked.connect(self._start)
        self.restart = button(tr("Restart now"), "refresh-cw", "primary", tr("Restart {app_name} so the imported data takes its place. Recordings in progress are saved first.", app_name=APP_NAME))
        self.restart.setAccessibleName(tr("Restart now"))
        self.restart.clicked.connect(self._restart)
        self.restart.hide()
        self.close_btn = button(tr("Cancel"), "x", "ghost", tr("Stop and close"))
        self.close_btn.setAccessibleName(tr("Cancel or close"))
        self.close_btn.clicked.connect(self.reject)
        self.close_btn.setDefault(True)
        for b in (self.go, self.restart, self.close_btn):
            bottom.addWidget(b)
        bottom.addStretch(1)
        self._looked.connect(self._show_file)

    def _pick(self) -> None:
        start = Path.home() / "Downloads" if (Path.home() / "Downloads").is_dir() else Path.home()
        name, _f = QFileDialog.getOpenFileName(self, tr("Choose the data file"), str(self.file.parent if self.file else start), tr("TT HostKit data (*.zip)"))
        if name:
            self.look(Path(name))

    def look(self, file: Path) -> None:
        """Read what is in a file (off the screen's thread) and show it beside what is on this PC."""
        self.file, self.man = Path(file), None
        self.path.setText(str(self.file))
        self.about.setText(tr("Reading the file…"))
        self.go.setEnabled(False)
        self.cmp.hide()
        dp = self.win.engine.dp

        def work() -> None:
            man, here, err = None, {}, ""
            try:
                man = transfer.inspect_bundle(file)
                here = transfer.counts_of(dp.db)
            except transfer.TransferError as e:
                err = str(e)
            except Exception as e:  # noqa: BLE001 - said in the window
                err = tr("The file could not be read ({name}).", name=type(e).__name__)
            try:
                self._looked.emit(man, here, err)
            except RuntimeError:
                pass
        threading.Thread(target=work, name="move-look", daemon=True).start()

    def _show_file(self, man, here, err: str) -> None:
        if man is None:
            self.about.setText(tr("This file cannot be imported. {err}", err=err))
            return
        self.man = man
        made = i18n.fmt_date(man.get("made") or 0, "datetime")
        self.about.setText(tr("Made on {made} with {app_name} {app_version}. {size} in {n} files.", made=made, app_name=APP_NAME,
                              app_version=man.get('app_version', ''), size=transfer.human(man.get('total_bytes', 0)),
                              n=i18n.fmt_int(len(man['files']))))
        while self.grid.count():
            it = self.grid.takeAt(0)
            if it.widget() is not None:
                it.widget().deleteLater()
        for c, t in enumerate(("", tr("In the file"), tr("On this PC now"))):
            self.grid.addWidget(label(t, "small"), 0, c, Qt.AlignLeft if c == 0 else Qt.AlignRight)
        counts = man.get("counts") or {}
        for r, (key, name) in enumerate(COUNT_NAMES, start=1):
            self.grid.addWidget(label(tr(name)), r, 0)
            for c, src in ((1, counts), (2, here or {})):
                val = src.get(key)
                # i18n: in place of a number, when the file (or this PC) has no count for this line
                self.grid.addWidget(label(i18n.fmt_int(val) if isinstance(val, int) else tr("none")), r, c, Qt.AlignRight)
        self.grid.setColumnStretch(0, 1)
        parts = man.get("parts") or {}
        lines = []
        for key, name in PART_NAMES:
            p = parts.get(key) or {}
            lines.append(tr("{name}: {n} files, {size}", name=tr(name), n=i18n.fmt_int(int(p.get('files') or 0)),
                            size=transfer.human(p.get('bytes') or 0)) if p.get("files")
                         else tr("{name}: not in this file", name=tr(name)))
        self.parts.setText("\n".join([tr("Files that will be added to this PC's folders (a file that is already here is left as it is):")] + lines))
        if (man.get("includes") or {}).get("alert_keys"):
            self.keys_note.setText(tr("This file includes alert keys: after the import this PC sends alerts to the same ntfy topic, Discord channel "
                                   "and Telegram chat as the other PC."))
        else:
            self.keys_note.setText(tr("This file has no alert keys in it: this PC keeps its own ntfy, Discord and Telegram settings."))
        self.cmp.show()
        self.go.setEnabled(True)

    def _start(self) -> None:
        if self.file is None or self.man is None or self._busy:
            return
        c = self.man.get("counts") or {}
        ask = QMessageBox.question(
            self, tr("Replace this PC's lists?"),
            tr("Replace the accounts, lives, posts, activity and people on this PC with the ones in the file ({accounts} accounts, {lives} live sessions)?\n\nA copy of this PC's database is kept in the Backups folder first.\n\nIt will not delete or overwrite any recording, chat file or post that is already on this PC, and it will not change this PC's folders or its phone pairing.\n\nThe new lists take their place when {app_name} restarts.", accounts=i18n.fmt_int(int(c.get('accounts') or 0)), lives=i18n.fmt_int(int(c.get('lives') or 0)), app_name=APP_NAME),
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if ask != QMessageBox.Yes:
            return
        self.go.setEnabled(False)
        self.pick.setEnabled(False)
        win, file, stop = self.win, self.file, self._stop
        self._run(lambda: transfer.import_bundle(file, win.engine.dp, win.settings, self._tick, stop, db=win.db))

    def finished_work(self, res, err: str) -> None:
        self.pick.setEnabled(True)
        if res is None:
            self.state.setText(err)
            self.go.setEnabled(self.man is not None)
            if not err.startswith(_cancelled()):
                self.win.toast(tr("The import stopped: {err}", err=err), "danger")
            return
        text = [tr("Unpacked and checked: {n} files added.", n=i18n.fmt_int(res['added']))]   # whole sentences, joined with a space
        if res.get("already"):
            text.append(ntr("{n} file was already here.", "{n} files were already here.", int(res['already'])))
        if res.get("differs"):
            text.append(ntr("{n} file with the same name but a different size was already here and was left as it is.",
                            "{n} files with the same name but a different size were already here and were left as they are.", int(res['differs'])))
        text.append(tr("The lists from the file take their place when {app_name} restarts. Until then this PC keeps working with its own.",
                       app_name=APP_NAME))
        self.state.setText(" ".join(text))
        self.go.hide()
        self.pick.setEnabled(False)
        self.restart.show()
        self.close_btn.setText(tr("Later"))
        self.close_btn.setToolTip(tr("Close this window. The imported lists take their place the next time the app starts."))
        self.win.toast(tr("Import ready: restart {app_name} to finish", app_name=APP_NAME), "success")

    def _restart(self) -> None:
        self.accept()
        self.win.restart_app()


def open_export(win) -> None:
    ExportDialog(win).exec()


def open_import(win) -> None:
    ImportDialog(win).exec()


class MoveCard(Card):
    """On Settings, Storage: the two buttons, and what an import that is waiting or just finished did."""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.add(CardHeader(tr("Move to another PC"), "hard-drive", tr("Take your accounts, history and settings to another computer in one file")))
        self.add(_plain(" ".join((tr(transfer.ONCE), tr("Make the file here, copy it to the other PC, and import it there."))), "small"))
        row = FlowLayout(spacing=8)
        out = button(tr("Make a file to take to another PC"), "download", "", tr("Choose what goes in, see how big it will be, and save one file"))
        out.setAccessibleName(tr("Make a file to take to another PC"))
        out.clicked.connect(lambda: (open_export(win), self.refresh()))
        inn = button(tr("Import a file from another PC"), "folder-open", "", tr("Choose a file made on another PC. You see what it replaces before anything changes."))
        inn.setAccessibleName(tr("Import a file from another PC"))
        inn.clicked.connect(lambda: (open_import(win), self.refresh()))
        row.addWidget(out)
        row.addWidget(inn)
        self.restart = button(tr("Restart now"), "refresh-cw", "primary", tr("Restart {app_name} so the imported data takes its place", app_name=APP_NAME))
        self.restart.setAccessibleName(tr("Restart now to finish the import"))
        self.restart.clicked.connect(win.restart_app)
        self.undo = button(tr("Do not import after all"), "x", "ghost", tr("Forget the import that is waiting. Files it added stay; nothing else changed."))
        self.undo.setAccessibleName(tr("Do not import after all"))
        self.undo.clicked.connect(self._undo)
        row.addWidget(self.restart)
        row.addWidget(self.undo)
        self.add(row)
        self.note = _plain("", "small")
        self.add(self.note)
        self.refresh()

    def _undo(self) -> None:
        transfer.cancel_pending(self.win.engine.dp)
        self.win.toast(tr("The waiting import was dropped. This PC keeps its own lists."))
        self.refresh()

    def refresh(self) -> None:
        dp = self.win.engine.dp
        wait = transfer.pending(dp)
        last = transfer.last_result(dp)
        self.restart.setVisible(wait is not None)
        self.undo.setVisible(wait is not None)
        text = ""
        if wait is not None:
            if wait.get("bundle"):
                text = tr("An import from {bundle} is unpacked and waiting. It takes its place when {app_name} restarts; "
                          "until then this PC keeps working with its own lists.", bundle=wait["bundle"], app_name=APP_NAME)
            else:
                text = tr("An import from a file is unpacked and waiting. It takes its place when {app_name} restarts; "
                          "until then this PC keeps working with its own lists.", app_name=APP_NAME)
        elif last is not None:
            day = i18n.fmt_date(last.get("when") or 0, "datetime")
            if last.get("ok"):
                kept = Path(last["kept"]).name if last.get("kept") else ""
                text = (tr("Last import: {day}, from {bundle}.", day=day, bundle=last["bundle"]) if last.get("bundle")
                        else tr("Last import: {day}, from a file.", day=day))
                if kept:
                    text = " ".join((text, tr("The database from before is kept as {kept} in the Backups folder.", kept=kept)))
            elif last.get("error"):
                text = tr("The import of {day} was not applied: {error}", day=day, error=last["error"])
            else:
                text = tr("The import of {day} was not applied: unknown reason", day=day)
        self.note.setText(text)
        self.note.setVisible(bool(text))


def move_card(win) -> QWidget:
    return MoveCard(win)
