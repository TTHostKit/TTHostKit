"""The app in other languages. Qt-free, standard library only.

The English text is the key:

    tr("Stop recording")                          -> the text in the language in use, or the English
    tr("Saved to {folder}", folder=name)          -> placeholders are filled after the text is translated
    tr("Live", ctx="menu")                        -> the same English word, translated differently per place
    ntr("{n} gift", "{n} gifts", count)           -> the right plural form for the language
    N_("All time")                                -> marks a text in a table of data; translate it with tr() when shown

Translations live in one JSON file per language in ``tthostkit/locale/<code>.json``:

    {"meta": {...}, "strings": {"English text": "translation" | {"one": "…", "other": "…"}}}

A file is read the first time its language is used, is only ever read as data, and a file that is broken or
missing leaves the app in English. A translation whose placeholders do not fit the English text is not used
(English is shown instead and the fault is logged once), so a bad translation can never stop the app.

``qps`` is a made-up language for testing: every text that went through tr() comes back as
"[!! Ŧęẋŧ !!]", about 40% longer. Text still in plain English in a screenshot is text nobody wrapped."""
from __future__ import annotations

import json
import logging
import math
import re
import string
import threading
import time
from pathlib import Path
from typing import Any, Callable, NamedTuple

log = logging.getLogger("tthostkit.i18n")

LOCALE_DIR = Path(__file__).resolve().parent / "locale"
CTX_SEP = "␟"          # "␟" between a text and its context in a catalog key: "Live␟menu"
PSEUDO = "qps"
SOURCE = "en"


class Language(NamedTuple):
    code: str
    native: str              # the name in its own script
    english: str             # the name in English
    rtl: bool = False

    @property
    def label(self) -> str:
        """What the picker shows: the name in its own script, then the English name."""
        return self.native if self.native == self.english else f"{self.native} · {self.english}"


_ALL = [
    Language("ar", "العربية", "Arabic", True),
    Language("bn", "বাংলা", "Bengali"),
    Language("de", "Deutsch", "German"),
    Language("en", "English", "English"),
    Language("es", "Español", "Spanish"),
    Language("fil", "Filipino", "Filipino"),
    Language("fr", "Français", "French"),
    Language("gu", "ગુજરાતી", "Gujarati"),
    Language("hi", "हिन्दी", "Hindi"),
    Language("id", "Bahasa Indonesia", "Indonesian"),
    Language("it", "Italiano", "Italian"),
    Language("ja", "日本語", "Japanese"),
    Language("ko", "한국어", "Korean"),
    Language("ms", "Bahasa Melayu", "Malay"),
    Language("ne", "नेपाली", "Nepali"),
    Language("nl", "Nederlands", "Dutch"),
    Language("pl", "Polski", "Polish"),
    Language("pt", "Português", "Portuguese"),
    Language("ru", "Русский", "Russian"),
    Language("th", "ไทย", "Thai"),
    Language("tr", "Türkçe", "Turkish"),
    Language("uk", "Українська", "Ukrainian"),
    Language("ur", "اردو", "Urdu", True),
    Language("vi", "Tiếng Việt", "Vietnamese"),
    Language("zh-Hans", "简体中文", "Chinese (Simplified)"),
    Language("zh-Hant", "繁體中文", "Chinese (Traditional)"),
]
LANGUAGES: dict[str, Language] = {l.code: l for l in _ALL}
PINNED = ("en", "gu", "ne")   # shown first in the picker, then again in their alphabetical place
_PSEUDO_LANG = Language(PSEUDO, "[!! Pseudo !!]", "Pseudo (testing)")


def languages(pseudo: bool = False) -> list[Language | None]:
    """Every language in the order the picker shows them: English, Gujarati and Nepali first, then ``None``
    (draw a separator there), then every language by its English name, the first three included again.
    ``pseudo=True`` adds the testing language at the very end, after a second ``None``."""
    out: list[Language | None] = [LANGUAGES[c] for c in PINNED]
    out.append(None)
    out += sorted(_ALL, key=lambda l: l.english.casefold())
    if pseudo:
        out += [None, _PSEUDO_LANG]
    return out


def info(code: str) -> Language:
    """The language a code names (the code is tidied first); English when it names none."""
    code = normalize(code)
    return _PSEUDO_LANG if code == PSEUDO else LANGUAGES[code]


