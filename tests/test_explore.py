"""Analytics → Explore: the facts made from lives, slicing, drilling, saved specs, and the screen itself."""
from __future__ import annotations

import os
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tthostkit import explore as ex  # noqa: E402

DAY = 86400.0


def _t(y, mo, d, h, mi=0):
    return time.mktime((y, mo, d, h, mi, 0, 0, 0, -1))


def U(i, name):
    return {"id": str(100 + i), "handle": name.lower(), "nickname": name}


def live(key, start, minutes, events):
    return {"key": key, "start": start, "end": start + minutes * 60, "events": events}


@pytest.fixture()
def lives():
    a = _t(2026, 11, 7, 19)    # a Saturday evening
    b = _t(2026, 11, 10, 8)    # a Tuesday morning
    ev_a = [
        {"t": "gift", "ts": a + 60, "user": U(1, "Dee"), "gift": "Rose", "count": 5, "diamonds": 5},
        {"t": "gift", "ts": a + 600, "user": U(1, "Dee"), "gift": "Lion", "count": 1, "diamonds": 2999},
        {"t": "gift", "ts": a + 700, "user": U(2, "Ivo"), "gift": "Rose", "count": 1, "diamonds": 1},
        {"t": "comment", "ts": a + 30, "user": U(2, "Ivo"), "text": "hi"},
        {"t": "comment", "ts": a + 90, "user": U(3, "Gus"), "text": "love it"},
        {"t": "follow", "ts": a + 120, "user": U(4, "Ana")},
        # a battle from minute 9 to minute 13 (the Lion and Ivo's Rose fall in it)
        {"t": "battle", "id": "b1", "ts": a + 540, "start": a + 540, "duration": 240, "status": "running",
         "sides": [{"id": "1", "score": 0, "mine": True}, {"id": "2", "score": 0}]},
        {"t": "battle", "id": "b1", "ts": a + 780, "status": "ended",
         "sides": [{"id": "1", "score": 3000, "mine": True}, {"id": "2", "score": 10}]},
        # a guest on screen from minute 10 to minute 20
        {"t": "guests", "ts": a + 600, "guests": [{"key": "g1", "id": "9", "handle": "guest", "joined": a + 600}]},
        {"t": "guests", "ts": a + 1200, "guests": [{"key": "g1", "id": "9", "handle": "guest", "joined": a + 600, "left": a + 1200}]},
    ]
    ev_b = [
        {"t": "gift", "ts": b + 300, "user": U(2, "Ivo"), "gift": "Heart", "count": 2, "diamonds": 10},
        {"t": "comment", "ts": b + 320, "user": U(1, "Dee"), "text": "morning"},
        {"t": "share", "ts": b + 400, "user": U(3, "Gus")},
    ]
    return [live("A", a, 30, ev_a), live("B", b, 20, ev_b)]


def test_facts_know_battles_guests_and_their_live(lives):
    fs = ex.facts(lives, "nova.demo")
    gifts = [f for f in fs if f.kind == "gift"]
    assert [(f.gift, f.diamonds, f.items) for f in gifts] == [("Rose", 5, 5), ("Lion", 2999, 1), ("Rose", 1, 1), ("Heart", 10, 2)]
    assert [f.battle for f in gifts] == [False, True, True, False]
    assert [f.guest for f in gifts] == [False, True, True, False]
    assert {f.account for f in fs} == {"nova.demo"}
    ls = [f for f in fs if f.kind == "live"]
    assert [(f.live, f.diamonds, round(f.hours, 2), f.battle, f.guest) for f in ls] == [("A", 3005, 0.5, True, True), ("B", 10, 0.33, False, False)]
    assert sum(1 for f in fs if f.kind == "comment") == 3 and sum(1 for f in fs if f.kind == "follow") == 1
    assert sum(1 for f in fs if f.kind == "share") == 1


