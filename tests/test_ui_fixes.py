"""Desktop fixes that can be checked without a screen: Settings saves only what was edited, Reset keeps
folders and keys, listeners are removed with their page, and the small file helpers."""
from __future__ import annotations

import os
import sys
import threading
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox, QWidget  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture(scope="module")
def win(app, tmp_path_factory):
    """One window for the whole file: restyling gets slow when several of them are alive."""
    tmp_path = tmp_path_factory.mktemp("uifix")
    mp = pytest.MonkeyPatch()
    mp.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    from tthostkit.db import Database
    from tthostkit.engine import Engine
    from tthostkit.settings import Settings
    from tthostkit.ui import theme
    from tthostkit.ui.main_window import MainWindow

    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "general.start_with_windows": False})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    for h in ("nova", "orion"):
        db.add_account(h)
    theme.apply(app, "dark")
    w = MainWindow(app, s, db, Engine(s, db, dp))
    yield w
    for p in list(w.pages.values()):
        if hasattr(p, "shutdown"):
            p.shutdown()
    w.hide()
    w.deleteLater()
    app.processEvents()
    mp.undo()


def settings_page(win, app):
    win.go("settings")
    sp = win.page("settings")
    for i in range(sp.nav.count()):
        sp.nav.setCurrentRow(i)
    app.processEvents()
    return sp


def toggle_of(sp, key):
    from tthostkit.ui.widgets import Toggle
    return sp.rows[key].findChild(Toggle)


# -- 1: only what was edited is saved -------------------------------------------------------------
def test_edited_values_leaves_untouched_editors_out():
    from tthostkit.ui.pages.settings_page import edited_values
    shown = {"a": 1, "b": "", "c": True}
    base = dict(shown)
    assert edited_values({k: (lambda k=k: shown[k]) for k in shown}, base) == {}
    shown["c"] = False
    assert edited_values({k: (lambda k=k: shown[k]) for k in shown}, base) == {"c": False}


def test_an_edit_does_not_undo_changes_made_elsewhere(win, app):
    s = win.settings
    sp = settings_page(win, app)
    s.set("companion.token", "")
    app.processEvents()
    s.set("companion.token", "made-by-the-engine")   # what switching the phone app on does
    s.set("notify.dnd", True)                         # the bell in the sidebar
    s.set("storage.auto_clean", True)                 # the data manager
    t = toggle_of(sp, "companion.control")
    want = not t.isChecked()
    t.setChecked(want)                                # the person edits something else on the page
    assert sp._save_timer.isActive()
    sp._save_timer.stop()
    sp._save()
    assert s.get("companion.control") is want
    assert s.get("companion.token") == "made-by-the-engine"
    assert s.get("notify.dnd") is True
    assert s.get("storage.auto_clean") is True
    # and the editors now show what is stored
    assert sp.getters["notify.dnd"]() is True
    assert sp.getters["companion.token"]() == "made-by-the-engine"


def test_new_key_survives_the_next_edit(win, app):
    s = win.settings
    sp = settings_page(win, app)
    sp._phone_regen()
    key = s.get("companion.token")
    assert key
    t = toggle_of(sp, "companion.control")
    t.setChecked(not t.isChecked())
    sp._save_timer.stop()
    sp._save()
    assert s.get("companion.token") == key


def test_change_from_another_thread_reaches_page_and_window(win, app):
    s = win.settings
    sp = settings_page(win, app)
    want = not s.get("notify.dnd")
    th = threading.Thread(target=lambda: s.set("notify.dnd", want))
    th.start()
    th.join()
    for _ in range(20):
        app.processEvents()
    assert sp.getters["notify.dnd"]() is want
    assert win.dnd_btn.isChecked() is want


# -- 3: reset ------------------------------------------------------------------------------------
def test_reset_keeps_folders_and_keys():
    from tthostkit.settings_schema import SCHEMA
    from tthostkit.ui.pages.settings_page import reset_keys
    keys = [k for sec in SCHEMA for k in reset_keys(sec)]
    for kept in ("companion.token", "notify.ntfy_token", "notify.ntfy_topic", "storage.data_root",
                 "storage.downloads", "storage.recordings", "storage.chatlogs"):
        assert kept not in keys
    for gone in ("companion.port", "storage.log_keep_days", "storage.auto_clean", "notify.ntfy_server"):
        assert gone in keys


