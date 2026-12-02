"""Host and editor tool panels shown as tabs on the Insights page, plus the supporter dialog.
All numbers come from `hostkit` (pure, unit tested); these classes only display them."""
from __future__ import annotations

import time

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import (QDialog, QGridLayout, QHBoxLayout, QLabel, QPlainTextEdit, QTabWidget, QVBoxLayout,
                               QWidget)

from ... import hostdata, hostkit
from ... import insights as ins
from ...logic import human_ago, human_count, human_duration
from ...recorder import safe_name
from .. import rtl, theme
from ..widgets import TileLayout, AreaChart, Card, CardHeader, EmptyState, Pill, button, flatten, label
from .insights import fill, make_table, person
from ... import i18n
from ...i18n import ntr, tr


def day(ts) -> str:
    return i18n.strftime("%d %b %Y %H:%M", ts) if ts else "–"


def span(seconds) -> str:
    """Plain words for a length of time: '24 hours', '2 days', '10 minutes'."""
    s = int(seconds or 0)
    for size in (86400, 3600, 60):
        if s >= size and s % size == 0 or s >= size * 2:
            n = round(s / size)
            if size == 86400:
                return ntr("{n} day", "{n} days", n, n=n)
            if size == 3600:
                return ntr("{n} hour", "{n} hours", n, n=n)
            return ntr("{n} minute", "{n} minutes", n, n=n)
    return tr("{n} seconds", n=s)


def pct(x) -> str:
    return f"{100 * float(x or 0):.0f}%"


def versus(with_, without, decimals: int) -> str:
    """Two numbers side by side, as the guest tables show them: '12.5 vs 9.0'."""
    # i18n: a number with a guest on screen, then the same number without the guest
    return tr("{a} vs {b}", a=i18n.fmt_num(with_, decimals), b=i18n.fmt_num(without, decimals))


class Tile(Card):
    def __init__(self, caption: str):
        super().__init__(pad=14, spacing=2)
        self.value = label("–", "h2")
        self.add(self.value)
        self.add(label(caption, "small"))


class Bars(QWidget):
    """Tiny bar chart (hours of the day, weekdays)."""

    def __init__(self, labels: list[str]):
        super().__init__()
        self.labels, self.vals = labels, [0] * len(labels)
        self.setFixedHeight(120)
        rtl.keep_ltr(self)   # hours of the day and days of the week run left to right in every language

    def set(self, vals: list[int]):
        self.vals = list(vals)[: len(self.labels)] + [0] * max(0, len(self.labels) - len(vals))
        self.update()

    def paintEvent(self, _e):
        t = theme.current()
        p = rtl.painter(self)
        p.setRenderHint(QPainter.Antialiasing)
        n = len(self.labels)
        w = self.width() / n
        top = max(self.vals) or 1
        f = QFont(self.font())
        f.setPixelSize(10)
        p.setFont(f)
        for i, v in enumerate(self.vals):
            h = (self.height() - 22) * v / top
            r = QRectF(i * w + 2, self.height() - 18 - h, max(2.0, w - 4), max(1.5, h))
            c = QColor(t.accent)
            c.setAlpha(255 if v == top and v else 140)
            p.setPen(Qt.NoPen)
            p.setBrush(c)
            p.drawRoundedRect(r, 3, 3)
            if n <= 8 or i % 3 == 0:
                p.setPen(QColor(t.muted))
                p.drawText(QRectF(i * w - 6, self.height() - 16, w + 12, 14), Qt.AlignCenter, self.labels[i])


class Panel(QWidget):
    """Base: a vertical stack of cards; `load(page, acc, hb)` fills it."""

    def __init__(self):
        super().__init__()
        self.v = QVBoxLayout(self)
        self.v.setContentsMargins(0, 0, 0, 0)
        self.v.setSpacing(10)

    def load(self, page, acc: dict, hb: list[dict]) -> None:  # pragma: no cover - overridden
        raise NotImplementedError