def test_a_two_way_slice_adds_up_and_remembers_what_is_behind_each_cell(lives):
    fs = ex.facts(lives)
    s = ex.slice_(fs, {"subject": "gift", "measure": "diamonds", "rows": "weekday", "cols": "battle"})
    tue, sat = s.rows                                                # weekdays in their own order, Monday first
    assert "Sat" in sat and "Tue" in tue
    assert s.cols == ["yes", "no"]
    assert s.cell(sat, "yes") == 3000 and s.cell(sat, "no") == 5 and s.cell(tue, "no") == 10
    assert s.row_totals[sat] == 3005 and s.col_totals["yes"] == 3000 and s.total == 3015
    assert s.lives == 2 and s.count == 4
    assert [f.gift for f in ex.drill(s, sat, "yes")] == ["Rose", "Lion"]     # newest first
    assert len(ex.drill(s, sat, None)) == 3 and len(ex.drill(s, None, "no")) == 2


def test_measures_people_per_live_share_and_value(lives):
    fs = ex.facts(lives)
    one = lambda m, **k: ex.slice_(fs, dict({"subject": "gift", "measure": m, "rows": "person", "cols": ""}, **k))  # noqa: E731
    people = one("people", rows="weekday")
    assert sorted(people.row_totals.values()) == [1, 2] and people.total == 2
    per = one("per_live")
    assert per.row_totals["@dee"] == 3004 and per.row_totals["@ivo"] == 5.5    # Ivo gave in two lives
    share = one("share")
    assert round(share.row_totals["@dee"], 4) == round(3004 / 3015, 4) and round(share.total, 6) == 1.0
    value = ex.slice_(fs, {"subject": "gift", "measure": "value", "rows": "gift"}, rate=0.01)
    assert round(value.row_totals["Lion"], 2) == 29.99
    assert value.rows[0] == "Lion"                         # names are ranked by size, biggest first


def test_filters_keep_only_what_they_say(lives):
    fs = ex.facts(lives)
    base = {"subject": "gift", "measure": "count", "rows": "gift"}
    assert ex.slice_(fs, dict(base, battle="yes")).total == 2
    assert ex.slice_(fs, dict(base, guest="no")).total == 2
    assert ex.slice_(fs, dict(base, min_diamonds=100)).rows == ["Lion"]
    assert ex.slice_(fs, dict(base, person="@ivo")).total == 2
    assert ex.slice_(fs, dict(base, gift="rose")).total == 2
    nothing = ex.slice_(fs, dict(base, person="nobody"))
    assert nothing.count == 0 and nothing.rows == [] and nothing.total == 0


def test_time_dimensions_keep_their_own_order(lives):
    fs = ex.facts(lives)
    m = ex.slice_(fs, {"subject": "gift", "measure": "diamonds", "rows": "minute"})
    assert m.rows == ["0–10", "10–20"] and m.row_totals["10–20"] == 3000
    sizes = ex.slice_(fs, {"subject": "gift", "measure": "count", "rows": "giftsize"})
    assert sizes.rows == ["1", "2–9", "10–99", "1,000+"]
    tod = ex.slice_(fs, {"subject": "comment", "measure": "count", "rows": "timeofday"})
    assert tod.rows == ["06–10", "18–22"]


def test_many_names_end_in_other(lives):
    a = lives[0]["start"]
    many = [live("M", a, 60, [{"t": "gift", "ts": a + i, "user": U(i, f"P{i:02d}"), "gift": "Rose", "count": 1, "diamonds": 100 - i}
                              for i in range(40)])]
    s = ex.slice_(ex.facts(many), {"subject": "gift", "measure": "diamonds", "rows": "person"})
    assert len(s.rows) == ex.TOP_ROWS and s.rows[-1] == "Other" and s.rows[0] == "@p00"
    assert s.total == sum(100 - i for i in range(40)) == sum(s.row_totals.values())


def test_an_old_or_broken_saved_spec_never_breaks_the_page():
    assert ex.check({}) == ex.DEFAULT
    got = ex.check({"subject": "comment", "measure": "diamonds", "rows": "gift", "cols": "gift", "battle": "maybe", "min_diamonds": "x", "extra": 1})
    assert got["subject"] == "comment" and got["measure"] == "count" and got["rows"] == "weekday" and got["cols"] == ""
    assert ex.check({"rows": "gift"})["cols"] == ""                  # a spec that names no columns has none
    assert got["battle"] == "" and got["min_diamonds"] == 0 and "extra" not in got
    assert ex.check({"subject": "nonsense"})["subject"] == "gift"
    for _name, spec in ex.STARTERS:
        assert ex.check(spec) == dict(ex.DEFAULT, **spec)


