"""The window's shell: the menu and what it hides, the quick buttons in the sidebar, Logs inside About, the
Live page choosing a live by itself, the Recordings page, pinned accounts first in every list, and a
window that stays whole on the screen and comes back from the tray as it was."""
from __future__ import annotations

import os
import sys
import time
import types

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox, QWidget  # noqa: E402


# -- pinned accounts: one order for every list (no window needed) ---------------------------------
def test_account_order_puts_pinned_first_in_pin_order():
    from tthostkit.logic import account_order
    accs = [{"id": i, "handle": h} for i, h in enumerate(("ana.demo", "bo.demo", "cy.demo", "dee.demo"), start=1)]
    out = account_order(accs, [3, 1])
    assert [a["id"] for a in out] == [3, 1, 2, 4]          # pinned in the order they were pinned, the rest as they came
    assert out is not accs and [a["id"] for a in accs] == [1, 2, 3, 4]   # a new list; the one given is left alone
    assert [a["id"] for a in account_order(accs, [])] == [1, 2, 3, 4]
    assert [a["id"] for a in account_order(accs, None)] == [1, 2, 3, 4]
    assert [a["id"] for a in account_order(accs, [99, "x", 4, 4])] == [4, 1, 2, 3]   # ids of no account, and junk, change nothing
    assert account_order([], [1]) == []


def test_pins_are_kept_in_the_database_and_order_every_list(tmp_path):
    from tthostkit import logic
    from tthostkit.db import Database
    db = Database(tmp_path / "pins.sqlite3")
    ids = {h: db.add_account(h) for h in ("ana.demo", "bo.demo", "cy.demo")}
    assert logic.pinned_ids(db) == [] and [a["handle"] for a in db.accounts()] == ["ana.demo", "bo.demo", "cy.demo"]
    logic.set_pinned(db, ids["cy.demo"], True)
    logic.set_pinned(db, ids["bo.demo"], True)
    logic.set_pinned(db, ids["cy.demo"], True)                      # pinning again moves it behind the later pin
    assert logic.pinned_ids(db) == [ids["bo.demo"], ids["cy.demo"]]
    assert [a["handle"] for a in db.accounts()] == ["bo.demo", "cy.demo", "ana.demo"]
    assert [a["handle"] for a in db.accounts(enabled_only=True)] == ["bo.demo", "cy.demo", "ana.demo"]
    assert logic.is_pinned(db, ids["bo.demo"]) and not logic.is_pinned(db, ids["ana.demo"])
    again = Database(tmp_path / "pins.sqlite3")                     # the next start reads the same pins
    assert logic.pinned_ids(again) == [ids["bo.demo"], ids["cy.demo"]]
    logic.set_pinned(db, ids["bo.demo"], False)
    assert [a["handle"] for a in db.accounts()] == ["cy.demo", "ana.demo", "bo.demo"]


def test_a_pin_list_that_cannot_be_read_pins_nothing():
    from tthostkit.logic import pinned_ids

    class Broken:
        def one(self, *_a):
            raise RuntimeError("no such table")
    assert pinned_ids(Broken()) == []


# -- the window on the screen ------------------------------------------------------------------------
def test_fit_rect_keeps_the_whole_window_on_the_screen():
    from tthostkit.ui.main_window import fit_rect
    area = (0, 0, 1920, 1040)
    assert fit_rect(100, 80, 1320, 860, *area, 1040, 680) == (100, 80, 1320, 860)          # already fine: untouched
    assert fit_rect(1500, 900, 1320, 860, *area, 1040, 680) == (600, 180, 1320, 860)       # hung off the right and bottom
    assert fit_rect(-400, -50, 1320, 860, *area, 1040, 680) == (0, 0, 1320, 860)           # hung off the left and top
    assert fit_rect(0, 0, 500, 300, *area, 1040, 680) == (0, 0, 1040, 680)                 # smaller than its smallest size
    assert fit_rect(50, 50, 3000, 2000, *area, 1040, 680) == (0, 0, 1920, 1040)            # larger than the screen
    assert fit_rect(0, 0, 500, 300, 0, 0, 900, 600, 1040, 680) == (0, 0, 900, 600)         # a screen smaller than the smallest size
    assert fit_rect(2500, 100, 1320, 860, 1920, 0, 1280, 984, 1040, 680) == (1920, 100, 1280, 860)   # a second screen to the right


