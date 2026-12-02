"""Collect every text the app can show into tthostkit/locale/en.json, and say what each language still lacks.

    python scripts/i18n_extract.py              write en.json again and print the state of every language
    python scripts/i18n_extract.py --check      change nothing; exit 1 when en.json is out of date (for CI)
    python scripts/i18n_extract.py --lang gu    list what the Gujarati file is missing and what it no longer needs
    python scripts/i18n_extract.py --skeletons  make the file of every language that has none yet (meta only)
    python scripts/i18n_extract.py --sync       add the missing texts to every language file, empty, ready to fill in

What is collected:
  * in Python (read with ``ast``, nothing is run): tr("…"), ntr("one", "many", n), N_("…"), with ctx="…";
    a comment ``# i18n: …`` on the same line or the line above becomes the note a translator sees;
  * text that is data, translated when it is shown: the settings schema (labels, help, groups, choices,
    section titles, event names) and the small tables named in DATA below;
  * in the phone app (companion_web/app.js): t('…'), tc('context', '…'), tn('one', 'many', n).

The output is sorted and holds no dates or line numbers, so it only changes when a text does."""
from __future__ import annotations

import argparse
import ast
import io
import json
import re
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tthostkit import i18n  # noqa: E402

PACKAGE = ROOT / "tthostkit"
LOCALE = PACKAGE / "locale"
JS_FILES = ["tthostkit/companion_web/app.js"]
TR_NAMES = {"tr", "N_"}
NTR_NAMES = {"ntr"}

# Text that is data. Per file: what to read.
#   "calls":   {function name: ([positions], [keyword names])}  every text found inside those arguments
#   "assign":  [names]  every text inside the value assigned to these module-level names
#              ("NAME:1" = only the item at that position of each tuple in the list)
DATA: dict[str, dict] = {
    "tthostkit/settings_schema.py": {
        "calls": {"_f": ([3, 4], ["label", "help", "group", "suffix", "choices"]), "Field": ([3, 4], ["label", "help", "group", "suffix", "choices"]),
                  "Section": ([1], ["title"])},
        "assign": ["EVENT_KINDS:1", "HELP", "EVENT_HELP", "SECTION_SUMMARY"],
    },
    "tthostkit/plat.py": {"assign": ["START_LABEL", "FILES_APP", "MENU_PLACE"]},
}


class Found:
    __slots__ = ("text", "ctx", "many", "file", "line", "note")

    def __init__(self, text: str, file: str, line: int, ctx: str = "", many: str | None = None, note: str = ""):
        self.text, self.ctx, self.many, self.file, self.line, self.note = text, ctx, many, file, line, note

    @property
    def key(self) -> str:
        return i18n.key_of(self.text, self.ctx)

    def __repr__(self) -> str:
        return f"Found({self.key!r}, {self.file}:{self.line})"


# -- Python ----------------------------------------------------------------------------------------------
def _notes(src: str) -> dict[int, str]:
    """{line: note} for every ``# i18n: …`` comment."""
    out: dict[int, str] = {}
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.COMMENT:
                m = re.match(r"#\s*i18n:\s*(.+)", tok.string)
                if m:
                    out[tok.start[0]] = m.group(1).strip()
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return out


def _const(node) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _callee(node: ast.Call) -> str:
    f = node.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "i18n":
        return f.attr
    return ""


def _texts(node) -> list[tuple[str, int]]:
    """Every string with a letter in it under a node (the tests of ``a if test else b`` left out)."""
    out: list[tuple[str, int]] = []

    def walk(n) -> None:
        if isinstance(n, ast.JoinedStr):
            return                       # a piece of an f-string is not a text: whoever shows it builds the sentence
        if isinstance(n, ast.IfExp):
            walk(n.body)
            walk(n.orelse)
            return
        s = _const(n)
        if s is not None:
            if any(c.isalpha() for c in s):
                out.append((s, n.lineno))
            return
        for child in ast.iter_child_nodes(n):
            walk(child)
    walk(node)
    return out


