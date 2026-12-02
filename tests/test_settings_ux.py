"""Settings made easier to face: Essentials and Advanced, the areas that can be hidden, search with a count and
a "nothing matches" state, and the first-run setup. Checked without a screen."""
from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from tthostkit.settings_schema import (AREA_KEYS, ESSENTIAL, FIELDS, SCHEMA, SECTION_SUMMARY,  # noqa: E402
                                       always_shown, defaults)


# -- the schema side: no screen needed ------------------------------------------------------------
def test_essentials_are_real_settings_and_few():
    assert ESSENTIAL <= set(FIELDS)
    assert 20 <= len(ESSENTIAL) <= 25
    for must in ("general.theme", "general.start_with_windows", "general.close_to_tray", "live.auto_record",
                 "live.quality", "posts.auto_download", "storage.recordings", "notify.quiet_enabled",
                 "notify.ev.live_start.toast", "notify.ev.new_post.toast", "companion.enabled",
                 "storage.auto_clean", "updates.app_check"):
        assert must in ESSENTIAL


def test_areas_are_six_switches_that_default_to_shown():
    assert AREA_KEYS == ("areas.browse", "areas.analytics", "areas.search", "areas.activity",
                         "areas.recordings", "areas.copilot")
    for k in AREA_KEYS:
        f = FIELDS[k]
        assert f.type == "bool" and f.default is True and not f.per_account
        assert f.group == "Show these areas"
        assert f.help and len(f.help) <= 140
        assert always_shown(k) and k not in ESSENTIAL
        assert defaults()[k] is True
    # Settings and About can never be hidden: there is no switch for them
    assert not [k for k in FIELDS if k.startswith("areas.") and k not in AREA_KEYS]


def test_every_summary_belongs_to_a_section_and_is_one_line():
    ids = {s.id for s in SCHEMA}
    for sid, text in SECTION_SUMMARY.items():
        assert sid in ids
        assert text and "\n" not in text and len(text) <= 140
    for sid in ("general", "monitor", "live", "notify", "phone", "storage", "updates"):
        assert sid in SECTION_SUMMARY


def test_layout_constants_change_nothing_about_a_setting():
    """Essential or advanced is only where a setting is shown: its default, type and help are untouched."""
    assert FIELDS["general.theme"].default == "dark" and FIELDS["general.theme"].label == "Theme"
    assert FIELDS["live.auto_record"].default is False and FIELDS["live.auto_record"].per_account
    assert FIELDS["companion.enabled"].default is False


def test_search_helpers():
    from tthostkit.ui.pages.settings_page import advanced_text, match_text, matching_keys
    assert matching_keys("") == set() and matching_keys("   ") == set()
    assert "notify.quiet_enabled" in matching_keys("Quiet")
    assert "monitor.follower_milestone" in matching_keys("milestone")
    assert "storage.auto_clean" in matching_keys("automatic clean-up")   # the name of its group
    assert matching_keys("zzzqqq-not-a-setting") == set()
    assert match_text(0) == "No settings match" and match_text(1) == "1 setting matches" and match_text(7) == "7 settings match"
    assert advanced_text(1) == "Advanced: 1 more setting" and advanced_text(12) == "Advanced: 12 more settings"


def test_setup_done_flag_is_kept_and_reset_leaves_it(tmp_path):
    from tthostkit.settings import Settings
    s = Settings(tmp_path / "settings.json")
    assert s.setup_done() is False
    s.mark_setup_done()
    assert s.setup_done() is True
    s.reset()                                    # "reset everything" is about settings, not about having seen setup
    assert s.setup_done() is True
    assert Settings(tmp_path / "settings.json").setup_done() is True
    assert "setup.done" not in FIELDS            # not a setting: no row, no doc entry


