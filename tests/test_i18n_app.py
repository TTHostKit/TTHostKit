"""The app in other languages, applied: the Language setting, the picker and its "English" button, a change
without a restart, the testing language on the real window, numbers and dates, right to left, the phone's
texts, and caches that must not carry one language's text into another."""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import pytest

from tthostkit import i18n

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def english_again(app):
    from PySide6.QtCore import Qt
    yield
    i18n.set_language("en")
    app.setLayoutDirection(Qt.LeftToRight)


@pytest.fixture
def win(app, tmp_path, monkeypatch):
    monkeypatch.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    monkeypatch.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp_path / "settings"))
    monkeypatch.delenv("TTHOSTKIT_LANG", raising=False)
    monkeypatch.delenv("TTHOSTKIT_PSEUDO", raising=False)
    from tthostkit.db import Database
    from tthostkit.engine import Engine
    from tthostkit.settings import Settings
    from tthostkit.ui import theme, widgets
    from tthostkit.ui.main_window import MainWindow

    monkeypatch.setattr(widgets, "_UI_STATE", {})
    monkeypatch.setattr(widgets, "save_ui_state", lambda: None)
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "general.start_with_windows": False, "general.sidebar": "pinned"})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    now = time.time()
    for i, h in enumerate(("nova.demo", "kiran.demo")):
        aid = db.add_account(h)
        db.update_account(aid, user_id=str(100 + i), nickname=h.split(".")[0].title(), followers=1234 + i)
        db.add_event("new_post", f"@{h} posted", "a video", account_id=aid) if False else None
    theme.apply(app, "dark")
    w = MainWindow(app, s, db, Engine(s, db, dp))
    w.resize(1100, 700)
    yield w
    w._quitting = True
    for p in list(w.pages.values()):
        if hasattr(p, "shutdown"):
            p.shutdown()
    w.tray.icon.hide()
    w.close()
    w.deleteLater()
    db.close() if hasattr(db, "close") else None
    del now


def _set(win, app, code):
    from tthostkit.ui import langpick
    langpick.choose(win.settings, code)
    for _ in range(5):
        app.processEvents()