# ------------------------------------------------------------------------------------------- gifts
class GiftPanel(Panel):
    def __init__(self):
        super().__init__()
        self.analysis: dict | None = None
        tiles = TileLayout(min_width=150, spacing=12)  # as many across as fit, never off the edge
        self.tiles = {k: Tile(c) for k, c in (("diamonds", tr("Diamonds")), ("value", tr("Estimated value")),
                                              ("gifts", tr("Gifts")), ("gifters", tr("People who gifted")),
                                              ("avg", tr("Average gift")), ("dph", tr("Diamonds per live hour")))}
        for t in self.tiles.values():
            tiles.addWidget(t)
        self.v.addLayout(tiles)
        self.summary = label("", "", wrap=True)
        sc = Card(pad=16)
        self.export_btn = button(tr("Export CSV"), "download", "", tr("Save the gift tables for a spreadsheet"))
        sc.add(CardHeader(tr("What the gifts tell you"), "sparkles", "", [self.export_btn]))
        sc.add(self.summary)
        self.v.addWidget(sc)
        row = QHBoxLayout()
        row.setSpacing(10)
        c1 = Card()
        c1.add(CardHeader(tr("Top gifters"), "crown", tr("Share is of all diamonds")))
        self.top = make_table([tr("Viewer"), tr("Diamonds"), tr("Share"), tr("Gifts"), tr("Lives"), tr("Biggest gift"), tr("Last gift")])
        c1.add(self.top)
        row.addWidget(c1, 3, Qt.AlignTop)
        c2 = Card()
        c2.add(CardHeader(tr("Gift types"), "gift"))
        self.types = make_table([tr("Gift"), tr("Sent"), tr("Diamonds"), tr("Share"), tr("People")])
        c2.add(self.types)
        row.addWidget(c2, 2, Qt.AlignTop)
        self.v.addLayout(row)
        row2 = QHBoxLayout()
        row2.setSpacing(10)
        c3 = Card()
        c3.add(CardHeader(tr("Biggest single gifts"), "star"))
        self.big = make_table([tr("When"), tr("Viewer"), tr("Gift"), tr("Diamonds")])
        c3.add(self.big)
        row2.addWidget(c3, 1, Qt.AlignTop)
        c4 = Card()
        c4.add(CardHeader(tr("By broadcast"), "radio"))
        self.per = make_table([tr("Broadcast"), tr("Diamonds"), tr("Gifts"), tr("Gifters"), tr("Avg gift"), tr("Top gifter")])
        c4.add(self.per)
        row2.addWidget(c4, 1, Qt.AlignTop)
        self.v.addLayout(row2)
        row3 = QHBoxLayout()
        row3.setSpacing(10)
        c5 = Card()
        c5.add(CardHeader(tr("When gifts arrive"), "clock", tr("Diamonds by hour of the day (your local time)")))
        self.hours = Bars([f"{h:02d}" for h in range(24)])
        c5.add(self.hours)
        row3.addWidget(c5, 3, Qt.AlignTop)
        c6 = Card()
        c6.add(CardHeader(tr("By weekday"), "chart"))
        self.days = Bars(list(i18n.weekday_names(True)))
        c6.add(self.days)
        row3.addWidget(c6, 2, Qt.AlignTop)
        self.v.addLayout(row3)
        row4 = QHBoxLayout()
        row4.setSpacing(10)
        c7 = Card()
        c7.add(CardHeader(tr("Gift sizes"), "sliders", tr("How much comes from small and large gifts")))
        self.sizes = make_table([tr("Size (diamonds)"), tr("Gifts"), tr("Diamonds"), tr("Share")])
        c7.add(self.sizes)
        row4.addWidget(c7, 1, Qt.AlignTop)
        c8 = Card()
        c8.add(CardHeader(tr("Gifting streaks"), "trending-up", tr("Gifted in each of your latest lives")))
        self.segs = make_table([tr("Segment"), tr("People"), tr("Diamonds"), tr("Share"), tr("What it means")], stretch=4)
        self.streaks = make_table([tr("Viewer"), tr("Lives in a row")])
        c8.add(self.streaks)
        row4.addWidget(c8, 1, Qt.AlignTop)
        self.v.addLayout(row4)
        c9 = Card()
        c9.add(CardHeader(tr("Gifter segments"), "users", tr("Everyone who has gifted, sorted by how they give. "
                          "Use the three dots at the end of a gifter's row above and choose Gifter profile for one person in depth.")))
        c9.add(self.segs)
        self.v.addWidget(c9)
        self.v.addStretch(1)

    def load(self, page, acc, hb):
        rate, sym = page._rate()
        a = hostkit.gift_analysis(hb, rate, 5000)  # everyone; the table pages them 100 at a time
        self.analysis = a
        t = a.get("totals", {})
        self.tiles["diamonds"].value.setText(i18n.fmt_int(int(t.get('diamonds', 0))))
        self.tiles["value"].value.setText(ins.money(int(t.get("diamonds", 0)), rate, sym))
        self.tiles["gifts"].value.setText(i18n.fmt_int(int(t.get('gifts', 0))))
        self.tiles["gifters"].value.setText(i18n.fmt_int(int(t.get('gifters', 0))))
        self.tiles["avg"].value.setText(i18n.fmt_num(float(t.get('avg_gift_diamonds') or 0), 0))
        self.tiles["dph"].value.setText(i18n.fmt_num(float(t.get('diamonds_per_hour_live') or 0), 0))
        c, nv, tm = a.get("concentration", {}), a.get("new_vs_returning", {}), a.get("timing", {})
        lines = []
        if t.get("diamonds"):
            if (c.get("top5_share") or 0) > 0.7:
                lines.append(tr("Your top gifter gave {top1} of all diamonds; the top five gave {top5}. "
                                "Income leans heavily on a few people.",
                                top1=pct(c.get('top1_share')), top5=pct(c.get('top5_share'))))
            else:
                lines.append(tr("Your top gifter gave {top1} of all diamonds; the top five gave {top5}.",
                                top1=pct(c.get('top1_share')), top5=pct(c.get('top5_share'))))
            tot = (nv.get("diamonds_from_new") or 0) + (nv.get("diamonds_from_returning") or 0)
            if tot:
                lines.append(tr("{returning_gifters} returning gifters brought {pct} of diamonds; {new_gifters} first-time gifters brought the rest.", returning_gifters=nv.get('returning_gifters', 0), pct=pct((nv.get('diamonds_from_returning') or 0) / tot), new_gifters=nv.get('new_gifters', 0)))
            if tm.get("median_minutes_into_live_of_first_gift") is not None:
                lines.append(tr("The first gift usually arrives about {minutes} minutes in. {pct} of diamonds come in the first ten minutes and {pct2} in the last ten.", minutes=f"{float(tm['median_minutes_into_live_of_first_gift']):.0f}", pct=pct(tm.get('share_in_first_10_min')), pct2=pct(tm.get('share_in_last_10_min'))))
        self.summary.setText("\n".join(lines) or tr("No gifts have been recorded for this account yet."))
        fill(self.top, [[person(r), i18n.fmt_int(int(r['diamonds'])), pct(r.get("share")), r.get("gifts", 0), r.get("lives", 0),
                         (f"{(r.get('biggest_gift') or {}).get('gift', '')} · {i18n.fmt_int(int((r.get('biggest_gift') or {}).get('diamonds') or 0))}"
                          if r.get("biggest_gift") else "–"), human_ago(time.time() - r["last_ts"]) if r.get("last_ts") else "–"]
                        for r in a.get("top_gifters", [])], people=a.get("top_gifters", []), page=page)
        from .. import drill as dr
        dr.rows_are_gift_types(self.types, [r["gift"] for r in (a.get("by_gift") or [])])
        dr.rows_are_gift_sizes(self.sizes, hostkit.SIZE_BUCKETS)
        fill(self.types, [[r["gift"], r["count"], i18n.fmt_int(int(r['diamonds'])), pct(r.get("share")), r.get("senders", 0)]
                          for r in a.get("by_gift", [])[:40]])
        fill(self.big, [[day(r["ts"]), r.get("nickname") or "@" + (r.get("handle") or ""),
                         f"{r.get('gift')} ×{r.get('count', 1)}", i18n.fmt_int(int(r['diamonds']))]
                        for r in a.get("biggest_gifts", [])], people=a.get("biggest_gifts", []), page=page, person_col=1)
        fill(self.per, [[i18n.strftime("%a %d %b %H:%M", r["start"]), i18n.fmt_int(int(r['diamonds'])), r["gifts"],
                         r["gifters"], i18n.fmt_num(float(r.get('avg_gift') or 0), 0), r.get("top_gifter_nickname") or "–"]
                        for r in reversed(a.get("per_broadcast", []))][:40])
        fill(self.sizes, [[r["label"], r["gifts"], i18n.fmt_int(int(r['diamonds'])), pct(r.get("share"))]
                          for r in a.get("size_buckets", [])])
        from ... import gifters as gf
        seg = gf.segments(hb)
        fill(self.segs, [[tr(r["name"]), r["people"], i18n.fmt_int(int(r['diamonds'])), pct(r["share"]), tr(r["about"])]
                         for r in seg["rows"] if r["people"]])
        fill(self.streaks, [[person(r), r["consecutive_lives"]] for r in a.get("streaks", [])],
             people=a.get("streaks", []), page=page)
        self.hours.set(a.get("by_hour", []))
        self.days.set(a.get("by_weekday", []))
        if getattr(self, "_export_wired", False):  # replace the handler from the previous account
            self.export_btn.clicked.disconnect()
        self._export_wired = True
        self.export_btn.clicked.connect(lambda: page.write_export(
            f"{safe_name(acc['handle'])}_gifts.csv", hostkit.gift_analysis_csv(a), bom=True))


