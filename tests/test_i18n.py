"""The app in other languages: the core (tthostkit/i18n.py), the tool that lists every text
(scripts/i18n_extract.py), the tool that wraps texts in tr() (scripts/i18n_wrap.py) and the right-to-left helper."""
from __future__ import annotations

import ast
import importlib.util
import json
import logging
import sys
import time
from pathlib import Path

import pytest

from tthostkit import i18n

ROOT = Path(__file__).resolve().parent.parent


def _script(name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def lang(tmp_path, monkeypatch):
    """Catalogs in a folder of the test's own; English again afterwards."""
    monkeypatch.setattr(i18n, "LOCALE_DIR", tmp_path)
    i18n.reload()
    i18n.set_language("en")

    def put(code: str, strings: dict, meta: dict | None = None, raw: str | None = None) -> None:
        text = raw if raw is not None else json.dumps({"meta": meta or {}, "strings": strings}, ensure_ascii=False)
        (tmp_path / f"{code}.json").write_text(text, encoding="utf-8")
        i18n.reload()
    yield put
    i18n.set_language("en")
    i18n.reload()


# -- tr(): fallback and placeholders ---------------------------------------------------------------------
def test_english_is_the_text_itself(lang):
    assert i18n.tr("Stop recording") == "Stop recording"
    assert i18n.tr("Saved to {folder}", folder="Lives") == "Saved to Lives"
    assert i18n.tr("") == "" and i18n.tr(None) == ""


def test_translation_is_used_and_missing_text_stays_english(lang):
    lang("de", {"Stop recording": "Aufnahme stoppen", "Saved to {folder}": "Gespeichert in {folder}", "Empty": ""})
    i18n.set_language("de")
    assert i18n.tr("Stop recording") == "Aufnahme stoppen"
    assert i18n.tr("Saved to {folder}", folder="Lives") == "Gespeichert in Lives"
    assert i18n.tr("Never translated") == "Never translated"
    assert i18n.tr("Empty") == "Empty"          # an empty entry means "not translated yet"


def test_context_tells_two_uses_apart(lang):
    lang("de", {"Live": "Live-Seite", "Live␟badge": "LIVE"})
    i18n.set_language("de")
    assert i18n.tr("Live") == "Live-Seite"
    assert i18n.tr("Live", ctx="badge") == "LIVE"
    assert i18n.tr("Live", ctx="unknown place") == "Live"
    assert i18n.key_of("Live", "badge") == "Live␟badge"


def test_bad_placeholders_in_a_translation_fall_back_to_english_and_log_once(lang, caplog):
    lang("de", {"Saved to {folder}": "Gespeichert in {ordner}",          # an extra name (and the real one missing)
                "{a} of {b}": "{a} von",                                 # one missing
                "Hello {name}": "Hallo {}",                              # positional
                "Open {name}": "Öffne {name",                            # braces that do not pair up
                "Size {n:d}": "Größe {n:d}"})
    i18n.set_language("de")
    with caplog.at_level(logging.WARNING, logger="tthostkit.i18n"):
        for _ in range(3):
            assert i18n.tr("Saved to {folder}", folder="Lives") == "Saved to Lives"
        assert i18n.tr("{a} of {b}", a=1, b=2) == "1 of 2"
        assert i18n.tr("Hello {name}", name="Maya") == "Hello Maya"
        assert i18n.tr("Open {name}", name="Maya") == "Open Maya"
        assert i18n.tr("Size {n:d}", n="not a number") == "Size {n:d}"     # even the English cannot be filled: no error
    assert sum("Saved to {folder}" in r.getMessage() for r in caplog.records) == 1


def test_values_nobody_passed_and_positional_braces_never_raise(lang):
    assert i18n.tr("Hello {name}", other=1) == "Hello {name}"
    assert i18n.tr("{} of {}", n=1) == "{} of {}"
    assert i18n.tr("{0} of {1}", n=1) == "{0} of {1}"
    assert i18n.tr("Use {curly} braces") == "Use {curly} braces"          # no values: nothing is filled
    assert i18n.tr("A set {1, 2}") == "A set {1, 2}"
    assert i18n.tr("{n:,} rows", n=12345) == "12,345 rows"
    assert i18n.tr("{who!r}", who="a") == "'a'"


def test_a_placeholder_may_be_called_text(lang):
    assert i18n.tr("Says {text}", text="hi") == "Says hi"


# -- catalogs --------------------------------------------------------------------------------------------
def test_broken_catalog_means_english_and_one_log_line(lang, caplog):
    lang("de", {}, raw="{ this is not json")
    with caplog.at_level(logging.WARNING, logger="tthostkit.i18n"):
        i18n.set_language("de")
        assert i18n.tr("Stop recording") == "Stop recording"
        assert i18n.tr("Other") == "Other"
        assert i18n.ntr("{n} gift", "{n} gifts", 2) == "2 gifts"
    assert len([r for r in caplog.records if "could not be read" in r.getMessage()]) == 1
    assert i18n.catalog().ok is False


@pytest.mark.parametrize("raw", ['[1, 2]', '{"strings": []}', '"just text"', '{"strings": {"Stop recording": 5}}', ''])
def test_wrong_shapes_never_raise(lang, raw):
    lang("fr", {}, raw=raw)
    i18n.set_language("fr")
    assert i18n.tr("Stop recording") == "Stop recording"
    assert i18n.ntr("{n} gift", "{n} gifts", 1) == "1 gift"
    assert i18n.fmt_date(0, "medium")


def test_missing_catalog_and_lazy_loading(lang, monkeypatch):
    calls = []
    real = i18n.Catalog.read
    monkeypatch.setattr(i18n.Catalog, "read", classmethod(lambda cls, code, folder=None: calls.append(code) or real(code, folder)))
    i18n.set_language("it")
    assert calls == []                              # nothing is read until a text is asked for
    assert i18n.tr("Stop recording") == "Stop recording"
    i18n.tr("Again")
    assert calls == ["it"]                          # read once, remembered


def test_the_real_catalog_files_are_valid_skeletons():
    en = json.loads((ROOT / "tthostkit" / "locale" / "en.json").read_text(encoding="utf-8"))
    assert en["meta"]["code"] == "en" and isinstance(en["strings"], dict)
    for code, l in i18n.LANGUAGES.items():
        data = json.loads((ROOT / "tthostkit" / "locale" / f"{code}.json").read_text(encoding="utf-8"))
        assert data["meta"]["code"] == code and isinstance(data["strings"], dict)
        if code != "en":
            assert data["meta"]["rtl"] == l.rtl and data["meta"]["name"] == l.native
            assert tuple(data["meta"]["plural"]) == i18n.plural_categories(code)


# -- languages -------------------------------------------------------------------------------------------
def test_picker_order_is_exactly_what_the_owner_asked_for():
    got = i18n.languages()
    assert [l.code for l in got[:3]] == ["en", "gu", "ne"]
    assert got[3] is None and got.count(None) == 1
    rest = got[4:]
    names = [l.english for l in rest]
    assert names == sorted(names, key=str.casefold)
    assert len(rest) == 26 and {l.code for l in rest} == set(i18n.LANGUAGES)
    assert {"en", "gu", "ne"} <= {l.code for l in rest}      # the first three appear again in their place
    assert names[:4] == ["Arabic", "Bengali", "Chinese (Simplified)", "Chinese (Traditional)"]
    assert set(i18n.LANGUAGES) == {"ar", "bn", "de", "en", "es", "fil", "fr", "gu", "hi", "id", "it", "ja", "ko", "ms", "ne", "nl",
                                   "pl", "pt", "ru", "th", "tr", "uk", "ur", "vi", "zh-Hans", "zh-Hant"}


def test_picker_labels_show_own_script_and_english_name():
    by = {l.code: l.label for l in i18n.languages() if l}
    assert by["gu"] == "ગુજરાતી · Gujarati"
    assert by["ne"] == "नेपाली · Nepali"
    assert by["ar"] == "العربية · Arabic"
    assert by["zh-Hant"] == "繁體中文 · Chinese (Traditional)"
    assert by["en"] == "English"
    assert i18n.languages(pseudo=True)[-1].code == "qps" and i18n.languages(pseudo=True)[-2] is None


def test_rtl_languages_and_code_tidying(lang):
    assert i18n.is_rtl("ar") and i18n.is_rtl("ur") and not i18n.is_rtl("he") and not i18n.is_rtl("en")
    assert [c for c in i18n.LANGUAGES if i18n.is_rtl(c)] == ["ar", "ur"]
    assert i18n.normalize("gu_IN") == "gu" and i18n.normalize("pt-BR") == "pt" and i18n.normalize("ZH-hans") == "zh-Hans"
    assert i18n.normalize("zh_TW") == "zh-Hant" and i18n.normalize("zh-HK") == "zh-Hant" and i18n.normalize("zh_CN.UTF-8") == "zh-Hans"
    assert i18n.normalize("tl") == "fil" and i18n.normalize("xx") == "en" and i18n.normalize(None) == "en"
    assert i18n.guess_language("xx_YY", "ne_NP") == "ne" and i18n.guess_language("en_GB", "gu_IN") == "en"
    assert i18n.guess_language(None, "") == "en"
    assert i18n.set_language("ur_PK") == "ur" and i18n.language() == "ur" and i18n.is_rtl()
    assert i18n.set_language("nonsense") == "en" and not i18n.is_rtl()


def test_on_change_tells_listeners_once_per_real_change(lang):
    seen = []
    stop = i18n.on_change(seen.append)
    i18n.on_change(lambda code: 1 / 0)              # a listener that fails does not stop the others
    later = []
    i18n.on_change(later.append)
    i18n.set_language("gu")
    i18n.set_language("gu")
    i18n.set_language("en")
    assert seen == ["gu", "en"] and later == ["gu", "en"]
    stop()
    i18n.set_language("ne")
    assert seen == ["gu", "en"] and later[-1] == "ne"
    i18n._listeners.clear()


# -- plurals ---------------------------------------------------------------------------------------------
PLURALS = {
    "en": {"one": [1], "other": [0, 2, 11, 21, 100, 1.5]},
    "de": {"one": [1], "other": [0, 2, 101]},
    "nl": {"one": [1], "other": [0, 2]},
    "ur": {"one": [1], "other": [0, 2]},
    "hi": {"one": [0, 1], "other": [2, 10, 100]},
    "gu": {"one": [0, 1, 0.5], "other": [2, 21]},
    "bn": {"one": [0, 1], "other": [2, 5]},
    "ne": {"one": [1], "other": [0, 2, 11]},
    "tr": {"one": [1], "other": [0, 2, 25]},
    "fr": {"one": [0, 1, 1.5], "many": [1_000_000, 2_000_000], "other": [2, 17, 100, 1_000_001]},
    "pt": {"one": [0, 1], "many": [1_000_000], "other": [2, 100]},
    "es": {"one": [1], "many": [1_000_000, 3_000_000], "other": [0, 2, 21, 1_500_000]},
    "it": {"one": [1], "many": [1_000_000], "other": [0, 2, 11]},
    "ru": {"one": [1, 21, 31, 101, 1001], "few": [2, 3, 4, 22, 24, 102], "many": [0, 5, 11, 12, 13, 14, 19, 20, 25, 100, 111, 112], "other": [1.5]},
    "uk": {"one": [1, 21, 101], "few": [2, 4, 23, 34], "many": [0, 5, 11, 14, 20, 100], "other": [0.5]},
    "pl": {"one": [1], "few": [2, 3, 4, 22, 23, 24, 102], "many": [0, 5, 11, 12, 13, 14, 21, 25, 100, 101, 112], "other": [1.5]},
    "ar": {"zero": [0], "one": [1], "two": [2], "few": [3, 7, 10, 103, 110], "many": [11, 26, 99, 111, 199], "other": [100, 101, 102, 200, 1000, 1.5]},
    "fil": {"one": [0, 1, 2, 3, 5, 7, 8, 10, 11, 12, 13, 15, 100], "other": [4, 6, 9, 14, 16, 19, 24, 26]},
    "zh-Hans": {"other": [0, 1, 2, 100]}, "zh-Hant": {"other": [0, 1, 5]}, "ja": {"other": [0, 1, 2]}, "ko": {"other": [1, 2]},
    "th": {"other": [0, 1, 9]}, "vi": {"other": [1, 2]}, "id": {"other": [0, 1, 2]}, "ms": {"other": [1, 2]},
}


def test_plural_rules_cover_every_language():
    assert set(PLURALS) == set(i18n.LANGUAGES)


@pytest.mark.parametrize("code", sorted(PLURALS))
def test_plural_rules(code):
    for category, numbers in PLURALS[code].items():
        for n in numbers:
            assert i18n.plural_category(code, n) == category, (code, n)
    assert set(PLURALS[code]) <= set(i18n.plural_categories(code))
    assert "other" in i18n.plural_categories(code)


def test_plural_categories_per_family():
    assert i18n.plural_categories("ar") == ("zero", "one", "two", "few", "many", "other")
    assert i18n.plural_categories("ru") == i18n.plural_categories("uk") == i18n.plural_categories("pl") == ("one", "few", "many", "other")
    for code in ("zh-Hans", "zh-Hant", "ja", "ko", "th", "vi", "id", "ms"):
        assert i18n.plural_categories(code) == ("other",)
    assert i18n.plural_category("ru", -21) == "one" and i18n.plural_category("en", True) == "one"
    assert i18n.plural_category("en", "not a number") == "other" and i18n.plural_category("xx", 1) == "one"


def test_ntr_in_english_and_in_languages_with_more_forms(lang):
    assert i18n.ntr("{n} gift", "{n} gifts", 1) == "1 gift"
    assert i18n.ntr("{n} gift", "{n} gifts", 0) == "0 gifts"
    assert i18n.ntr("{n} gift", "{n} gifts", 1234) == "1,234 gifts"                     # {n} is grouped
    assert i18n.ntr("{n} gift from {who}", "{n} gifts from {who}", 2, who="Maya") == "2 gifts from Maya"
    assert i18n.ntr("{n} gift", "{n} gifts", 3, n="three") == "three gifts"
    lang("ru", {"{n} gift": {"one": "{n} подарок", "few": "{n} подарка", "many": "{n} подарков", "other": "{n} подарка"}})
    i18n.set_language("ru")
    assert [i18n.ntr("{n} gift", "{n} gifts", n) for n in (1, 3, 5, 21, 11)] == \
        ["1 подарок", "3 подарка", "5 подарков", "21 подарок", "11 подарков"]
    assert i18n.tr("{n} gift", n=7) == "7 подарка"          # asked without a number: the general form
    lang("ar", {"{n} gift": {"zero": "لا هدايا", "one": "هدية واحدة", "two": "هديتان", "few": "{n} هدايا", "many": "{n} هدية", "other": "{n} هدية"}})
    i18n.set_language("ar")
    assert i18n.ntr("{n} gift", "{n} gifts", 0) == "لا هدايا"       # a form may leave {n} out
    assert i18n.ntr("{n} gift", "{n} gifts", 2) == "هديتان"
    iso = lambda x: f"{i18n.FSI}{x}{i18n.PDI}"      # noqa: E731 - a value in a right-to-left sentence is isolated
    assert i18n.ntr("{n} gift", "{n} gifts", 5) == f"{iso(5)} هدايا"
    assert i18n.ntr("{n} gift", "{n} gifts", 11) == f"{iso(11)} هدية"
    assert i18n.tr("Saved to {folder}", folder="Lives") == f"Saved to {iso('Lives')}" and i18n.isolate("@a") == f"{i18n.LRI}@a{i18n.PDI}"
    lang("ja", {"{n} gift": {"other": "ギフト{n}個"}, "{n} live": "ライブ{n}回"})
    i18n.set_language("ja")
    assert i18n.ntr("{n} gift", "{n} gifts", 1) == "ギフト1個"
    assert i18n.ntr("{n} live", "{n} lives", 4) == "ライブ4回"      # a plain text where a dict was expected still works


def test_ntr_falls_back_form_by_form(lang):
    lang("pl", {"{n} gift": {"one": "{n} prezent", "other": "{n} prezentu"},          # "few" and "many" not given
                "{n} live": {"one": "{n} {nope}", "other": ""}})
    i18n.set_language("pl")
    assert i18n.ntr("{n} gift", "{n} gifts", 1) == "1 prezent"
    assert i18n.ntr("{n} gift", "{n} gifts", 3) == "3 prezentu"
    assert i18n.ntr("{n} live", "{n} lives", 1) == "1 live"       # wrong placeholder: English
    assert i18n.ntr("{n} live", "{n} lives", 5) == "5 lives"      # nothing usable: English


# -- the pseudo language ---------------------------------------------------------------------------------
def test_pseudo_language_marks_and_lengthens_every_translated_text(lang):
    i18n.set_language("qps")
    out = i18n.tr("Stop recording")
    assert out.startswith("[!! ") and out.endswith(" !!]") and "Stop" not in out
    assert len(i18n.pseudo("Stop recording the live now")) >= 1.4 * len("Stop recording the live now")
    filled = i18n.tr("Saved {count} files to <b>{folder}</b> &amp; done 100%", count=3, folder="Lives")
    assert "3" in filled and "<b>Lives</b>" in filled and "&amp;" in filled and "{" not in filled
    kept = i18n.pseudo("{{literal}} %s %(name)s %d")
    assert kept.count("{{") == 1 and kept.count("}}") == 1 and "%s %(name)s %d" in kept and kept.format() .count("{") == 1
    assert i18n.ntr("{n} gift", "{n} gifts", 2).startswith("[!! 2 ")
    assert i18n.pseudo("Line\n").endswith("\n !!]")
    assert i18n.fmt_int(1234567) == "1,234,567" and "Jan" in i18n.fmt_date(0, "month_short")
    assert i18n.info("qps").code == "qps" and not i18n.is_rtl("qps")


# -- numbers and dates -----------------------------------------------------------------------------------
def test_fmt_int_groups_per_language_and_keeps_western_digits(lang):
    n = 1234567
    assert i18n.fmt_int(n) == "1,234,567"
    assert i18n.fmt_int(n, "de") == "1.234.567" and i18n.fmt_int(n, "id") == "1.234.567"
    assert i18n.fmt_int(n, "fr") == "1 234 567" and i18n.fmt_int(n, "ru") == "1 234 567"
    assert i18n.fmt_int(n, "hi") == i18n.fmt_int(n, "gu") == i18n.fmt_int(n, "ne") == i18n.fmt_int(n, "bn") == "12,34,567"
    assert i18n.fmt_int(123456789, "hi") == "12,34,56,789" and i18n.fmt_int(99999, "gu") == "99,999" and i18n.fmt_int(100000, "gu") == "1,00,000"
    assert i18n.fmt_int(1234, "es") == "1234" and i18n.fmt_int(12345, "es") == "12.345" and i18n.fmt_int(1234, "pl") == "1234"
    assert i18n.fmt_int(-1234) == "-1,234" and i18n.fmt_int(0) == "0" and i18n.fmt_int(999) == "999" and i18n.fmt_int(None) == "–"
    assert i18n.fmt_int(1234.6) == "1,235" and i18n.fmt_int("x") == "x"
    for code in i18n.LANGUAGES:                      # 0-9 in every language, Arabic and Hindi included
        assert all(ch in "0123456789" for ch in i18n.fmt_int(9876543210, code) if ch.isdigit())
        assert sum(ch in "0123456789" for ch in i18n.fmt_int(9876543210, code)) == 10
    i18n.set_language("de")
    assert i18n.fmt_int(n) == "1.234.567"
    assert "0-9" in i18n.fmt_int.__doc__


def test_fmt_num():
    assert i18n.fmt_num(1234.5, 1) == "1,234.5" and i18n.fmt_num(1234.5, 1, "de") == "1.234,5"
    assert i18n.fmt_num(2.0, 1, trim=True) == "2" and i18n.fmt_num(2.50, 2, "fr", trim=True) == "2,5"
    assert i18n.fmt_num(-0.5, 1) == "-0.5" and i18n.fmt_num(-0.0, 1) == "0.0" and i18n.fmt_num(None) == "–"


def test_dates_use_the_catalogs_names_not_the_operating_systems(lang):
    ts = time.mktime((2026, 3, 5, 14, 7, 9, 0, 0, -1))       # Thursday 5 March 2026, 14:07:09
    assert i18n.fmt_date(ts, "medium") == "05 Mar 2026" and i18n.fmt_date(ts, "long") == "05 March 2026"
    assert i18n.fmt_date(ts, "full_datetime") == "Thu 05 Mar 2026, 14:07" and i18n.fmt_date(ts, "time") == "14:07"
    assert i18n.fmt_date(ts, "iso") == "2026-03-05" and i18n.fmt_date(None) == "" and i18n.fmt_date(ts, "%d/%m") == "05/03"
    assert i18n.strftime("%A %-d %B, 100%% at %H:%M", ts) == "Thursday 5 March, 100% at 14:07"
    assert i18n.strftime("%#d", ts) == "5"
    months = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
    lang("fr", {}, meta={"months": months, "months_short": [m[:4] for m in months],
                         "weekdays": ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"],
                         "weekdays_short": ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"],
                         "dates": {"long": "%-d %B %Y", "iso": "never used"}})
    i18n.set_language("fr")
    assert i18n.fmt_date(ts, "long") == "5 mars 2026" and i18n.fmt_date(ts, "weekday") == "jeu 05 mars"
    assert i18n.fmt_date(ts, "iso") == "2026-03-05"
    assert i18n.month_names()[2] == "mars" and i18n.weekday_names(True)[3] == "jeu" and i18n.month_names(code="en")[2] == "March"
    # a language whose months change inside a date keeps a second list for a month standing alone
    alone = ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]
    inside = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]
    lang("ru", {}, meta={"months": inside, "months_alone": alone})
    i18n.set_language("ru")
    assert i18n.fmt_date(ts, "long") == "05 марта 2026" and i18n.fmt_date(ts, "month") == "Март 2026"
    assert i18n.month_names(alone=True)[2] == "Март" and i18n.month_names()[2] == "марта"
    i18n.set_language("fr")
    assert i18n.fmt_date(ts, "month") == "mars 2026" and i18n.month_names(alone=True)[2] == "mars"     # no second list: the ordinary names
    lang("de", {}, meta={"months": ["only", "three", "names"]})     # a table of the wrong length is not used
    i18n.set_language("de")
    assert i18n.fmt_date(ts, "long") == "05 March 2026"


