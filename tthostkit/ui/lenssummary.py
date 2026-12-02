"""The Summary of an Analytics lens: the first thing shown when a lens is picked.

Nothing here works anything out again. A summary is put together from the views the lens already has (see
views.py: a view is a question, its answer in sentences, headline numbers, a chart and tables): the first
sentence of each view's answer, its first headline number, and the first chart any of them drew. Every
piece carries a "See more" link that opens the view it came from.

`summarise` is plain data in, plain data out (it is run on a helper thread); `SummaryPanel` draws it."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from . import icons, rtl
from .widgets import (SEG_ICONS, AreaChart, Card, CardHeader, Doing, ElideLabel, EmptyState, T, button, flatten, label,
                      reflow_row)
from ..i18n import tr, N_

HEADLINES = 3   # the answers a summary leads with

# What the lens's own panels hold, for the views that are not made by views.py (they have no answer to quote).
ABOUT = {
    "broadcasts": N_("Every saved live: its numbers, minute by minute, highlights, clips, replay and exports."),
    "scorecard": N_("How the lives are going: reach, engagement, money, growth, loyalty and battles."),
    "times": N_("The days and hours your lives have done best, from your own broadcasts."),
    "supporters": N_("Everyone who gifted or chatted, across every live, with their history."),
    "gifters": N_("Every gifter: who is rising, who is slipping away and who came back."),
    "gifts": N_("Which gifts were sent, how often, by whom and what they were worth."),
    "followers": N_("What brought followers in, and who followed or left."),
    "posts": N_("Each post's views over its first days. Pick a post to see its curve."),
    "guests": N_("What happened while each guest was on screen."),
    "reports": N_("A one-page report, a PDF or year-in-review cards to send, keep or post."),
}

class _Shown(dict):
    """A table of (icon, title, text) whose texts are marked for translation: reading an entry gives it in the
    language in use at that moment, so whoever draws it needs no tr() of their own."""

    @staticmethod
    def _now(entry):
        return (entry[0], tr(entry[1]), tr(entry[2])) if isinstance(entry, tuple) and len(entry) == 3 else entry

    def __getitem__(self, key):
        return self._now(super().__getitem__(key))

    def get(self, key, default=None):
        return self._now(super().get(key, default))


# What a lens says when there is nothing in it yet: (icon, title, how it fills). Read with [] or .get():
# the texts come out translated (a fallback given to .get() too).
LENS_EMPTY = _Shown({
    "overview": ("chart", N_("Nothing to sum up yet"),
                 N_("The overview fills in after the first saved live: watch an account while it is live with "
                    "\"Save chat logs\" on, and its numbers appear here.")),
    "host": ("radio", N_("No lives saved yet"),
             N_("Each live the app is connected to is saved with its chat, gifts and viewers. After the first one you "
                "will see here how the lives are going and what to repeat.")),
    "postlens": ("film", N_("No posts saved yet"),
                 N_("Posts are saved when the app checks this account's profile. Their view counts are read again over "
                    "the following days, and the post views fill in from those readings.")),
    "gifterlens": ("gift", N_("No gifts saved yet"),
                   N_("Gifts are counted from the lives the app was connected to. After a live with gifts you will see "
                      "here who gives, when, and who to win back.")),
    "audience": ("users", N_("No audience to describe yet"),
                 N_("Who watches, chats, follows and comes back is worked out from saved lives. It fills in after the "
                    "first live the app was connected to.")),
    "reports": ("download", N_("Nothing to report yet"),
                N_("Reports are made from saved lives. After the first one you can make a one-page report, a PDF or "
                   "share cards here.")),
})
EMPTY_FALLBACK = ("chart", N_("Nothing here yet"), N_("This fills in after the first live the app was connected to."))


@dataclass
class Item:
    """One view of a lens, as the summary shows it."""
    key: str
    name: str                 # the tab's name
    kind: str = "panel"       # "view": made by views.py; "panel": one of the page's own panels
    question: str = ""        # the view's title
    answer: str = ""          # the first sentence of its answer, or what the panel holds
    value: str = ""           # its first headline number...
    value_label: str = ""     # ...and what that number is
    value_note: str = ""
    empty: bool = True        # the view has nothing to show yet
    failed: bool = False      # it could not be worked out


@dataclass
class LensSummary:
    lens: str
    name: str
    items: list[Item] = field(default_factory=list)
    headlines: list[Item] = field(default_factory=list)
    chart: object | None = None      # a views.Chart
    chart_key: str = ""
    chart_name: str = ""

    @property
    def empty(self) -> bool:
        return not self.headlines


def summarise(lens: str, name: str, tabs: list[tuple[str, str]], built: dict[str, object]) -> LensSummary:
    """The summary of a lens from its views. built: tab key -> its View, or an Exception when it could not be
    made; a tab that is not in it is one of the page's own panels."""
    s = LensSummary(lens, name)
    for key, tab_name in tabs:
        v = built.get(key)
        if key not in built:
            s.items.append(Item(key, tab_name, "panel", answer=tr(ABOUT.get(key, ""))))
            continue
        if v is None or isinstance(v, BaseException):
            s.items.append(Item(key, tab_name, "view", answer=tr("This view could not be worked out just now."), failed=True))
            continue
        tile = v.tiles[0] if v.tiles else None
        it = Item(key, tab_name, "view", question=flatten(v.title), answer=flatten(v.answer[0]) if v.answer else "",
                  value=str(tile.value) if tile else "", value_label=tile.label if tile else "",
                  value_note=tile.note if tile else "", empty=bool(v.empty))
        s.items.append(it)
        if not it.empty and it.answer and len(s.headlines) < HEADLINES:
            s.headlines.append(it)
        if s.chart is None and not it.empty and v.chart is not None and len(v.chart.points) > 1:
            s.chart, s.chart_key, s.chart_name = v.chart, key, tab_name
    return s


