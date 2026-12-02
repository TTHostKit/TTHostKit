"""Gifter profile: one viewer's giving to one host, over time or inside a single live."""
from __future__ import annotations

import time

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QComboBox, QScrollArea, QVBoxLayout, QWidget

from .. import APP_NAME, gifters, hostdata
from .. import insights as ins
from ..logic import human_ago, who
from . import theme
from .pages.insights import fill, make_table
from .people import as_person, person_menu
from .tablelook import row_look
from .widgets import (AreaChart, Card, CardHeader, FlowLayout, Pill, Segmented, StatCard, TileLayout, button, flatten,
                      label)
from ..i18n import tr, ntr, N_
from .. import i18n

SCOPES = [("all", N_("All time")), ("90", N_("90 days")), ("30", N_("30 days")), ("7", N_("7 days")), ("one", N_("One live"))]
# The same choices as they read in the middle of the line under the name: "Giving to X · all time · 12 lives covered."
SCOPE_IN_LINE = {"all": N_("all time"), "90": N_("90 days"), "30": N_("30 days"), "7": N_("7 days"), "one": N_("one live")}
SEG_TONE = {"whale": "warning", "regular": "success", "new": "accent", "lapsed": "danger", "oneoff": "neutral",
            "occasional": "neutral"}
# i18n: how one person's giving is going, on a small badge beside their name
TREND = {"rising": N_("Rising"), "fading": N_("Fading"), "steady": N_("Steady"), "new": N_("New")}


