# The app in other languages

For the people who work on TT HostKit and for translators. It says how the app shows its text in another
language, how a translation is written, and the plan for moving the existing screens over.

State today: every screen, the tray, the alerts, the exports and the phone app go through `tr()`. There is a
Language setting (Settings, the first-run setup, the tray menu) that changes the app at once, and `en.json`
lists every text. All 25 other languages are translated in full, by machine: none has yet been read through by
a native speaker, so corrections are welcome (section 8). Section 7 is kept as the record of how the screens
were moved over.

## 1. The parts

| Part | File | What it does |
| --- | --- | --- |
| Core | `tthostkit/i18n.py` | `tr()`, `ntr()`, the language in use, plural rules, numbers, dates. No Qt, standard library only. |
| Catalogs | `tthostkit/locale/<code>.json` | One file per language. `en.json` is the list of every text, written by the extractor. |
| Extractor | `scripts/i18n_extract.py` | Finds every text in the code and writes `en.json`; says what each language lacks. `--check` for CI. |
| Wrapper | `scripts/i18n_wrap.py` | Puts `tr(...)` around the texts in existing code. Used once per file in the next step. |
| Right to left | `tthostkit/ui/rtl.py` | What Arabic and Urdu need: layout direction, which painted widgets mirror, which icons flip. |
| Tests | `tests/test_i18n.py` | All of the above. |

## 2. Writing code that can be translated

```python
from ..i18n import tr, ntr, N_

button(tr("Stop recording"))
tr("Saved to {folder}", folder=name)            # one whole sentence, values by name
ntr("{n} gift", "{n} gifts", count)             # plurals: never  f"{n} gift{'s' if n != 1 else ''}"
tr("Live", ctx="badge")                         # the same English word, another meaning
PERIODS = [("all", N_("All time"))]             # a table built when the app starts: mark now, tr() when shown
```

Rules:

- The English text is the key. Change the English and every language loses that translation until it is
  done again, so do not reword for taste.
- One sentence, one `tr()`. Never join pieces (`tr("Saved to ") + name`): word order differs by language.
- Text set at import time (module level, class level, default arguments) must not call `tr()`: the language
  is not known yet and would never change. Mark it `N_("…")` and call `tr(value)` where it is shown.
- A note for translators: a comment `# i18n: on the button under the video` on the same line or the line above.
- With no values, `tr()` fills nothing, so a text may contain braces. With values, write a literal brace as `{{`.
- `tr()` never raises. A translation whose `{placeholders}` do not match the English is not used: the English
  is shown and one line is logged.
- Numbers: `i18n.fmt_int(n)` and `fmt_num(x, decimals)` group digits the way the language does. The digits
  are 0-9 in every language (Arabic, Hindi and Bengali included): numbers come from TikTok in that form and
  people copy them elsewhere.
- Dates: `i18n.fmt_date(ts, "medium")` (styles in `i18n.DATE_STYLES`) or `i18n.strftime("%a %d %b", ts)`, a
  drop-in for `time.strftime` whose day and month names come from the catalog, not from the operating system.
- Never translated: what people typed or TikTok sent (usernames, nicknames, comments, gift names, live
  titles, notes), file and folder names, links, the names TT HostKit, TikTok, Discord, Telegram, ntfy, ffmpeg,
  and the "English" button of the language picker.

## 3. A catalog

```json
{"meta": {"code": "ru", "name": "Русский", "english": "Russian", "rtl": false,
          "plural": ["one", "few", "many", "other"],
          "months": ["января", "…12"], "months_short": ["янв", "…12"], "months_alone": ["Январь", "…12"],
          "weekdays": ["понедельник", "…7, Monday first"], "weekdays_short": ["пн", "…7"],
          "dates": {"long": "%-d %B %Y"}},
 "strings": {"Stop recording": "Остановить запись",
             "Live␟badge": "ЭФИР",
             "{n} gift": {"one": "{n} подарок", "few": "{n} подарка", "many": "{n} подарков", "other": "{n} подарка"}}}
```

