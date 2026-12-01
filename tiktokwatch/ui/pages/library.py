from __future__ import annotations

import json
import time
import webbrowser
from pathlib import Path

from PySide6.QtCore import QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QListView, QListWidget, QListWidgetItem, QMenu, QSplitter,
                               QStackedWidget, QStyle, QStyledItemDelegate, QTableWidget, QTableWidgetItem,
                               QTextBrowser, QVBoxLayout, QWidget, QHeaderView, QAbstractItemView)

from ...logic import human_count
from .. import icons, theme
from ..widgets import FlowLayout, AutoList, AutoTable, top_aligned, Card, EmptyState, SearchBox, Segmented, button, flatten, label
from ...recorder import safe_name

TW, TH = 168, 300


class PostDelegate(QStyledItemDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._cache: dict[str, QPixmap] = {}

    def sizeHint(self, _o, _i):
        return QSize(TW + 12, TH + 12)

    def _thumb(self, path: str) -> QPixmap:
        if path not in self._cache:
            pm = QPixmap(path) if path and Path(path).exists() else QPixmap()
            if not pm.isNull():
                pm = pm.scaled(TW * 2, (TH - 70) * 2, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            self._cache[path] = pm
        return self._cache[path]

    def paint(self, p: QPainter, opt, idx):
        t = theme.current()
        d = idx.data(Qt.UserRole) or {}
        r = QRectF(opt.rect.adjusted(6, 6, -6, -6))
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        hover = opt.state & QStyle.State_MouseOver
        sel = opt.state & QStyle.State_Selected
        p.setPen(QColor(t.accent if sel else (t.border_strong if hover else t.border)))
        p.setBrush(QColor(t.surface))
        p.drawRoundedRect(r, 12, 12)
        img = QRectF(r.left() + 1, r.top() + 1, r.width() - 2, TH - 70)
        clip = QPainterPath()
        clip.addRoundedRect(img, 11, 11)
        p.setClipPath(clip)
        pm = self._thumb(d.get("thumb_path") or "")
        if not pm.isNull():
            src = QRectF((pm.width() - img.width() * 2) / 2, (pm.height() - img.height() * 2) / 2, img.width() * 2, img.height() * 2)
            p.drawPixmap(img, pm, src)
        else:
            p.fillRect(img, QColor(t.surface2))
            ic = icons.pixmap("image" if d.get("kind") == "photo" else "film", t.muted, 30)
            p.drawPixmap(int(img.center().x() - 15), int(img.center().y() - 15), ic)
        p.setClipping(False)
        # badges
        f = QFont(opt.font)
        f.setPixelSize(10)
        f.setBold(True)
        p.setFont(f)

        def badge(x, y, text, bg, fg="white"):
            fm = p.fontMetrics()
            w = fm.horizontalAdvance(text) + 12
            br = QRectF(x, y, w, 18)
            c = QColor(bg)
            c.setAlpha(225)
            p.setPen(Qt.NoPen)
            p.setBrush(c)
            p.drawRoundedRect(br, 6, 6)
            p.setPen(QColor(fg))
            p.drawText(br, Qt.AlignCenter, text)
            return w
        x = img.left() + 8
        if d.get("downloaded"):
            x += badge(x, img.top() + 8, "SAVED", t.success) + 4
        elif d.get("error"):
            x += badge(x, img.top() + 8, "FAILED", t.warning) + 4
        if d.get("kind") == "story":
            badge(x, img.top() + 8, "STORY", t.accent)
        elif d.get("kind") == "photo":
            badge(x, img.top() + 8, "PHOTO", "#000000")
        if d.get("duration"):
            s = int(d["duration"])
            badge(img.right() - 44, img.bottom() - 26, f"{s // 60}:{s % 60:02d}", "#000000")
        # text
        f2 = QFont(opt.font)
        f2.setPixelSize(12)
        f2.setBold(True)
        p.setFont(f2)
        p.setPen(QColor(t.text))
        tr = QRectF(r.left() + 10, img.bottom() + 8, r.width() - 20, 34)
        title = flatten(d.get("title") or "(no caption)")
        p.drawText(tr, Qt.TextWordWrap | Qt.AlignLeft | Qt.AlignTop,
                   p.fontMetrics().elidedText(title, Qt.ElideRight, int(tr.width() * 2 - 10)))
        f3 = QFont(opt.font)
        f3.setPixelSize(11)
        p.setFont(f3)
        p.setPen(QColor(t.muted))
        when = time.strftime("%d %b %Y", time.localtime(d.get("created_ts") or d.get("seen_ts") or 0))
        meta = f"@{d.get('handle', '')} · {when}"
        if d.get("views"):
            meta += f" · {human_count(d['views'])}"
        p.drawText(QRectF(r.left() + 10, r.bottom() - 22, r.width() - 20, 16), Qt.AlignLeft | Qt.AlignVCenter,
                   p.fontMetrics().elidedText(meta, Qt.ElideRight, int(r.width() - 20)))
        p.restore()


def fmt_size(n: int) -> str:
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {u}"
        n /= 1024
    return f"{n:.1f} TB"


def save_copy(win, parent, d: dict) -> None:
    """Save a copy of a downloaded post or story wherever the user chooses."""
    import shutil

    from PySide6.QtCore import QStandardPaths
    from PySide6.QtWidgets import QFileDialog
    src = Path(d["file_path"])
    start = Path(QStandardPaths.writableLocation(QStandardPaths.DownloadLocation)) / src.name
    dest, _ = QFileDialog.getSaveFileName(parent, "Save a copy", str(start), f"*{src.suffix}")
    if not dest:
        return
    try:
        shutil.copy2(src, dest)
        win.toast(f"Saved a copy to {Path(dest).name}", "success")
    except OSError as e:
        win.toast(f"Could not save: {e}", "danger")


def post_menu(win, parent, d: dict, global_pos, siblings: list[dict] | None = None) -> None:
    """Right-click menu for a post or story, shared by the library grid and the account overview."""
    from PySide6.QtGui import QGuiApplication
    t = theme.current()
    m = QMenu(parent)
    kind = "story" if d.get("kind") == "story" else "post"
    saved = bool(d.get("file_path")) and Path(d["file_path"]).exists()
    if saved:
        m.addAction(icons.icon("play", t.text2), "Open", lambda: win.open_path(d["file_path"]))
        m.addAction(icons.icon("download", t.text2), "Save a copy to…", lambda: save_copy(win, parent, d))
        m.addAction(icons.icon("folder-open", t.text2), "Show in folder", lambda: win.reveal(d["file_path"]))
    else:
        m.addAction(icons.icon("download", t.text2), "Download now",
                    lambda: (win.engine.download_post(d["account_id"], d["id"]),
                             win.toast(f"Saving this {kind} to your library…")))
    todo = [r for r in (siblings or []) if not (r.get("file_path") and Path(r["file_path"]).exists())]
    if len(todo) > 1:
        def all_():
            for r in todo:
                win.engine.download_post(r["account_id"], r["id"])
            win.toast(f"Saving {len(todo)} items to your library…")
        m.addAction(icons.icon("download", t.text2), f"Download all not yet saved ({len(todo)})", all_)
    m.addSeparator()
    if d.get("url"):
        m.addAction(icons.icon("compass", t.text2), "Open in browser tab", lambda: win.open_url(d["url"]))
        m.addAction(icons.icon("copy", t.text2), "Copy link",
                    lambda: (QGuiApplication.clipboard().setText(d["url"]), win.toast("Link copied")))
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
        self.search = SearchBox("Search this library")
        self.search.setFixedWidth(240)
        self.folder_btn = button("Open folder", "folder-open", "", "Open this account's files in File Explorer")
        bar = FlowLayout(spacing=10)
        self.summary = label("", "small")
        self.summary.setMinimumHeight(34)
        bar.addWidget(self.summary)
        bar.addWidget(self.search)
        self.show_all = QComboBox()
        self.show_all.addItem("Saved only", True)
        self.show_all.addItem("All tracked posts", False)
        self.show_all.addItem("Stories", "stories")
        self.show_all.currentIndexChanged.connect(lambda _i: self.refresh())
        bar.addWidget(self.show_all)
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
        self.grid.setItemDelegate(PostDelegate(self.grid))
        self.grid.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.grid.itemDoubleClicked.connect(lambda it: self.win.open_post(it.data(Qt.UserRole)))
        self.grid.setContextMenuPolicy(Qt.CustomContextMenu)
        self.grid.customContextMenuRequested.connect(self._post_menu)
        self.grid.setProperty("exportName", "posts")
        self.grid.export_rows = self._export_posts
        pc.add(self.grid, 1)
        self.posts_empty = EmptyState("film", "No saved posts yet",
                                      "New posts from watched accounts are downloaded here automatically. "
                                      "Switch to 'All tracked posts' to see the baseline.")
        pc.add(self.posts_empty)
        self.stack.addWidget(pc)
        # recordings
        rc = Card(pad=8)
        self.rec = AutoTable(0, 4)
        self.rec.setHorizontalHeaderLabels(["Recording", "Account", "Size", "Date"])
        self.rec.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.rec.verticalHeader().hide()
        self.rec.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.rec.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.rec.setShowGrid(False)
        self.rec.verticalHeader().setDefaultSectionSize(28)
        self.rec.cellDoubleClicked.connect(lambda r, _c: self._replay_rec(self.rec.item(r, 0).data(Qt.UserRole)))
        self.rec.setContextMenuPolicy(Qt.CustomContextMenu)
        self.rec.customContextMenuRequested.connect(self._rec_menu)
        self.rec.setToolTip("Double-click to replay with the chat and gifts. Right-click for more.")
        rc.add(self.rec)
        self.rec_empty = EmptyState("video", "No recordings", "Turn on auto-record in Settings → Live, or press "
                                    "Record in the live viewer.")
        rc.add(self.rec_empty)
        self.stack.addWidget(top_aligned(rc))
        # chat logs
        split = QSplitter(Qt.Horizontal)
        split.setHandleWidth(14)
        cl = Card(pad=8)
        tools = QHBoxLayout()
        tools.setSpacing(4)
        self.log_sel = label("Saved chats", "h3")
        tools.addWidget(self.log_sel, 1)
        self.b_log_open = button("", "external-link", "ghost", "Open the selected log file")
        self.b_log_open.clicked.connect(lambda: self._log_files() and self.win.open_path(self._log_files()[0]))
        self.b_log_reveal = button("", "folder-open", "ghost", "Show in folder")
        self.b_log_reveal.clicked.connect(lambda: self._log_files() and self.win.reveal(self._log_files()[0]))
        self.b_log_del = button("", "trash", "danger", "Delete the selected chat logs (Del)")
        self.b_log_del.clicked.connect(lambda: self._delete_logs(self._log_files(), "selected"))
        self.b_log_more = button("", "sliders", "ghost", "More: delete old or all chat logs")
        self.b_log_more.clicked.connect(self._log_more_menu)
        for b in (self.b_log_open, self.b_log_reveal, self.b_log_del, self.b_log_more):
            tools.addWidget(b)
        cl.add(tools)
        self.logs = AutoList()
        self.logs.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.logs.currentItemChanged.connect(self._show_log)
        self.logs.itemSelectionChanged.connect(self._log_selection_changed)
        self.logs.setContextMenuPolicy(Qt.CustomContextMenu)
        self.logs.customContextMenuRequested.connect(lambda p: self._log_more_menu(self.logs.viewport().mapToGlobal(p)))
        from PySide6.QtGui import QKeySequence, QShortcut
        QShortcut(QKeySequence.Delete, self.logs, activated=lambda: self._delete_logs(self._log_files(), "selected"))
        cl.add(self.logs)
        self.logs_empty = EmptyState("message", "No chat logs", "Chat is saved while connected to a live room.", compact=True)
        cl.add(self.logs_empty)
        split.addWidget(top_aligned(cl))
        cv = Card(pad=12)
        self.chat_view = QTextBrowser()
        self.chat_view.setOpenExternalLinks(False)
        cv.add(self.chat_view, 1)
        self.chat_card = cv
        split.addWidget(cv)
        split.setSizes([320, 700])
        self.stack.addWidget(split)
        self.body.addWidget(self.stack, 1)

    def show_section(self, key: str, account_id: int | None):
        """key is posts, recordings or chat."""
        self.key = key
        self.account_id = account_id
        self.stack.setCurrentIndex({"posts": 0, "recordings": 1, "chat": 2}[key])
        self.show_all.setVisible(key == "posts")
        self.refresh()

    def _handle(self) -> str:
        a = self.db.account(self.account_id) if self.account_id else None
        return a["handle"] if a else ""

    def _open_folder(self):
        dp = self.engine.dp
        root = {"posts": dp.downloads, "recordings": dp.recordings, "chat": dp.chatlogs}[self.key]
        mine = root / safe_name(self._handle())
        self.win.open_path(mine if self._handle() and mine.exists() else root)

    def _export_posts(self) -> tuple[list[str], list[list]]:
        def when(ts) -> str:
            return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts)) if ts else ""

        rows = [self.grid.item(i).data(Qt.UserRole) for i in range(self.grid.count())]
        return (["Account", "Published", "First seen", "Kind", "Caption", "Views", "Likes", "Seconds", "Saved", "Link"],
                [[p.get("handle") or "", when(p.get("created_ts")), when(p.get("seen_ts")), p.get("kind") or "",
                  p.get("title") or "", p.get("views") if p.get("views") is not None else "",
                  p.get("likes") if p.get("likes") is not None else "", round(p["duration"]) if p.get("duration") else "",
                  "yes" if p.get("downloaded") else "no", p.get("url") or ""] for p in rows if isinstance(p, dict)])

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
            self.win.toast("No saved chat for this recording - opening the video on its own")
            self.win.open_path(path)

    def _rec_menu(self, pos) -> None:
        it = self.rec.item(self.rec.rowAt(pos.y()), 0) if self.rec.rowAt(pos.y()) >= 0 else None
        if it is None:
            return
        path = it.data(Qt.UserRole)
        t = theme.current()
        m = QMenu(self.rec)
        m.addAction(icons.icon("play", t.text2, 16), "Replay with chat and gifts", lambda: self._replay_rec(path))
        m.addAction(icons.icon("external-link", t.text2, 16), "Open in your video player", lambda: self.win.open_path(path))
        m.addAction(icons.icon("folder-open", t.text2, 16), "Show in folder", lambda: self.win.reveal(path))
        handle = Path(path).parent.name
        m.addSeparator()
        m.addAction(icons.icon("user", t.text2, 16), f"View @{handle}'s profile", lambda: self.win.browse(handle))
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
            self.summary.setText(f"{len(rows)} item{'s' if len(rows) != 1 else ''} · {saved} saved to disk")
            self.posts_empty.setVisible(not rows)
            self.grid.setVisible(bool(rows))
        elif key == "recordings":
            root = self.engine.dp.recordings
            files = sorted([f for f in root.rglob("*") if f.suffix.lower() in (".mp4", ".mkv", ".ts", ".flv")],
                           key=lambda f: f.stat().st_mtime, reverse=True) if root.exists() else []
            if aid:
                files = [f for f in files if f.parent.name.lower() == handles.get(aid, "").lower()]
            if q:
                files = [f for f in files if q in f.name.lower()]
            self.rec.setRowCount(len(files))
            for i, f in enumerate(files):
                st = f.stat()
                it = QTableWidgetItem(icons.icon("video", theme.current().text2), f.name)
                it.setData(Qt.UserRole, str(f))
                self.rec.setItem(i, 0, it)
                live = " (recording)" if any(r.ts_path == f for r in self.engine.recorders.values()) else ""
                self.rec.setItem(i, 1, QTableWidgetItem("@" + f.parent.name + live))
                self.rec.setItem(i, 2, QTableWidgetItem(fmt_size(st.st_size)))
                self.rec.setItem(i, 3, QTableWidgetItem(time.strftime("%d %b %Y %H:%M", time.localtime(st.st_mtime))))
            self.summary.setText(f"{len(files)} recording{'s' if len(files) != 1 else ''} · "
                                 + fmt_size(sum(f.stat().st_size for f in files)))
            self.rec_empty.setVisible(not files)
            self.rec.setVisible(bool(files))
        else:
            root = self.engine.dp.chatlogs
            files = sorted(root.rglob("*.jsonl"), key=lambda f: f.stat().st_mtime, reverse=True) if root.exists() else []
            if aid:
                files = [f for f in files if f.parent.name.lower() == handles.get(aid, "").lower()]
            cur = self.logs.currentItem().data(Qt.UserRole) if self.logs.currentItem() else None
            self.logs.blockSignals(True)
            self.logs.clear()
            for f in files:
                it = QListWidgetItem(icons.icon("message", theme.current().text2),
                                     f"@{f.parent.name}  ·  {f.stem.replace('_', ' ')}  ·  {fmt_size(f.stat().st_size)}")
                it.setData(Qt.UserRole, str(f))
                self.logs.addItem(it)
                if str(f) == cur:
                    self.logs.setCurrentItem(it)
            self.logs.blockSignals(False)
            self.summary.setText(f"{len(files)} chat log{'s' if len(files) != 1 else ''}")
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
        self.log_sel.setText(f"{n} selected" if n > 1 else "Saved chats")
        for b in (self.b_log_open, self.b_log_reveal, self.b_log_del):
            b.setEnabled(n > 0)
        self.b_log_open.setEnabled(n == 1)
        self.b_log_reveal.setEnabled(n == 1)

    def _active_logs(self) -> set[str]:
        return {str(s.chatlog) for s in self.engine.sessions.values() if getattr(s, "chatlog", None)}

    def _log_more_menu(self, pos=None):
        t = theme.current()
        m = QMenu(self)
        sel = self._log_files()
        if sel:
            m.addAction(icons.icon("trash", t.danger), f"Delete selected ({len(sel)})",
                        lambda: self._delete_logs(sel, "selected"))
            m.addSeparator()
        allf = self._all_log_files()
        for days in (7, 30, 90):
            old = [f for f in allf if f.stat().st_mtime < time.time() - days * 86400]
            a = m.addAction(icons.icon("clock", t.text2), f"Delete older than {days} days ({len(old)})",
                            lambda o=old, d=days: self._delete_logs(o, f"older than {d} days"))
            a.setEnabled(bool(old))
        m.addSeparator()
        a = m.addAction(icons.icon("trash", t.danger), f"Delete all chat logs for this account ({len(allf)})",
                        lambda: self._delete_logs(allf, "all"))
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
                self.win.toast("That chat log is still being written by a live connection", "danger")
            return
        size = sum(f.stat().st_size for f in files if f.exists())
        msg = (f"Move {len(files)} chat log{'s' if len(files) != 1 else ''} ({fmt_size(size)}, {what}) to the "
               "Recycle Bin? You can restore them from there.")
        if skip:
            msg += f"\n\n{len(skip)} log still being written by a live connection will be kept."
        if QMessageBox.question(self, "Delete chat logs", msg) != QMessageBox.Yes:
            return
        failed = [f for f in files if f.exists() and not QFile.moveToTrash(str(f))]
        gone = {str(f) for f in files} - {str(f) for f in failed}
        if gone:
            ph = ",".join("?" * len(gone))
            self.db.x(f"UPDATE live_sessions SET chatlog_path=NULL WHERE chatlog_path IN ({ph})", tuple(gone))
        self.chat_view.clear()
        self.refresh()
        if failed:
            self.win.toast(f"{len(failed)} log(s) could not be moved to the Recycle Bin", "danger")
        else:
            self.win.toast(f"Moved {len(gone)} chat log{'s' if len(gone) != 1 else ''} to the Recycle Bin", "success")

    def _show_log(self, cur, _prev):
        if cur is None:
            return
        t = theme.current()
        q = self.search.text().strip().lower()
        out = []
        try:
            lines = Path(cur.data(Qt.UserRole)).read_text(encoding="utf-8", errors="replace").splitlines()[-3000:]
        except OSError as e:
            self.chat_view.setPlainText(str(e))
            return
        import html
        for ln in lines:
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            ts = time.strftime("%H:%M:%S", time.localtime(r.get("ts") or 0)) if r.get("ts") else ""
            u = r.get("user") or {}
            who = html.escape(u.get("nickname") or u.get("handle") or "")
            if r["t"] == "comment":
                txt = r.get("text", "") or ("[sticker]" if r.get("emotes") else "")
                if q and q not in txt.lower() and q not in who.lower():
                    continue
                out.append(f"<div style='margin:3px 0'><span style='color:{t.muted}'>{ts}</span> "
                           f"<b style='color:{t.accent2}'>{who}</b> {html.escape(txt)}</div>")
            elif r["t"] == "gift":
                out.append(f"<div style='margin:3px 0'><span style='color:{t.muted}'>{ts}</span> "
                           f"<b style='color:{t.warning}'>{who}</b> sent {html.escape(r.get('gift', ''))} ×{r.get('count', 1)}"
                           f" <span style='color:{t.muted}'>({r.get('diamonds', 0)} diamonds)</span></div>")
            elif r["t"] == "connect":
                out.append(f"<div style='margin:8px 0;color:{t.muted}'>— connected to room {r.get('room_id')} · "
                           f"{html.escape(r.get('title') or '')} —</div>")
            elif r["t"] == "guests":
                names = ", ".join(html.escape(g.get("nickname") or g.get("handle") or ("Guest #" + str(g.get("id", ""))[-6:]))
                                  for g in r.get("guests", []) if not g.get("left"))
                out.append(f"<div style='margin:3px 0;color:{t.info}'>Guests: {names}</div>")
        self.chat_view.setHtml("".join(out) or f"<p style='color:{t.muted}'>Empty log</p>")
        self.chat_view.verticalScrollBar().setValue(self.chat_view.verticalScrollBar().maximum())