# --------------------------------------------------------------------------------------- followers
class FollowerPanel(Panel):
    def __init__(self):
        super().__init__()
        c = Card()
        c.add(CardHeader(tr("What brought followers in"), "users",
                         tr("Each new or lost follower is credited to the last live or post before it")))
        self.note = label("", "small", wrap=True)
        c.add(self.note)
        self.table = make_table([tr("When"), tr("Type"), tr("What"), tr("Gained"), tr("Lost"), tr("Net")], stretch=2)
        c.add(self.table)
        self.rest = label("", "muted", wrap=True)
        c.add(self.rest)
        self.v.addWidget(c)
        self.v.addStretch(1)

    def load(self, page, acc, hb):
        s = page.settings
        window = int(s.get("insights.attribution_window"))
        changes = hostdata.follower_changes(page.db, acc["id"])
        res = hostkit.follower_attribution(changes, hostdata.anchors(page.db, acc["id"], hb), window)
        every = int(s.get("monitor.relations_interval", acc.get("overrides")))
        counts = page.db.relation_counts(acc["id"], "followers")
        capped = (counts.get("current") or 0) >= int(s.get("relations.cap", acc.get("overrides")))
        note = [tr("How to read this: the follower list is re-read every {every}, so a change is known only to "
                   "within that time, and it is credited to the last live or post in the {window} before it.",
                   every=span(every), window=span(window))]   # whole sentences, one after the other
        if capped:
            note.append(tr("This list is at its size cap, so people leaving cannot be seen."))
        if not hostdata.follower_list_whole(page.db, acc["id"]):
            note.append(tr(hostdata.GAINS_NOTE))
        note.append(tr("For sharper results on your own account, give it a shorter follower list interval under "
                       "Accounts → Overrides. A first read only shows who already followed, so it is not counted as gains."))
        self.note.setText(" ".join(note))
        rows = [[day(a["ts"]), tr("Live") if a["kind"] == "live" else tr("Post"), flatten(a.get("title") or "")[:90],
                 f"+{a['gained']}" if a["gained"] else "0", f"-{a['lost']}" if a["lost"] else "0",
                 f"{a['net']:+d}" if a["net"] else "0"] for a in res.get("anchors", []) if a["gained"] or a["lost"]]
        fill(self.table, rows, max_rows=18)
        un = res.get("unattributed", {})
        if not changes:
            self.rest.setText(tr("No follower changes recorded yet. They appear after the follower list has been read "
                              "at least twice (Accounts → Followers → Sync)."))
        else:
            self.rest.setText(tr("{gained} gained and {lost} lost with no live or post in the window before them.", gained=un.get('gained', 0), lost=un.get('lost', 0)))