- A key is the English text, or `text␟context` (the character U+241F) when the code gives `ctx=`.
- A plural entry holds one text per form listed in `meta.plural`. A form left out falls back to `other`. A form
  may leave `{n}` out ("one gift"). Spanish, French, Portuguese and Italian have an optional `many` (exact millions).
- Keep every `{placeholder}` exactly as in the English, including what follows a colon (`{count:,}`).
  Keep `<b>` tags, `%s` and line breaks. Order may change freely.
- An empty text `""` means "not translated yet": English is shown.
- `months`, `weekdays` (Monday first) and `dates` are optional; what is missing stays English.
- `months` is the form inside a date ("5 марта 2026"). Where a month standing alone, as a heading, is written
  differently ("Март 2026"), give that form in `months_alone`; without it the ordinary names are used.
- In `dates`, `%-d` and `%-m` are the day and month without a leading zero ("3月5日").
- A file that is broken or missing leaves the app in English; nothing in a catalog is ever run.

Tools for a translator:

    python scripts/i18n_extract.py --sync        adds every missing text, empty, to every language file
    python scripts/i18n_extract.py --lang gu     what Gujarati still lacks, what it no longer needs, what is wrong
    TTHOSTKIT_LANG=qps                           the testing language: every wrapped text shows as [!! Ŧęẋŧ ~~~ !!]
    TTHOSTKIT_PSEUDO=1                           also lists the testing language in the picker

The testing language `qps` needs no file. A screenshot in it shows at a glance what was never wrapped (still
plain English) and what does not fit (the text is 40% longer).

## 4. Languages and the picker

26 languages: ar, bn, de, en, es, fil, fr, gu, hi, id, it, ja, ko, ms, ne, nl, pl, pt, ru, th, tr, uk, ur, vi,
zh-Hans, zh-Hant. `i18n.languages()` gives the picker's order: English, Gujarati, Nepali, a separator (`None`),
then every language by its English name, the first three again in their place. Each `Language.label` reads
"ગુજરાતી · Gujarati". `i18n.guess_language(os_locale)` offers a first choice from the system language.

