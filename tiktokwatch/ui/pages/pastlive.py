"""One past live, opened from the Live page: Replay, Stats, Gifts and People.
Each tab is built the first time it is opened."""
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

TABS = [("replay", "Replay"), ("stats", "Stats"), ("gifts", "Gifts"), ("people", "People")]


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
        back = button("Past lives", "chevron-left", "", "Back to the list of this account's past lives")
        back.clicked.connect(on_back)
        bar.addWidget(back)
        end = time.time() if b["open"] else b["end"]
        title = label(time.strftime("%A %d %B %Y, %H:%M", time.localtime(b["start"]))
                      + f"  ·  {human_duration(end - b['start'])}", "h3")
        title.setMinimumHeight(34)
        bar.addWidget(title)
        self.tabs = Segmented(TABS, "replay")
        self.tabs.changed.connect(self.show_tab)
        bar.addWidget(self.tabs)
        v.addLayout(bar)
        self.stack = FitStack()
        v.addWidget(self.stack, 1)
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
        rate = float(self.page.settings.get("insights.diamond_value"))
        sym = str(self.page.settings.get("insights.currency") or "$")
        w, v = column()
        tiles = TileLayout(min_width=165, spacing=10, max_cols=3)
        peak = a.get("peak_viewers") or b.get("peak_viewers") or 0
        for icon, cap, tone, val, trend in (
                ("clock", "Time live", "accent", ins.clock(a["duration"]), ""),
                ("eye", "Peak viewers", "info", f"{peak:,}" if peak else "–",
                 f"avg {a['avg_viewers']:,.0f}" if a.get("avg_viewers") else ""),
                ("message", "Comments", "accent", f"{a['comments']:,}", f"{a['chatters']:,} people"),
                ("gift", "Diamonds", "warning", f"{a['diamonds']:,}", f"{a['gifts']:,} gifts · {a['gifters']:,} gifters"),
                ("trending-up", "Estimated earnings", "success", ins.money(a["diamonds"], rate, sym),
                 f"at {sym}{rate:g} per diamond"),
                ("user-plus", "New followers", "live", f"{a['follows']:,}", "")):
            c = StatCard(icon, cap, tone)
            c.set(val, trend)
            tiles.addWidget(c)
        v.addLayout(tiles)
        cc = Card()
        self.metric_sel = Segmented(METRICS, "comments")
        self.metric_sel.changed.connect(lambda _k: self._draw())
        cc.add(CardHeader("Minute by minute", "activity", "", [self.metric_sel]))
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
            bc.add(CardHeader("Battles", "sparkles", f"{len(bts)} in this live · {won} won · {lost} lost · "
                              "double-click one to watch it"))
            bt = make_table(["Time", "Against", "Score", "Result", "Top supporter"], stretch=1)

            def top(x: dict) -> str:
                mine = [s for s in x["sides"] if s.get("mine")]
                tp = (mine[0].get("top") or []) if mine else []
                return f"{tp[0].get('nickname') or 'viewer'} · {tp[0]['score']:,}" if tp else "–"

            from .. import drill as dr
            dr.rows_are_battles(bt, bts)
            fill(bt, [[ins.clock(x["start"] - a["start"]), x["opponent"] or "another host", f"{x['mine']:,} to {x['theirs']:,}",
                       x["result"] or "–", top(x)] for x in bts], max_rows=8)
            bt.on_double(lambda r, _c: self.jump(bts[r]["start"] - b["start"] + 5))
            bc.add(bt)
            v.addWidget(bc)
        from ...battle import final_scores
        games = final_scores(self.events)
        if games:
            gc = Card()
            gc.add(CardHeader("Games on screen", "sparkles", f"{len(games)} in this live · final points of everyone on screen · "
                              "double-click one to watch it"))
            gt = make_table(["Started", "Winner", "Points", "Everyone, best first"], stretch=3)

            def nm(r: dict) -> str:
                return (r.get("nickname") or ("@" + r["handle"] if r.get("handle") else "Guest")) + (" (host)" if r.get("host") else "")

            def standing(x: dict) -> list:
                rows = sorted(x.get("rows") or [], key=lambda r: -(r.get("score") or 0))
                return [ins.clock(x["start"] - a["start"]), nm(rows[0]) if rows else "–",
                        f"{rows[0].get('score', 0):,}" if rows else "", ",  ".join(f"{nm(r)} {r.get('score', 0):,}" for r in rows)]

            fill(gt, [standing(x) for x in games], max_rows=8)
            gt.on_double(lambda r, _c: self.jump(games[r]["start"] - b["start"] + 5))
            gc.add(gt)
            v.addWidget(gc)
        hl = a.get("highlights") or []
        if hl:
            hc = Card()
            hc.add(CardHeader("Highlights", "sparkles", "Double-click one to watch it in Replay"))
            t = make_table(["Time", "Moment", "Detail"], stretch=2)
            from .. import drill as dr2
            dr2.rows_are_moments(t, hl)
            fill(t, [[ins.clock(h["ts"] - a["start"]), h["label"], h["detail"]] for h in hl], max_rows=10)
            t.on_double(lambda r, _c: self.jump(hl[r]["ts"] - b["start"]))
            hc.add(t)
            v.addWidget(hc)
        v.addStretch(1)
        self._draw()
        return scrolling(w)

    def _draw(self) -> None:
        key = self.metric_sel.value()
        pts = [(s["t"], s[key]) for s in self.a["series"] if s[key] is not None]
        self.chart.empty_text = "No viewer counts were saved for this live" if key == "viewers" else "Nothing recorded"
        self.chart.set_points(pts if len(pts) > 1 else [], dict(METRICS)[key])

    def _build_gifts(self) -> QWidget:
        b = self.b
        end = time.time() if b["open"] else b["end"]
        one = {"start": b["start"], "end": end, "title": b.get("title") or "", "key": b["key"], "open": b["open"],
               "events": self.events, "a": self.a, "recordings": b.get("recordings", []), "handle": b.get("handle") or ""}
        g = hostkit.gift_analysis([one], float(self.page.settings.get("insights.diamond_value")), 5000)
        w, v = column()
        tg = g.get("top_gifters") or []
        if not tg:
            c = Card()
            c.add(EmptyState("gift", "No gifts in this live", "Gifts sent while the app was connected are listed here.",
                             compact=True))
            v.addWidget(c)
            v.addStretch(1)
            return scrolling(w)

        def pct(x) -> str:
            return f"{(x or 0) * 100:.0f}%"

        c1 = Card()
        c1.add(CardHeader("Top gifters", "gift", f"{len(tg)} people · right-click one to view their profile"))
        t1 = make_table(["Viewer", "Diamonds", "Share", "Gifts", "Biggest gift"])
        fill(t1, [[person(r), f"{int(r['diamonds']):,}", pct(r.get("share")), r.get("gifts", 0),
                   (f"{(r.get('biggest_gift') or {}).get('gift', '')} · {int((r.get('biggest_gift') or {}).get('diamonds') or 0):,}"
                    if r.get("biggest_gift") else "–")] for r in tg], people=tg, page=self.page, max_rows=12)
        c1.add(t1)
        v.addWidget(c1)
        big = g.get("biggest_gifts") or []
        if big:
            c2 = Card()
            c2.add(CardHeader("Biggest gifts", "sparkles", "Double-click one to watch the moment in Replay"))
            t2 = make_table(["Time", "Viewer", "Gift", "Diamonds"], stretch=1)
            fill(t2, [[ins.clock(r["ts"] - b["start"]), r.get("nickname") or "@" + (r.get("handle") or ""),
                       f"{r.get('gift')} ×{r.get('count', 1)}", f"{int(r['diamonds']):,}"] for r in big],
                 people=big, page=self.page, person_col=1, max_rows=10)
            t2.on_double(lambda r, _c: self.jump(big[r]["ts"] - b["start"]))
            c2.add(t2)
            v.addWidget(c2)
        c3 = Card()
        c3.add(CardHeader("Gift types", "list"))
        t3 = make_table(["Gift", "Sent", "Diamonds", "Share", "People"])
        from .. import drill as dr3
        dr3.rows_are_gift_types(t3, [r["gift"] for r in (g.get("by_gift") or [])[:40]])
        fill(t3, [[r["gift"], r["count"], f"{int(r['diamonds']):,}", pct(r.get("share")), r.get("senders", 0)]
                  for r in (g.get("by_gift") or [])[:40]], max_rows=10)
        c3.add(t3)
        v.addWidget(c3)
        v.addStretch(1)
        return scrolling(w)

    def _build_people(self) -> QWidget:
        a, b = self.a, self.b
        items = replay.build_timeline(self.events, b["start"])
        w, v = column()
        v.addWidget(label("Right-click anyone to view their profile, copy their username or start watching them.", "small"))
        from ... import analytics
        from .scorecards import AudiencePanel
        ac = Card()
        ac.add(CardHeader("Everyone seen in this live", "users", "Who was there and what each person did"))
        ap = AudiencePanel(self.page)
        has_summary = any(e.get("t") == "people" for e in self.events)
        ap.set_rows(analytics.audience(self.events),
                    "" if has_summary else "This live was saved before the app kept people who only watched or liked, "
                                           "so only those who chatted, gifted, followed or shared are listed.")
        ac.add(ap)
        v.addWidget(ac)
        c1 = Card()
        tc = a["top_chatters"]
        c1.add(CardHeader("Most active in chat", "message", f"{a['chatters']:,} people chatted"))
        t1 = make_table(["Viewer", "Comments"])
        fill(t1, [[person(r), r["comments"]] for r in tc], people=tc, page=self.page, max_rows=10)
        c1.add(t1)
        v.addWidget(c1)
        for kind, title, icon, empty in (("guest", "Guests on screen", "user-plus", "No guests joined on screen."),
                                         ("follow", "New followers during the live", "heart",
                                          "Nobody followed during this live.")):
            rows = [it for it in items if it["kind"] == kind]
            c = Card()
            c.add(CardHeader(title, icon, f"{len(rows)} · double-click to watch the moment" if rows else ""))
            if rows:
                t = make_table(["Time", "Viewer"], stretch=1)
                fill(t, [[replay.clock(it["pos"]), person(it["user"])] for it in rows],
                     people=[it["user"] for it in rows], page=self.page, person_col=1, max_rows=8)
                t.on_double(lambda r, _c, rows=rows: self.jump(rows[r]["pos"]))
                c.add(t)
            else:
                c.add(label(empty, "muted"))
            v.addWidget(c)
        v.addStretch(1)
        return scrolling(w)
