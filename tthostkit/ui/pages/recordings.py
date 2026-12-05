"""Recordings: every recording of every account in one list, newest first. Find one by account, name
or date; play it with its chat, open its folder, keep it for ever or delete it.

The folders are read on a worker thread and the list is a model the view asks row by row, so it stays
quick with thousands of files. How long a recording plays and its small picture are read (by ffmpeg) only
for the rows on screen, in the background, and remembered in the cache folder."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import threading
import time
from pathlib import Path

from PySide6.QtCore import QAbstractTableModel, QItemSelection, QItemSelectionModel, QModelIndex, QObject, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QKeySequence, QPainter, QPainterPath, QPixmap, QShortcut
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QHBoxLayout, QHeaderView, QMenu, QMessageBox,
                               QStackedWidget, QTableView, QVBoxLayout, QWidget)

from ... import paths, plat
from ...logic import human_duration, who
from ...paths import walk
from ...recorder import safe_name
from ...replay import recording_start
from .. import icons, theme
from ..widgets import (Card, Doing, ElideLabel, EmptyState, FlowLayout, Pill, SearchBox, Segmented, add_account, button, label)
from .base import Page
from .library import fmt_size
from ... import i18n
from ...i18n import tr, ntr, N_

VIDEO_EXT = (".mp4", ".mkv", ".ts", ".flv")
COLS = [N_("Account"), N_("Date"), N_("Length"), N_("Size"), N_("Status"), N_("File")]   # shown with tr() by the model
C_ACCOUNT, C_DATE, C_LENGTH, C_SIZE, C_STATUS, C_FILE = range(6)
ROW_H = 50
TW, TH = 27, 42      # the small picture: upright, as lives are
RESCAN_AFTER = 60.0  # seconds before the folders are read again while the page is on show


# -- no Qt below, until the model ---------------------------------------------------------------------
def folder_key(name: str) -> str:
    """The name of an account's recordings folder as it is compared (Windows and most Macs ignore case)."""
    return safe_name(name or "").lower()


def scan(root: str | Path, stop: threading.Event | None = None) -> list[dict]:
    """Every recording under the recordings folder, newest first. Each: {path, folder, name, size, mtime, when}.
    `when` is the start time in the file's name, or else when the file was last written. Nothing is opened:
    the folder listing already carries the sizes and times."""
    root = Path(root)
    out: list[dict] = []
    for f, e in walk(root):
        if stop is not None and stop.is_set():
            return []
        if f.suffix.lower() not in VIDEO_EXT:
            continue
        try:
            if not e.is_file():
                continue
            st = e.stat()
        except OSError:
            continue  # gone since it was listed (the recorder removes a .ts once it is joined)
        out.append({"path": str(f), "folder": "" if f.parent == root else f.parent.name, "name": f.name,
                    "size": int(st.st_size), "mtime": float(st.st_mtime), "when": recording_start(f) or float(st.st_mtime)})
    out.sort(key=lambda r: r["when"], reverse=True)
    return out


def search_text(row: dict, account: str = "") -> str:
    """What the search box looks through for one recording: its file name, its account and its date written
    the ways people type one (2026-03-07, 07 Mar 2026, March, Saturday)."""
    t = time.localtime(row["when"])
    words = [row["name"], row["folder"], account, time.strftime("%Y-%m-%d %d %b %Y %B %A %H:%M", t), str(t.tm_mday)]
    if i18n.language() != i18n.SOURCE:   # the month and the day as the language in use names them, beside the English names
        words.append(i18n.strftime("%b %B %A", t))
    return " ".join(words).lower()


def filtered(rows: list[dict], query: str = "", folder: str = "", names: dict | None = None) -> list[dict]:
    """The recordings of one account folder (all when `folder` is empty) that contain every word of the query."""
    words = [w.lstrip("@") for w in query.lower().split()]
    words = [w for w in words if w]
    names = names or {}
    lang = i18n.language()   # the text kept for a row holds month and day names: it is kept for one language
    out = []
    for r in rows:
        if folder and folder_key(r["folder"]) != folder:
            continue
        if words:
            kept = r.get("_blob")
            if kept is None or kept[0] != lang:
                kept = r["_blob"] = (lang, search_text(r, names.get(folder_key(r["folder"]), "")))
            blob = kept[1]
            if not all(w in blob for w in words):
                continue
        out.append(r)
    return out


_DURATION = re.compile(r"Duration:\s*(\d+):(\d\d):(\d\d(?:\.\d+)?)")


def parse_duration(text: str) -> float | None:
    """Seconds, from what ffmpeg prints about a file; None when it could not tell."""
    m = _DURATION.search(text or "")
    if not m:
        return None
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def probe(ffmpeg: str, path: str, thumb: Path) -> tuple[float | None, bool]:
    """One look at a recording: (seconds it plays or None, whether a small picture was written to `thumb`).
    Raises FileNotFoundError when there is no ffmpeg to ask."""
    cmd = [ffmpeg, "-hide_banner", "-nostdin", "-y", "-ss", "1", "-i", path, "-frames:v", "1",
           "-vf", "scale=-2:168", "-q:v", "6", str(thumb)]
    r = subprocess.run(cmd, capture_output=True, timeout=45, creationflags=plat.NO_WINDOW, stdin=subprocess.DEVNULL)
    try:
        has = thumb.stat().st_size > 0
    except OSError:
        has = False
    return parse_duration((r.stderr or b"").decode("utf-8", "replace")), has


def recstatus():
    """The module that keeps the "keep for ever" marks, when this version of the app has it."""
    try:
        from ... import recstatus as m
    except Exception:  # noqa: BLE001 - not there (or not loadable): the control is hidden
        return None
    return m if callable(getattr(m, "is_kept", None)) and callable(getattr(m, "set_kept", None)) else None