# ------------------------------------------------------------------------------------------- posts
class PostPerfPanel(Panel):
    def __init__(self):
        super().__init__()
        c = Card()
        c.add(CardHeader(tr("Post performance"), "film", tr("Ranked by views in the first day. Pick a post to see its curve.")))
        self.table = make_table([tr("Post"), tr("Published"), tr("Views"), tr("Likes"), tr("First day"), tr("First week"), tr("Views / hour now")])
        self.table.currentCellChanged.connect(lambda r, *_: self._pick(r))
        c.add(self.table)
        self.note = label("", "small", wrap=True)
        c.add(self.note)
        self.v.addWidget(c)
        cc = Card()
        self.chart_head = CardHeader(tr("Views over time"), "trending-up")
        cc.add(self.chart_head)
        self.chart = AreaChart()
        self.chart.setMinimumHeight(170)
        cc.add(self.chart)
        self.v.addWidget(cc)
        self.v.addStretch(1)
        self.rows: list[dict] = []

    def load(self, page, acc, hb):
        posts = {r["id"]: {"created_ts": r["created_ts"], "title": r["title"] or "", "url": r["url"] or ""}
                 for r in page.db.q("SELECT id, created_ts, title, url FROM posts WHERE account_id=?", (acc["id"],))}
        self.rows = hostkit.post_growth(page.db.post_samples(acc["id"]), posts)

        def n(v):
            return "–" if v is None else i18n.fmt_int(int(v))
        fill(self.table, [[flatten(r.get("title") or tr("(no caption)"))[:60], day(r.get("created_ts")), n(r.get("views")),
                           n(r.get("likes")), n(r.get("first_day_views")), n(r.get("first_week_views")),
                           n(r.get("views_per_hour_last"))] for r in self.rows], max_rows=10)
        every = int(page.settings.get("posts.sample_interval", acc.get("overrides")))
        self.note.setText(
            tr("Views and likes are noted every {span} for posts up to {days} days old. First-day and first-week numbers fill in once a post is that old and has been sampled since.", span=span(every), days=page.settings.get('posts.sample_days')) if self.rows else
            tr("No samples yet. They start with the next posts check and build up from there."))
        if self.rows:
            self.table.selectRow(0)
            self._pick(0)
        else:
            self.chart.set_points([])

    def _pick(self, row: int):
        if 0 <= row < len(self.rows):
            r = self.rows[row]
            # i18n: the heading of a chart, then the caption of the post it is about ("post" when it has none)
            self.chart_head.title.setText(tr("Views over time · {title}", title=flatten(r.get("title") or tr("post"))[:50]))
            self.chart.set_points([(t, v) for t, v in r.get("curve", []) if v is not None], tr("Views"))


