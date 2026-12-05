"""The Analytics page: a controls row that never wraps, a Summary per lens made from the lens's views on a helper
thread, tab rows that never shorten to icons, designed empty states, and the one lives list every page shares.
Also the Search and Activity pages' rows, which show what can be done with them."""
from __future__ import annotations

import asyncio
import random
import sys
import threading
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tthostkit import hostdata, views  # noqa: E402
from tthostkit.db import Database  # noqa: E402
from tthostkit.settings import Settings  # noqa: E402
from tests.test_perf_fixes import add_session, saved_live, write_log  # noqa: E402

DAY = 86400.0


@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    a = QApplication.instance() or QApplication([])
    from tthostkit.ui import theme
    theme.apply(a, "dark")
    return a


def pump(app, until, seconds: float = 30.0) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        app.processEvents()
        if until():
            return True
        time.sleep(0.01)
    return bool(until())


def sized(widget, width: int, height: int) -> None:
    """Resize a widget that is not on screen and let it lay itself out, as showing it would."""
    widget.resize(width, height)
    widget.grab()


def make_window(app, tmp_path, monkeypatch, lives: int = 6, accounts=("nova.demo",)):
    monkeypatch.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    monkeypatch.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp_path / "settings"))
    from tthostkit.engine import Engine
    from tthostkit.ui.main_window import MainWindow
    hostdata._CACHE.clear()
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "general.start_with_windows": False})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    rnd = random.Random(5)
    now = time.time()
    for h in accounts:
        aid = db.add_account(h)
        for i in range(lives):
            start = now - (3 * (lives - i) - 1) * DAY
            add_session(db, aid, f"{h}-R{i}", start, start + 45 * 60,
                        write_log(dp.chatlogs / h / f"live{i}.jsonl", saved_live(i, start, rnd)))
    eng = Engine(s, db, dp)
    monkeypatch.setattr(eng.notifier, "notify", lambda *a, **k: "")
    w = MainWindow(app, s, db, eng)
    return w, db, eng, dp


# -- rows that never wrap and never shorten to icons ---------------------------------------------------
def test_a_row_of_controls_stays_one_line_and_offers_the_rest_from_more(app):
    from PySide6.QtWidgets import QComboBox
    from tthostkit.ui.fitbar import FitRow
    from tthostkit.ui.widgets import button
    row = FitRow(spacing=8)
    first = button("The lens goes here and is wide")
    combo = QComboBox()
    combo.addItems(["Compared with the period before", "No comparison"])
    clicks = []
    rate, goal = button("$0.005 a diamond"), button("Goal")
    goal.clicked.connect(lambda: clicks.append("goal"))
    row.add(first, keep=True)
    row.add(combo, 4, title="Compare")
    row.add(rate, 3)
    row.add(goal, 2)
    sized(row, row.sizeHint().width() + 10, 40)
    assert row.overflow() == [] and row.more.isHidden()
    for width in (first.sizeHint().width() + row.more.sizeHint().width() + 20, 400, 300):
        sized(row, width, 40)
        shown = [w for w in (first, combo, rate, goal) if not w.isHidden()]
        assert first in shown                                                  # what must stay, stays
        assert row.overflow() and not row.more.isHidden()
        assert set(row.overflow()) | set(shown) == {first, combo, rate, goal}  # nothing is lost: it is on the row or in More
        for w in shown + [row.more]:                                           # one line, nothing past the edge, no overlap
            assert w.geometry().top() >= 0 and w.geometry().bottom() < row.height()
        xs = sorted((w.geometry().left(), w.geometry().right()) for w in shown + [row.more])
        assert all(a[1] < b[0] for a, b in zip(xs, xs[1:]))
        assert row.more.geometry().right() < row.width() or len(shown) == 1
    sized(row, first.sizeHint().width() + row.more.sizeHint().width() + 20, 40)
    assert set(row.overflow()) == {combo, rate, goal}
    menu = row.build_menu()
    assert [a.text() for a in menu.actions()] == ["Compare", "$0.005 a diamond", "Goal"]
    sub = menu.actions()[0].menu()
    assert [a.text() for a in sub.actions()] == ["Compared with the period before", "No comparison"]
    assert sub.actions()[0].isChecked()
    sub.actions()[1].trigger()
    assert combo.currentIndex() == 1                                           # the menu works the control itself
    menu.actions()[2].trigger()
    assert clicks == ["goal"]
    row.want(combo, False)                                                     # a control the page does not want now
    assert combo.isHidden() and combo not in row.overflow()
    assert "Compare" not in [a.text() for a in row.build_menu().actions()]
    # a smaller control takes the room a bigger, more important one could not use
    sized(row, first.sizeHint().width() + goal.sizeHint().width() + row.more.sizeHint().width() + 30, 40)
    assert not goal.isHidden() and rate in row.overflow()


