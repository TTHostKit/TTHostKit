"""Insights panels built on analytics.py: the host Scorecard and the Gifters board."""
from __future__ import annotations

import time

from PySide6.QtWidgets import QComboBox, QVBoxLayout, QWidget

from ... import analytics, gifters
from ... import insights as ins
from ...logic import human_ago
from ..widgets import (AreaChart, Card, CardHeader, FlowLayout, SearchBox, Segmented, StatCard, TileLayout, flatten,
                       label, reflow_row)
from .hosttools import Panel, pct
from .insights import fill, make_table, person

HOST_METRICS = [("diamonds", "Diamonds"), ("peak", "Peak viewers"), ("avg_viewers", "Average viewers"),
                ("comments", "Comments"), ("follows", "New followers"), ("people", "People seen"),
                ("diamonds_per_hour", "Diamonds per hour"), ("comments_per_viewer_hour", "Chat per viewer"),
                ("gift_conversion", "Share who gift")]
SEG_TABS = [("all", "Everyone")] + [(k, n) for k, n, _d in gifters.SEGMENTS]
TREND = {"rising": "Rising", "fading": "Fading", "steady": "Steady", "new": "New"}


def change_text(v: float | None) -> str:
    if v is None:
        return ""
    return "about the same as earlier" if abs(v) < 0.005 else f"{v:+.0%} recent against earlier"