Beside the picker sits a button that sets English in one click. Its text is the literal `"English"` in Latin
letters with the globe icon, never passed through `tr()` (the wrapper's NEVER list holds it), so a person who
cannot read the current language can still find it. The first screen of the first-run setup shows the same
picker and button before any other text.

## 5. Text that is data: the decisions

**(a) Settings** (`settings_schema.py`: labels, help, section titles, group names, choices, suffixes). The schema
stays plain English data, unchanged. The settings page calls `tr(field.label)`, `tr(field.help)`,
`tr(section.title)`, `tr(field.group)`, `tr(choice_text)` when it draws. The extractor reads the schema
with `ast`, both branches of `"…" if plat.IS_MAC else "…"` included, so these texts are in `en.json` already
(737 texts today). Settings search must match the translated text and the English text.

**(b) Event kind names** (`EVENT_KINDS`). Same: data in English, `tr(name)` where shown. The stored kind key
(`live_start`) is never translated.

**(c) Analytics views** (`views.py`, `postintel.py`, `hostintel.py`, `gifters.py`, `thanks.py`, `income.py`,
`home.py`, `insights.py`, `summaries.py`). They are Qt-free and so is `i18n`, so they call `tr()` themselves where the
sentence is built: titles, tile labels, table headings, answer lines. A view is worked out fresh each time it is
shown, so it is always in the current language. Module-level tables (`views.PERIODS`) get `N_()` and are
translated by whoever shows them. Views that are cached (summaries kept in the database) must be keyed by
language or rebuilt on a language change: check each cache in the next step.

**(d) Alerts** (engine and notifier). The title and body are translated when the alert is made, and that text is
what is stored in the `events` table and sent to the phone, Discord and Telegram. So an old Activity entry
stays in the language it was written in; changing the language does not rewrite history. The stored `kind`
stays a key and its label is translated at display. No database change. Alerts sent to a team channel follow the
app's language too (one language per installation).

**(e) Phone app.** `app.js` gets three functions: `t('text', {name: value})`, `tc('context', 'text')`,
`tn('one', 'many', n)`. The extractor reads them. The server sends `i18n.web_catalog(code, keys)` (strings,
plural forms, month names, direction) from a new read-only endpoint, and `index.html` gets `lang` and `dir`.
The phone follows the PC's language by default; a choice made on the phone is kept on that phone
(`localStorage`) and sent as a parameter, so two phones can differ. JavaScript has `Intl.PluralRules`
for the plural form. The pairing and "not paired" pages in `companion.py` are Python strings and use `tr()`.
Before this, the local variables named `t` in `app.js` must be renamed (the extractor lists the lines).

**(f) Exports, reports and share cards** follow the app's language: column headings, report text, card labels.
They are sent to other people, so the language of the app at the moment of export is the language of the file.
File names keep their English pattern and ISO dates (`nova.demo_gifts.csv`, `2026-03-05`) so that they sort
and stay valid on every system. Dates inside a CSV stay `YYYY-MM-DD HH:MM:SS` so a spreadsheet reads them.

**(g) Tray menu and toasts**: translated like any screen. **The installer, `get.ps1`, `install.ps1`, the
website and the documents under `docs/` stay English for now.**

**(h) Never translated**: see the last rule of section 2.

## 6. Right to left, and fonts

`rtl.apply(app, code)` sets `QApplication.setLayoutDirection`; Qt then mirrors layouts, menus, tables and
scroll bars. `rtl.PAINTED` lists each of the 22 widgets that paint themselves with its rule. A time axis is
never mirrored: charts, the sparkline, the replay timeline, the heat map of hours, the video and the battle
scoreboards stay left to right (`rtl.keep_ltr(widget)`). Six mirror by hand with `rtl.visual_rect()`: Pill,
Toggle, SearchBox, PollBars, GoalBar, DiskBar. Chevrons swap (`rtl.icon_name`), a few icons are drawn mirrored
(`rtl.MIRRORED`), play, clock and chart icons never. Wrap usernames, links and paths placed inside a sentence
with `rtl.isolate()`. A test fails when a new self-painting widget is not in the table.

What Qt gets wrong by itself, and where it is put right once for every screen (all of it does nothing in a
left-to-right language):

- A label takes its direction and its side from the first letter of its text, so "TT HostKit في…" was laid out
  left to right at the left. `rtl.apply` installs a style (`rtl._Style`, text drawn by labels, buttons, combo
  boxes, tabs and headers) and an event filter (`rtl._Watch`: labels with rich or selectable text, time boxes,
  placeholders, the lists of combo boxes and plain tables). Nothing is added to the text a widget holds, so a
  copied @username stays clean.
- `tr()` isolates every value; a sign written beside the placeholder is taken into the isolate (`i18n._glue`):
  `"@{name}"`, `"{n}%"`, `"-{n}"`, `"{h}:{m}"`, `"{a}-{b}"`. Text not made by `tr()` goes through
  `i18n.shown(text)` when it is DRAWN (tables, painters): never store or copy its result.
- A painter has the direction of the app even on a `keep_ltr` widget: use `rtl.painter(self)` there.
- In a style sheet `text-align: left` and the left padding of a search box already mean "the start": do not swap them.
- `FlowLayout` and `TileLayout` place their items by hand and mirror themselves. Lines of chat are given
  `dir='rtl'` and `i18n.own(name)` / `i18n.own(comment)`.

Fonts on Windows 11 (checked by drawing every script off-screen): nothing shows as boxes. The app font
"Segoe UI Variable Text" covers Latin, Cyrillic and Vietnamese; Qt falls back to Nirmala for Gujarati,
Devanagari and Bengali, Tahoma for Arabic, Urdu and Thai, Malgun Gothic for Korean, and MS UI Gothic and
SimSun for Japanese and Chinese. Those last two are old, thin fonts: the next step should name better ones per
language in `theme.apply` (`QFont.setFamilies`: "Microsoft YaHei UI" for zh-Hans, "Microsoft JhengHei UI" for
zh-Hant, "Yu Gothic UI" for ja, "Segoe UI" for ar and ur, "Leelawadee UI" for th). The theme sets one family on
the application font and no `font-family` in the style sheet except for the monospace role, so fallback is not
blocked. Indic scripts are taller than Latin: check button and row heights in gu, hi, ne and bn. On a Mac the
font "Segoe UI" does not exist and Qt uses the system font, which has every one of these scripts (reasoned, not
checked on a Mac).

## 7. The next step: moving the screens over

Order matters: each step leaves the app working in English.

1. **Language setting and start-up.** Add `general.language` (choice, default "" = ask the system) to the
   schema; in `app.py`, before any window: `i18n.set_language(...)`, `rtl.apply(app)`. Environment variable
   `TTHOSTKIT_LANG` for tests and screenshots. Risk: none for English.
2. **Change without restart.** `main_window` already drops and rebuilds every page on a theme change
   (`_apply_theme`). Do the same on `i18n.on_change`, and rebuild the sidebar, tray menu and open dialogs.
   Risk: windows that are not pages (replay, co-pilot, viewer) keep old text until reopened: say so or rebuild them.
3. **Picker and the English button** in Settings → General and on the first screen of `ui/firstrun.py`.
4. **Rename the two clashes** the wrapper refuses: the local name `tr` in `ui/pages/library.py` (line 167)
   and in `insights.py` (line 657).
5. **Run the wrapper on the screens, a few files at a time**, smallest first, reading each report and each diff:
   `python scripts/i18n_wrap.py tthostkit/ui/pages/logs.py --report logs.txt`. Then the tests nearest the
   file, then a screenshot in `qps`. Order: `ui/widgets.py`, `ui/tray.py`, small pages (logs, activity, about,
   search, browse, live), dialogs (erase, export, people, gifter, drill, dive, team, transfer, studio, capture),
   then the large ones (accounts, recordings, pastlive, dashboard, hosttools, scorecards, settings_page,
   insights, livetools, replay, viewer, share, main_window).
6. **Settings page by hand**: `tr()` around schema texts at draw time (5a, 5b).
7. **Views** (5c): run the wrapper on `views.py`, `postintel.py`, `hostintel.py`, `gifters.py`, `thanks.py`,
   `income.py`, `home.py` with `--prose all`, and read every change: these files also hold keys and queries.
8. **Alerts** (5d): `engine*.py`, `hostjobs.py`, `notifier.py`, by hand with the wrapper's report as the list.
9. **Exports, reports, cards** (5f): `report.py`, `cards.py`, `hostkit.py`, `relations_export.py`, `transfer.py`.
10. **Phone** (5e).
11. **Numbers and dates**: replace `f"{n:,}"` by `fmt_int`, `time.strftime` with names by `i18n.strftime`,
    `logic.human_ago` by `i18n.fmt_ago`. About 100 `strftime` calls and several hundred `:,`.
12. **Fix what the wrapper left for a person** (its report lists every one): plurals built by hand, sentences
    joined with `+`, words chosen inside braces, import-time tables.
13. Run `python scripts/i18n_extract.py`, add `--check` to CI, then translate.

What the wrapper found on the tree as it is now (dry run, nothing changed): 110 files read, 72 would change;
2,704 texts wrapped, 478 f-strings turned into texts with placeholders, 224 left for a person, 7 defaults set
at import time, 100 wrapped but worth a look, 1,093 that read like text in files that are not screens and were
left alone.

Risks to watch in every file:

- **A key wrapped as text.** Harmless in English, wrong once translated if the value is compared or stored. The
  report lists single lower-case words and values that reached a screen through a variable ("worth a look").
- **A text compared later** (`if label.text() == "Pause"`). Search each file for comparisons with wrapped texts.
- **Text used as a stored value**: a combo box item used as the setting's value, a table heading used as a
  CSV key, a name remembered in `ui_state`. Use the item's data, never its text.
- **Tests that look for English text** keep passing (tests run in English) but should not be the only check.
- **Widths.** German and Russian run 30-40% longer; check 1000x650 in `qps`. Table headings are upper-cased
  by the style sheet, which has no meaning in most scripts and is fine.
- **`{count:,}` inside a translated text** keeps English digit grouping until step 11.
- **Line length.** The wrapper does not re-wrap lines; an f-string written over several lines becomes one line.
- **Search.** The command palette and settings search hold English keyword lists: search both languages.

## 8. Translating a language

1. `python scripts/i18n_extract.py --sync` (every language file then holds every key, empty).
2. Fill `tthostkit/locale/<code>.json`: the texts, and in `meta` the month and day names and, if the order of a
   date differs, `dates`. Notes for translators are in `en.json` under each key (`note`), with the files it is used in.
3. `python scripts/i18n_extract.py --lang <code>` lists what is missing, stale or has the wrong placeholders.
4. Look at it: `TTHOSTKIT_LANG=<code>` with a demo run (`scripts/demo_seed.py`, then `--screenshots`);
   `TTHOSTKIT_SHOT_SIZE=1040x650` checks the smallest window.

To correct a translation, change the text in `tthostkit/locale/<code>.json`, run step 3, and open a pull request.

Things a translator should know:

- Where a setting asks the user to type keywords ("Any of: alerts, questions, …"), the keywords stay the
  English words: the app only understands those. Your own word may follow in brackets.
- A language is offered as the automatic choice (setting left empty) only once its file has at least one text.
- Values put into a sentence (`{name}`, `{n}`) are isolated automatically in Arabic and Urdu, so a @username or a
  number never reorders the sentence.
- Some keys keep a format after a colon (`{rate:g}`, `{share:.0%}`): copy the placeholder exactly.
- Short pieces that sit in a number box (" min", " days", "of ") and items of a list joined with " · " are
  separate keys by nature; each has a note.
- Alerts, the giveaway log and a plan's checklist are stored in the language they were made in.
- `tests/test_i18n_app.py` fails when `en.json` is stale, when a language file lacks a key, and when a page still
  shows plain English in the testing language.

## 9. The website

The website (`site/`, built by `scripts/build_site.py`) has its own texts in `scripts/site_i18n/<code>.json`, one
file per language with the same keys as `en.json` there. A key a language lacks is shown in English.

- **The top bar and footer, and the front page's opening, feature headings and closing block** come from those
  files. A word wrapped in `[[` and `]]` is set in the accent colour; `\n` is a line break; `{name}` is the app's name.
- **Every other page** (guide, help, settings, privacy, the features pages, phone, troubleshooting, code signing)
  has its page text in `scripts/site_i18n/pages/<code>.json`: one entry per English text of the page, found by the
  build (`scripts/site_i18n/page-segments-en.json`, rewritten on every build). Its documents are in
  `scripts/site_docs/<code>/<name>.md`, one per English file in `docs/`, with the same number of lines and the
  same headings, lists, tables and code blocks in the same places, so the English anchors still work.
  A language gets its own copy of a page only when every one of its texts and its document are there; otherwise the
  language menu sends the reader to that language's front page.
- **Checking a language**: `python scripts/check_site_translations.py <code>` (the code only, no dot). It reports
  missing or extra page texts, and any document whose line structure differs from the English. Run it before a build.
- **The download-count sentence** (`dl_line`) is built per language, with the number in its own span, so its pieces
  are not page text and need no entry in `pages/`.
- **The app's pictures on the front page** are taken in each language with
  `scripts/make_screenshots_i18n.py <demo_dir> [code ...]` (run `scripts/demo_seed.py` once first). The pictures
  are kept in `docs/images/<code>/`; without them the English picture is shown. The share-card picture is English
  in every language: nothing in the repository makes it.
- To see a language's website: `python scripts/build_site.py`, then open `site/<code>/index.html`.
- Right-to-left languages (Arabic, Urdu) are set in `RTL` in the build script; the layout rules are in its CSS.
