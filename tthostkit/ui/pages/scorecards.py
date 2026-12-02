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
from ... import i18n
from ...i18n import N_, ntr, tr

# The texts of these tables are marked for translation here and translated where they are drawn: tr(name).
HOST_METRICS = [("diamonds", N_("Diamonds")), ("peak", N_("Peak viewers")), ("avg_viewers", N_("Average viewers")),
                ("comments", N_("Comments")), ("follows", N_("New followers")), ("people", N_("People seen")),
                ("diamonds_per_hour", N_("Diamonds per hour")), ("comments_per_viewer_hour", N_("Chat per viewer")),
                ("gift_conversion", N_("Share who gift"))]
SEG_TABS = [("all", N_("Everyone"))] + [(k, n) for k, n, _d in gifters.SEGMENTS]
# i18n: how a gifter's giving is moving: Rising, Fading, Steady, or New (too few lives to say)
TREND = {"rising": N_("Rising"), "fading": N_("Fading"), "steady": N_("Steady"), "new": N_("New")}


def change_text(v: float | None) -> str:
    if v is None:
        return ""
    return tr("about the same as earlier") if abs(v) < 0.005 else tr("{change} recent against earlier", change=f"{v:+.0%}")


class ScorecardPanel(Panel):
    """How the host's lives are going: reach, engagement, money, growth, loyalty and battles."""

    def __init__(self):
        super().__init__()
        tc = Card()
        tc.add(CardHeader(tr("Where you stand"), "sparkles", tr("Recent lives compared with your earlier ones. Only what the "
                          "numbers support.")))
        self.take = label("", "", wrap=True, sel=True)
        tc.add(self.take)
        self.v.addWidget(tc)
        tiles = TileLayout(min_width=160, spacing=10, max_cols=4)
        self.tiles: dict[str, StatCard] = {}
        for k, icon, cap, tone in (("lives", "radio", tr("Lives saved"), "live"), ("diamonds", "gift", tr("Diamonds"), "warning"),
                                   ("value", "trending-up", tr("Estimated earnings"), "success"),
                                   ("dph", "activity", tr("Diamonds per live hour"), "warning"),
                                   ("peak", "eye", tr("Average peak viewers"), "info"), ("people", "users", tr("People reached"), "accent"),
                                   ("follows", "user-plus", tr("Followers gained in lives"), "live"),
                                   ("conv", "heart", tr("Take part and gift"), "success")):
            c = StatCard(icon, cap, tone)
            self.tiles[k] = c
            tiles.addWidget(c)
        self.v.addLayout(tiles)
        cc = Card()
        self.metric_pick = QComboBox()  # nine measures: a drop-down fits any window width
        for k, n in HOST_METRICS:
            self.metric_pick.addItem(tr(n), k)
        self.metric_pick.setMinimumWidth(190)
        self.metric_pick.setToolTip(tr("What to chart, live by live"))
        self.metric_pick.currentIndexChanged.connect(lambda _i: self._draw())
        cc.add(CardHeader(tr("Live by live"), "trending-up", "", [self.metric_pick]))
        self.chart = AreaChart()
        self.chart.setMinimumHeight(180)
        self.chart.floor = 0
        cc.add(self.chart)
        self.v.addWidget(cc)
        lc = Card()
        lc.add(CardHeader(tr("Every live"), "list", tr("The arrow at the end of a row opens that live with Replay, Stats, Gifts and People")))
        self.table = make_table([tr("Live"), tr("Length"), tr("Peak"), tr("Avg viewers"), tr("People"), tr("New"), tr("Comments"), tr("Diamonds"),
                                 tr("Per hour"), tr("Followers"), tr("Gift share"), tr("Battles")])
        self.table.on_double(self._open)
        lc.add(self.table)
        self.v.addWidget(lc)
        host, row = reflow_row(need=700, spacing=10)
        yc = Card()
        yc.add(CardHeader(tr("Audience loyalty"), "users", tr("How many lives each person came to")))
        self.loyal = make_table([tr("Came to"), tr("People"), tr("Share")])
        yc.add(self.loyal)
        self.loyal_note = label("", "small", wrap=True)
        yc.add(self.loyal_note)
        row.addWidget(yc, 1)
        bc = Card()
        bc.add(CardHeader(tr("Battles"), "sparkles", tr("Saved from version 1.4.0 on")))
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
        tl["lives"].set(i18n.fmt_int(t['lives']), tr("{hours} hours · {per_week} a week", hours=i18n.fmt_num(t['hours'], 1), per_week=i18n.fmt_num(sc['lives_per_week'], 1)))
        tl["diamonds"].set(i18n.fmt_int(int(t['diamonds'])), change_text(ch["diamonds"]) or tr("{n} a live", n=i18n.fmt_num(a['diamonds'], 0)))
        tl["value"].set(ins.money(int(t["diamonds"]), rate, sym), tr("at {price} per diamond", price=f"{sym}{rate:g}"))
        tl["dph"].set(i18n.fmt_num(a['diamonds_per_hour'], 0), change_text(ch["diamonds_per_hour"]))
        tl["peak"].set(i18n.fmt_num(a['peak'], 0), change_text(ch["peak"]))
        tl["people"].set(i18n.fmt_int(t['people']), tr("{share} came more than once", share=f"{sc['returning_share']:.0%}"))
        tl["follows"].set(i18n.fmt_int(int(t['follows'])), change_text(ch["follows"]) or tr("{n} a live", n=i18n.fmt_num(a['follows'], 1)))
        tl["conv"].set(f"{a['gift_conversion']:.0%}", tr("of people who chat or gift send a gift"))
        rows = list(reversed(sc["lives"]))
        self.rows = rows
        fill(self.table, [[i18n.strftime("%a %d %b %Y, %H:%M", x["start"]), ins.clock(x["minutes"] * 60),
                           i18n.fmt_int(x['peak']) if x["peak"] else "–", i18n.fmt_num(x['avg_viewers'], 0) if x["avg_viewers"] else "–",
                           i18n.fmt_int(x['people']), i18n.fmt_int(x['new_people']), i18n.fmt_int(x['comments']), i18n.fmt_int(x['diamonds']),
                           i18n.fmt_num(x['diamonds_per_hour'], 0), x["follows"], pct(x["gift_conversion"]),
                           (tr("{battles_won} of {battles} won", battles_won=x['battles_won'], battles=x['battles']) if x["battles"] else "–")] for x in rows], max_rows=12)
        fill(self.loyal, [[b["label"], i18n.fmt_int(b['people']), pct(b["share"])] for b in sc["loyalty"]])
        self.loyal_note.setText(tr("People who chatted, gifted, followed or shared. From this version on it also counts "
                                "people who only watched or liked."))
        bt = sc["battles"]
        if bt["played"]:
            score = (tr("{played} battles: {won} won, {lost} lost, {drawn} drawn.", played=bt['played'], won=bt['won'],
                        lost=bt['lost'], drawn=bt['draw']) if bt["draw"] else
                     tr("{played} battles: {won} won, {lost} lost.", played=bt['played'], won=bt['won'], lost=bt['lost']))
            self.battles.setText(score + "\n" + tr("{diamonds} diamonds arrived during battles, {share} of the total.",
                                                   diamonds=i18n.fmt_int(bt['diamonds_in']), share=f"{bt['share_in']:.0%}"))
        else:
            self.battles.setText(tr("No battles saved yet. The score is saved whenever the app is connected to a live in a battle."))
        self._draw()

    def _draw(self) -> None:
        if not self.sc:
            return
        key = self.metric_pick.currentData()
        pts = [(x["start"], x[key] * (100 if key == "gift_conversion" else 1)) for x in self.sc["lives"]]
        self.chart.empty_text = tr("Needs at least two saved lives")
        self.chart.set_points(pts if len(pts) > 1 else [], tr(dict(HOST_METRICS)[key]))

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
        sc.add(CardHeader(tr("Your gifters at a glance"), "sparkles"))
        sc.add(self.summary)
        self.v.addWidget(sc)
        bc = Card()
        self.head = CardHeader(tr("All gifters"), "crown", tr("The three dots at the end of a row open that person's Gifter profile"))
        bc.add(self.head)
        bar = FlowLayout(spacing=10)
        self.seg = Segmented([(k, tr(n)) for k, n in SEG_TABS], "all")
        self.seg.changed.connect(lambda _k: self._fill())
        bar.addWidget(self.seg)
        self.search = SearchBox(tr("Search by name or @username"))
        self.search.setMinimumWidth(200)
        self.search.textChanged.connect(lambda _t: self._fill())
        bar.addWidget(self.search)
        bc.add(bar)
        self.table = make_table([tr("Viewer"), tr("Segment"), tr("Trend"), tr("Diamonds"), tr("Share"), tr("Lives"), tr("Per live"), tr("Latest lives"),
                                 tr("Last gift")])
        self.table.on_double(self._profile)
        bc.add(self.table)
        self.v.addWidget(bc)
        host, row = reflow_row(need=760, spacing=10)
        uc = Card()
        uc.add(CardHeader(tr("Rising"), "trending-up", tr("Gave more in their latest lives than in the ones before")))
        self.up = make_table([tr("Viewer"), tr("Latest"), tr("Before"), tr("Change")])
        uc.add(self.up)
        row.addWidget(uc, 1)
        dc = Card()
        dc.add(CardHeader(tr("Slipping away"), "bell-off", tr("Lapsed or fading, biggest lifetime givers first")))
        self.risk = make_table([tr("Viewer"), tr("Lifetime"), tr("Latest"), tr("Last gift")])
        dc.add(self.risk)
        row.addWidget(dc, 1)
        self.v.addWidget(host)
        host2, row2 = reflow_row(need=760, spacing=10)
        nc = Card()
        nc.add(CardHeader(tr("New gifters"), "user-plus", tr("Started in your most recent lives")))
        self.new = make_table([tr("Viewer"), tr("Diamonds"), tr("Lives"), tr("First gift")])
        nc.add(self.new)
        row2.addWidget(nc, 1)
        rc = Card()
        self.ret_head = CardHeader(tr("Who comes back"), "heart", tr("Of each live's first-time gifters, how many gave again"))
        rc.add(self.ret_head)
        self.ret = make_table([tr("Live"), tr("First-time gifters"), tr("Gave again later"), tr("Came back")])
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
        bits = [ntr("{people} people have gifted {diamonds} diamonds over {n} saved live.",
                    "{people} people have gifted {diamonds} diamonds over {n} saved lives.", len(hb), n=len(hb),
                    people=i18n.fmt_int(g['gifters']), diamonds=i18n.fmt_int(g['diamonds']))]
        if g["gifters"]:
            bits.append(tr("{share} of them gave in more than one live.", share=f"{g['repeat_rate']:.0%}"))
            top = [r for r in seg["rows"] if r["people"]]
            # i18n: {segments} is a list of pieces such as "Whale 3 (62% of diamonds)", one per kind of gifter
            bits.append(tr("By segment: {segments}.", segments="; ".join(
                tr("{name} {people} ({share} of diamonds)", name=tr(r['name']), people=i18n.fmt_int(r['people']),
                   share=f"{r['share']:.0%}") for r in top)))
        if len(hb) < 4:
            bits.append(tr("With fewer than four saved lives most people show as One-time and trends as New; this fills in "
                        "as lives are saved."))
        self.summary.setText(" ".join(bits))
        self._fill()
        fill(self.up, [[person(r), i18n.fmt_int(r['recent']), i18n.fmt_int(r['before']), "+" + i18n.fmt_int(r['recent'] - r['before'])]
                       for r in g["movers_up"]], people=g["movers_up"], page=page, max_rows=8)
        fill(self.risk, [[person(r), i18n.fmt_int(r['diamonds']), i18n.fmt_int(r['recent']), human_ago(time.time() - r["last"])]
                         for r in g["at_risk"]], people=g["at_risk"], page=page, max_rows=8)
        fill(self.new, [[person(r), i18n.fmt_int(r['diamonds']), r["lives"], i18n.strftime("%d %b %Y", r["first"])]
                        for r in g["newcomers"]], people=g["newcomers"], page=page, max_rows=8)
        ret = list(reversed(g["retention"]))
        self.ret_head.sub.setText(tr("{share} of all gifters gave in more than one live", share=f"{g['repeat_rate']:.0%}") if g["gifters"] else "")
        fill(self.ret, [[i18n.strftime("%a %d %b %Y", r["start"]), r["new_gifters"], r["came_back"],
                         pct(r["rate"])] for r in ret], max_rows=8)

    def _fill(self) -> None:
        if not self.g or self.page is None:
            return
        seg, q = self.seg.value(), self.search.text().strip().lower().lstrip("@")
        rows = [r for r in self.g["rows"] if (seg == "all" or r["segment"] == seg) and
                (not q or q in r["handle"].lower() or q in r["nickname"].lower())]
        self.shown = rows
        self.head.title.setText(
            tr("All gifters · {n} of {total}", n=i18n.fmt_int(len(rows)), total=i18n.fmt_int(self.g['gifters']))
            if len(rows) != self.g["gifters"] else tr("All gifters · {n}", n=i18n.fmt_int(len(rows))))
        fill(self.table, [[person(r), tr(gifters.SEGMENT_NAME[r["segment"]]), tr(TREND[r["trend"]]), i18n.fmt_int(r['diamonds']),
                           pct(r["share"]), r["lives"], i18n.fmt_num(r['avg_per_live'], 0), i18n.fmt_int(r['recent']),
                           human_ago(time.time() - r["last"])] for r in rows], people=rows, page=self.page, max_rows=14)

    def _profile(self, row: int, _c: int) -> None:
        if self.page is not None and 0 <= row < len(self.shown):
            self.page.open_gifter(self.shown[row])


