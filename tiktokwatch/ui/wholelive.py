"""The whole of one live, start to finish: the 'Whole live' tab of Replay.

The other Replay tabs follow the moment being played; this one never moves. It answers who gave
most, how gifting was spread, what was sent, who chatted, and how battles and games ended."""
from __future__ import annotations

from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QScrollArea, QVBoxLayout, QWidget

from .. import analytics
from .. import insights as ins
from ..logic import human_count
from .export import export_button
from .pages.insights import METRICS, fill, make_table, person
from .widgets import AreaChart, Card, CardHeader, EmptyState, Segmented, StatCard, TileLayout, flatten, label


def _pct(x) -> str:
    return f"{(x or 0) * 100:.0f}%"


class WholeLive(QScrollArea):
    """page: gives win, open_supporter and open_gifter. jump(pos): play that second of the live."""

    def __init__(self, page, b: dict, a: dict, events: list[dict], jump: Callable[[float], None]):
        super().__init__()
        self.page, self.win, self.a = page, page.win, a
        self.setWidgetResizable(True)
        self.setFrameShape(QScrollArea.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        rate = float(self.win.settings.get("insights.diamond_value"))
        sym = str(self.win.settings.get("insights.currency") or "$")
        s = analytics.live_summary({"start": b["start"], "end": a["end"], "key": b.get("key") or "", "events": events, "a": a},
                                   rate)
        self.summary = s
        t = s["totals"]
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setContentsMargins(0, 8, 6, 0)
        v.setSpacing(10)
        v.addWidget(label("The whole live, start to finish. These numbers do not move with the video. "
                          "Double-click a row to play that moment; right-click a list to export it.", "small", wrap=True))

        tiles = TileLayout(min_width=140, spacing=10, max_cols=4)
        peak = t["peak_viewers"] or b.get("peak_viewers") or 0
        for icon, cap, tone, val, note in (
                ("clock", "Time live", "accent", ins.clock(t["duration"]), ""),
                ("eye", "Peak viewers", "info", f"{peak:,}" if peak else "–",
                 f"avg {t['avg_viewers']:,.0f}" if t["avg_viewers"] else ""),
                ("users", "Total viewers", "info", human_count(t["total_viewers"]) if t["total_viewers"] else "–",
                 f"{t['people']:,} seen by name" if t["people"] else ""),
                ("sparkles", "Diamonds", "warning", f"{t['diamonds']:,}", f"{t['diamonds_per_hour']:,.0f} an hour"),
                ("trending-up", "Estimated value", "success", ins.money(t["diamonds"], rate, sym), f"at {sym}{rate:g} each"),
                ("gift", "Gifts", "warning", f"{t['gifts']:,}", f"avg {t['avg_gift']:,.0f} diamonds"),
                ("crown", "Gifters", "warning", f"{t['gifters']:,}",
                 f"{_pct(t['gifter_rate'])} of people seen" if t["people"] else ""),
                ("message", "Comments", "accent", f"{t['comments']:,}", f"{t['chatters']:,} people"),
                ("user-plus", "New follows", "live", f"{t['follows']:,}", f"{t['shares']:,} shares" if t["shares"] else ""),
                ("heart", "Likes", "live", human_count(t["likes"]) if t["likes"] else "–", "")):
            c = StatCard(icon, cap, tone)
            c.set(val, note)
            tiles.addWidget(c)
        v.addLayout(tiles)

        if s["takeaways"]:
            c = Card()
            c.add(CardHeader("What stands out", "sparkles", "Only what the numbers support"))
            c.add(label("\n".join("•  " + x for x in s["takeaways"]), "", wrap=True, sel=True))
            v.addWidget(c)

        gs = s["gifters"]
        c = Card()
        if gs:
            tb = make_table(["#", "Gifter", "Diamonds", "Share", "Gifts", "Biggest gift", "First gift"], stretch=1)
            tb.setProperty("exportName", "whole_live_top_gifters")
            tb.export_rows = lambda: (  # the file carries more than fits on screen
                ["#", "Name", "Username", "Diamonds", "Share", "Running share", "Gifts", "Biggest gift",
                 "Biggest gift diamonds", "First gift", "Last gift", "Comments"],
                [[r["rank"], r["nickname"], r["handle"], r["diamonds"], _pct(r["share"]), _pct(r["cum_share"]), r["gifts"],
                  (r.get("biggest_gift") or {}).get("gift", ""), (r.get("biggest_gift") or {}).get("diamonds", ""),
                  ins.clock(r["first"]), ins.clock(r["last"]), r["comments"]] for r in gs])
            c.add(CardHeader("Top gifters, whole live", "crown",
                             f"{len(gs):,} people gave {t['diamonds']:,} diamonds · double-click one to see their first gift",
                             [export_button(self.win, tb)]))
            c.add(tb)
            fill(tb, [[r["rank"], flatten(person(r)), f"{r['diamonds']:,}", _pct(r["share"]), r["gifts"],
                       (f"{r['biggest_gift']['gift']} · {int(r['biggest_gift']['diamonds']):,}" if r.get("biggest_gift") else "–"),
                       ins.clock(r["first"])] for r in gs],
                 people=gs, page=page, person_col=1, max_rows=14)
            tb.on_double(lambda r, _c: jump(gs[r]["first"]) if r < len(gs) else None)
        else:
            c.add(CardHeader("Top gifters, whole live", "crown"))
            c.add(EmptyState("gift", "No gifts in this live", "Gifts sent while the app was connected are listed here.",
                             compact=True))
        v.addWidget(c)

        if gs:
            conc = s["concentration"]
            c = Card()
            sz = make_table(["Gift size (diamonds)", "Gifts", "Diamonds", "Share"])
            sz.setProperty("exportName", "whole_live_gift_sizes")
            c.add(CardHeader("How gifting was spread", "chart",
                             f"Top gifter {_pct(conc['top1_share'])} · top 5 {_pct(conc['top5_share'])} · "
                             f"top 10 {_pct(conc['top10_share'])} of all diamonds", [export_button(self.win, sz)]))
            tm = s["timing"]
            bits = [f"First 10 minutes: {_pct(tm['first10_share'])} of the diamonds",
                    f"last 10 minutes: {_pct(tm['last10_share'])}"]
            if tm["battle_share"] is not None:
                bits.append(f"during battles: {_pct(tm['battle_share'])}")
            c.add(label(" · ".join(bits) + ".", "small", wrap=True))
            c.add(sz)
            from ..hostkit import SIZE_BUCKETS
            from . import drill as dr
            dr.rows_are_gift_sizes(sz, SIZE_BUCKETS)
            fill(sz, [[x["label"], x["gifts"], f"{int(x['diamonds']):,}", _pct(x["share"])] for x in s["size_buckets"]])
            v.addWidget(c)

            big = s["biggest_gifts"]
            c = Card()
            bt = make_table(["Time", "Gifter", "Gift", "Diamonds"], stretch=1)
            bt.setProperty("exportName", "whole_live_biggest_gifts")
            c.add(CardHeader("Biggest gifts", "sparkles", "Double-click one to play the moment", [export_button(self.win, bt)]))
            c.add(bt)
            fill(bt, [[ins.clock(x["pos"]), flatten(x.get("nickname") or "@" + (x.get("handle") or "")),
                       f"{x.get('gift')} ×{x.get('count', 1)}", f"{int(x['diamonds']):,}"] for x in big],
                 people=big, page=page, person_col=1, max_rows=10)
            bt.on_double(lambda r, _c: jump(big[r]["pos"]) if r < len(big) else None)
            v.addWidget(c)

            c = Card()
            gt = make_table(["Gift", "Sent", "Diamonds", "Share", "People"])
            gt.setProperty("exportName", "whole_live_gift_types")
            c.add(CardHeader("Gift types", "gift", f"{len(s['by_gift'])} different gifts", [export_button(self.win, gt)]))
            c.add(gt)
            dr.rows_are_gift_types(gt, [x["gift"] for x in s["by_gift"]])
            fill(gt, [[x["gift"], x["count"], f"{int(x['diamonds']):,}", _pct(x["share"]), x["senders"]] for x in s["by_gift"]],
                 max_rows=10)
            v.addWidget(c)

        c = Card()
        self.metric_sel = Segmented(METRICS, "diamonds" if gs else "comments")
        self.metric_sel.changed.connect(lambda _k: self._draw())
        c.add(CardHeader("Minute by minute", "activity", "", [self.metric_sel]))
        self.chart = AreaChart()
        self.chart.setMinimumHeight(160)
        self.chart.floor = 0
        c.add(self.chart)
        v.addWidget(c)

        bts = s["battles"]
        if bts:
            c = Card()
            won = sum(1 for x in bts if x["result"] == "won")
            lost = sum(1 for x in bts if x["result"] == "lost")
            tb2 = make_table(["Time", "Against", "Score", "Result", "Top supporter"], stretch=1)
            tb2.setProperty("exportName", "whole_live_battles")
            c.add(CardHeader("Battles", "sparkles", f"{len(bts)} in this live · {won} won · {lost} lost · double-click to play",
                             [export_button(self.win, tb2)]))
            c.add(tb2)

            def top(x: dict) -> str:
                mine = [sd for sd in x["sides"] if sd.get("mine")]
                tp = (mine[0].get("top") or []) if mine else []
                return f"{tp[0].get('nickname') or 'viewer'} · {tp[0]['score']:,}" if tp else "–"

            from . import drill as dr2
            dr2.rows_are_battles(tb2, bts)
            fill(tb2, [[ins.clock(x["start"] - b["start"]), flatten(x["opponent"] or "another host"),
                        f"{x['mine']:,} to {x['theirs']:,}", x["result"] or "–", top(x)] for x in bts], max_rows=8)
            tb2.on_double(lambda r, _c: jump(bts[r]["start"] - b["start"] + 5) if r < len(bts) else None)
            v.addWidget(c)

        games = s["games"]
        if games:
            c = Card()
            gm = make_table(["Started", "Winner", "Points", "Everyone, best first"], stretch=3)
            gm.setProperty("exportName", "whole_live_games")
            c.add(CardHeader("Games on screen", "sparkles", f"{len(games)} in this live · final points · double-click to play",
                             [export_button(self.win, gm)]))
            c.add(gm)

            def nm(r: dict) -> str:
                return flatten(r.get("nickname") or ("@" + r["handle"] if r.get("handle") else "Guest")) + (
                    " (host)" if r.get("host") else "")

            def standing(x: dict) -> list:
                rows = sorted(x.get("rows") or [], key=lambda r: -(r.get("score") or 0))
                return [ins.clock(x["start"] - b["start"]), nm(rows[0]) if rows else "–",
                        f"{rows[0].get('score', 0):,}" if rows else "", " | ".join(f"{nm(r)} {r.get('score', 0):,}" for r in rows)]

            fill(gm, [standing(x) for x in games], max_rows=8)
            gm.on_double(lambda r, _c: jump(games[r]["start"] - b["start"] + 5) if r < len(games) else None)
            v.addWidget(c)

        tc = s["chatters"]
        if tc:
            c = Card()
            ct = make_table(["#", "Viewer", "Comments"], stretch=1)
            ct.setProperty("exportName", "whole_live_top_chatters")
            c.add(CardHeader("Most active in chat", "message", f"{t['chatters']:,} people sent {t['comments']:,} comments",
                             [export_button(self.win, ct)]))
            c.add(ct)
            fill(ct, [[i, flatten(person(r)), r["comments"]] for i, r in enumerate(tc, 1)], people=tc, page=page,
                 person_col=1, max_rows=10)
            v.addWidget(c)

        hl = a.get("highlights") or []
        if hl:
            c = Card()
            ht = make_table(["Time", "Moment", "Detail"], stretch=2)
            ht.setProperty("exportName", "whole_live_highlights")
            c.add(CardHeader("Highlights", "sparkles", "Double-click one to play it", [export_button(self.win, ht)]))
            c.add(ht)
            from . import drill as dr3
            dr3.rows_are_moments(ht, hl)
            fill(ht, [[ins.clock(h["ts"] - a["start"]), h["label"], h["detail"]] for h in hl], max_rows=10)
            ht.on_double(lambda r, _c: jump(hl[r]["ts"] - b["start"]) if r < len(hl) else None)
            v.addWidget(c)
        v.addStretch(1)
        self.setWidget(inner)
        self._draw()

    def _draw(self) -> None:
        key = self.metric_sel.value()
        pts = [(x["t"], x[key]) for x in self.a["series"] if x[key] is not None]
        self.chart.empty_text = "No viewer counts were saved for this live" if key == "viewers" else "Nothing recorded"
        self.chart.set_points(pts if len(pts) > 1 else [], dict(METRICS)[key])