# -- lengths and pictures, read in the background ------------------------------------------------------
class Prober(QObject):
    """Reads how long a recording plays and a small picture of it, one file at a time on its own thread, for
    the rows the list is showing. What it learns is kept in the cache folder, keyed by the file's name, size
    and time, so a file is read once."""
    done = Signal(str)  # the path whose length or picture is now known ("" = everything may have changed)
    WAITING = 60        # rows asked for and not yet read; older requests are dropped (asked again when shown again)

    def __init__(self, cache_dir: Path, ffmpeg_setting: str = ""):
        super().__init__()
        self.dir = Path(cache_dir)
        self.ffmpeg_setting = ffmpeg_setting
        self.info: dict[str, dict] = {}    # key -> {"s": seconds or None, "t": picture written}
        self.available: bool | None = None  # None until the first file was tried
        self._todo: list[dict] = []
        self._batch, self._asked = 0, 0.0   # rows asked for in one go (one drawing of the list) are read top to bottom
        self._pending: set[str] = set()
        self._cv = threading.Condition()
        self._stop = False
        self._thread: threading.Thread | None = None
        self._pix: dict[str, QPixmap] = {}
        self._unsaved = 0

    @staticmethod
    def key(row: dict) -> str:
        return hashlib.md5(f"{row['path']}|{row['size']}|{int(row['mtime'])}".encode("utf-8", "replace")).hexdigest()

    def known(self, row: dict) -> dict | None:
        return self.info.get(self.key(row))

    def want(self, row: dict) -> None:
        """Ask for this file to be read soon. The rows drawn last (what is on screen now) go before
        rows asked for earlier; within one drawing they are read from the top."""
        if self.available is False or self._stop:
            return
        k = self.key(row)
        with self._cv:
            if k in self.info or k in self._pending:
                return
            self._pending.add(k)
            now = time.monotonic()
            if now - self._asked > 0.2:
                self._batch += 1
            self._asked = now
            self._todo.append({"path": row["path"], "key": k, "batch": self._batch})
            if len(self._todo) > self.WAITING:
                self._pending.discard(self._todo.pop(0)["key"])
            if self._thread is None:
                self._thread = threading.Thread(target=self._work, name="recordings-probe", daemon=True)
                self._thread.start()
            self._cv.notify()

    def pixmap(self, row: dict) -> QPixmap | None:
        k = self.key(row)
        pm = self._pix.get(k)
        if pm is None and (self.info.get(k) or {}).get("t"):
            pm = QPixmap(str(self.dir / (k + ".jpg")))
            if pm.isNull():
                return None
            if len(self._pix) > 600:
                self._pix.clear()
            self._pix[k] = pm
        return pm

    def _load(self) -> None:
        try:
            data = json.loads((self.dir / "info.json").read_text(encoding="utf-8"))
            if isinstance(data, dict):
                self.info.update({k: v for k, v in data.items() if isinstance(v, dict)})
        except (OSError, ValueError):
            pass

    def _save(self) -> None:
        self._unsaved = 0  # tried once; a folder that cannot be written is tried again after the next file
        try:
            self.dir.mkdir(parents=True, exist_ok=True)
            tmp = self.dir / "info.tmp"
            tmp.write_text(json.dumps(self.info), encoding="utf-8")
            tmp.replace(self.dir / "info.json")
        except OSError:
            pass

    def _tell(self, path: str) -> None:
        try:
            self.done.emit(path)
        except RuntimeError:
            pass  # the page went meanwhile

    def _work(self) -> None:
        self._load()
        self._tell("")
        ffmpeg = paths.find_ffmpeg(self.ffmpeg_setting)
        while True:
            with self._cv:
                while not self._todo and not self._stop:
                    if self._unsaved:
                        break
                    self._cv.wait()
                if self._stop:
                    break
                job = None
                if self._todo:
                    newest = max(j["batch"] for j in self._todo)
                    job = self._todo.pop(next(i for i, j in enumerate(self._todo) if j["batch"] == newest))
            if job is None:  # nothing left to read: write down what was learnt
                self._save()
                continue
            if job["key"] in self.info:
                self._pending.discard(job["key"])
                continue
            try:
                self.dir.mkdir(parents=True, exist_ok=True)
                seconds, has = probe(ffmpeg, job["path"], self.dir / (job["key"] + ".jpg"))
                self.available = True
            except FileNotFoundError:
                self.available = False  # no ffmpeg on this computer: lengths stay unknown, nothing more is tried
                with self._cv:
                    self._todo.clear()
                    self._pending.clear()
                self._tell("")
                continue
            except Exception:  # noqa: BLE001 - a file that cannot be read has an unknown length
                seconds, has = None, False
            self.info[job["key"]] = {"s": seconds, "t": bool(has)}
            self._pending.discard(job["key"])
            self._unsaved += 1
            self._tell(job["path"])
        if self._unsaved:
            self._save()

    def forget(self, row: dict) -> None:
        """A recording was removed: drop what was kept about it."""
        k = self.key(row)
        self.info.pop(k, None)
        self._pix.pop(k, None)
        try:
            (self.dir / (k + ".jpg")).unlink()
        except OSError:
            pass

    def stop(self) -> None:
        with self._cv:
            self._stop = True
            self._cv.notify_all()


