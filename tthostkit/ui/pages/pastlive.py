"""Past lives: the list of them (PastLives, built on the shared lives list) and one past live opened from it
(BroadcastView: Replay, Stats, Gifts and People, each tab built the first time it is opened)."""
from __future__ import annotations

import time

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QScrollArea, QVBoxLayout, QWidget

from ... import hostdata, hostkit, replay
from ... import insights as ins
from ...logic import human_duration
from ..widgets import (AreaChart, Card, CardHeader, EmptyState, FitStack, FlowLayout, Segmented, StatCard,
                       TileLayout, button, label)
from .insights import METRICS, fill, make_table, person
from ... import i18n
from ...i18n import tr, N_
from .. import rtl

TABS = [("replay", N_("Replay")), ("stats", N_("Stats")), ("gifts", N_("Gifts")), ("people", N_("People"))]   # shown with tr()
RESULTS = {"won": N_("won"), "lost": N_("lost"), "draw": N_("draw")}   # how a battle ended (battle.result_of), as shown


def scrolling(inner: QWidget) -> QScrollArea:
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    sa.setFrameShape(QScrollArea.NoFrame)
    sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
    sa.setWidget(inner)
    return sa


def column() -> tuple[QWidget, QVBoxLayout]:
    w = QWidget()
    v = QVBoxLayout(w)
    v.setContentsMargins(0, 0, 6, 0)
    v.setSpacing(10)
    return w, v