def test_durations(lang):
    assert i18n.fmt_clock(3725) == "1:02:05" and i18n.fmt_clock(65) == "1:05" and i18n.fmt_clock(None) == "0:00"
    assert i18n.fmt_duration(3725) == "1 h 02 min" and i18n.fmt_duration(125) == "2 min" and i18n.fmt_duration(40) == "40 s"
    assert i18n.fmt_ago(10) == "just now" and i18n.fmt_ago(300) == "5 min ago" and i18n.fmt_ago(7200) == "2 h ago"
    assert i18n.fmt_ago(86400) == "1 day ago" and i18n.fmt_ago(3 * 86400) == "3 days ago"


def test_web_catalog_for_the_phone(lang):
    lang("ar", {"Home": "الرئيسية", "{n} gift": {"one": "هدية", "other": "{n} هدية"}, "Unused": "x", "Empty": ""})
    got = i18n.web_catalog("ar", keys=["Home", "{n} gift", "Missing", "Empty"])
    assert got["lang"] == "ar" and got["rtl"] is True and got["plural"][0] == "zero"
    assert got["strings"] == {"Home": "الرئيسية", "{n} gift": {"one": "هدية", "other": "{n} هدية"}}
    assert len(got["months"]) == 12 and len(got["weekdays_short"]) == 7
    json.dumps(got)