# -- the recordings list, without a window --------------------------------------------------------------
def make_recordings(root, now=None):
    now = now or time.time()
    made = []
    for folder, n in (("nova.demo", 3), ("kiran.demo", 2), ("old.demo", 1)):
        (root / folder).mkdir(parents=True, exist_ok=True)
        for i in range(n):
            t = now - (len(made) + 1) * 86400
            f = root / folder / f"{folder}_{time.strftime('%Y-%m-%d_%H-%M-%S', time.localtime(t))}.mp4"
            f.write_bytes(b"x" * (1000 + len(made)))
            made.append(f)
    (root / "nova.demo" / "notes.txt").write_text("not a recording", encoding="utf-8")
    return made


def test_scan_lists_every_recording_newest_first(tmp_path):
    from tthostkit.ui.pages import recordings as rec
    made = make_recordings(tmp_path)
    rows = rec.scan(tmp_path)
    assert [r["path"] for r in rows] == [str(f) for f in made]            # made newest first; the text file is left out
    assert rows[0]["folder"] == "nova.demo" and rows[0]["size"] == 1000 and rows[0]["name"] == made[0].name
    assert all(a["when"] >= b["when"] for a, b in zip(rows, rows[1:]))
    assert rec.scan(tmp_path / "missing") == []
    stop = __import__("threading").Event()
    stop.set()
    assert rec.scan(tmp_path, stop) == []                                   # asked to stop: nothing half-read is shown


def test_filter_by_account_name_and_date(tmp_path):
    from tthostkit.ui.pages import recordings as rec
    when = time.mktime((2026, 3, 7, 20, 15, 0, 0, 0, -1))                    # a Saturday in March
    rows = [{"path": f"/r/{h}/{h}_x.mp4", "folder": h, "name": f"{h}_2026-03-0{d}_20-15-00.mp4", "size": 1, "mtime": when,
             "when": when + (d - 7) * 86400} for h, d in (("nova.demo", 7), ("kiran.demo", 8), ("nova.demo", 9))]
    names = {"nova.demo": "Nova Rivera (@nova.demo)", "kiran.demo": "Kiran Cooks (@kiran.demo)"}
    assert len(rec.filtered(rows)) == 3
    assert [r["folder"] for r in rec.filtered(rows, folder="kiran.demo")] == ["kiran.demo"]
    assert len(rec.filtered(rows, "rivera", names=names)) == 2               # the nickname, not only the file name
    assert len(rec.filtered(rows, "@nova", names=names)) == 2
    assert len(rec.filtered(rows, "2026-03-07", names=names)) == 1
    assert len(rec.filtered(rows, "saturday", names=names)) == 1
    assert len(rec.filtered(rows, "nova march", names=names)) == 2           # every word must fit
    assert rec.filtered(rows, "nova december", names=names) == []
    assert len(rec.filtered(rows, "cooks", folder="nova.demo", names=names)) == 0


def test_length_is_read_from_what_ffmpeg_says():
    from tthostkit.ui.pages.recordings import parse_duration
    assert parse_duration("Input #0\n  Duration: 01:12:40.50, start: 0.0, bitrate: 900 kb/s") == 4360.5
    assert parse_duration("  Duration: 00:00:09.00, start") == 9.0
    assert parse_duration("  Duration: N/A, bitrate: N/A") is None           # unknown stays unknown, never a guess
    assert parse_duration("") is None


# -- the window ---------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


class FakeViewer(QWidget):
    """Stands in for the live viewer, which needs TikTok and a player."""

    def __init__(self, win, handle):
        super().__init__()
        from tthostkit.ui.widgets import button
        self.handle = handle
        self.close_btn = button("Close")

    def shutdown(self):
        pass