def test_titles_numbers_and_what_stands_out(lives):
    assert ex.title_of(ex.check({"subject": "gift", "measure": "diamonds", "rows": "weekday", "cols": "timeofday"})) == "Diamonds by weekday and time of day"
    assert ex.title_of(ex.check({"subject": "gift", "measure": "per_live", "rows": "segment"})) == "Diamonds per live by gifter segment"
    assert ex.title_of(ex.check({"subject": "comment", "measure": "count", "rows": "hour"})) == "Comments by hour"
    assert ex.fmt(0.1234, "share") == "12.3%" and ex.fmt(2999, "diamonds") == "2,999" and ex.fmt(29.99, "value", "$") == "$29.99"
    fs = ex.facts(lives)
    s = ex.slice_(fs, {"subject": "gift", "measure": "diamonds", "rows": "gift", "cols": "battle"})
    r, c, times = ex.standout(s)
    assert (r, c) == ("Lion", "yes") and times > 100
    assert ex.standout(ex.slice_(fs, {"subject": "gift", "measure": "diamonds", "rows": "weekday"})) is None   # two cells: nothing to single out


def test_a_year_of_a_busy_account_slices_quickly():
    """Measured, not assumed: 300 lives of 3,000 events each (900,000 facts)."""
    import random
    rnd = random.Random(3)
    start = _t(2025, 12, 1, 18)
    names = [U(i, f"V{i}") for i in range(400)]
    gifts = [("Rose", 1), ("Heart", 5), ("Doughnut", 30), ("Corgi", 299), ("Lion", 2999)]
    ls = []
    for n in range(300):
        s0 = start + n * DAY * 1.2
        ev = []
        for k in range(3000):
            ts = s0 + k * 1.2
            if k % 3 == 0:
                g, d = rnd.choice(gifts)
                ev.append({"t": "gift", "ts": ts, "user": rnd.choice(names), "gift": g, "count": 1, "diamonds": d})
            else:
                ev.append({"t": "comment", "ts": ts, "user": rnd.choice(names), "text": "x"})
        ls.append(live(f"L{n}", s0, 60, ev))
    t0 = time.perf_counter()
    fs = ex.facts(ls)
    t1 = time.perf_counter()
    s = ex.slice_(fs, {"subject": "gift", "measure": "diamonds", "rows": "person", "cols": "timeofday"})
    t2 = time.perf_counter()
    assert s.count == 300_000 and len(s.rows) == ex.TOP_ROWS
    print(f"facts {t1 - t0:.2f} s, slice {t2 - t1:.2f} s")
    # a slice of a year's gifts. Measured: 0.9 s on the developer's PC, 4.5 s on GitHub's Mac build machine
    # (2.3.0). The bound catches a slice that has become many times slower, not a slow machine.
    assert t2 - t1 < 20.0


# -- the screen ----------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


class FakePage:
    def __init__(self, prev=None):
        self.prev = prev
        self.win = None

    def _rate(self):
        return 0.005, "$"

    def _hb_prev(self, _aid):
        return self.prev

    def open_supporter(self, *_a):   # the people menu of a list asks the page for this
        pass


def test_the_panel_draws_a_slice_lists_a_cell_and_saves_a_view(app, lives, monkeypatch):
    from tthostkit.ui import explore as ui, widgets
    monkeypatch.setattr(widgets, "_UI_STATE", {})
    monkeypatch.setattr(widgets, "save_ui_state", lambda: None)
    monkeypatch.setattr(ui, "save_ui_state", lambda: None)
    p = ui.ExplorePanel()
    p.load(FakePage(), {"id": 1, "handle": "nova.demo"}, lives)
    assert p.s.spec == ex.check(ex.DEFAULT) and p.s.total == 3015
    assert p.res_head.title.text() == "Diamonds by weekday and time of day"
    assert not p.grid.isHidden() and p.bars.isHidden()                  # two dimensions: a heat map
    sat = next(r for r in p.s.rows if "Sat" in r)
    p._picked(sat, "18–22")
    assert [f.gift for f in p.drill_rows] == ["Rose", "Lion", "Rose"]
    assert p.drill.rowCount() >= 3
    p._use({"subject": "gift", "measure": "diamonds", "rows": "gift"})      # one dimension: bars
    assert not p.bars.isHidden() and p.grid.isHidden()
    p._pick_row(0)
    assert {f.gift for f in p.drill_rows} == {"Lion"}
    p.subject.setCurrentIndex(p.subject.findData("comment"))           # a new subject keeps what it can
    assert p.spec["subject"] == "comment" and p.spec["measure"] == "count" and p.s.total == 3
    assert not p.gift.isEnabled() and not p.min_d.isEnabled()
    monkeypatch.setattr(ui.QInputDialog, "getText", lambda *a, **k: ("Chat by weekday", True))
    p._save()
    assert widgets.ui_state()[ui.SAVED] == [{"name": "Chat by weekday", "spec": dict(p.spec)}]
    assert widgets.ui_state()[ui.LAST] == dict(p.spec)