def normalize(code: str | None) -> str:
    """A code as the catalogs name it: "gu_IN" -> "gu", "zh-TW" -> "zh-Hant", "tl" -> "fil", unknown -> "en"."""
    c = (code or "").strip().replace("_", "-").split(".")[0].split("@")[0]
    if not c:
        return SOURCE
    low = c.lower()
    if low == PSEUDO:
        return PSEUDO
    for known in LANGUAGES:
        if known.lower() == low:
            return known
    parts = low.split("-")
    if parts[0] == "zh":
        trad = any(p in ("hant", "tw", "hk", "mo") for p in parts[1:])
        return "zh-Hant" if trad else "zh-Hans"
    if parts[0] in ("tl", "fil"):
        return "fil"
    if parts[0] in ("in",):
        return "id"
    return parts[0] if parts[0] in LANGUAGES else SOURCE


def guess_language(*system_names: str | None) -> str:
    """The first of the given system language names (as an operating system reports them, "gu_IN", "pt-BR"…)
    that is a language the app has; English when none is. For the first-run screen: offer it, do not force it."""
    for name in system_names:
        if name and normalize(name) != SOURCE:
            return normalize(name)
        if name and name.strip().lower().replace("_", "-").split("-")[0] == "en":
            return SOURCE
    return SOURCE


def is_rtl(code: str | None = None) -> bool:
    """Whether the language (the one in use when none is given) is written right to left: Arabic and Urdu."""
    code = _lang if code is None else normalize(code)
    return code in LANGUAGES and LANGUAGES[code].rtl


# -- the language in use ---------------------------------------------------------------------------------
_lang = SOURCE
_lock = threading.RLock()
_catalogs: dict[str, "Catalog"] = {}
_listeners: list[Callable[[str], Any]] = []
_logged: set[tuple] = set()


def _log_once(key: tuple, msg: str, *args) -> None:
    with _lock:
        if key in _logged:
            return
        _logged.add(key)
    log.warning(msg, *args)


def language() -> str:
    """The code of the language in use."""
    return _lang


def set_language(code: str | None) -> str:
    """Use this language from now on (the code is tidied; an unknown one means English). Everyone who asked
    with on_change() is told when the language really changed. Returns the code now in use."""
    global _lang
    new = normalize(code)
    with _lock:
        changed = new != _lang
        _lang = new
        heard = list(_listeners)
    if changed:
        for fn in heard:
            try:
                fn(new)
            except Exception:  # noqa: BLE001 - one screen failing to redraw must not stop the others
                log.exception("a language-change listener failed")
    return new


def on_change(callback: Callable[[str], Any]) -> Callable[[], None]:
    """Call ``callback(code)`` every time the language changes. Returns a function that stops the calls."""
    with _lock:
        _listeners.append(callback)

    def stop() -> None:
        with _lock:
            if callback in _listeners:
                _listeners.remove(callback)
    return stop


def reload() -> None:
    """Forget every catalog read so far (they are read again when next needed) and what was logged."""
    with _lock:
        _catalogs.clear()
        _logged.clear()


# -- catalogs --------------------------------------------------------------------------------------------
class Catalog:
    """One language's translations, as read from its file. Empty when the file is missing or broken."""

    def __init__(self, code: str, strings: dict | None = None, meta: dict | None = None, ok: bool = True):
        self.code = code
        self.strings: dict[str, Any] = strings or {}
        self.meta: dict[str, Any] = meta or {}
        self.ok = ok

    @classmethod
    def read(cls, code: str, folder: Path | None = None) -> "Catalog":
        path = (folder or LOCALE_DIR) / f"{code}.json"
        try:
            with open(path, encoding="utf-8-sig") as f:
                data = json.load(f)
            if not isinstance(data, dict) or not isinstance(data.get("strings", {}), dict):
                raise ValueError("not a catalog: no \"strings\" object")
            meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
            return cls(code, data.get("strings") or {}, meta)
        except FileNotFoundError:
            _log_once(("missing", code), "no translations for %s (%s is not there): showing English", code, path.name)
        except (OSError, ValueError, RecursionError) as e:
            _log_once(("broken", code), "the translations for %s could not be read (%s): showing English", code, e)
        return cls(code, ok=False)


def catalog(code: str | None = None) -> Catalog:
    """The catalog of a language (the one in use when none is given), read once and remembered."""
    code = _lang if code is None else normalize(code)
    with _lock:
        cat = _catalogs.get(code)
        if cat is None:
            cat = Catalog(code) if code in (SOURCE, PSEUDO) else Catalog.read(code)
            _catalogs[code] = cat
        return cat


def has_translations(code: str | None = None) -> bool:
    """Whether the language has any translated text at all (English always has; the testing language too).
    A language whose file is still empty is not offered as the automatic choice."""
    code = _lang if code is None else normalize(code)
    if code in (SOURCE, PSEUDO):
        return True
    return any(v for v in catalog(code).strings.values())


def key_of(text: str, ctx: str = "") -> str:
    """The key a text has in a catalog: the text, or "text␟context"."""
    return f"{text}{CTX_SEP}{ctx}" if ctx else text