@pytest.fixture(scope="module")
def win(app, tmp_path_factory):
    tmp = tmp_path_factory.mktemp("shell")
    mp = pytest.MonkeyPatch()
    mp.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp / "settings"))
    mp.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp / "settings"))
    from tthostkit.db import Database
    from tthostkit.engine import Engine
    from tthostkit.settings import Settings
    from tthostkit.ui import theme, widgets
    from tthostkit.ui.main_window import MainWindow
    from tthostkit.ui.pages import live as live_mod
    from tthostkit.ui.pages import recordings as rec_mod

    mp.setattr(widgets, "_UI_STATE", {})
    mp.setattr(widgets, "save_ui_state", lambda: None)
    mp.setattr(live_mod, "LiveViewer", FakeViewer)
    mp.setattr(rec_mod, "probe", lambda ffmpeg, path, thumb: (75.0, False))    # no ffmpeg in a test
    s = Settings(tmp / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp / "data"), "general.start_with_windows": False, "general.sidebar": "pinned"})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    now = time.time()
    for i, h in enumerate(("nova.demo", "kiran.demo", "trail.demo")):
        aid = db.add_account(h)
        db.update_account(aid, user_id=str(100 + i), nickname=h.split(".")[0].title(), followers=10 + i)
        for k in range(2):  # two finished lives each
            start = now - (i * 2 + k + 1) * 86400
            db.x("INSERT INTO live_sessions(account_id, room_id, started_ts, ended_ts, peak_viewers, comments, diamonds) "
                 "VALUES(?,?,?,?,?,?,?)", (aid, f"room{i}{k}", start, start + 1800, 40 + i, 12, 300))
    make_recordings(dp.recordings, now)
    theme.apply(app, "dark")
    w = MainWindow(app, s, db, Engine(s, db, dp))
    w.resize(1300, 820)
    yield w
    for p in list(w.pages.values()):
        if hasattr(p, "shutdown"):
            p.shutdown()
    w.hide()   # (not deleted: taking the main window apart before the interpreter ends crashed the run on exit, after every test had passed)
    mp.undo()


def pump(app, until=None, seconds=3.0):
    end = time.time() + seconds
    while time.time() < end:
        app.processEvents()
        if until is not None and until():
            break
        if until is None:
            break
        time.sleep(0.01)
    app.processEvents()


def set_area(win, app, name, on):
    """Change one "Hide what I don't use" switch as Settings does."""
    win.settings.set("areas." + name, on)
    pump(app)
    pump(app)


def test_menu_has_recordings_after_accounts_and_no_logs(win):
    from tthostkit.ui import main_window as mw
    keys = [x[0] for x in mw.NAV if x is not None]
    assert keys.index("recordings") == keys.index("accounts") + 1
    assert "logs" not in keys and "logs" not in win.nav
    assert "logs" in win.PAGE_KEYS and "recordings" in win.PAGE_KEYS
    assert set(keys) <= set(mw.NAV_TIPS) and all(k in mw.SHORTCUTS for k in keys)
    assert mw.SHORTCUTS["dashboard"] == "Ctrl+1" and mw.SHORTCUTS["recordings"] == "Ctrl+5" and mw.SHORTCUTS["about"] == "Ctrl+0"
    assert len(set(mw.SHORTCUTS.values())) == len(mw.SHORTCUTS)                 # no two pages on one key
    assert "Ctrl+5" in win.nav["recordings"].toolTip() and win.nav["recordings"].accessibleName() == "Recordings"


def test_logs_open_from_about_and_from_the_jump_list(win, app):
    win.go("about")
    about = win.page("about")
    assert about.logs_btn.text().strip() == "Open logs" and about.logs_btn.toolTip() and about.logs_btn.accessibleName()
    about.logs_btn.click()
    pump(app)
    assert win.stack.currentWidget() is win.page("logs")
    assert win.nav["about"].isChecked()                                          # About stays lit: Logs lives there
    win.go("dashboard")
    win._shortcut_go("logs")                                                    # Ctrl+Shift+G
    assert win.stack.currentWidget() is win.page("logs")
    from tthostkit.ui.dive import Palette
    pal = Palette(win)
    pages = {e["text"]: e for e in pal.entries("") if e["kind"] == "page"}
    assert "Logs" in pages and any(t.startswith("Recordings") for t in pages)
    win.go("dashboard")
    pages["Logs"]["run"]()
    assert win.stack.currentWidget() is win.page("logs")
    pal.deleteLater()


