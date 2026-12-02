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
from ..i18n import tr, ntr, N_
from .. import i18n

# i18n: how a battle ended for this host: won, lost, or a draw (nobody won)
BATTLE_RESULT = {"won": N_("won"), "lost": N_("lost"), "draw": N_("draw")}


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
        rate, sym = self.win.engine.money(self.win.db.account(b["account_id"]) if b.get("account_id") else None)
        s = analytics.live_summary({"start": b["start"], "end": a["end"], "key": b.get("key") or "", "events": events, "a": a},
                                   rate)
        self.summary = s
        t = s["totals"]
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setContentsMargins(0, 8, 6, 0)
        v.setSpacing(10)
        v.addWidget(label(tr("The whole live, start to finish. These numbers do not move with the video. "
                          "The arrow at the end of a row plays that moment. Right-click a list to export it."), "small", wrap=True))

        tiles = TileLayout(min_width=140, spacing=10, max_cols=4)
        peak = t["peak_viewers"] or b.get("peak_viewers") or 0
        for icon, cap, tone, val, note in (
                ("clock", tr("Time live"), "accent", ins.clock(t["duration"]), ""),
                ("eye", tr("Peak viewers"), "info", i18n.fmt_int(peak) if peak else "–",
                 tr("avg {n}", n=i18n.fmt_num(t["avg_viewers"], 0)) if t["avg_viewers"] else ""),  # i18n: avg = average
                ("users", tr("Total viewers"), "info", human_count(t["total_viewers"]) if t["total_viewers"] else "–",
                 tr("{people} seen by name", people=i18n.fmt_int(t["people"])) if t["people"] else ""),
                ("sparkles", tr("Diamonds"), "warning", i18n.fmt_int(t["diamonds"]),
                 tr("{n} an hour", n=i18n.fmt_num(t["diamonds_per_hour"], 0))),
                ("trending-up", tr("Estimated value"), "success", ins.money(t["diamonds"], rate, sym),
                 tr("at {sym}{rate} each", sym=sym, rate=f"{rate:g}")),  # i18n: the money one diamond is taken to be worth
                ("gift", tr("Gifts"), "warning", i18n.fmt_int(t["gifts"]), tr("avg {n} diamonds", n=i18n.fmt_num(t["avg_gift"], 0))),
                ("crown", tr("Gifters"), "warning", i18n.fmt_int(t["gifters"]),
                 tr("{pct} of people seen", pct=_pct(t['gifter_rate'])) if t["people"] else ""),
                ("message", tr("Comments"), "accent", i18n.fmt_int(t["comments"]), ntr("{n} person", "{n} people", int(t["chatters"]))),
                ("user-plus", tr("New follows"), "live", i18n.fmt_int(t["follows"]),
                 ntr("{n} share", "{n} shares", int(t["shares"])) if t["shares"] else ""),
                ("heart", tr("Likes"), "live", human_count(t["likes"]) if t["likes"] else "–", "")):
            c = StatCard(icon, cap, tone)
            c.set(val, note)
            tiles.addWidget(c)
        v.addLayout(tiles)

        if s["takeaways"]:
            c = Card()
            c.add(CardHeader(tr("What stands out"), "sparkles", tr("Only what the numbers support")))
            c.add(label("\n".join("•  " + x for x in s["takeaways"]), "", wrap=True, sel=True))
            v.addWidget(c)

        gs = s["gifters"]
        c = Card()
        if gs:
            tb = make_table(["#", tr("Gifter"), tr("Diamonds"), tr("Share"), tr("Gifts"), tr("Biggest gift"), tr("First gift")], stretch=1)
            tb.setProperty("exportName", "whole_live_top_gifters")
            tb.export_rows = lambda: (  # the file carries more than fits on screen
                ["#", tr("Name"), tr("Username"), tr("Diamonds"), tr("Share"), tr("Running share"), tr("Gifts"), tr("Biggest gift"),
                 tr("Biggest gift diamonds"), tr("First gift"), tr("Last gift"), tr("Comments")],
                [[r["rank"], r["nickname"], r["handle"], r["diamonds"], _pct(r["share"]), _pct(r["cum_share"]), r["gifts"],
                  (r.get("biggest_gift") or {}).get("gift", ""), (r.get("biggest_gift") or {}).get("diamonds", ""),
                  ins.clock(r["first"]), ins.clock(r["last"]), r["comments"]] for r in gs])
            c.add(CardHeader(tr("Top gifters, whole live"), "crown",
                             tr("{count} people gave {diamonds} diamonds · the arrow at the end of a row shows their first gift",
                                count=i18n.fmt_int(len(gs)), diamonds=i18n.fmt_int(t["diamonds"])),
                             [export_button(self.win, tb)]))
            c.add(tb)
            fill(tb, [[r["rank"], flatten(person(r)), i18n.fmt_int(r["diamonds"]), _pct(r["share"]), r["gifts"],
                       (f"{r['biggest_gift']['gift']} · {i18n.fmt_int(int(r['biggest_gift']['diamonds']))}" if r.get("biggest_gift") else "–"),
                       ins.clock(r["first"])] for r in gs],
                 people=gs, page=page, person_col=1, max_rows=14)
            tb.on_double(lambda r, _c: jump(gs[r]["first"]) if r < len(gs) else None)
        else:
            c.add(CardHeader(tr("Top gifters, whole live"), "crown"))
            c.add(EmptyState("gift", tr("No gifts in this live"), tr("Gifts sent while the app was connected are listed here."),
                             compact=True))
        v.addWidget(c)

        if gs:
            conc = s["concentration"]
            c = Card()
            sz = make_table([tr("Gift size (diamonds)"), tr("Gifts"), tr("Diamonds"), tr("Share")])
            sz.setProperty("exportName", "whole_live_gift_sizes")
            c.add(CardHeader(tr("How gifting was spread"), "chart",
                             tr("Top gifter {pct} · top 5 {pct2} · top 10 {pct3} of all diamonds", pct=_pct(conc['top1_share']), pct2=_pct(conc['top5_share']), pct3=_pct(conc['top10_share'])), [export_button(self.win, sz)]))
            tm = s["timing"]
            bits = [tr("First 10 minutes: {pct} of the diamonds", pct=_pct(tm['first10_share'])),
                    tr("last 10 minutes: {pct}", pct=_pct(tm['last10_share']))]
            if tm["battle_share"] is not None:
                bits.append(tr("during battles: {pct}", pct=_pct(tm['battle_share'])))
            c.add(label(" · ".join(bits) + ".", "small", wrap=True))
            c.add(sz)
            from ..hostkit import SIZE_BUCKETS
            from . import drill as dr
            dr.rows_are_gift_sizes(sz, SIZE_BUCKETS)
            fill(sz, [[x["label"], x["gifts"], i18n.fmt_int(int(x["diamonds"])), _pct(x["share"])] for x in s["size_buckets"]])
            v.addWidget(c)

            big = s["biggest_gifts"]
            c = Card()
            bt = make_table([tr("Time"), tr("Gifter"), tr("Gift"), tr("Diamonds")], stretch=1)
            bt.setProperty("exportName", "whole_live_biggest_gifts")
            c.add(CardHeader(tr("Biggest gifts"), "sparkles", tr("The arrow at the end of a row plays the moment"), [export_button(self.win, bt)]))
            c.add(bt)
            fill(bt, [[ins.clock(x["pos"]), flatten(x.get("nickname") or "@" + (x.get("handle") or "")),
                       f"{x.get('gift')} ×{x.get('count', 1)}", i18n.fmt_int(int(x["diamonds"]))] for x in big],
                 people=big, page=page, person_col=1, max_rows=10)
            bt.on_double(lambda r, _c: jump(big[r]["pos"]) if r < len(big) else None)
            v.addWidget(c)

            c = Card()
            gt = make_table([tr("Gift"), tr("Sent"), tr("Diamonds"), tr("Share"), tr("People")])
            gt.setProperty("exportName", "whole_live_gift_types")
            c.add(CardHeader(tr("Gift types"), "gift", tr("{count} different gifts", count=len(s['by_gift'])), [export_button(self.win, gt)]))
            c.add(gt)
            dr.rows_are_gift_types(gt, [x["gift"] for x in s["by_gift"]])
            fill(gt, [[x["gift"], x["count"], i18n.fmt_int(int(x["diamonds"])), _pct(x["share"]), x["senders"]] for x in s["by_gift"]],
                 max_rows=10)
            v.addWidget(c)

        c = Card()
        self.metric_sel = Segmented([(k, tr(n)) for k, n in METRICS], "diamonds" if gs else "comments")
        self.metric_sel.changed.connect(lambda _k: self._draw())
        c.add(CardHeader(tr("Minute by minute"), "activity", "", [self.metric_sel]))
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
            tb2 = make_table([tr("Time"), tr("Against"), tr("Score"), tr("Result"), tr("Top supporter")], stretch=1)
            tb2.setProperty("exportName", "whole_live_battles")
            c.add(CardHeader(tr("Battles"), "sparkles", tr("{count} in this live · {won} won · {lost} lost · the arrow at the end of a row plays it", count=len(bts), won=won, lost=lost),
                             [export_button(self.win, tb2)]))
            c.add(tb2)

            def top(x: dict) -> str:
                mine = [sd for sd in x["sides"] if sd.get("mine")]
                tp = (mine[0].get("top") or []) if mine else []
                return f"{tp[0].get('nickname') or tr('viewer')} · {i18n.fmt_int(tp[0]['score'])}" if tp else "–"

            from . import drill as dr2
            dr2.rows_are_battles(tb2, bts)
            fill(tb2, [[ins.clock(x["start"] - b["start"]), flatten(x["opponent"] or tr("another host")),
                        # i18n: the score of a battle: "1,200 to 800"
                        tr("{mine} to {theirs}", mine=i18n.fmt_int(x["mine"]), theirs=i18n.fmt_int(x["theirs"])),
                        tr(BATTLE_RESULT.get(x["result"], x["result"])) if x["result"] else "–", top(x)] for x in bts], max_rows=8)
            tb2.on_double(lambda r, _c: jump(bts[r]["start"] - b["start"] + 5) if r < len(bts) else None)
            v.addWidget(c)

        games = s["games"]
        if games:
            c = Card()
            gm = make_table([tr("Started"), tr("Winner"), tr("Points"), tr("Everyone, best first")], stretch=3)
            gm.setProperty("exportName", "whole_live_games")
            c.add(CardHeader(tr("Games on screen"), "sparkles", tr("{count} in this live · final points · the arrow at the end of a row plays it", count=len(games)),
                             [export_button(self.win, gm)]))
            c.add(gm)

            def nm(r: dict) -> str:
                name = flatten(r.get("nickname") or ("@" + r["handle"] if r.get("handle") else tr("Guest")))
                return tr("{name} (host)", name=name) if r.get("host") else name

            def standing(x: dict) -> list:
                rows = sorted(x.get("rows") or [], key=lambda r: -(r.get("score") or 0))
                return [ins.clock(x["start"] - b["start"]), nm(rows[0]) if rows else "–",
                        i18n.fmt_int(rows[0].get("score", 0)) if rows else "",
                        " | ".join(f"{nm(r)} {i18n.fmt_int(r.get('score', 0))}" for r in rows)]

            fill(gm, [standing(x) for x in games], max_rows=8)
            gm.on_double(lambda r, _c: jump(games[r]["start"] - b["start"] + 5) if r < len(games) else None)
            v.addWidget(c)

        tc = s["chatters"]
        if tc:
            c = Card()
            ct = make_table(["#", tr("Viewer"), tr("Comments")], stretch=1)
            ct.setProperty("exportName", "whole_live_top_chatters")
            c.add(CardHeader(tr("Most active in chat"), "message", tr("{chatters} people sent {comments} comments",
                                                                        chatters=i18n.fmt_int(t["chatters"]), comments=i18n.fmt_int(t["comments"])),
                             [export_button(self.win, ct)]))
            c.add(ct)
            fill(ct, [[i, flatten(person(r)), r["comments"]] for i, r in enumerate(tc, 1)], people=tc, page=page,
                 person_col=1, max_rows=10)
            v.addWidget(c)

        hl = a.get("highlights") or []
        if hl:
            c = Card()
            ht = make_table([tr("Time"), tr("Moment"), tr("Detail")], stretch=2)
            ht.setProperty("exportName", "whole_live_highlights")
            c.add(CardHeader(tr("Highlights"), "sparkles", tr("The arrow at the end of a row plays it"), [export_button(self.win, ht)]))
            c.add(ht)
            from . import drill as dr3
            dr3.rows_are_moments(ht, hl)
            fill(ht, [[ins.clock(h["ts"] - a["start"]), ins.label_of(h), ins.detail_of(h)] for h in hl], max_rows=10)
            ht.on_double(lambda r, _c: jump(hl[r]["ts"] - b["start"]) if r < len(hl) else None)
            v.addWidget(c)
        v.addStretch(1)
        self.setWidget(inner)
        self._draw()

    def _draw(self) -> None:
        key = self.metric_sel.value()
        pts = [(x["t"], x[key]) for x in self.a["series"] if x[key] is not None]
        self.chart.empty_text = tr("No viewer counts were saved for this live") if key == "viewers" else tr("Nothing recorded")
        self.chart.set_points(pts if len(pts) > 1 else [], tr(dict(METRICS)[key]))