def test_the_drilled_cell_survives_the_page_asking_again(app, lives, monkeypatch):
    """Analytics hands the lives over again (a minute passed, a live in progress): what is being read stays."""
    from tthostkit.ui import explore as ui, widgets
    monkeypatch.setattr(widgets, "_UI_STATE", {})
    monkeypatch.setattr(ui, "save_ui_state", lambda: None)
    p = ui.ExplorePanel()
    page = FakePage()
    p.load(page, {"id": 1, "handle": "nova.demo"}, lives)
    p._use({"subject": "gift", "measure": "diamonds", "rows": "gift", "cols": "battle"})
    p._picked("Lion", "yes")
    assert [f.gift for f in p.drill_rows] == ["Lion"]
    p.load(page, {"id": 1, "handle": "nova.demo"}, lives)            # the same lives: nothing is redrawn
    assert [f.gift for f in p.drill_rows] == ["Lion"]
    more = [dict(lives[0], events=lives[0]["events"] + [{"t": "gift", "ts": lives[0]["start"] + 650, "user": U(5, "Kai"),
                                                         "gift": "Lion", "count": 1, "diamonds": 2999}]), lives[1]]
    p.load(page, {"id": 1, "handle": "nova.demo"}, more)             # new gifts: drawn again, the cell kept
    assert [f.gift for f in p.drill_rows] == ["Lion", "Lion"] and p.grid.sel == ("Lion", "yes")


def test_the_panel_compares_with_the_period_before(app, lives, monkeypatch):
    from tthostkit.ui import explore as ui, widgets
    monkeypatch.setattr(widgets, "_UI_STATE", {})
    monkeypatch.setattr(ui, "save_ui_state", lambda: None)
    p = ui.ExplorePanel()
    p.load(FakePage(prev=[lives[1]]), {"id": 1, "handle": "nova.demo"}, lives)
    p.show_as.setCurrentIndex(p.show_as.findData("table"))
    p._use({"subject": "gift", "measure": "diamonds", "rows": "gift"})
    heads = [p.table.horizontalHeaderItem(i).text() for i in range(p.table.columnCount())]
    assert heads[-2:] == ["Period before", "Change"]
    rows = {p.table.item(r, 0).text(): [p.table.item(r, c).text() for c in range(p.table.columnCount())] for r in range(p.table.rowCount())}
    assert rows["Heart"][-1] == "no change" and rows["Lion"][-1] == "new"
    assert "on the period before" in p.say.text()


def test_every_lens_and_view_of_analytics_has_a_symbol():
    """Each tab of Analytics carries a symbol (widgets.SEG_ICONS); a new lens or view without one stands out."""
    from tthostkit.ui import icons
    from tthostkit.ui.pages.insights import LENSES
    from tthostkit.ui.widgets import SEG_ICONS
    keys = [k for k, _n, _t in LENSES] + [t for _k, _n, tabs in LENSES for t, _x in tabs]
    missing = [k for k in keys if k not in SEG_ICONS]
    assert not missing, f"give these a symbol in widgets.SEG_ICONS: {missing}"
    unknown = {k: SEG_ICONS[k] for k in keys if SEG_ICONS[k] not in icons.P}
    assert not unknown, f"these symbols are not drawn by ui/icons.py: {unknown}"