def test_quick_buttons_have_names_open_and_tips_always(win, app):
    win.show()
    pump(app)
    win.settings.set("general.sidebar", "pinned")
    pump(app, lambda: not win._rail)
    names = [b.text().strip() for b in win.quick]
    assert names == ["Pause", "Capture", "Quiet", "Light"] or names == ["Pause", "Capture", "Quiet", "Dark"]
    assert all(b.toolTip() and b.accessibleName() for b in win.quick)
    inner = win.status_card.width() - 24
    for b in win.quick:                                                            # nothing clipped: each fits its half of the card
        needs = b.fontMetrics().horizontalAdvance(b.text()) + b.iconSize().width() + 4 + 12   # name, symbol, gap, padding
        assert b.isVisible() and needs <= b.width() and b.width() <= inner, (b.text(), needs, b.width())
        assert b.geometry().right() <= win.status_card.width()
    win.settings.set("general.sidebar", "auto")                                    # the narrow rail
    pump(app, lambda: win._rail, 2.0)
    assert win._rail and all(b.text() == "" for b in win.quick)
    assert all(b.isVisible() and b.toolTip() and b.accessibleName() for b in win.quick)
    from tthostkit.ui import main_window as mw
    for b in win.quick:
        assert b.width() <= mw.SIDE_RAIL - 20 and win.status_card.geometry().right() <= mw.SIDE_RAIL
    assert win.status_card.geometry().bottom() <= win.side.height()
    win.settings.set("general.sidebar", "pinned")
    pump(app, lambda: not win._rail, 2.0)
    assert [b.text().strip() for b in win.quick] == names
    win.hide()


def test_hidden_areas_leave_the_menu_the_shortcuts_and_the_jump_list(win, app):
    from tthostkit.ui.dive import Palette
    win.show()
    win.go("search")
    assert not win.nav["search"].isHidden()
    set_area(win, app, "search", False)
    try:
        assert win.nav["search"].isHidden() and win.page_hidden("search") and not win.area_on("search")
        assert win.stack.currentWidget() is win.page("dashboard")                   # the page on show was hidden: Dashboard
        win._shortcut_go("search")
        assert win.stack.currentWidget() is win.page("dashboard")                   # its number does nothing now
        pal = Palette(win)
        assert not any(e["kind"] == "page" and e["text"].startswith("Search") for e in pal.entries(""))
        pal.deleteLater()
        set_area(win, app, "recordings", False)
        assert win.nav["recordings"].isHidden() and not win.nav["accounts"].isHidden()
    finally:
        set_area(win, app, "search", True)
        set_area(win, app, "recordings", True)
    assert not win.nav["search"].isHidden() and not win.nav["recordings"].isHidden()
    win._shortcut_go("search")
    assert win.stack.currentWidget() is win.page("search")
    assert win.area_on("no_such_area")                                              # a switch that does not exist counts as on
    win.hide()


def test_copilot_buttons_follow_their_switch(win, app):
    from PySide6.QtWidgets import QPushButton
    win.show()
    win.go("insights")
    pump(app)
    b = win.page("insights").copilot_btn
    extra = QPushButton("Co-pilot", win)       # any button marked as the co-pilot's, as the live viewer's is
    extra.setProperty("area", "copilot")
    extra.show()
    assert not b.isHidden()
    set_area(win, app, "copilot", False)
    try:
        assert b.isHidden() and extra.isHidden()
    finally:
        set_area(win, app, "copilot", True)
    assert not b.isHidden() and not extra.isHidden()
    extra.deleteLater()
    win.hide()


def live_ids(win):
    return {a["handle"]: a["id"] for a in win.db.accounts()}


def set_live(win, *handles):
    win.db.x("UPDATE accounts SET is_live=0")
    for h in handles:
        win.db.update_account(live_ids(win)[h], is_live=1, live_since=time.time() - 60, room_id="r-" + h)


def fresh_live_page(win, app):
    """The Live page as it is when first opened: nobody chosen."""
    old = win.pages.pop("live", None)
    if old is not None:
        old.shutdown()
        win.stack.removeWidget(old)
        old.deleteLater()
    win.go("dashboard")
    pump(app)
    win.go("live")
    return win.page("live")