# -- placeholders ----------------------------------------------------------------------------------------
_formatter = string.Formatter()


def fields(text: str) -> set[str] | None:
    """The names of the {placeholders} in a text ("" and digits for positional ones); None when the braces
    do not parse at all."""
    try:
        return {str(name).split(".")[0].split("[")[0] for _lit, name, _spec, _conv in _formatter.parse(text) if name is not None}
    except ValueError:
        return None


class _Missing(dict):
    def __missing__(self, key):  # an English text asking for a value nobody passed shows the name, never raises
        return "{" + str(key) + "}"


FSI, LRI, PDI = chr(0x2068), chr(0x2066), chr(0x2069)   # first-strong isolate, left-to-right isolate, end of isolate


class _Isolating(string.Formatter):
    """Fills a text for a right-to-left language: every value is put in a bidi isolate, so a @username, a
    number, a path or a date keeps its own letters in order and does not reorder the sentence around it."""

    def format_field(self, value, spec):
        out = super().format_field(value, spec)
        return f"{FSI}{out}{PDI}" if out else out


_isolating = _Isolating()


def isolate(text: str) -> str:
    """A piece of left-to-right text (a @username, a link, a path) made safe to join to right-to-left text by
    hand. Values given to tr() are isolated already. Unchanged when the language is left to right."""
    return f"{LRI}{text}{PDI}" if text and is_rtl() else text


def own(text: str) -> str:
    """A piece of text somebody else wrote (a comment, a name, a title), in whatever language, made safe to put
    in a right-to-left line: it keeps its own direction and does not reorder the line around it. Values given
    to tr() are treated so already. Unchanged when the language is left to right."""
    return f"{FSI}{text}{PDI}" if text and is_rtl() else text


# A value in its isolate is cut off from the signs written next to it: "@{name}" would show as "name@", "{n}%"
# as "%95", "{h}:{m}" as "00:23" and "-{n}" as "6-". _glue() takes those signs into the isolate, so the piece
# reads as it does in every other language.
_IN = f"[^{LRI}-{PDI}]"                                    # anything but the four isolate marks
_NUM = "[-+−±]?[0-9][0-9.,:/  ]*[KMBkmb]?%?"
_ISO_NUM = f"[{FSI}{LRI}]({_NUM}){PDI}"
_GLUE_JOIN = re.compile(f"{_ISO_NUM}([:/×x.\\-–—]| ?[-–—→] ?){_ISO_NUM}")
_GLUE_TAIL = re.compile(f"[{FSI}{LRI}]({_NUM}){PDI}((?:[:.][0-9]+)+)(?![0-9A-Za-z])")      # "{hour}:00"
_GLUE_HEAD = re.compile(f"(?<![0-9A-Za-z])((?:[0-9]+[:.])+)[{FSI}{LRI}]({_NUM}){PDI}")      # "0:{minutes}"
_GLUE_NAME = re.compile(f"([@#])[{FSI}{LRI}]([A-Za-z0-9_][A-Za-z0-9_.\\-]*){PDI}")
_GLUE_SIGN = re.compile(f"(?<![0-9A-Za-z{PDI}])([-+−±~≈$€£×#])[{FSI}{LRI}]({_NUM}){PDI}")
_GLUE_UNIT = re.compile(f"[{FSI}{LRI}]({_NUM}){PDI}(%|×|x(?![A-Za-z])|\\+(?![0-9{LRI}{FSI}]))")
_RTL_CHAR = re.compile("[֐-ࣿיִ-﷿ﹰ-ﻼ]")
_ISOLATED = re.compile(f"([{LRI}-{FSI}]{_IN}*{PDI})")
_N = "[0-9](?:[0-9.,:]*[0-9])?"                           # a number or a clock, ending in a digit
_BARE = re.compile("(?<![0-9A-Za-z_@.])(@[A-Za-z0-9_][A-Za-z0-9_.]*[A-Za-z0-9_]|@[A-Za-z0-9_]"
                   f"|{_N}(?: ?[-–→] ?{_N})+%?"
                   f"|[-+−±]{_N}%?)")


def _glue(text: str) -> str:
    if PDI not in text:
        return text
    n = 1
    while n:                                               # hours:minutes:seconds takes two turns
        text, n = _GLUE_JOIN.subn(lambda m: f"{LRI}{m.group(1)}{m.group(2)}{m.group(3)}{PDI}", text)
    text = _GLUE_TAIL.sub(lambda m: f"{LRI}{m.group(1)}{m.group(2)}{PDI}", text)
    text = _GLUE_HEAD.sub(lambda m: f"{LRI}{m.group(1)}{m.group(2)}{PDI}", text)
    text = _GLUE_NAME.sub(lambda m: f"{LRI}{m.group(1)}{m.group(2)}{PDI}", text)
    text = _GLUE_SIGN.sub(lambda m: f"{LRI}{m.group(1)}{m.group(2)}{PDI}", text)
    return _GLUE_UNIT.sub(lambda m: f"{LRI}{m.group(1)}{m.group(2)}{PDI}", text)


