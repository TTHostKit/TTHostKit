"""Tables and lists: what a row can do is in sight, columns are drawn by what they hold, and the
replay keeps every tab in view and does not waste the screen on a recording that is not there."""
from __future__ import annotations

import json
import os
import time
import types

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import QEvent, QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QKeyEvent, QMouseEvent  # noqa: E402
from PySide6.QtWidgets import QApplication, QListWidget, QListWidgetItem, QStyleOptionViewItem  # noqa: E402

from tthostkit import cells  # noqa: E402
from tthostkit.drill import Section  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


# -- what a column is (no Qt) ----------------------------------------------------------------------
PEOPLE = [{"id": "1", "handle": "maya.demo", "nickname": "Maya"}, {"id": "2", "handle": "gus.demo", "nickname": "Gus"},
          {"id": "3", "handle": "", "nickname": "Dee Dee"}]
ROWS = [["Maya  @maya.demo", "Whale", "Rising", "12,400", "03 Feb", "–", "#1 of 9"],
        ["Gus  @gus.demo", "One-time", "Steady", "310", "11 Feb", "4 min", "–"],
        ["Dee Dee", "Lapsed", "New", "–", "19 Jan", "–", "#3 of 9"]]
HEADS = ["Gifter", "Segment", "Trend", "Diamonds", "Last gift", "First gift", "Rank"]


def test_columns_are_told_apart_by_what_they_hold():
    k = cells.kinds_for(HEADS, ROWS, PEOPLE, 0)
    assert k == {0: "person", 1: "chip", 2: "chip", 3: "number", 4: "text", 5: "number", 6: "number"}


def test_a_column_of_only_dashes_or_mixed_words_stays_text():
    rows = [["Monday", "–", "With a battle"], ["Tuesday", "–", "No battle"]]
    assert cells.kinds_for(["Day", "Peak", "Kind"], rows) == {0: "text", 1: "text", 2: "text"}


def test_the_first_column_is_the_rows_own_name_even_when_it_is_a_number_or_a_category():
    assert cells.kinds_for(["Minutes in", "Viewers"], [["10", "120"], ["20", "140"]])[0] == "text"
    assert cells.kinds_for(["Word", "Times"], [["yes", "4"], ["new", "2"]])[0] == "text"


def test_a_tables_own_hint_wins():
    k = cells.kinds_for(HEADS, ROWS, PEOPLE, 0, hints={4: "number", "1": "text", 99: "chip", 2: "nonsense"})
    assert k[4] == "number" and k[1] == "text" and k[2] == "chip" and 99 not in k


def test_figures_as_the_app_writes_them():
    for good in (5, 2.5, "1,234", "12%", "+8%", "-3%", "$3.50", "4.2K", "1:02:03", "0:45", "#3 of 12", "5 min", "3.5 h", "×4", "12 of 30"):
        assert cells.is_number(good) or good == "×4", good
    for bad in ("03 Feb", "Mon 03 Feb 2025, 20:00", "Rose ×3", "@maya.demo", "", "–", "yes", True):
        assert not cells.is_number(bad), bad


def test_category_words_keep_a_tone_and_anything_else_has_none():
    assert cells.tone_of("Whale") == "warning" and cells.tone_of("lapsed") == "danger" and cells.tone_of("Rising") == "success"
    assert cells.tone_of("still growing") == "success" and cells.tone_of("finished") == "neutral"
    assert cells.tone_of("no, only 3") == "warning" and cells.tone_of("yes") == "success"
    assert cells.tone_of("Won") == "success" and cells.tone_of("Lost") == "danger" and cells.tone_of("Draw") == "neutral"
    assert cells.tone_of("Rose") is None and cells.tone_of("") is None and cells.tone_of("new, shiny thing") == "accent"


def test_a_person_cell_splits_into_name_and_username():
    assert cells.split_person("Maya  @maya.demo") == ("Maya", "@maya.demo")
    assert cells.split_person("Dee Dee") == ("Dee Dee", "")
    assert cells.split_person("@gus.demo") == ("", "@gus.demo")
    assert cells.split_person("Kiran  (@kiran.demo)") == ("Kiran", "@kiran.demo")
    assert cells.split_person("Dee Dee @dee.demo") == ("Dee Dee", "@dee.demo")      # after the text was tidied to one space
    assert cells.split_person("see you  @ the park") == ("see you  @ the park", "")


