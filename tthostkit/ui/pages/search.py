"""Search: find any comment, gift, follow, guest or battle across every saved live, then jump
straight to that moment in Replay."""
from __future__ import annotations

import asyncio
import time

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QComboBox, QLineEdit, QSpinBox

from ... import hostdata, search
from ...logic import who
from ..people import as_person, person_menu
from ..widgets import add_account, Card, EmptyState, FlowLayout, SearchBox, Segmented, button, flatten, label
from .base import Page
from .insights import fill, make_table

KIND_TABS = [("all", "Everything"), ("comment", "Chat"), ("gift", "Gifts"), ("follow", "Follows"), ("guest", "Guests"),
             ("battle", "Battles")]
PERIODS = [("Any time", 0), ("Today", 1), ("Last 7 days", 7), ("Last 30 days", 30), ("Last 90 days", 90)]


class SearchPage(Page):
    found = Signal(int, object)

    def __init__(self, win):
        self.q = SearchBox("Words in a comment, a gift name or a person…")
        self.q.setMinimumWidth(320)
        self.export_btn = button("Export CSV", "download", "", "Save these results as a spreadsheet file")
        super().__init__(win, "Search", "Find anything said or sent in any saved live", [self.q, self.export_btn], scroll=False)
        self.export_btn.clicked.connect(self._export)
        self._req = 0
        self.rows: list[dict] = []
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._run)
        self.found.connect(self._show)

        bar = FlowLayout(spacing=10)
        self.kind = Segmented(KIND_TABS, "all")
        self.kind.changed.connect(lambda _k: self._soon(0))
        bar.addWidget(self.kind)
        self.acc = QComboBox()
        self.acc.setMinimumWidth(170)
        self.acc.setToolTip("Whose lives to search")
        self.acc.currentIndexChanged.connect(lambda _i: self._soon(0))
        bar.addWidget(self.acc)
        self.period = QComboBox()
        for text, days in PERIODS:
            self.period.addItem(text, days)
        self.period.setToolTip("How far back to look")
        self.period.currentIndexChanged.connect(lambda _i: self._soon(0))
        bar.addWidget(self.period)
        self.person = QLineEdit()
        self.person.setPlaceholderText("From: name or @username")
        self.person.setClearButtonEnabled(True)
        self.person.setMinimumWidth(190)
        self.person.setToolTip("Only show what this person said or sent")
        self.person.textChanged.connect(lambda _t: self._soon())
        bar.addWidget(self.person)
        self.min_d = QSpinBox()
        self.min_d.setRange(0, 1_000_000)
        self.min_d.setSingleStep(10)
        self.min_d.setPrefix("gifts of ")
        self.min_d.setSuffix(" diamonds or more")
        self.min_d.setSpecialValueText("any gift size")
        self.min_d.setToolTip("Only gifts worth at least this many diamonds (hides chat and follows when set)")
        self.min_d.valueChanged.connect(lambda _v: self._soon())
        bar.addWidget(self.min_d)
        clear = button("Clear", "x", "ghost", "Clear every filter")
        clear.clicked.connect(self._clear)
        bar.addWidget(clear)
        self.body.addLayout(bar)

        card = Card()
        self.summary = label("", "small", wrap=True)
        card.add(self.summary)
        self.table = make_table(["When", "Host", "Who", "What", "Diamonds"], stretch=3)
        self.table.on_double(lambda r, _c: self._replay(r))
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._menu)
        self.table.setToolTip("Double-click to watch the moment in Replay. Right-click for the person.")
        card.add(self.table, 1)
        self.empty = EmptyState("search", "Search your saved lives",
                                "Type a word, pick a kind or a person. Every comment, gift, follow, guest and battle the "
                                "app saved can be found here, then replayed at the exact moment.", compact=True)
        card.add(self.empty)
        self.body.addWidget(card, 1)
        self.q.textChanged.connect(lambda _t: self._soon())
        self._accs_sig = None

    # -- filters -------------------------------------------------------------------
    def set_person(self, text: str) -> None:
        self.person.setText(text)
        self._soon(0)

    def _clear(self) -> None:
        for w in (self.q, self.person):
            w.clear()
        self.min_d.setValue(0)
        self.kind.set("all")
        self.acc.setCurrentIndex(0)
        self.period.setCurrentIndex(0)
        self._soon(0)

    def _soon(self, ms: int = 300) -> None:
        self._timer.start(ms)

    def refresh(self) -> None:
        accs = self.db.accounts()
        sig = tuple((a["id"], a["handle"]) for a in accs)
        if sig != self._accs_sig:
            self._accs_sig = sig
            cur = self.acc.currentData()
            self.acc.blockSignals(True)
            self.acc.clear()
            add_account(self.acc, None)
            for a in accs:
                add_account(self.acc, a, who(a.get("nickname"), a["handle"]))
            i = self.acc.findData(cur)
            self.acc.setCurrentIndex(max(0, i))
            self.acc.blockSignals(False)
        if not self.rows and self._req == 0:
            self._soon(0)

    # -- searching (off the window's thread: reading many chat logs takes a moment) ------
    def _criteria(self) -> dict:
        days = self.period.currentData() or 0
        kind = self.kind.value()
        return {"text": self.q.text(), "kinds": None if kind == "all" else {kind}, "person": self.person.text(),
                "min_diamonds": int(self.min_d.value()),
                "since": (time.time() - days * 86400) if days else 0.0, "account": self.acc.currentData()}

    def _run(self) -> None:
        self._req += 1
        req, c = self._req, self._criteria()
        idle = not (c["text"].strip() or c["person"].strip() or c["min_diamonds"] or c["kinds"])
        self.summary.setText("Searching…")
        db = self.db

        def work() -> dict:
            bl = []
            for b in hostdata.grouped(db, c["account"]):
                end = time.time() if b["open"] else b["end"]
                if c["since"] and end < c["since"]:
                    continue
                _a, ev = hostdata.load_broadcast(b)
                bl.append({"account_id": b["account_id"], "handle": b["handle"], "key": b["key"], "start": b["start"],
                           "events": ev})
            res = search.find(bl, c["text"], c["kinds"], c["person"], c["min_diamonds"], c["since"])
            res["searched"] = len(bl)
            res["idle"] = idle
            return res

        async def go() -> None:
            try:
                res = await asyncio.get_running_loop().run_in_executor(None, work)
            except Exception as e:  # noqa: BLE001 - show the problem instead of an empty page
                res = {"rows": [], "error": f"{type(e).__name__}: {e}", "searched": 0, "idle": idle}
            try:
                self.found.emit(req, res)
            except RuntimeError:
                pass  # the page was rebuilt while the search ran

        self.engine.submit(go())

    def _show(self, req: int, res: dict) -> None:
        if req != self._req:
            return  # an older search finished late
        self.rows = res["rows"]
        if res.get("error"):
            self.summary.setText("Search failed: " + res["error"])
        elif not self.rows:
            self.summary.setText(f"Nothing found in {res['searched']} saved live{'s' if res['searched'] != 1 else ''}.")
        else:
            bits = [f"{len(self.rows):,} result{'s' if len(self.rows) != 1 else ''}", f"{res['people']:,} people",
                    f"{res['lives']:,} live{'s' if res['lives'] != 1 else ''}"]
            if res["diamonds"]:
                bits.append(f"{res['diamonds']:,} diamonds")
            kinds = dict(search.KINDS)
            bits.append(", ".join(f"{n:,} {kinds[k].lower()}" for k, n in sorted(res["by_kind"].items(), key=lambda x: -x[1])))
            self.summary.setText(" · ".join(bits) + ("  ·  newest first" if res.get("idle") else ""))
        fill(self.table, [[time.strftime("%d %b %Y %H:%M:%S", time.localtime(r["ts"])), "@" + r["host"],
                           flatten(r["user"].get("nickname") or ("@" + r["user"]["handle"] if r["user"].get("handle") else "–")),
                           flatten(search.what(r)), f"{r['diamonds']:,}" if r["diamonds"] else ""] for r in self.rows],
             fit=False, people=[r["user"] for r in self.rows], page=self, person_col=2)  # fit=False: it grows with the window
        self.table.setVisible(bool(self.rows))
        self.empty.setVisible(not self.rows and res.get("idle", False))
        self.export_btn.setEnabled(bool(self.rows))

    # -- acting on a result ------------------------------------------------------------------
    def open_supporter(self, user: dict) -> None:
        r = self._row_of(user)
        if r is None:
            return
        from ..dive import goto_insights
        goto_insights(self.win, r["account_id"], "supporters")
        self.win.page("insights").open_supporter(user)

    def open_gifter(self, user: dict) -> None:
        r = self._row_of(user)
        if r is not None:
            from ..gifter import open_gifter
            open_gifter(self.win, self.db.account(r["account_id"]), user)

    def _row_of(self, user: dict) -> dict | None:
        u = as_person(user) or {}
        return next((r for r in self.rows if (u.get("id") and r["user"].get("id") == u["id"]) or
                     (u.get("handle") and r["user"].get("handle") == u["handle"])), None)

    def _replay(self, row: int) -> None:
        if not (0 <= row < len(self.rows)):
            return
        r = self.rows[row]
        from ..dive import goto_live
        goto_live(self.win, r["account_id"], r["key"], "replay")
        pane = self.win.page("live").pane
        if pane is not None and pane.view is not None:
            pane.view.jump(r["pos"])

    def drill_scope(self) -> dict | None:
        """The account picked in the filter, or every watched account."""
        from ..drill import lives_of
        return lives_of(self.win, self.acc.currentData())

    def _menu(self, pos) -> None:
        row = self.table.src(self.table.rowAt(pos.y()))
        if not (0 <= row < len(self.rows)):
            return
        r = self.rows[row]
        u = r["user"]
        extra = [("Replay this moment", "play", lambda: self._replay(row))]
        name = ("@" + u["handle"]) if u.get("handle") else u.get("nickname", "")
        if name:
            extra.append(("Only this person", "search", lambda: self.set_person(name)))
        person_menu(self.win, self.table, u, self.table.viewport().mapToGlobal(pos), history=self.open_supporter,
                    extra=extra, gifter=self.open_gifter)

    def _export(self) -> None:
        if not self.rows:
            return
        folder = self.engine.dp.exports
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / f"search_{time.strftime('%Y-%m-%d_%H-%M-%S')}.csv"
        dest.write_text(search.to_csv(self.rows), encoding="utf-8-sig")  # BOM so Excel reads names right
        self.win.toast(f"Exported {len(self.rows):,} results to {dest.name}", "success")
        self.win.reveal(dest)