def has_rtl(text: str) -> bool:
    """Whether the text holds a letter of a right-to-left script (Arabic, Urdu, Hebrew)."""
    return bool(text) and _RTL_CHAR.search(text) is not None


def shown(text: str) -> str:
    """The text as a right-to-left screen must be given it, for DRAWING only (never for the clipboard, a file or
    the database): a text with no right-to-left letter (a @username, a clock, "-6", "+78%", an English title)
    is kept whole and in order; in a mixed text the bare @usernames, signed numbers and ranges ("0-10") are.
    It adds marks that cannot be seen. Unchanged when the language is left to right."""
    if not text or not is_rtl():
        return text
    if "\n" in text:
        return "\n".join(shown(line) for line in text.split("\n"))
    if not has_rtl(text):
        whole = text.startswith(LRI) and text.endswith(PDI) and text.count(PDI) == 1
        return text if whole or text.isspace() else f"{LRI}{text}{PDI}"
    parts = _ISOLATED.split(text)                           # what is in an isolate already is left alone
    return "".join(p if i % 2 else _BARE.sub(lambda m: f"{LRI}{m.group(1)}{PDI}", p) for i, p in enumerate(parts))


def _fill(text: str, values: dict) -> str | None:
    try:
        if _lang in LANGUAGES and LANGUAGES[_lang].rtl:
            return _glue(_isolating.vformat(text, (), values))
        return text.format_map(values)
    except Exception:  # noqa: BLE001 - KeyError, IndexError, ValueError, a bad format code for the value...
        return None


def _fill_source(text: str, values: dict) -> str:
    out = _fill(text, values)
    if out is None:
        out = _fill(text, _Missing(values))
    return text if out is None else out


def _render(source: str, translated: str | None, values: dict, loose: bool = False) -> str:
    """The translated text with its values filled in, or the English one when the translation cannot be used.
    ``loose`` allows a translation to leave a placeholder out (a plural form may say "one gift")."""
    if not values:                       # nothing to fill: braces in the text are just braces
        return source if translated is None else translated
    if translated is not None and translated != source:
        want, got = fields(source), fields(translated)
        fits = got is not None and want is not None and (got <= want if loose else got == want)
        out = _fill(translated, values) if fits else None
        if out is not None:
            return out
        _log_once(("placeholders", _lang, source), "the %s translation of %r does not fit its placeholders: showing English",
                  _lang, source)
    return _fill_source(source, values)


# -- the pseudo language ---------------------------------------------------------------------------------
_PRINTF = re.compile(r"%(?:\([A-Za-z_]\w*\))?[0-9.]*[sdrif]|%%")
_ACCENTS = str.maketrans("AaBbCcDdEeFfGgHhIiJjKkLlNnOoPpRrSsTtUuWwYyZz",
                         "ÅåƁƀÇçÐðÉéƑƒĜĝĤĥÎîĴĵĶķĻļÑñÖöÞþŔŕŠšŦŧÛûŴŵÝýŽž")


def pseudo(text: str) -> str:
    """The text as the testing language shows it: accented letters, about 40% longer, in "[!! … !!]".
    {placeholders}, <tags>, &entities; and %codes are left as they are, so the text still works."""
    out: list[str] = []
    letters = 0
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        end = -1
        if ch == "{":
            if text[i:i + 2] == "{{":
                out.append("{{")
                i += 2
                continue
            end = text.find("}", i)
        elif ch == "}" and text[i:i + 2] == "}}":
            out.append("}}")
            i += 2
            continue
        elif ch == "<" and i + 1 < n and (text[i + 1].isalpha() or text[i + 1] == "/"):
            end = text.find(">", i)
        elif ch == "&" and i + 1 < n and (text[i + 1].isalnum() or text[i + 1] == "#"):
            end = text.find(";", i, i + 10)
        elif ch == "%" and i + 1 < n:
            m = _PRINTF.match(text, i)
            end = m.end() - 1 if m else -1
        if end >= 0:
            out.append(text[i:end + 1])
            i = end + 1
            continue
        out.append(ch.translate(_ACCENTS))
        letters += ch.isalpha()
        i += 1
    body = "".join(out)
    pad = "~" * math.ceil(letters * 0.4)
    if pad:
        stripped = body.rstrip("\n")
        body = stripped + ("" if stripped.endswith(" ") else " ") + pad + body[len(stripped):]
    return f"[!! {body} !!]"