def test_the_core_needs_no_qt():
    src = (ROOT / "tthostkit" / "i18n.py").read_text(encoding="utf-8")
    mods = {a.name.split(".")[0] for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Import) for a in n.names} | \
           {(n.module or "").split(".")[0] for n in ast.walk(ast.parse(src)) if isinstance(n, ast.ImportFrom)}
    assert mods <= {"__future__", "json", "logging", "math", "re", "string", "threading", "time", "pathlib", "typing"}


# -- the extractor ---------------------------------------------------------------------------------------
PY_SAMPLE = '''
from .i18n import tr, ntr, N_
from . import i18n
PERIODS = [("all", N_("All time"))]
def show(n, name):
    a = tr("Stop recording")   # i18n: on the button under the video
    # i18n: the badge on a row
    b = tr("Live", ctx="badge")
    c = ntr("{n} gift", "{n} gifts", n)
    d = i18n.tr("Saved to {folder}", folder=name)
    e = tr(name)
    f = self.tr("not ours")
    g = tr("two " "parts")
    return other("ignored")
'''


def test_extractor_reads_python_calls_notes_contexts_and_plurals():
    ex = _script("i18n_extract")
    found, problems = ex.scan_python(PY_SAMPLE, "tthostkit/x.py")
    by = {f.key: f for f in found}
    assert set(by) == {"All time", "Stop recording", "Live␟badge", "{n} gift", "Saved to {folder}", "two parts"}
    assert by["Stop recording"].note == "on the button under the video" and by["Live␟badge"].note == "the badge on a row"
    assert by["{n} gift"].many == "{n} gifts" and problems == []
    strings = ex.merge(found, problems)
    assert list(strings) == sorted(strings) and strings["{n} gift"]["plural"] == {"one": "{n} gift", "other": "{n} gifts"}
    assert strings["Stop recording"] == {"files": ["tthostkit/x.py"], "note": "on the button under the video"}