def test_should_show_only_on_a_first_start_with_no_accounts(tmp_path, monkeypatch):
    from tthostkit.db import Database
    from tthostkit.settings import Settings
    from tthostkit.ui import firstrun
    monkeypatch.delenv("TTHOSTKIT_DEMO", raising=False)
    monkeypatch.delenv("TIKTOKWATCH_DEMO", raising=False)
    s = Settings(tmp_path / "settings.json")
    db = Database(tmp_path / "t.db")
    assert firstrun.should_show(s, db) is True
    monkeypatch.setenv("TTHOSTKIT_DEMO", "1")     # never in a demo or screenshot run
    assert firstrun.should_show(s, db) is False
    monkeypatch.delenv("TTHOSTKIT_DEMO")
    db.add_account("nova.demo")                   # someone who already watches accounts is not new
    assert firstrun.should_show(s, db) is False
    db.remove_account(db.account(handle="nova.demo")["id"])
    assert firstrun.should_show(s, db) is True
    s.mark_setup_done()                           # shown once
    assert firstrun.should_show(s, db) is False


def test_free_space_reads_the_drive_of_a_folder_that_does_not_exist_yet(tmp_path):
    from tthostkit.ui.firstrun import free_space_text
    assert "GB free of" in free_space_text(tmp_path / "not" / "made" / "yet")


# -- the page and the dialog ------------------------------------------------------------------------
@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture(scope="module")
def win(app, tmp_path_factory):
    tmp_path = tmp_path_factory.mktemp("settingsux")
    mp = pytest.MonkeyPatch()
    mp.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    from tthostkit.db import Database
    from tthostkit.engine import Engine
    from tthostkit.settings import Settings
    from tthostkit.ui import theme, widgets
    from tthostkit.ui.main_window import MainWindow
    from tthostkit.ui.pages import settings_page

    mp.setattr(widgets, "_UI_STATE", {})                 # what the window remembers starts empty
    mp.setattr(settings_page, "_last_row", 0)
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "general.start_with_windows": False})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    for h in ("nova.demo", "maya.demo"):
        db.add_account(h)
    db.x("UPDATE accounts SET overrides=? WHERE handle=?", ('{"live.auto_record": true}', "nova.demo"))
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


def page(win, app, visit_all: bool = True):
    win.go("settings")
    sp = win.page("settings")
    sp.search.setText("")
    if visit_all:
        for i in range(sp.nav.count()):
            sp.nav.setCurrentRow(i)
    sp.nav.setCurrentRow(0)
    app.processEvents()
    return sp


def toggles_of(sp, key):
    from tthostkit.ui.widgets import Toggle
    return [w.findChild(Toggle) for k, w, _row in sp._refs if k == key]


def test_essentials_is_the_first_entry_and_holds_every_essential(win, app):
    sp = page(win, app, visit_all=False)
    assert sp.nav.count() == len(SCHEMA) + 1
    assert sp.nav.item(0).text().strip() == "Essentials"
    assert sp.row_of("essentials") == 0 and sp.row_of(SCHEMA[0].id) == 1
    on_page = {k for k, _w, row in sp._refs if row == 0}
    assert ESSENTIAL <= on_page
    assert set(AREA_KEYS) <= on_page               # the areas are always in view too
    assert on_page == ESSENTIAL | set(AREA_KEYS)   # and nothing else is
    assert not sp.reset_btn.isEnabled()            # there is no "section" to reset here
    sp.open_section("storage")
    assert sp.reset_btn.isEnabled()
    assert sp.stack.currentIndex() == sp.row_of("storage")


def test_each_section_shows_essentials_first_and_the_rest_under_advanced(win, app):
    sp = page(win, app)
    for n, s in enumerate(SCHEMA, start=1):
        rest = [f for f in s.fields if not always_shown(f.key)]
        adv = sp._advanced.get(n)
        assert (adv is not None) == bool(rest), s.id
        if adv is None:
            continue
        assert adv.box.isHidden(), s.id            # closed until asked for
        assert str(len(rest)) in adv.btn.text()
        inside = {k for k, w, row in sp._refs if row == n and adv.box.isAncestorOf(w)}
        if s.id != "notify":                         # the events table holds its switches without one row each
            assert inside == {f.key for f in rest}, s.id
        outside = {k for k, w, row in sp._refs if row == n and not adv.box.isAncestorOf(w)}
        assert outside == {f.key for f in s.fields if always_shown(f.key)}, s.id
    assert set(sp.getters) >= set(FIELDS)          # every setting still has an editor


