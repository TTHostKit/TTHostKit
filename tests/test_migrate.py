"""The rename from TikTok Watch to TT HostKit: what an earlier version left behind is carried over,
and nothing of the user's is deleted."""
import json
import sys

import pytest

from tthostkit import APP_ID, migrate, paths, updater

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="the rename only ever happened on Windows")


def test_settings_folder_moves_once(tmp_path):
    old = tmp_path / "TikTokWatch"
    old.mkdir()
    (old / "settings.json").write_text('{"general.theme": "light"}', encoding="utf-8")
    (old / "web").mkdir()
    (old / "web" / "Cookies").write_text("signed in", encoding="utf-8")
    assert migrate.move_settings(tmp_path) == "moved"
    new = tmp_path / APP_ID
    assert not old.exists() and json.loads((new / "settings.json").read_text(encoding="utf-8")) == {"general.theme": "light"}
    assert (new / "web" / "Cookies").read_text(encoding="utf-8") == "signed in"      # the TikTok sign-in comes along
    assert migrate.move_settings(tmp_path) == "nothing to move"                       # a second start does nothing


def test_settings_are_never_overwritten(tmp_path):
    for name, text in (("TikTokWatch", "old"), (APP_ID, "new")):
        (tmp_path / name).mkdir()
        (tmp_path / name / "settings.json").write_text(text, encoding="utf-8")
    assert migrate.move_settings(tmp_path).startswith("kept both")
    assert (tmp_path / "TikTokWatch" / "settings.json").read_text(encoding="utf-8") == "old"
    assert (tmp_path / APP_ID / "settings.json").read_text(encoding="utf-8") == "new"


def test_data_stays_where_it_is(tmp_path):
    old, new, sf = tmp_path / "TikTokWatch" / "Data", tmp_path / "TTHostKit" / "Data", tmp_path / "s" / "settings.json"
    assert migrate.keep_data_where_it_is(sf, old, new) == "nothing to do" and not sf.exists()   # a fresh install
    old.mkdir(parents=True)
    (old / "watch.db").write_text("data", encoding="utf-8")
    assert migrate.keep_data_where_it_is(sf, old, new) == "kept at the old place"
    assert json.loads(sf.read_text(encoding="utf-8"))["storage.data_root"] == str(old)
    assert (old / "watch.db").read_text(encoding="utf-8") == "data" and not new.exists()          # nothing moved or copied
    assert migrate.keep_data_where_it_is(sf, old, new) == "a data folder is already chosen"


def test_a_chosen_data_folder_is_left_alone(tmp_path):
    old, sf = tmp_path / "TikTokWatch" / "Data", tmp_path / "settings.json"
    old.mkdir(parents=True)
    sf.write_text(json.dumps({"storage.data_root": "D:/Somewhere", "general.theme": "dark"}), encoding="utf-8")
    assert migrate.keep_data_where_it_is(sf, old, tmp_path / "TTHostKit" / "Data") == "a data folder is already chosen"
    assert json.loads(sf.read_text(encoding="utf-8")) == {"storage.data_root": "D:/Somewhere", "general.theme": "dark"}


def test_start_with_windows_moves_to_the_new_name():
    reg = {"TikTokWatch": "old command", "Other": "x"}
    assert migrate.move_autostart(reg.get, reg.__setitem__, lambda n: reg.pop(n, None), "new command") == "moved"
    assert reg == {"Other": "x", APP_ID: "new command"}
    assert migrate.move_autostart(reg.get, reg.__setitem__, lambda n: reg.pop(n, None), "new command") == "nothing to move"
    off = {}                                                                         # it was switched off: it stays off
    assert migrate.move_autostart(off.get, off.__setitem__, lambda n: off.pop(n, None), "c") == "nothing to move" and off == {}


def test_only_this_apps_shortcut_is_replaced():
    root = r"C:\Apps\Kit"
    assert migrate.is_ours(r'-X utf8 "C:\Apps\Kit\launch.pyw"', r"C:\Apps\Kit\.venv\Scripts\pythonw.exe", root)
    assert migrate.is_ours("", r"c:\apps\kit\LAUNCH.PYW", root)
    assert not migrate.is_ours(r'-X utf8 "C:\Other\launch.pyw"', r"C:\Other\pythonw.exe", root)
    assert not migrate.is_ours("", "", root)


def test_a_test_or_demo_run_touches_nothing(tmp_path):
    (tmp_path / "TikTokWatch").mkdir()
    assert migrate.run(tmp_path, tmp_path / "o", tmp_path / "n", tmp_path, "cmd", env_override=True) == []
    assert (tmp_path / "TikTokWatch").exists() and not (tmp_path / APP_ID).exists()


def test_new_names_with_the_old_ones_still_read(monkeypatch):
    assert APP_ID == "TTHostKit" and paths.DEFAULT_DATA_ROOT.parts[-2:] == ("TTHostKit", "Data")
    assert paths.OLD_DATA_ROOT.parts[-2:] == ("TikTokWatch", "Data") and updater.REPO == "tthostkit/tthostkit"
    monkeypatch.delenv("TTHOSTKIT_DEMO", raising=False)
    monkeypatch.setenv("TIKTOKWATCH_DEMO", "1")
    assert paths.env("DEMO") == "1"                                                  # the old variable still works
    monkeypatch.setenv("TTHOSTKIT_DEMO", "2")
    assert paths.env("DEMO") == "2"                                                  # the new one wins