def scan_python(src: str, file: str, data: dict | None = None) -> tuple[list[Found], list[str]]:
    """(texts found, problems) in one Python source. ``data`` is this file's entry of DATA, if it has one."""
    found: list[Found] = []
    problems: list[str] = []
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return [], [f"{file}: cannot be read as Python ({e.msg}, line {e.lineno})"]
    notes = _notes(src)

    def note_at(line: int) -> str:
        return notes.get(line) or notes.get(line - 1) or ""

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _callee(node)
        if name in TR_NAMES or name in NTR_NAMES:
            ctx = ""
            for kw in node.keywords:
                if kw.arg == "ctx":
                    c = _const(kw.value)
                    if c is None:
                        problems.append(f"{file}:{node.lineno}: ctx= must be a plain text, not worked out")
                    ctx = c or ""
            if name in NTR_NAMES:
                one = _const(node.args[0]) if node.args else None
                many = _const(node.args[1]) if len(node.args) > 1 else None
                if one is None or many is None:
                    problems.append(f"{file}:{node.lineno}: ntr() needs two plain texts")
                    continue
                found.append(Found(one, file, node.lineno, ctx, many, note_at(node.lineno)))
            else:
                text = _const(node.args[0]) if node.args else None
                if text is None:
                    continue             # tr(variable): the text is data, collected where it is written (N_ or DATA)
                if text:
                    found.append(Found(text, file, node.lineno, ctx, None, note_at(node.lineno)))
        elif data and name in data.get("calls", {}):
            positions, keywords = data["calls"][name]
            parts = [a for i, a in enumerate(node.args) if i in positions] + [k.value for k in node.keywords if k.arg in keywords]
            for part in parts:
                if isinstance(part, ast.List) and all(isinstance(e, ast.Tuple) and len(e.elts) == 2 for e in part.elts) and part.elts:
                    hits = [h for e in part.elts for h in _texts(e.elts[1])]      # choices: (stored value, shown text)
                else:
                    hits = _texts(part)
                found += [Found(s, file, line, note=note_at(line)) for s, line in hits]
    for spec in (data or {}).get("assign", []):
        name, _, pos = spec.partition(":")
        for node in tree.body:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
            if not any(isinstance(t, ast.Name) and t.id == name for t in targets) or node.value is None:
                continue
            value = node.value
            if pos and isinstance(value, (ast.List, ast.Tuple)):
                hits = [h for e in value.elts if isinstance(e, ast.Tuple) and len(e.elts) > int(pos) for h in _texts(e.elts[int(pos)])]
            elif isinstance(value, ast.Dict):
                hits = [h for v in value.values for h in _texts(v)]
            else:
                hits = _texts(value)
            found += [Found(s, file, line, note=note_at(line)) for s, line in hits]
    return found, problems


# -- JavaScript ------------------------------------------------------------------------------------------
_JS_ESC = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0", "\n": ""}


def _js_string(src: str, i: int) -> tuple[str | None, int]:
    """The JavaScript string that starts at src[i] (a quote), and the index after it. None when it is a
    template with ${…} in it, or never ends."""
    quote = src[i]
    out: list[str] = []
    i += 1
    while i < len(src):
        ch = src[i]
        if ch == "\\" and i + 1 < len(src):
            nxt = src[i + 1]
            if nxt == "u" and src[i + 2:i + 3] == "{":
                end = src.find("}", i)
                out.append(chr(int(src[i + 3:end], 16)))
                i = end + 1
                continue
            if nxt == "u":
                out.append(chr(int(src[i + 2:i + 6], 16)))
                i += 6
                continue
            if nxt == "x":
                out.append(chr(int(src[i + 2:i + 4], 16)))
                i += 4
                continue
            out.append(_JS_ESC.get(nxt, nxt))
            i += 2
            continue
        if ch == quote:
            return "".join(out), i + 1
        if quote == "`" and ch == "$" and src[i + 1:i + 2] == "{":
            return None, i
        if ch == "\n" and quote != "`":
            return None, i
        out.append(ch)
        i += 1
    return None, i


def _js_code_spans(src: str):
    """Yield (index, char) for every character of the source that is code: not in a comment and not in a string.
    A string is reported once, by its opening quote."""
    i, n = 0, len(src)
    while i < n:
        ch = src[i]
        two = src[i:i + 2]
        if two == "//":
            i = src.find("\n", i)
            i = n if i < 0 else i
            continue
        if two == "/*":
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if ch in "'\"`":
            yield i, ch
            _s, j = _js_string(src, i)
            if _s is None:               # a template with ${…}: step over it, braces counted
                depth, j = 0, i + 1
                while j < n:
                    if src[j] == "\\":
                        j += 2
                        continue
                    if src[j:j + 2] == "${":
                        depth += 1
                        j += 2
                        continue
                    if src[j] == "}" and depth:
                        depth -= 1
                    elif src[j] == "`" and not depth:
                        j += 1
                        break
                    elif src[j] == "\n" and ch != "`":
                        break
                    j += 1
            i = j
            continue
        yield i, ch
        i += 1