def test_live_page_with_nobody_live_lists_the_latest_lives(win, app):
    win.show()
    set_live(win)
    page = fresh_live_page(win, app)
    pump(app)
    assert page.selected is None and page.stack.currentWidget() is page.placeholder
    idle = page.idle
    assert idle.title.text() == "Nobody is live right now" and not idle.table.isHidden()
    assert len(idle.rows) == 6 and idle.rows == sorted(idle.rows, key=lambda b: -b["start"])   # every account's, newest first
    assert idle.no_lives.isHidden() and idle.no_accounts.isHidden()
    newest = idle.rows[0]
    idle._open(0)                                                                    # one click: its replay
    pump(app)
    assert page.selected == newest["account_id"] and page.pane is not None and page.pane.view is not None
    assert page.pane.view.b["key"] == newest["key"]
    win.hide()


def test_live_page_opens_the_one_live_by_itself(win, app):
    win.show()
    set_live(win, "kiran.demo")
    page = fresh_live_page(win, app)
    pump(app, lambda: page.selected is not None)
    assert page.selected == live_ids(win)["kiran.demo"]
    assert isinstance(page.pane.viewer, FakeViewer) and page.pane.stack.currentWidget() is page.pane.viewer
    win.hide()


def test_live_page_picks_the_first_of_several_and_never_takes_the_users_choice(win, app):
    win.show()
    set_live(win, "trail.demo", "kiran.demo")
    page = fresh_live_page(win, app)
    pump(app, lambda: page.selected is not None)
    first_live = next(a for a in win.db.accounts() if a["is_live"])
    assert page.selected == first_live["id"]                                         # the first live one in the list
    mine = live_ids(win)["nova.demo"]                                                # the user picks someone who is offline
    page.select(mine)
    for _ in range(3):
        page.refresh(force=True)
        pump(app)
        pump(app)
    assert page.selected == mine
    set_live(win, "trail.demo", "kiran.demo", "nova.demo")                           # more go live: the choice still stands
    win.db.update_account(live_ids(win)["nova.demo"], is_live=0)
    page.refresh(force=True)
    pump(app)
    pump(app)
    assert page.selected == mine
    win.hide()


def test_watch_opens_the_account_asked_for_not_the_first_live(win, app):
    win.show()
    set_live(win, "kiran.demo", "trail.demo")
    fresh_live_page(win, app)
    win.go("dashboard")
    page = win.pages["live"]
    page._drop_pane()
    page.selected = None
    win.watch("trail.demo")
    pump(app)
    pump(app)
    assert page.selected == live_ids(win)["trail.demo"] and page.pane.viewer.handle == "trail.demo"
    set_live(win)
    win.hide()


def recordings_page(win, app):
    win.show()
    win.go("recordings")
    page = win.page("recordings")
    pump(app, lambda: page._scanned_once and not page._scanning, 8.0)
    return page


def test_recordings_page_lists_filters_and_searches(win, app):
    page = recordings_page(win, app)
    m = page.model
    assert m.rowCount() == 6 and not page.view.isHidden() and page.empty_none.isHidden()
    assert "6 recordings" in page.summary.text()
    whens = [r["when"] for r in m.rows]
    assert whens == sorted(whens, reverse=True)                                       # newest first
    assert m.data(m.index(0, 0)) == "Nova (@nova.demo)"                              # the account, not just a folder name
    assert any(m.data(m.index(i, 0)) == "@old.demo" for i in range(6))               # an account no longer watched
    assert [page.acc.itemText(i) for i in range(page.acc.count())][0] == "All accounts"
    assert page.acc.findData("old.demo") > 0
    page.acc.setCurrentIndex(page.acc.findData("kiran.demo"))
    pump(app)
    assert m.rowCount() == 2 and "Showing 2 of 6" in page.summary.text()
    page.acc.setCurrentIndex(0)
    page.search.setText("nova")
    pump(app)
    assert m.rowCount() == 3
    page.search.setText("no such recording")
    pump(app)
    assert m.rowCount() == 0 and page.view.isHidden() and not page.empty_filter.isHidden()
    page._clear_filters()
    pump(app)
    assert m.rowCount() == 6
    for b in (page.b_play, page.b_show, page.b_keep, page.b_del):
        assert b.toolTip() and b.accessibleName()
    win.hide()