class GifterWindow(QWidget):
    def drill_scope(self) -> dict:
        """Every saved live of this host, for Details on any list here."""
        from .drill import jump_any
        return {"lives": len(self.bl), "load": lambda: self.bl, "jump": jump_any(self.win, self.acc["id"])}

    def __init__(self, win, acc: dict, user: dict, key: str | None = None):
        super().__init__(None, Qt.Window)
        self.win, self.acc = win, acc
        self.user = as_person(user) or {"handle": "", "nickname": "", "id": ""}
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setObjectName("Root")
        t = theme.current()
        self.setStyleSheet(f"QWidget#Root {{ background: {t.bg}; }}")
        name = who(self.user["nickname"], self.user["handle"]) if self.user["handle"] else (self.user["nickname"] or tr("Viewer"))
        self.setWindowTitle(tr("Gifter profile · {name} - {app_name}", name=flatten(name), app_name=APP_NAME))
        self.resize(1040, 760)
        self.setMinimumSize(640, 480)
        self.bl = hostdata.broadcasts(win.db, acc["id"], 400)  # oldest first
        self.rate, self.sym = win.engine.money(acc)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        body = QWidget()
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QScrollArea.NoFrame)
        sa.setWidget(body)
        outer.addWidget(sa)
        v = QVBoxLayout(body)
        v.setContentsMargins(18, 14, 18, 14)
        v.setSpacing(12)

        head = FlowLayout(spacing=10)
        nm = label(flatten(name), "title")
        nm.setTextFormat(Qt.PlainText)
        head.addWidget(nm)
        self.seg_pill = Pill()
        head.addWidget(self.seg_pill)
        self.trend_pill = Pill()
        head.addWidget(self.trend_pill)
        prof = button(tr("Profile"), "user", "", tr("Open their TikTok profile in the in-app browser"))
        prof.clicked.connect(lambda: self.user["handle"] and win.browse(self.user["handle"]))
        prof.setEnabled(bool(self.user["handle"]))
        head.addWidget(prof)
        more = button(tr("More"), "sliders", "ghost", tr("Copy their username, start watching them and more"))
        more.clicked.connect(lambda: person_menu(win, more, self.user, more.mapToGlobal(more.rect().bottomLeft())))
        head.addWidget(more)
        v.addLayout(head)
        self.sub = label("", "small", wrap=True)
        v.addWidget(self.sub)

        bar = FlowLayout(spacing=10)
        self.scope = Segmented([(k, tr(text)) for k, text in SCOPES], "one" if key else "all")
        self.scope.changed.connect(lambda _k: self.refresh())
        bar.addWidget(self.scope)
        self.live_pick = QComboBox()
        self.live_pick.setMinimumWidth(240)
        self.live_pick.setToolTip(tr("Which live to look at"))
        for b in reversed(self.bl):
            self.live_pick.addItem(i18n.fmt_date(b["start"], "full_datetime"), b["key"])
        if key:
            i = self.live_pick.findData(key)
            if i >= 0:
                self.live_pick.setCurrentIndex(i)
        self.live_pick.currentIndexChanged.connect(lambda _i: self.refresh())
        bar.addWidget(self.live_pick)
        v.addLayout(bar)

        tiles = TileLayout(min_width=150, spacing=10, max_cols=4)
        self.tiles: dict[str, StatCard] = {}
        for k, icon, cap, tone in (("diamonds", "gift", tr("Diamonds"), "warning"), ("value", "trending-up", tr("Estimated value"), "success"),
                                   ("rank", "sparkles", tr("Rank among gifters"), "accent"), ("lives", "radio", tr("Lives"), "live"),
                                   ("avg", "activity", tr("Average per live"), "info"), ("biggest", "gift", tr("Biggest gift"), "warning"),
                                   ("first", "clock", tr("First gift, minutes in"), "accent"), ("seen", "eye", tr("Last seen"), "info")):
            c = StatCard(icon, cap, tone)
            self.tiles[k] = c
            tiles.addWidget(c)
        v.addLayout(tiles)

        pc = Card()
        pc.add(CardHeader(tr("What stands out"), "sparkles", tr("Only what the numbers support")))
        self.patterns = label("", "", wrap=True, sel=True)
        pc.add(self.patterns)
        v.addWidget(pc)

        cc = Card()
        self.chart_head = CardHeader(tr("Diamonds per live"), "trending-up")
        cc.add(self.chart_head)
        self.chart = AreaChart()
        self.chart.setMinimumHeight(170)
        self.chart.floor = 0
        cc.add(self.chart)
        v.addWidget(cc)

        self.lives_card = Card()
        self.lives_card.add(CardHeader(tr("Live by live"), "radio", tr("The arrow at the end of a row looks inside that live")))
        self.lives_t = make_table([tr("Live"), tr("Diamonds"), tr("Gifts"), tr("Comments"), tr("First gift"), tr("Rank"), tr("Share of that live")])
        self.lives_t.on_double(self._open_live)
        self.lives_t.setAccessibleName(tr("Live by live"))
        row_look(self.lives_t, primary_tip=tr("Look inside this live (Enter, or double-click the row)"))
        self.lives_card.add(self.lives_t)
        v.addWidget(self.lives_card)

        self.gifts_card = Card()
        self.gifts_card.add(CardHeader(tr("Every gift in this live"), "gift", tr("The arrow at the end of a row plays that moment in Replay")))
        self.gifts_t = make_table([tr("Time"), tr("Gift"), tr("Diamonds"), tr("During")], stretch=1)
        self.gifts_t.on_double(self._replay)
        self.gifts_t.setAccessibleName(tr("Every gift in this live"))
        row_look(self.gifts_t, primary_tip=tr("Watch this moment in Replay (Enter, or double-click the row)"))
        self.gifts_card.add(self.gifts_t)
        v.addWidget(self.gifts_card)

        fc = Card()
        fc.add(CardHeader(tr("Favourite gifts"), "heart"))
        self.fav_t = make_table([tr("Gift"), tr("Sent"), tr("Diamonds"), tr("Share of their giving")])
        self.fav_t.setAccessibleName(tr("Favourite gifts"))
        row_look(self.fav_t)
        fc.add(self.fav_t)
        v.addWidget(fc)
        v.addStretch(1)
        QShortcut(QKeySequence("Esc"), self, activated=self.close)
        self.refresh()

    def _scope(self) -> tuple[float | None, str | None]:
        k = self.scope.value()
        if k == "one":
            return None, self.live_pick.currentData()
        return (float(k) if k != "all" else None), None

    def refresh(self) -> None:
        days, key = self._scope()
        one = key is not None
        self.live_pick.setVisible(self.scope.value() == "one")
        p = gifters.profile(self.bl, self.user, days=days, key=key, rate=self.rate)
        self.p = p
        self.seg_pill.set(tr(gifters.SEGMENT_NAME[p["segment"]]), SEG_TONE[p["segment"]])
        self.seg_pill.setToolTip(tr(dict((k, d) for k, _n, d in gifters.SEGMENTS)[p["segment"]]))
        self.trend_pill.set(tr(TREND[p["trend"]]), {"rising": "success", "fading": "danger"}.get(p["trend"], "neutral"))
        host = who(self.acc.get("nickname"), self.acc["handle"])
        # i18n: {period} is one of: all time, 90 days, 30 days, 7 days, one live
        self.sub.setText(ntr("Giving to {host} · {period} · {n} live covered. Covers only lives this app was connected to.",
                             "Giving to {host} · {period} · {n} lives covered. Covers only lives this app was connected to.",
                             p["lives_total"], host=flatten(host),
                             period=tr(SCOPE_IN_LINE["one" if one else self.scope.value()])))
        tl = self.tiles
        tl["diamonds"].set(i18n.fmt_int(p["diamonds"]), ntr("{n} gift", "{n} gifts", int(p["items"])))
        tl["value"].set(ins.money(p["diamonds"], self.rate, self.sym), tr("at {sym}{rate} per diamond", sym=self.sym, rate=f"{self.rate:g}"))
        tl["rank"].set(f"#{p['rank']}" if p["rank"] else "–", # i18n: under a rank such as #3: "of 120 · 4% of all diamonds" (of 120 gifters)
                       tr("of {gifters} · {share} of all diamonds", gifters=i18n.fmt_int(p["gifters"]), share=f"{p['share']:.0%}"))
        # i18n: lives they gave in, of the lives covered: "3 of 12"; under it "in the room for 7" (lives)
        tl["lives"].set(tr("{n} of {total}", n=p["lives_gave"], total=p["lives_total"]),
                        tr("in the room for {lives_seen}", lives_seen=p['lives_seen']))
        tl["avg"].set(i18n.fmt_num(p["avg_per_live"], 0), tr("in lives they gave in"))
        big = p["biggest"]
        tl["biggest"].set(i18n.fmt_int(big["diamonds"]) if big else "–", f"{big['gift']} ×{big['count']}" if big else "")
        tl["first"].set(f"{p['first_gift_min']:.0f}" if p["first_gift_min"] is not None else "–",
                        tr("typical"))  # i18n: under "First gift, minutes in": the usual number, not an exact one
        tl["seen"].set(human_ago(time.time() - p["last_seen"]) if p["last_seen"] else "–",
                       # i18n: under "Last seen": the first time this person was seen, "first 05 Mar 2026"
                       tr("first {date}", date=i18n.fmt_date(p["first_seen"], "medium")) if p["first_seen"] else "")
        tl["avg"].setVisible(not one)
        tl["lives"].setVisible(not one)
        from .. import hostintel
        lines = list(p["patterns"])
        lives = gifters.in_scope(self.bl, days=days, key=key)
        when = hostintel.hours_text(hostintel.usual_hours(lives, self.user))  # the hours they usually give at
        if when:
            lines.append(when)
        self.patterns.setText("\n".join("•  " + s for s in lines))
        self.chart_head.title.setText(tr("Running total inside this live") if one else tr("Diamonds per live"))
        pts = p["series"]
        self.chart.empty_text = tr("No gifts here") if not pts else tr("One point only: nothing to draw yet")
        self.chart.set_points(pts if len(pts) > 1 else [], tr("Diamonds"))
        self.lives_card.setVisible(not one)
        self.gifts_card.setVisible(one)
        if one:
            d = p["lives"][0] if p["lives"] else {"gifts": []}
            self.cur_gifts = d["gifts"]
            fill(self.gifts_t, [[ins.clock(g["pos"]), f"{g['gift']} ×{g['count']}", i18n.fmt_int(g["diamonds"]),
                                 " · ".join(x for x, on in ((tr("battle"), g["battle"]), (tr("guest on screen"), g["guest"])) if on) or "–"]
                                for g in d["gifts"]], max_rows=12)
        else:
            rows = [x for x in reversed(p["lives"]) if x["present"]]
            self.cur_lives = rows
            fill(self.lives_t, [[i18n.fmt_date(x["start"], "full_datetime"), i18n.fmt_int(x["diamonds"]),
                                 x["items"], x["comments"],
                                 tr("{m} min", m=f"{x['first_gift_min']:.0f}") if x["first_gift_min"] is not None else "–",
                                 tr("#{rank} of {n}", rank=x["rank"], n=x["gifters"]) if x["rank"] else "–", f"{x['share']:.0%}"]
                                for x in rows], max_rows=10)
        fill(self.fav_t, [[f["gift"], i18n.fmt_int(f["count"]), i18n.fmt_int(f["diamonds"]), f"{f['share']:.0%}"] for f in p["favourites"]],
             max_rows=8)

    def _open_live(self, row: int, _c: int) -> None:
        if 0 <= row < len(self.cur_lives):
            i = self.live_pick.findData(self.cur_lives[row]["key"])
            if i >= 0:
                self.live_pick.setCurrentIndex(i)
                self.scope.set("one")
                self.refresh()

    def _replay(self, row: int, _c: int) -> None:
        if not (0 <= row < len(self.cur_gifts)):
            return
        from .dive import goto_live
        key = self.live_pick.currentData()
        pos = self.cur_gifts[row]["pos"]
        goto_live(self.win, self.acc["id"], key, "replay")
        pane = self.win.page("live").pane
        if pane is not None and pane.view is not None:
            pane.view.jump(pos)


def open_gifter(win, acc: dict | None, user: dict | None, key: str | None = None) -> GifterWindow | None:
    """Open (and keep alive) a gifter profile; None when the account or person is unknown."""
    if not acc or as_person(user) is None:
        return None
    w = GifterWindow(win, acc, user, key)
    keep = getattr(win, "_gifters", [])
    keep.append(w)
    win._gifters = keep
    w.destroyed.connect(lambda *_: keep.remove(w) if w in keep else None)
    w.show()
    w.raise_()
    w.activateWindow()
    return w