def scan_js(src: str, file: str) -> tuple[list[Found], list[str]]:
    """(texts found, problems) in the phone app: t('…'), tc('context', '…'), tn('one', 'many', n)."""
    found: list[Found] = []
    problems: list[str] = []
    code = dict(_js_code_spans(src))     # index -> char, for code positions only
    line_of = lambda i: src.count("\n", 0, i) + 1  # noqa: E731

    def args_at(i: int, want: int) -> list[str] | None:
        """The first ``want`` string arguments of the call whose "(" is at src[i]."""
        out: list[str] = []
        j = i + 1
        while len(out) < want:
            while j < len(src) and src[j] in " \t\r\n":
                j += 1
            if j >= len(src) or src[j] not in "'\"`":
                return None
            s, j = _js_string(src, j)
            if s is None:
                return None
            out.append(s)
            while j < len(src) and src[j] in " \t\r\n":
                j += 1
            if len(out) < want:
                if src[j:j + 1] != ",":
                    return None
                j += 1
        return out

    for m in re.finditer(r"(?<![\w$.])(t|tc|tn)\(", src):
        if m.start() not in code:
            continue
        name, at, line = m.group(1), m.end() - 1, line_of(m.start())
        got = args_at(at, {"t": 1, "tc": 2, "tn": 2}[name])
        if got is None:
            nxt = src[at + 1:at + 30].lstrip()[:1]
            if nxt in "'\"`":
                problems.append(f"{file}:{line}: {name}(…) needs plain text: no ${{…}} and no joined pieces")
            continue                     # t(variable): not ours to collect (or not the translation function at all)
        if name == "t" and got[0]:
            found.append(Found(got[0], file, line))
        elif name == "tc" and got[1]:
            found.append(Found(got[1], file, line, ctx=got[0]))
        elif name == "tn" and got[0]:
            found.append(Found(got[0], file, line, many=got[1]))
    for m in re.finditer(r"\b(?:const|let|var)\s+(t|tc|tn)\b(?!\s*=\s*(?:\(|function|window\.|I18N))|(?<![\w$.])\(?\s*(t|tc|tn)\s*\)?\s*=>", src):
        if m.start() in code and found:      # only once the file really uses t(): until then the name is free
            problems.append(f"{file}:{line_of(m.start())}: a local name {m.group(1) or m.group(2)!r} hides the translation function here: rename it")
    return found, problems