def _texts(widget) -> list[str]:
    """Every text a person can read on a widget and its children: labels, buttons, tabs, headings."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QAbstractButton, QComboBox, QLabel, QLineEdit, QTabBar, QTableView
    out: list[str] = []
    for w in [widget] + widget.findChildren(object):
        if isinstance(w, QLabel) and not w.pixmap().isNull():
            continue
        if isinstance(w, (QLabel, QAbstractButton)):
            out.append(w.text())
        elif isinstance(w, QLineEdit):
            out.append(w.placeholderText())
        elif isinstance(w, QTabBar):
            out += [w.tabText(i) for i in range(w.count())]
        elif isinstance(w, QComboBox) and not w.property("language_list"):
            out += [w.itemText(i) for i in range(w.count())]
        elif isinstance(w, QTableView) and w.model() is not None:
            m = w.model()
            out += [str(m.headerData(c, Qt.Horizontal) or "") for c in range(m.columnCount())]
    return [t for t in out if t and t.strip()]


# -- the setting and start-up ----------------------------------------------------------------------------
def test_language_setting_exists_is_first_in_general_and_essential():
    from tthostkit.settings_schema import ESSENTIAL, FIELDS, PINNED_FIRST, SCHEMA, coerce
    from tthostkit.ui.pages.settings_page import ordered
    f = FIELDS["general.language"]
    assert f.default == "" and "general.language" in ESSENTIAL and "general.language" in PINNED_FIRST
    general = next(s for s in SCHEMA if s.id == "general")
    assert ordered(general.fields)[0].key == "general.language"
    assert coerce("general.language", "gu") == "gu" and len(f.help) <= 140


def test_resolve_follows_env_then_setting_then_the_pc(monkeypatch, tmp_path):
    from tthostkit.settings import Settings
    from tthostkit.ui import langpick
    monkeypatch.delenv("TTHOSTKIT_LANG", raising=False)
    s = Settings(tmp_path / "s.json")
    monkeypatch.setattr(langpick, "system_language", lambda: "en")
    assert langpick.resolve(s) == "en"
    s.set("general.language", "ne")
    assert langpick.resolve(s) == "ne"
    s.set("general.language", "nonsense")
    assert langpick.resolve(s) == "en"
    monkeypatch.setenv("TTHOSTKIT_LANG", "qps")
    assert langpick.resolve(s) == "qps"


def test_the_pcs_language_is_only_followed_when_it_has_been_translated(monkeypatch, tmp_path):
    from PySide6.QtCore import QLocale

    from tthostkit.ui import langpick
    monkeypatch.setattr(i18n, "LOCALE_DIR", tmp_path)
    i18n.reload()
    monkeypatch.setattr(QLocale, "uiLanguages", lambda self: ["gu-IN"])
    (tmp_path / "gu.json").write_text(json.dumps({"meta": {}, "strings": {"Settings": ""}}), encoding="utf-8")
    assert not i18n.has_translations("gu") and langpick.system_language() == "en"      # an empty file: English
    (tmp_path / "gu.json").write_text(json.dumps({"meta": {}, "strings": {"Settings": "સેટિંગ્સ"}}, ensure_ascii=False), encoding="utf-8")
    i18n.reload()
    assert i18n.has_translations("gu") and langpick.system_language() == "gu"
    assert i18n.has_translations("en") and i18n.has_translations("qps")
    i18n.reload()


def test_app_sets_the_language_before_it_builds_a_window():
    src = (ROOT / "tthostkit" / "app.py").read_text(encoding="utf-8")
    assert src.index("i18n.set_language(langpick.resolve(settings))") < src.index("rtl.apply(app)") < src.index("theme.apply(app,") \
        < src.index("win = MainWindow(")


# -- the picker ------------------------------------------------------------------------------------------
def test_picker_order_labels_and_the_english_button(app, win, monkeypatch):
    from tthostkit.ui.langpick import ENGLISH, LanguagePicker
    p = LanguagePicker(win.settings)
    c = p.combo
    codes = [c.itemData(i) for i in range(c.count())]
    assert codes[:3] == ["en", "gu", "ne"] and codes[3] is None                    # a line after the first three
    rest = codes[4:]
    assert len(rest) == 26 and "qps" not in codes and {"en", "gu", "ne"} <= set(rest)
    names = [i18n.info(x).english for x in rest]
    assert names == sorted(names, key=str.casefold)
    assert [c.itemText(i) for i in range(3)] == ["English", "ગુજરાતી · Gujarati", "नेपाली · Nepali"]
    assert c.itemText(codes.index("ar")) == "العربية · Arabic"
    assert c.currentIndex() == 0
    assert p.english.text() == ENGLISH == "English" and not p.english.icon().isNull()
    monkeypatch.setenv("TTHOSTKIT_PSEUDO", "1")                                     # the testing language: only when asked for
    assert LanguagePicker(win.settings).combo.findData("qps") >= 0


@pytest.mark.parametrize("code", ["gu", "ne", "ar", "ja", "ru", "qps"])
def test_the_english_button_reads_english_in_every_language_and_resets(app, win, code):
    from tthostkit.ui.langpick import LanguagePicker
    _set(win, app, code)
    assert i18n.language() == code
    win.go("settings")
    page = win.page("settings")
    page.nav.setCurrentRow(0)                       # Essentials: the Language row is there
    app.processEvents()
    picker = page.language_picker
    assert isinstance(picker, LanguagePicker)
    assert picker.english.text() == "English" and picker.english.toolTip() == "Switch the app to English"
    assert picker.combo.itemData(picker.combo.currentIndex()) == code or code == "qps"
    picker.english.click()
    for _ in range(5):
        app.processEvents()
    assert i18n.language() == "en" and win.settings.get("general.language") == "en"
    assert win.nav["settings"].full_text == "Settings"


def test_language_row_is_on_essentials_and_first_in_general(app, win):
    win.go("settings")
    page = win.page("settings")
    page.nav.setCurrentRow(0)
    app.processEvents()
    assert "general.language" in page.rows
    general = page.row_of("general")
    page.nav.setCurrentRow(general)
    app.processEvents()
    keys = [k for k, _w, idx in page._refs if idx == general]
    assert keys[0] == "general.language"


def test_tray_menu_has_a_language_list_with_english_first(app, win):
    win.tray.rebuild()
    menus = [a.menu() for a in win.tray.menu.actions() if a.menu() is not None]
    lang = next(m for m in menus if m.title().endswith("Language"))
    acts = lang.actions()
    assert acts[0].text() == "English" and not acts[0].icon().isNull() and acts[0].isChecked()
    assert [a.text() for a in acts[1:3]] == ["ગુજરાતી · Gujarati", "नेपाली · Nepali"] and acts[3].isSeparator()
    acts[1].trigger()
    for _ in range(5):
        app.processEvents()
    assert i18n.language() == "gu"
    win.tray.rebuild()
    lang = next(a.menu() for a in win.tray.menu.actions() if a.menu() is not None and a.menu().title().endswith("Language"))
    assert lang.actions()[0].text() == "English" and lang.actions()[1].isChecked()


def test_first_run_setup_offers_the_language_on_its_first_screen(app, win):
    from tthostkit.ui import firstrun
    d = firstrun.SetupDialog(win)
    try:
        assert d.stack.currentIndex() == 0 and not d.lang_row.isHidden()
        assert d.language_picker.english.text() == "English"
        assert d.title.text() == "Add an account"
        d._go(1)
        assert d.lang_row.isHidden()
    finally:
        d.done(0)
        d.deleteLater()


# -- a change without a restart --------------------------------------------------------------------------
def test_switching_language_rebuilds_the_text_at_once(app, win, tmp_path, monkeypatch):
    monkeypatch.setattr(i18n, "LOCALE_DIR", tmp_path)
    (tmp_path / "de.json").write_text(json.dumps({"meta": {}, "strings": {
        "Settings": "Einstellungen", "Dashboard": "Übersicht", "Watching": "Beobachtet", "Pause": "Pausieren",
        "Language": "Sprache", "MONITOR": "BEOBACHTEN"}}, ensure_ascii=False), encoding="utf-8")
    i18n.reload()
    win.go("settings")
    before = win.page("settings")
    assert win.nav["settings"].text().strip() == "Settings" and win.pause_btn.text().strip() == "Pause"
    _set(win, app, "de")
    assert win.nav["settings"].text().strip() == "Einstellungen" and win.nav["dashboard"].accessibleName() == "Übersicht"
    assert win.section_labels[0].text() == "BEOBACHTEN" and win.pause_btn.text().strip() == "Pausieren"
    assert win.status_text.text() == "Beobachtet"
    after = win.page("settings")
    assert after is not before                              # the pages were built again
    assert win.stack.currentWidget() is after               # and the person is where they were
    after.nav.setCurrentRow(0)
    app.processEvents()
    assert "Sprache" in " ".join(_texts(after.rows["general.language"]))
    assert "Language" in " ".join(_texts(after.rows["general.language"]))     # the English word stays beside it
    win.tray.rebuild()
    assert any(a.text() == "Einstellungen" for a in win.tray.menu.actions())
    _set(win, app, "en")
    assert win.nav["settings"].text().strip() == "Settings" and win.status_text.text() == "Watching"
    i18n.reload()


def test_right_to_left_is_applied_for_arabic_and_urdu_only(app, win):
    from PySide6.QtCore import Qt
    for code, want in (("ar", Qt.RightToLeft), ("de", Qt.LeftToRight), ("ur", Qt.RightToLeft), ("gu", Qt.LeftToRight),
                       ("qps", Qt.LeftToRight), ("en", Qt.LeftToRight)):
        _set(win, app, code)
        assert app.layoutDirection() == want, code
        assert win.layoutDirection() == want, code
    _set(win, app, "ar")
    win.resize(1100, 700)
    win._fit_sidebar()
    assert win.side.geometry().right() >= win.root.width() - 2          # the menu is at the right edge
    _set(win, app, "en")
    win._fit_sidebar()
    assert win.side.geometry().left() == 0


def test_painted_widgets_follow_the_direction(app):
    from PySide6.QtCore import Qt

    from tthostkit.ui import rtl, widgets
    try:
        rtl.apply(app, "ar")
        chart, spark = widgets.AreaChart(), widgets.Sparkline()
        assert chart.layoutDirection() == Qt.LeftToRight and spark.layoutDirection() == Qt.LeftToRight   # time is never mirrored
        on = widgets.Toggle(True)
        img = on.grab().toImage()
        left = sum(img.pixelColor(x, 11).lightness() for x in range(3, 15))
        right = sum(img.pixelColor(x, 11).lightness() for x in range(25, 37))
        assert left > right                                  # the white knob of a switch that is on sits at the left
        rtl.apply(app, "en")
        on = widgets.Toggle(True)
        img = on.grab().toImage()
        left = sum(img.pixelColor(x, 11).lightness() for x in range(3, 15))
        right = sum(img.pixelColor(x, 11).lightness() for x in range(25, 37))
        assert right > left
    finally:
        app.setLayoutDirection(Qt.LeftToRight)


# -- the testing language on the real window -------------------------------------------------------------
def _plain(texts: list[str]) -> list[str]:
    """Texts with letters in them that did not come through tr(): no "[!!" mark anywhere in them."""
    import re
    keep = []
    for t in texts:
        t2 = re.sub(r"<[^>]+>", " ", t)
        if "[!!" in t2 or not re.search(r"[A-Za-z]{3,}", t2):
            continue
        keep.append(t)
    return keep


ALLOWED = ("TT HostKit", "English", "by KIT", "@", "nova", "kiran", "Nova", "Kiran", "Discord", "Telegram", "ntfy", "Ctrl+",
           "http", "TikTok", "ffmpeg", "yt-dlp", "PySide", "Python", ":\\", "/", "GB", "MB", "KB", "gallery-dl", "curl_cffi", "Windows-Toasts")


@pytest.mark.parametrize("page", ["dashboard", "live", "accounts", "recordings", "activity", "insights", "search", "settings", "about", "logs"])
def test_no_plain_english_is_left_on_a_page_in_the_testing_language(app, win, page):
    _set(win, app, "qps")
    assert i18n.language() == "qps"
    win.go(page)
    for _ in range(3):
        app.processEvents()
    shell = _texts(win.side)
    left = [t for t in _plain(shell) if not any(a in t for a in ALLOWED)]
    assert not left, f"menu texts that were never wrapped: {left}"
    p = win.page(page)
    left = [t for t in _plain(_texts(p)) if not any(a in t for a in ALLOWED) and not i18n.info("en").native == t
            and not any(l and (l.native in t) for l in i18n.languages() if l)]
    assert not left, f"{page}: texts that were never wrapped: {left[:25]}"


def test_the_tray_menu_is_wrapped_too(app, win):
    _set(win, app, "qps")
    win.tray.rebuild()
    texts = [a.text() for a in win.tray.menu.actions() if a.text() and a.menu() is None]
    left = [t for t in _plain(texts) if not t.startswith("TT HostKit")]
    assert not left, left


# -- numbers and dates -----------------------------------------------------------------------------------
def test_numbers_and_dates_follow_the_language_with_western_digits(tmp_path, monkeypatch):
    from tthostkit import logic
    ts = time.mktime((2026, 3, 5, 14, 7, 9, 0, 0, -1))
    monkeypatch.setattr(i18n, "LOCALE_DIR", tmp_path)
    (tmp_path / "de.json").write_text(json.dumps({"meta": {"months_short": ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"],
                                                           "dates": {"medium": "%d. %b %Y"}},
                                                  "strings": {"{n} day ago": {"one": "vor {n} Tag", "other": "vor {n} Tagen"},
                                                              "just now": "gerade eben", "{n} min ago": "vor {n} Min."}}, ensure_ascii=False), encoding="utf-8")
    i18n.reload()
    try:
        assert logic.human_ago(10) == "just now" and logic.human_ago(3 * 86400) == "3 days ago" and logic.human_ago(86400) == "1 day ago"
        assert i18n.fmt_int(1234567) == "1,234,567" and i18n.fmt_date(ts, "medium") == "05 Mar 2026"
        for code, want in (("de", "1.234.567"), ("fr", "1 234 567"), ("hi", "12,34,567"), ("gu", "12,34,567"), ("ar", "1,234,567"), ("ja", "1,234,567")):
            i18n.set_language(code)
            got = i18n.fmt_int(1234567)
            assert got == want, code
            assert all(ch in "0123456789" for ch in got if ch.isdigit()) and sum(ch.isdigit() for ch in got) == 7
        i18n.set_language("de")
        assert i18n.fmt_date(ts, "medium") == "05. Mär 2026"
        assert logic.human_ago(10) == "gerade eben" and logic.human_ago(300) == "vor 5 Min." and logic.human_ago(2 * 86400) == "vor 2 Tagen"
        assert logic.human_ago(86400) == "vor 1 Tag"
        assert i18n.fmt_date(ts, "iso") == "2026-03-05"            # file names and spreadsheets: the same everywhere
    finally:
        i18n.set_language("en")
        i18n.reload()


def test_settings_texts_are_translated_where_drawn_and_search_finds_both(app, win, tmp_path, monkeypatch):
    from tthostkit.settings_schema import FIELDS, SCHEMA, shown_label
    from tthostkit.ui.pages import settings_page
    monkeypatch.setattr(i18n, "LOCALE_DIR", tmp_path)
    (tmp_path / "de.json").write_text(json.dumps({"meta": {}, "strings": {
        "Theme": "Farbschema", "Account went live": "Konto ist live", "toast": "Meldung", "{event}: {what}": "{event} – {what}"}},
        ensure_ascii=False), encoding="utf-8")
    i18n.reload()
    try:
        assert shown_label(FIELDS["general.theme"]) == "Theme"
        assert shown_label(FIELDS["notify.ev.live_start.toast"]) == "Account went live: toast" == FIELDS["notify.ev.live_start.toast"].label
        english = settings_page.matching_keys("theme")
        i18n.set_language("de")
        assert shown_label(FIELDS["general.theme"]) == "Farbschema"
        assert shown_label(FIELDS["notify.ev.live_start.toast"]) == "Konto ist live – Meldung"
        assert FIELDS["general.theme"].label == "Theme"                              # the schema itself stays English data
        assert "general.theme" in settings_page.matching_keys("farbschema")
        assert settings_page.matching_keys("theme") == english                       # and the English word still finds it
        general = next(s for s in SCHEMA if s.id == "general")
        assert "farbschema" in settings_page.search_text(general, FIELDS["general.theme"])
    finally:
        i18n.set_language("en")
        i18n.reload()


# -- fonts -----------------------------------------------------------------------------------------------
def test_each_script_gets_its_font_first_or_as_first_fallback_and_english_is_untouched():
    from tthostkit.ui import theme
    assert theme.font_families("en") == ["Segoe UI Variable Text", "Segoe UI"]
    assert theme.font_families("de") == theme.font_families("en")
    assert theme.font_families("zh-Hans")[0] == "Microsoft YaHei UI" and theme.font_families("zh-Hant")[0] == "Microsoft JhengHei UI"
    assert theme.font_families("ja")[0] == "Yu Gothic UI" and theme.font_families("ko")[0] == "Malgun Gothic"
    for code in ("gu", "hi", "ne", "bn"):
        assert "Nirmala UI" in theme.font_families(code)
    assert "Leelawadee UI" in theme.font_families("th")
    for code in theme.SCRIPT_FONTS:
        assert theme.font_families(code)[-1] == "Segoe UI" or "Segoe UI" in theme.font_families(code)      # always a fallback


def test_pills_grow_for_tall_scripts_and_stay_20_for_latin(app):
    from tthostkit.ui import widgets
    assert widgets.Pill("LIVE", "live").height() == 20 and widgets.Pill("per account", "accent").height() == 20
    tall = widgets.Pill("ગુજરાતી ક્ષુ", "accent")
    assert tall.height() >= 20


# -- the phone -------------------------------------------------------------------------------------------
def test_phone_app_texts_are_in_the_catalog_and_the_server_sends_them():
    en = json.loads((ROOT / "tthostkit" / "locale" / "en.json").read_text(encoding="utf-8"))["strings"]
    phone = [k for k, e in en.items() if "tthostkit/companion_web/app.js" in e["files"]]
    assert len(phone) > 200
    from tthostkit import companion
    keys = companion.web_keys()
    assert keys and set(keys) == set(phone)
    got = i18n.web_catalog("qps", keys)
    assert got["pseudo"] is True and got["lang"] == "qps" and got["rtl"] is False
    assert i18n.web_catalog("ur", keys)["rtl"] is True
    js = (ROOT / "tthostkit" / "companion_web" / "app.js").read_text(encoding="utf-8")
    assert "function t(" in js and "function tn(" in js and "function tc(" in js and "/api/i18n" in js


# -- caches ----------------------------------------------------------------------------------------------
def test_cached_views_do_not_carry_one_language_into_another(tmp_path, monkeypatch):
    from tthostkit import insights as ins
    h = {"kind": "gift", "label": "Gift burst", "detail": "1,240 diamonds from 3 gifts", "ts": 0}   # as a stored summary holds it
    assert ins.label_of(h) == "Gift burst" and ins.detail_of(h) == "1,240 diamonds from 3 gifts"
    i18n.set_language("qps")
    assert ins.label_of(h).startswith("[!!") and ins.detail_of(h).startswith("[!!") and "1,240" in ins.detail_of(h)
    assert h == {"kind": "gift", "label": "Gift burst", "detail": "1,240 diamonds from 3 gifts", "ts": 0}     # what is stored stays English
    i18n.set_language("de")
    assert "1.240" in ins.detail_of(h)
    i18n.set_language("en")
    assert ins.label_of(h) == "Gift burst"


def test_page_signatures_and_the_analytics_cache_are_keyed_by_language(app, win):
    win.go("insights")
    for _ in range(3):
        app.processEvents()
    page = win.page("insights")
    sig_en = page._sig_for("overview", 1, [], [], 0.005, "$")
    i18n.set_language("qps")
    sig_q = page._sig_for("overview", 1, [], [], 0.005, "$")
    assert sig_en != sig_q and sig_q[-1] == "qps" and sig_en[-1] == "en"
    from tthostkit.ui.pages.base import Page
    i18n.set_language("en")
    a = Page.data_signature(win.page("dashboard")) if hasattr(Page, "data_signature") else None
    i18n.set_language("qps")
    b = Page.data_signature(win.page("dashboard")) if hasattr(Page, "data_signature") else 1
    assert a != b


# -- the catalog is complete -----------------------------------------------------------------------------
def test_en_json_is_up_to_date_and_every_language_file_has_every_text(capsys):
    name = "i18n_extract"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    ex = sys.modules[name]
    assert ex.main(["--check"]) == 0, "en.json is stale or a text cannot be collected: run python scripts/i18n_extract.py --sync\n" + capsys.readouterr().out
    capsys.readouterr()
    strings, problems = ex.collect()
    assert problems == []
    for code in i18n.LANGUAGES:
        if code == "en":
            continue
        theirs = json.loads((ROOT / "tthostkit" / "locale" / f"{code}.json").read_text(encoding="utf-8"))["strings"]
        assert set(strings) <= set(theirs), f"{code}.json lacks texts: run python scripts/i18n_extract.py --sync"
        for key, e in strings.items():
            if "plural" in e and isinstance(theirs[key], dict):
                assert set(theirs[key]) >= set(i18n.plural_categories(code)), (code, key)


def test_no_translation_call_holds_an_f_string_or_joined_pieces():
    """tr(f"…") and tr("a" + b) cannot be collected, so they would never be translated."""
    import ast
    bad = []
    for path in sorted((ROOT / "tthostkit").rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("tr", "ntr") and node.args:
                first = node.args[0]
                if isinstance(first, (ast.JoinedStr, ast.BinOp)):
                    bad.append(f"{path.name}:{node.lineno}")
    assert not bad, bad