# -- translating -----------------------------------------------------------------------------------------
def N_(text: str) -> str:
    """Mark a text for translation without translating it now: for tables of data built when the app starts
    (settings labels, period names). Whoever shows it calls tr() on it then."""
    return text


def tr(text: str, /, *, ctx: str = "", **values) -> str:
    """The text in the language in use, with ``{name}`` placeholders filled from ``values``.

    The English text is the key. No translation, or a translation whose placeholders do not match the English
    ones, gives the English text. Never raises. With no values nothing is filled, so a text may hold braces.
    ``ctx`` tells two uses of the same English words apart ("Live" the menu, "Live" the badge)."""
    if not isinstance(text, str) or not text:
        return "" if text is None else str(text)
    lang = _lang
    if lang == SOURCE:
        return _fill_source(text, values) if values else text
    if lang == PSEUDO:
        return _fill_source(pseudo(text), values) if values else pseudo(text)
    got = catalog(lang).strings.get(key_of(text, ctx))
    if isinstance(got, dict):            # a plural entry asked for without a number: its general form
        got = got.get("other")
    if not isinstance(got, str) or not got:
        got = None
    return _render(text, got, values)


def ntr(one: str, many: str, n, /, *, ctx: str = "", **values) -> str:
    """The right plural form for ``n`` in the language in use: ``ntr("{n} gift", "{n} gifts", count)``.

    ``{n}`` is filled with the number, grouped the way the language groups digits (pass ``n=...`` yourself to
    show it another way). The catalog key is the singular English text; its entry is a dict of plural
    category ("zero", "one", "two", "few", "many", "other") to text. A category the entry lacks falls back to
    "other", then to English. Never raises."""
    lang = _lang
    values.setdefault("n", fmt_int(n) if isinstance(n, int) and not isinstance(n, bool) else n)
    source = one if plural_category(SOURCE, n) == "one" else many
    if lang == SOURCE:
        return _fill_source(source, values)
    if lang == PSEUDO:
        return _fill_source(pseudo(source), values)
    got = catalog(lang).strings.get(key_of(one, ctx))
    if isinstance(got, dict):
        got = got.get(plural_category(lang, n)) or got.get("other")
    if not isinstance(got, str) or not got:
        got = None
    if got is not None:
        want, have = fields(one) or set(), fields(many) or set()
        ok = fields(got)
        out = _fill(got, values) if ok is not None and ok <= (want | have) else None
        if out is not None:
            return out
        _log_once(("placeholders", lang, one), "the %s translation of %r does not fit its placeholders: showing English", lang, one)
    return _fill_source(source, values)


# -- plural rules (CLDR) ---------------------------------------------------------------------------------
def _operands(n) -> tuple[float, int, int, int]:
    """CLDR's n (absolute value), i (integer part), v (number of decimals shown), f (the decimals as an integer)."""
    if isinstance(n, bool):
        n = int(n)
    if isinstance(n, int):
        return abs(n), abs(n), 0, 0
    try:
        x = abs(float(n))
    except (TypeError, ValueError):
        return 0, 0, 0, 0
    if x != x or x in (float("inf"),):
        return 0, 0, 0, 0
    if x == int(x):
        return x, int(x), 0, 0
    dec = repr(x).split(".")[1] if "." in repr(x) and "e" not in repr(x) else ""
    return x, int(x), len(dec), int(dec or 0)


def _p_other(n, i, v, f):
    return "other"


def _p_one_is_1(n, i, v, f):          # ne, tr: exactly 1 (1.0 too)
    return "one" if n == 1 else "other"


def _p_germanic(n, i, v, f):          # en, de, nl, ur: the whole number 1
    return "one" if i == 1 and v == 0 else "other"


def _p_indic(n, i, v, f):             # hi, gu, bn: 0 to 1
    return "one" if i == 0 or n == 1 else "other"


def _million(i, v):
    return v == 0 and i != 0 and i % 1_000_000 == 0


def _p_es(n, i, v, f):
    return "one" if n == 1 else "many" if _million(i, v) else "other"


def _p_fr(n, i, v, f):                # fr, pt: 0 and 1 (and 1.5) are singular
    return "one" if i in (0, 1) else "many" if _million(i, v) else "other"


def _p_it(n, i, v, f):
    return "one" if i == 1 and v == 0 else "many" if _million(i, v) else "other"


def _p_fil(n, i, v, f):
    if v == 0:
        return "one" if i in (1, 2, 3) or i % 10 not in (4, 6, 9) else "other"
    return "one" if f % 10 not in (4, 6, 9) else "other"


