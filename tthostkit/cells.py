"""What a table column means, so every screen draws it the same way. No Qt here.

A column is one of:
  "person"  the people the rows are about (a picture, the name, the @username)
  "chip"    a category from a short fixed list (Whale, Rising, finished, yes...), drawn as a small coloured label
  "number"  figures, set to the right so they line up, with – for unknown lined up under them
  "text"    anything else

A table says what its columns are in `kinds` ({column: kind}); what it does not say is worked out
here from the cells themselves, in this one place, so no screen has to look at heading texts."""
from __future__ import annotations

import re

from . import i18n

PERSON, CHIP, NUMBER, TEXT = "person", "chip", "number", "text"
BLANK = ("", "–", "-", "—")

# category text (lower case) -> tone. The tone picks the colour; the word always stays.
TONES = {
    # gifter segments
    "whale": "warning", "regular": "success", "new": "accent", "lapsed": "danger", "one-time": "neutral", "occasional": "neutral",
    # trends
    "rising": "success", "steady": "neutral", "fading": "danger",
    # how a gifter stands
    "active": "success", "stopped": "danger",
    # posts
    "still growing": "success", "finished": "neutral", "too new to say": "info", "no readings": "neutral",
    # against the usual
    "above": "success", "above usual": "success", "below": "danger", "below usual": "danger", "usual": "neutral",
    "as usual": "neutral", "level": "neutral",
    # battles
    "won": "success", "win": "success", "lost": "danger", "loss": "danger", "draw": "neutral", "drawn": "neutral",
    # enough to go on?
    "yes": "success", "no": "warning", "not yet": "warning",
}

_NUMBER = re.compile(
    r"^[#+\-−~≈]?\s?[$€£¥₹]?\s?\d[\d,.\u00a0\u202f]*\s?(%|[KMB]|×|x|h|s|m|min|mins|sec|hours?|days?|lives?|times)?"
    r"(\s?(of|/)\s?[\d,.\u00a0\u202f]+[KMB%]?)?$")
_CLOCK = re.compile(r"^\d+(:\d\d){1,2}$")


def is_blank(cell) -> bool:
    return str(cell if cell is not None else "").strip() in BLANK


def is_number(cell) -> bool:
    """True for a figure as the app writes them: 1,234 · 12% · +8% · $3.50 · 4.2K · 1:02:03 · #3 of 12 · 5 min."""
    if isinstance(cell, bool):
        return False
    if isinstance(cell, (int, float)):
        return True
    s = str(cell if cell is not None else "").strip()
    return bool(s) and bool(_NUMBER.match(s) or _CLOCK.match(s))


_TONES_IN: dict[str, dict[str, str]] = {}     # language -> the same table with the category words as that language writes them


def _tones() -> dict[str, str]:
    """TONES, plus each category word as the language in use writes it (the views translate their cells).
    Worked out once per language."""
    lang = i18n.language()
    got = _TONES_IN.get(lang)
    if got is None:
        got = dict(TONES)
        if lang != i18n.SOURCE:
            for word, tone in TONES.items():
                for form in (word, word.capitalize()):
                    got.setdefault(" ".join(i18n.tr(form).lower().split()), tone)
        _TONES_IN[lang] = got
    return got


def tone_of(cell) -> str | None:
    """The tone of a category word, or None when the text is not one of the known categories.
    'no, only 3' counts as 'no': the first words before a comma decide."""
    s = " ".join(str(cell if cell is not None else "").lower().split())
    tones = _tones()
    if s in tones:
        return tones[s]
    head = s.split(",")[0].strip()
    return tones.get(head) if head != s else None


_MARKED = re.compile(r"^(.*\S)\s*\(([^()]+)\)$")            # "1,234 (above)": a figure with its mark in brackets
_CHANGE = re.compile(r"^([+\-−])\s?\d[\d,.  ]*\s?%")   # "+12%", "−8%": a change against before
TAKING_OFF = "taking off"


def status_tone(cell) -> str | None:
    """The status a cell carries beside its figure, as a tone, so a table can colour it; None for a plain cell.
    '1,234 (above)' is the tone of 'above'; '3.2 times, taking off' is success; '+12%' and '+12% on the period before'
    are success, '−8%' danger. The words always stay: the colour only repeats what they say."""
    s = " ".join(str(cell if cell is not None else "").split())
    if not s or tone_of(s) is not None:     # a category on its own is a chip, drawn elsewhere
        return None
    m = _MARKED.match(s)
    if m and is_number(m.group(1)):   # a figure with its mark: "1,234 (above)"; a title ending "(new)" is no verdict
        t = tone_of(m.group(2))
        if t is not None:
            return t
    low = s.lower()
    if low.endswith(TAKING_OFF) or low.endswith(" ".join(i18n.tr(TAKING_OFF).lower().split())):
        return "success"
    c = _CHANGE.match(s)
    if c:
        return "success" if c.group(1) == "+" else "danger"
    return None


def kinds_for(headers: list, rows: list, people: list | None = None, person_col: int | None = None,
              hints: dict | None = None, sample: int = 200) -> dict[int, str]:
    """{column: kind} for every column of a table.

    `hints` (a table's own `kinds`) always win. A column is the person column when the table says
    who its rows are about; the first column is otherwise the row's own name and stays text. Any
    later column is a number column when every filled cell is a figure, and a chip column when
    every filled cell is a known category."""
    n = max([len(headers or [])] + [len(r) for r in rows[:sample]]) if (headers or rows) else 0
    out = {c: TEXT for c in range(n)}
    if person_col is not None and people and any(people) and 0 <= person_col < n:
        out[person_col] = PERSON
    for c in range(1, n):
        if out[c] == PERSON:
            continue
        cells = [r[c] for r in rows[:sample] if c < len(r) and not is_blank(r[c])]
        if not cells:
            continue
        if all(is_number(x) for x in cells):
            out[c] = NUMBER
        elif all(tone_of(x) is not None for x in cells):
            out[c] = CHIP
    for c, k in (hints or {}).items():
        try:
            c = int(c)
        except (TypeError, ValueError):
            continue
        if 0 <= c < n and k in (PERSON, CHIP, NUMBER, TEXT):
            out[c] = k
    return out


def split_person(text: str) -> tuple[str, str]:
    """('Maya', '@maya.demo') from the one-cell text the app writes for a person ('Maya  @maya.demo')."""
    s = str(text or "").strip()
    if s.endswith(")") and "(@" in s:           # "Maya  (@maya.demo)"
        name, _sep, h = s.rpartition("(@")
        return name.strip(), "@" + h[:-1].strip()
    if s.startswith("@") and " " not in s:
        return "", s
    name, _sep, last = s.rpartition(" ")     # "Maya  @maya.demo", or with one space once the text was tidied
    if name.strip() and last.startswith("@") and len(last) > 1:
        return name.strip(), last
    return s, ""