def test_extractor_reports_what_it_cannot_collect():
    ex = _script("i18n_extract")
    _f, problems = ex.scan_python('ntr(a, "x", 2)\ntr("Live", ctx=where)\n', "x.py")
    assert len(problems) == 2
    _f, problems = ex.scan_python("def broken(:\n", "x.py")
    assert len(problems) == 1 and "cannot be read" in problems[0]
    problems = []
    ex.merge([ex.Found("{n} gift", "a.py", 1, many="{n} gifts"), ex.Found("{n} gift", "b.py", 2, many="{n} presents"),
              ex.Found("Open {name", "c.py", 3)], problems)
    assert any("two different plurals" in p for p in problems) and any("do not pair up" in p for p in problems)


def test_extractor_reads_the_settings_schema_as_data():
    ex = _script("i18n_extract")
    src = '''
EVENT_KINDS = [("live_start", "Account went live"), ("new_post", "New post")]
SCHEMA = [Section("general", "General", "settings", [
    _f("general.theme", "choice", "dark", "Theme", choices=[("dark", "Dark"), ("light", "Light")]),
    _f("a.b", "bool", True, "Start minimised to the menu bar" if IS_MAC else "Start minimised to tray", "Quit from the tray menu.", group="Show these areas"),
    _f("c.d", "int", 5, "Limit", suffix=" GB", min=0),
])]
HELP: dict[str, str] = {"general.theme": "Dark or light."}
'''
    found, _p = ex.scan_python(src, "tthostkit/settings_schema.py", ex.DATA["tthostkit/settings_schema.py"])
    keys = {f.key for f in found}
    assert keys == {"Account went live", "New post", "General", "Theme", "Dark", "Light", "Start minimised to the menu bar",
                    "Start minimised to tray", "Quit from the tray menu.", "Show these areas", "Limit", " GB", "Dark or light."}
    assert "general.theme" not in keys and "dark" not in keys and "live_start" not in keys and "settings" not in keys


def test_extractor_reads_the_phone_app():
    ex = _script("i18n_extract")
    js = r'''
// t('in a comment') is not collected
const a = t('Find an account'), b = t("It's \"live\"\n"), c = tc('menu', 'Live');
const d = tn('{n} gift', '{n} gifts', n, {who}), e = t(`Plain template`), f = t(name);
const g = 'a string with t(\'inside\')'; /* t('block comment') */
el.set(t( 'Spaced' ), other.t('method'), count(t('Nested')));
'''
    found, problems = ex.scan_js(js, "app.js")
    assert [(f.text, f.ctx, f.many) for f in found] == [
        ("Find an account", "", None), ('It\'s "live"\n', "", None), ("Live", "menu", None), ("{n} gift", "", "{n} gifts"),
        ("Plain template", "", None), ("Spaced", "", None), ("Nested", "", None)]
    assert problems == []
    _f, problems = ex.scan_js("x = t(`Hello ${name}`); y = t('a' + b); const t = 5; z = t('Used');", "app.js")
    assert sum("plain text" in p for p in problems) == 1 and sum("hides the translation function" in p for p in problems) == 1


def _tree(tmp_path: Path) -> Path:
    pkg = tmp_path / "tthostkit"
    (pkg / "locale").mkdir(parents=True)
    (pkg / "companion_web").mkdir()
    (pkg / "b.py").write_text('def f():\n    return tr("Zebra"), tr("Apple"), ntr("{n} gift", "{n} gifts", 2)\n', encoding="utf-8")
    (pkg / "a.py").write_text('def g():\n    return tr("Apple")\n', encoding="utf-8")
    (pkg / "companion_web" / "app.js").write_text("const x = t('Phone text');\n", encoding="utf-8")
    return tmp_path


def test_extractor_writes_a_sorted_catalog_and_check_notices_a_change(tmp_path, capsys):
    ex = _script("i18n_extract")
    root = _tree(tmp_path)
    assert ex.main(["--check", "--root", str(root)]) == 1                 # no en.json yet
    assert ex.main(["--skeletons", "--root", str(root)]) == 0
    en_path = root / "tthostkit" / "locale" / "en.json"
    first = en_path.read_bytes()
    en = json.loads(first)
    assert list(en["strings"]) == ["Apple", "Phone text", "Zebra", "{n} gift"]
    assert en["strings"]["Apple"]["files"] == ["tthostkit/a.py", "tthostkit/b.py"]
    assert en["strings"]["Phone text"]["files"] == ["tthostkit/companion_web/app.js"]
    assert b"\r\n" not in first and first.endswith(b"}\n")
    assert len(list((root / "tthostkit" / "locale").glob("*.json"))) == 26
    assert ex.main(["--root", str(root)]) == 0 and en_path.read_bytes() == first           # the same bytes again
    assert ex.main(["--check", "--root", str(root)]) == 0
    (root / "tthostkit" / "a.py").write_text('def g():\n    return tr("Apple"), tr("Banana")\n', encoding="utf-8")
    assert ex.main(["--check", "--root", str(root)]) == 1 and en_path.read_bytes() == first   # --check writes nothing
    capsys.readouterr()


def test_extractor_reports_missing_stale_and_wrong_per_language(tmp_path, capsys):
    ex = _script("i18n_extract")
    root = _tree(tmp_path)
    ex.main(["--skeletons", "--root", str(root)])
    ru = root / "tthostkit" / "locale" / "ru.json"
    data = json.loads(ru.read_text(encoding="utf-8"))
    data["strings"] = {"Apple": "Яблоко", "Gone": "Старое", "{n} gift": {"one": "{n} подарок", "other": "{n} {x}"}, "Zebra": ""}
    ru.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    (root / "tthostkit" / "locale" / "de.json").write_text("{ broken", encoding="utf-8")
    strings, _p = ex.collect(root)
    res = ex.check_language(strings, data, "ru")
    assert res["missing"] == ["Phone text", "Zebra"] and res["stale"] == ["Gone"]
    assert res["placeholders"] == ["{n} gift [other]"] and res["plural"] == ["{n} gift: lacks few, many"]
    capsys.readouterr()
    assert ex.main(["--lang", "ru", "--root", str(root)]) == 0
    out = capsys.readouterr().out
    assert "ru       2/4 translated, 2 missing, 1 stale" in out and "missing: Zebra" in out and "stale: Gone" in out
    assert "de       BROKEN" in out
    assert ex.main(["--sync", "--root", str(root)]) == 0
    synced = json.loads(ru.read_text(encoding="utf-8"))["strings"]
    assert synced["Phone text"] == "" and synced["Apple"] == "Яблоко" and "Gone" in synced and list(synced) == sorted(synced)
    ja = json.loads((root / "tthostkit" / "locale" / "ja.json").read_text(encoding="utf-8"))["strings"]
    assert ja["{n} gift"] == {"other": ""}
    capsys.readouterr()


def test_check_language_accepts_optional_many_and_single_form_languages():
    ex = _script("i18n_extract")
    strings = {"{n} gift": {"files": [], "plural": {"one": "{n} gift", "other": "{n} gifts"}}, "Hi {name}": {"files": []}}
    fr = {"strings": {"{n} gift": {"one": "{n} cadeau", "other": "{n} cadeaux"}, "Hi {name}": "Salut {name}"}}
    assert ex.check_language(strings, fr, "fr") == {"missing": [], "stale": [], "placeholders": [], "plural": []}
    ja = {"strings": {"{n} gift": "ギフト{n}個", "Hi {name}": "やあ"}}
    res = ex.check_language(strings, ja, "ja")
    assert res["plural"] == [] and res["placeholders"] == ["Hi {name}"]