def test_a_tab_strip_keeps_every_name_and_puts_the_rest_under_more_views(app):
    from tthostkit.ui.fitbar import TabStrip
    opts = [(f"k{i}", name) for i, name in enumerate(("Summary", "Broadcasts", "Scorecard", "What to repeat", "Length",
                                                      "Best times", "Battles", "Chat topics", "A view added later"))]
    strip = TabStrip(opts, "k0")
    got = []
    strip.changed.connect(got.append)
    sized(strip, strip.sizeHint().width(), strip.sizeHint().height())
    assert strip.overflow() == [] and strip.more.isHidden()
    sized(strip, 420, strip.sizeHint().height())
    over = strip.overflow()
    assert over and not strip.more.isHidden() and "More views" in strip.more.text()
    for k, name in opts:
        b = strip.buttons[k]
        assert b.text().strip() == name                                        # a tab never loses its name
        assert b.isHidden() == (k in over)
        if k not in over:
            assert b.width() >= b.sizeHint().width() and b.geometry().right() < strip.width()   # nor is it cut short
    assert strip.more.geometry().right() < strip.width()
    strip._pick(over[-1])                                                      # chosen from the menu
    assert strip.value() == over[-1] and got == [over[-1]]
    assert over[-1] not in strip.overflow() and not strip.buttons[over[-1]].isHidden()   # the tab on show is on the row
    assert strip.height() == strip.sizeHint().height()                         # still one row


# -- the summary of a lens: made from its views, nothing worked out anew ---------------------------------
def test_a_summary_quotes_each_view_and_links_back_to_it(app):
    from tthostkit.ui.lenssummary import ABOUT, HEADLINES, SummaryPanel, summarise
    tabs = [("broadcasts", "Broadcasts"), ("repeat", "What to repeat"), ("length", "Length"), ("battles", "Battles"),
            ("topics", "Chat topics"), ("times", "Best times"), ("later", "Added later")]
    built = {
        "repeat": views.View("repeat", "What should I repeat?", ["Saturdays do best.", "A second line."],
                             [views.Tile("Lives compared", "6", "all time")], views.Chart("bars", [("Mon", 1), ("Sat", 9)], "By day")),
        "length": views.View("length", "How long should I go live?", ["About an hour."], [views.Tile("Typical live", "64 min")]),
        "battles": views.View("battles", "Are battles worth it?", ["This needs a live with a battle."]),   # nothing to show yet
        "topics": RuntimeError("could not be read"),
        "later": views.View("later", "A question added later?", ["Its first answer."], [views.Tile("Number", "3")],
                            views.Chart("line", [(1, 2), (2, 3)], "Later")),
    }
    s = summarise("host", "Host", tabs, built)
    assert [it.key for it in s.items] == [k for k, _n in tabs]                 # every view of the lens, in its order
    assert [it.key for it in s.headlines] == ["repeat", "length", "later"] and len(s.headlines) <= HEADLINES
    h = s.headlines[0]
    assert (h.question, h.answer, h.value, h.value_label) == ("What should I repeat?", "Saturdays do best.", "6", "Lives compared")
    assert s.chart is built["repeat"].chart and s.chart_key == "repeat"        # the first chart any view drew
    by = {it.key: it for it in s.items}
    assert by["broadcasts"].kind == "panel" and by["broadcasts"].answer == ABOUT["broadcasts"]
    assert by["battles"].empty and by["battles"].answer.startswith("This needs")
    assert by["topics"].failed and not s.empty
    none = summarise("host", "Host", tabs, {"battles": built["battles"]})
    assert none.empty and none.chart is None
    went = []
    panel = SummaryPanel()
    panel.show_summary(s, went.append, "Maya @maya.demo · All time", mark=(1, "host"))
    assert panel.state == "summary" and panel.shown is s and panel.shown_for == (1, "host")
    assert set(panel.links) == {k for k, _n in tabs}                           # a way into every view, in sight
    for key in ("repeat", "broadcasts", "later"):
        assert panel.links[key].isVisibleTo(panel) and panel.links[key].accessibleName()
        panel.links[key].click()
    assert went == ["repeat", "broadcasts", "later"]
    panel.show_loading("Host summary", "Working out the headline answers.")
    assert panel.state == "loading" and panel.shown is None
    panel.show_empty("radio", "No lives saved yet", "A live is saved when the app connects to it.")
    assert panel.state == "empty"