class ScorecardPanel(Panel):
    """How the host's lives are going: reach, engagement, money, growth, loyalty and battles."""

    def __init__(self):
        super().__init__()
        tc = Card()
        tc.add(CardHeader("Where you stand", "sparkles", "Recent lives compared with your earlier ones. Only what the "
                          "numbers support."))
        self.take = label("", "", wrap=True, sel=True)
        tc.add(self.take)
        self.v.addWidget(tc)
        tiles = TileLayout(min_width=160, spacing=10, max_cols=4)
        self.tiles: dict[str, StatCard] = {}
        for k, icon, cap, tone in (("lives", "radio", "Lives saved", "live"), ("diamonds", "gift", "Diamonds", "warning"),
                                   ("value", "trending-up", "Estimated earnings", "success"),
                                   ("dph", "activity", "Diamonds per live hour", "warning"),
                                   ("peak", "eye", "Average peak viewers", "info"), ("people", "users", "People reached", "accent"),
                                   ("follows", "user-plus", "Followers gained in lives", "live"),
                                   ("conv", "heart", "Take part and gift", "success")):
            c = StatCard(icon, cap, tone)
            self.tiles[k] = c
            tiles.addWidget(c)
        self.v.addLayout(tiles)
        cc = Card()
        self.metric_pick = QComboBox()  # nine measures: a drop-down fits any window width
        for k, n in HOST_METRICS:
            self.metric_pick.addItem(n, k)
        self.metric_pick.setMinimumWidth(190)
        self.metric_pick.setToolTip("What to chart, live by live")
        self.metric_pick.currentIndexChanged.connect(lambda _i: self._draw())
        cc.add(CardHeader("Live by live", "trending-up", "", [self.metric_pick]))
        self.chart = AreaChart()
        self.chart.setMinimumHeight(180)
        self.chart.floor = 0
        cc.add(self.chart)
        self.v.addWidget(cc)
        lc = Card()
        lc.add(CardHeader("Every live", "list", "Double-click a live to open it with Replay, Stats, Gifts and People"))
        self.table = make_table(["Live", "Length", "Peak", "Avg viewers", "People", "New", "Comments", "Diamonds",
                                 "Per hour", "Followers", "Gift share", "Battles"])
        self.table.on_double(self._open)
        lc.add(self.table)
        self.v.addWidget(lc)
        host, row = reflow_row(need=700, spacing=10)
        yc = Card()
        yc.add(CardHeader("Audience loyalty", "users", "How many lives each person came to"))
        self.loyal = make_table(["Came to", "People", "Share"])
        yc.add(self.loyal)
        self.loyal_note = label("", "small", wrap=True)
        yc.add(self.loyal_note)
        row.addWidget(yc, 1)
        bc = Card()
        bc.add(CardHeader("Battles", "sparkles", "Saved from version 1.4.0 on"))
        self.battles = label("", "", wrap=True)
        bc.add(self.battles)
        row.addWidget(bc, 1)
        self.v.addWidget(host)
        self.v.addStretch(1)
        self.sc: dict | None = None
        self.page = None
        self.acc: dict = {}

    def load(self, page, acc, hb) -> None:
        self.page, self.acc = page, acc
        rate, sym = page._rate()
        sc = analytics.host_scorecard(hb, rate)
        self.sc = sc
        self.take.setText("\n".join("•  " + s for s in analytics.host_takeaways(sc)))
        t, a, ch = sc["totals"], sc["averages"], sc["changes"]
        tl = self.tiles
        tl["lives"].set(f"{t['lives']:,}", f"{t['hours']:.1f} hours · {sc['lives_per_week']:.1f} a week")
        tl["diamonds"].set(f"{int(t['diamonds']):,}", change_text(ch["diamonds"]) or f"{a['diamonds']:,.0f} a live")
        tl["value"].set(ins.money(int(t["diamonds"]), rate, sym), f"at {sym}{rate:g} per diamond")
        tl["dph"].set(f"{a['diamonds_per_hour']:,.0f}", change_text(ch["diamonds_per_hour"]))
        tl["peak"].set(f"{a['peak']:,.0f}", change_text(ch["peak"]))
        tl["people"].set(f"{t['people']:,}", f"{sc['returning_share']:.0%} came more than once")
        tl["follows"].set(f"{int(t['follows']):,}", change_text(ch["follows"]) or f"{a['follows']:,.1f} a live")
        tl["conv"].set(f"{a['gift_conversion']:.0%}", "of people who chat or gift send a gift")
        rows = list(reversed(sc["lives"]))
        self.rows = rows
        fill(self.table, [[time.strftime("%a %d %b %Y, %H:%M", time.localtime(x["start"])), ins.clock(x["minutes"] * 60),
                           f"{x['peak']:,}" if x["peak"] else "–", f"{x['avg_viewers']:,.0f}" if x["avg_viewers"] else "–",
                           f"{x['people']:,}", f"{x['new_people']:,}", f"{x['comments']:,}", f"{x['diamonds']:,}",
                           f"{x['diamonds_per_hour']:,.0f}", x["follows"], pct(x["gift_conversion"]),
                           (f"{x['battles_won']} of {x['battles']} won" if x["battles"] else "–")] for x in rows], max_rows=12)
        fill(self.loyal, [[b["label"], f"{b['people']:,}", pct(b["share"])] for b in sc["loyalty"]])
        self.loyal_note.setText("People who chatted, gifted, followed or shared. From this version on it also counts "
                                "people who only watched or liked.")
        bt = sc["battles"]
        self.battles.setText(
            (f"{bt['played']} battles: {bt['won']} won, {bt['lost']} lost" + (f", {bt['draw']} drawn" if bt["draw"] else "")
             + f".\n{bt['diamonds_in']:,} diamonds arrived during battles, {bt['share_in']:.0%} of the total.")
            if bt["played"] else "No battles saved yet. The score is saved whenever the app is connected to a live in a battle.")
        self._draw()

    def _draw(self) -> None:
        if not self.sc:
            return
        key = self.metric_pick.currentData()
        pts = [(x["start"], x[key] * (100 if key == "gift_conversion" else 1)) for x in self.sc["lives"]]
        self.chart.empty_text = "Needs at least two saved lives"
        self.chart.set_points(pts if len(pts) > 1 else [], dict(HOST_METRICS)[key])

    def _open(self, row: int, _c: int) -> None:
        if self.page is not None and 0 <= row < len(self.rows):
            from ..dive import goto_live
            goto_live(self.page.win, self.acc["id"], self.rows[row]["key"], "stats")