def test_a_table_carries_an_optional_hint_and_old_tables_have_none():
    assert Section("T", ["A"]).kinds == {}
    s = Section("T", ["Viewer", "Status"], kinds={0: "person", 1: "chip"})
    assert json.loads(json.dumps({"kinds": {str(k): v for k, v in s.kinds.items()}})) == {"kinds": {"0": "person", "1": "chip"}}


# -- colours ------------------------------------------------------------------------------------------
def test_category_labels_read_clearly_in_dark_and_light(app):
    from tthostkit.ui import theme
    from tthostkit.ui.tablelook import _contrast, chip_colors
    for t in (theme.DARK, theme.LIGHT):
        for tone in ("success", "warning", "danger", "accent", "info", "neutral", "live", "something else"):
            fg, bg = chip_colors(tone, t)
            assert _contrast(fg, bg) >= 4.5, (t.name, tone, fg.name(), bg.name())
            assert _contrast(bg, QColor(t.surface)) < 3, "the label is a soft tint, not a block of colour"


# -- the buttons at the end of a row ------------------------------------------------------------------
def table(app, rows=ROWS, people=PEOPLE, width=900):
    from tthostkit.ui.pages.insights import fill, make_table
    from tthostkit.ui.tablelook import row_look
    t = make_table(HEADS)
    look = row_look(t)
    fill(t, [list(r) for r in rows], people=None, max_rows=10)
    t.resize(width, 240)
    t.show()
    app.processEvents()
    return t, look


def click(app, t, pos: QPoint, kind=QEvent.MouseButtonPress, button=Qt.LeftButton) -> None:
    p = QPointF(pos)
    g = QPointF(t.viewport().mapToGlobal(pos))
    QApplication.sendEvent(t.viewport(), QMouseEvent(kind, p, g, button, button if kind != QEvent.MouseButtonRelease else Qt.NoButton,
                                                     Qt.NoModifier))


def test_a_table_with_nothing_to_do_shows_no_buttons(app):
    t, look = table(app)
    assert look._row_buttons(0) == [] and look._zone_width() == 0
    assert look.button_rect(0, "go").isEmpty() and look.button_rect(0, "menu").isEmpty()
    t.close()


def test_the_chevron_does_what_a_double_click_does_on_one_click(app):
    t, look = table(app)
    got = []
    t.on_double(lambda r, c: got.append(r))
    look.forget()
    t.fit_columns()
    assert look._row_buttons(1) == ["go"]
    r = look.button_rect(1, "go")
    assert not r.isEmpty() and r.right() <= t.viewport().width()
    assert look.button_at(r.center()) == (1, "go")
    click(app, t, r.center())
    click(app, t, r.center(), QEvent.MouseButtonRelease)
    assert got == [1]
    # a double-click anywhere on the row still works, and a click on the row itself does nothing new
    t.cellDoubleClicked.emit(2, 0)
    name = t.visualRect(t.model().index(0, 0)).center()
    click(app, t, name)
    click(app, t, name, QEvent.MouseButtonRelease)
    assert got == [1, 2]
    t.close()


def test_the_chevron_follows_the_row_after_sorting(app):
    t, look = table(app)
    got = []
    t.on_double(lambda r, c: got.append(ROWS[r][0]))
    look.forget()
    t._header_clicked(3)          # Diamonds, biggest first: Maya, Gus, then the unknown one
    app.processEvents()
    assert [t.item(i, 0).text() for i in range(3)] == [ROWS[0][0], ROWS[1][0], ROWS[2][0]]
    t._header_clicked(3)          # smallest first
    app.processEvents()
    first = t.item(0, 0).text()
    r = look.button_rect(0, "go")
    click(app, t, r.center())
    click(app, t, r.center(), QEvent.MouseButtonRelease)
    assert got == [first] and first == ROWS[1][0]
    t.close()


def test_enter_opens_the_selected_row(app):
    t, look = table(app)
    got = []
    t.on_double(lambda r, c: got.append(r))
    look.forget()
    t.setCurrentCell(2, 0)
    QApplication.sendEvent(t, QKeyEvent(QEvent.KeyPress, Qt.Key_Return, Qt.NoModifier))
    assert got == [2]
    assert "Enter" in t.accessibleDescription()
    t.close()