def test_the_lens_rows_are_made_from_the_list_of_lenses(app, monkeypatch):
    from tthostkit.ui.pages import insights as page_mod
    tabs = page_mod.LensTabs()
    assert tabs.value() == page_mod.summary_key(page_mod.LENSES[0][0])         # the page opens on a summary
    for lens, _name, own in page_mod.LENSES:
        strip = tabs.rows[lens]
        assert tabs.tabs_of(lens) == list(own)
        if lens in page_mod.NO_SUMMARY:                                         # Explore opens straight on its view
            assert list(strip.buttons) == [k for k, _n in own]
            continue
        assert list(strip.buttons) == [page_mod.summary_key(lens)] + [k for k, _n in own]
        assert strip.buttons[page_mod.summary_key(lens)].text().strip() == "Summary"
    tabs.lens.buttons["explore"].click()
    assert tabs.value() == "explore" and tabs.rows["explore"].isHidden()     # one view and no summary: no second row
    got = []
    tabs.changed.connect(got.append)
    tabs.go("funnel")
    assert tabs.value() == "funnel" and tabs.lens.value() == "audience" and got == ["funnel"]
    tabs.lens.buttons["host"].click()                                          # picking a lens shows its summary first
    assert tabs.value() == "sum:host" and got[-1] == "sum:host"
    # a view another part of the app adds to the list is a tab, with no other change
    grown = [(k, n, list(t) + ([("thanks", "Thank-you list")] if k == "gifterlens" else [])) for k, n, t in page_mod.LENSES]
    monkeypatch.setattr(page_mod, "LENSES", grown)
    more = page_mod.LensTabs()
    assert "thanks" in more.buttons and more.lens_of("thanks") == "gifterlens"
    assert more.tabs_of("gifterlens")[-1] == ("thanks", "Thank-you list")


# -- the page itself ---------------------------------------------------------------------------------------
def test_analytics_opens_on_a_summary_and_see_more_opens_a_view_already_made(app, tmp_path, monkeypatch):
    from tthostkit.ui.pages import insights as page_mod
    w, db, eng, _dp = make_window(app, tmp_path, monkeypatch)
    try:
        w.resize(1000, 650)
        w.go("insights")
        page = w.page("insights")
        assert page.tab.value() == "sum:overview" and page.stack.currentWidget() is page.sumpanel
        s = page.sumpanel.shown                                                # the engine is not running: worked out here
        assert s is not None and s.lens == "overview" and s.headlines and s.headlines[0].key == "overview"
        want = views.overview(hostdata.broadcasts(db, db.accounts()[0]["id"]), None, *eng.money(db.accounts()[0]))
        assert s.headlines[0].answer == want.answer[0] and s.headlines[0].value == want.tiles[0].value   # quoted, not redone
        builds = []
        for name in ("repeat", "battle_economics", "chat_topics", "length_curve"):
            real = getattr(views, name)
            monkeypatch.setattr(views, name, lambda *a, _r=real, _n=name, **k: (builds.append(_n), _r(*a, **k))[1])
        page.tab.lens.buttons["host"].click()
        s = page.sumpanel.shown
        assert s.lens == "host" and sorted(builds) == ["battle_economics", "chat_topics", "length_curve", "repeat"]
        assert [it.key for it in s.items] == [k for k, _n in page.tab.tabs_of("host")]
        key = s.headlines[0].key
        page.sumpanel.links[key].click()                                       # "See more"
        assert page.tab.value() == key and page.stack.currentWidget() is page.viewpanel
        assert page.viewpanel._shown.key == key and len(builds) == 4           # the view the summary made, not made again
        page.tab.go("sum:host")
        assert page.sumpanel.shown is s and len(builds) == 4                   # and the summary was kept too
        assert len(page._view_cache) <= page_mod.VIEWS_KEPT
    finally:
        w.close()
        w.deleteLater()