class GifterBoardPanel(Panel):
    """Every gifter with segment and trend, who is rising or slipping away, and who comes back."""

    def __init__(self):
        super().__init__()
        self.summary = label("", "", wrap=True)
        sc = Card()
        sc.add(CardHeader("Your gifters at a glance", "sparkles"))
        sc.add(self.summary)
        self.v.addWidget(sc)
        bc = Card()
        self.head = CardHeader("All gifters", "crown", "Right-click anyone for their Gifter profile")
        bc.add(self.head)
        bar = FlowLayout(spacing=10)
        self.seg = Segmented(SEG_TABS, "all")
        self.seg.changed.connect(lambda _k: self._fill())
        bar.addWidget(self.seg)
        self.search = SearchBox("Search by name or @username")
        self.search.setMinimumWidth(200)
        self.search.textChanged.connect(lambda _t: self._fill())
        bar.addWidget(self.search)
        bc.add(bar)
        self.table = make_table(["Viewer", "Segment", "Trend", "Diamonds", "Share", "Lives", "Per live", "Latest lives",
                                 "Last gift"])
        self.table.on_double(self._profile)
        bc.add(self.table)
        self.v.addWidget(bc)
        host, row = reflow_row(need=760, spacing=10)
        uc = Card()
        uc.add(CardHeader("Rising", "trending-up", "Gave more in their latest lives than in the ones before"))
        self.up = make_table(["Viewer", "Latest", "Before", "Change"])
        uc.add(self.up)
        row.addWidget(uc, 1)
        dc = Card()
        dc.add(CardHeader("Slipping away", "bell-off", "Lapsed or fading, biggest lifetime givers first"))
        self.risk = make_table(["Viewer", "Lifetime", "Latest", "Last gift"])
        dc.add(self.risk)
        row.addWidget(dc, 1)
        self.v.addWidget(host)
        host2, row2 = reflow_row(need=760, spacing=10)
        nc = Card()
        nc.add(CardHeader("New gifters", "user-plus", "Started in your most recent lives"))
        self.new = make_table(["Viewer", "Diamonds", "Lives", "First gift"])
        nc.add(self.new)
        row2.addWidget(nc, 1)
        rc = Card()
        self.ret_head = CardHeader("Who comes back", "heart", "Of each live's first-time gifters, how many gave again")
        rc.add(self.ret_head)
        self.ret = make_table(["Live", "First-time gifters", "Gave again later", "Came back"])
        rc.add(self.ret)
        row2.addWidget(rc, 1)
        self.v.addWidget(host2)
        self.v.addStretch(1)
        self.g: dict | None = None
        self.page = None
        self.shown: list[dict] = []

    def load(self, page, acc, hb) -> None:
        self.page = page
        g = analytics.gifter_board(hb)
        self.g = g
        seg = gifters.segments(hb)
        bits = [f"{g['gifters']:,} people have gifted {g['diamonds']:,} diamonds over {len(hb)} saved live"
                f"{'s' if len(hb) != 1 else ''}."]
        if g["gifters"]:
            bits.append(f"{g['repeat_rate']:.0%} of them gave in more than one live.")
            top = [r for r in seg["rows"] if r["people"]]
            bits.append("By segment: " + "; ".join(f"{r['name']} {r['people']:,} ({r['share']:.0%} of diamonds)" for r in top) + ".")
        if len(hb) < 4:
            bits.append("With fewer than four saved lives most people show as One-time and trends as New; this fills in "
                        "as lives are saved.")
        self.summary.setText(" ".join(bits))
        self._fill()
        fill(self.up, [[person(r), f"{r['recent']:,}", f"{r['before']:,}", f"+{r['recent'] - r['before']:,}"]
                       for r in g["movers_up"]], people=g["movers_up"], page=page, max_rows=8)
        fill(self.risk, [[person(r), f"{r['diamonds']:,}", f"{r['recent']:,}", human_ago(time.time() - r["last"])]
                         for r in g["at_risk"]], people=g["at_risk"], page=page, max_rows=8)
        fill(self.new, [[person(r), f"{r['diamonds']:,}", r["lives"], time.strftime("%d %b %Y", time.localtime(r["first"]))]
                        for r in g["newcomers"]], people=g["newcomers"], page=page, max_rows=8)
        ret = list(reversed(g["retention"]))
        self.ret_head.sub.setText(f"{g['repeat_rate']:.0%} of all gifters gave in more than one live" if g["gifters"] else "")
        fill(self.ret, [[time.strftime("%a %d %b %Y", time.localtime(r["start"])), r["new_gifters"], r["came_back"],
                         pct(r["rate"])] for r in ret], max_rows=8)

    def _fill(self) -> None:
        if not self.g or self.page is None:
            return
        seg, q = self.seg.value(), self.search.text().strip().lower().lstrip("@")
        rows = [r for r in self.g["rows"] if (seg == "all" or r["segment"] == seg) and
                (not q or q in r["handle"].lower() or q in r["nickname"].lower())]
        self.shown = rows
        self.head.title.setText(f"All gifters · {len(rows):,}" + (f" of {self.g['gifters']:,}" if len(rows) != self.g["gifters"] else ""))
        fill(self.table, [[person(r), gifters.SEGMENT_NAME[r["segment"]], TREND[r["trend"]], f"{r['diamonds']:,}",
                           pct(r["share"]), r["lives"], f"{r['avg_per_live']:,.0f}", f"{r['recent']:,}",
                           human_ago(time.time() - r["last"])] for r in rows], people=rows, page=self.page, max_rows=14)

    def _profile(self, row: int, _c: int) -> None:
        if self.page is not None and 0 <= row < len(self.shown):
            self.page.open_gifter(self.shown[row])