def test_recordings_length_is_read_in_the_background_and_never_guessed(win, app):
    page = recordings_page(win, app)
    m = page.model
    r = m.rows[0]
    assert page.length_text(r) in ("…", "1:15")                                       # not known yet says so
    m.data(m.index(0, 0), Qt.DecorationRole)                                          # the row is drawn: its length is asked for
    pump(app, lambda: page.prober.known(r) is not None, 8.0)
    assert page.length_text(r) == "1:15" and page.seconds(r) == 75.0
    page.prober.info[page.prober.key(m.rows[1])] = {"s": None, "t": False}
    assert page.length_text(m.rows[1]) == "unknown"
    win.hide()


def test_recordings_delete_asks_first_and_keeps_what_is_kept(win, app, monkeypatch):
    from PySide6.QtCore import QFile
    from tthostkit.ui.pages import recordings as rec_mod
    from tthostkit import recstatus
    from tthostkit.ui import recstatus as rs_ui
    page = recordings_page(win, app)
    page._read_kept()
    m = page.model
    keep_path, go_path = m.rows[0]["path"], m.rows[1]["path"]
    win.db.x("UPDATE live_sessions SET recording_path=? WHERE id=(SELECT MIN(id) FROM live_sessions)", (go_path,))
    page.view.selectRow(0)
    pump(app)
    assert page.b_keep.isEnabled() and not page.b_keep.isChecked()
    page._toggle_keep()
    assert recstatus.is_kept(win.db, keep_path) and page.status(m.rows[0]) == "Kept for ever" and page.b_keep.isChecked()
    asked: list[str] = []
    named: list[list[str]] = []
    trashed: list[str] = []
    # the question about the kept ones, by name (ui/recstatus.confirm_delete): here answered "leave them alone"
    monkeypatch.setattr(rs_ui, "confirm_delete", lambda w, paths, parent=None: named.append(
        [str(p) for p in paths if recstatus.is_kept(w.db, p)]) or [p for p in map(rs_ui.Path, paths) if not recstatus.is_kept(w.db, p)])
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda _p, _t, text, *a, **k: asked.append(text) or QMessageBox.No))
    monkeypatch.setattr(QFile, "moveToTrash", staticmethod(lambda p: trashed.append(p) or os.remove(p) or True))
    page._delete()                                                                     # only the kept one chosen: asked about by name, left alone
    assert named == [[keep_path]] and asked == [] and os.path.exists(keep_path) and recstatus.is_kept(win.db, keep_path)
    page.view.selectAll()
    pump(app)
    page._delete()                                                                     # asked, answered No: nothing goes
    assert len(asked) == 1 and trashed == [] and m.rowCount() == 6
    assert "5 recordings" in asked[0] and "Recycle Bin" in asked[0] and "not deleted" in asked[0] and "Keep for ever" in asked[0]
    assert recstatus.is_kept(win.db, keep_path)
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *_a, **_k: QMessageBox.Yes))
    page.view.clearSelection()
    row = next(i for i, r in enumerate(m.rows) if r["path"] == go_path)
    page.view.selectRow(row)
    pump(app)
    page._delete()
    assert trashed == [go_path] and not os.path.exists(go_path) and os.path.exists(keep_path)
    assert m.rowCount() == 5 and all(r["path"] != go_path for r in m.rows)
    assert win.db.one("SELECT COUNT(*) n FROM live_sessions WHERE recording_path=?", (go_path,))["n"] == 0
    assert win.db.one("SELECT COUNT(*) n FROM live_sessions")["n"] == 6                # the lives themselves stay
    page._toggle_keep() if page.selected() else None
    win.hide()


def test_keep_control_is_hidden_when_this_version_has_no_marks(monkeypatch):
    import tthostkit
    from tthostkit.ui.pages import recordings as rec_mod
    monkeypatch.setitem(sys.modules, "tthostkit.recstatus", None)                      # the module is not there
    monkeypatch.delattr(tthostkit, "recstatus", raising=False)
    assert rec_mod.recstatus() is None
    half = types.ModuleType("tthostkit.recstatus")                                     # there, but without the two functions
    monkeypatch.setitem(sys.modules, "tthostkit.recstatus", half)
    monkeypatch.setattr(tthostkit, "recstatus", half, raising=False)
    assert rec_mod.recstatus() is None
    half.is_kept = lambda db, p: False
    half.set_kept = lambda db, p, on: None
    assert rec_mod.recstatus() is half