# -- the list -------------------------------------------------------------------------------------------
class RecModel(QAbstractTableModel):
    """The recordings on show. The view asks for the rows it draws and no others."""

    def __init__(self, page: "RecordingsPage"):
        super().__init__(page)
        self.page = page
        self.rows: list[dict] = []
        self.order = (C_DATE, Qt.DescendingOrder)
        self._blank: dict[str, QPixmap] = {}

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(COLS)

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return tr(COLS[section])
        if orientation == Qt.Horizontal and role == Qt.TextAlignmentRole:
            return int((Qt.AlignRight if section in (C_LENGTH, C_SIZE) else Qt.AlignLeft) | Qt.AlignVCenter)
        return None

    def set_rows(self, rows: list[dict]) -> None:
        self.beginResetModel()
        self.rows = self._sorted(rows)
        self.endResetModel()

    def _sorted(self, rows: list[dict]) -> list[dict]:
        col, order = self.order
        p = self.page
        key = {C_ACCOUNT: lambda r: p.account_name(r).lower(), C_DATE: lambda r: r["when"],
               C_LENGTH: lambda r: p.seconds(r) if p.seconds(r) is not None else -1.0, C_SIZE: lambda r: r["size"],
               C_STATUS: lambda r: p.status(r), C_FILE: lambda r: r["name"].lower()}[col]
        return sorted(rows, key=key, reverse=order == Qt.DescendingOrder)

    def sort(self, column: int, order=Qt.AscendingOrder) -> None:
        self.order = (column, order)
        keep = self.page.selected_paths()
        self.layoutAboutToBeChanged.emit()
        self.rows = self._sorted(self.rows)
        self.layoutChanged.emit()
        self.page.select_paths(keep)

    def touch(self, path: str = "") -> None:
        """Something about a recording (or, with no path, any of them) changed: draw it again."""
        if not self.rows:
            return
        if path:
            i = next((i for i, r in enumerate(self.rows) if r["path"] == path), -1)
            if i < 0:
                return
            self.dataChanged.emit(self.index(i, 0), self.index(i, len(COLS) - 1))
        else:
            self.dataChanged.emit(self.index(0, 0), self.index(len(self.rows) - 1, len(COLS) - 1))

    def _placeholder(self) -> QPixmap:
        t = theme.current()
        pm = self._blank.get(t.name)
        if pm is None:
            pm = QPixmap(TW * 2, TH * 2)
            pm.setDevicePixelRatio(2)
            pm.fill(Qt.transparent)
            p = QPainter(pm)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(t.surface2))
            p.drawRoundedRect(QRectF(0, 0, TW, TH), 5, 5)
            p.drawPixmap(int((TW - 14) / 2), int((TH - 14) / 2), icons.pixmap("film", t.muted, 14))
            p.end()
            self._blank[t.name] = pm
        return pm

    def _picture(self, r: dict) -> QPixmap:
        src = self.page.prober.pixmap(r)
        if src is None:
            return self._placeholder()
        k = "s:" + Prober.key(r)
        pm = self._blank.get(k)
        if pm is None:
            pm = QPixmap(TW * 2, TH * 2)
            pm.setDevicePixelRatio(2)
            pm.fill(Qt.transparent)
            p = QPainter(pm)
            p.setRenderHint(QPainter.Antialiasing)
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            clip = QPainterPath()
            clip.addRoundedRect(QRectF(0, 0, TW, TH), 5, 5)
            p.setClipPath(clip)
            f = min(src.width() / TW, src.height() / TH)  # the middle of the picture, cut to the tile
            sw, sh = TW * f, TH * f
            p.drawPixmap(QRectF(0, 0, TW, TH), src, QRectF((src.width() - sw) / 2, (src.height() - sh) / 2, sw, sh))
            p.end()
            if len(self._blank) > 800:
                self._blank.clear()
            self._blank[k] = pm
        return pm

    def data(self, idx: QModelIndex, role=Qt.DisplayRole):
        if not idx.isValid() or not (0 <= idx.row() < len(self.rows)):
            return None
        r = self.rows[idx.row()]
        c = idx.column()
        p = self.page
        if role == Qt.DisplayRole:
            if c == C_ACCOUNT:
                return p.account_name(r)
            if c == C_DATE:
                return i18n.fmt_date(r["when"], "full_datetime")
            if c == C_LENGTH:
                return p.length_text(r)
            if c == C_SIZE:
                return fmt_size(r["size"])
            if c == C_STATUS:
                return p.status(r)
            return r["name"]
        if role == Qt.DecorationRole and c == C_ACCOUNT:
            if not p.is_active(r):
                p.prober.want(r)
            return self._picture(r)
        if role == Qt.ToolTipRole:
            if c == C_LENGTH:
                return p.length_tip(r)
            if c == C_STATUS and p.status(r):
                return p.status_tip(r)
            return f"{p.account_name(r)}\n{r['path']}\n" + tr("The arrow at the end of the row plays it; the three dots open more.")
        if role == Qt.TextAlignmentRole:
            return int((Qt.AlignRight if c in (C_LENGTH, C_SIZE) else Qt.AlignLeft) | Qt.AlignVCenter)
        if role == Qt.ForegroundRole:
            t = theme.current()
            if c == C_STATUS:
                return QColor(t.live if p.is_active(r) else t.accent)
            if c in (C_FILE, C_LENGTH, C_SIZE):
                return QColor(t.text2)
        if role == Qt.UserRole:
            return r
        return None


class RecView(QTableView):
    """The list. It says when its own width changed, so the columns can be fitted to it."""
    resized = Signal()

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self.resized.emit()


