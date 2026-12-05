"""One account's cached follower or following list. Lives inside the Accounts page."""
from __future__ import annotations

import time

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtWidgets import QAbstractItemView, QHBoxLayout, QHeaderView, QTableView, QVBoxLayout, QWidget

from ...logic import human_ago, human_count
from .. import rtl
from ..widgets import Doing, Card, FlowLayout, SearchBox, Segmented, button, flatten, label
from ... import i18n
from ...i18n import ntr, tr

SHOWN = 100  # people shown at first; "Show more" adds the next 100, search reaches the whole cache
ROW_H = 25
VISIBLE = 14  # rows shown before the list scrolls inside its card


def next_read_text(nxt: float, now: float) -> str:
    """The line under a list that is up to date: when it is read next. nxt: the time of the next read, 0 when
    none is planned yet. One whole sentence for each case, so every language can order its words."""
    if not nxt:
        return tr("Up to date as far as TikTok gives it · will be read shortly. Press Sync to read it now.")
    left = nxt - now
    if left <= 0:
        return tr("Up to date as far as TikTok gives it · is due now and will start shortly. Press Sync to read it now.")
    at = i18n.strftime('%a %H:%M', nxt)   # i18n: {time} in the sentences below is the day and the hour: "Thu 14:05"
    if left < 60:
        return tr("Up to date as far as TikTok gives it · next read in under a minute, at {time}. Press Sync to read it now.", time=at)
    if left < 3600:
        return ntr("Up to date as far as TikTok gives it · next read in {n} minute, at {time}. Press Sync to read it now.",
                   "Up to date as far as TikTok gives it · next read in {n} minutes, at {time}. Press Sync to read it now.",
                   int(left // 60), time=at)
    if left < 86400:
        return ntr("Up to date as far as TikTok gives it · next read in {n} hour, at {time}. Press Sync to read it now.",
                   "Up to date as far as TikTok gives it · next read in {n} hours, at {time}. Press Sync to read it now.",
                   int(left // 3600), time=at)
    return ntr("Up to date as far as TikTok gives it · next read in {n} day, at {time}. Press Sync to read it now.",
               "Up to date as far as TikTok gives it · next read in {n} days, at {time}. Press Sync to read it now.",
               int(left // 86400), time=at)


class RelationsModel(QAbstractTableModel):
    """The list as a model: Qt draws only the rows on screen, so thousands of people cost nothing,
    and rows that arrive while a list is being read slot in without rebuilding the table."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.rows: list[tuple[str, tuple[str, str, str, str]]] = []  # (user id, cells)
        self.headers = [tr("Name"), tr("Handle"), tr("Followers"), tr("First seen")]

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
        self.view = Segmented([("current", tr("Current")), ("gone", tr("No longer listed"))], "current")
        self.view.changed.connect(lambda _k: self.refresh(force=True))
        bar.addWidget(self.view)
        self.search = SearchBox(tr("Search by name or @handle"))
        # 200 fits the English words; a language with longer ones gets the room they need
        self.search.setFixedWidth(max(200, self.search.fontMetrics().horizontalAdvance(tr("Search by name or @handle")) + 48))
        self.search.textChanged.connect(lambda _t: self.refresh(force=True))
        bar.addWidget(self.search)
        self.sync = button(tr("Sync"), "refresh-cw", "", tr("Read the list from TikTok again now"))
        self.sync.clicked.connect(self._sync)
        self.engine.state_changed.connect(self._engine_state)  # a method, so it stops when this panel is gone
        bar.addWidget(self.sync)
        self.export_btn = button(tr("Export CSV"), "download", "",
                                 tr("Save the whole list (current and no longer listed) as a spreadsheet file"))
        self.export_btn.clicked.connect(self._export)
        bar.addWidget(self.export_btn)
        v.addLayout(bar)
        card = Card(pad=8)
        self.model = RelationsModel(self)
        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        # 25 fits Latin letters; taller scripts (Gujarati, Devanagari, Thai) get the height their font asks for
        self.row_h = max(ROW_H, self.table.fontMetrics().height() + 6)
        self.table.verticalHeader().setDefaultSectionSize(self.row_h)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        hh = self.table.horizontalHeader()
        hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        hh.setSectionResizeMode(0, QHeaderView.Stretch)  # the name takes the room that is left
        hh.setSectionResizeMode(1, QHeaderView.Interactive)   # every other column can be dragged wider or narrower
        hh.resizeSection(1, 170)
        hh.setSectionResizeMode(2, QHeaderView.Interactive)  # not sized to contents: that would read every row
        hh.setSectionResizeMode(3, QHeaderView.Interactive)
        hh.resizeSection(2, 110)
        hh.resizeSection(3, 130)
        hh.setSectionsClickable(True)
        hh.setToolTip(tr("Click a heading to sort the whole list. Drag the edge of a heading to size the column."))
        hh.sectionClicked.connect(self._sort_by)
        self._sort: tuple[int, bool] | None = None  # (column, ascending); None = newest first
        self.table.doubleClicked.connect(lambda ix: self._open(ix.row(), ix.column()))
        from ..people import enable_people
        enable_people(self.table, self.win, getter=self.model.person_at)
        self.table.setToolTip(tr("The arrow at the end of a row opens the profile; the three dots open more."))
        card.add(self.table)
        self.more = button(tr("Show more"), rtl.icon_name("chevron-right"), "ghost", tr("Show the next 100 people"))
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
            self.win.toast(tr("Nothing to export yet - press Sync first"))
            return
        from ...recorder import safe_name
        from ...relations_export import relations_csv
        folder = self.engine.dp.exports / safe_name(acc.get("handle") or "account")
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / f"{safe_name(acc.get('handle') or 'account')}_{self.kind}_{time.strftime('%Y-%m-%d')}.csv"
        dest.write_text(relations_csv([dict(r) for r in rows]), encoding="utf-8-sig")  # BOM so Excel reads names right
        self.win.toast(tr("Exported {count} followers to {name}", count=i18n.fmt_int(len(rows)), name=dest.name)
                       if self.kind == "followers" else
                       tr("Exported {count} following to {name}", count=i18n.fmt_int(len(rows)), name=dest.name), "success")
        self.win.reveal(dest)

    def _more(self):
        self._limit += SHOWN
        self.refresh(force=True)

    def _sync(self):
        if self.account_id:
            self.engine.check_now(self.account_id, ("relations",))
            self.win.toast(tr("Reading the list in the background…"))

    def _open(self, row: int, _col: int):
        handle = self.model.handle_at(row)
        if handle.startswith("@"):
            self.win.open_url("https://www.tiktok.com/" + handle)

    def set_room(self, height: int) -> None:
        """How much height the page can give this panel. The table is sized to fit inside it,
        so the list and its scroll bar are always on screen together."""
        if height != self._room:
            self._room = height
            self.setMinimumHeight(max(0, height))   # the page can then always bring the tabs to its top
            self._fit_height(self.model.rowCount())

    def _fit_height(self, n: int) -> None:
        """As tall as its rows, but never taller than the room on screen; then it scrolls inside."""
        hdr = self.table.horizontalHeader().height() + 2 * self.table.frameWidth() + 2
        chrome = self.summary.sizeHint().height() + self._bar.heightForWidth(max(200, self.width())) + 52
        if not self.table.isHidden() and self.table.minimumHeight() == self.table.maximumHeight():
            # everything of the panel that is not the table, measured: the note that a read is under way,
            # the "Show more" button and the card's own edges count too, or the button ends up off screen
            chrome = max(chrome, self.sizeHint().height() - self.table.maximumHeight())
        fit = max(5, (self._room - chrome - hdr) // self.row_h) if self._room else VISIBLE
        h = hdr + min(n, fit) * self.row_h
        if self.table.height() != h:
            self.table.setFixedHeight(h)

    def _fit_cols(self, rows: list) -> None:
        """The follower-count and date columns are as wide as what they hold (a date is never cut to "01 Dec …",
        in any language), and the follower counts go away when TikTok gave none for any row on show, so the
        names and @usernames get that room. Measured from the rows on show, which are a few hundred at most."""
        hh = self.table.horizontalHeader()
        fm = self.table.fontMetrics()
        look = getattr(self.table, "_row_look", None)
        try:
            zone = look._zone_width() if look is not None else 0
        except RuntimeError:
            zone = 0
        pad = 22
        counts = [r[1][2] for r in rows if r[1][2]]
        self.table.setColumnHidden(2, bool(rows) and not counts)
        if counts:
            hh.resizeSection(2, max(hh.sectionSizeHint(2), max(fm.horizontalAdvance(t) for t in counts) + pad, 70))
        dates = {r[1][3] for r in rows}
        if dates:
            hh.resizeSection(3, max(hh.sectionSizeHint(3), max(fm.horizontalAdvance(t) for t in dates) + pad + zone, 110))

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
            # i18n: how many people of a follower list are kept on this PC, of how many TikTok says there are
            bits = [tr("{current} cached of {claimed}", current=i18n.fmt_int(c['current']), claimed=i18n.fmt_int(claimed))
                    if isinstance(claimed, int) else tr("{current} cached", current=i18n.fmt_int(c['current']))]
            if c["gone"]:
                bits.append(tr("{gone} no longer listed", gone=i18n.fmt_int(c['gone'])))
            # i18n: when the list was last read from TikTok: "read 5 min ago"
            bits.append(tr("read {ago}", ago=human_ago(time.time() - c['synced'])))
            text = " · ".join(bits)
        else:
            text = tr("Not read yet · cap {cap}", cap=i18n.fmt_int(cap))
        st = self.engine.relations_state(acc, self.kind) if acc else {"state": "waiting", "read": 0, "of": None, "next": 0, "last": 0}
        if st["state"] == "reading":
            read, total = i18n.fmt_int(st['read']), i18n.fmt_int(min(cap, st['of'])) if st["of"] else ""
            if self.kind == "followers":
                now = (tr("Reading the followers from TikTok now · {read} of {total} so far. The list below grows as pages arrive.",
                          read=read, total=total) if st["of"] else
                       tr("Reading the followers from TikTok now · {read} so far. The list below grows as pages arrive.", read=read))
            else:
                now = (tr("Reading the following list from TikTok now · {read} of {total} so far. The list below grows as pages arrive.",
                          read=read, total=total) if st["of"] else
                       tr("Reading the following list from TikTok now · {read} so far. The list below grows as pages arrive.", read=read))
            self.doing.say(now, True, st["read"], min(cap, st["of"]) if st["of"] else None)
        else:
            nxt = st.get("next") or 0
            waiting = next_read_text(nxt, time.time())
            self.doing.say({
                "off": tr("This list is not being read: it is switched off in Settings → Followers & following."),
                "hidden": tr("This account keeps this list private, so it cannot be read."),
                "paused": tr("Not syncing: monitoring is paused. Press Resume in the sidebar."),
                "offline": tr("Not syncing: TikTok cannot be reached. Check that the VPN is connected; it starts again by itself."),
                "limited": tr("Waiting: TikTok is limiting list reads. Next try at {time}.", time=time.strftime('%H:%M', time.localtime(nxt))),
                "queued": tr("Next in line: the account's other list is being read first."),
                "waiting": waiting,
            }[st["state"]], False)
        if self.summary.text() != text:
            self.summary.setText(text)
            self.summary.setToolTip(text + " · " + tr("keeps at most {cap} per list (Settings → Followers & following)", cap=i18n.fmt_int(cap)))
        # the rows only change when people were added or removed, not every time the list is re-read
        sig = (self.account_id, self.kind, gone, q, c["total"], c["current"], self._sort)
        if sig == self._sig and not force:
            return
        self._sig = sig
        self.model.set_last_header(tr("Gone since") if gone else tr("First seen"))
        rows = []
        if sig[:4] != self._paged_for:  # a different list, view or search starts again at 100
            self._paged_for, self._limit = sig[:4], SHOWN
        have = c["gone"] if gone else c["current"]
        sort = ("nickname", "handle", "followers", "when")[self._sort[0]] if self._sort else ""
        for r in self.db.relations(self.account_id, self.kind, q, self._limit, gone, sort, bool(self._sort and self._sort[1])):
            when = r["gone_ts"] if gone else r["first_seen"]
            rows.append((str(r["user_id"]), (flatten(r["nickname"] or ""), "@" + r["handle"] if r["handle"] else "",
                                             human_count(r["followers"]) if r["followers"] is not None else "",
                                             i18n.strftime("%d %b %Y", when or 0))))
        self.model.set_rows(rows)
        self._fit_cols(rows)
        left = max(0, have - len(rows)) if not q else (SHOWN if len(rows) >= self._limit else 0)
        self.more.setVisible(left > 0)
        self.more.setText(" " + (tr("Show {n} more", n=SHOWN) if q else
                                 tr("Show {n} more  ·  {left} not shown", n=SHOWN, left=i18n.fmt_int(left))))
        self.table.setVisible(bool(rows))
        self._fit_height(len(rows))
        self.empty.setVisible(not rows)
        if not rows:
            fresh = not (q or c["total"])
            hidden = fresh and self.db.one("SELECT 1 FROM meta WHERE key=?",
                                           (f"relations_hidden:{self.account_id}:{self.kind}",)) is not None
            if hidden:
                self.empty_title.setText(tr("This list is private"))
                self.empty_text.setText(
                    tr("@{handle} has set their followers list to private, so TikTok does not give it out. "
                       "It is checked again on each refresh.", handle=acc.get('handle', '')) if self.kind == "followers" else
                    tr("@{handle} has set their following list to private, so TikTok does not give it out. "
                       "It is checked again on each refresh.", handle=acc.get('handle', '')))
                return
            self.empty_title.setText(tr("Nothing cached yet") if fresh else tr("No matches"))
            self.empty_text.setText(tr("The list is read in the background, newest first. Press Sync now to start straight "
                                    "away.")
                                    if fresh else "")