def test_reset_asks_first(win, app, monkeypatch):
    from tthostkit.settings_schema import SCHEMA
    s = win.settings
    sp = settings_page(win, app)
    idx = next(i for i, sec in enumerate(SCHEMA) if any(f.key == "companion.port" for f in sec.fields))
    sp.nav.setCurrentRow(idx + 1)   # row 0 is "Essentials"
    s.set_many({"companion.port": 9001, "companion.token": "paired"})
    asked = []
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: (asked.append(a[2]), QMessageBox.No)[1])
    sp._reset_section()
    assert asked and "kept" in asked[0]
    assert s.get("companion.port") == 9001
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.Yes)
    sp._reset_section()
    assert s.get("companion.port") == 8787
    assert s.get("companion.token") == "paired"


# -- 4 and 11: listeners and the pending save ------------------------------------------------------
def test_off_change():
    from tthostkit.settings import Settings
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as d:
        s = Settings(Path(d) / "settings.json")
        seen = []
        s.on_change(seen.append)
        s.set("notify.dnd", True)
        s.off_change(seen.append)
        s.off_change(seen.append)  # twice is harmless
        s.set("notify.dnd", False)
        assert seen == [{"notify.dnd"}]


def test_rebuild_saves_pending_edit_and_drops_listener(win, app):
    s = win.settings
    sp = settings_page(win, app)
    pages = lambda: [cb for cb in s._listeners if type(getattr(cb, "__self__", None)).__name__ == "SettingsPage"]  # noqa: E731
    assert pages() == [sp._on_settings]
    s.set("companion.control", True)
    app.processEvents()
    t = toggle_of(sp, "companion.control")
    assert t.isChecked()
    t.setChecked(False)
    assert sp._save_timer.isActive() and s.get("companion.control") is True
    win.apply_theme()                       # every page is rebuilt
    assert s.get("companion.control") is False
    assert pages() == [win.page("settings")._on_settings] and win.page("settings") is not sp  # the new page's only
    for _ in range(3):                      # the old page is gone; a change must not raise
        s.set("notify.dnd", not s.get("notify.dnd"))
        app.processEvents()


def test_relations_listener_dies_with_its_panel(win, app, monkeypatch):
    win.go("accounts")
    app.processEvents()
    old = win.page("accounts").relations
    win.apply_theme()
    app.processEvents()
    assert win.page("accounts").relations is not old
    raised = []
    monkeypatch.setattr(sys, "excepthook", lambda *exc: raised.append(exc))  # where Qt reports an error in a slot
    win.engine.state_changed.emit()         # used to raise from a lambda holding the deleted panel
    app.processEvents()
    assert raised == []


# -- 5: ffmpeg -----------------------------------------------------------------------------------
def test_ffmpeg_ready():
    from tthostkit.ui.capture import ffmpeg_ready
    assert ffmpeg_ready(sys.executable)
    assert not ffmpeg_ready("")
    assert not ffmpeg_ready("ffmpeg-that-is-not-installed-anywhere")


# -- 6: the data manager counts off the screen's thread -------------------------------------------
def test_data_manager_counts_in_the_background(win, app):
    from tthostkit.ui.datamgr import DataDialog
    rec = win.engine.dp.recordings / "nova"
    rec.mkdir(parents=True, exist_ok=True)
    (rec / "nova_live.mp4").write_bytes(b"x" * 2048)
    d = DataDialog(win)
    app.processEvents()                      # the first count starts
    assert d._counting and d.total.text() == "Working…" and not d.go.isEnabled()
    end = time.time() + 20
    while d._counting and time.time() < end:
        app.processEvents()
        time.sleep(0.01)
    assert not d._counting
    assert d.total.text() == "Nothing to remove with these rules"
    assert d.rows["recordings"]["stored"].text().startswith("1")
    d._show_count(d._gen - 1, {}, {"recordings": {"files": ["x"], "bytes": 1, "rows": 0}}, "")  # a late, older answer
    assert d.plan == {}
    d.deleteLater()