def test_a_summary_is_worked_out_off_the_windows_thread_and_the_page_says_so_meanwhile(app, tmp_path, monkeypatch):
    w, _db, eng, _dp = make_window(app, tmp_path, monkeypatch)
    loop = asyncio.new_event_loop()
    th = threading.Thread(target=loop.run_forever, daemon=True)
    try:
        w.go("insights")
        page = w.page("insights")
        hostdata._CACHE.clear()
        page._view_cache.clear()
        monkeypatch.setattr(eng, "loop", loop)
        th.start()
        gate, where = threading.Event(), []
        real = views.funnel
        monkeypatch.setattr(views, "funnel", lambda bl: (gate.wait(20), where.append(threading.current_thread()), real(bl))[2])
        page.tab.lens.buttons["audience"].click()
        assert page.stack.currentWidget() is page.sumpanel and page.sumpanel.state == "loading" and not where
        page.refresh()                                                         # a tick of the timer starts nothing new
        assert page._summing is not None
        gate.set()
        assert pump(app, lambda: page.sumpanel.state == "summary")
        assert len(where) == 1 and where[0] is not threading.current_thread() and page._summing is None
        s = page.sumpanel.shown
        assert s.lens == "audience" and "funnel" in [it.key for it in s.headlines]
        page.tab.go("funnel")                                                  # made on the helper thread, shown at once
        assert page.viewpanel._shown.key == "funnel" and len(where) == 1
    finally:
        loop.call_soon_threadsafe(loop.stop)
        w.close()
        w.deleteLater()


@pytest.mark.parametrize("width", [1000, 1200, 1400, 1700])
def test_the_controls_stay_on_one_row_at_every_width(app, tmp_path, monkeypatch, width):
    w, _db, _eng, _dp = make_window(app, tmp_path, monkeypatch, lives=2, accounts=("nova.demo", "maya.demo"))
    try:
        w.resize(width, 700)
        w.go("insights")
        page = w.page("insights")
        for tab in ("sum:overview", "giving", "sum:audience", "broadcasts"):
            page.tab.go(tab)
            for _pass in range(2):                                             # lays the window out, as showing it would
                w.grab()
                app.processEvents()
            top = page.tab.top
            assert top.height() == top.sizeHint().height() <= 48               # one row
            shown = [it["w"] for it in top._items if it["want"] and not it["w"].isHidden()]
            assert page.tab.lens in shown and page.period in shown             # the lens and the period never leave
            # every lens keeps its place and its name whenever the row can hold them (the size of the letters
            # differs from one machine to the next; with very large ones the last lenses wait under "More lenses")
            lens = page.tab.lens
            room = top.width() - page.period.sizeHint().width() - top.more.sizeHint().width() - 16
            assert bool(lens.overflow()) == (lens.sizeHint().width() > room) or not top.overflow()
            for k, b in lens.buttons.items():
                assert b.text().strip() and b.isHidden() == (k in lens.overflow())
                assert b.isHidden() or b.width() >= b.sizeHint().width()       # a lens on the row is whole
            assert set(shown) | set(top.overflow()) == {it["w"] for it in top._items if it["want"]}
            assert (page.span in shown or page.span in top.overflow()) == (tab == "giving")
            for x in shown + ([top.more] if top.overflow() else []):
                g = x.geometry()
                assert 0 <= g.left() and g.right() < top.width() and 0 <= g.top() and g.bottom() < top.height()
                assert x is lens or g.width() >= x.sizeHint().width() - 1      # nothing squeezed
            xs = sorted((x.geometry().left(), x.geometry().right()) for x in shown + ([top.more] if top.overflow() else []))
            assert all(l[1] < r[0] for l, r in zip(xs, xs[1:]))                # nothing overlaps
            if top.sizeHint().width() <= top.width():
                assert top.overflow() == [] and top.more.isHidden()            # room for all of it: all of it is there
            strip = page.tab.rows[page.tab.lens.value()]
            assert strip.width() <= page.tab.width() and strip.height() == strip.sizeHint().height()
            for k, b in strip.buttons.items():
                assert b.isHidden() == (k in strip.overflow()) and (b.isHidden() or b.width() >= b.sizeHint().width())
                assert b.text().strip() == dict([("sum:" + lens.value(), "Summary")] + page.tab.tabs_of(lens.value()))[k]
            assert strip.value() not in strip.overflow()
            head = page.header
            acts = [a for a in head._acts if not a.isHidden()]
            if head.title.sizeHint().width() + 24 + sum(a.sizeHint().width() + 8 for a in acts) <= head.width():
                assert max(a.geometry().top() for a in acts) < min(a.geometry().bottom() for a in acts)   # on one line too
    finally:
        w.close()
        w.deleteLater()