def test_rows_without_the_action_have_no_chevron(app):
    t, look = table(app)
    got = []
    t.on_double(lambda r, c: got.append(r))
    look.row_ok = lambda r: r != 1
    look.forget()
    assert look._row_buttons(0) == ["go"] and look._row_buttons(1) == []
    t.setCurrentCell(1, 0)
    QApplication.sendEvent(t, QKeyEvent(QEvent.KeyPress, Qt.Key_Return, Qt.NoModifier))
    assert got == []
    t.setCurrentCell(0, 0)
    QApplication.sendEvent(t, QKeyEvent(QEvent.KeyPress, Qt.Key_Return, Qt.NoModifier))
    assert got == [0]
    t.close()


def test_the_dots_open_the_same_menu_as_a_right_click(app):
    t, look = table(app)
    asked = []
    t.setContextMenuPolicy(Qt.CustomContextMenu)
    t.customContextMenuRequested.connect(lambda pos: asked.append(t.indexAt(pos).row()))
    look.forget()
    t.fit_columns()
    assert look._row_buttons(2) == ["menu"]
    r = look.button_rect(2, "menu")
    click(app, t, r.center())
    click(app, t, r.center(), QEvent.MouseButtonRelease)
    assert asked == [2]
    t.close()


def test_both_buttons_sit_side_by_side_and_do_not_cover_the_last_column(app):
    t, look = table(app)
    t.on_double(lambda r, c: None)
    t.setContextMenuPolicy(Qt.CustomContextMenu)
    t.customContextMenuRequested.connect(lambda pos: None)
    look.forget()
    t.fit_columns()
    app.processEvents()
    menu, go = look.button_rect(0, "menu"), look.button_rect(0, "go")
    assert menu.right() < go.left() + 1 and go.right() <= t.viewport().width()
    last = t.columnCount() - 1
    ix = t.model().index(0, last)
    opt = QStyleOptionViewItem()
    opt.font = t.font()
    plain = QStyleOptionViewItem(opt)
    from PySide6.QtWidgets import QStyledItemDelegate
    assert look.sizeHint(opt, ix).width() >= QStyledItemDelegate.sizeHint(look, plain, ix).width() + 2 * 24
    t.close()


def test_a_person_table_gets_its_menu_button_from_enable_people(app):
    from tthostkit.ui.pages.insights import fill, make_table
    from tthostkit.ui.tablelook import RowLook
    opened = []
    win = types.SimpleNamespace(browse=lambda h: opened.append(h), db=None)
    page = types.SimpleNamespace(win=win, open_supporter=lambda u: None)
    t = make_table(HEADS)
    fill(t, [list(r) for r in ROWS], people=PEOPLE, page=page, max_rows=10)
    look = t._row_look
    assert isinstance(look, RowLook) and look._row_buttons(0) == ["menu"]
    assert look.kinds()[0] == "person" and look.kinds()[1] == "chip" and look.kinds()[3] == "number"
    assert "right-click" in t.toolTip().lower() and "three dots" in t.toolTip()     # says both ways in
    t.close()


def test_a_list_of_people_with_double_click_gets_a_chevron_too(app):
    from tthostkit.ui.people import enable_people, tag
    opened = []
    win = types.SimpleNamespace(browse=lambda h: opened.append(h), db=None)
    lst = QListWidget()
    enable_people(lst, win, double_click=True)
    lst.addItem(tag(QListWidgetItem("Maya  (@maya.demo)"), PEOPLE[0]))
    lst.resize(300, 120)
    lst.show()
    app.processEvents()
    look = lst._row_look
    assert look._row_buttons(0) == ["menu", "go"]
    r = look.button_rect(0, "go")
    click(app, lst, r.center())
    click(app, lst, r.center(), QEvent.MouseButtonRelease)
    assert opened == ["maya.demo"]
    lst.close()


# -- how cells are drawn --------------------------------------------------------------------------------
def test_a_dash_in_a_number_column_lines_up_with_the_numbers(app):
    t, look = table(app)
    opt = QStyleOptionViewItem()
    look.initStyleOption(opt, t.model().index(2, 3))      # the – under Diamonds
    assert opt.text == "–" and opt.displayAlignment & Qt.AlignRight
    look.initStyleOption(opt, t.model().index(0, 3))
    assert opt.displayAlignment & Qt.AlignRight
    look.initStyleOption(opt, t.model().index(0, 4))      # a date is not a figure
    assert not opt.displayAlignment & Qt.AlignRight or t.item(0, 4).textAlignment() & Qt.AlignRight
    app.processEvents()
    assert t.horizontalHeaderItem(3).textAlignment() & Qt.AlignRight, "the heading sits over its figures"
    t.close()


