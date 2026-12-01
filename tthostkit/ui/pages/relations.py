"""One account's cached follower or following list. Lives inside the Accounts page."""
from __future__ import annotations

import time

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtWidgets import QAbstractItemView, QHBoxLayout, QHeaderView, QTableView, QVBoxLayout, QWidget

from ...logic import human_ago, human_count
from ..widgets import Doing, Card, FlowLayout, SearchBox, Segmented, button, flatten, label

SHOWN = 100  # people shown at first; "Show more" adds the next 100, search reaches the whole cache
ROW_H = 25
VISIBLE = 14  # rows shown before the list scrolls inside its card


class RelationsModel(QAbstractTableModel):
    """The list as a model: Qt draws only the rows on screen, so thousands of people cost nothing,
    and rows that arrive while a list is being read slot in without rebuilding the table."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.rows: list[tuple[str, tuple[str, str, str, str]]] = []  # (user id, cells)
        self.headers = ["Name", "Handle", "Followers", "First seen"]

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else 4

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        if role == Qt.DisplayRole:
            return self.rows[index.row()][1][index.column()]
        if role == Qt.DecorationRole and index.column() == 0:  # their picture, or their initial on their own colour
            from ..widgets import person_icon
            uid, cells = self.rows[index.row()]
            return person_icon({"id": uid, "handle": cells[1].lstrip("@"), "nickname": cells[0]})
        if role == Qt.TextAlignmentRole and index.column() == 2:
            return int(Qt.AlignRight | Qt.AlignVCenter)
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return self.headers[section]
        return None

    def set_last_header(self, text: str) -> None:
        if self.headers[3] != text:
            self.headers[3] = text
            self.headerDataChanged.emit(Qt.Horizontal, 3, 3)

    def person_at(self, row: int) -> dict | None:
        if not (0 <= row < len(self.rows)):
            return None
        uid, cells = self.rows[row]
        return {"id": uid, "nickname": cells[0], "handle": cells[1].lstrip("@")}

    def handle_at(self, row: int) -> str:
        return self.rows[row][1][1] if 0 <= row < len(self.rows) else ""

    def set_rows(self, rows: list[tuple[str, tuple[str, str, str, str]]]) -> None:
        old = self.rows
        if rows == old:
            return
        old_keys = [k for k, _ in old]
        new_keys = [k for k, _ in rows]
        if old_keys == new_keys:  # same people, some details changed
            self.rows = rows
            self.dataChanged.emit(self.index(0, 0), self.index(len(rows) - 1, 3))
            return
        n = len(new_keys) - len(old_keys)
        if old_keys and n > 0 and new_keys[n:] == old_keys:  # new people on top
            self.beginInsertRows(QModelIndex(), 0, n - 1)
            self.rows = rows
            self.endInsertRows()
            return
        if old_keys and n > 0 and new_keys[:len(old_keys)] == old_keys:  # more people at the end
            self.beginInsertRows(QModelIndex(), len(old_keys), len(new_keys) - 1)
            self.rows = rows
            self.endInsertRows()
            return
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()


class RelationsPanel(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.engine = win.engine
        self.db = win.db
        self.account_id: int | None = None
        self.kind = "followers"
        self._sig = None
        self._room = 0
        self._limit = SHOWN
        self._paged_for = None
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(12)
        self.summary = label("", "small", wrap=True)
        v.addWidget(self.summary)
        self.doing = Doing()  # what is happening to this list right now, or when it will next be read
        v.addWidget(self.doing)
        bar = FlowLayout(spacing=10)
        self._bar = bar
        self.view = Segmented([("current", "Current"), ("gone", "No longer listed")], "current")
        self.view.changed.connect(lambda _k: self.refresh(force=True))
        bar.addWidget(self.view)
        self.search = SearchBox("Search by name or @handle")
        self.search.setFixedWidth(200)
        self.search.textChanged.connect(lambda _t: self.refresh(force=True))
        bar.addWidget(self.search)
        self.sync = button("Sync", "refresh-cw", "", "Read the list from TikTok again now")
        self.sync.clicked.connect(self._sync)
        self.engine.state_changed.connect(self._engine_state)  # a method, so it stops when this panel is gone
        bar.addWidget(self.sync)
        self.export_btn = button("Export CSV", "download", "",
                                 "Save the whole list (current and no longer listed) as a spreadsheet file")
        self.export_btn.clicked.connect(self._export)
        bar.addWidget(self.export_btn)
        v.addLayout(bar)
        card = Card(pad=8)
        self.model = RelationsModel(self)
        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        self.table.verticalHeader().setDefaultSectionSize(ROW_H)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        hh = self.table.horizontalHeader()
        hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        hh.setSectionResizeMode(0, QHeaderView.Stretch)  # the two name columns share the room that is left
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.Interactive)  # not sized to contents: that would read every row
        hh.setSectionResizeMode(3, QHeaderView.Interactive)
        hh.resizeSection(2, 110)
        hh.resizeSection(3, 130)
        hh.setSectionsClickable(True)
        hh.setToolTip("Click a heading to sort the whole list. Drag the edge of a heading to size the column.")
        hh.sectionClicked.connect(self._sort_by)
        self._sort: tuple[int, bool] | None = None  # (column, ascending); None = newest first
        self.table.doubleClicked.connect(lambda ix: self._open(ix.row(), ix.column()))
        from ..people import enable_people
        enable_people(self.table, self.win, getter=self.model.person_at)
        self.table.setToolTip("Double-click to view the profile. Right-click for more.")
        card.add(self.table)
        self.more = button("Show more", "chevron-right", "ghost", "Show the next 100 people")
        self.more.clicked.connect(self._more)
        card.add(self.more)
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

    def _more(self):
        self._limit += SHOWN
        self.refresh(force=True)

    def _sync(self):
        if self.account_id:
            self.engine.check_now(self.account_id, ("relations",))
            self.win.toast("Reading the list in the background…")

    def _open(self, row: int, _col: int):
        handle = self.model.handle_at(row)
        if handle.startswith("@"):
            self.win.open_url("https://www.tiktok.com/" + handle)

    def set_room(self, height: int) -> None:
        """How much height the page can give this panel. The table is sized to fit inside it,
        so the list and its scroll bar are always on screen together."""
        if height != self._room:
            self._room = height
            self._fit_height(self.model.rowCount())

    def _fit_height(self, n: int) -> None:
        """As tall as its rows, but never taller than the room on screen; then it scrolls inside."""
        hdr = self.table.horizontalHeader().height() + 2 * self.table.frameWidth() + 2
        chrome = self.summary.sizeHint().height() + self._bar.heightForWidth(max(200, self.width())) + 52
        fit = max(5, (self._room - chrome - hdr) // ROW_H) if self._room else VISIBLE
        h = hdr + min(n, fit) * ROW_H
        if self.table.height() != h:
            self.table.setFixedHeight(h)

    def _sort_by(self, col: int) -> None:
        """Sort the whole list (not only the rows on show): first click, second reverses, third clears."""
        first_asc = col < 2  # names A to Z; followers and dates biggest or newest first
        if self._sort is None or self._sort[0] != col:
            self._sort = (col, first_asc)
        elif self._sort[1] == first_asc:
            self._sort = (col, not first_asc)
        else:
            self._sort = None
        hh = self.table.horizontalHeader()
        hh.setSortIndicatorShown(self._sort is not None)
        if self._sort:
            hh.setSortIndicator(self._sort[0], Qt.AscendingOrder if self._sort[1] else Qt.DescendingOrder)
        self.refresh(force=True)

    def _engine_state(self, *_):
        if self.isVisible():
            self.refresh()

    def refresh(self, force: bool = False):
        if not self.account_id:
            return
        c = self.db.relation_counts(self.account_id, self.kind)
        gone = self.view.value() == "gone"
        q = self.search.text().strip().lstrip("@")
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
        st = self.engine.relations_state(acc, self.kind) if acc else {"state": "waiting", "read": 0, "of": None, "next": 0, "last": 0}
        word = "followers" if self.kind == "followers" else "following list"
        if st["state"] == "reading":
            self.doing.say(f"Reading the {word} from TikTok now · {st['read']:,}" + (f" of {min(cap, st['of']):,}" if st["of"] else "")
                           + " so far. The list below grows as pages arrive.", True, st["read"], min(cap, st["of"]) if st["of"] else None)
        else:
            nxt = st.get("next") or 0
            due = ("is due now and will start shortly" if nxt and nxt <= time.time() else
                   f"next read {human_ago(time.time() - nxt).replace(' ago', '')} from now, at {time.strftime('%a %H:%M', time.localtime(nxt))}"
                   if nxt else "will be read shortly")
            self.doing.say({
                "off": "This list is not being read: it is switched off in Settings → Followers & following.",
                "hidden": "This account keeps this list private, so it cannot be read.",
                "paused": "Not syncing: monitoring is paused. Press Resume in the sidebar.",
                "offline": "Not syncing: TikTok cannot be reached. Check that the VPN is connected; it starts again by itself.",
                "limited": f"Waiting: TikTok is limiting list reads. Next try at {time.strftime('%H:%M', time.localtime(nxt))}.",
                "queued": "Next in line: the account's other list is being read first.",
                "waiting": f"Up to date as far as TikTok gives it · {due}. Press Sync to read it now.",
            }[st["state"]], False)
        if self.summary.text() != text:
            self.summary.setText(text)
            self.summary.setToolTip(f"{text} · keeps at most {cap:,} per list (Settings → Followers & following)")
        # the rows only change when people were added or removed, not every time the list is re-read
        sig = (self.account_id, self.kind, gone, q, c["total"], c["current"], self._sort)
        if sig == self._sig and not force:
            return
        self._sig = sig
        self.model.set_last_header("Gone since" if gone else "First seen")
        rows = []
        if sig[:4] != self._paged_for:  # a different list, view or search starts again at 100
            self._paged_for, self._limit = sig[:4], SHOWN
        have = c["gone"] if gone else c["current"]
        sort = ("nickname", "handle", "followers", "when")[self._sort[0]] if self._sort else ""
        for r in self.db.relations(self.account_id, self.kind, q, self._limit, gone, sort, bool(self._sort and self._sort[1])):
            when = r["gone_ts"] if gone else r["first_seen"]
            rows.append((str(r["user_id"]), (flatten(r["nickname"] or ""), "@" + r["handle"] if r["handle"] else "",
                                             human_count(r["followers"]) if r["followers"] is not None else "",
                                             time.strftime("%d %b %Y", time.localtime(when or 0)))))
        self.model.set_rows(rows)
        left = max(0, have - len(rows)) if not q else (SHOWN if len(rows) >= self._limit else 0)
        self.more.setVisible(left > 0)
        self.more.setText(f" Show {SHOWN} more" + (f"  ·  {left:,} not shown" if not q else ""))
        self._fit_height(len(rows))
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