def _p_slavic_east(n, i, v, f):       # ru, uk
    if v != 0:
        return "other"
    if i % 10 == 1 and i % 100 != 11:
        return "one"
    if 2 <= i % 10 <= 4 and not 12 <= i % 100 <= 14:
        return "few"
    return "many"


def _p_pl(n, i, v, f):
    if v != 0:
        return "other"
    if i == 1:
        return "one"
    if 2 <= i % 10 <= 4 and not 12 <= i % 100 <= 14:
        return "few"
    return "many"


def _p_ar(n, i, v, f):
    if v != 0:
        return "other"
    if i == 0:
        return "zero"
    if i == 1:
        return "one"
    if i == 2:
        return "two"
    if 3 <= i % 100 <= 10:
        return "few"
    if 11 <= i % 100 <= 99:
        return "many"
    return "other"


_PLURAL: dict[str, tuple[Callable, tuple[str, ...]]] = {
    "ar": (_p_ar, ("zero", "one", "two", "few", "many", "other")),
    "bn": (_p_indic, ("one", "other")), "gu": (_p_indic, ("one", "other")), "hi": (_p_indic, ("one", "other")),
    "de": (_p_germanic, ("one", "other")), "en": (_p_germanic, ("one", "other")), "nl": (_p_germanic, ("one", "other")),
    "ur": (_p_germanic, ("one", "other")),
    "es": (_p_es, ("one", "many", "other")), "fr": (_p_fr, ("one", "many", "other")), "pt": (_p_fr, ("one", "many", "other")),
    "it": (_p_it, ("one", "many", "other")),
    "fil": (_p_fil, ("one", "other")),
    "ne": (_p_one_is_1, ("one", "other")), "tr": (_p_one_is_1, ("one", "other")),
    "pl": (_p_pl, ("one", "few", "many", "other")),
    "ru": (_p_slavic_east, ("one", "few", "many", "other")), "uk": (_p_slavic_east, ("one", "few", "many", "other")),
    "id": (_p_other, ("other",)), "ja": (_p_other, ("other",)), "ko": (_p_other, ("other",)), "ms": (_p_other, ("other",)),
    "th": (_p_other, ("other",)), "vi": (_p_other, ("other",)), "zh-Hans": (_p_other, ("other",)), "zh-Hant": (_p_other, ("other",)),
    PSEUDO: (_p_germanic, ("one", "other")),
}
# "many" in Spanish, French, Portuguese and Italian is only for exact millions ("1 000 000 de…"): a catalog
# may leave it out (it falls back to "other"), so the checker does not ask for it.
OPTIONAL_CATEGORIES = {"es": ("many",), "fr": ("many",), "pt": ("many",), "it": ("many",)}


def plural_category(code: str, n) -> str:
    """The CLDR plural category of ``n`` in a language: "zero", "one", "two", "few", "many" or "other"."""
    rule = _PLURAL.get(code) or _PLURAL.get(normalize(code)) or _PLURAL[SOURCE]
    return rule[0](*_operands(n))


def plural_categories(code: str) -> tuple[str, ...]:
    """The categories a language has, in CLDR's order. A plural entry in its catalog needs each of them
    (the ones in OPTIONAL_CATEGORIES may be left out)."""
    return (_PLURAL.get(code) or _PLURAL.get(normalize(code)) or _PLURAL[SOURCE])[1]


# -- numbers ---------------------------------------------------------------------------------------------
_NBSP, _NNBSP = " ", " "
# language -> (thousands separator, decimal separator, grouping: "3" every three digits or "indian", and the
# fewest digits a number needs before it is grouped at all: Spanish and Polish write 1234 but 12.345)
_NUM: dict[str, tuple[str, str, str, int]] = {
    "de": (".", ",", "3", 1), "es": (".", ",", "3", 2), "it": (".", ",", "3", 1), "nl": (".", ",", "3", 1),
    "pt": (".", ",", "3", 1), "tr": (".", ",", "3", 1), "id": (".", ",", "3", 1), "vi": (".", ",", "3", 1),
    "fr": (_NNBSP, ",", "3", 1), "ru": (_NBSP, ",", "3", 1), "uk": (_NBSP, ",", "3", 1), "pl": (_NBSP, ",", "3", 2),
    "hi": (",", ".", "indian", 1), "gu": (",", ".", "indian", 1), "bn": (",", ".", "indian", 1), "ne": (",", ".", "indian", 1),
}
_NUM_DEFAULT = (",", ".", "3", 1)   # en, ar, ur, fil, ja, ko, ms, th, zh and the testing language