def test_drawing_changes_nothing_that_sorting_or_export_reads(app):
    from tthostkit.ui.export import table_of
    t, look = table(app)
    t.grab()                                        # every cell is painted: chips, people, figures, buttons
    heads, rows = table_of(t)
    assert heads == HEADS
    assert rows[0][:3] == ["Maya @maya.demo", "Whale", "Rising"] and rows[0][3] == "12400" and rows[2][3] == "–"
    assert [t.item(0, c).text() for c in range(3)] == ROWS[0][:3]
    t.close()


def test_painting_every_kind_of_cell_does_not_fail(app):
    from tthostkit.ui import theme
    from tthostkit.ui.pages.insights import fill, make_table
    from tthostkit.ui.tablelook import row_look
    for mode in ("dark", "light"):
        theme._current = theme.DARK if mode == "dark" else theme.LIGHT
        t = make_table(HEADS)
        look = row_look(t, kinds={5: "chip"})        # a hinted chip column with words that are not categories: drawn as text
        t.on_double(lambda r, c: None)
        fill(t, [list(r) for r in ROWS] + [["", "", "", "", "", "", ""]], max_rows=10)
        look.hints = {0: "person", 5: "chip"}
        look.forget()
        for w in (900, 420, 180):
            t.resize(w, 200)
            look._hover = 1
            assert not t.grab().isNull()
        t.close()
    theme._current = theme.DARK


# -- the replay ---------------------------------------------------------------------------------------------
def tabs(app, width: int):
    from PySide6.QtWidgets import QTabWidget, QWidget
    from tthostkit.ui import icons, theme
    from tthostkit.ui.livetabs import TABS
    from tthostkit.ui.replay import TAB_TEXT, FitTabs
    tw = QTabWidget()
    keys = [k for k, _t, _i in TABS] + ["whole"]
    for k, _text, icon in TABS + [("whole", "", "sparkles")]:
        tw.addTab(QWidget(), icons.icon(icon, theme.current().text2, 16), TAB_TEXT[k][0])
    tw.resize(width, 200)
    fit = FitTabs(tw, [TAB_TEXT[k] for k in keys])
    tw.show()
    app.processEvents()
    return tw, fit


def test_replay_tabs_never_run_off_the_edge(app):
    for width in (1200, 700, 520, 420, 360, 300):
        tw, fit = tabs(app, width)
        bar = tw.tabBar()
        assert not bar.usesScrollButtons()
        assert bar.sizeHint().width() <= width, (width, fit.mode, bar.sizeHint().width())
        last = bar.tabRect(bar.count() - 1)
        assert last.right() <= width, "the last tab is in sight"
        for i in range(bar.count()):
            assert bar.tabToolTip(i) and bar.accessibleTabName(i), "a tab shown as an icon still has its name"
        tw.close()
    tw, fit = tabs(app, 1200)
    assert fit.mode == 0 and [tw.tabText(i) for i in range(tw.count())][:3] == ["Chat", "Gift feed", "Top gifters"]
    tw.resize(300, 200)
    app.processEvents()
    assert fit.mode >= 3 and all(tw.tabText(i) == "" for i in range(tw.count())), "icons only, each named in its tooltip"
    for width in range(320, 1200, 10):       # the width for it depends on the font the test runs with: find it
        tw.resize(width, 200)
        app.processEvents()
        if fit.mode == 2:
            break
    assert fit.mode == 2 and tw.tabText(tw.currentIndex()) == "Chat", "the open tab keeps its name while there is room"
    tw.resize(300, 200)
    app.processEvents()
    tw.setCurrentIndex(4)
    app.processEvents()
    assert tw.tabBar().sizeHint().width() <= 300
    tw.resize(1200, 200)
    app.processEvents()
    assert fit.mode == 0 and tw.tabText(1) == "Gift feed"
    tw.close()


def test_the_inner_gift_tab_is_not_called_the_same_as_the_outer_one():
    from tthostkit.ui.pages.pastlive import TABS as OUTER
    from tthostkit.ui.replay import TAB_TEXT
    outer = {text for _k, text in OUTER}
    assert "Gifts" in outer
    assert not {v[0] for v in TAB_TEXT.values()} & (outer - {"Stats", "People"})   # Stats and People mean the same in both
    assert TAB_TEXT["gifts"][0] == "Gift feed"


def test_a_guest_count_keeps_the_tabs_fitting(app):
    tw, fit = tabs(app, 420)
    fit.set_label(5, "Guests (3)", "Guests (3)")
    app.processEvents()
    assert tw.tabBar().sizeHint().width() <= 420 and tw.tabBar().accessibleTabName(5) == "Guests (3)"
    tw.close()