def test_pinning_an_account_moves_it_to_the_top_of_the_lists(win, app):
    from tthostkit import logic
    win.show()
    set_live(win)
    win.go("accounts")
    page = win.page("accounts")
    trail = live_ids(win)["trail.demo"]
    page.select(trail)
    pump(app)
    assert page.b_pin.text().strip() == "Pin" and page.b_pin.toolTip() and page.b_pin.accessibleName()
    page.b_pin.click()
    pump(app)
    try:
        assert logic.pinned_ids(win.db) == [trail]
        assert page.list.item(0).data(Qt.UserRole) == trail and page.selected == trail
        assert page.b_pin.text().strip() == "Pinned" and page.b_pin.isChecked()
        lp = fresh_live_page(win, app)
        pump(app)
        ids = [lp.people.item(i).data(Qt.UserRole) for i in range(lp.people.count()) if lp.people.item(i).data(Qt.UserRole)]
        assert ids[0] == trail                                                        # the Live list too
        from tthostkit.ui.dive import account_build
        menu = account_build(win, win, win.db.account(trail))
        assert any(a.text() == "Unpin" for a in menu.actions())
        menu.deleteLater()
        rp = recordings_page(win, app)
        assert rp.acc.itemData(1) == "trail.demo"                                     # and every account picker
    finally:
        logic.set_pinned(win.db, trail, False)
    win.go("accounts")
    page._data_sig = None
    page.refresh()
    assert page.b_pin.text().strip() == "Pin" and page.list.item(0).data(Qt.UserRole) != trail
    win.hide()


def test_back_from_minimised_the_pages_look_as_they_did(win, app):
    from tthostkit.ui import main_window as mw
    from tthostkit.ui.widgets import Split
    set_live(win)
    win.settings.set("general.sidebar", "pinned")
    win.resize(1300, 820)
    win.show()
    pump(app)
    for key in ("live", "accounts", "recordings"):
        win.go(key)
        pump(app)
        pump(app)
        page = win.page(key)
        splits = page.findChildren(Split)
        before = [(s.orientation(), s.sizes()) for s in splits]
        cols = [page.view.columnWidth(c) for c in range(5)] if key == "recordings" else None
        size, side = win.size(), win.side.geometry()
        for _ in range(2):
            win.showMinimized()
            pump(app)
            win.resize(300, 120)        # what a window can measure while it is away
            pump(app)
            win.resize(size)
            win.show_window()
            pump(app)
            pump(app)
        assert not win.isMinimized() and win.size() == size and win.stack.currentWidget() is page
        assert win.side.geometry() == side and side.width() == mw.SIDE_OPEN and side.height() == win.root.height()
        for s, (orient, sizes) in zip(splits, before):
            assert s.orientation() == orient
            assert all(abs(a - b) <= 4 for a, b in zip(s.sizes(), sizes)), (key, s.sizes(), sizes)
        if cols is not None:
            assert [page.view.columnWidth(c) for c in range(5)] == cols
    win.hide()


def test_a_maximised_window_comes_back_maximised(win, app):
    win.show()
    win.showMaximized()
    pump(app)
    if not win.isMaximized():       # a screen that cannot maximise
        win.showNormal()
        win.hide()
        pytest.skip("this screen does not maximise windows")
    win.showMinimized()
    pump(app)
    win.show_window()
    pump(app)
    assert win.isMaximized() and not win.isMinimized()
    win.showNormal()
    pump(app)
    win.hide()


def test_keep_on_screen_pulls_a_stray_window_back(win, app):
    win.show()
    win.showNormal()
    pump(app)
    scr = win.screen().availableGeometry()
    win.move(scr.right() - 40, scr.bottom() - 40)      # almost all of it off the bottom right corner
    pump(app)
    win.keep_on_screen()
    pump(app)
    g = win.frameGeometry()
    assert scr.contains(g.topLeft()) and g.right() <= scr.right() + 1 and g.bottom() <= scr.bottom() + 1
    assert win.width() >= win.minimumWidth() and win.height() >= win.minimumHeight()
    win.hide()