class RecordingsPage(Page):
    _scanned = Signal(int, object)  # which scan, its rows

    def __init__(self, win):
        self.search = SearchBox(tr("Search by name or date"))
        self.search.setMinimumWidth(210)
        self.search.setToolTip(tr("Type part of a name or a date, for example: nova march, 2026-03-07, saturday"))
        self.search.setAccessibleName(tr("Search recordings"))
        self.acc = QComboBox()
        self.acc.setMinimumWidth(180)
        self.acc.setMaximumWidth(280)
        self.acc.setToolTip(tr("Show the recordings of one account"))   # (hidden: the switch at the top picks it)
        self.acc.setAccessibleName(tr("Account"))
        self.folder_btn = button(tr("Open folder"), "folder-open", "", tr("Open the recordings folder in {files_app}", files_app=tr(plat.FILES_APP)))
        self.folder_btn.setAccessibleName(tr("Open the recordings folder"))
        super().__init__(win, tr("Recordings"), tr("Every recording from every account, newest first"),
                         [self.search, self.acc, self.folder_btn], scroll=False)
        self.folder_btn.clicked.connect(lambda: self.win.open_path(self.engine.dp.recordings))
        self.search.textChanged.connect(lambda _t: self._apply())
        self.acc.currentIndexChanged.connect(lambda _i: self._apply())
        self.acc.activated.connect(self._picked_account)
        self.acc.hide()  # one account picker in the app: the switch at the top (MainWindow.set_focus); this box only follows it

        self._all: list[dict] = []
        self._names: dict[str, str] = {}      # folder key -> "Nickname (@handle)"
        self._acc_sig = None
        self._kept: dict[str, bool] = {}
        self._widths: tuple = ("", {})        # the language, and the widths of the columns that have a set width in it
        self._kept_all = None                 # every kept file, read once per look at the folders (None: ask file by file)
        self._gen = 0
        self._scanning = False
        self._again = False
        self._scanned_once = False
        self._last_scan = 0.0
        self._sig = None
        self._stop = threading.Event()
        self.rs = recstatus()
        self.prober = Prober(self.engine.dp.cache / "recordings", str(self.settings.get("live.ffmpeg_path") or ""))
        self.prober.done.connect(self._probed, Qt.QueuedConnection)
        self._scanned.connect(self._on_scanned, Qt.QueuedConnection)

        # one line that says whether recording is armed, and the way to the reasons and the missed lives
        self.status_card = self.missed_list = None
        self.tabs = Segmented([("list", tr("Recordings")), ("status", tr("Status and missed lives"))], "list")
        self.tabs.setAccessibleName(tr("Recordings, or recording status and missed lives"))
        self.tabs.setToolTip(tr("Recordings: every recording. Status and missed lives: whether lives are recorded by themselves, "
                             "what is in the way, and the lives that were not recorded."))
        self.tabs.changed.connect(self._show_tab)
        self.armed = Pill("", "neutral", dot=True)
        self.armed_text = ElideLabel("", "small", Qt.ElideRight)
        self.armed_text.setMinimumWidth(80)
        self.missed_pill = Pill("", "warning")
        strip = QHBoxLayout()
        strip.setContentsMargins(0, 0, 0, 0)
        strip.setSpacing(10)
        strip.addWidget(self.tabs)
        strip.addWidget(self.armed)
        strip.addWidget(self.armed_text, 1)
        strip.addWidget(self.missed_pill)
        self.body.addLayout(strip)
        self.stack = QStackedWidget()
        list_page = QWidget()
        lv = QVBoxLayout(list_page)
        lv.setContentsMargins(0, 0, 0, 0)
        lv.setSpacing(8)

        bar = FlowLayout(spacing=8)
        self.b_play = button(tr("Play"), "play", "primary", tr("Play the recording with its chat and gifts when the live was saved, or else in your video player (Enter)"))
        self.b_show = button(tr("Show in folder"), "folder-open", "", tr("Show the file in {files_app}", files_app=tr(plat.FILES_APP)))
        self.b_keep = button(tr("Keep for ever"), "pin", "", tr("Mark the selected recordings to keep for ever: no clean-up removes them, and Delete asks about each of them by name first"),
                             checkable=True)
        self.b_del = button(tr("Delete"), "trash", "danger", tr("Move the selected recordings to the Recycle Bin (Del). You are asked first."))
        for b, name in ((self.b_play, tr("Play the recording")), (self.b_show, tr("Show the file in its folder")),
                        (self.b_keep, tr("Keep for ever")), (self.b_del, tr("Delete the selected recordings"))):
            b.setAccessibleName(name)
            if b is self.b_keep and self.rs is None:
                continue   # never added, so never shown (hiding a widget that has no parent yet is how windows flash)
            bar.addWidget(b)
        self.summary = label("", "small")
        self.summary.setMinimumHeight(30)
        bar.addWidget(self.summary)
        self.busy = Doing()
        bar.addWidget(self.busy)
        self.busy.hide()
        lv.addLayout(bar)
        self.b_play.clicked.connect(self._play)
        self.b_show.clicked.connect(self._show_in_folder)
        self.b_keep.clicked.connect(self._toggle_keep)
        self.b_del.clicked.connect(self._delete)

        card = Card(pad=8)
        self.model = RecModel(self)
        v = RecView()
        self.view = v
        v.setModel(self.model)
        v.resized.connect(self._fit_columns)
        v.setAccessibleName(tr("Recordings"))
        v.setSelectionBehavior(QAbstractItemView.SelectRows)
        v.setSelectionMode(QAbstractItemView.ExtendedSelection)
        v.setEditTriggers(QAbstractItemView.NoEditTriggers)
        v.setShowGrid(False)
        v.setWordWrap(False)
        v.setTextElideMode(Qt.ElideRight)
        v.setIconSize(QSize(TW, TH))
        v.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        v.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        v.verticalHeader().hide()
        v.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        v.verticalHeader().setDefaultSectionSize(ROW_H)
        hh = v.horizontalHeader()
        hh.setMinimumSectionSize(50)
        hh.setStretchLastSection(True)
        hh.setSortIndicatorShown(True)
        hh.setToolTip(tr("Click a heading to sort by it"))
        hh.setStyleSheet("QHeaderView::down-arrow, QHeaderView::up-arrow { subcontrol-origin: padding; "
                         "subcontrol-position: center right; width: 9px; height: 9px; right: 4px; }")
        v.setSortingEnabled(True)
        v.sortByColumn(C_DATE, Qt.DescendingOrder)
        v.doubleClicked.connect(lambda _i: self._play())
        v.setContextMenuPolicy(Qt.CustomContextMenu)
        v.customContextMenuRequested.connect(self._menu)
        v.selectionModel().selectionChanged.connect(lambda *_a: self._selection_changed())
        from ..tablelook import row_look   # the arrow at the end of a row plays it; the three dots open its menu
        row_look(v, kinds={C_ACCOUNT: "text", C_DATE: "text", C_LENGTH: "number", C_SIZE: "number", C_STATUS: "text", C_FILE: "text"},
                 primary_tip=tr("Play this recording (Enter, or double-click the row)"),
                 menu_tip=tr("Play, show in folder, send to phone, keep for ever, delete (the same menu as a right-click)"))
        for keys, fn in ((QKeySequence(Qt.Key_Return), self._play), (QKeySequence(Qt.Key_Enter), self._play),
                         (QKeySequence(QKeySequence.Delete), self._delete)):
            sc = QShortcut(keys, v, activated=fn)
            sc.setContext(Qt.WidgetShortcut)
        card.add(v, 1)
        go_settings = button(tr("Open Settings"), "settings", "", tr("Open Settings, where auto-record is switched on under Live"))
        go_settings.clicked.connect(lambda: self.win.go("settings"))
        self.empty_none = EmptyState("video", tr("No recordings yet"),
                                     tr("A live is recorded when you press Record while watching it, or by itself when auto-record "
                                     "is on in Settings → Live. Every recording from every account then shows here, newest first."),
                                     go_settings)
        card.add(self.empty_none)
        clear = button(tr("Show everything"), "x", "", tr("Clear the search and show every account"))
        clear.clicked.connect(self._clear_filters)
        self.empty_filter = EmptyState("search", tr("Nothing matches"), tr("No recording fits this search and account. "
                                       "Try fewer words, or part of a date such as 2026-03 or saturday."), clear)
        card.add(self.empty_filter)
        self.empty_wait = EmptyState("clock", tr("Looking through your recordings…"),
                                     tr("The list appears as soon as the folders have been read."), compact=True)
        card.add(self.empty_wait)
        lv.addWidget(card, 1)
        self.stack.addWidget(list_page)
        self.stack.addWidget(self._status_page())
        self.body.addWidget(self.stack, 1)
        self._show_state()
        self._selection_changed()
        self._status_line()

    # -- recording status and the lives that were missed -------------------------------------------------------
    def _status_page(self) -> QWidget:
        """The second tab: the status card, as tall as it needs, and the missed lives in the room below it."""
        host = QWidget()
        row = QVBoxLayout(host)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(10)
        try:
            from ..recstatus import MissedLivesList, RecordingStatusCard
            self.status_card = RecordingStatusCard(self.win)
            self.missed_list = MissedLivesList(self.win)
        except Exception:  # noqa: BLE001 - the list of recordings must open whatever happens here
            self.status_card = self.missed_list = None
            self.tabs.buttons["status"].setEnabled(False)
            row.addWidget(EmptyState("alert", tr("Recording status is not available"), tr("The list of recordings works as usual.")), 1)
            return host
        self.missed_list.changed.connect(self._status_line)
        row.addWidget(self.status_card)
        row.addWidget(self.missed_list, 1)
        return host

    def _show_tab(self, key: str) -> None:
        self.tabs.set(key)
        self.stack.setCurrentIndex(1 if key == "status" else 0)
        if key == "status" and self.status_card is not None:
            self.status_card.refresh()
            self.missed_list.refresh()
        self._status_line()

    def _status_line(self) -> None:
        """The one line above the list: armed or not, in the status card's own words, and how many lives were missed."""
        c = self.status_card
        if c is None:
            self.armed.set("")
            self.armed_text.setText("")
            self.missed_pill.set("")
            return
        self.armed.set(c.pill.text().lstrip("● "))
        self.armed._fg, self.armed._bg = c.pill._fg, c.pill._bg   # the same words in the same colour as the card's own pill
        self.armed.update()
        self.armed_text.setToolTip(c.summary.text())
        on_list = self.tabs.value() == "list"
        self.armed_text.setText(c.summary.text() if on_list else "")
        try:
            n = self.rs.unread(self.db) if self.rs is not None else 0
        except Exception:  # noqa: BLE001
            n = 0
        # i18n: {n} lives were not recorded
        self.missed_pill.set(tr("{n} missed", n=i18n.fmt_int(n)) if n and on_list else "", "warning")
        self.missed_pill.setToolTip(tr("Lives that were not recorded, or only in part. Open Status and missed lives for the reasons."))

    # -- what a row says ---------------------------------------------------------------------------
    def account_name(self, r: dict) -> str:
        if not r["folder"]:
            return tr("No account folder")
        return self._names.get(folder_key(r["folder"])) or f"@{r['folder']}"

    def is_active(self, r: dict) -> bool:
        """Is this file being written by a recording that is running now?"""
        try:
            return any(str(getattr(rec, "ts_path", "")) == r["path"] or str(getattr(rec, "final_path", "") or "") == r["path"]
                       for rec in self.engine.recorders.values())
        except RuntimeError:
            return False

    def is_kept(self, r: dict) -> bool:
        if self.rs is None:
            return False
        k = self._kept.get(r["path"])
        if k is None:
            try:
                k = r["path"] in self._kept_all if self._kept_all is not None else bool(self.rs.is_kept(self.db, r["path"]))
            except Exception:  # noqa: BLE001 - a mark that cannot be read is no mark
                k = False
            self._kept[r["path"]] = k
        return k

    def status(self, r: dict) -> str:
        if self.is_active(r):
            return tr("Recording now")
        return tr("Kept for ever") if self.is_kept(r) else ""

    def status_tip(self, r: dict) -> str:
        if self.is_active(r):
            return tr("This recording is still running. It can be played and deleted once it has ended.")
        return tr("Marked to keep for ever: no clean-up removes it, and Delete asks about it by name first.")

    def seconds(self, r: dict) -> float | None:
        return (self.prober.known(r) or {}).get("s")

    def length_text(self, r: dict) -> str:
        if self.is_active(r):
            return tr("running")   # i18n: in the Length column: this recording is still being made
        info = self.prober.known(r)
        if info is None:
            return tr("unknown") if self.prober.available is False else "…"   # i18n: in the Length column: the length is not known
        return human_duration(info["s"]) if info.get("s") else tr("unknown")

    def length_tip(self, r: dict) -> str:
        if self.is_active(r):
            return tr("Still recording: the length is known when it ends.")
        info = self.prober.known(r)
        if info is None and self.prober.available is False:
            return tr("ffmpeg was not found on this computer, so the length cannot be read.")
        if info is None:
            return tr("Reading the length…")
        return tr("How long the recording plays.") if info.get("s") else tr("The length could not be read from this file.")

    # -- reading the folders ---------------------------------------------------------------------------
    def _accounts(self) -> None:
        """Account names for the folders, and the account picker (pinned accounts first, like every list)."""
        accs = self.db.accounts()
        known = {folder_key(a["handle"]) for a in accs}
        other = sorted({r["folder"] for r in self._all if r["folder"] and folder_key(r["folder"]) not in known}, key=str.lower)
        sig = (tuple((a["id"], a["handle"], a.get("nickname"), a.get("avatar_path")) for a in accs), tuple(other))
        if sig == self._acc_sig:
            return
        self._acc_sig = sig
        names = {folder_key(a["handle"]): who(a.get("nickname"), a["handle"]) for a in accs}
        if names != self._names:
            self._names = names
            for r in self._all:
                r.pop("_blob", None)
        cur = self.acc.currentData()
        self.acc.blockSignals(True)
        self.acc.clear()
        add_account(self.acc, None)
        self.acc.setItemData(0, "")
        for a in accs:
            add_account(self.acc, a, who(a.get("nickname"), a["handle"]))
            self.acc.setItemData(self.acc.count() - 1, folder_key(a["handle"]))
        for f in other:  # recordings of an account that is not watched any more
            self.acc.addItem(icons.icon("folder-open", theme.current().text2, 18), tr("@{handle} (not watched now)", handle=f), folder_key(f))
        i = self.acc.findData(cur) if cur else 0
        self.acc.setCurrentIndex(max(0, i))
        self.acc.blockSignals(False)

    def _picked_account(self, i: int) -> None:
        """An account picked here becomes the focus of every page. Its drop-down is keyed by folder: a folder
        of a watched account is that account; All, or a folder no account is watched in now, is no focus."""
        key = self.acc.itemData(i) or ""
        acc = next((a for a in self.db.accounts() if folder_key(a["handle"]) == key), None) if key else None
        self.win.set_focus(acc["id"] if acc else None)

    def _follow_focus(self) -> None:
        """Show the recordings of the account in focus (MainWindow.set_focus), or all of them when there is none."""
        fid = getattr(self.win, "focus_id", None)
        acc = self.db.account(fid) if fid is not None else None
        key = folder_key(acc["handle"]) if acc else ""
        cur = self.acc.currentData() or ""
        if fid is None and cur and any(folder_key(a["handle"]) == cur for a in self.db.accounts()):
            key = ""            # the focus went back to all accounts: so does this page (a not-watched folder stays picked)
        elif fid is None:
            return
        i = self.acc.findData(key)
        if i >= 0 and i != self.acc.currentIndex():
            self.acc.setCurrentIndex(i)   # filters the list (currentIndexChanged -> _apply)

    def refresh(self, force: bool = False) -> None:
        self._accounts()
        self._follow_focus()
        if self.status_card is not None:
            try:
                self.status_card.refresh()
            except Exception:  # noqa: BLE001 - the list below does not depend on it
                pass
            self._status_line()
        try:
            ev = self.db.one("SELECT COALESCE(MAX(id),0) m FROM events WHERE kind IN ('recording_start','recording_done')")["m"]
        except Exception:  # noqa: BLE001
            ev = 0
        sig = (tuple(sorted(self.engine.recorders)), ev, str(self.engine.dp.recordings))
        due = force or not self._scanned_once or sig != self._sig or time.monotonic() - self._last_scan > RESCAN_AFTER
        if due:
            self._sig = sig
            self._start_scan()
        else:
            self.model.touch()

    def _start_scan(self) -> None:
        if self._scanning:
            self._again = True
            return
        self._scanning = True
        self._gen += 1
        gen, root, stop = self._gen, self.engine.dp.recordings, self._stop
        self.busy.say(tr("Reading the recordings folders…"), True)
        self._show_state()

        def work() -> None:
            try:
                rows = scan(root, stop)
            except Exception:  # noqa: BLE001 - a folder that cannot be read lists nothing
                rows = []
            if stop.is_set():
                return
            try:
                self._scanned.emit(gen, rows)
            except RuntimeError:
                pass  # the page went meanwhile
        threading.Thread(target=work, name="recordings-scan", daemon=True).start()

    def _on_scanned(self, gen: int, rows: list) -> None:
        if gen != self._gen:
            return
        self._scanning = False
        self._scanned_once = True
        self._last_scan = time.monotonic()
        self.busy.say("", False)
        same = [(r["path"], r["size"], r["mtime"]) for r in rows] == [(r["path"], r["size"], r["mtime"]) for r in self._all]
        self._read_kept()
        if not same:
            self._all = rows
            self._acc_sig = None
            self._accounts()
            self._apply()
        else:
            self.model.touch()
            self._show_state()
        if self._again:
            self._again = False
            self._start_scan()

    def _read_kept(self) -> None:
        """The marks, read in one go when the module can give them all (one question, not one per row)."""
        self._kept.clear()
        self._kept_all = None
        every = getattr(self.rs, "kept", None) if self.rs is not None else None
        if callable(every):
            try:
                self._kept_all = every(self.db)
            except Exception:  # noqa: BLE001 - then each row is asked for by itself
                self._kept_all = None

    def _probed(self, path: str) -> None:
        try:
            self.model.touch(path)
        except RuntimeError:
            pass

    # -- what is on show ------------------------------------------------------------------------------------
    def _apply(self) -> None:
        keep = self.selected_paths()
        rows = filtered(self._all, self.search.text(), self.acc.currentData() or "", self._names)
        self.model.set_rows(rows)
        self.select_paths(keep)
        self._fit_columns()
        self._show_state()
        self._selection_changed()

    def _show_state(self) -> None:
        total, shown = len(self._all), len(self.model.rows)
        waiting = not self._scanned_once
        self.empty_wait.setVisible(waiting)
        self.empty_none.setVisible(not waiting and total == 0)
        self.empty_filter.setVisible(not waiting and total > 0 and shown == 0)
        self.view.setVisible(shown > 0)
        if waiting:
            self.summary.setText("")
        elif shown == total:
            self.summary.setText(ntr("{n} recording · {size}", "{n} recordings · {size}", total, size=fmt_size(sum(r['size'] for r in self._all))))
        else:
            self.summary.setText(tr("Showing {shown} of {total} recordings · {size}", shown=i18n.fmt_int(shown), total=i18n.fmt_int(total),
                                    size=fmt_size(sum(r['size'] for r in self.model.rows))))

    def _clear_filters(self) -> None:
        self.acc.setCurrentIndex(0)
        self.search.clear()

    def show_account(self, handle: str) -> None:
        """Show one account's recordings (used by links from other pages)."""
        self._accounts()
        i = self.acc.findData(folder_key(handle))
        self.search.clear()
        self.acc.setCurrentIndex(max(0, i))

    def _fit_columns(self) -> None:
        """Columns sized to the room there is: the file name gives way first and goes when it is tight
        (it stays in the tooltip), so nothing is squeezed unreadable."""
        w = self.view.viewport().width()
        if w < 200:
            return
        hh = self.view.horizontalHeader()
        tight = w < 720
        self.view.setColumnHidden(C_FILE, tight)
        fixed = self._set_widths()
        for c, cw in fixed.items():
            hh.resizeSection(c, cw)
        rest = w - sum(fixed.values())
        if tight:
            hh.setStretchLastSection(False)
            hh.resizeSection(C_ACCOUNT, max(150, rest))
        else:
            hh.setStretchLastSection(True)
            hh.resizeSection(C_ACCOUNT, max(200, min(360, int(rest * 0.6))))

    def _set_widths(self) -> dict[int, int]:
        """The columns whose width is set: each has the width its English words need, and is wider by what a
        longer language adds. Worked out once for a language."""
        lang = i18n.language()
        if self._widths[0] == lang:
            return self._widths[1]
        fm = self.view.fontMetrics()

        def widest(texts) -> int:
            return max(fm.horizontalAdvance(s) for s in texts)

        def more(english: list[str], shown: list[str] | None = None) -> int:
            return max(0, widest([tr(s) for s in english] if shown is None else shown) - widest(english))

        year = time.localtime().tm_year   # a day in every month, and every day of the week
        dates = [time.mktime((year, m, 15, 20, 0, 0, 0, 0, -1)) for m in range(1, 13)] + [time.mktime((year, 9, d, 20, 0, 0, 0, 0, -1)) for d in range(21, 28)]
        fixed = {C_DATE: 168 + more(["Date"] + [i18n.fmt_date(ts, "full_datetime", i18n.SOURCE) for ts in dates],
                                    [tr("Date")] + [i18n.fmt_date(ts, "full_datetime") for ts in dates]),
                 C_LENGTH: 76 + more(["Length", "running", "unknown", "10:00:00"], [tr("Length"), tr("running"), tr("unknown"), "10:00:00"]),
                 C_SIZE: 84 + more(["Size", "1023 MB"], [tr("Size"), fmt_size(1023 * 1024 * 1024)]),
                 C_STATUS: 112 + more(["Status", "Recording now", "Kept for ever"])}
        self._widths = (lang, fixed)
        return fixed

    # -- the selection and what can be done with it ------------------------------------------------------------
    def selected(self) -> list[dict]:
        sm = self.view.selectionModel()
        if sm is None:
            return []
        return [self.model.rows[i.row()] for i in sm.selectedRows() if 0 <= i.row() < len(self.model.rows)]

    def selected_paths(self) -> set[str]:
        return {r["path"] for r in self.selected()}

    def select_paths(self, wanted: set[str]) -> None:
        if not wanted:
            return
        sm = self.view.selectionModel()
        sel = QItemSelection()
        first = None
        for i, r in enumerate(self.model.rows):
            if r["path"] in wanted:
                idx = self.model.index(i, 0)
                sel.select(idx, idx)
                first = first if first is not None else idx
        if first is not None:
            sm.select(sel, QItemSelectionModel.ClearAndSelect | QItemSelectionModel.Rows)
            sm.setCurrentIndex(first, QItemSelectionModel.NoUpdate)

    def _selection_changed(self) -> None:
        rows = self.selected()
        one = len(rows) == 1
        self.b_play.setEnabled(one and not self.is_active(rows[0]))
        self.b_show.setEnabled(one)
        self.b_del.setEnabled(bool(rows))
        self.b_keep.setEnabled(bool(rows))
        self.b_keep.blockSignals(True)
        self.b_keep.setChecked(bool(rows) and all(self.is_kept(r) for r in rows))
        self.b_keep.blockSignals(False)

    def _play(self) -> None:
        rows = self.selected()
        if len(rows) != 1:
            return
        r = rows[0]
        if self.is_active(r):
            self.win.toast(tr("This recording is still running - watch it on the Live page"))
            return
        if not Path(r["path"]).exists():
            self.win.toast(tr("That file is no longer there"), "danger")
            self.refresh(force=True)
            return
        from ..replay import open_replay_for_file
        if open_replay_for_file(self.win, r["path"]) is None:
            self.win.toast(tr("No saved chat for this recording - opening the video on its own"))
            self.win.open_path(r["path"])

    def _show_in_folder(self) -> None:
        rows = self.selected()
        if len(rows) == 1:
            self.win.reveal(rows[0]["path"])

    def _toggle_keep(self) -> None:
        rows = self.selected()
        if self.rs is None or not rows:
            return
        on = not all(self.is_kept(r) for r in rows)
        done = 0
        for r in rows:
            try:
                self.rs.set_kept(self.db, r["path"], on)
                self._kept[r["path"]] = on
                done += 1
            except Exception:  # noqa: BLE001 - the mark could not be saved: say so below
                self._kept.pop(r["path"], None)
        self.model.touch()
        self._selection_changed()
        if done != len(rows):
            self.win.toast(tr("The mark could not be saved for some recordings"), "danger")
        elif on:
            self.win.toast(ntr("{n} recording marked to keep for ever", "{n} recordings marked to keep for ever", done), "success")
        else:
            self.win.toast(ntr("Keep for ever removed from {n} recording", "Keep for ever removed from {n} recordings", done))

    def _delete(self) -> None:
        from PySide6.QtCore import QFile
        rows = self.selected()
        if not rows:
            return
        busy = [r for r in rows if self.is_active(r)]
        idle = [r for r in rows if r not in busy]
        if not idle:
            self.win.toast(tr("A recording that is still running cannot be deleted"), "danger")
            return
        self._read_kept()   # the marks as they are now, not as they were when the folders were last read
        was_kept = [r for r in idle if self.is_kept(r)]
        # a recording marked Keep for ever is asked about by name; it goes only when the user says so in as many words
        from ..recstatus import confirm_delete
        chosen = confirm_delete(self.win, [r["path"] for r in idle], self)
        self._kept.clear()
        if chosen is None:
            return
        chosen = {Path(p) for p in chosen}
        go = [r for r in idle if Path(r["path"]) in chosen]
        kept = [r for r in was_kept if r not in go]
        unmarked = [r for r in was_kept if r in go]   # the user said to delete these too: their mark was taken away
        if not go:
            self.win.toast(tr("Left alone: marked Keep for ever") if kept else tr("Nothing was deleted"))
            return
        n = len(go)
        if len(unmarked) < n:   # (when every one of them was just asked about by name, that was the question)
            msg = ntr("Move {n} recording ({size}) to the Recycle Bin? "
                      "You can restore them from there.\n\nThe chat, gifts and numbers of these lives are not deleted: "
                      "a replay then shows them without the video.",
                      "Move {n} recordings ({size}) to the Recycle Bin? "
                      "You can restore them from there.\n\nThe chat, gifts and numbers of these lives are not deleted: "
                      "a replay then shows them without the video.", n, size=fmt_size(sum(r['size'] for r in go)))
            if kept:   # i18n: {n} recordings; "Keep for ever" is the name of the mark
                msg += "\n\n" + tr("{n} marked Keep for ever will be left alone.", n=i18n.fmt_int(len(kept)))
            if busy:   # i18n: {n} recordings
                msg += "\n\n" + tr("{n} still being recorded will be left alone.", n=i18n.fmt_int(len(busy)))
            if QMessageBox.question(self, tr("Delete recordings"), msg) != QMessageBox.Yes:
                for r in unmarked:   # nothing was deleted after all, so what was kept stays kept
                    try:
                        self.rs.set_kept(self.db, r["path"], True)
                    except Exception:  # noqa: BLE001
                        pass
                self._read_kept()
                self.model.touch()
                return
        failed = [r for r in go if Path(r["path"]).exists() and not QFile.moveToTrash(r["path"])]
        gone = [r for r in go if r not in failed]
        paths_gone = [r["path"] for r in gone]
        for i in range(0, len(paths_gone), 400):  # the database must not point at files that are no longer there
            part = paths_gone[i:i + 400]
            self.db.x(f"UPDATE live_sessions SET recording_path=NULL WHERE recording_path IN ({','.join('?' * len(part))})", tuple(part))
        for r in gone:
            self.prober.forget(r)
        dead = set(paths_gone)
        self._all = [r for r in self._all if r["path"] not in dead]
        self._acc_sig = None
        self._accounts()
        self._apply()
        if failed:
            self.win.toast(ntr("{n} recording could not be moved to the Recycle Bin", "{n} recordings could not be moved to the Recycle Bin",
                               len(failed)), "danger")
        else:
            self.win.toast(ntr("Moved {n} recording to the Recycle Bin", "Moved {n} recordings to the Recycle Bin", len(gone)), "success")

    def _menu(self, pos) -> None:
        idx = self.view.indexAt(pos)
        if not idx.isValid():
            return
        if idx.row() not in {i.row() for i in self.view.selectionModel().selectedRows()}:
            self.view.selectRow(idx.row())
        rows = self.selected()
        if not rows:
            return
        t = theme.current()
        one = len(rows) == 1
        r = rows[0]
        m = QMenu(self.view)
        a = m.addAction(icons.icon("play", t.text2, 16), tr("Play with chat and gifts"), self._play)
        a.setEnabled(one and not self.is_active(r))
        a = m.addAction(icons.icon("external-link", t.text2, 16), tr("Open in your video player"), lambda: self.win.open_path(r["path"]))
        a.setEnabled(one and not self.is_active(r))
        a = m.addAction(icons.icon("folder-open", t.text2, 16), tr("Show in folder"), self._show_in_folder)
        a.setEnabled(one)
        if one and r["folder"]:
            m.addSeparator()
            m.addAction(icons.icon("filter", t.text2, 16), tr("Only recordings of {account_name}", account_name=self.account_name(r)),
                        lambda: self.show_account(r["folder"]))
            acc = self.db.account(handle=r["folder"])
            if acc is not None:
                from ..dive import goto_account
                m.addAction(icons.icon("users", t.text2, 16), tr("Open this account"), lambda: goto_account(self.win, acc["id"], "overview"))
        if self.rs is not None and one and not self.is_active(r):
            a = m.addAction(icons.icon("smartphone", t.text2, 16), tr("Send to phone…"), lambda: self._to_phone(r))
            a.setToolTip(tr("Shows a code a paired phone scans to play or save this recording"))
        m.addSeparator()
        if self.rs is not None:
            all_kept = all(self.is_kept(x) for x in rows)
            m.addAction(icons.icon("pin-off" if all_kept else "pin", t.text2, 16),
                        tr("Remove Keep for ever") if all_kept else tr("Keep for ever"), self._toggle_keep)
        m.addAction(icons.icon("trash", t.danger, 16), tr("Delete…") if one else ntr("Delete {n} recording…", "Delete {n} recordings…", len(rows)), self._delete)
        m.exec(self.view.viewport().mapToGlobal(pos))

    def _to_phone(self, r: dict) -> None:
        """The code a paired phone scans to play or save this recording (the window also says what to do when
        the phone app is off)."""
        from ..recstatus import send_to_phone
        try:
            send_to_phone(self.win, r["path"])
        except Exception as e:  # noqa: BLE001 - said on screen, never a crash from a menu
            self.win.toast(tr("That could not be opened: {error}", error=e), "danger")

    def shutdown(self) -> None:
        self._stop.set()
        self.prober.stop()