class AudiencePanel(QWidget):
    """Everyone seen in one live, with what they did. Used on a past live and in the live viewer."""

    ROLES = [("all", "Everyone"), ("Gifter", "Gifters"), ("Chatter", "Chatters"), ("Supporter", "Followed or shared"),
             ("Liker", "Likers"), ("Watcher", "Only watched")]

    def __init__(self, page):
        super().__init__()
        self.page = page
        self.rows: list[dict] = []
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8)
        self.summary = label("", "small", wrap=True)
        v.addWidget(self.summary)
        bar = FlowLayout(spacing=10)
        self.role = Segmented([(k, n) for k, n in self.ROLES], "all")
        self.role.changed.connect(lambda _k: self._fill())
        bar.addWidget(self.role)
        self.search = SearchBox("Search by name or @username")
        self.search.setMinimumWidth(180)
        self.search.textChanged.connect(lambda _t: self._fill())
        bar.addWidget(self.search)
        from ..export import export_button
        bar.addWidget(export_button(page.win, lambda: self.table, "Save the people listed here as a spreadsheet file (CSV)"))
        v.addLayout(bar)
        self.table = make_table(["Person", "Role", "Diamonds", "Gifts", "Comments", "Likes", "Joined", "Follow / share"])
        self.table.setProperty("exportName", "people")
        v.addWidget(self.table)
        self.max_rows = 12

    def set_rows(self, rows: list[dict], note: str = "") -> None:
        self.rows = rows
        s = analytics.audience_summary(rows)
        roles = s["roles"]
        parts = [f"{s['people']:,} people seen"] + [f"{roles[k]:,} {n.lower()}" for k, n in self.ROLES[1:] if roles.get(k)]
        self.summary.setText(" · ".join(parts) + (f".  {note}" if note else ""))
        self._fill()

    def _fill(self) -> None:
        role, q = self.role.value(), self.search.text().strip().lower().lstrip("@")
        rows = [r for r in self.rows if (role == "all" or r["role"] == role) and
                (not q or q in (r["handle"] or "").lower() or q in (r["nickname"] or "").lower())]
        bar = self.table.verticalScrollBar().value()
        fill(self.table, [[flatten(person(r)), r["role"], f"{r['diamonds']:,}" if r["diamonds"] else "",
                           r["gifts"] or "", r["comments"] or "", f"{r['likes']:,}" if r["likes"] else "",
                           r["joins"] or "", " ".join(x for x, on in (("followed", r["follows"]), ("shared", r["shares"])) if on)]
                          for r in rows], people=rows, page=self.page, max_rows=self.max_rows,
             _keep=getattr(self, "_same", None) == (role, q))
        self._same = (role, q)
        self.table.verticalScrollBar().setValue(bar)
