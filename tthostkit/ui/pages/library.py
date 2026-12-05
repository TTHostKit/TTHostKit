from __future__ import annotations

import json
import time
import webbrowser
from fnmatch import fnmatch
from pathlib import Path

from PySide6.QtCore import QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QListView, QListWidget, QListWidgetItem, QMenu, QSplitter,
                               QStackedWidget, QStyle, QStyledItemDelegate, QTableWidget, QTableWidgetItem,
                               QTextBrowser, QVBoxLayout, QWidget, QHeaderView, QAbstractItemView)

from ... import plat
from ...logic import human_count
from ...paths import walk
from .. import icons, theme
from ..widgets import Split, FlowLayout, AutoList, AutoTable, top_aligned, Card, EmptyState, SearchBox, Segmented, button, flatten, label
from ...recorder import safe_name
from ... import i18n
from ...i18n import N_, ntr, tr


def listed(root: Path, pattern: str, folder: str | None = None) -> list[Path]:
    """Files under root. With `folder`, only what is in the folder of that name (one account's), so the
    other accounts' files are not read at all."""
    try:
        if folder is None:  # everything under root, as root.rglob(pattern) lists it, read folder by folder
            return [f for f, _e in walk(root) if pattern == "*" or fnmatch(f.name, pattern)]
        dirs = [d for d in root.iterdir() if d.is_dir() and d.name.lower() == folder.lower()] if folder else []
        return [f for d in dirs for f in d.glob(pattern)]
    except OSError:
        return []


def newest_first(files) -> list[tuple[Path, object]]:
    """(file, its stat), newest first. A file that has gone since it was listed (the recorder removes a
    .ts once it is joined) is left out instead of stopping the page."""
    out = []
    for f in files:
        try:
            out.append((f, f.stat()))
        except OSError:
            continue
    out.sort(key=lambda p: p[1].st_mtime, reverse=True)
    return out


def tail_lines(path, max_lines: int = 3000, max_bytes: int = 2_000_000) -> list[str]:
    """The last lines of a text file, read from its end: a long chat log is not loaded whole."""
    with open(path, "rb") as fh:
        fh.seek(0, 2)
        start = max(0, fh.tell() - max_bytes)
        fh.seek(start)
        data = fh.read()
    lines = data.decode("utf-8", errors="replace").splitlines()
    if start and lines:
        lines = lines[1:]  # the first one is most likely cut in half
    return lines[-max_lines:]


def _older(f: Path, cut: float) -> bool:
    try:
        return f.stat().st_mtime < cut
    except OSError:
        return False

TW, TH = 124, 162   # a grid tile: a square picture with two short lines under it
ROW = 40             # a row in list view