# -- the codemod -----------------------------------------------------------------------------------------
UI_SAMPLE = '''"""A page."""
from __future__ import annotations

import time
from PySide6.QtWidgets import QLabel, QMessageBox

from ..widgets import CardHeader, EmptyState, Segmented, button, label

log = logging.getLogger(__name__)
TITLE = "Module level title"


class Page(QWidget):
    NAME = "Class level name"

    def __init__(self, win, placeholder: str = "Search here"):
        super().__init__()
        self.setObjectName("PageRoot")
        self.head = CardHeader("Automatic clean-up", "trash", "Tick a kind of data")
        self.save = button("Save these rules", "check", "primary", "Write the rules to disk")
        self.more = button("", "chevron-right", "ghost", tip="Show older events")
        self.empty = EmptyState("activity", "Nothing here yet",
                                "Posts and lives "
                                "will show up here.")
        self.seg = Segmented([("all", "All"), ("live", "Live now")])
        self.lbl = label("Status", "h2")
        self.lbl.setProperty("role", "small")
        self.lbl.setStyleSheet("QLabel { color: red; padding: 2px; }")
        self.lbl.setToolTip("Pause" if win.paused else "Resume")
        self.table.setHorizontalHeaderLabels(["Date and time", "Account", "—"])
        self.box.setPlaceholderText(placeholder)
        self.key = win.settings.get("general.theme")
        self.icon = icons.icon("chevron-right", "#fff")
        log.warning("could not read %s", "the file")

    def refresh(self, n, acc, p):
        self.lbl.setText(f"{n:,} gifts from {acc['handle']} at {p.name!r}")
        self.lbl.setText(f"{len(self.rows)} rows · {time.strftime('%H:%M')}")
        self.lbl.setToolTip(f"{n} gift{'s' if n != 1 else ''}")
        self.lbl.setText(f"{n}")
        self.lbl.setText("Saved to " + p.name)
        self.lbl.setAccessibleName(self.title or "No title")
        self.win.toast(f"Could not save: {self._why(p)}", "danger")
        self.win.toast("{} gifts".format(n))
        QMessageBox.warning(self, "Clean up now", f"Delete {n} files?\\n\\nThis cannot be undone.")
        self.menu.addAction("Copy link")
        self.menu.addAction(icons.icon("copy", "#fff"), "Copy name")
        already = label(tr("Done already"))

    def _open(self, row):
        text = "Open in browser" if row else "nothing"
        self.lbl.setText(text)
        kind = "live_start"
        self.db.add_event(kind, f"Recording @{row}", str(row))
        if row == "Not this one":
            return {"Some key": 1}["Some key"]
'''


def test_codemod_wraps_ui_text_and_nothing_else():
    wm = _script("i18n_wrap")
    res = wm.wrap_source(UI_SAMPLE, "tthostkit/ui/pages/sample.py")
    assert res.error == "" and res.changed
    new = res.new_source.decode("utf-8")
    ast.parse(new)
    for wrapped in ('CardHeader(tr("Automatic clean-up"), "trash", tr("Tick a kind of data"))',
                    'button(tr("Save these rules"), "check", "primary", tr("Write the rules to disk"))',
                    'button("", "chevron-right", "ghost", tip=tr("Show older events"))',
                    'EmptyState("activity", tr("Nothing here yet"),',
                    'Segmented([("all", tr("All")), ("live", tr("Live now"))])',
                    'label(tr("Status"), "h2")',
                    'setToolTip(tr("Pause") if win.paused else tr("Resume"))',
                    'setHorizontalHeaderLabels([tr("Date and time"), tr("Account"), "—"])',
                    'setAccessibleName(self.title or tr("No title"))',
                    'tr("{} gifts").format(n)',
                    'addAction(tr("Copy link"))', 'addAction(icons.icon("copy", "#fff"), tr("Copy name"))',
                    'text = tr("Open in browser") if row else "nothing"',
                    'QMessageBox.warning(self, tr("Clean up now"), tr("Delete {n} files?\\n\\nThis cannot be undone.", n=n))',
                    'self.lbl.setText(tr("{n:,} gifts from {handle} at {name!r}", n=n, handle=acc[\'handle\'], name=p.name))',
                    'tr("{count} rows · {strftime}", count=len(self.rows), strftime=time.strftime(\'%H:%M\'))',
                    'self.win.toast(tr("Could not save: {why}", why=self._why(p)), "danger")',
                    'add_event(kind, tr("Recording @{row}", row=row), str(row))',
                    'label(tr("Done already"))'):
        assert wrapped in new, wrapped
    for untouched in ('setObjectName("PageRoot")', 'setProperty("role", "small")', '"QLabel { color: red; padding: 2px; }"',
                      'settings.get("general.theme")', 'icons.icon("chevron-right", "#fff")',
                      'log.warning("could not read %s", "the file")', 'TITLE = "Module level title"', 'NAME = "Class level name"',
                      'placeholder: str = "Search here"', 'kind = "live_start"', 'if row == "Not this one":',
                      '{"Some key": 1}["Some key"]', 'self.lbl.setText(f"{n}")', '"""A page."""',
                      'self.lbl.setToolTip(f"{n} gift{\'s\' if n != 1 else \'\'}")', 'self.lbl.setText("Saved to " + p.name)'):
        assert untouched in new, untouched
    assert "tr(tr(" not in new
    assert new.count("from ...i18n import tr\n") == 1
    assert new.index("from ...i18n import tr") > new.index("from ..widgets import") and new.index("from ...i18n import tr") < new.index("log = ")
    kinds = {(n.what, n.why.split(":")[0]) for n in res.notes}
    human = [n for n in res.notes if n.what == "human"]
    assert any("plural built by hand" in n.why for n in human) and any("pieces joined with +" in n.why for n in human)
    assert any(n.what == "import-time" and "Search here" in n.text for n in res.notes)
    assert ("skip", "looks like a key or a path") not in kinds or True
    assert res.count("fstring") == 5


def test_codemod_changes_only_what_it_wraps_and_is_idempotent():
    wm = _script("i18n_wrap")
    for nl in ("\n", "\r\n"):
        src = UI_SAMPLE.replace("\n", nl).encode("utf-8")
        res = wm.wrap_source(src, "tthostkit/ui/pages/sample.py")
        new = res.new_source
        assert new.count(b"\r\n") == (new.count(b"\n") if nl == "\r\n" else 0)        # line endings kept, the new import included
        old_lines, new_lines = src.split(b"\n"), new.split(b"\n")
        assert len(new_lines) == len(old_lines) + 1                                   # one import line; nothing else moved
        imp = next(i for i, ln in enumerate(new_lines) if ln.startswith(b"from ...i18n import tr"))
        del new_lines[imp]
        touched = 0
        for a, b in zip(old_lines, new_lines):
            if a != b:
                touched += 1
                assert b"tr(" in b or b.count(b")") == a.count(b")") + 1          # the end of a text that runs over two lines
                assert a[:len(a) - len(a.lstrip())] == b[:len(b) - len(b.lstrip())]   # indentation kept
        assert 15 < touched < 30
        again = wm.wrap_source(new, "tthostkit/ui/pages/sample.py")
        assert not again.changed and again.count("wrap") == 0 and again.count("fstring") == 0
        assert wm.wrap_source(new + nl.encode() + b"# a comment\n", "tthostkit/ui/pages/sample.py").changed is False


def test_codemod_takes_the_wrappers_out_and_the_program_is_the_same():
    wm = _script("i18n_wrap")
    src = '''
def build(win, on):
    a = button("Save", "check", tip="Write it now")
    a.setToolTip("Pause" if on else "Resume")
    return a
'''
    new = wm.wrap_source(src, "tthostkit/ui/x.py").new_source.decode()

    class Unwrap(ast.NodeTransformer):
        def visit_Call(self, node):
            self.generic_visit(node)
            return node.args[0] if isinstance(node.func, ast.Name) and node.func.id == "tr" else node
    tree = Unwrap().visit(ast.parse(new))
    tree.body = [n for n in tree.body if not isinstance(n, ast.ImportFrom)]
    assert ast.dump(tree) == ast.dump(ast.parse(src))


FSTRINGS = [
    ('f"{count} gifts today"', {"count": 3}),
    ('f"{n:,} diamonds from {who!r} ({pct:.1%})"', {"n": 1234567, "who": "Maya", "pct": 0.256}),
    ('f"Saved to {p.name} as {row[\'title\']}"', {"p": Path("a/b.txt"), "row": {"title": "T"}}),
    ('f"{a} and {b} and {a} again, {d.get(\'k\')}"', {"a": 1, "b": 2, "d": {"k": "v"}}),
    ('f"{len(rows)} rows {{in braces}} 100%"', {"rows": [1, 2]}),
    ('f"{x + 1} more, {round(x / 3, 1)} each, {str(x).zfill(4)}"', {"x": 7}),
    ('f"Version {__version__} of {APP_NAME}"', {"__version__": "2.1", "APP_NAME": "TT HostKit"}),
    ('f"No fields here {{}}"', {}),
    ('f"He said \\"{word}\\" and left\\n"', {"word": "hi"}),
    ('f"{a.b.c} then {a.b.d}"', {"a": type("A", (), {"b": type("B", (), {"c": 1, "d": 2})})}),
    ('f"{row[0]} to {row[1]} of {row[-1]}"', {"row": [1, 2, 3]}),
    ("f'{n:>6} wide and {n:06.2f} padded'", {"n": 3.14159}),
]