# -- 7: library helpers ----------------------------------------------------------------------------
def test_tail_lines_reads_only_the_end(tmp_path):
    from tthostkit.ui.pages.library import tail_lines
    f = tmp_path / "chat.jsonl"
    f.write_text("\n".join(f'{{"n": {i}}}' for i in range(5000)) + "\n", encoding="utf-8")
    assert tail_lines(f) == [f'{{"n": {i}}}' for i in range(2000, 5000)]
    got = tail_lines(f, max_lines=3000, max_bytes=200)
    assert got[-1] == '{"n": 4999}' and 0 < len(got) < 30
    assert all(ln.startswith("{") and ln.endswith("}") for ln in got)   # no half line at the front
    small = tmp_path / "small.jsonl"
    small.write_text('{"a": 1}\n{"b": 2}\n', encoding="utf-8")
    assert tail_lines(small) == ['{"a": 1}', '{"b": 2}']


def test_listed_and_newest_first(tmp_path):
    from tthostkit.ui.pages.library import listed, newest_first
    for who in ("nova", "orion"):
        (tmp_path / who).mkdir()
        (tmp_path / who / f"{who}.mp4").write_bytes(b"x")
    assert [f.name for f in listed(tmp_path, "*", "Nova")] == ["nova.mp4"]
    assert sorted(f.name for f in listed(tmp_path, "*.mp4")) == ["nova.mp4", "orion.mp4"]
    assert listed(tmp_path, "*", "") == []
    assert listed(tmp_path / "missing", "*", "nova") == []
    gone = tmp_path / "nova" / "removed.ts"
    rows = newest_first([tmp_path / "nova" / "nova.mp4", gone])
    assert [f.name for f, _st in rows] == ["nova.mp4"]


# -- 10: windows fit the screen ---------------------------------------------------------------------
def test_fit_to_screen(app):
    from tthostkit.ui.widgets import fit_to_screen
    room = app.primaryScreen().availableGeometry()
    w = QWidget()
    fit_to_screen(w, 20000, 20000, 15000, 15000)
    assert w.width() <= room.width() and w.height() <= room.height()
    assert w.minimumWidth() <= room.width() and w.minimumHeight() <= room.height()
    w2 = QWidget()
    fit_to_screen(w2, 400, 300, 200, 150)
    assert (w2.width(), w2.height(), w2.minimumWidth(), w2.minimumHeight()) == (400, 300, 200, 150)


# -- 15: call sites --------------------------------------------------------------------------------
def test_record_action_starts_never_toggles(win, monkeypatch):
    calls = []
    monkeypatch.setattr(win, "watch", lambda h: calls.append(("watch", h)))
    monkeypatch.setattr(win.engine, "toggle_recording", lambda h: calls.append(("toggle", h)), raising=False)
    monkeypatch.setattr(win.engine, "start_recording", lambda h: calls.append(("start", h)), raising=False)
    win.on_toast_action("record:nova")
    assert calls == [("start", "nova"), ("watch", "nova")]


def test_shares_folders():
    from tthostkit.ui.pages.accounts import folder_name, shares_folders
    assert folder_name("nova.") == "nova"
    assert shares_folders("nova.", ["orion", "nova"])
    assert shares_folders("no!va", ["no?va"])
    assert not shares_folders("nova", ["orion", "nova1"])
    assert not shares_folders("...", ["___"])


def test_the_next_read_of_a_follower_list_reads_as_a_sentence():
    """It used to say "next read just now from now": the time left was worked out backwards and "ago" cut off it."""
    from tthostkit.ui.pages.relations import next_read_text
    now = 1_800_000_000.0
    said = {left: next_read_text(now + left, now) for left in (20, 60, 150, 3600, 7300, 86400, 3 * 86400)}
    for text in said.values():
        assert "from now" not in text and "just now" not in text and " ago" not in text
        assert text.startswith("Up to date as far as TikTok gives it · next read in ") and text.endswith(". Press Sync to read it now.")
    assert "in under a minute, at " in said[20] and "in 1 minute, at " in said[60] and "in 2 minutes, at " in said[150]
    assert "in 1 hour, at " in said[3600] and "in 2 hours, at " in said[7300]
    assert "in 1 day, at " in said[86400] and "in 3 days, at " in said[3 * 86400]
    assert "is due now and will start shortly" in next_read_text(now - 5, now)
    assert "will be read shortly" in next_read_text(0, now)