# ------------------------------------------------------------------------------------------ guests
class GuestPanel(Panel):
    def __init__(self):
        super().__init__()
        c = Card()
        c.add(CardHeader(tr("Guests: what happened while they were on screen"), "user-plus"))
        self.explain = label("", "small", wrap=True)
        c.add(self.explain)
        self.table = make_table([tr("Guest"), tr("Broadcast"), tr("On screen"), tr("Viewers"), tr("Change"), tr("Comments / min"), tr("Diamonds / min")])
        c.add(self.table)
        self.none = label("", "muted", wrap=True)
        c.add(self.none)
        self.v.addWidget(c)
        c2 = Card()
        c2.add(CardHeader(tr("Shared audience between the hosts you watch"), "users",
                          tr("People who chatted or gifted in both hosts' lives")))
        self.overlap = make_table([tr("Host A"), tr("Host B"), tr("Shared chatters"), tr("Shared gifters"), tr("Overlap"), tr("Examples")], stretch=5)
        c2.add(self.overlap)
        self.onone = label("", "muted", wrap=True)
        c2.add(self.onone)
        self.v.addWidget(c2)
        self.v.addStretch(1)

    def load(self, page, acc, hb):
        rows, explain = [], ""
        for b in reversed(hb[-40:]):
            res = hostkit.guest_impact(b["events"], b["start"], b["end"])
            explain = explain or res.get("explain", "")
            for g in res.get("guests", []):
                if g.get("score") is None:
                    continue
                rows.append((g.get("score") or 0, g, [
                    person(g), i18n.strftime("%d %b %H:%M", b["start"]), tr("{m} min", m=f"{g['on_minutes']:.0f}"),
                    versus(g['viewers_with'], g['viewers_without'], 0), f"{g['viewers_change_pct']:+.0f}%",
                    versus(g['cpm_with'], g['cpm_without'], 1), versus(g['dpm_with'], g['dpm_without'], 1)]))
        rows.sort(key=lambda r: r[0], reverse=True)
        fill(self.table, [r[2] for r in rows], max_rows=14, people=[r[1] for r in rows], page=page)
        self.explain.setText(" ".join((   # two whole sentences, one after the other
            explain or tr("Each guest's time on screen is compared with the rest of the same broadcast."),
            tr("Numbers read as 'with the guest vs without'. Guests on screen under two minutes are left out."))))
        self.none.setText("" if rows else tr("No guests with at least two minutes on screen in the recorded broadcasts."))
        hosts = {}
        for a in page.db.accounts():
            ev = [e for b in hostdata.broadcasts(page.db, a["id"], 40) for e in b["events"]]
            if ev:
                hosts[a["handle"]] = ev
        ov = hostkit.audience_overlap(hosts) if len(hosts) > 1 else []
        fill(self.overlap, [["@" + r["a"], "@" + r["b"], r["shared_chatters"], r["shared_gifters"], f"{r['overlap_pct']:.0f}%",
                             ", ".join((t.get("nickname") or "@" + (t.get("handle") or "")) for t in r.get("top_shared", [])[:4])]
                            for r in ov if r["shared_chatters"] or r["shared_gifters"]], max_rows=10,
             people=[{"handle": r["a"]} for r in ov if r["shared_chatters"] or r["shared_gifters"]], page=page)
        self.onone.setText("" if ov else tr("This needs recorded lives from at least two of the hosts you watch."))


