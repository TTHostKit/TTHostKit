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
from ... import i18n
from ...i18n import N_, ntr, tr

# Marked for translation here, translated where they are drawn: tr(text). The keys stay as they are.
KIND_TABS = [("all", N_("Everything")), ("comment", N_("Chat")), ("gift", N_("Gifts")), ("follow", N_("Follows")),
             ("guest", N_("Guests")), ("battle", N_("Battles"))]
PERIODS = [(N_("Any time"), 0), (N_("Today"), 1), (N_("Last 7 days"), 7), (N_("Last 30 days"), 30), (N_("Last 90 days"), 90)]
# i18n: pieces of the line over the results, how many of each kind were found: "12 chat, 3 gifts, 1 follows"
KIND_COUNT = {"comment": N_("{n} chat"), "gift": N_("{n} gifts"), "follow": N_("{n} follows"), "guest": N_("{n} guests"),
              "battle": N_("{n} battles")}


class SearchPage(Page):
    found = Signal(int, object)

    def __init__(self, win):
        self.q = SearchBox(tr("Words in a comment, a gift name or a person…"))
        self.q.setMinimumWidth(320)
        self.export_btn = button(tr("Export CSV"), "download", "", tr("Save these results as a spreadsheet file"))
        super().__init__(win, tr("Search"), tr("Find anything said or sent in any saved live"), [self.q, self.export_btn], scroll=False)
        self.export_btn.clicked.connect(self._export)
        self._req = 0
        self.rows: list[dict] = []
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._run)
        self.found.connect(self._show)

        bar = FlowLayout(spacing=10)
        self.kind = Segmented([(k, tr(n)) for k, n in KIND_TABS], "all")
        self.kind.changed.connect(lambda _k: self._soon(0))
        bar.addWidget(self.kind)
        self.acc = QComboBox()
        self.acc.setMinimumWidth(150)
        self.acc.setMaximumWidth(230)
        self.acc.setToolTip(tr("Whose lives to search"))
        self.acc.currentIndexChanged.connect(lambda _i: self._soon(0))
        self.pick_sets_focus(self.acc)
        self.acc.hide()  # one account picker in the app: the switch at the top (MainWindow.set_focus); this box only follows it
        bar.addWidget(self.acc)
        self.period = QComboBox()
        for text, days in PERIODS:
            self.period.addItem(tr(text), days)
        self.period.setToolTip(tr("How far back to look"))
        self.period.currentIndexChanged.connect(lambda _i: self._soon(0))
        bar.addWidget(self.period)
        self.person = QLineEdit()
        self.person.setPlaceholderText(tr("From: name or @username"))
        self.person.setClearButtonEnabled(True)
        self.person.setMinimumWidth(170)
        self.person.setMaximumWidth(240)
        self.person.setToolTip(tr("Only show what this person said or sent"))
        self.person.textChanged.connect(lambda _t: self._soon())
        bar.addWidget(self.person)
        self.min_d = QSpinBox()
        self.min_d.setRange(0, 1_000_000)
        self.min_d.setSingleStep(10)
        # short words: the box used to be so wide it took a line of its own. One sentence for the translator;
        # what stands before and after the number becomes the box's prefix and suffix.
        # i18n: a number box, "Gifts from 500 diamonds": only gifts worth at least that much. Keep it short.
        before, _n, after = tr("Gifts from {n} diamonds", n="{n}").partition("{n}")
        self.min_d.setPrefix(before)
        self.min_d.setSuffix(after)
        self.min_d.setSpecialValueText(tr("Any gift size"))
        fm = self.min_d.fontMetrics()   # as wide as its longest text in this language needs
        self.min_d.setFixedWidth(max(150, fm.horizontalAdvance(before + "100,000" + after) + 44,
                                     fm.horizontalAdvance(tr("Any gift size")) + 44))
        self.min_d.setToolTip(tr("Only gifts worth at least this many diamonds (hides chat and follows when set)"))
        self.min_d.valueChanged.connect(lambda _v: self._soon())
        bar.addWidget(self.min_d)
        clear = button(tr("Clear"), "x", "ghost", tr("Clear every filter"))
        clear.clicked.connect(self._clear)
        bar.addWidget(clear)
        self.body.addLayout(bar)

        card = Card()
        self.summary = label("", "small", wrap=True)
        card.add(self.summary)
        self.table = make_table([tr("When"), tr("Host"), tr("Who"), tr("What"), tr("Diamonds")], stretch=3)
        self.table.on_double(lambda r, _c: self._replay(r))
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._menu)
        self.table.setToolTip(tr("Press › at the end of a row (or double-click it) to watch the moment in Replay. "
                              "⋯ or a right-click is about the person."))
        self.table.setAccessibleName(tr("Search results"))
        # the app's row look: a result shows what it can do (› plays the moment, ⋯ opens the person's menu)
        from ..tablelook import row_look
        row_look(self.table, primary_tip=tr("Watch this moment in Replay (Enter, or double-click the row)"),
                 menu_tip=tr("Replay the moment, show only this person, their profile and history (the same menu as a right-click)"))
        card.add(self.table, 1)
        self.table.setVisible(False)   # until there is a result: the card holds one thing at a time, so none is squeezed
        self.empty = EmptyState("search", tr("Search your saved lives"),
                                tr("Type a word, pick a kind or a person. Every comment, gift, follow, guest and battle the "
                                "app saved can be found here, then replayed at the exact moment."), compact=True)
        card.add(self.empty, 1)
        again = button(tr("Clear every filter"), "x", "", tr("Start again with no word, kind, person or gift size"))
        again.setAccessibleName(tr("Clear every filter"))
        again.clicked.connect(self._clear)
        self.none = EmptyState("search", tr("Nothing found"),
                               tr("No saved comment, gift, follow, guest or battle fits these words and filters. Try fewer "
                               "words, another kind, or a longer period."), again, compact=True)
        self.none.setVisible(False)
        from ..lenssummary import roomy
        roomy(self.empty)
        roomy(self.none)
        card.add(self.none, 1)
        for w_, name_ in ((self.q, tr("Search words")), (self.acc, tr("Account")), (self.period, tr("Period")), (self.person, tr("Person")),
                          (self.min_d, tr("Smallest gift"))):
            w_.setAccessibleName(name_)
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
        if self.follow_focus(self.acc):
            self._soon(0)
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
        self.summary.setText(tr("Searching…"))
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

        self._searching = True
        if self.engine.loop.is_running():
            self.engine.submit(go())
        else:   # monitoring was never started (the app opened only to look at its screens): the search still answers
            import threading
            threading.Thread(target=lambda: asyncio.run(go()), name="search", daemon=True).start()

    def _show(self, req: int, res: dict) -> None:
        if req != self._req:
            return  # an older search finished late
        self._searching = False
        self.rows = res["rows"]
        if res.get("error"):
            self.summary.setText(tr("Search failed: {error}", error=res["error"]))
        elif not self.rows:
            self.summary.setText(ntr("Nothing found in {n} saved live.", "Nothing found in {n} saved lives.",
                                     res['searched'], n=res['searched']))
        else:
            bits = [ntr("{n} result", "{n} results", len(self.rows)), tr("{n} people", n=i18n.fmt_int(res['people'])),
                    ntr("{n} live", "{n} lives", res['lives'])]
            if res["diamonds"]:
                bits.append(tr("{n} diamonds", n=i18n.fmt_int(res['diamonds'])))
            kinds = dict(search.KINDS)
            bits.append(", ".join(tr(KIND_COUNT[k], n=i18n.fmt_int(n)) if k in KIND_COUNT else
                                  f"{i18n.fmt_int(n)} {tr(kinds[k]).lower()}"
                                  for k, n in sorted(res["by_kind"].items(), key=lambda x: -x[1])))
            # i18n: at the end of the line over the results, when nothing was asked for: the latest are shown first
            self.summary.setText(" · ".join(bits) + ("  ·  " + tr("newest first") if res.get("idle") else ""))
        fill(self.table, [[i18n.strftime("%d %b %Y %H:%M:%S", r["ts"]), "@" + r["host"],
                           flatten(r["user"].get("nickname") or ("@" + r["user"]["handle"] if r["user"].get("handle") else "–")),
                           flatten(search.what(r)), i18n.fmt_int(r['diamonds']) if r["diamonds"] else ""] for r in self.rows],
             fit=False, people=[r["user"] for r in self.rows], page=self, person_col=2)  # fit=False: it grows with the window
        self.table.setVisible(bool(self.rows))
        self.empty.setVisible(not self.rows and res.get("idle", False) and not res.get("error"))
        self.none.setVisible(not self.rows and not res.get("idle", False) and not res.get("error"))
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
        extra = [(tr("Replay this moment"), "play", lambda: self._replay(row))]
        name = ("@" + u["handle"]) if u.get("handle") else u.get("nickname", "")
        if name:
            extra.append((tr("Only this person"), "search", lambda: self.set_person(name)))
        person_menu(self.win, self.table, u, self.table.viewport().mapToGlobal(pos), history=self.open_supporter,
                    extra=extra, gifter=self.open_gifter)

    def _export(self) -> None:
        if not self.rows:
            return
        folder = self.engine.dp.exports
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / f"search_{time.strftime('%Y-%m-%d_%H-%M-%S')}.csv"
        dest.write_text(search.to_csv(self.rows), encoding="utf-8-sig")  # BOM so Excel reads names right
        self.win.toast(tr("Exported {count} results to {name}", count=i18n.fmt_int(len(self.rows)), name=dest.name), "success")
        self.win.reveal(dest)