@pytest.fixture
def replay_win(tmp_path, monkeypatch):
    from tthostkit import paths
    from tthostkit.ui import widgets
    monkeypatch.setattr(widgets, "_UI_STATE", {})
    monkeypatch.setattr(widgets, "save_ui_state", lambda: None)
    dp = paths.DataPaths(tmp_path / "data")
    engine = types.SimpleNamespace(dp=dp, money=lambda acc: (0.005, "$"), acc_get=lambda a, k: "")
    db = types.SimpleNamespace(account=lambda *a, **k: None)
    return types.SimpleNamespace(db=db, engine=engine, toast=lambda *a, **k: None, browse=lambda h: None,
                                 open_path=lambda p: None, reveal=lambda p: None)


def broadcast(tmp_path, with_recording: bool) -> dict:
    t0 = time.time() - 7200
    log = tmp_path / "live.jsonl"
    u = {"id": "1", "handle": "maya.demo", "nickname": "Maya"}
    lines = [{"t": "connect", "ts": t0, "room_id": "77"}]
    for i in range(40):
        lines.append({"t": "comment", "ts": t0 + 10 + i * 20, "user": u, "text": f"hello {i}"})
    lines.append({"t": "gift", "ts": t0 + 300, "user": u, "gift": "Rose", "count": 1, "diamonds": 1})
    log.write_text("\n".join(json.dumps(x) for x in lines), encoding="utf-8")
    b = {"account_id": None, "handle": "nova.demo", "nickname": "Nova", "room_id": "77", "title": "", "start": t0, "end": t0 + 900,
         "open": False, "peak_viewers": 0, "logs": [str(log)], "recordings": [], "session_ids": [1], "key": "nova-77"}
    if with_recording:
        folder = tmp_path / "data" / "Recordings" / "nova.demo"
        folder.mkdir(parents=True, exist_ok=True)
        f = folder / ("nova.demo_" + time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(t0 + 5)) + ".mp4")
        f.write_bytes(b"")
        b["recordings"] = [str(f)]
    return b


def test_a_live_with_no_recording_gives_the_room_to_the_lists(app, replay_win, tmp_path):
    from tthostkit.ui.replay import ReplayPanel
    p = ReplayPanel(replay_win, broadcast(tmp_path, False), header=False)
    try:
        assert not p.parts
        p.resize(1000, 600)
        p.show()
        app.processEvents()
        time.sleep(0.1)
        app.processEvents()
        assert p.no_rec.isVisible() and not p.video.isVisible()
        assert p.split.orientation() == Qt.Vertical, "the timeline and buttons sit above, the lists take the rest"
        top, rest = p.split.sizes()
        assert top < 260 and rest > 300, (top, rest)
        assert p.no_rec.height() < 90
        assert not p.mute_btn.isVisible() and not p.clip_btn.isVisible() and p.play_btn.isVisible()
        assert p.timeline.isVisible() and p.list.isVisible() and p.list.height() > 150
        p.toggle()                      # play steps through the chat with no video
        assert p.playing
        p.toggle()
    finally:
        p.shutdown()
        p.close()


def test_a_live_with_a_recording_keeps_the_video_and_fits_a_small_window(app, replay_win, tmp_path):
    from tthostkit.ui.replay import ReplayPanel
    p = ReplayPanel(replay_win, broadcast(tmp_path, True), header=False)
    try:
        assert p.parts
        p.resize(770, 500)              # the room a 1000x650 window leaves the replay
        p.show()
        app.processEvents()
        assert p.video.isVisible() and not p.no_rec.isVisible()
        assert p.split.orientation() == Qt.Horizontal
        assert p.video.height() >= 180, "the video keeps a sensible height"
        left = p.split.widget(0)
        assert left.minimumSizeHint().height() <= 500, "video, timeline and buttons fit the height without overlapping"
        assert p.timeline.height() == 88
        assert p.rtabs.tabBar().sizeHint().width() <= p.rtabs.width()
    finally:
        p.shutdown()
        p.close()