class AudiencePanel(QWidget):
    """Everyone seen in one live, with what they did. Used on a past live and in the live viewer."""

    # The key is what analytics gives as a person's role (kept in English: it is compared); the texts are
    # translated where they are drawn.
    ROLES = [("all", N_("Everyone")), ("Gifter", N_("Gifters")), ("Chatter", N_("Chatters")),
             ("Supporter", N_("Followed or shared")), ("Liker", N_("Likers")), ("Watcher", N_("Only watched"))]
    # i18n: what one person did in a live, in the Role column
    ROLE_NAME = {"Gifter": N_("Gifter"), "Chatter": N_("Chatter"), "Supporter": N_("Supporter"), "Liker": N_("Liker"),
                 "Watcher": N_("Watcher")}
    # i18n: pieces of one summary line: "214 people seen · 12 gifters · 80 chatters · 9 followed or shared"
    ROLE_COUNT = {"Gifter": N_("{n} gifters"), "Chatter": N_("{n} chatters"), "Supporter": N_("{n} followed or shared"),
                  "Liker": N_("{n} likers"), "Watcher": N_("{n} only watched")}

    def __init__(self, page, fills: bool = False):
        """`fills`: the panel has a whole tab to itself (the live viewer, Replay). Its summary, filter and
        search then stay at the top and the list takes all the height that is left, scrolling inside. Without
        it (a card on a page that scrolls) the list is as tall as its rows, up to `max_rows`."""
        super().__init__()
        self.page = page
        self.fills = fills
        self.rows: list[dict] = []
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8)
        self.summary = label("", "small", wrap=True)
        v.addWidget(self.summary)
        bar = FlowLayout(spacing=10)
        self.role = Segmented([(k, tr(n)) for k, n in self.ROLES], "all")
        self.role.changed.connect(lambda _k: self._fill())
        bar.addWidget(self.role)
        self.search = SearchBox(tr("Search by name or @username"))
        self.search.setMinimumWidth(180)
        self.search.textChanged.connect(lambda _t: self._fill())
        bar.addWidget(self.search)
        from ..export import export_button
        bar.addWidget(export_button(page.win, lambda: self.table, tr("Save the people listed here as a spreadsheet file (CSV)")))
        v.addLayout(bar)
        self.table = make_table([tr("Person"), tr("Role"), tr("Diamonds"), tr("Gifts"), tr("Comments"), tr("Likes"), tr("Joined"), tr("Follow / share")])
        self.table.setProperty("exportName", "people")
        if fills:
            from PySide6.QtWidgets import QSizePolicy
            self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            self.table.setMinimumHeight(120)
            v.addWidget(self.table, 1)
        else:
            v.addWidget(self.table)
            v.addStretch(1)     # spare height goes under the list, never between the summary, the filter and the list
        self.max_rows = 12

    def set_rows(self, rows: list[dict], note: str = "") -> None:
        self.rows = rows
        s = analytics.audience_summary(rows)
        roles = s["roles"]
        parts = [tr("{n} people seen", n=i18n.fmt_int(s['people']))] + [
            tr(self.ROLE_COUNT[k], n=i18n.fmt_int(roles[k])) for k, _n in self.ROLES[1:] if roles.get(k)]
        # i18n: the summary line, a full stop, then a note that is a sentence of its own
        self.summary.setText(tr("{summary}.  {note}", summary=" · ".join(parts), note=note) if note else " · ".join(parts))
        self._fill()

    def _fill(self) -> None:
        role, q = self.role.value(), self.search.text().strip().lower().lstrip("@")
        rows = [r for r in self.rows if (role == "all" or r["role"] == role) and
                (not q or q in (r["handle"] or "").lower() or q in (r["nickname"] or "").lower())]
        bar = self.table.verticalScrollBar().value()
        fill(self.table, [[flatten(person(r)), tr(self.ROLE_NAME.get(r["role"], r["role"])), i18n.fmt_int(r['diamonds']) if r["diamonds"] else "",
                           r["gifts"] or "", r["comments"] or "", i18n.fmt_int(r['likes']) if r["likes"] else "",
                           r["joins"] or "", " ".join(x for x, on in ((tr("followed"), r["follows"]), (tr("shared"), r["shares"])) if on)]
                          for r in rows], people=rows, page=self.page, max_rows=self.max_rows, fit=not self.fills,
             _keep=getattr(self, "_same", None) == (role, q))
        self._same = (role, q)
        self.table.verticalScrollBar().setValue(bar)