class BroadcastView(QWidget):
    def __init__(self, page, acc: dict, b: dict, on_back):
        super().__init__()
        self.page, self.win, self.acc, self.b = page, page.win, acc, b
        self.a, self.events = hostdata.load_broadcast(b)
        self.built: dict[str, QWidget] = {}
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(12)
        bar = FlowLayout(spacing=10)
        back = button(tr("Past lives"), rtl.icon_name("chevron-left"), "", tr("Back to the list of this account's past lives"))
        back.clicked.connect(on_back)
        bar.addWidget(back)
        end = time.time() if b["open"] else b["end"]
        title = label(i18n.fmt_date(b["start"], "long_datetime") + f"  ·  {human_duration(end - b['start'])}", "h3")
        title.setMinimumHeight(34)
        bar.addWidget(title)
        self.tabs = Segmented([(k, tr(t)) for k, t in TABS], "replay")
        self.tabs.changed.connect(self.show_tab)
        bar.addWidget(self.tabs)
        from ..share import report_button
        bar.addWidget(report_button(self.win, acc, b))  # the report of this live, to send to the host
        v.addLayout(bar)
        self.stack = FitStack()
        v.addWidget(self.stack.fitted(), 1)
        self.show_tab("replay")

    def show_tab(self, key: str) -> None:
        if key not in self.built:
            w = getattr(self, f"_build_{key}")()
            self.built[key] = w
            self.stack.addWidget(w)
        self.tabs.set(key)
        self.stack.setCurrentWidget(self.built[key])

    def jump(self, pos: float) -> None:
        """Show this second of the live in Replay."""
        self.show_tab("replay")
        self.replay.seek(max(0.0, pos - 5))

    def drill_scope(self) -> dict:
        from ..drill import one_live
        return one_live(self.b, self.events, lambda ts: self.jump(ts - self.b["start"]))

    def shutdown(self) -> None:
        if "replay" in self.built:
            self.replay.shutdown()

    # -- tabs --------------------------------------------------------------------
    def _build_replay(self) -> QWidget:
        from ..replay import ReplayPanel
        self.replay = ReplayPanel(self.win, self.b, header=False)
        return self.replay

    def _build_stats(self) -> QWidget:
        a, b = self.a, self.b
        rate, sym = self.page.engine.money(self.acc)
        w, v = column()
        tiles = TileLayout(min_width=165, spacing=10, max_cols=3)
        peak = a.get("peak_viewers") or b.get("peak_viewers") or 0
        for icon, cap, tone, val, trend in (
                ("clock", tr("Time live"), "accent", ins.clock(a["duration"]), ""),
                ("eye", tr("Peak viewers"), "info", i18n.fmt_int(peak) if peak else "–",
                 tr("avg {n}", n=i18n.fmt_int(a["avg_viewers"])) if a.get("avg_viewers") else ""),   # i18n: the average number of viewers
                ("message", tr("Comments"), "accent", i18n.fmt_int(a["comments"]), tr("{n} people", n=i18n.fmt_int(a["chatters"]))),
                ("gift", tr("Diamonds"), "warning", i18n.fmt_int(a["diamonds"]),
                 tr("{gifts} gifts · {gifters} gifters", gifts=i18n.fmt_int(a["gifts"]), gifters=i18n.fmt_int(a["gifters"]))),
                ("trending-up", tr("Estimated earnings"), "success", ins.money(a["diamonds"], rate, sym),
                 tr("at {price} per diamond", price=f"{sym}{rate:g}")),   # i18n: {price} is money with its sign: $0.005
                ("user-plus", tr("New followers"), "live", i18n.fmt_int(a["follows"]), "")):
            c = StatCard(icon, cap, tone)
            c.set(val, trend)
            tiles.addWidget(c)
        v.addLayout(tiles)
        cc = Card()
        self.metric_sel = Segmented([(k, tr(t)) for k, t in METRICS], "comments")
        self.metric_sel.changed.connect(lambda _k: self._draw())
        cc.add(CardHeader(tr("Minute by minute"), "activity", "", [self.metric_sel]))
        self.chart = AreaChart()
        self.chart.setMinimumHeight(170)
        self.chart.floor = 0
        cc.add(self.chart)
        v.addWidget(cc)
        from ...battle import battles_from_events
        bts = battles_from_events(self.events)
        if bts:
            bc = Card()
            won = sum(1 for x in bts if x["result"] == "won")
            lost = sum(1 for x in bts if x["result"] == "lost")
            bc.add(CardHeader(tr("Battles"), "sparkles", tr("{count} in this live · {won} won · {lost} lost · the arrow at the end of a row plays it", count=len(bts), won=won, lost=lost)))
            bt = make_table([tr("Time"), tr("Against"), tr("Score"), tr("Result"), tr("Top supporter")], stretch=1)

            def top(x: dict) -> str:
                mine = [s for s in x["sides"] if s.get("mine")]
                tp = (mine[0].get("top") or []) if mine else []
                return f"{tp[0].get('nickname') or tr('viewer')} · {i18n.fmt_int(tp[0]['score'])}" if tp else "–"

            from .. import drill as dr
            dr.rows_are_battles(bt, bts)
            # i18n: the score of a battle: ours to theirs
            fill(bt, [[ins.clock(x["start"] - a["start"]), x["opponent"] or tr("another host"),
                       tr("{mine} to {theirs}", mine=i18n.fmt_int(x["mine"]), theirs=i18n.fmt_int(x["theirs"])),
                       tr(RESULTS.get(x["result"], x["result"])) or "–", top(x)] for x in bts], max_rows=8)
            bt.on_double(lambda r, _c: self.jump(bts[r]["start"] - b["start"] + 5))
            bc.add(bt)
            v.addWidget(bc)
        from ...battle import final_scores
        games = final_scores(self.events)
        if games:
            gc = Card()
            gc.add(CardHeader(tr("Games on screen"), "sparkles", tr("{count} in this live · final points of everyone on screen · the arrow at the end of a row plays it", count=len(games))))
            gt = make_table([tr("Started"), tr("Winner"), tr("Points"), tr("Everyone, best first")], stretch=3)

            def nm(r: dict) -> str:
                name = r.get("nickname") or ("@" + r["handle"] if r.get("handle") else tr("Guest"))
                return tr("{name} (host)", name=name) if r.get("host") else name

            def standing(x: dict) -> list:
                rows = sorted(x.get("rows") or [], key=lambda r: -(r.get("score") or 0))
                return [ins.clock(x["start"] - a["start"]), nm(rows[0]) if rows else "–",
                        i18n.fmt_int(rows[0].get("score", 0)) if rows else "", ",  ".join(f"{nm(r)} {i18n.fmt_int(r.get('score', 0))}" for r in rows)]

            fill(gt, [standing(x) for x in games], max_rows=8)
            gt.on_double(lambda r, _c: self.jump(games[r]["start"] - b["start"] + 5))
            gc.add(gt)
            v.addWidget(gc)
        hl = a.get("highlights") or []
        if hl:
            hc = Card()
            hc.add(CardHeader(tr("Highlights"), "sparkles", tr("The arrow at the end of a row plays it in Replay")))
            t = make_table([tr("Time"), tr("Moment"), tr("Detail")], stretch=2)
            from .. import drill as dr2
            dr2.rows_are_moments(t, hl)
            fill(t, [[ins.clock(h["ts"] - a["start"]), ins.label_of(h), ins.detail_of(h)] for h in hl], max_rows=10)
            t.on_double(lambda r, _c: self.jump(hl[r]["ts"] - b["start"]))
            hc.add(t)
            v.addWidget(hc)
        v.addStretch(1)
        self._draw()
        return scrolling(w)

    def _draw(self) -> None:
        key = self.metric_sel.value()
        pts = [(s["t"], s[key]) for s in self.a["series"] if s[key] is not None]
        self.chart.empty_text = tr("No viewer counts were saved for this live") if key == "viewers" else tr("Nothing recorded")
        self.chart.set_points(pts if len(pts) > 1 else [], tr(dict(METRICS)[key]))

    def _build_gifts(self) -> QWidget:
        b = self.b
        end = time.time() if b["open"] else b["end"]
        one = {"start": b["start"], "end": end, "title": b.get("title") or "", "key": b["key"], "open": b["open"],
               "events": self.events, "a": self.a, "recordings": b.get("recordings", []), "handle": b.get("handle") or ""}
        g = hostkit.gift_analysis([one], self.page.engine.money(self.acc)[0], 5000)
        w, v = column()
        tg = g.get("top_gifters") or []
        if not tg:
            c = Card()
            c.add(EmptyState("gift", tr("No gifts in this live"), tr("Gifts sent while the app was connected are listed here."),
                             compact=True))
            v.addWidget(c)
            v.addStretch(1)
            return scrolling(w)

        def pct(x) -> str:
            return f"{(x or 0) * 100:.0f}%"

        c1 = Card()
        c1.add(CardHeader(tr("Top gifters"), "gift", tr("{count} people · the three dots at the end of a row open their profile", count=len(tg))))
        t1 = make_table([tr("Viewer"), tr("Diamonds"), tr("Share", ctx="part"), tr("Gifts"), tr("Biggest gift")])
        fill(t1, [[person(r), i18n.fmt_int(int(r['diamonds'])), pct(r.get("share")), r.get("gifts", 0),
                   (f"{(r.get('biggest_gift') or {}).get('gift', '')} · {i18n.fmt_int(int((r.get('biggest_gift') or {}).get('diamonds') or 0))}"
                    if r.get("biggest_gift") else "–")] for r in tg], people=tg, page=self.page, max_rows=12)
        c1.add(t1)
        v.addWidget(c1)
        big = g.get("biggest_gifts") or []
        if big:
            c2 = Card()
            c2.add(CardHeader(tr("Biggest gifts"), "sparkles", tr("The arrow at the end of a row plays the moment in Replay")))
            t2 = make_table([tr("Time"), tr("Viewer"), tr("Gift"), tr("Diamonds")], stretch=1)
            fill(t2, [[ins.clock(r["ts"] - b["start"]), r.get("nickname") or "@" + (r.get("handle") or ""),
                       f"{r.get('gift')} ×{r.get('count', 1)}", i18n.fmt_int(int(r['diamonds']))] for r in big],
                 people=big, page=self.page, person_col=1, max_rows=10)
            t2.on_double(lambda r, _c: self.jump(big[r]["ts"] - b["start"]))
            c2.add(t2)
            v.addWidget(c2)
        c3 = Card()
        c3.add(CardHeader(tr("Gift types"), "list"))
        t3 = make_table([tr("Gift"), tr("Sent"), tr("Diamonds"), tr("Share", ctx="part"), tr("People")])
        from .. import drill as dr3
        dr3.rows_are_gift_types(t3, [r["gift"] for r in (g.get("by_gift") or [])[:40]])
        fill(t3, [[r["gift"], r["count"], i18n.fmt_int(int(r['diamonds'])), pct(r.get("share")), r.get("senders", 0)]
                  for r in (g.get("by_gift") or [])[:40]], max_rows=10)
        c3.add(t3)
        v.addWidget(c3)
        v.addStretch(1)
        return scrolling(w)

    def _build_people(self) -> QWidget:
        a, b = self.a, self.b
        items = replay.build_timeline(self.events, b["start"])
        w, v = column()
        v.addWidget(label(tr("The three dots at the end of a row open that person's profile, copy their username or start watching them."), "small"))
        from ... import analytics
        from .scorecards import AudiencePanel
        ac = Card()
        ac.add(CardHeader(tr("Everyone seen in this live"), "users", tr("Who was there and what each person did")))
        ap = AudiencePanel(self.page)
        has_summary = any(e.get("t") == "people" for e in self.events)
        ap.set_rows(analytics.audience(self.events),
                    "" if has_summary else tr("This live was saved before the app kept people who only watched or liked, "
                                           "so only those who chatted, gifted, followed or shared are listed."))
        ac.add(ap)
        v.addWidget(ac)
        c1 = Card()
        tc = a["top_chatters"]
        c1.add(CardHeader(tr("Most active in chat"), "message", tr("{n} people chatted", n=i18n.fmt_int(a['chatters']))))
        t1 = make_table([tr("Viewer"), tr("Comments")])
        fill(t1, [[person(r), r["comments"]] for r in tc], people=tc, page=self.page, max_rows=10)
        c1.add(t1)
        v.addWidget(c1)
        for kind, title, icon, empty in (("guest", tr("Guests on screen"), "user-plus", tr("No guests joined on screen.")),
                                         ("follow", tr("New followers during the live"), "heart",
                                          tr("Nobody followed during this live."))):
            rows = [it for it in items if it["kind"] == kind]
            c = Card()
            c.add(CardHeader(title, icon, tr("{count} · the arrow at the end of a row plays the moment", count=len(rows)) if rows else ""))
            if rows:
                t = make_table([tr("Time"), tr("Viewer")], stretch=1)
                fill(t, [[replay.clock(it["pos"]), person(it["user"])] for it in rows],
                     people=[it["user"] for it in rows], page=self.page, person_col=1, max_rows=8)
                t.on_double(lambda r, _c, rows=rows: self.jump(rows[r]["pos"]))
                c.add(t)
            else:
                c.add(label(empty, "muted"))
            v.addWidget(c)
        v.addStretch(1)
        return scrolling(w)