class PostDelegate(QStyledItemDelegate):
    """Draws a saved post two ways: a small square tile for the grid, or one line for the list."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cache: dict[str, QPixmap] = {}
        self.mode = "grid"

    def sizeHint(self, _o, _i):
        return QSize(TW + 8, TH + 8) if self.mode == "grid" else QSize(200, ROW)

    def _thumb(self, path: str) -> QPixmap:
        if path not in self._cache:
            pm = QPixmap(path) if path and Path(path).exists() else QPixmap()
            if not pm.isNull():
                pm = pm.scaled(TW * 2, TW * 2, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            self._cache[path] = pm
        return self._cache[path]

    @staticmethod
    def _badges(d: dict, t) -> list[tuple[str, str]]:
        out = []
        if d.get("downloaded"):
            out.append((tr("SAVED"), t.success))     # i18n: a small badge on a post's picture; keep it very short
        elif d.get("error"):
            out.append((tr("FAILED"), t.warning))    # i18n: a small badge on a post's picture; keep it very short
        if d.get("kind") == "story":
            out.append((tr("STORY"), t.accent))      # i18n: a small badge on a post's picture; keep it very short
        elif d.get("kind") == "photo":
            out.append((tr("PHOTO"), "#000000"))     # i18n: a small badge on a post's picture; keep it very short
        return out

    @staticmethod
    def _badge(p: QPainter, x: float, y: float, text: str, bg: str, right: bool = False) -> float:
        w = p.fontMetrics().horizontalAdvance(text) + 10
        br = QRectF(x - w if right else x, y, w, 16)
        c = QColor(bg)
        c.setAlpha(225)
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawRoundedRect(br, 5, 5)
        p.setPen(QColor("white"))
        p.drawText(br, Qt.AlignCenter, text)
        return w

    def _picture(self, p: QPainter, img: QRectF, d: dict, t, radius: float) -> None:
        clip = QPainterPath()
        clip.addRoundedRect(img, radius, radius)
        p.setClipPath(clip)
        pm = self._thumb(d.get("thumb_path") or "")
        if not pm.isNull():
            k = min(pm.width() / img.width(), pm.height() / img.height())  # the middle of the picture, cropped to the tile
            sw, sh = img.width() * k, img.height() * k
            p.drawPixmap(img, pm, QRectF((pm.width() - sw) / 2, (pm.height() - sh) / 2, sw, sh))
        else:
            p.fillRect(img, QColor(t.surface2))
            n = int(min(26, img.height() * 0.5))
            ic = icons.pixmap("image" if d.get("kind") == "photo" else "film", t.muted, n)
            p.drawPixmap(int(img.center().x() - n / 2), int(img.center().y() - n / 2), ic)
        p.setClipping(False)

    def paint(self, p: QPainter, opt, idx):
        t = theme.current()
        d = idx.data(Qt.UserRole) or {}
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        hover = opt.state & QStyle.State_MouseOver
        sel = opt.state & QStyle.State_Selected
        small = QFont(opt.font)
        small.setPixelSize(9)
        small.setBold(True)
        title = flatten(d.get("title") or tr("(no caption)"))
        when = i18n.strftime("%d %b %Y", d.get("created_ts") or d.get("seen_ts") or 0)
        start = Qt.AlignRight if opt.direction == Qt.RightToLeft else Qt.AlignLeft   # where a line of text begins
        length = ""
        if d.get("duration"):
            sec = int(d["duration"])
            length = f"{sec // 60}:{sec % 60:02d}"
        if self.mode == "grid":
            r = QRectF(opt.rect.adjusted(4, 4, -4, -4))
            p.setPen(QColor(t.accent if sel else (t.border_strong if hover else t.border)))
            p.setBrush(QColor(t.surface))
            p.drawRoundedRect(r, 9, 9)
            img = QRectF(r.left() + 1, r.top() + 1, r.width() - 2, TW - 2)
            self._picture(p, img, d, t, 8)
            p.setFont(small)
            x = img.left() + 5
            for text, bg in self._badges(d, t):
                x += self._badge(p, x, img.top() + 5, text, bg) + 3
            if length:
                self._badge(p, img.right() - 5, img.bottom() - 21, length, "#000000", right=True)
            f2 = QFont(opt.font)
            f2.setPixelSize(11)
            f2.setWeight(QFont.DemiBold)
            p.setFont(f2)
            p.setPen(QColor(t.text))
            trect = QRectF(r.left() + 7, img.bottom() + 4, r.width() - 14, 16)
            p.drawText(trect, start | Qt.AlignVCenter, p.fontMetrics().elidedText(title, Qt.ElideRight, int(trect.width())))
            f3 = QFont(opt.font)
            f3.setPixelSize(10)
            p.setFont(f3)
            p.setPen(QColor(t.muted))
            meta = when + (f" · {human_count(d['views'])}" if d.get("views") else "")
            mr = QRectF(trect.left(), trect.bottom() + 1, trect.width(), 14)
            p.drawText(mr, start | Qt.AlignVCenter, p.fontMetrics().elidedText(meta, Qt.ElideRight, int(mr.width())))
        else:  # one line: picture, caption, when, length, views, badges
            r = QRectF(opt.rect.adjusted(2, 1, -2, -1))
            if sel or hover:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(t.accent_soft if sel else t.hover))
                p.drawRoundedRect(r, 6, 6)
            img = QRectF(r.left() + 4, r.top() + 3, r.height() - 6, r.height() - 6)
            self._picture(p, img, d, t, 5)
            p.setFont(small)
            x = r.right() - 8
            for text, bg in reversed(self._badges(d, t)):
                x -= self._badge(p, x, r.center().y() - 8, text, bg, right=True) + 4
            f3 = QFont(opt.font)
            f3.setPixelSize(11)
            p.setFont(f3)
            p.setPen(QColor(t.muted))
            cols = [tr("{n} views", n=human_count(d["views"])) if d.get("views") else "", length, when]
            for text, wd in zip(cols, (86, 44, 84)):
                wd = max(wd, p.fontMetrics().horizontalAdvance(text) + 10)   # the widths fit English; longer words get their room
                x -= wd
                p.drawText(QRectF(x, r.top(), wd - 6, r.height()), Qt.AlignRight | Qt.AlignVCenter, text)
            f2 = QFont(opt.font)
            f2.setPixelSize(12)
            p.setFont(f2)
            p.setPen(QColor(t.text))
            trect = QRectF(img.right() + 10, r.top(), max(40.0, x - img.right() - 18), r.height())
            p.drawText(trect, Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(title, Qt.ElideRight, int(trect.width())))
        p.restore()


def fmt_size(n: int) -> str:
    # i18n: sizes of files: bytes, kilobytes, megabytes, gigabytes, terabytes
    for u in (N_("{n} B"), N_("{n} KB"), N_("{n} MB"), N_("{n} GB")):
        if n < 1024:
            return tr(u, n=f"{n:.0f}")
        n /= 1024
    return tr("{n} TB", n=f"{n:.1f}")


def save_copy(win, parent, d: dict) -> None:
    """Save a copy of a downloaded post or story wherever the user chooses."""
    import shutil

    from PySide6.QtCore import QStandardPaths
    from PySide6.QtWidgets import QFileDialog
    src = Path(d["file_path"])
    start = Path(QStandardPaths.writableLocation(QStandardPaths.DownloadLocation)) / src.name
    dest, _ = QFileDialog.getSaveFileName(parent, tr("Save a copy"), str(start), f"*{src.suffix}")
    if not dest:
        return
    try:
        shutil.copy2(src, dest)
        win.toast(tr("Saved a copy to {name}", name=Path(dest).name), "success")
    except OSError as e:
        win.toast(tr("Could not save: {error}", error=e), "danger")


class LatestPosts(QListWidget):
    """A short strip of posts drawn like the Posts tab: small tiles in a grid, or one line a post.
    It is as tall as its posts need, so the page around it does the scrolling."""

    def __init__(self, win, key: str = "accounts.latest.view"):
        super().__init__()
        from ..widgets import ui_state
        self.win, self.key = win, key
        self.delegate = PostDelegate(self)
        self.setItemDelegate(self.delegate)
        self.setResizeMode(QListView.Adjust)
        self.setMovement(QListView.Static)
        self.setUniformItemSizes(True)
        self.setMouseTracking(True)
        self.setFrameShape(QListWidget.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setStyleSheet("QListWidget { background: transparent; }")
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._menu)
        self.itemDoubleClicked.connect(lambda it: self.win.open_post(it.data(Qt.UserRole)))
        self.setProperty("exportName", "latest_posts")
        self.setToolTip(tr("Double-click to open. Right-click to save, open or copy the link."))
        self.set_mode(ui_state().get(key, "grid"), save=False)

    def mode(self) -> str:
        return self.delegate.mode

    def set_mode(self, mode: str, save: bool = True) -> None:
        from ..widgets import save_ui_state, ui_state
        mode = "list" if mode == "list" else "grid"
        self.delegate.mode = mode
        self.setViewMode(QListView.IconMode if mode == "grid" else QListView.ListMode)
        self.setResizeMode(QListView.Adjust)
        self.setMovement(QListView.Static)
        self.setSpacing(2 if mode == "grid" else 0)
        self.setWrapping(mode == "grid")
        self.doItemsLayout()
        self.fit()
        if save:
            ui_state()[self.key] = mode
            save_ui_state()

    def set_posts(self, rows: list[dict]) -> None:
        sig = [(r["id"], r.get("downloaded"), r.get("thumb_path")) for r in rows]
        if sig != getattr(self, "_sig", None):
            self._sig = sig
            self.clear()
            for r in rows:
                it = QListWidgetItem()
                it.setData(Qt.UserRole, r)
                it.setToolTip(flatten(r.get("title") or "")[:300])
                self.addItem(it)
        self.setVisible(bool(rows))
        self.fit()

    def fit(self) -> None:
        """Exactly as tall as the posts: whole rows of tiles, or one line each."""
        n = self.count()
        if self.delegate.mode == "grid":
            per = max(1, (max(self.viewport().width(), 200) - 4) // (TW + 8 + 4))
            h = -(-n // per) * (TH + 8 + 4) + 6
        else:
            h = n * ROW + 4
        if self.height() != h:
            self.setFixedHeight(max(h, 0))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fit()

    def _menu(self, pos) -> None:
        it = self.itemAt(pos)
        if it is not None:
            rows = [self.item(i).data(Qt.UserRole) for i in range(self.count())]
            post_menu(self.win, self, it.data(Qt.UserRole), self.viewport().mapToGlobal(pos), rows)


def post_menu(win, parent, d: dict, global_pos, siblings: list[dict] | None = None) -> None:
    """Right-click menu for a post or story, shared by the library grid and the account overview."""
    from PySide6.QtGui import QGuiApplication
    t = theme.current()
    m = QMenu(parent)
    saved = bool(d.get("file_path")) and Path(d["file_path"]).exists()
    if saved:
        m.addAction(icons.icon("play", t.text2), tr("Open"), lambda: win.open_path(d["file_path"]))
        m.addAction(icons.icon("download", t.text2), tr("Save a copy to…"), lambda: save_copy(win, parent, d))
        m.addAction(icons.icon("folder-open", t.text2), tr("Show in folder"), lambda: win.reveal(d["file_path"]))
    else:
        m.addAction(icons.icon("download", t.text2), tr("Download now"),
                    lambda: (win.engine.download_post(d["account_id"], d["id"]),
                             win.toast(tr("Saving this story to your library…") if d.get("kind") == "story" else
                                       tr("Saving this post to your library…"))))
    todo = [r for r in (siblings or []) if not (r.get("file_path") and Path(r["file_path"]).exists())]
    if len(todo) > 1:
        def all_():
            for r in todo:
                win.engine.download_post(r["account_id"], r["id"])
            win.toast(tr("Saving {count} items to your library…", count=len(todo)))
        m.addAction(icons.icon("download", t.text2), tr("Download all not yet saved ({count})", count=len(todo)), all_)
    m.addSeparator()
    if d.get("url"):
        m.addAction(icons.icon("compass", t.text2), tr("Open in browser tab"), lambda: win.open_url(d["url"]))
        m.addAction(icons.icon("copy", t.text2), tr("Copy link"),
                    lambda: (QGuiApplication.clipboard().setText(d["url"]), win.toast(tr("Link copied"))))
    m.exec(global_pos)


class LibraryPanel(QWidget):
    """One account's library: posts and stories, recordings and chat logs. Lives inside the Accounts page."""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.engine = win.engine
        self.db = win.db
        self.settings = win.settings
        self.account_id: int | None = None
        self.key = "posts"
        self.body = QVBoxLayout(self)
        self.body.setContentsMargins(0, 0, 0, 0)
        self.body.setSpacing(12)
        self.search = SearchBox(tr("Search this library"))
        # 240 fits the English words; a language with longer ones gets the room they need
        self.search.setFixedWidth(max(240, self.search.fontMetrics().horizontalAdvance(tr("Search this library")) + 48))
        self.folder_btn = button(tr("Open folder"), "folder-open", "", tr("Open this account's files in {files_app}", files_app=tr(plat.FILES_APP)))
        bar = FlowLayout(spacing=10)
        self.summary = label("", "small")
        self.summary.setMinimumHeight(34)
        bar.addWidget(self.summary)
        bar.addWidget(self.search)
        self.show_all = QComboBox()
        self.show_all.addItem(tr("Saved only"), True)
        self.show_all.addItem(tr("All tracked posts"), False)
        self.show_all.addItem(tr("Stories"), "stories")
        self.show_all.currentIndexChanged.connect(lambda _i: self.refresh())
        bar.addWidget(self.show_all)
        from ..widgets import ui_state
        self.view_mode = Segmented([("grid", tr("Grid")), ("list", tr("List"))], ui_state().get("posts.view", "grid"))
        self.view_mode.setToolTip(tr("Small tiles, or one line a post"))
        self.view_mode.changed.connect(self._set_view)
        bar.addWidget(self.view_mode)
        bar.addWidget(self.folder_btn)
        self.body.addLayout(bar)
        self.search.textChanged.connect(lambda _t: self.refresh())
        self.folder_btn.clicked.connect(self._open_folder)

        self.stack = QStackedWidget()
        # posts grid
        pc = Card(pad=8)
        self.grid = QListWidget()
        self.grid.setViewMode(QListView.IconMode)
        self.grid.setResizeMode(QListView.Adjust)
        self.grid.setMovement(QListView.Static)
        self.grid.setUniformItemSizes(True)
        self.grid.setSpacing(4)
        self.grid.setMouseTracking(True)
        self.post_delegate = PostDelegate(self.grid)
        self.grid.setItemDelegate(self.post_delegate)
        self.grid.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.grid.itemDoubleClicked.connect(lambda it: self.win.open_post(it.data(Qt.UserRole)))
        self.grid.setContextMenuPolicy(Qt.CustomContextMenu)
        self.grid.customContextMenuRequested.connect(self._post_menu)
        self.grid.setProperty("exportName", "posts")
        self.grid.export_rows = self._export_posts
        pc.add(self.grid, 1)
        self._set_view(self.view_mode.value(), save=False)
        self.posts_empty = EmptyState("film", tr("No saved posts yet"),
                                      tr("New posts from watched accounts are downloaded here automatically. "
                                      "Switch to 'All tracked posts' to see the baseline."))
        pc.add(self.posts_empty)
        self.stack.addWidget(pc)
        # recordings
        rc = Card(pad=8)
        self.rec = AutoTable(0, 4)
        self.rec.setHorizontalHeaderLabels([tr("Recording"), tr("Account"), tr("Size"), tr("Date")])
        self.rec.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.rec.horizontalHeader().setToolTip(tr("Click a heading to sort. Drag the edge of a heading to size the column."))
        self.rec.verticalHeader().hide()
        self.rec.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.rec.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.rec.setShowGrid(False)
        # 28 fits Latin letters; taller scripts (Gujarati, Devanagari, Thai) get the height their font asks for
        self.rec.verticalHeader().setDefaultSectionSize(max(28, self.rec.fontMetrics().height() + 8))
        self.rec.cellDoubleClicked.connect(lambda r, _c: self._replay_rec(self.rec.item(r, 0).data(Qt.UserRole)))
        self.rec.setContextMenuPolicy(Qt.CustomContextMenu)
        self.rec.customContextMenuRequested.connect(self._rec_menu)
        from ..tablelook import row_look
        row_look(self.rec, primary_tip=tr("Replay with the chat and gifts (Enter, or double-click the row)"))
        self.rec.setToolTip(tr("The arrow at the end of a row replays it with the chat and gifts; the three dots open more."))
        rc.add(self.rec)
        self.rec_empty = EmptyState("video", tr("No recordings"), tr("Turn on auto-record in Settings → Live, or press "
                                    "Record in the live viewer."))
        rc.add(self.rec_empty)
        self.stack.addWidget(top_aligned(rc))
        # chat logs
        split = Split("library.logs", need=640)
        cl = Card(pad=8)
        tools = QHBoxLayout()
        tools.setSpacing(4)
        self.log_sel = label(tr("Saved chats"), "h3")
        tools.addWidget(self.log_sel, 1)
        self.b_log_open = button("", "external-link", "ghost", tr("Open the selected log file"))
        self.b_log_open.clicked.connect(lambda: self._log_files() and self.win.open_path(self._log_files()[0]))
        self.b_log_reveal = button("", "folder-open", "ghost", tr("Show in folder"))
        self.b_log_reveal.clicked.connect(lambda: self._log_files() and self.win.reveal(self._log_files()[0]))
        self.b_log_del = button("", "trash", "danger", tr("Delete the selected chat logs (Del)"))
        self.b_log_del.clicked.connect(lambda: self._delete_logs(self._log_files(), self._what_selected()))
        self.b_log_more = button("", "sliders", "ghost", tr("More: delete old or all chat logs"))
        self.b_log_more.clicked.connect(self._log_more_menu)
        for b in (self.b_log_open, self.b_log_reveal, self.b_log_del, self.b_log_more):
            tools.addWidget(b)
        cl.add(tools)
        self.logs = AutoList()
        self.logs.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.logs.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)   # a line too long for the panel shortens in its middle
        self.logs.setTextElideMode(Qt.ElideMiddle)                      # (the account and the size stay in sight)
        self.logs.currentItemChanged.connect(self._show_log)
        self.logs.itemSelectionChanged.connect(self._log_selection_changed)
        self.logs.setContextMenuPolicy(Qt.CustomContextMenu)
        self.logs.customContextMenuRequested.connect(lambda p: self._log_more_menu(self.logs.viewport().mapToGlobal(p)))
        from PySide6.QtGui import QKeySequence, QShortcut
        QShortcut(QKeySequence.Delete, self.logs, activated=lambda: self._delete_logs(self._log_files(), self._what_selected()))
        cl.add(self.logs)
        self.logs_empty = EmptyState("message", tr("No chat logs"), tr("Chat is saved while connected to a live room."), compact=True)
        cl.add(self.logs_empty)
        split.addWidget(top_aligned(cl))
        cv = Card(pad=12)
        self.chat_view = QTextBrowser()
        self.chat_view.setOpenExternalLinks(False)
        cv.add(self.chat_view, 1)
        self.chat_card = cv
        split.addWidget(cv)
        split.setSizes([410, 610])   # the list is wide enough for a whole line: account, day, time and size
        self.stack.addWidget(split)
        self.body.addWidget(self.stack, 1)

    def show_section(self, key: str, account_id: int | None):
        """key is posts, recordings or chat."""
        self.key = key
        self.account_id = account_id
        self.stack.setCurrentIndex({"posts": 0, "recordings": 1, "chat": 2}[key])
        self.show_all.setVisible(key == "posts")
        self.view_mode.setVisible(key == "posts")
        self.refresh()

    def _handle(self) -> str:
        a = self.db.account(self.account_id) if self.account_id else None
        return a["handle"] if a else ""

    def _open_folder(self):
        dp = self.engine.dp
        root = {"posts": dp.downloads, "recordings": dp.recordings, "chat": dp.chatlogs}[self.key]
        mine = root / safe_name(self._handle())
        self.win.open_path(mine if self._handle() and mine.exists() else root)

    def _set_view(self, mode: str, save: bool = True) -> None:
        """Small tiles in a grid, or one line a post. The choice is remembered."""
        from ..widgets import save_ui_state, ui_state
        mode = "list" if mode == "list" else "grid"
        self.post_delegate.mode = mode
        self.grid.setViewMode(QListView.IconMode if mode == "grid" else QListView.ListMode)
        self.grid.setResizeMode(QListView.Adjust)
        self.grid.setMovement(QListView.Static)
        self.grid.setSpacing(2 if mode == "grid" else 0)
        self.grid.setWrapping(mode == "grid")
        self.grid.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.view_mode.setVisible(self.key == "posts" if hasattr(self, "key") else True)
        self.grid.doItemsLayout()
        if save:
            ui_state()["posts.view"] = mode
            save_ui_state()

    def _export_posts(self) -> tuple[list[str], list[list]]:
        def when(ts) -> str:
            return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts)) if ts else ""

        rows = [self.grid.item(i).data(Qt.UserRole) for i in range(self.grid.count())]
        return ([tr("Account"), tr("Published"), tr("First seen"), tr("Kind"), tr("Caption"), tr("Views"), tr("Likes"), tr("Seconds"), tr("Saved"), tr("Link")],
                [[p.get("handle") or "", when(p.get("created_ts")), when(p.get("seen_ts")), p.get("kind") or "",
                  p.get("title") or "", p.get("views") if p.get("views") is not None else "",
                  p.get("likes") if p.get("likes") is not None else "", round(p["duration"]) if p.get("duration") else "",
                  tr("yes") if p.get("downloaded") else tr("no"), p.get("url") or ""] for p in rows if isinstance(p, dict)])

    def _post_menu(self, pos):
        it = self.grid.itemAt(pos)
        if not it:
            return
        rows = [self.grid.item(i).data(Qt.UserRole) for i in range(self.grid.count())]
        post_menu(self.win, self.grid, it.data(Qt.UserRole), self.grid.viewport().mapToGlobal(pos), rows)

    def _replay_rec(self, path: str) -> None:
        """Replay a recording together with its chat and gifts; plain playback when no saved live matches."""
        from ..replay import open_replay_for_file
        if open_replay_for_file(self.win, path) is None:
            self.win.toast(tr("No saved chat for this recording - opening the video on its own"))
            self.win.open_path(path)

    def _rec_menu(self, pos) -> None:
        it = self.rec.item(self.rec.rowAt(pos.y()), 0) if self.rec.rowAt(pos.y()) >= 0 else None
        if it is None:
            return
        path = it.data(Qt.UserRole)
        t = theme.current()
        m = QMenu(self.rec)
        m.addAction(icons.icon("play", t.text2, 16), tr("Replay with chat and gifts"), lambda: self._replay_rec(path))
        m.addAction(icons.icon("external-link", t.text2, 16), tr("Open in your video player"), lambda: self.win.open_path(path))
        m.addAction(icons.icon("folder-open", t.text2, 16), tr("Show in folder"), lambda: self.win.reveal(path))
        m.addSeparator()
        try:  # Keep for ever and Send to phone, the same two as on the Recordings page
            from ..recstatus import add_recording_actions
            add_recording_actions(m, self.win, path, self.refresh)
        except Exception:  # noqa: BLE001 - the menu still opens without them
            pass
        handle = Path(path).parent.name
        m.addSeparator()
        m.addAction(icons.icon("user", t.text2, 16), tr("View @{handle}'s profile", handle=handle), lambda: self.win.browse(handle))
        m.exec(self.rec.viewport().mapToGlobal(pos))

    def refresh(self):
        aid = self.account_id
        if not aid:
            return
        handles = {aid: safe_name(self._handle())}
        q = self.search.text().strip().lower()
        key = self.key
        if key == "posts":
            mode = self.show_all.currentData()
            rows = [dict(r) for r in self.db.posts(aid, downloaded_only=mode is True, limit=1000)]
            if mode == "stories":
                rows = [r for r in rows if r.get("kind") == "story"]
            if q:
                rows = [r for r in rows if q in (r.get("title") or "").lower() or q in r["handle"]]
            sig = [(r["id"], r["downloaded"], r.get("thumb_path")) for r in rows]
            if sig != getattr(self, "_psig", None):
                self._psig = sig
                self.grid.clear()
                for r in rows:
                    it = QListWidgetItem()
                    it.setData(Qt.UserRole, r)
                    it.setToolTip(flatten(r.get("title") or "")[:300])
                    self.grid.addItem(it)
            saved = sum(1 for r in rows if r["downloaded"])
            self.summary.setText(" · ".join((ntr("{n} item", "{n} items", len(rows), n=len(rows)),
                                             tr("{n} saved to disk", n=saved))))
            self.posts_empty.setVisible(not rows)
            self.grid.setVisible(bool(rows))
        elif key == "recordings":
            root = self.engine.dp.recordings
            found = listed(root, "*", handles.get(aid, "") if aid else None) if root.exists() else []
            files = newest_first(f for f in found if f.suffix.lower() in (".mp4", ".mkv", ".ts", ".flv"))
            if q:
                files = [(f, st) for f, st in files if q in f.name.lower()]
            from ..widgets import SortItem
            self.rec.setSortingEnabled(False)   # filled first, then sorted: a sorted table moves rows while it is filled
            self.rec.setRowCount(len(files))
            for i, (f, st) in enumerate(files):
                it = SortItem(icons.icon("video", theme.current().text2), f.name)
                it.setData(Qt.UserRole, str(f))
                self.rec.setItem(i, 0, it)
                live = any(r.ts_path == f for r in self.engine.recorders.values())
                # i18n: an account whose live is being recorded right now
                self.rec.setItem(i, 1, SortItem(tr("@{handle} (recording)", handle=f.parent.name) if live
                                                else "@" + f.parent.name))
                self.rec.setItem(i, 2, SortItem(fmt_size(st.st_size), key=st.st_size))          # by bytes, not by "412 MB"
                self.rec.setItem(i, 3, SortItem(i18n.strftime("%d %b %Y %H:%M", st.st_mtime), key=st.st_mtime))
            self.rec.setSortingEnabled(True)   # a click on a heading sorts; each row keeps its file in its first cell
            self.summary.setText(" · ".join((ntr("{n} recording", "{n} recordings", len(files), n=len(files)),
                                             fmt_size(sum(st.st_size for _f, st in files)))))
            self.rec_empty.setVisible(not files)
            self.rec.setVisible(bool(files))
        else:
            root = self.engine.dp.chatlogs
            files = newest_first(listed(root, "*.jsonl", handles.get(aid, "") if aid else None)) if root.exists() else []
            cur = self.logs.currentItem().data(Qt.UserRole) if self.logs.currentItem() else None
            self.logs.blockSignals(True)
            self.logs.clear()
            for f, st in files:
                it = QListWidgetItem(icons.icon("message", theme.current().text2),
                                     f"@{f.parent.name}  ·  {f.stem.replace('_', ' ')}  ·  {fmt_size(st.st_size)}")
                it.setData(Qt.UserRole, str(f))
                it.setToolTip(it.text())   # a line shortened by a narrow panel can be read in full by pointing at it
                self.logs.addItem(it)
                if str(f) == cur:
                    self.logs.setCurrentItem(it)
            self.logs.blockSignals(False)
            self.summary.setText(ntr("{n} chat log", "{n} chat logs", len(files), n=len(files)))
            self.logs_empty.setVisible(not files)
            self.chat_card.setVisible(bool(files))
            self.logs.setVisible(bool(files))
            if not files:
                self.chat_view.clear()
            self._log_selection_changed()
            if files and not self.logs.currentItem():
                self.logs.setCurrentRow(0)

    # -- chat log management -------------------------------------------------------------
    def _all_log_files(self) -> list[Path]:
        return [Path(self.logs.item(i).data(Qt.UserRole)) for i in range(self.logs.count())]

    def _log_files(self) -> list[Path]:
        return [Path(it.data(Qt.UserRole)) for it in self.logs.selectedItems()]

    def _log_selection_changed(self):
        n = len(self.logs.selectedItems())
        self.log_sel.setText(tr("{n} selected", n=n) if n > 1 else tr("Saved chats"))
        for b in (self.b_log_open, self.b_log_reveal, self.b_log_del):
            b.setEnabled(n > 0)
        self.b_log_open.setEnabled(n == 1)
        self.b_log_reveal.setEnabled(n == 1)

    @staticmethod
    def _what_selected() -> str:
        # i18n: which chat logs are about to be deleted, in brackets in the question: "(1.2 MB, selected)"
        return tr("selected")

    def _active_logs(self) -> set[str]:
        return {str(s.chatlog) for s in self.engine.sessions.values() if getattr(s, "chatlog", None)}

    def _log_more_menu(self, pos=None):
        t = theme.current()
        m = QMenu(self)
        sel = self._log_files()
        if sel:
            m.addAction(icons.icon("trash", t.danger), tr("Delete selected ({count})", count=len(sel)),
                        lambda: self._delete_logs(sel, self._what_selected()))
            m.addSeparator()
        allf = self._all_log_files()
        for days in (7, 30, 90):
            old = [f for f in allf if _older(f, time.time() - days * 86400)]
            a = m.addAction(icons.icon("clock", t.text2), tr("Delete older than {days} days ({count})", days=days, count=len(old)),
                            lambda o=old, d=days: self._delete_logs(o, tr("older than {d} days", d=d)))
            a.setEnabled(bool(old))
        m.addSeparator()
        a = m.addAction(icons.icon("trash", t.danger), tr("Delete all chat logs for this account ({count})", count=len(allf)),
                        lambda: self._delete_logs(allf, tr("all")))   # i18n: which chat logs, in brackets: "(1.2 MB, all)"
        a.setEnabled(bool(allf))
        if pos is None:
            pos = self.b_log_more.mapToGlobal(self.b_log_more.rect().bottomLeft())
        m.exec(pos)

    def _delete_logs(self, files: list[Path], what: str):
        from PySide6.QtCore import QFile
        from PySide6.QtWidgets import QMessageBox
        busy = self._active_logs()
        skip = [f for f in files if str(f) in busy]
        files = [f for f in files if str(f) not in busy]
        if not files:
            if skip:
                self.win.toast(tr("That chat log is still being written by a live connection"), "danger")
            return
        files, spared = self._ask_about_kept(files)
        if files is None:
            return
        if not files:
            self.win.toast(tr("Left alone: the chat of a live whose recording is marked Keep for ever"))
            return
        size = sum(f.stat().st_size for f in files if f.exists())
        # i18n: {what} says which ones: "selected", "all" or "older than 30 days"
        msg = ntr("Move {n} chat log ({size}, {what}) to the Recycle Bin? You can restore them from there.",
                  "Move {n} chat logs ({size}, {what}) to the Recycle Bin? You can restore them from there.",
                  len(files), n=len(files), size=fmt_size(size), what=what)
        if skip:
            msg += "\n\n" + tr("{count} log still being written by a live connection will be kept.", count=len(skip))
        if spared:
            msg += "\n\n" + ntr("{n} chat log of a recording marked Keep for ever will be left alone.",
                                "{n} chat logs of a recording marked Keep for ever will be left alone.", spared, n=spared)
        if QMessageBox.question(self, tr("Delete chat logs"), msg) != QMessageBox.Yes:
            return
        failed = [f for f in files if f.exists() and not QFile.moveToTrash(str(f))]
        gone = {str(f) for f in files} - {str(f) for f in failed}
        if gone:
            ph = ",".join("?" * len(gone))
            self.db.x(f"UPDATE live_sessions SET chatlog_path=NULL WHERE chatlog_path IN ({ph})", tuple(gone))
        self.chat_view.clear()
        self.refresh()
        if failed:
            self.win.toast(tr("{count} log(s) could not be moved to the Recycle Bin", count=len(failed)), "danger")
        else:
            self.win.toast(ntr("Moved {n} chat log to the Recycle Bin", "Moved {n} chat logs to the Recycle Bin",
                               len(gone), n=len(gone)), "success")

    def _ask_about_kept(self, files: list[Path]) -> tuple[list[Path] | None, int]:
        """The chat log of a live whose recording is marked Keep for ever is never deleted without a
        question of its own. Returns (the files to go on with, how many were left alone); the files are
        None when the user cancelled, or when it could not be worked out what is kept (then nothing goes)."""
        from ... import recstatus
        try:
            guard = recstatus.protected(self.engine.dp, self.db)
        except Exception:  # noqa: BLE001 - not knowing what is kept is a reason to delete nothing
            self.win.toast(tr("The list of recordings kept for ever could not be read, so no chat log was deleted"), "danger")
            return None, 0
        marked = [f for f in files if guard.covers(f)]
        if not marked:
            return files, 0
        others = [f for f in files if f not in marked]
        hit = self._kept_question(marked, others)
        if hit == "every":
            return files, 0
        if hit == "spare":
            return others, len(marked)
        return None, 0

    def _kept_question(self, marked: list[Path], others: list[Path]) -> str | None:
        """Ask about the chat logs of recordings kept for ever, by name: "every" (delete these too), "spare"
        (leave them alone) or None (cancel)."""
        from PySide6.QtWidgets import QMessageBox
        n = len(marked)
        names = "\n".join("•  " + f.name for f in marked[:6]) + ("\n•  " + tr("and {n} more", n=n - 6) if n > 6 else "")
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle(tr("Chat of a recording kept for ever"))
        box.setText((tr("This chat log belongs to a live whose recording is marked Keep for ever:") if n == 1
                     else tr("{n} of these chat logs belong to lives whose recordings are marked Keep for ever:", n=n))
                    + "\n\n" + names + "\n\n"
                    + tr("Without its chat log, a replay of that recording shows no chat and no gifts. "
                         "The recording itself and its Keep for ever mark are not touched."))
        spare = box.addButton(tr("Leave it alone") if n == 1 and not others else tr("Delete only the others") if others
                              else tr("Leave them alone"), QMessageBox.AcceptRole)
        every = box.addButton(tr("Delete it anyway") if n == 1 else tr("Delete these too"), QMessageBox.DestructiveRole)
        cancel = box.addButton(QMessageBox.Cancel)
        box.setDefaultButton(spare)
        box.setEscapeButton(cancel)
        box.exec()
        hit = box.clickedButton()
        return "every" if hit is every else "spare" if hit is spare else None

    def _show_log(self, cur, _prev):
        if cur is None:
            return
        t = theme.current()
        q = self.search.text().strip().lower()
        out = []
        try:
            lines = tail_lines(cur.data(Qt.UserRole))
        except OSError as e:
            self.chat_view.setPlainText(str(e))
            return
        import html
        # Right to left: every line starts at the right with its time, and a name or a comment in another
        # script keeps its own order inside it (before, "Ivo sent Perfume ×1" came out in pieces).
        own, d = i18n.own, (" dir='rtl'" if i18n.is_rtl() else "")
        for ln in lines:
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            kind = r.get("t")
            ts = time.strftime("%H:%M:%S", time.localtime(r.get("ts") or 0)) if r.get("ts") else ""
            u = r.get("user") or {}
            who = html.escape(u.get("nickname") or u.get("handle") or "")
            if kind == "comment":
                txt = r.get("text", "") or (tr("[sticker]") if r.get("emotes") else "")
                if q and q not in txt.lower() and q not in who.lower():
                    continue
                out.append(f"<div{d} style='margin:3px 0'><span style='color:{t.muted}'>{ts}</span> "
                           f"<b style='color:{t.accent2}'>{own(who)}</b> {own(html.escape(txt))}</div>")
            elif kind == "gift":
                # i18n: a line of a saved chat: who sent which gift, how many times
                sent = tr("{who} sent {gift} ×{count}", who=f"<b style='color:{t.warning}'>{who}</b>",
                          gift=html.escape(r.get('gift', '')), count=r.get('count', 1))
                worth = tr("({n} diamonds)", n=r.get('diamonds', 0))
                out.append(f"<div{d} style='margin:3px 0'><span style='color:{t.muted}'>{ts}</span> "
                           f"{sent} <span style='color:{t.muted}'>{worth}</span></div>")
            elif kind == "connect":
                # i18n: a line of a saved chat: the app joined a live room; {title} is the live's own title
                joined = tr("— connected to room {room} · {title} —", room=r.get('room_id'), title=html.escape(r.get('title') or ''))
                out.append(f"<div{d} style='margin:8px 0;color:{t.muted}'>{joined}</div>")
            elif kind == "guests":
                names = ", ".join(html.escape(g.get("nickname") or g.get("handle") or tr("Guest #{id}", id=str(g.get("id", ""))[-6:]))
                                  for g in r.get("guests", []) if not g.get("left"))
                guests = tr("Guests: {names}", names=names)
                out.append(f"<div{d} style='margin:3px 0;color:{t.info}'>{guests}</div>")
        empty = tr("Empty log")
        self.chat_view.setHtml("".join(out) or f"<p style='color:{t.muted}'>{empty}</p>")
        self.chat_view.verticalScrollBar().setValue(self.chat_view.verticalScrollBar().maximum())