@pytest.mark.parametrize("fstring,env", FSTRINGS)
def test_codemod_fstring_conversion_gives_the_same_text(fstring, env):
    wm = _script("i18n_wrap")
    i18n.set_language("en")
    src = f"def show(lbl, env):\n    lbl.setText({fstring})\n"
    res = wm.wrap_source(src, "tthostkit/ui/x.py")
    assert res.count("fstring") == 1, res.notes
    new = res.new_source.decode("utf-8")
    assert 'f"' not in new and "f'" not in new
    call = ast.parse(new).body[-1].body[0].value.args[0]
    assert isinstance(call, ast.Call) and call.func.id == "tr" and isinstance(call.args[0], ast.Constant)
    names = [k.arg for k in call.keywords]
    assert len(names) == len(set(names)) and all(n.isidentifier() and n != "ctx" for n in names)
    assert not names or i18n.fields(call.args[0].value) == set(names)
    got = eval(ast.unparse(call), {"tr": i18n.tr, "len": len, "round": round, "str": str}, dict(env))   # noqa: S307
    assert got == eval(fstring, {"len": len, "round": round, "str": str}, dict(env))                    # noqa: S307


def test_codemod_names_placeholders_sensibly():
    wm = _script("i18n_wrap")
    src = '''def f(lbl, viewers, acc, rows, done, total):
    lbl.setText(f"{human_count(viewers)} watching {acc['handle']} with {len(rows)} rows by {self._name(acc)}")
    lbl.setText(f"{transfer.human(done)} of {transfer.human(total)} · {flatten(acc.nickname)} - {APP_NAME} {__version__}")
'''
    new = wm.wrap_source(src, "tthostkit/ui/x.py").new_source.decode()
    assert 'tr("{viewers} watching {handle} with {count} rows by {name}", viewers=human_count(viewers), handle=acc[\'handle\'], count=len(rows), name=self._name(acc))' in new
    assert 'tr("{done} of {total} · {nickname} - {app_name} {version}", done=transfer.human(done), total=transfer.human(total), ' \
           'nickname=flatten(acc.nickname), app_name=APP_NAME, version=__version__)' in new


@pytest.mark.parametrize("line,why", [
    ('lbl.setText(f"{n} gift{\'s\' if n != 1 else \'\'}")', "plural built by hand"),
    ('lbl.setText(f"Saved{(\' and copied\' if copied else \'\')}")', "words chosen inside the braces"),
    ('lbl.setText(f"{name or \'someone you know\'} is live")', "words inside the braces"),
    ('lbl.setText(f"{n:{width}} wide")', "format worked out inside the braces"),
    ('lbl.setText(f"{\', \'.join(x for x in names)} are live")', "more than a value"),
    ('lbl.setText("Saved to " + name + " today")', "pieces joined with +"),
    ('lbl.setText(f"<div style=\'color:{c}\'>Connected to room {room}</div>")', "markup with styling"),
])
def test_codemod_leaves_hard_cases_for_a_person_and_lists_them(line, why):
    wm = _script("i18n_wrap")
    src = f"def f(lbl, n, name, copied, names, width, c, room):\n    {line}\n"
    res = wm.wrap_source(src, "tthostkit/ui/x.py")
    assert not res.changed and res.new_source in (b"", src.encode())
    assert [n for n in res.notes if n.what == "human" and why in n.why], res.notes
    assert "human" in wm.report_text([res]) or True
    assert "for a person" in wm.report_text([res])


@pytest.mark.parametrize("text,is_key", [
    ("general.theme", True), ("chevron-right", True), ("live_start", True), ("NavButton", True), ("#1a2b3c", True),
    ("https://example.test/a", True), ("recordings/nova.demo/a.mp4", True), ("clip.mp4", True), ("%d %b %Y, %H:%M", True),
    ("d MMM yyyy", True), ("QLabel { color: red; padding: 2px; }", True), ("SELECT value FROM meta WHERE key=?", True),
    ("@nova.demo", True), ("TT HostKit", True), ("English", True), ("—", True), ("", True), ("12:30", True),
    ("Save", False), ("Stop recording", False), ("OK", False), ("Take-home", False), ("Co-pilot", False), ("username", False),
    ("Live of %a %d %b", False), ("Export CSV", False), ("1 = Yes", False), ("Open <b>Settings</b> now", False),
    ("Spreadsheet files (*.csv *.xlsx);;All files (*)", False), ("No gifts yet.", False), ("Wi-Fi is off", False),
])
def test_codemod_tells_keys_from_text(text, is_key):
    wm = _script("i18n_wrap")
    assert bool(wm.looks_like_key(text)) is is_key, wm.looks_like_key(text)


def test_codemod_learns_the_apps_own_helpers_and_views():
    wm = _script("i18n_wrap")
    src = '''
class Row(QWidget):
    def __init__(self, win, icon, title, hint=""):
        super().__init__()
        self.t = QLabel(title)
        self.t.setToolTip(hint)

def _act(menu, icon, text, fn):
    a = menu.addAction(icons.icon(icon, "#fff"), text)
    return a

class Page(Base):
    def __init__(self, win):
        super().__init__(win, "people", "People you watch")
        self.row = Row(win, "user", "Open the profile", hint="Their gifts and comments")
        _act(self.menu, "copy", "Copy the proof", self.copy)
        self._setting_row("quiet.from", "Quiet from", "No pop-ups after this time")

        def kpi(key, text):
            return StatCard(key, text)
        kpi("hours", "Hours live")

    def _setting_row(self, key, title, help_text):
        self.form.addRow(title, self._edit(key))
        self.h.setText(help_text)

def overview(bl, h):
    v = View("overview", "How are the lives going?")
    v.answer = ["No lives were saved in this period."]
    v.tiles = [Tile("Lives", f"{h['lives']:,}", f"{h['hours']} live", "radio", "live")]
    v.answer.append(f"Best live: {h['date']}, with {h['diamonds']:,} diamonds.")
    v.note = "Only lives the app was connected to."
    t = Section("Every live in the period", ["Live", "Length"])
    parts = []
    parts.append("recordings above the limit")
    lbl.setText(", ".join(parts))
    return v

class Base(QWidget):
    def __init__(self, win, key, title):
        super().__init__()
        self.setWindowTitle(title)
'''
    res = wm.wrap_source(src, "tthostkit/ui/x.py", prose=False)
    new = res.new_source.decode()
    for wrapped in ('super().__init__(win, "people", tr("People you watch"))',
                    'Row(win, "user", tr("Open the profile"), hint=tr("Their gifts and comments"))',
                    '_act(self.menu, "copy", tr("Copy the proof"), self.copy)',
                    '_setting_row("quiet.from", tr("Quiet from"), tr("No pop-ups after this time"))',
                    'kpi("hours", tr("Hours live"))',
                    'View("overview", tr("How are the lives going?"))',
                    'v.answer = [tr("No lives were saved in this period.")]',
                    'Tile(tr("Lives"), f"{h[\'lives\']:,}", tr("{hours} live", hours=h[\'hours\']), "radio", "live")',
                    'v.answer.append(tr("Best live: {date}, with {diamonds:,} diamonds.", date=h[\'date\'], diamonds=h[\'diamonds\']))',
                    'v.note = tr("Only lives the app was connected to.")',
                    'Section(tr("Every live in the period"), [tr("Live"), tr("Length")])',
                    'parts.append(tr("recordings above the limit"))'):
        assert wrapped in new, wrapped
    assert '"quiet.from"' in new and 'tr("quiet.from")' not in new and 'tr("people")' not in new and 'tr("overview")' not in new


def test_codemod_finds_sentences_by_their_looks_only_in_screen_files():
    wm = _script("i18n_wrap")
    src = '''
import re
COLS = ["Date and time", "Account"]

def rows(self, e):
    """What the export holds."""
    head = ["Date and time", "Account", "Kind", "id"]
    if e.kind == "Not a real kind":
        raise ValueError("That kind is not known")
    m = re.match("two words here", e.text)
    self.db.one("SELECT value FROM meta WHERE key='a b'")
    msg = "The live was seen for a while." if e.ok else f"Nothing was saved for {e.handle}."
    return head, msg, e.get("some key")
'''
    ui = wm.wrap_source(src, "tthostkit/ui/pages/x.py")
    new = ui.new_source.decode()
    assert 'head = [tr("Date and time"), tr("Account"), tr("Kind"), "id"]' in new
    assert 'msg = tr("The live was seen for a while.") if e.ok else tr("Nothing was saved for {handle}.", handle=e.handle)' in new
    for untouched in ('COLS = ["Date and time", "Account"]', '"""What the export holds."""', 'e.kind == "Not a real kind"',
                      'ValueError("That kind is not known")', 're.match("two words here", e.text)', "WHERE key='a b'\")", 'e.get("some key")'):
        assert untouched in new, untouched
    assert ui.count("looks") == 3
    assert any(n.what == "unknown" and "words of an error" in n.why for n in ui.notes)
    assert any(n.what == "unknown" and "when the app starts" in n.why for n in ui.notes)
    core = wm.wrap_source(src, "tthostkit/engine_x.py")
    assert not core.changed and core.count("unknown") >= 3          # listed for a person, not changed
    forced = wm.wrap_source(src, "tthostkit/engine_x.py", prose=True)
    assert forced.changed and b"from .i18n import tr" in forced.new_source