def _clear(lay) -> None:
    while lay.count():
        it = lay.takeAt(0)
        w_ = it.widget()
        if w_ is not None:
            w_.setParent(None)
            w_.deleteLater()
        elif it.layout() is not None:
            _clear(it.layout())


def roomy(es: QWidget, width: int = 380) -> QWidget:
    """Kept for the places that call it. It used to set an empty state's sentence to one width and the height its
    words need there, because a wrapped label lost its last lines inside a stack or a scrolling page."""
    return es   # EmptyState now gives its own wrapped text the height it needs (widgets.WrapLabel): nothing to do here


def see_more(name: str, go: Callable[[], None], text: str = "") -> QWidget:
    text = text or tr("See more")
    b = button(text, rtl.icon_name("chevron-right"), "ghost", tr("Open {name}", name=name))
    b.setAccessibleName(f"{text}: {name}")
    # the arrow after the words: a button draws its icon first, so it is laid out against the reading direction
    b.setLayoutDirection(Qt.LeftToRight if rtl.is_rtl() else Qt.RightToLeft)
    b.clicked.connect(lambda _=False: go())
    return b


class SummaryPanel(QWidget):
    """Draws a lens's summary, or what stands in for it: a line saying it is being worked out, or an empty
    state saying what will appear and how to get it."""

    def __init__(self):
        super().__init__()
        self.v = QVBoxLayout(self)
        self.v.setContentsMargins(0, 0, 0, 0)
        self.v.setSpacing(10)
        self.state = ""                    # "summary", "loading" or "empty"
        self.shown: LensSummary | None = None
        self.shown_for: object = None      # whose summary this is (the page's own mark)
        self.links: dict[str, QWidget] = {}   # tab key -> the first link that opens it

    def _reset(self, state: str) -> None:
        _clear(self.v)
        self.state, self.shown, self.links = state, None, {}

    # -- loading and empty --------------------------------------------------------------------
    def show_loading(self, title: str, text: str) -> None:
        self._reset("loading")
        self.shown_for = None
        c = Card()
        c.add(label(title, "h2"))
        d = Doing("muted")
        d.say(text, busy=True)
        c.add(d)
        c.add(label(tr("The headline answers of this lens appear here, each with a link to its full view. "
                    "The views underneath can be opened meanwhile."), "small", wrap=True))
        self.v.addWidget(c)
        self.v.addStretch(1)

    def show_empty(self, icon: str, title: str, text: str, action: QWidget | None = None) -> None:
        self._reset("empty")
        self.shown_for = None
        c = Card()
        c.add(roomy(EmptyState(icon, title, text, action)))
        self.v.addWidget(c)
        self.v.addStretch(1)

    # -- the summary ----------------------------------------------------------------------------
    def show_summary(self, s: LensSummary, go: Callable[[str], None], sub: str = "", mark: object = None,
                     empty_action: QWidget | None = None, empty: tuple[str, str, str] | None = None) -> None:
        from .viewpanel import Bars
        self._reset("summary")
        self.shown, self.shown_for = s, mark
        head = QHBoxLayout()   # one line: what this is, and whose
        head.setContentsMargins(2, 2, 2, 0)
        head.setSpacing(10)
        head.addWidget(label(tr("{name} summary", name=s.name), "h2"))
        who = ElideLabel(sub, "small", Qt.ElideRight)
        who.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        head.addWidget(who, 1)
        self.v.addLayout(head)
        if s.empty:
            icon, title, text = empty or LENS_EMPTY.get(s.lens, EMPTY_FALLBACK)
            c = Card()
            c.add(roomy(EmptyState(icon, title, text, empty_action, compact=True)))
            self.v.addWidget(c)
        else:
            host, row = reflow_row(need=640, spacing=10)
            for it in s.headlines:
                row.addWidget(self._headline(it, go), 1)
            self.v.addWidget(host)
        if s.chart is not None:
            cc = Card()
            link = see_more(s.chart_name, lambda k=s.chart_key: go(k))
            cc.add(CardHeader(s.chart.label or s.chart_name, "chart", tr("From {chart_name}", chart_name=s.chart_name), [link]))
            if s.chart.kind == "line":
                ch = AreaChart()
                ch.floor = 0
                ch.set_points(s.chart.points, s.chart.label)
            else:
                ch = Bars()
                ch.set_points(s.chart.points)
            ch.setMinimumHeight(130)
            ch.setMaximumHeight(170)
            cc.add(ch)
            self.v.addWidget(cc)
        self.v.addWidget(self._all_views(s, go))
        self.v.addStretch(1)

    def _headline(self, it: Item, go: Callable[[str], None]) -> QWidget:
        c = Card()
        cap = QHBoxLayout()
        cap.setSpacing(6)
        ic = QLabel()
        ic.setPixmap(icons.pixmap(SEG_ICONS.get(it.key, "chart"), T().accent, 14))
        cap.addWidget(ic)
        cap.addWidget(ElideLabel(it.name, "statlabel", Qt.ElideRight), 1)
        c.add(cap)
        if it.value:
            num = QHBoxLayout()
            num.setSpacing(8)
            num.addWidget(label(it.value, "stat"))
            what = ElideLabel(it.value_label + (f" · {it.value_note}" if it.value_note else ""), "small", Qt.ElideRight)
            what.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
            num.addWidget(what, 1)
            c.add(num)
        ans = label(it.answer, "", wrap=True, sel=True)
        ans.setTextFormat(Qt.PlainText)
        ans.setToolTip(it.question)
        c.add(ans)
        c.lay.addStretch(1)
        link = see_more(it.name, lambda k=it.key: go(k))
        self.links.setdefault(it.key, link)
        c.lay.addWidget(link, 0, Qt.AlignLeft)
        return c

    def _all_views(self, s: LensSummary, go: Callable[[str], None]) -> QWidget:
        c = Card()
        c.add(CardHeader(tr("Everything in {name}", name=s.name), "list", tr("Each view in full")))
        g = QGridLayout()
        g.setHorizontalSpacing(10)
        g.setVerticalSpacing(2)
        g.setColumnStretch(2, 1)
        for r, it in enumerate(s.items):
            ic = QLabel()
            ic.setPixmap(icons.pixmap(SEG_ICONS.get(it.key, "chart"), T().text2, 14))
            g.addWidget(ic, r, 0, Qt.AlignVCenter)
            nm = label(it.name, "h3")
            nm.ensurePolished()   # measured in its own (heavier) font, so the name keeps clear of the text beside it
            nm.setMinimumWidth(nm.sizeHint().width() + 8)
            g.addWidget(nm, r, 1, Qt.AlignVCenter)
            g.addWidget(ElideLabel(it.answer or it.question, "muted", Qt.ElideRight), r, 2)
            link = see_more(it.name, lambda k=it.key: go(k), tr("Open"))
            self.links.setdefault(it.key, link)
            g.addWidget(link, r, 3, Qt.AlignVCenter | Qt.AlignRight)
        c.add(g)
        return c