def test_the_dashboard_shares_its_cards_out_so_no_column_ends_far_above_another():
    pytest.importorskip("PySide6.QtWidgets")
    from tthostkit.ui.pages.dashboard import ColumnsLayout

    heights, gap = [140, 440, 360, 360, 265, 95, 560], 14

    def ends(cols_of, cols):
        tops = [0] * cols
        for h, c in zip(heights, cols_of):
            tops[c] += h + gap
        return tops

    greedy, tops = [], [0, 0, 0]
    for h in heights:                                   # what the layout did before: always the shortest column
        c = tops.index(min(tops))
        greedy.append(c)
        tops[c] += h + gap
    got = ColumnsLayout.share_out(heights, 3, gap)
    assert got[0] == 0                                  # the first card stays top left
    was, now = ends(greedy, 3), ends(got, 3)
    assert max(now) < max(was) and max(now) - min(now) < max(was) - min(was)
    assert max(now) - min(now) <= 120                   # the columns end close to each other
    assert ColumnsLayout.share_out(heights, 1, gap) == [0] * 7
    assert ColumnsLayout.share_out([], 3, gap) == [] and ColumnsLayout.share_out([50], 3, gap) == [0]
    many = ColumnsLayout.share_out([100] * 30, 3, gap)  # far more cards than a home screen: still an answer, at once
    assert len(many) == 30 and set(many) == {0, 1, 2}


def test_the_chosen_menu_item_is_measured_with_the_weight_it_is_painted_in():
    """":checked" made the name heavier only when painted; its room was measured with the lighter font, so in a
    right-to-left language the first letter did not fit."""
    import re
    from pathlib import Path

    from tthostkit.ui import theme
    from tthostkit.ui.main_window import NavButton
    app = QApplication.instance() or QApplication([])
    old = app.styleSheet()
    sheet = theme.qss(theme.current())
    checked = re.search(r"#NavButton:checked \{([^}]*)\}", sheet).group(1)
    assert "font-weight" not in checked and re.search(r'#NavButton\[chosen="true"\] \{[^}]*font-weight: 600', sheet)
    app.setStyleSheet(sheet)
    try:
        a, b = NavButton("accounts", "Accounts", "users"), NavButton("recordings", "Recordings", "video")
        for x in (a, b):
            x.ensurePolished()
        light = a.font().weight()
        a.setChecked(True)
        a.ensurePolished()
        assert a.property("chosen") is True and a.font().weight() > light       # the button's own font: what it measures with
        assert b.font().weight() == light and not b.property("chosen")
        a.setChecked(False)
        a.ensurePolished()
        assert a.property("chosen") is False and a.font().weight() == light
        a.deleteLater()
        b.deleteLater()
    finally:
        app.setStyleSheet(old)
    assert "repolish(self)" in Path(theme.__file__).with_name("main_window.py").read_text(encoding="utf-8")


# -- layout fixes found in Gujarati and Nepali ----------------------------------------------------------
def test_a_chat_name_carries_the_colour_of_its_line_in_both_themes(app):
    """A name in the live chat is a link, and a link in Qt's rich text does not take the colour around it:
    "inherit" was drawn near-black, unreadable on the dark theme. The colour is written on the link."""
    import types
    from tthostkit.ui import theme
    from tthostkit.ui.viewer import LiveViewer
    v = types.SimpleNamespace(_chat_people={})
    who = {"id": "7", "handle": "mika.demo", "nickname": "Mika"}
    old = theme._current
    try:
        for t in (theme.DARK, theme.LIGHT):
            theme._current = t
            assert f"color:{t.accent2}" in LiveViewer._who(v, who, t.accent2)
            plain = LiveViewer._who(v, who)
            assert f"color:{t.text}" in plain and "inherit" not in plain
    finally:
        theme._current = old
    assert v._chat_people["7"] is who


def test_a_note_beside_a_count_is_whole_or_left_to_the_tooltip(app):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QLabel
    from tthostkit.ui.widgets import ElideLabel, StatCard
    lab = ElideLabel("All good, nothing to do", "small", Qt.ElideRight)
    lab.whole_or_none = True
    lab.resize(40, 20)
    lab._apply()
    assert QLabel.text(lab) == "" and lab.toolTip() == "All good, nothing to do" and lab.text() == "All good, nothing to do"
    lab.resize(600, 20)
    lab._apply()
    assert QLabel.text(lab) == "All good, nothing to do"
    assert StatCard("alert", "Needs attention", "warning", inline=True).trend.whole_or_none
    assert not StatCard("alert", "Needs attention", "warning").trend.whole_or_none


def test_the_report_tiles_keep_a_value_on_one_line():
    from tthostkit import report
    assert "white-space: nowrap" in report.CSS.split(".n {")[1].split("}")[0]