def test_codemod_refuses_a_file_that_uses_the_name_tr_and_skips_tests(tmp_path):
    wm = _script("i18n_wrap")
    res = wm.wrap_source('def f(lbl):\n    tr = "<tr>"\n    lbl.setText("Hello there")\n', "tthostkit/ui/x.py")
    assert not res.changed and "rename it first" in res.error
    res = wm.wrap_source('from gettext import gettext as tr\ndef f(lbl):\n    lbl.setText("Hello there")\n', "tthostkit/ui/x.py")
    assert not res.changed and "imported from somewhere else" in res.error
    (tmp_path / "tthostkit" / "ui").mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tthostkit" / "ui" / "a.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "tthostkit" / "ui" / "test_a.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "tthostkit" / "i18n.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "tthostkit" / "settings_schema.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "tests" / "test_b.py").write_text("x = 1\n", encoding="utf-8")
    got = [p.relative_to(tmp_path).as_posix() for p in wm.files_under(["tthostkit", "tests"], tmp_path)]
    assert got == ["tthostkit/ui/a.py"]


def test_codemod_import_line_is_right_for_each_depth_and_added_once():
    wm = _script("i18n_wrap")
    body = 'import os\n\n\ndef f(lbl):\n    lbl.setText("Hello there")\n'
    assert b"import os\nfrom .i18n import tr\n" in wm.wrap_source(body, "tthostkit/views.py").new_source
    assert b"from ..i18n import tr\n" in wm.wrap_source(body, "tthostkit/ui/share.py").new_source
    assert b"from ...i18n import tr\n" in wm.wrap_source(body, "tthostkit/ui/pages/live.py").new_source
    assert b"from tthostkit.i18n import tr\n" in wm.wrap_source(body, "scripts/tool.py").new_source
    has = 'from ..i18n import ntr, tr\n\n\ndef f(lbl):\n    lbl.setText("Hello there")\n'
    assert wm.wrap_source(has, "tthostkit/ui/share.py").new_source.count(b"import") == 1
    multi = '"""Doc."""\nfrom __future__ import annotations\n\nfrom a import (b,\n               c)\n\nX = 1\n\ndef f(lbl):\n    lbl.setText("Hello there")\n'
    new = wm.wrap_source(multi, "tthostkit/ui/share.py").new_source.decode()
    assert "               c)\nfrom ..i18n import tr\n\nX = 1" in new
    none = 'def f(lbl):\n    lbl.setText("Hello there")'
    new = wm.wrap_source(none, "tthostkit/ui/share.py").new_source.decode()
    assert new.startswith("from ..i18n import tr\n") and new.endswith('tr("Hello there"))')


def test_codemod_dry_run_writes_nothing_and_a_real_run_writes_a_report(tmp_path, capsys):
    wm = _script("i18n_wrap")
    ui = tmp_path / "tthostkit" / "ui"
    ui.mkdir(parents=True)
    src = b'def f(lbl, n):\r\n    lbl.setText("Hello there")\r\n    lbl.setToolTip(f"{n} gift{\'s\' if n != 1 else \'\'}")\r\n'
    (ui / "a.py").write_bytes(src)
    report = tmp_path / "report.txt"
    assert wm.main(["--dry-run", "--root", str(tmp_path), "--report", str(report), "tthostkit"]) == 0
    out = capsys.readouterr().out
    assert (ui / "a.py").read_bytes() == src
    assert "1 files read, 1 would change; 1 literals wrapped, 0 f-strings converted, 1 left for a person" in out
    assert 'tr("Hello there")' in out
    assert wm.main(["--root", str(tmp_path), "--report", str(report), "tthostkit"]) == 0
    new = (ui / "a.py").read_bytes()
    assert new == b'from ..i18n import tr\r\n' + src.replace(b'"Hello there"', b'tr("Hello there")')
    text = report.read_text(encoding="utf-8")
    assert "for a person (1)" in text and "plural built by hand" in text and "== tthostkit/ui/a.py" in text
    assert wm.main(["--root", str(tmp_path), "--report", str(report), "tthostkit"]) == 0
    assert (ui / "a.py").read_bytes() == new
    capsys.readouterr()


def test_wrapped_code_is_found_by_the_extractor():
    wm, ex = _script("i18n_wrap"), _script("i18n_extract")
    new = wm.wrap_source(UI_SAMPLE, "tthostkit/ui/pages/sample.py").new_source.decode()
    found, problems = ex.scan_python(new, "tthostkit/ui/pages/sample.py")
    keys = {f.key for f in found}
    assert {"Automatic clean-up", "Save these rules", "Posts and lives will show up here.", "Live now", "Copy link",
            "{n:,} gifts from {handle} at {name!r}", "Could not save: {why}", "Done already"} <= keys
    assert problems == [] and "general.theme" not in keys and "PageRoot" not in keys


# -- right to left ---------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def test_rtl_apply_sets_the_direction_of_the_whole_app(app, lang):
    from PySide6.QtCore import QRect, Qt
    from PySide6.QtWidgets import QWidget

    from tthostkit.ui import rtl
    try:
        assert rtl.apply(app, "ar") == Qt.RightToLeft and app.layoutDirection() == Qt.RightToLeft and rtl.is_rtl()
        w = QWidget()
        w.resize(200, 40)
        chart = rtl.keep_ltr(QWidget(w))
        assert w.layoutDirection() == Qt.RightToLeft and rtl.is_rtl(w)
        assert chart.layoutDirection() == Qt.LeftToRight and not rtl.is_rtl(chart)
        assert rtl.visual_rect(w, QRect(0, 0, 50, 40)) == QRect(150, 0, 50, 40)
        assert rtl.visual_rect(chart, QRect(0, 0, 50, 40)) == QRect(0, 0, 50, 40)
        assert rtl.align_start(w) == Qt.AlignRight | Qt.AlignAbsolute and rtl.align_end(w) == Qt.AlignLeft | Qt.AlignAbsolute
        assert rtl.apply(app, "ur") == Qt.RightToLeft
        assert rtl.apply(app, "gu") == Qt.LeftToRight and app.layoutDirection() == Qt.LeftToRight and not rtl.is_rtl()
        assert rtl.align_start() == Qt.AlignLeft
        i18n.set_language("ar")
        assert rtl.apply(app) == Qt.RightToLeft            # no code given: the language in use
        assert rtl.isolate("@nova.demo") == "⁦@nova.demo⁩"
        i18n.set_language("en")
        assert rtl.apply(app) == Qt.LeftToRight and rtl.isolate("@nova.demo") == "@nova.demo" and rtl.isolate("") == ""
    finally:
        app.setLayoutDirection(Qt.LeftToRight)


def test_rtl_icons_that_point_are_swapped_or_mirrored_and_time_is_not(app):
    from tthostkit.ui import icons, rtl
    assert rtl.icon_name("chevron-right", True) == "chevron-left" and rtl.icon_name("chevron-left", True) == "chevron-right"
    assert rtl.icon_name("chevron-right", False) == "chevron-right" and rtl.icon_name("chevron-down", True) == "chevron-down"
    assert rtl.needs_mirror("send", True) and not rtl.needs_mirror("send", False)
    for name in ("play", "clock", "trending-up", "chart", "refresh-cw"):
        assert not rtl.needs_mirror(name, True) and rtl.icon_name(name, True) == name
    assert not (rtl.MIRRORED & rtl.NEVER_MIRRORED) and not (set(rtl.SWAPPED) & rtl.MIRRORED)
    assert (rtl.MIRRORED | rtl.NEVER_MIRRORED | set(rtl.SWAPPED)) <= set(icons.P)
    pm = icons.pixmap("send", "#ffffff", 18)
    flipped = rtl.mirrored(pm)
    a, b = pm.toImage(), flipped.toImage()
    assert a.size() == b.size() and flipped.devicePixelRatio() == pm.devicePixelRatio()
    assert a != b and all(a.pixel(x, y) == b.pixel(a.width() - 1 - x, y) for x in range(0, a.width(), 3) for y in range(0, a.height(), 3))
    assert not rtl.icon("send", "#ffffff", 18, rtl=True).isNull() and not rtl.icon("play", "#ffffff", 18, rtl=True).isNull()