def test_one_click_on_a_chat_line_still_jumps_and_the_dots_open_its_menu(app, replay_win, tmp_path):
    from tthostkit.ui.replay import ReplayPanel
    p = ReplayPanel(replay_win, broadcast(tmp_path, False), header=False)
    try:
        p.resize(900, 600)
        p.show()
        app.processEvents()
        look = p.list._row_look
        assert look._row_buttons(3) == ["menu"], "a click anywhere on the line already jumps: no chevron needed"
        ix = p.model.index(3, 0)
        p.list.scrollTo(ix)
        app.processEvents()
        row = p.list.visualRect(ix)
        click(app, p.list, QPoint(row.left() + 30, row.center().y()))
        click(app, p.list, QPoint(row.left() + 30, row.center().y()), QEvent.MouseButtonRelease)
        assert abs(p.pos - (p.model.items[3]["pos"] - 1)) < 0.01
        was = p.pos
        asked = []
        p.list.customContextMenuRequested.disconnect()
        p.list.customContextMenuRequested.connect(lambda pos: asked.append(p.list.indexAt(pos).row()))
        ix = p.model.index(6, 0)
        r = look.button_rect(6, "menu")
        click(app, p.list, r.center())
        click(app, p.list, r.center(), QEvent.MouseButtonRelease)
        assert asked == [6] and p.pos == was, "the menu button does not also jump"
        p.list.setCurrentIndex(p.model.index(8, 0))
        QApplication.sendEvent(p.list, QKeyEvent(QEvent.KeyPress, Qt.Key_Return, Qt.NoModifier))
        assert abs(p.pos - (p.model.items[8]["pos"] - 1)) < 0.01, "Enter jumps to the selected line"
        assert "three dots" in p.model.data(ix, Qt.ToolTipRole)
    finally:
        p.shutdown()
        p.close()


# -- a table narrower than its columns ----------------------------------------------------------------
def test_a_narrow_table_scrolls_sideways_instead_of_hiding_values_or_cutting_figures(app):
    """Too narrow for every column at its least: the table scrolls inside its card. No figure is cut, no label
    is cut to a letter, and the last column keeps its value beside the buttons at the end of the row."""
    from PySide6.QtWidgets import QStyledItemDelegate
    t, look = table(app, width=300)
    t.on_double(lambda r, c: None)            # connected after the fill, as the pages do: the arrow still gets its room
    t.setContextMenuPolicy(Qt.CustomContextMenu)
    t.customContextMenuRequested.connect(lambda pos: None)
    look.forget()
    t.fit_columns()
    app.processEvents()
    hh = t.horizontalHeader()
    assert t.horizontalScrollBarPolicy() == Qt.ScrollBarAsNeeded and t.sideways_extra() > 0
    kinds = look.kinds()
    opt = QStyleOptionViewItem()
    opt.font = t.font()
    for c in range(1, t.columnCount()):
        if kinds[c] in ("number", "chip"):
            need = max(look.sizeHint(opt, t.model().index(r, c)).width() for r in range(t.rowCount()))
            assert hh.sectionSize(c) >= need, (c, HEADS[c], hh.sectionSize(c), need)
    last = t.columnCount() - 1
    plain = max(QStyledItemDelegate.sizeHint(look, opt, t.model().index(r, last)).width() for r in range(t.rowCount()))
    assert hh.sectionSize(last) >= plain + look._zone_width() and look._zone_width() == 2 * 24 + 4
    assert t.height() == t._fit_h + t.sideways_extra(), "the scroll bar has its own room: it covers no row"
    # wide again: every column fits, and the bar goes away
    t.resize(1200, 240)
    app.processEvents()
    assert t.horizontalScrollBarPolicy() == Qt.ScrollBarAlwaysOff and t.sideways_extra() == 0
    assert sum(hh.sectionSize(c) for c in range(t.columnCount())) <= t.viewport().width()
    t.close()


def test_every_heading_says_itself_in_full_when_pointed_at(app):
    """A heading shortened with … (a long language over a narrow column) is never the only place its words are."""
    t, _look = table(app, width=300)
    for c in range(t.columnCount()):
        assert t.horizontalHeaderItem(c).toolTip() == HEADS[c]
    assert t.horizontalHeader().textElideMode() == Qt.ElideRight
    t.close()


def test_a_figure_heading_in_the_last_column_does_not_sit_over_the_row_buttons(app):
    t, look = table(app)
    t.on_double(lambda r, c: None)
    look.forget()
    app.processEvents()
    look._align_headers()
    last = t.columnCount() - 1
    assert look.kinds()[last] == "number" and look._zone_width() > 0
    assert t.horizontalHeaderItem(last).textAlignment() & Qt.AlignLeft
    assert t.horizontalHeaderItem(3).textAlignment() & Qt.AlignRight      # other figure columns: heading over the figures
    t.close()
