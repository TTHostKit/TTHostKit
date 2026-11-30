"""One account's cached follower or following list. Lives inside the Accounts page."""
from __future__ import annotations

import time

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QHeaderView, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from ...logic import human_ago, human_count
from ..widgets import AutoTable, Card, SearchBox, Segmented, button, flatten, label

SHOWN = 2000  # rows drawn at once; search reaches the whole cache


class RelationsPanel(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.engine = win.engine
        self.db = win.db
        self.account_id: int | None = None
        self.kind = "followers"
        self._sig = None
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(12)
        bar = QHBoxLayout()
        bar.setSpacing(10)
        bar.setContentsMargins(6, 0, 0, 0)
        self.summary = label("", "small")
        from PySide6.QtWidgets import QSizePolicy
        self.summary.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)  # may shrink; full text in the tooltip
        bar.addWidget(self.summary, 1)
        self.view = Segmented([("current", "Current"), ("gone", "No longer listed")], "current")
        self.view.changed.connect(lambda _k: self.refresh(force=True))
        bar.addWidget(self.view)
        self.search = SearchBox("Search by name or @handle")
        self.search.setFixedWidth(200)
        self.search.textChanged.connect(lambda _t: self.refresh(force=True))
        bar.addWidget(self.search)
        self.sync = button("Sync", "refresh-cw", "", "Read the list from TikTok again now")
        self.sync.clicked.connect(self._sync)
        bar.addWidget(self.sync)
        self.export_btn = button("Export CSV", "download", "",
                                 "Save the whole list (current and no longer listed) as a spreadsheet file")
        self.export_btn.clicked.connect(self._export)
        bar.addWidget(self.export_btn)
        v.addLayout(bar)
        card = Card(pad=8)
        self.table = AutoTable(0, 4)
        self.table.setHorizontalHeaderLabels(["Name", "Handle", "Followers", "First seen"])
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        hh = self.table.horizontalHeader()
        hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        hh.setSectionResizeMode(0, QHeaderView.Stretch)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.cellDoubleClicked.connect(self._open)
        card.add(self.table)
        self.empty = QWidget()
        ev = QVBoxLayout(self.empty)
        ev.setAlignment(Qt.AlignCenter)
        ev.setSpacing(8)
        self.empty_title = label("", "h2")
        self.empty_title.setAlignment(Qt.AlignCenter)
        self.empty_text = label("", "muted", wrap=True)
        self.empty_text.setAlignment(Qt.AlignCenter)
        self.empty_text.setMaximumWidth(460)
        ev.addWidget(self.empty_title)
        ev.addWidget(self.empty_text, 0, Qt.AlignHCenter)
        card.add(self.empty)
        v.addWidget(card)
        v.addStretch(1)

    def show_section(self, kind: str, account_id: int | None):
        self.kind, self.account_id = kind, account_id
        self.table.horizontalHeaderItem(3).setText("First seen" if self.view.value() == "current" else "Gone since")
        self.refresh(force=True)

    def _export(self):
        """Every person in this list, current and gone, to a CSV file in the Exports folder."""
        if not self.account_id:
            return
        acc = self.db.account(self.account_id) or {}
        rows = self.db.q("SELECT * FROM relations WHERE account_id=? AND kind=? ORDER BY gone_ts IS NOT NULL, "
                         "first_seen DESC", (self.account_id, self.kind))
        if not rows:
            self.win.toast("Nothing to export yet - press Sync first")
            return
        from ...recorder import safe_name
        from ...relations_export import relations_csv
        folder = self.engine.dp.exports / safe_name(acc.get("handle") or "account")
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / f"{safe_name(acc.get('handle') or 'account')}_{self.kind}_{time.strftime('%Y-%m-%d')}.csv"
        dest.write_text(relations_csv([dict(r) for r in rows]), encoding="utf-8-sig")  # BOM so Excel reads names right
        self.win.toast(f"Exported {len(rows):,} {self.kind} to {dest.name}", "success")
        self.win.reveal(dest)

    def _sync(self):
        if self.account_id:
            self.engine.check_now(self.account_id, ("relations",))
            self.win.toast("Reading the list in the background…")

    def _open(self, row: int, _col: int):
        it = self.table.item(row, 1)
        if it and it.text().startswith("@"):
            self.win.open_url("https://www.tiktok.com/" + it.text())

    def refresh(self, force: bool = False):
        if not self.account_id:
            return
        c = self.db.relation_counts(self.account_id, self.kind)
        gone = self.view.value() == "gone"
        q = self.search.text().strip().lstrip("@")
        sig = (self.account_id, self.kind, gone, q, c["total"], c["current"], int((c["synced"] or 0)))
        if sig == self._sig and not force:
            return
        self._sig = sig
        acc = self.db.account(self.account_id) or {}
        claimed = acc.get(self.kind)
        cap = int(self.engine.acc_get(acc, "relations.cap")) if acc else 0
        if c["total"]:
            text = f"{c['current']:,} cached"
            if isinstance(claimed, int):
                text += f" of {claimed:,}"
            if c["gone"]:
                text += f" · {c['gone']:,} no longer listed"
            text += f" · read {human_ago(time.time() - c['synced'])}"
        else:
            text = f"Not read yet · cap {cap:,}"
        self.summary.setText(text)
        self.summary.setToolTip(f"{text} · keeps at most {cap:,} per list (Settings → Followers & following)")
        self.table.horizontalHeaderItem(3).setText("Gone since" if gone else "First seen")
        rows = self.db.relations(self.account_id, self.kind, q, SHOWN, gone)
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            when = r["gone_ts"] if gone else r["first_seen"]
            vals = (flatten(r["nickname"] or ""), "@" + r["handle"] if r["handle"] else "",
                    human_count(r["followers"]) if r["followers"] is not None else "",
                    time.strftime("%d %b %Y", time.localtime(when or 0)))
            for col, val in enumerate(vals):
                it = QTableWidgetItem(val)
                if col == 2:
                    it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.table.setItem(i, col, it)
        self.table.setVisible(bool(rows))
        self.empty.setVisible(not rows)
        if not rows:
            fresh = not (q or c["total"])
            hidden = fresh and self.db.one("SELECT 1 FROM meta WHERE key=?",
                                           (f"relations_hidden:{self.account_id}:{self.kind}",)) is not None
            if hidden:
                self.empty_title.setText("This list is private")
                self.empty_text.setText(f"@{acc.get('handle', '')} has set their {self.kind} list to private, so TikTok "
                                        "does not give it out. It is checked again on each refresh.")
                return
            self.empty_title.setText("Nothing cached yet" if fresh else "No matches")
            self.empty_text.setText("The list is read in the background, newest first. Press Sync now to start straight "
                                    "away."
                                    if fresh else "")