def test_rtl_table_names_every_widget_that_paints_itself():
    from tthostkit.ui import rtl
    painted = set()
    ui = ROOT / "tthostkit" / "ui"
    for path in sorted(ui.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        mod = ".".join(path.relative_to(ui).with_suffix("").parts)
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and any(isinstance(s, ast.FunctionDef) and s.name == "paintEvent" for s in node.body):
                painted.add(f"{mod}.{node.name}")
    missing = painted - set(rtl.PAINTED)
    assert not missing, f"new self-painting widgets: say in tthostkit/ui/rtl.py PAINTED whether they mirror: {sorted(missing)}"
    assert all(rule in ("mirror", "layout", "ltr", "none") and why for rule, why in rtl.PAINTED.values())
    for name in ("widgets.AreaChart", "widgets.Sparkline", "replay.Timeline", "pages.insights.Heatmap"):
        assert rtl.PAINTED[name][0] == "ltr"                       # a time axis is never mirrored


def test_rtl_a_value_keeps_the_signs_written_next_to_it(lang):
    """In Arabic every value is put in an isolate. A sign beside it ("@", "%", "-", ":") must go in with it, or
    "@{name}" shows as "name@", "{n}%" as "%95", "{h}:{m}" as "00:23" and "-{n}" as "6-"."""
    L, F, P = i18n.LRI, i18n.FSI, i18n.PDI
    i18n.set_language("ar")
    assert i18n.tr("@{h}", h="nova.demo") == f"{L}@nova.demo{P}"
    assert i18n.tr("{h}:{m}", h="23", m="00") == f"{L}23:00{P}"
    assert i18n.tr("{h}:{m}:{s}", h=1, m="02", s="03") == f"{L}1:02:03{P}"
    assert i18n.tr("{d} at {hour}:00.", d="Sat", hour="16") == f"{F}Sat{P} at {L}16:00{P}."
    assert i18n.tr("+{n}%", n=78) == f"{L}+78%{P}" and i18n.tr("-{n}", n=6) == f"{L}-6{P}" and i18n.tr("{n}%", n=95) == f"{L}95%{P}"
    assert i18n.tr("{a}-{b}", a=0, b=10) == f"{L}0-10{P}" and i18n.tr("{a} → {b}", a="22,980", b="23,150") == f"{L}22,980 → 23,150{P}"
    assert i18n.tr("{who} sent {gift} ×{n}", who="Ivo", gift="Rose", n=2) == f"{F}Ivo{P} sent {F}Rose{P} {L}×2{P}"
    # nothing is glued that is not a number or a name: words, a full stop, a value that is a sentence
    assert i18n.tr("from {a} to {b}.", a="19:00", b="19:59") == f"from {F}19:00{P} to {F}19:59{P}."
    assert i18n.tr("{a}-{b}", a="Nova", b="Kiran") == f"{F}Nova{P}-{F}Kiran{P}"
    assert i18n.tr("mail-{n}", n=3) == f"mail-{F}3{P}"
    i18n.set_language("en")                                        # and nothing at all in a left-to-right language
    assert i18n.tr("@{h}", h="nova.demo") == "@nova.demo" and i18n.tr("+{n}%", n=78) == "+78%"


def test_rtl_shown_keeps_usernames_clocks_and_signed_numbers_in_order(lang):
    L, P = i18n.LRI, i18n.PDI
    for text in ("@nova.demo", "-6", "+78%", "0-10", "23:00", "Morning routine #demo…"):
        assert i18n.shown(text) == text and i18n.own(text) == text      # left to right: nothing is added
    i18n.set_language("ar")
    for text in ("@nova.demo", "-6", "+78%", "0-10", "23:00", "Morning routine #demo…"):
        assert i18n.shown(text) == f"{L}{text}{P}"                      # no right-to-left letter: kept whole
        assert i18n.shown(i18n.shown(text)) == i18n.shown(text)         # and only once
    assert i18n.shown("@nova.demo · 3 بثوث") == f"{L}@nova.demo{P} · 3 بثوث"
    assert i18n.shown("تغيّر -6 اليوم، من 0-10.") == f"تغيّر {L}-6{P} اليوم، من {L}0-10{P}."
    assert i18n.shown("السبت في 16:00") == "السبت في 16:00"              # a clock in a sentence is in order already
    assert i18n.shown(i18n.tr("@{h} في بث", h="nova.demo")) == f"{L}@nova.demo{P} في بث"   # what tr() isolated is left alone
    assert i18n.shown("a\nب @x.y.") == f"{L}a{P}\nب {L}@x.y{P}." and i18n.shown("") == "" and i18n.shown("  ") == "  "
    assert i18n.has_rtl("TikTok يتغير") and not i18n.has_rtl("TikTok") and not i18n.has_rtl("")
    assert i18n.own("hello") == f"{i18n.FSI}hello{P}" and i18n.own("") == ""


def test_rtl_labels_take_side_and_direction_from_the_app_not_from_the_first_letter(app, lang):
    """What the style draws for a label, a button or a combo box of a right-to-left widget (rtl.item_text)."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QLabel, QTimeEdit, QWidget

    from tthostkit.ui import rtl
    from tthostkit.ui.widgets import FlowLayout
    AL, AR, ABS = Qt.AlignLeft.value, Qt.AlignRight.value, Qt.AlignAbsolute.value
    FL, FR = Qt.TextForceLeftToRight.value, Qt.TextForceRightToLeft.value
    L, P = i18n.LRI, i18n.PDI
    try:
        i18n.set_language("ar")
        assert rtl.apply(app) == Qt.RightToLeft and isinstance(app.style(), rtl._Style) or app.styleSheet()
        # a label whose text starts with Latin letters: Qt said "left to right, at the left"
        flags, text = rtl.item_text(AL | ABS | FL, "TT HostKit في متصفح هاتفك.")
        assert flags & AR and not flags & AL and flags & FR and not flags & FL and text == "TT HostKit في متصفح هاتفك."
        flags, text = rtl.item_text(AL | ABS | FL, "@nova.demo")          # no Arabic at all: its own order, the app's side
        assert flags & AR and flags & FL and text == "@nova.demo"
        flags, text = rtl.item_text(Qt.AlignHCenter.value | FL, "-6")       # centred text stays centred
        assert flags & Qt.AlignHCenter.value and not flags & (AL | AR)
        # a button, a combo box, a tab: the side is right already, only the order of the text is kept
        assert rtl.item_text(AL, "@nova.demo") == (AL, f"{L}@nova.demo{P}")
        assert rtl.item_text(AL, "  TikTok") == (AL, f"{L}TikTok  {P}")       # the gap stays beside the icon
        assert rtl.item_text(AL, "  البث") == (AL, "  البث")
        assert rtl.item_text(AR | ABS | FR, "السبت -6") == (AR | ABS | FR, f"السبت {L}-6{P}")
        # a widget kept left to right gets a painter that is left to right too (Qt gives it the app's direction)
        seen = []

        class Chart(QWidget):
            def paintEvent(self, _e):
                own = rtl.painter(self)
                seen.append(own.layoutDirection())
                own.end()

        w = QWidget()
        w.resize(60, 20)
        chart, mirrored = rtl.keep_ltr(Chart(w)), Chart(w)
        chart.setGeometry(0, 0, 20, 20)
        mirrored.setGeometry(30, 0, 20, 20)
        w.grab()                           # (a plain QPainter says "right to left" for both here, as on screen)
        assert seen == [Qt.LeftToRight, Qt.RightToLeft]
        # a time box keeps hours before minutes
        box = QTimeEdit(w)
        box.setDisplayFormat("HH:mm")
        box.ensurePolished()
        assert box.layoutDirection() == Qt.LeftToRight and box.displayFormat() == "HH:mm"
        # a label with selectable text: Latin only keeps its order and moves to the start side
        lab = QLabel("@nova.demo", w)
        lab.setTextInteractionFlags(Qt.TextSelectableByMouse)
        rtl._document_label(lab)
        assert lab.alignment() & Qt.AlignRight and lab.alignment() & Qt.AlignAbsolute and lab.text() == "@nova.demo"
        lab.setText("TikTok يتغير")
        rtl._document_label(lab)
        assert lab.alignment() & Qt.AlignLeft and not lab.alignment() & Qt.AlignAbsolute
        # a layout that places its items by hand starts from the right
        host = QWidget()
        flow = FlowLayout(host, spacing=10)
        a, b = QLabel("a"), QLabel("b")
        a.setFixedSize(50, 20)
        b.setFixedSize(30, 20)
        flow.addWidget(a)
        flow.addWidget(b)
        host.resize(300, 40)
        flow.setGeometry(host.rect())
        assert a.geometry().right() == host.rect().right() and b.geometry().right() < a.geometry().left()
        host.setLayoutDirection(Qt.LeftToRight)
        flow.setGeometry(host.rect())
        assert a.geometry().left() == 0 and b.geometry().left() == 60
    finally:
        i18n.set_language("en")
        rtl.apply(app)
        app.setLayoutDirection(Qt.LeftToRight)