# --------------------------------------------------------------------------------- supporter dialog
class SupporterDialog(QDialog):
    """Everything known about one viewer, with a private note."""

    def __init__(self, page, acc: dict, user: dict, hb: list[dict]):
        super().__init__(page)
        self.page, self.key = page, str(user.get("id") or user.get("handle") or "")
        h = hostkit.supporter_history(self.key, hb)
        u = h.get("user") or user
        name = flatten(u.get("nickname") or u.get("handle") or tr("Viewer"))
        self.setWindowTitle(tr("{name} · supporter", name=name))
        self.resize(760, 640)
        rate, sym = page._rate()
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 18, 22, 16)
        v.setSpacing(12)
        top = QHBoxLayout()
        tv = QVBoxLayout()
        tv.setSpacing(2)
        t = label(name, "title")
        t.setTextFormat(Qt.PlainText)
        tv.addWidget(t)
        handle = u.get("handle") or ""
        rel = page.db.one("SELECT first_seen, gone_ts FROM relations WHERE account_id=? AND kind='followers' AND "
                          "(user_id=? OR handle=?)", (acc["id"], str(u.get("id") or ""), handle))
        follows = (tr("Not in the saved follower list") if rel is None else
                   tr("Stopped following around {day}", day=day(rel['gone_ts'])) if rel["gone_ts"] else
                   tr("Follows this account (first seen in the list {day})", day=day(rel['first_seen'])))
        tv.addWidget(label((i18n.isolate(f"@{handle}") + " · " if handle else "") + follows, "muted"))
        top.addLayout(tv, 1)
        quiet = {str(q.get("id")) for q in hostkit.gone_quiet(hb, int(page.settings.get("insights.quiet_after")))}
        if str(u.get("id") or "") in quiet:
            top.addWidget(Pill(tr("Gone quiet"), "warning"))
        if handle:
            b = button(tr("Browse"), "compass", "", tr("Open their TikTok in the in-app browser"))
            b.clicked.connect(lambda: (page.win.browse(handle), self.accept()))
            top.addWidget(b)
        v.addLayout(top)
        g = QGridLayout()
        g.setHorizontalSpacing(28)
        for i, (cap, val) in enumerate((
                (tr("Diamonds"), i18n.fmt_int(int(h.get('total_diamonds') or 0))),
                (tr("Est. value"), ins.money(int(h.get("total_diamonds") or 0), rate, sym)),
                (tr("Gifts"), i18n.fmt_int(int(h.get('total_gifts') or 0))),
                (tr("Comments"), i18n.fmt_int(int(h.get('total_comments') or 0))),
                # i18n: lives this viewer was in, of all the recorded lives: "3 of 12"
                (tr("Lives attended"), tr("{n} of {total}", n=h.get('lives_attended', 0), total=len(hb))),
                (tr("First seen"), day(h.get("first_seen"))), (tr("Last seen"), day(h.get("last_seen"))),
                (tr("Guest appearances"), str(len(h.get("guest_appearances", [])))))):
            g.addWidget(label(val, "h3"), 0 if i < 4 else 2, i % 4)
            g.addWidget(label(cap, "small"), 1 if i < 4 else 3, i % 4)
        v.addLayout(g)
        tabs = QTabWidget()
        gifts = make_table([tr("When"), tr("Gift"), tr("Diamonds")])
        fill(gifts, [[day(x["ts"]), f"{x.get('gift')} ×{x.get('count', 1)}", i18n.fmt_int(int(x.get('diamonds') or 0))]
                     for x in reversed(h.get("gifts", []))], max_rows=9)
        tabs.addTab(gifts, tr("Gifts ({count})", count=len(h.get('gifts', []))))
        com = make_table([tr("When"), tr("Comment")], stretch=1)
        fill(com, [[day(x["ts"]), flatten(x.get("text") or "")] for x in reversed(h.get("comments", []))], max_rows=9)
        tabs.addTab(com, tr("Comments ({count})", count=len(h.get('comments', []))))
        # i18n: table heading: whether this person was there, in the audience of that broadcast (a tick or a time goes under it)
        per = make_table([tr("Broadcast"), tr("There"), tr("Comments"), tr("Diamonds")])
        fill(per, [[i18n.strftime("%a %d %b %Y %H:%M", x["start"]), tr("Yes") if x.get("present") else "–",
                    x.get("comments", 0), i18n.fmt_int(int(x.get('diamonds') or 0))] for x in reversed(h.get("per_broadcast", []))],
             max_rows=9)
        tabs.addTab(per, tr("By broadcast"))
        v.addWidget(tabs, 1)
        shared = bool(page.settings.get("companion.enabled")) and bool(page.settings.get("companion.notes"))
        v.addWidget(label(tr("Note (people paired with the phone app can read it)") if shared else tr("Private note (only on this PC)"), "small"))
        from ... import notes
        self._seen = notes.viewer_note(page.db, self.key) if self.key else {"note": "", "ts": 0.0, "author": ""}
        self.note = QPlainTextEdit(self._seen["note"])   # self._seen: the note as it stood when this box showed it
        self.note.setPlaceholderText(tr("Birthday, what they like, what you promised them…"))
        self.note.setFixedHeight(70)
        v.addWidget(self.note)
        bb = QHBoxLayout()
        bb.addStretch(1)
        close = button(tr("Save and close"), "check", "primary", tr("Save the note and close"))
        close.clicked.connect(self.accept)
        bb.addWidget(close)
        v.addLayout(bb)

    def accept(self):
        if self.key and self.note.document().isModified():   # an untouched note is not written back over one changed from a phone
            from ... import notes
            while True:
                mine = self.note.toPlainText()
                out = notes.save_viewer_note(self.page.db, self.key, mine, "Owner", base=self._seen["ts"], must_match=True)
                if not out.get("conflict"):
                    break
                # someone (a helper on a phone) saved another text since this box was filled: nothing was written
                theirs = out["note"]
                choice = self._ask(theirs, notes.clean(mine, notes.NOTE_MAX))
                if choice == "back":
                    return                                   # the window stays open, with what was typed
                if choice == "theirs":
                    break                                    # their note stays as it is; this one is not saved
                self._seen = theirs                          # "mine": save over the note that was just shown
        super().accept()

    def _ask(self, theirs: dict, mine: str) -> str:
        """Show both notes; "mine", "theirs" or "back" (go on editing)."""
        box = NoteConflict(theirs, mine, self)
        box.exec()
        return box.choice