def test_advanced_is_remembered_per_section_and_show_all_opens_everything(win, app):
    from tthostkit.ui import widgets
    sp = page(win, app)
    mon, live = sp.row_of("monitor"), sp.row_of("live")
    sp._advanced[mon].btn.click()
    assert not sp._advanced[mon].box.isHidden() and sp._advanced[live].box.isHidden()
    assert widgets.ui_state()["settings_advanced"] == {"monitor": True}
    assert sp.advanced_open("monitor") and not sp.advanced_open("live")
    win.apply_theme()                              # the pages are rebuilt: the choice is still there
    sp = page(win, app)
    assert not sp._advanced[mon].box.isHidden() and sp._advanced[live].box.isHidden()
    sp.all_toggle.setChecked(True)
    assert all(not a.box.isHidden() for a in sp._advanced.values())
    assert not sp._advanced[live].btn.isEnabled()  # nothing to open or close while everything is open
    sp.all_toggle.setChecked(False)
    assert sp._advanced[live].box.isHidden() and not sp._advanced[mon].box.isHidden()
    sp._advanced[mon].btn.click()
    assert sp._advanced[mon].box.isHidden()


def test_a_setting_shown_twice_stays_in_step(win, app):
    s = win.settings
    sp = page(win, app)
    key = "general.close_to_tray"
    a, b = toggles_of(sp, key)                     # on Essentials and in General
    assert a.isChecked() is b.isChecked() is bool(s.get(key))
    want = not a.isChecked()
    b.setChecked(want)                             # edit one
    sp._save_timer.stop()
    sp._save()
    assert s.get(key) is want
    assert a.isChecked() is want and b.isChecked() is want
    a.setChecked(not want)                         # and the other
    sp._save_timer.stop()
    sp._save()
    assert s.get(key) is (not want)
    assert b.isChecked() is (not want)
    s.set(key, want)                               # a change from outside reaches both
    app.processEvents()
    assert a.isChecked() is want and b.isChecked() is want
    s.set(key, False)


def test_search_looks_everywhere_counts_and_opens_what_matches(win, app):
    sp = page(win, app)
    mon = sp.row_of("monitor")
    sp.search.setText("milestone")
    app.processEvents()
    from tthostkit.ui.pages.settings_page import match_text, matching_keys
    found = matching_keys("milestone")
    assert sp.count.text() == match_text(len(found)) and not sp.count.isHidden()
    assert sp.nav.item(0).isHidden()               # Essentials would only repeat the same rows
    assert not sp.nav.item(mon).isHidden()
    assert sp.nav.item(sp.row_of("network")).isHidden()
    assert not sp._advanced[mon].box.isHidden()    # it was closed: the search opened it
    assert not sp.rows["monitor.follower_milestone"].isHidden()
    assert sp.rows["monitor.jitter_pct"].isHidden()
    assert sp.stack.currentIndex() in {i for i in range(sp.nav.count()) if not sp.nav.item(i).isHidden()}
    sp.search.setText("")
    app.processEvents()
    assert sp.count.isHidden()
    assert not sp.nav.item(0).isHidden() and not sp.nav.item(sp.row_of("network")).isHidden()
    assert sp._advanced[mon].box.isHidden()        # back to how the person left it
    assert not sp.rows["monitor.jitter_pct"].isHidden()


def test_search_with_no_match_says_so_and_clears(win, app):
    from tthostkit.ui.widgets import EmptyState
    sp = page(win, app)
    sp.open_section("live")
    sp.search.setText("zzzqqq-not-a-setting")
    app.processEvents()
    assert sp.stack.currentWidget() is sp._nomatch
    assert sp._nomatch.findChild(EmptyState) is not None
    assert sp.count.text() == "No settings match" and not sp.count.isHidden()
    assert not sp.reset_btn.isEnabled()
    sp.search.clear()
    app.processEvents()
    assert sp.stack.currentIndex() == sp.row_of("live")   # back where the person was
    assert sp.reset_btn.isEnabled()