# -- the whole tree --------------------------------------------------------------------------------------
def collect(root: Path = ROOT) -> tuple[dict[str, dict], list[str]]:
    """({key: {"files": [...], "note": "...", "plural": {...}}}, problems) for the whole app."""
    found: list[Found] = []
    problems: list[str] = []
    for path in sorted((root / "tthostkit").rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        got, bad = scan_python(path.read_text(encoding="utf-8"), rel, DATA.get(rel))
        found += got
        problems += bad
    for rel in JS_FILES:
        path = root / rel
        if path.exists():
            got, bad = scan_js(path.read_text(encoding="utf-8"), rel)
            found += got
            problems += bad
    return merge(found, problems), problems


def merge(found: list[Found], problems: list[str]) -> dict[str, dict]:
    strings: dict[str, dict] = {}
    for f in sorted(found, key=lambda f: (f.key, f.file, f.line)):
        e = strings.setdefault(f.key, {"files": []})
        if f.file not in e["files"]:
            e["files"].append(f.file)
        if f.note and f.note not in e.get("note", ""):
            e["note"] = (e["note"] + " / " + f.note) if e.get("note") else f.note
        if f.many is not None:
            plural = {"one": f.text, "other": f.many}
            if e.get("plural", plural) != plural:
                problems.append(f"{f.file}:{f.line}: {f.text!r} is used with two different plurals")
            e["plural"] = plural
        if i18n.fields(f.text) is None:
            problems.append(f"{f.file}:{f.line}: the braces in {f.text!r} do not pair up")
    for e in strings.values():
        e["files"].sort()
    return dict(sorted(strings.items()))


def dump(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=1, sort_keys=False) + "\n"


def source_catalog(strings: dict[str, dict]) -> dict:
    return {"meta": {"code": "en", "name": "English", "english": "English",
                     "about": "The list of every text in the app. Written by scripts/i18n_extract.py: do not edit by hand.",
                     "count": len(strings)},
            "strings": strings}


def skeleton(lang: i18n.Language) -> dict:
    return {"meta": {"code": lang.code, "name": lang.native, "english": lang.english, "rtl": lang.rtl,
                     "plural": list(i18n.plural_categories(lang.code)),
                     "months": [], "months_short": [], "weekdays": [], "weekdays_short": [], "dates": {}},
            "strings": {}}


# -- checking a language ---------------------------------------------------------------------------------
def check_language(strings: dict[str, dict], cat: dict, code: str) -> dict[str, list[str]]:
    """What is wrong with one language file against the source list:
    missing (no translation yet), stale (no longer in the app), placeholders (do not match the English),
    plural (a plural entry without the forms the language needs)."""
    theirs = cat.get("strings") if isinstance(cat.get("strings"), dict) else {}
    out: dict[str, list[str]] = {"missing": [], "stale": [], "placeholders": [], "plural": []}
    need = [c for c in i18n.plural_categories(code) if c not in i18n.OPTIONAL_CATEGORIES.get(code, ())]
    for key, e in strings.items():
        got = theirs.get(key)
        empty = got in (None, "") or (isinstance(got, dict) and not any(got.values()))
        if empty:
            out["missing"].append(key)
            continue
        text = key.split(i18n.CTX_SEP)[0]
        want = i18n.fields(text) or set()
        if "plural" in e:
            want = want | (i18n.fields(e["plural"]["other"]) or set()) | {"n"}
            if not isinstance(got, dict):
                if len(need) > 1:
                    out["plural"].append(f"{key}: needs the forms {', '.join(need)}")
                forms = {"other": got}
            else:
                forms = got
                lacking = [c for c in need if not forms.get(c)]
                if lacking:
                    out["plural"].append(f"{key}: lacks {', '.join(lacking)}")
            for cat_name, t in forms.items():
                have = i18n.fields(t) if isinstance(t, str) else None
                if isinstance(t, str) and t and (have is None or not have <= want):
                    out["placeholders"].append(f"{key} [{cat_name}]")
        else:
            t = got.get("other") if isinstance(got, dict) else got
            if not isinstance(t, str) or i18n.fields(t) != want:
                out["placeholders"].append(key)
    out["stale"] = sorted(k for k in theirs if k not in strings)
    return out


def _read(path: Path) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 when en.json is out of date")
    ap.add_argument("--lang", help="list everything missing and stale for this language")
    ap.add_argument("--skeletons", action="store_true", help="make the file of every language that has none")
    ap.add_argument("--sync", action="store_true", help="add the missing texts, empty, to every language file")
    ap.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    root = Path(args.root)
    locale = root / "tthostkit" / "locale"
    strings, problems = collect(root)
    text = dump(source_catalog(strings))
    target = locale / "en.json"
    try:
        current = target.read_text(encoding="utf-8")
    except OSError:
        current = None
    for p in problems:
        print("problem:", p)
    if args.check:
        if current != text:
            print(f"{target.relative_to(root).as_posix()} is out of date: run python scripts/i18n_extract.py")
            return 1
        print(f"en.json is up to date ({len(strings)} texts)")
        return 1 if problems else 0
    locale.mkdir(parents=True, exist_ok=True)
    if current != text:
        target.write_text(text, encoding="utf-8", newline="\n")
    print(f"en.json: {len(strings)} texts" + ("" if current == text else " (written)"))
    for lang in i18n.LANGUAGES.values():
        if lang.code == "en":
            continue
        path = locale / f"{lang.code}.json"
        if not path.exists():
            if args.skeletons:
                path.write_text(dump(skeleton(lang)), encoding="utf-8", newline="\n")
            else:
                print(f"{lang.code:8} no file yet (--skeletons makes it)")
                continue
        cat = _read(path)
        if cat is None:
            print(f"{lang.code:8} BROKEN: {path.name} is not valid JSON; the app shows English for it")
            continue
        if args.sync:
            theirs = cat.setdefault("strings", {})
            for key, e in strings.items():
                if key not in theirs:
                    theirs[key] = {c: "" for c in i18n.plural_categories(lang.code)} if "plural" in e else ""
            cat["strings"] = dict(sorted(theirs.items()))
            new = dump(cat)
            if new != path.read_text(encoding="utf-8"):
                path.write_text(new, encoding="utf-8", newline="\n")
        res = check_language(strings, cat, lang.code)
        done = len(strings) - len(res["missing"])
        print(f"{lang.code:8} {done}/{len(strings)} translated, {len(res['missing'])} missing, {len(res['stale'])} stale, "
              f"{len(res['placeholders'])} with wrong placeholders, {len(res['plural'])} plural forms lacking")
        if args.lang and i18n.normalize(args.lang) == lang.code:
            for kind in ("missing", "stale", "placeholders", "plural"):
                for item in res[kind]:
                    print(f"   {kind}: {item}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