def _group(digits: str, sep: str, how: str, least: int) -> str:
    if len(digits) <= 3 or len(digits) < 3 + least:
        return digits
    head, tail = digits[:-3], digits[-3:]
    size = 2 if how == "indian" else 3
    parts = []
    while len(head) > size:
        parts.append(head[-size:])
        head = head[:-size]
    parts.append(head)
    return sep.join(reversed(parts)) + sep + tail


def fmt_int(n, code: str | None = None) -> str:
    """A whole number with its digits grouped the way the language groups them: 1,234,567 in English,
    1.234.567 in German, 1 234 567 in French and Russian, 12,34,567 in Hindi, Gujarati, Bengali and Nepali.

    The digits themselves are the Western ones, 0-9, in every language (Arabic, Hindi, Bengali… included):
    the numbers come from TikTok in that form, people copy them into other apps, and a screen that mixes two
    kinds of digits is harder to read than one that does not. "–" for None."""
    if n is None:
        return "–"
    try:
        n = int(round(n))
    except (TypeError, ValueError, OverflowError):
        return str(n)
    sep, _dec, how, least = _NUM.get(_lang if code is None else normalize(code), _NUM_DEFAULT)
    return ("-" if n < 0 else "") + _group(str(abs(n)), sep, how, least)


def fmt_num(x, decimals: int = 1, code: str | None = None, trim: bool = False) -> str:
    """A number with decimals, grouped and with the language's decimal mark: 1,234.5 / 1.234,5.
    ``trim`` drops zeros at the end ("2" rather than "2.0"). Western digits, as fmt_int()."""
    if x is None:
        return "–"
    try:
        s = f"{abs(float(x)):.{max(0, int(decimals))}f}"
    except (TypeError, ValueError, OverflowError):
        return str(x)
    whole, _dot, frac = s.partition(".")
    if trim:
        frac = frac.rstrip("0")
    sep, dec, how, least = _NUM.get(_lang if code is None else normalize(code), _NUM_DEFAULT)
    out = _group(whole, sep, how, least) + (dec + frac if frac else "")
    return ("-" if float(x) < 0 and out.strip("0" + dec + sep) else "") + out


# -- dates -----------------------------------------------------------------------------------------------
_EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
              "November", "December"]
_EN_MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_EN_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_EN_DAYS_SHORT = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
# The named styles, written with strftime codes. A catalog's meta may give its own under "dates"
# ({"medium": "%Y年%m月%d日"}); what it leaves out stays as here.
DATE_STYLES = {
    "short": "%d %b",                       # 05 Mar
    "medium": "%d %b %Y",                   # 05 Mar 2026
    "long": "%d %B %Y",                     # 05 March 2026
    "full": "%A %d %B %Y",                  # Thursday 05 March 2026
    "weekday": "%a %d %b",                  # Thu 05 Mar
    "weekday_time": "%a %d %b, %H:%M",
    "datetime": "%d %b %Y, %H:%M",
    "full_datetime": "%a %d %b %Y, %H:%M",
    "long_datetime": "%A %d %B %Y, %H:%M",
    "month": "%B %Y",                       # March 2026
    "month_short": "%b %Y",
    "time": "%H:%M",
    "seconds": "%H:%M:%S",
    "iso": "%Y-%m-%d",                      # for file names and spreadsheets: the same in every language
    "iso_datetime": "%Y-%m-%d %H:%M:%S",
}


def _names(key: str, english: list[str], code: str | None) -> list[str]:
    code = _lang if code is None else normalize(code)
    if code not in (SOURCE, PSEUDO):
        got = catalog(code).meta.get(key)
        if isinstance(got, list) and len(got) == len(english) and all(isinstance(x, str) and x for x in got):
            return got
    return english


def month_names(short: bool = False, code: str | None = None, alone: bool = False) -> list[str]:
    """The twelve months, January first, in the language (English when its catalog has no table).

    ``alone`` asks for the form a month takes standing by itself, as a heading ("March 2026"), which some
    languages write differently from the form inside a date ("5 марта" but "Март 2026"): the catalog's
    ``months_alone`` list, and the ordinary names where it has none."""
    english = _EN_MONTHS_SHORT if short else _EN_MONTHS
    if alone and not short:
        got = _names("months_alone", english, code)
        if got is not english:
            return got
    return _names("months_short" if short else "months", english, code)


def weekday_names(short: bool = False, code: str | None = None) -> list[str]:
    """The seven days, Monday first (as ``time.localtime().tm_wday`` counts), in the language."""
    return _names("weekdays_short" if short else "weekdays", _EN_DAYS_SHORT if short else _EN_DAYS, code)