class PastLives(QWidget):
    """The single home of past lives: the shared lives list (ui/liveslist.py) and, when a live is opened from
    it, that live's view (BroadcastView) in its place, with a way back to the list.

    page: any page of the app (gives win, db and engine, and the person menus of BroadcastView's tables)
    acc:  one account's lives (its row from the database); None lists every account's, with an account filter

    open_broadcast(b, tab) opens a live (a dict of insights.group_broadcasts) on "replay", "stats", "gifts" or
    "people"; open_key(key, tab) does the same by the live's key; back() returns to the list; refresh() reads
    the saved lives again; shutdown() stops the replay and the list's helper thread. `view` is the open
    BroadcastView or None; `lives` is the LivesList."""

    def __init__(self, page, acc: dict | None = None, title: str | None = None):
        super().__init__()
        from ..liveslist import LivesList
        self.page, self.win, self.acc = page, page.win, acc
        self.view: BroadcastView | None = None
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        self.stack = FitStack()
        v.addWidget(self.stack.fitted(), 1)
        self.lives = LivesList(self.win, acc["id"] if acc else None, title=tr("Past lives") if title is None else title, on_open=self.open_broadcast)   # a title that is given is given translated
        self.stack.addWidget(self.lives)
        self.lives.refresh()

    def refresh(self) -> None:
        self.lives.refresh()

    def open_key(self, key: str, tab: str = "replay") -> bool:
        b = next((x for x in self.lives.model.lives if x["key"] == key), None)
        if b is None:
            return False
        self.open_broadcast(b, tab)
        return True

    def open_broadcast(self, b: dict, tab: str = "replay") -> None:
        self._drop_view()
        acc = self.acc or self.page.db.account(b.get("account_id")) or {"id": b.get("account_id"), "handle": b.get("handle") or ""}
        self.view = BroadcastView(self.page, acc, b, self.back)
        self.stack.addWidget(self.view)
        self.stack.setCurrentWidget(self.view)
        if tab != "replay":
            self.view.show_tab(tab)

    def back(self) -> None:
        self._drop_view()
        self.lives.refresh()
        self.stack.setCurrentWidget(self.lives)

    def drill_scope(self) -> dict | None:
        return self.view.drill_scope() if self.view is not None else None

    def _drop_view(self) -> None:
        v, self.view = self.view, None
        if v is not None:
            v.shutdown()
            self.stack.removeWidget(v)
            v.deleteLater()

    def shutdown(self) -> None:
        self._drop_view()
        self.lives.stop()