class NoteConflict(QDialog):
    """The note about a viewer was changed by someone else while the box on the PC was open: both texts, and the choice."""

    def __init__(self, theirs: dict, mine: str, parent=None):
        super().__init__(parent)
        from ..team import who
        self.choice = "back"
        self.setWindowTitle(tr("This note was changed"))
        self.setMinimumWidth(460)
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 18, 22, 16)
        v.setSpacing(8)
        by = who(theirs.get("author")) if theirs.get("author") else tr("the owner, on the PC")
        head = label("", "h3", wrap=True)
        head.setTextFormat(Qt.PlainText)                     # a helper's name is their own text
        head.setText(tr("{who} changed this note while this window was open. Nothing is saved yet: choose which to keep.", who=by))
        v.addWidget(head)
        for cap, text in ((tr("Their note"), theirs.get("note") or ""), (tr("Your note"), mine)):
            v.addWidget(label(cap, "small"))
            box = QPlainTextEdit(text)                       # always plain text
            box.setReadOnly(True)
            box.setPlaceholderText(tr("(cleared the note)"))
            box.setFixedHeight(84)
            box.setTabChangesFocus(True)
            box.setAccessibleName(cap)
            v.addWidget(box)
        row = QHBoxLayout()
        row.setSpacing(8)
        back = button(tr("Go back"), "", "",tr("Return to the window without saving, to change your note"))
        keep_theirs = button(tr("Keep theirs"), "", "", tr("Leave their note as it is. Yours is not saved"))
        keep_mine = button(tr("Keep mine"), "check", "primary", tr("Save your note in place of theirs"))
        for b, choice in ((back, "back"), (keep_theirs, "theirs"), (keep_mine, "mine")):
            b.setAccessibleName(b.text())
            b.setAutoDefault(False)
            b.clicked.connect(lambda _=False, c=choice: self._choose(c))
        row.addWidget(back)
        row.addStretch(1)
        row.addWidget(keep_theirs)
        row.addWidget(keep_mine)
        v.addLayout(row)

    def _choose(self, choice: str) -> None:
        self.choice = choice
        self.accept()


def quiet_card(page, hb: list[dict]) -> tuple[Card, int]:
    """'Gone quiet' list for the Supporters tab. Returns (card, how many)."""
    n = int(page.settings.get("insights.quiet_after"))
    rows = hostkit.gone_quiet(hb, n)
    c = Card()
    c.add(CardHeader(tr("Gone quiet"), "bell-off", tr("Top supporters who missed your last {n} lives. The arrow at the end of a row opens them.", n=n)))
    if rows:
        t = make_table([tr("Viewer"), tr("Why they matter"), tr("Diamonds"), tr("Comments"), tr("Lives"), tr("Last seen"), tr("Missed")])
        fill(t, [[person(r), r.get("why", ""), i18n.fmt_int(int(r['diamonds'])), r["comments"], r["lives"],
                  human_ago(time.time() - r["last_seen"]) if r.get("last_seen") else "–", r.get("missed", n)] for r in rows],
             max_rows=8, people=rows, page=page)
        t.on_double(lambda r, _c: page.open_supporter(rows[r]))
        c.add(t)
    else:
        c.add(label(tr("Nobody. Your top supporters have all been in a recent live."), "muted"))
    return c, len(rows)