def test_a_row_says_when_accounts_have_their_own_value(win, app):
    from tthostkit.ui.widgets import Pill
    sp = page(win, app)
    pills = [p.text() for p in sp.rows["live.auto_record"].findChildren(Pill)]
    assert "per account" in pills and "1 account has its own" in pills
    assert [p.text() for p in sp.rows["live.save_chat"].findChildren(Pill)] == ["per account"]
    assert not sp.rows["live.quality"].findChildren(Pill)


def test_every_editor_has_a_name_for_screen_readers(win, app):
    sp = page(win, app)
    from PySide6.QtWidgets import QAbstractSpinBox, QComboBox, QLineEdit
    from tthostkit.ui.widgets import Toggle
    for key, row in sp.rows.items():
        for kind in (Toggle, QComboBox, QAbstractSpinBox, QLineEdit):
            for ed in row.findChildren(kind):
                if ed.objectName() == "qt_spinbox_lineedit":
                    continue
                assert ed.accessibleName(), key


def test_setup_has_four_steps_writes_existing_settings_and_is_shown_once(win, app):
    from tthostkit.ui import firstrun
    from tthostkit.ui.widgets import Toggle
    s, db = win.settings, win.db
    s.mark_setup_done(False)
    before = set(s.as_dict())
    d = firstrun.SetupDialog(win)
    assert d.stack.count() == len(firstrun.STEPS) == 4
    assert (d.width(), d.height()) == (firstrun.WIDTH, firstrun.HEIGHT)
    assert d.step_text.text() == "Step 1 of 4" and not d.back_btn.isEnabled() and d.next_btn.text() == "Next"
    # step 1: the same parsing as the Accounts page
    n = len(db.accounts())
    d.handle_edit.setText("   ,  ")
    assert d._add() is False and d.add_note.text().startswith("That does not look like")
    assert d.stack.currentIndex() == 0 and len(db.accounts()) == n
    d.handle_edit.setText("https://www.tiktok.com/@Kiran.Demo?lang=en")
    d._next()                                      # Next adds what was typed, then moves on
    assert db.account(handle="kiran.demo") is not None
    assert "@kiran.demo" in d.watching.text()
    assert d.stack.currentIndex() == 1 and d.back_btn.isEnabled()
    # step 2: switches save at once
    rec = d.stack.widget(1).findChildren(Toggle)[0]
    want = not bool(s.get("live.auto_record"))
    rec.setChecked(want)
    assert s.get("live.auto_record") is want
    s.set("live.auto_record", False)
    d._next()
    # step 3: quiet hours switch the two times on and off
    assert all(not r.isEnabled() for r in d._quiet_rows)
    quiet = [t for t in d.stack.widget(2).findChildren(Toggle) if t.accessibleName() == "Quiet hours"][0]
    quiet.setChecked(True)
    assert s.get("notify.quiet_enabled") is True and all(r.isEnabled() for r in d._quiet_rows)
    quiet.setChecked(False)
    d._next()
    assert d.stack.currentIndex() == 3 and d.next_btn.text() == "Finish" and d.skip_btn.isHidden()
    d.back_btn.click()
    assert d.stack.currentIndex() == 2 and d.step_text.text() == "Step 3 of 4"
    d._go(3)
    listeners = len(s._listeners)
    assert s.setup_done() is False
    d._next()                                      # Finish
    assert s.setup_done() is True
    assert len(s._listeners) == listeners - 1      # the pairing code stopped listening
    assert set(s.as_dict()) - before <= {"setup.done"}   # no new settings beyond the flag
    app.processEvents()


def test_skipping_setup_also_counts_as_shown(win, app):
    from tthostkit.ui import firstrun
    s = win.settings
    s.mark_setup_done(False)
    d = firstrun.SetupDialog(win)
    d.skip_btn.click()
    assert s.setup_done() is True
    app.processEvents()


def test_settings_page_has_a_way_back_into_setup(win, app, monkeypatch):
    from PySide6.QtWidgets import QPushButton
    from tthostkit.ui import firstrun
    sp = page(win, app, visit_all=False)
    opened = []
    monkeypatch.setattr(firstrun, "open", lambda w: opened.append(w))
    again = [b for b in sp.stack.widget(0).findChildren(QPushButton) if b.text() == "Run setup again"]
    assert len(again) == 1
    again[0].click()
    assert opened == [win]