def strftime(fmt: str, ts: float | time.struct_time | None = None, code: str | None = None, alone: bool = False) -> str:
    """``time.strftime`` for a moment (seconds since 1970, a struct_time, or now), with %a %A %b %B in the
    app's language instead of the operating system's. Every other code is the standard one. Digits stay 0-9."""
    try:
        lt = ts if isinstance(ts, time.struct_time) else time.localtime(time.time() if ts is None else ts)
    except (OverflowError, OSError, ValueError, TypeError):
        return ""
    out, i = [], 0
    while i < len(fmt):
        ch = fmt[i]
        if ch == "%" and i + 1 < len(fmt):
            c = fmt[i + 1]
            if c == "a":
                out.append(weekday_names(True, code)[lt.tm_wday])
            elif c == "A":
                out.append(weekday_names(False, code)[lt.tm_wday])
            elif c == "b":
                out.append(month_names(True, code)[lt.tm_mon - 1])
            elif c == "B":
                out.append(month_names(False, code, alone)[lt.tm_mon - 1])
            elif c == "%":
                out.append("%")
            else:
                j = i + 2
                bare = c in "-#" and j < len(fmt)   # "%-d" (Mac, Linux) and "%#d" (Windows): no leading zero, on both
                if bare:
                    c, j = fmt[j], j + 1
                try:
                    piece = time.strftime("%" + c, lt)
                except ValueError:
                    piece = fmt[i:j]
                out.append((piece.lstrip("0") or "0") if bare else piece)
                i = j
                continue
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def fmt_date(ts: float | time.struct_time | None, style: str = "medium", code: str | None = None) -> str:
    """A date or time in one of the named styles of DATE_STYLES ("short", "medium", "long", "full", "weekday",
    "datetime", "full_datetime", "month", "time", "iso"…), in the language's own order and names when its
    catalog gives them. "" for None. An unknown style is taken as a strftime pattern."""
    if ts is None:
        return ""
    lang = _lang if code is None else normalize(code)
    pattern = DATE_STYLES.get(style, style)
    if style in DATE_STYLES and not style.startswith("iso") and lang not in (SOURCE, PSEUDO):
        own = catalog(lang).meta.get("dates")
        if isinstance(own, dict) and isinstance(own.get(style), str) and own[style]:
            pattern = own[style]
    return strftime(pattern, ts, lang, alone=style in ("month", "month_short"))


# -- lengths of time -------------------------------------------------------------------------------------
def fmt_clock(seconds) -> str:
    """A length of time as a clock, 1:05:09 or 5:09: the same in every language."""
    try:
        s = int(max(0, seconds or 0))
    except (TypeError, ValueError):
        s = 0
    h, r = divmod(s, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def fmt_duration(seconds) -> str:
    """A length of time in words, short: "2 h 05 min", "12 min", "40 s"."""
    try:
        s = int(max(0, seconds or 0))
    except (TypeError, ValueError):
        s = 0
    h, r = divmod(s, 3600)
    m, sec = divmod(r, 60)
    if h:
        return tr("{h} h {m} min", h=fmt_int(h), m=f"{m:02d}")
    if m:
        return tr("{m} min", m=m)
    return tr("{s} s", s=sec)


def fmt_ago(seconds) -> str:
    """How long ago, in words: "just now", "5 min ago", "3 h ago", "2 days ago"."""
    try:
        s = int(max(0, seconds or 0))
    except (TypeError, ValueError):
        s = 0
    if s < 45:
        return tr("just now")
    if s < 3600:
        return tr("{n} min ago", n=max(1, s // 60))
    if s < 86400:
        return tr("{n} h ago", n=s // 3600)
    return ntr("{n} day ago", "{n} days ago", s // 86400)


# -- for the phone app -----------------------------------------------------------------------------------
def web_catalog(code: str | None = None, keys: list[str] | None = None) -> dict:
    """What the phone app needs to show itself in a language, as plain data to send as JSON:
    {"lang", "rtl", "plural": the categories, "strings": {key: text or {category: text}}, "months"…}.
    ``keys`` (the keys app.js uses, from the English catalog) keeps the answer small; None sends everything."""
    lang = _lang if code is None else normalize(code)
    cat = catalog(lang)
    strings = cat.strings if keys is None else {k: cat.strings[k] for k in keys if k in cat.strings}
    return {"lang": lang, "rtl": is_rtl(lang), "pseudo": lang == PSEUDO, "plural": list(plural_categories(lang)),
            "strings": {k: v for k, v in strings.items() if (isinstance(v, str) and v) or isinstance(v, dict)},
            "months": month_names(False, lang), "months_short": month_names(True, lang),
            "weekdays": weekday_names(False, lang), "weekdays_short": weekday_names(True, lang),
            "number": list(_NUM.get(lang, _NUM_DEFAULT))}