def test_every_lens_says_what_will_appear_when_there_is_nothing_yet(app, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QPushButton
    from tthostkit.ui.pages import insights as page_mod
    from tthostkit.ui.widgets import EmptyState
    w, db, _eng, _dp = make_window(app, tmp_path, monkeypatch, lives=0, accounts=())
    try:
        w.go("insights")
        page = w.page("insights")

        def said(panel) -> str:
            return " ".join(lab.text() for es in panel.findChildren(EmptyState) for lab in es.findChildren(type(page.header.title)))

        page.tab.go("explore")                                                 # a lens with no summary says it too
        assert page.stack.currentWidget() is page.empty and "No account added yet" in said(page.empty)
        for lens, _n, _t in page_mod.LENSES:                                   # no account at all
            if lens in page_mod.NO_SUMMARY:
                continue
            page.tab.go(page_mod.summary_key(lens))
            assert page.stack.currentWidget() is page.sumpanel and page.sumpanel.state == "empty"
            assert "No account added yet" in said(page.sumpanel)
        assert [b.text().strip() for b in page.sumpanel.findChildren(QPushButton)] == ["Open Accounts"]
        page.tab.go("funnel")
        assert page.stack.currentWidget() is page.empty and "No account added yet" in said(page.empty)
        aid = db.add_account("maya.demo")                                      # an account with nothing saved yet
        page.refresh(force=True)
        page.tab.go("sum:postlens")
        assert page.acc.currentData() == aid and "No posts saved yet" in said(page.sumpanel)
        page.tab.go("postscore")
        assert page.stack.currentWidget() is page.empty and "No posts saved yet" in said(page.empty)
        page.tab.go("sum:host")                                                # this lens needs a live: no account has one
        assert page.sumpanel.state == "empty" and "No lives saved yet" in said(page.sumpanel)
        now = time.time()
        add_session(db, aid, "R1", now - 40 * DAY, now - 40 * DAY + 3000, "")  # one old live, and a short period
        page.period.setCurrentIndex(page.period.findData("7"))
        for tab in ("sum:host", "times", "funnel", "broadcasts"):
            page.tab.go(tab)
            panel = page.sumpanel if tab.startswith("sum:") else page.empty
            assert page.stack.currentWidget() is panel and "No lives in this period" in said(panel)
            assert "1 saved live" in said(panel)
        page.empty.findChildren(QPushButton)[0].click()                        # "Show all time"
        assert page.period.currentData() == "all" and page.stack.currentWidget() is not page.empty
    finally:
        w.close()
        w.deleteLater()


# -- the lives list ----------------------------------------------------------------------------------------
def test_the_lives_list_filters_searches_sorts_and_opens(app, tmp_path, monkeypatch):
    from PySide6.QtCore import Qt
    from tthostkit.ui.liveslist import KEYS, LivesList
    w, db, _eng, _dp = make_window(app, tmp_path, monkeypatch, lives=4, accounts=("nova.demo", "maya.demo"))
    try:
        opened, picked = [], []
        lst = LivesList(w, on_open=opened.append)
        lst.selected.connect(picked.append)
        lst.refresh()
        assert len(lst.lives()) == 8 and lst.acc.count() == 3 and not lst.table.isColumnHidden(KEYS.index("account"))
        starts = [b["start"] for b in lst.lives()]
        assert starts == sorted(starts, reverse=True)                          # newest first
        assert lst.current() is lst.lives()[0] and picked[-1] is lst.lives()[0]
        maya = db.account(handle="maya.demo")["id"]
        lst.acc.setCurrentIndex(lst.acc.findData(maya))
        assert len(lst.lives()) == 4 and {b["account_id"] for b in lst.lives()} == {maya}
        lst.period.setCurrentIndex(lst.period.findData("7"))
        assert len(lst.lives()) == 2 and all(b["start"] > time.time() - 7 * DAY for b in lst.lives())
        lst.search.setText("zzzz")                                             # nothing matches: said, with a way back
        assert lst.lives() == [] and lst.table.isHidden() and not lst.empty_box.isHidden() and picked[-1] is None
        lst.clear_filters()
        assert len(lst.lives()) == 8 and not lst.table.isHidden()
        lst.search.setText("nova")
        assert len(lst.lives()) == 4 and {b["handle"] for b in lst.lives()} == {"nova.demo"}
        lst.search.clear()
        lst._read_details()                                                    # (a list on show starts this itself)
        assert pump(app, lambda: lst.details_pending() == 0)
        b = lst.lives()[0]
        a = hostdata.load_analysis(b)
        assert lst.model.value(b, "gifters") == (f"{a['gifters']:,}", a["gifters"])
        assert lst.model.value(b, "comments")[1] == a["comments"] and lst.model.value(b, "rec")[0] == "Chat only"
        lst.table.sortByColumn(KEYS.index("diamonds"), Qt.DescendingOrder)     # sorted by the figure, not by its text
        dia = [lst.model.value(x, "diamonds")[1] for x in lst.lives()]
        assert dia == sorted(dia, reverse=True)
        lst.look.run_primary(2)                                                # the row's own button
        assert opened == [lst.lives()[2]]
        assert lst.select(lst.lives()[5]["key"]) and lst.current() is lst.lives()[5]
        one = LivesList(w, account_id=maya, on_open=opened.append)             # one account: no account filter or column
        one.refresh()
        assert len(one.lives()) == 4 and one.acc.isHidden() and one.table.isColumnHidden(KEYS.index("account"))
        lst.stop()
        one.stop()
    finally:
        w.close()
        w.deleteLater()


def test_the_lives_list_is_quick_with_hundreds_of_lives(app, tmp_path, monkeypatch):
    from tthostkit.ui.liveslist import LivesList
    w, _db, _eng, _dp = make_window(app, tmp_path, monkeypatch, lives=0)
    try:
        now = time.time()
        lives = [{"account_id": 1, "handle": "nova.demo", "nickname": "Nova", "room_id": str(i), "title": f"Live {i}",
                  "start": now - i * 3600.0, "end": now - i * 3600.0 + 1800, "open": False, "peak_viewers": 100 + i,
                  "logs": [], "recordings": [], "session_ids": [i], "comments": i, "diamonds": i * 3, "gifts": i,
                  "key": f"1:{i}"} for i in range(1, 801)]
        lst = LivesList(w, filters=("search",))
        t0 = time.perf_counter()
        lst.set_lives(lives)
        lst.search.setText("live 79")
        lst.search.clear()
        took = time.perf_counter() - t0
        assert len(lst.lives()) == 800 and took < 4.0, took
        assert lst.table.indexWidget(lst.proxy.index(0, 0)) is None            # rows are drawn from the model: no widget per row
        lst.stop()
    finally:
        w.close()
        w.deleteLater()


def test_the_broadcasts_tab_and_the_past_lives_panel_use_the_lives_list(app, tmp_path, monkeypatch):
    from tthostkit.ui.liveslist import LivesList
    from tthostkit.ui.pages.pastlive import BroadcastView, PastLives
    w, db, _eng, _dp = make_window(app, tmp_path, monkeypatch, lives=3)
    try:
        w.go("insights")
        page = w.page("insights")
        page.tab.go("broadcasts")
        assert isinstance(page.lives, LivesList) and [b["key"] for b in page.lives.lives()] == [b["key"] for b in page.blist]
        assert page.cur["key"] == page.blist[0]["key"]                         # the newest live's report is under the list
        page.lives.select(page.blist[2]["key"])
        assert page.cur["key"] == page.blist[2]["key"] and page.kpi["comments"].value.text() != "–"
        page.period.setCurrentIndex(page.period.findData("7"))                 # the list obeys the bar
        assert [b["key"] for b in page.lives.lives()] == [b["key"] for b in page.blist] and len(page.blist) < 3
        w.go("live")
        acc = db.accounts()[0]
        past = PastLives(w.page("live"), acc)
        assert isinstance(past.lives, LivesList) and len(past.lives.lives()) == 3 and past.view is None
        past.lives.look.run_primary(1)                                         # open a live from the list
        assert isinstance(past.view, BroadcastView) and past.stack.currentWidget() is past.view
        assert past.view.b["key"] == past.lives.lives()[1]["key"]
        past.back()
        assert past.view is None and past.stack.currentWidget() is past.lives
        assert past.open_key(past.lives.lives()[0]["key"], "stats") and "stats" in past.view.built
        past.shutdown()
    finally:
        w.close()
        w.deleteLater()


# -- Search and Activity -------------------------------------------------------------------------------------
def test_search_and_activity_rows_show_what_can_be_done_with_them(app, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QPushButton
    w, db, eng, _dp = make_window(app, tmp_path, monkeypatch, lives=2)
    loop = asyncio.new_event_loop()
    th = threading.Thread(target=loop.run_forever, daemon=True)
    try:
        monkeypatch.setattr(eng, "loop", loop)
        th.start()
        w.resize(1000, 650)
        w.go("search")
        sp = w.page("search")
        assert sp.table.isHidden() and not sp.empty.isHidden() and sp.none.isHidden()   # one thing at a time in the card
        assert pump(app, lambda: bool(sp.rows))
        assert not sp.table.isHidden() and sp.empty.isHidden() and sp.none.isHidden()
        look = sp.table._row_look
        assert look._row_buttons(0) == ["menu", "go"]                          # in sight on every row: the menu and "play"
        sp.q.setText("no such words anywhere")
        assert pump(app, lambda: not sp.rows and not sp.none.isHidden())
        assert sp.table.isHidden() and sp.empty.isHidden()
        sp.none.findChildren(QPushButton)[0].click()                           # "Clear every filter"
        assert sp.q.text() == "" and pump(app, lambda: bool(sp.rows))
        acc = db.accounts()[0]
        db.add_event("new_post", "Nova posted a new video", "A song you asked for", acc["id"], acc["handle"],
                     "https://www.tiktok.com/@nova.demo", ts=time.time() - 60)
        db.add_event("live_end", "Nova's live ended", "Lasted 0:45:00", acc["id"], acc["handle"], "", ts=time.time() - 30)
        w.go("activity")
        ap = w.page("activity")
        assert ap.list.count() == 2
        opened = []
        monkeypatch.setattr(w, "open_url", opened.append)
        rows = [ap.list.itemWidget(ap.list.item(i)) for i in range(2)]
        names = [[b.accessibleName() for b in r.findChildren(QPushButton)] for r in rows]
        assert names == [["More about this event"], ["More about this event", "Open the link of this event"]]
        assert all(b.toolTip() for r in rows for b in r.findChildren(QPushButton))
        rows[1].findChildren(QPushButton)[1].click()
        assert opened == ["https://www.tiktok.com/@nova.demo"] and rows[1].ev["kind"] == "new_post"
        from tthostkit.ui.rows import CATEGORIES
        assert [b.text().strip().replace("&&", "&") for b in ap.cat.buttons.values()] == [n for _k, n in CATEGORIES]   # names kept
    finally:
        loop.call_soon_threadsafe(loop.stop)
        w.close()
        w.deleteLater()
