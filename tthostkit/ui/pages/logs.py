from __future__ import annotations

import html

from PySide6.QtCore import QTimer
from PySide6.QtGui import QFont, QTextCursor
from PySide6.QtWidgets import QHBoxLayout, QTextBrowser

from .. import theme
from ..widgets import Card, SearchBox, Segmented, Toggle, button, label
from .base import Page
from ...i18n import tr
from .. import rtl

LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR"]


class LogsPage(Page):
    def __init__(self, win):
        self.search = SearchBox(tr("Filter log lines"))
        openb = button(tr("Open log folder"), "folder-open", "", tr("Open the log files - useful when reporting a problem"))
        back = button(tr("About"), rtl.icon_name("chevron-left"), "ghost", tr("Back to About, where Logs lives"))
        back.setAccessibleName(tr("Back to About"))
        super().__init__(win, tr("Logs"), tr("What the app is doing, live"), [back, self.search, openb], scroll=False)
        openb.clicked.connect(lambda: self.win.open_path(self.engine.dp.logs))
        back.clicked.connect(lambda: self.win.go("about"))
        bar = QHBoxLayout()
        self.level = Segmented([("DEBUG", tr("All")), ("INFO", tr("Info")), ("WARNING", tr("Warnings")), ("ERROR", tr("Errors"))], "INFO")
        self.level.changed.connect(lambda _k: self.refresh(force=True))
        bar.addWidget(self.level)
        bar.addStretch(1)
        bar.addWidget(label(tr("Follow", ctx="log"), "muted"))   # i18n: a switch: keep showing the newest lines of the log as they arrive
        self.follow = Toggle(True)
        bar.addWidget(self.follow)
        self.body.addLayout(bar)
        card = Card(pad=4)
        self.view = QTextBrowser()
        f = QFont("Cascadia Mono")
        if not f.exactMatch():
            f = QFont("Consolas")
        f.setPointSizeF(9)
        self.view.setFont(f)
        self.view.setStyleSheet("QTextBrowser { padding: 10px; }")
        card.add(self.view, 1)
        self.body.addWidget(card, 1)
        self.search.textChanged.connect(lambda _t: self.refresh(force=True))
        self._sig = None
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(2000)

    def refresh(self, force: bool = False):
        if not self.isVisible() and not force:
            return
        f = self.engine.dp.log_file
        try:
            st = f.stat()
            sig = (st.st_size, st.st_mtime, self.level.value(), self.search.text())
        except OSError:
            self.view.setPlainText(tr("No log file yet."))
            return
        if sig == self._sig and not force:
            return
        self._sig = sig
        with open(f, "rb") as fh:
            fh.seek(max(0, st.st_size - 400_000))
            text = fh.read().decode("utf-8", "replace")
        lines = text.splitlines()[-2500:]
        minlvl = LEVELS.index(self.level.value() or "INFO")
        q = self.search.text().strip().lower()
        t = theme.current()
        col = {"DEBUG": t.muted, "INFO": t.text2, "WARNING": t.warning, "ERROR": t.danger, "CRITICAL": t.danger}
        out = []
        cur_lvl = "INFO"
        for ln in lines:
            parts = ln.split(" ", 3)
            if len(parts) >= 3 and parts[2] in col:
                cur_lvl = parts[2]
            lv = LEVELS.index(cur_lvl) if cur_lvl in LEVELS else 3
            if lv < minlvl or (q and q not in ln.lower()):
                continue
            e = html.escape(ln)
            if len(parts) >= 4 and parts[2] in col:
                e = (f"<span style='color:{t.muted}'>{html.escape(parts[0] + ' ' + parts[1])}</span> "
                     f"<b style='color:{col[parts[2]]}'>{parts[2]:<7}</b> "
                     f"<span style='color:{col[parts[2]] if lv >= 2 else t.text}'>{html.escape(parts[3])}</span>")
            out.append(e)
        sb = self.view.verticalScrollBar()
        pos = sb.value()
        self.view.setHtml("<div style='white-space:pre-wrap; line-height:140%'>" + "<br>".join(out) + "</div>")
        if self.follow.isChecked():
            self.view.moveCursor(QTextCursor.End)
            sb.setValue(sb.maximum())
        else:
            sb.setValue(pos)
