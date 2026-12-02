"""Wrap the texts people see in tr(...), in existing code, without touching anything else.

    python scripts/i18n_wrap.py --dry-run                 the whole app: what would change, per file, with samples
    python scripts/i18n_wrap.py --dry-run tthostkit/ui    only these files or folders
    python scripts/i18n_wrap.py tthostkit/ui/pages/about.py --report about.txt     really change one file

How it works. The source is read with ``ast`` to find string literals exactly; the file is then changed by
position, so every byte that is not part of a change (comments, spacing, line endings) stays as it was.

A literal is wrapped when it sits where the app shows text: an argument of one of the calls in the tables
below (label(...), button(text, icon, kind, tip), .setToolTip(...), EmptyState(icon, title, text)…), an
argument of one of the app's own functions that hands its parameter on to such a call (worked out by reading
the functions), a local variable or a returned value that ends up in such a call, a View's answer lines.

    button("Save")                        ->  button(tr("Save"))
    lbl.setText(f"{count} gifts today")   ->  lbl.setText(tr("{count} gifts today", count=count))
    f"Saved to {path.name}"               ->  tr("Saved to {name}", name=path.name)

An f-string is turned into a text with named placeholders when every {…} in it is a plain value. One that
builds words inside the braces ({'s' if n != 1 else ''}) is left alone and listed for a person to rewrite.

Never wrapped: icon names, object names, style sheets, setting keys, file names and paths, links, date and
number codes, log messages, dictionary keys, what is already wrapped, text at import time (module and class
level, default arguments: listed, they need N_() and a tr() where they are shown), anything in tests.
Running it twice changes nothing the second time."""
from __future__ import annotations

import argparse
import ast
import keyword
import re
import sys
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "tthostkit"
PROSE_UNDER = "tthostkit/ui/"          # in these files, text is also found by its looks (see Wrapper.by_looks)
MODULE = "i18n"
FUNC = "tr"
WRAPPED = {"tr", "ntr", "N_"}          # a literal inside one of these is done
EXCLUDE = {"tthostkit/i18n.py", "tthostkit/settings_schema.py", "tthostkit/ed25519.py", "tthostkit/db.py",
           "tthostkit/migrate.py", "tthostkit/ui/icons.py", "tthostkit/ui/theme.py", "tthostkit/ui/rtl.py"}

# -- where text is shown ---------------------------------------------------------------------------------
# name -> {position or keyword: kind}. Kinds: "text"; "list" (a list of texts); "pairs" (a list of
# (key, text): the second of each is text); "first" (this argument when it is a string, as in
# addAction("Text") against addAction(icon, "Text")).
T, L, P = "text", "list", "pairs"
NAMES: dict[str, dict] = {             # called as name(...) or module.name(...)
    "label": {0: T, "text": T}, "button": {0: T, 3: T, "text": T, "tip": T},
    "QLabel": {0: T}, "QPushButton": {0: "first", 1: "first"}, "QCheckBox": {0: T}, "QRadioButton": {0: T},
    "QGroupBox": {0: T}, "QAction": {0: "first", 1: "first"}, "QListWidgetItem": {0: "first", 1: "first"},
    "QTableWidgetItem": {0: T}, "QMessageBox": {1: T, 2: T}, "QMenu": {0: "first"},
    "WrapLabel": {0: T, "text": T}, "ElideLabel": {0: T, "text": T}, "Pill": {0: T, "text": T},
    "SearchBox": {0: T, "placeholder": T}, "CardHeader": {0: T, 2: T, "title": T, "subtitle": T},
    "PageHeader": {0: T, 1: T, "title": T, "subtitle": T}, "StatCard": {1: T, "title": T},
    "EmptyState": {1: T, 2: T, "title": T, "text": T}, "Segmented": {0: P, "options": P},
    # the analytics views (Qt-free): the question, the tiles, the tables
    "View": {1: T, "title": T}, "Tile": {0: T, 1: T, 2: T, "label": T, "value": T, "note": T},
    "Section": {0: T, 1: L, "title": T, "headers": L}, "Chart": {2: T, "label": T},
}
METHODS: dict[str, dict] = {           # called as something.name(...)
    "setText": {0: T}, "setToolTip": {0: T}, "setPlaceholderText": {0: T}, "setWindowTitle": {0: T},
    "setAccessibleName": {0: T}, "setAccessibleDescription": {0: T}, "setStatusTip": {0: T}, "setWhatsThis": {0: T},
    "setTitle": {0: T}, "setInformativeText": {0: T}, "setSuffix": {0: T}, "setPrefix": {0: T},
    "setSpecialValueText": {0: T}, "setHorizontalHeaderLabels": {0: L}, "setVerticalHeaderLabels": {0: L},
    "setHeaderLabels": {0: L}, "addItems": {0: L}, "addItem": {0: "first", 1: "first"}, "insertItem": {1: T},
    "addAction": {0: "first", 1: "first"}, "addMenu": {0: "first", 1: "first"}, "addSection": {0: "first", 1: "first"},
    "addTab": {1: "first", 2: "first"}, "setTabText": {1: T}, "setTabToolTip": {1: T}, "setItemText": {1: T},
    "addRow": {0: "first"}, "addButton": {0: "first"}, "showMessage": {0: T, 1: T}, "setLabelText": {0: T},
    "toast": {0: T}, "writerow": {0: L}, "notify": {1: T, 2: T}, "add_event": {1: T, 2: T},
    "getSaveFileName": {1: T, 3: T}, "getOpenFileName": {1: T, 3: T}, "getOpenFileNames": {1: T, 3: T},
    "getExistingDirectory": {1: T}, "getText": {1: T, 2: T}, "getInt": {1: T, 2: T}, "getItem": {1: T, 2: T},
}
BOX_METHODS = {"information": {1: T, 2: T}, "warning": {1: T, 2: T}, "critical": {1: T, 2: T},
               "question": {1: T, 2: T}, "about": {1: T, 2: T}}          # only on QMessageBox
ATTR_TEXT = {"note": T, "answer": L}   # view.note = "…", view.answer = [...], view.answer.append("…")
DICT_KEYS = {"label", "tip", "tooltip", "title", "subtitle", "hint", "kicker", "placeholder", "caption",
             "headline"}                                # {"label": "Copy", "tip": "…"} in a function
KW_ANY = re.compile(r"(?:^|_)(?:tip|tooltip|title|subtitle|label|text|placeholder|hint|caption|message)$")   # any call: tip="…"
# calls whose string arguments are never text for people, however much they read like a sentence
NOT_TEXT = {"startswith", "endswith", "split", "rsplit", "replace", "strip", "lstrip", "rstrip", "find", "index", "count",
            "get", "pop", "setdefault", "setProperty", "property", "setObjectName", "setStyleSheet", "strftime", "strptime",
            "toString", "fromString", "setDisplayFormat", "encode", "decode", "one", "q", "x", "execute", "executemany",
            "executescript", "getattr", "setattr", "hasattr", "print", "open", "Path", "QFont", "QColor", "Signal", "Slot",
            "compile", "match", "search", "sub", "findall", "fullmatch", "finditer", "add_argument", "ArgumentParser",
            "Thread", "QSettings", "getLogger", "import_module", "run", "Popen", "check_output", "environ", "getenv",
            "partition", "rpartition", "removeprefix", "removesuffix", "translate", "maketrans", "cast", "TypeVar",
            "setHtml", "QKeySequence", "setShortcut", "namedtuple", "field", "dataclass", "pack", "unpack"}
_CODEY = re.compile(r"[a-z]+_[a-z]+|\(\)|[<>=!]=?\?|\b(?:WHERE|FROM|VALUES|ORDER BY|GROUP BY|JOIN|LIMIT)\b|\bIN \(|^\s*-{1,2}\w|\\[dwsb]|^\s*[\w.]+\s*=\s*\S+$|[\[\]]{2}|^\W*$")
LOG_RECEIVERS = {"log", "logger", "logging", "_log", "LOG"}
LOG_METHODS = {"debug", "info", "warning", "error", "exception", "critical", "log"}
NEVER = {"TT HostKit", "TikTok", "English", "ffmpeg", "yt-dlp", "ntfy", "Discord", "Telegram", "TikTok Studio", "OBS"}
GENERIC = set(dir(str)) | set(dir(list)) | set(dir(dict)) | set(dir(set)) | {
    "set", "add", "get", "put", "run", "show", "emit", "connect", "start", "stop", "write", "read", "open", "close",
    "send", "call", "apply", "update", "refresh", "load", "save", "render", "build", "make", "__init__"}

_KEYLIKE = re.compile(r"[A-Za-z0-9]+(?:[_.\-:/\\][A-Za-z0-9]+)+")
_CAMEL = re.compile(r"[A-Z][a-z0-9]+(?:[A-Z][a-z0-9]*)+")
_FILE = re.compile(r"\S+\.(?:py|json|csv|tsv|png|jpe?g|gif|webp|svg|ico|mp4|mkv|ts|flv|m4a|mp3|wav|txt|html?|css|js|db|log|exe|ps1|sh|xlsx|zip|ini|toml)")
_SQL = re.compile(r"\s*(?:SELECT|INSERT|UPDATE|DELETE|CREATE|PRAGMA|ALTER|DROP|WITH)\b")
_CODES = re.compile(r"%[-#]?[A-Za-z]|\b[dMyHhmsaz]{1,4}\b")
_HEAVY_MARKUP = re.compile(r"style\s*=|<(?:div|span|table|tr|td|th|img|html|body|head|style|svg|path|font)\b", re.I)
_PREFIX_STRIP = re.compile(r"^(?:_+|fmt_|format_|human_|get_|as_|to_)")


def looks_like_key(s: str) -> str:
    """Why a string is not text for people ("" when it is)."""
    t = s.strip()
    if not t or not any(c.isalpha() for c in t):
        return "no words"
    if t in NEVER:
        return "a name that is not translated"
    if "://" in t or t.startswith(("www.", "mailto:")):
        return "a link"
    if " " not in t:
        if _KEYLIKE.fullmatch(t) and not re.fullmatch(r"[A-Z][a-z]+(?:-[a-z]+)+", t):     # "Take-home", "Co-pilot" are words
            return "looks like a key or a path"
        if _CAMEL.fullmatch(t):
            return "looks like an object name"
        if _FILE.fullmatch(t) or "\\" in t or "/" in t and not t.endswith("/") and t.count("/") > 1:
            return "a file name or path"
        if re.fullmatch(r"#[0-9a-fA-F]{3,8}|#\w+|@[\w.]+|\.\w+|\*\.\w+", t):
            return "a colour, an object name or a handle"
    if "{" in t and ";" in t and ":" in t or re.match(r"[#.]?[\w\[\]=\"' :>*,.#-]+\{\{?[^}]*:", t):
        return "a style sheet"
    if _SQL.match(t):
        return "a database query"
    if not any(c.isalpha() for c in _CODES.sub("", t)):
        return "a date or number code"
    if _HEAVY_MARKUP.search(t):
        return "markup with styling: for a person"
    return ""


def reads_like_text(s: str) -> bool:
    """Two words or more, and nothing that marks it as code, a query or a pattern."""
    t = s.strip()
    return len(re.findall(r"[^\W\d_]{2,}", t)) >= 2 and " " in t and not looks_like_key(t) and not _CODEY.search(t)


def _is_single_lower_word(s: str) -> bool:
    return bool(re.fullmatch(r"[a-z]{2,}", s.strip()))


# -- what happened to a file -----------------------------------------------------------------------------
@dataclass
class Note:
    line: int
    what: str                # "wrap", "fstring", "human", "skip", "import-time", "suspicious", "unknown"
    why: str
    text: str
    after: str = ""


@dataclass
class Result:
    file: str
    changed: bool = False
    new_source: bytes = b""
    notes: list[Note] = field(default_factory=list)
    error: str = ""
    import_added: bool = False

    def count(self, what: str) -> int:
        return sum(1 for n in self.notes if n.what == what)


def _quote(s: str) -> str:
    out = ['"']
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append(f"\\x{ord(ch):02x}")
        elif ch in "   ​‎‏  ﻿":
            out.append(f"\\u{ord(ch):04x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _callee(call: ast.Call) -> tuple[str, str, str]:
    """(kind, name, receiver): ("name", "label", "") for label(...), ("method", "setText", "lbl") for lbl.setText(...)."""
    f = call.func
    if isinstance(f, ast.Name):
        return "name", f.id, ""
    if isinstance(f, ast.Attribute):
        recv = f.value.id if isinstance(f.value, ast.Name) else f.value.attr if isinstance(f.value, ast.Attribute) else ""
        return "method", f.attr, recv
    return "", "", ""


def _params(fn: ast.FunctionDef | ast.AsyncFunctionDef, method: bool) -> list[str]:
    names = [a.arg for a in fn.args.posonlyargs + fn.args.args]
    return names[1:] if method and names and names[0] in ("self", "cls") else names


# -- reading the app's own functions: which parameters are text ------------------------------------------
class Index:
    """Which parameters of the app's own functions and classes end up shown as text."""

    def __init__(self) -> None:
        self.defs: dict[str, list[tuple[str, str | None, ast.AST, bool]]] = defaultdict(list)  # name -> (file, class, node, is method)
        self.slots: dict[tuple[str, str | None, str], dict] = {}     # (file, class, name) -> {position/keyword: kind}
        self.bases: dict[tuple[str, str], list[str]] = {}

    def add_file(self, file: str, tree: ast.Module) -> None:
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.defs[node.name].append((file, None, node, False))
            elif isinstance(node, ast.ClassDef):
                self.bases[(file, node.name)] = [b.id if isinstance(b, ast.Name) else b.attr if isinstance(b, ast.Attribute) else "" for b in node.bases]
                for sub in node.body:
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        static = any(isinstance(d, ast.Name) and d.id == "staticmethod" for d in sub.decorator_list)
                        self.defs[sub.name].append((file, node.name, sub, not static))
        top = {id(n) for n in tree.body} | {id(s) for n in tree.body if isinstance(n, ast.ClassDef) for s in n.body}
        for node in ast.walk(tree):          # functions defined inside functions: known in their own file only
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and id(node) not in top:
                self.defs[node.name].append((file, None, node, False))

    def lookup(self, file: str, kind: str, name: str, recv: str = "", cls: str | None = None) -> dict | None:
        """The text slots of a call, from the tables and from what was worked out."""
        if kind == "name":
            if name in NAMES:
                return NAMES[name]
            got = self._own(file, name, want_class=True) or self._own(file, name, want_class=False)
            return got
        if kind == "method":
            if name in BOX_METHODS and recv == "QMessageBox":
                return BOX_METHODS[name]
            if name in LOG_METHODS and recv in LOG_RECEIVERS:
                return None
            if name in METHODS:
                return METHODS[name]
            if name in NAMES and recv and recv[:1].islower() and recv not in ("self", "cls"):   # widgets.label(...)
                return NAMES[name]
            if name == "__init__" and recv == "" and cls:                                   # super().__init__(...)
                for base in self.bases.get((file, cls), []):
                    got = self.lookup(file, "name", base)
                    if got:
                        return got
                return None
            if name in GENERIC:
                return None
            return self._own_method(file, name)
        return None

    def _own(self, file: str, name: str, want_class: bool) -> dict | None:
        if want_class:
            cands = [(f, c) for f, c, _n, _m in self.defs.get("__init__", []) if c == name]
            keys = [(f, c, "__init__") for f, c in cands]
        else:
            keys = [(f, None, name) for f, c, _n, _m in self.defs.get(name, []) if c is None]
        return self._pick(file, keys)

    def _own_method(self, file: str, name: str) -> dict | None:
        keys = [(f, c, name) for f, c, _n, _m in self.defs.get(name, []) if c is not None]
        return self._pick(file, keys)

    def _pick(self, file: str, keys: list[tuple]) -> dict | None:
        here = [k for k in keys if k[0] == file]
        use = here or keys
        found = [self.slots[k] for k in use if k in self.slots]
        if not found or len(found) != len(use):      # some definition of that name shows no text: ambiguous
            return None if not found or len(use) > 1 else found[0]
        return found[0] if all(f == found[0] for f in found) else None

    def infer(self) -> None:
        """Until nothing new is learnt: a parameter passed straight on to a text slot is a text slot."""
        for _round in range(6):
            learnt = False
            for name, defs in list(self.defs.items()):
                for file, cls, fn, is_method in defs:
                    params = _params(fn, is_method)
                    if not params:
                        continue
                    sinks = _Sinks(self, file, cls)
                    for stmt in fn.body:
                        sinks.visit(stmt)
                    slots = dict(self.slots.get((file, cls, name), {}))
                    before = dict(slots)
                    for i, p in enumerate(params):
                        kind = sinks.names.get(p)
                        if kind:
                            slots[i] = kind
                            slots[p] = kind
                    if slots != before:
                        self.slots[(file, cls, name)] = slots
                        learnt = True
            if not learnt:
                break


def _slot_args(call: ast.Call, slots: dict) -> list[tuple[ast.AST, str]]:
    out: list[tuple[ast.AST, str]] = []
    first_done = False
    for i, a in enumerate(call.args):
        if isinstance(a, ast.Starred):
            break
        kind = slots.get(i)
        if kind == "first":
            if first_done:
                continue
            if isinstance(a, (ast.JoinedStr, ast.IfExp, ast.BoolOp)) or isinstance(a, ast.Constant) and isinstance(a.value, str) \
                    or (isinstance(a, ast.Call) and _callee(a)[1] in WRAPPED):
                first_done = True
                out.append((a, T))
            elif isinstance(a, ast.Name) and (len(call.args) == 1 or i == max(k for k in slots if isinstance(k, int) and slots[k] == "first")):
                first_done = True
                out.append((a, T))
        elif kind:
            out.append((a, kind))
    for k in call.keywords:
        if k.arg and slots.get(k.arg):
            out.append((k.value, slots[k.arg] if slots[k.arg] != "first" else T))
        elif k.arg and KW_ANY.search(k.arg):
            out.append((k.value, T))
    return out


class _Sinks(ast.NodeVisitor):
    """Names that go straight into a text slot, inside one function (functions inside it are not entered)."""

    def __init__(self, index: Index, file: str, cls: str | None):
        self.index, self.file, self.cls = index, file, cls
        self.names: dict[str, str] = {}
        self.returns: set[str] = set()       # local functions whose result goes into a text slot

    def visit_FunctionDef(self, node):   # noqa: N802
        return

    visit_AsyncFunctionDef = visit_Lambda = visit_FunctionDef

    def visit_Call(self, node: ast.Call):   # noqa: N802
        kind, name, recv = _callee(node)
        slots = self.index.lookup(self.file, kind, name, recv, self.cls)
        if not (kind == "method" and name in LOG_METHODS and recv in LOG_RECEIVERS) and name not in NOT_TEXT:
            for arg, k in _slot_args(node, slots or {}):
                self.expr(arg, k)
        self.generic_visit(node)

    def expr(self, node: ast.AST, kind: str) -> None:
        if isinstance(node, ast.Name):
            self.names.setdefault(node.id, kind)
        elif isinstance(node, ast.IfExp):
            self.expr(node.body, kind)
            self.expr(node.orelse, kind)
        elif isinstance(node, ast.BoolOp):
            for v in node.values:
                self.expr(v, kind)
        elif isinstance(node, ast.Call):
            ckind, cname, _recv = _callee(node)
            if ckind == "method" and cname == "join" and node.args and isinstance(node.args[0], ast.Name):
                self.names.setdefault(node.args[0].id, L)
            elif cname and cname not in WRAPPED:
                self.returns.add(cname)


# -- one file --------------------------------------------------------------------------------------------
class Wrapper:
    def __init__(self, file: str, source: bytes, index: Index, flow: bool = True, prose: bool | None = None):
        self.file, self.src, self.index, self.flow = file, source, index, flow
        self.prose = file.startswith(PROSE_UNDER) if prose is None else prose
        self.res = Result(file)
        self.tree = ast.parse(source)
        self.lines = source.split(b"\n")
        self.starts = [0]
        for ln in self.lines[:-1]:
            self.starts.append(self.starts[-1] + len(ln) + 1)
        self.edits: list[tuple[int, int, int, bytes]] = []     # (start, end, order, replacement)
        self.done: set[tuple[int, int]] = set()
        self.runtime = 0             # > 0 inside a function body
        self.cls: list[str] = []
        self.sinks: list[_Sinks] = []
        self.parents: dict[int, ast.AST] = {}
        for parent in ast.walk(self.tree):
            for child in ast.iter_child_nodes(parent):
                self.parents[id(child)] = parent

    # positions
    def pos(self, line: int, col: int) -> int:
        return self.starts[line - 1] + col

    def span(self, node: ast.AST) -> tuple[int, int]:
        return self.pos(node.lineno, node.col_offset), self.pos(node.end_lineno, node.end_col_offset)

    def text(self, node: ast.AST) -> str:
        a, b = self.span(node)
        return self.src[a:b].decode("utf-8")

    def note(self, node: ast.AST, what: str, why: str, after: str = "") -> None:
        shown = self.text(node)
        self.res.notes.append(Note(node.lineno, what, why, shown if len(shown) <= 200 else shown[:197] + "…", after))

    # walking
    def run(self) -> Result:
        if sys.version_info < (3, 12):
            self.res.error = "needs Python 3.12 or newer (positions inside f-strings)"
            return self.res
        clash = self._name_clash()
        if clash:
            self.res.error = clash
            return self.res
        self.block(self.tree.body, None)
        self.by_looks()
        if self.edits:
            self._add_import()
            self.res.new_source = self._apply()
            try:
                ast.parse(self.res.new_source)
            except SyntaxError as e:     # never write a file that does not read as Python
                self.res.error = f"the result would not be valid Python (line {e.lineno}): left alone"
                self.res.new_source = b""
                return self.res
            self.res.changed = self.res.new_source != self.src
        return self.res

    def _name_clash(self) -> str:
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Name) and node.id == FUNC and isinstance(node.ctx, ast.Store):
                return f"line {node.lineno}: the name {FUNC!r} is used for something else here: rename it first"
            if isinstance(node, ast.arg) and node.arg == FUNC:
                return f"line {node.lineno}: a parameter is called {FUNC!r}: rename it first"
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name == FUNC:
                return f"line {node.lineno}: something else is called {FUNC!r}: rename it first"
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for a in node.names:
                    if (a.asname or a.name) == FUNC and not (isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[-1] == MODULE):
                        return f"line {node.lineno}: {FUNC!r} is imported from somewhere else"
        return ""

    def block(self, body: list[ast.stmt], fn: ast.AST | None) -> None:
        for stmt in body:
            self.stmt(stmt)

    def stmt(self, node: ast.AST) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in node.args.defaults + [d for d in node.args.kw_defaults if d is not None]:
                self.walk(d)             # defaults are worked out at import time
            is_method = bool(self.cls) and self.runtime == 0
            self._defaults(node, is_method)
            sinks = _Sinks(self.index, self.file, self.cls[-1] if self.cls else None)
            for s in node.body:
                sinks.visit(s)
            self._flow_fixpoint(node, sinks)
            self.sinks.append(sinks)
            self.runtime += 1
            saved, self.cls = self.cls, self.cls if is_method else []
            for s in node.body:
                self.walk(s)
            self.cls = saved
            self.runtime -= 1
            self.sinks.pop()
            return
        if isinstance(node, ast.ClassDef):
            self.cls.append(node.name)
            saved, self.runtime = self.runtime, 0     # a class body runs when the module is loaded
            for s in node.body:
                self.stmt(s) if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else self.walk(s)
            self.runtime = saved
            self.cls.pop()
            return
        self.walk(node)

    def _defaults(self, fn, is_method: bool) -> None:
        """A text parameter with a default ("Search") gets that default when the app starts."""
        key = (self.file, self.cls[-1] if is_method else None, fn.name)
        slots = self.index.slots.get(key) or (NAMES.get(self.cls[-1]) if is_method and fn.name == "__init__" else None) or {}
        pos = fn.args.posonlyargs + fn.args.args
        pairs = list(zip(pos[len(pos) - len(fn.args.defaults):], fn.args.defaults)) + \
            [(a, d) for a, d in zip(fn.args.kwonlyargs, fn.args.kw_defaults) if d is not None]
        for a, d in pairs:
            if slots.get(a.arg) and isinstance(d, ast.Constant) and isinstance(d.value, str) and not looks_like_key(d.value):
                saved, self.runtime = self.runtime, 0
                self.literal(d, f"the default of the parameter {a.arg}")
                self.runtime = saved

    def _flow_fixpoint(self, fn: ast.AST, sinks: _Sinks) -> None:
        """A name set from another name that is shown is shown too (a = b; show(a))."""
        if not self.flow:
            sinks.names.clear()
            sinks.returns.clear()
            return
        params = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
        for p in params:
            sinks.names.pop(p, None)     # a parameter is wrapped where the function is called
        for _ in range(4):
            before = len(sinks.names)
            for node in _walk_shallow(fn):
                if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                        and node.targets[0].id in sinks.names:
                    sinks.expr(node.value, sinks.names[node.targets[0].id])
            for p in params:
                sinks.names.pop(p, None)
            if len(sinks.names) == before:
                break

    def walk(self, node: ast.AST) -> None:
        """Visit a statement or expression, looking for places where text is shown."""
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            self.stmt(node)
            return
        if isinstance(node, ast.Lambda):
            self.runtime += 1
            self.walk(node.body)
            self.runtime -= 1
            return
        if isinstance(node, ast.Call):
            self.call(node)
            return
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            self.assign(node)
        elif isinstance(node, ast.Return) and node.value is not None and self.flow:
            fn = self._enclosing_function(node)
            if fn is not None and self._returns_text(fn):
                self.text_expr(node.value, T, via="a returned value")
        elif isinstance(node, ast.Dict) and self.runtime:
            for k, v in zip(node.keys, node.values):
                if isinstance(k, ast.Constant) and k.value in DICT_KEYS:
                    self.text_expr(v, T, via=f"the {k.value!r} of a dict")
        for child in ast.iter_child_nodes(node):
            self.walk(child)

    def _enclosing_function(self, node: ast.AST):
        p = self.parents.get(id(node))
        while p is not None and not isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            p = self.parents.get(id(p))
        return p if isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef)) else None

    def _returns_text(self, fn) -> bool:
        if not hasattr(self, "_text_returners"):
            names: set[str] = set()
            for sub in ast.walk(self.tree):
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    s = _Sinks(self.index, self.file, None)
                    for st in sub.body:
                        s.visit(st)
                    names |= s.returns
            defined = Counter(n.name for n in ast.walk(self.tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
            self._text_returners = {n for n in names if defined.get(n) == 1 and n not in GENERIC}
        return fn.name in self._text_returners

    def assign(self, node) -> None:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        if node.value is None:
            return
        for t in targets:
            if isinstance(t, ast.Attribute) and t.attr in ATTR_TEXT:
                self.text_expr(node.value, ATTR_TEXT[t.attr], via=f".{t.attr}")
            elif isinstance(t, ast.Name) and self.sinks and t.id in self.sinks[-1].names:
                self.text_expr(node.value, self.sinks[-1].names[t.id], via=f"the variable {t.id}")

    def call(self, node: ast.Call) -> None:
        kind, name, recv = _callee(node)
        if name in WRAPPED and (kind == "name" or recv == MODULE):
            return                       # already done: nothing inside is touched
        if kind == "method" and name in LOG_METHODS and recv in LOG_RECEIVERS:
            return
        cls = self.cls[-1] if self.cls else None
        slots = self.index.lookup(self.file, kind, name, recv, cls)
        handled: set[int] = set()
        if name not in NOT_TEXT:
            for arg, k in _slot_args(node, slots or {}):
                handled.add(id(arg))
                self.text_expr(arg, k, via=f"{name}()")
        # view.answer.append("…"), parts.append("…") when parts is joined into something shown
        if kind == "method" and name in ("append", "insert", "extend") and node.args:
            base = node.func.value
            is_attr = isinstance(base, ast.Attribute) and ATTR_TEXT.get(base.attr) == L
            is_list = isinstance(base, ast.Name) and self.sinks and self.sinks[-1].names.get(base.id) == L
            if is_attr or is_list:
                arg = node.args[-1]
                handled.add(id(arg))
                self.text_expr(arg, L if name == "extend" else T, via="a line added to a shown list")
        for child in ast.iter_child_nodes(node):
            if id(child) not in handled:
                self.walk(child)
            else:
                self._walk_inside(child)

    def _walk_inside(self, node: ast.AST) -> None:
        """Calls nested inside an argument that was handled as text still have slots of their own."""
        for sub in ast.iter_child_nodes(node):
            if isinstance(sub, ast.Call):
                self.call(sub)
            elif not isinstance(sub, (ast.JoinedStr, ast.Constant)):
                self._walk_inside(sub)

    # text found by what it looks like, in no known place
    def _context(self, node: ast.AST) -> tuple[str, str]:
        """(verdict, detail) for a literal in no known place: "text", "no" (never text), "pieces" (joined with +),
        "error" (the words of an exception), "import" (worked out when the app starts)."""
        inside_fn, verdict, detail = False, "text", ""
        q, first_call = node, True
        while q is not None:
            pp = self.parents.get(id(q))
            if pp is None:
                break
            if isinstance(pp, (ast.JoinedStr, ast.FormattedValue)):
                return "no", "part of an f-string"
            if isinstance(pp, ast.Expr) and q is node:
                return "no", "a docstring"
            if isinstance(pp, (ast.Compare, ast.Assert, ast.Global, ast.Nonlocal)) or (isinstance(pp, ast.Subscript) and pp.slice is q) \
                    or (isinstance(pp, ast.Dict) and any(k is q for k in pp.keys)) or isinstance(pp, (ast.match_case,)):
                return "no", "compared or used as a key"
            if isinstance(pp, ast.arguments) or (isinstance(pp, (ast.FunctionDef, ast.AsyncFunctionDef)) and (q is pp.returns or q in pp.decorator_list)) \
                    or (isinstance(pp, ast.arg)) or (isinstance(pp, ast.AnnAssign) and q is pp.annotation):
                return "no", "a default, an annotation or a decorator"
            if isinstance(pp, ast.BinOp) and isinstance(pp.op, ast.Add) and verdict == "text":
                verdict, detail = "pieces", ""
            if isinstance(pp, ast.Raise) and verdict == "text":
                verdict = "error"
            if isinstance(pp, ast.Call) and first_call and q is not pp.func:
                first_call = False
                kind, name, recv = _callee(pp)
                if name in WRAPPED or (name in LOG_METHODS and recv in LOG_RECEIVERS) or name in NOT_TEXT:
                    return "no", f"given to {name}()"
                if name.endswith(("Error", "Exception", "Warning")) and verdict == "text":
                    verdict = "error"
                detail = detail or f"{recv + '.' if recv else ''}{name}()"
            if isinstance(pp, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                inside_fn = True
            q = pp
        return (verdict if inside_fn else "import"), detail

    def by_looks(self) -> None:
        """Wrap what reads like a sentence and sits where the tables do not reach (a returned value, a line of a
        list, a cell of a row). Only in the screens (``self.prose``): elsewhere such text is listed, not changed."""
        taken = sorted((a, b) for a, b, _o, _n in self.edits if b > a)
        for node in ast.walk(self.tree):
            is_const = isinstance(node, ast.Constant) and isinstance(node.value, str)
            if not is_const and not isinstance(node, ast.JoinedStr):
                continue
            key = self.span(node)
            if key in self.done or any(a <= key[0] and key[1] <= b for a, b in taken):
                continue
            s = node.value if is_const else "".join(v.value for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str))
            if not reads_like_text(s):
                continue
            verdict, where = self._context(node)
            if verdict == "no":
                continue
            where = where or "a plain value"
            if verdict == "import":
                if isinstance(self.parents.get(id(node)), ast.Expr):
                    continue
                self.done.add(key)
                self.note(node, "unknown", "set when the app starts (module or class level): if people see it, mark it N_() and call tr() where it is shown")
                continue
            if verdict == "error":
                self.done.add(key)
                self.note(node, "unknown", f"the words of an error ({where}): wrap by hand if people see them")
                continue
            if not self.prose:
                self.done.add(key)
                self.note(node, "unknown", f"reads like text, in {where}: not a screen file, so left for a person")
                continue
            if verdict == "pieces":
                top = node
                while isinstance(self.parents.get(id(top)), ast.BinOp) and isinstance(self.parents[id(top)].op, ast.Add):
                    top = self.parents[id(top)]
                self.human(top, "pieces joined with +: write it as one sentence with {placeholders}")
                continue
            before = len(self.edits)
            self.runtime = 1             # _context() has checked that this runs inside a function
            via = f"by its looks, in {where}"
            if is_const:
                self.literal(node, via)
            else:
                self.fstring(node, via)
            if len(self.edits) > before:
                self.res.notes.append(Note(node.lineno, "looks", via, self.res.notes[-1].text if self.res.notes else ""))
                parent = self.parents.get(id(node))
                if isinstance(parent, (ast.List, ast.Tuple)):     # the other headings of the same row
                    for sib in parent.elts:
                        if isinstance(sib, ast.Constant) and isinstance(sib.value, str) and sib.value[:1].isupper() \
                                and self.span(sib) not in self.done and not looks_like_key(sib.value):
                            self.literal(sib, "beside a text found by its looks")
            self.runtime = 0

    # a text expression
    def text_expr(self, node: ast.AST, kind: str, via: str) -> None:
        if kind in (L, P):
            if isinstance(node, (ast.List, ast.Tuple)):
                for e in node.elts:
                    if kind == P:
                        if isinstance(e, (ast.Tuple, ast.List)) and len(e.elts) >= 2:
                            self.text_expr(e.elts[1], T, via)
                    else:
                        self.text_expr(e, T, via)
            elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
                self.text_expr(node.left, kind, via)
                self.text_expr(node.right, kind, via)
            elif isinstance(node, ast.IfExp):
                self.text_expr(node.body, kind, via)
                self.text_expr(node.orelse, kind, via)
            return
        if isinstance(node, ast.Constant):
            if isinstance(node.value, str):
                self.literal(node, via)
        elif isinstance(node, ast.JoinedStr):
            self.fstring(node, via)
        elif isinstance(node, ast.IfExp):
            self.text_expr(node.body, kind, via)
            self.text_expr(node.orelse, kind, via)
        elif isinstance(node, ast.BoolOp):
            for v in node.values:
                self.text_expr(v, kind, via)
        elif isinstance(node, ast.NamedExpr):
            self.text_expr(node.value, kind, via)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod) and isinstance(node.left, ast.Constant) \
                and isinstance(node.left.value, str):
            self.literal(node.left, via + ", filled with %")
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            if any(isinstance(n, ast.Constant) and isinstance(n.value, str) and not looks_like_key(n.value) for n in ast.walk(node)) \
                    or any(isinstance(n, ast.JoinedStr) for n in ast.walk(node)):
                self.human(node, "pieces joined with +: write it as one sentence with {placeholders}")
        elif isinstance(node, ast.Call):
            ckind, cname, _recv = _callee(node)
            if ckind == "method" and cname == "format" and isinstance(node.func.value, ast.Constant) \
                    and isinstance(node.func.value.value, str):
                self.literal(node.func.value, via + ", filled with .format()")
            elif ckind == "method" and cname == "join" and node.args and isinstance(node.args[0], (ast.List, ast.Tuple)):
                self.text_expr(node.args[0], L, via)

    def human(self, node: ast.AST, why: str) -> None:
        key = self.span(node)
        if key not in self.done:
            self.done.add(key)
            self.note(node, "human", why)

    def literal(self, node: ast.Constant, via: str) -> None:
        key = self.span(node)
        if key in self.done:
            return
        self.done.add(key)
        s = node.value
        why = looks_like_key(s)
        if why:
            if why != "no words":
                self.note(node, "human" if "for a person" in why else "skip", why)
            return
        if self.text(node)[:1] in "bB" or self.text(node)[:2].lower() in ("rb", "br"):
            return
        if not self.runtime:
            self.note(node, "import-time", f"{via}: set when the app starts, before the language is known. Mark it N_(\"…\") and call tr() where it is shown")
            return
        indirect = via.startswith(("the variable", "a returned"))
        if _is_single_lower_word(s) and indirect:
            self.note(node, "skip", f"{via}: one lower-case word, more likely a key than a text")
            return
        a, b = key
        self.edits.append((a, a, 1, f"{FUNC}(".encode()))
        self.edits.append((b, b, 0, b")"))
        self.note(node, "wrap", via, f"{FUNC}({self.text(node)})")
        if _is_single_lower_word(s) or indirect:
            self.note(node, "suspicious", f"{via}: check that this is text for people" if indirect else "one lower-case word: check that it is text and not a key")
        elif s != s.strip(" ") or s.strip()[:1] in "·,;:)" :
            self.note(node, "suspicious", "a piece of a sentence (it starts or ends with a space or a separator): better one whole sentence")

    def fstring(self, node: ast.JoinedStr, via: str) -> None:
        key = self.span(node)
        if key in self.done:
            return
        self.done.add(key)
        consts = "".join(v.value for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str))
        if not any(c.isalpha() for c in consts):
            return                       # only values and punctuation: f"{n:,}", f"@{handle}"
        why = looks_like_key(consts) if _HEAVY_MARKUP.search(consts) or "{" in consts and ";" in consts else ""
        if why:
            self.note(node, "human" if "for a person" in why else "skip", why)
            return
        if not self.runtime:
            self.note(node, "import-time", f"{via}: an f-string worked out when the app starts")
            return
        raw = self.text(node)
        if re.match(r"(?i)[a-z]*r[a-z]*['\"]", raw) and "\\" in raw:
            self.human(node, "a raw f-string")
            return
        names: dict[str, str] = {}       # expression source -> placeholder name
        parts: list[str] = []
        fields = [v for v in node.values if isinstance(v, ast.FormattedValue)]
        for v in node.values:
            if isinstance(v, ast.Constant):
                parts.append(str(v.value).replace("{", "{{").replace("}", "}}") if fields else str(v.value))
                continue
            problem = _complex(v)
            if problem:
                self.done.discard(key)
                self.human(node, problem)
                return
            src = self.text(v.value)
            if "\n" in src:
                self.done.discard(key)
                self.human(node, "a value that runs over several lines")
                return
            name = names.get(src)
            if name is None:
                name = _unique(_placeholder(v.value), set(names.values()))
                names[src] = name
            conv = {-1: "", 115: "!s", 114: "!r", 97: "!a"}[v.conversion]
            spec = "".join(str(c.value) for c in v.format_spec.values) if v.format_spec is not None else ""
            parts.append("{" + name + conv + (":" + spec if spec else "") + "}")
        new = f"{FUNC}({_quote(''.join(parts))}" + "".join(f", {n}={s}" for s, n in names.items()) + ")"
        a, b = key
        self.edits.append((a, b, 0, new.encode("utf-8")))
        self.note(node, "fstring", via, new)
        first, last = node.values[0], node.values[-1]
        head = first.value if isinstance(first, ast.Constant) else "x"
        tail = last.value if isinstance(last, ast.Constant) else "x"
        if head[:1] == " " or tail[-1:] == " " or head.strip()[:1] in ("·", ",", ";", ":", ")"):
            self.note(node, "suspicious", "a piece of a sentence (it starts or ends with a space or a separator): better one whole sentence")

    # writing
    def _add_import(self) -> None:
        for node in self.tree.body:
            if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[-1] == MODULE and any((a.asname or a.name) == FUNC for a in node.names):
                return
            if isinstance(node, ast.ImportFrom) and node.module is None and any(a.name == MODULE for a in node.names):
                pass                     # "from . import i18n" is there, but the code calls tr() by its own name
        parts = Path(self.file).as_posix().split("/")
        if PACKAGE in parts:
            depth = len(parts) - parts.index(PACKAGE) - 1
            line = f"from {'.' * depth}{MODULE} import {FUNC}"
        else:
            line = f"from {PACKAGE}.{MODULE} import {FUNC}"
        last = None
        for i, node in enumerate(self.tree.body):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                last = node
            elif i == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                last = last or node      # the docstring: an import goes after it at the earliest
            elif last is not None and isinstance(last, (ast.Import, ast.ImportFrom)):
                break
            elif not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)):
                break
        nl = b"\r\n" if self.src.count(b"\r\n") > self.src.count(b"\n") / 2 else b"\n"
        if last is None:
            at = 0
        else:
            at = self.starts[last.end_lineno] if last.end_lineno < len(self.starts) else len(self.src)
            if at == len(self.src) and not self.src.endswith(b"\n"):
                self.edits.append((at, at, 2, nl + line.encode() + nl))
                self.res.import_added = True
                return
        self.edits.append((at, at, 2, line.encode() + nl))
        self.res.import_added = True

    def _apply(self) -> bytes:
        out = bytearray(self.src)
        for a, b, _order, new in sorted(self.edits, key=lambda e: (e[0], e[2]), reverse=True):
            out[a:b] = new
        return bytes(out)


def _walk_shallow(fn: ast.AST):
    """Every node of a function, not entering the functions defined inside it."""
    todo = list(ast.iter_child_nodes(fn))
    while todo:
        node = todo.pop()
        yield node
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            todo.extend(ast.iter_child_nodes(node))


def _complex(v: ast.FormattedValue) -> str:
    """Why the value of an f-string cannot simply become a placeholder ("" when it can)."""
    if v.format_spec is not None and any(not isinstance(c, ast.Constant) for c in v.format_spec.values):
        return "a format worked out inside the braces"
    parents: dict[int, ast.AST] = {}
    for p in ast.walk(v.value):
        for c in ast.iter_child_nodes(p):
            parents[id(c)] = p
    for n in ast.walk(v.value):
        if isinstance(n, ast.IfExp):
            words = [c.value for c in ast.walk(n) if isinstance(c, ast.Constant) and isinstance(c.value, str)]
            if any(w in ("s", "es", "") for w in words) and len(words) <= 2 and all(len(w) <= 2 for w in words):
                return "a plural built by hand ('s' if n != 1): use ntr(\"{n} thing\", \"{n} things\", n)"
            return "words chosen inside the braces (… if … else …): write two whole sentences"
        if isinstance(n, (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.JoinedStr, ast.Await,
                          ast.Yield, ast.YieldFrom, ast.NamedExpr, ast.Starred)):
            return "code inside the braces that is more than a value"
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and any(ch.isalpha() for ch in n.value):
            p = parents.get(id(n))
            is_key = isinstance(p, ast.Subscript) and p.slice is n
            is_get = isinstance(p, ast.Call) and isinstance(p.func, ast.Attribute) and p.func.attr in ("get", "strftime", "toString", "pop", "value", "data") \
                and p.args and p.args[0] is n
            if not (is_key or is_get) and not looks_like_key(n.value):
                return "words inside the braces: write it as whole sentences"
            if not (is_key or is_get) and " " in n.value.strip():
                return "words inside the braces: write it as whole sentences"
    return ""


def _placeholder(node: ast.AST) -> str:
    """A short, sensible name for a value: a bare variable keeps its name."""
    name = "value"
    if isinstance(node, ast.Name):
        name = node.id
    elif isinstance(node, ast.Attribute):
        name = node.attr
    elif isinstance(node, ast.Subscript):
        s = node.slice
        if isinstance(s, ast.Constant) and isinstance(s.value, str) and s.value.isidentifier():
            name = s.value
        elif isinstance(s, ast.Constant) and isinstance(s.value, int) and not isinstance(s.value, bool):
            name = f"{_placeholder(node.value)}{s.value}" if s.value >= 0 else _placeholder(node.value)
        else:
            name = _placeholder(node.value)
    elif isinstance(node, ast.Call):
        fname = node.func.id if isinstance(node.func, ast.Name) else node.func.attr if isinstance(node.func, ast.Attribute) else ""
        if fname == "len":
            name = "count"
        elif fname in ("str", "int", "float", "round", "abs", "max", "min", "repr", "esc", "escape", "sorted", "flatten", "elide") and node.args:
            name = _placeholder(node.args[0])
        elif fname == "get" and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str) \
                and node.args[0].value.isidentifier():
            name = node.args[0].value
        elif fname in ("strip", "lower", "upper", "title", "capitalize", "rstrip", "lstrip", "toString", "text", "name") \
                and isinstance(node.func, ast.Attribute):
            name = _placeholder(node.func.value) if fname not in ("text", "name") else fname
        elif fname:
            name = _PREFIX_STRIP.sub("", fname) or "value"
            inner = _placeholder(node.args[0]) if len(node.args) == 1 and not node.keywords else ""
            if len(inner) >= 3 and inner != "value" and (name in ("count", "human", "short", "value") or len(name) < 3):
                name = inner             # human_count(viewers) -> {viewers}
    elif isinstance(node, ast.BinOp):
        left = _placeholder(node.left)
        name = left if left != "value" else _placeholder(node.right)
    elif isinstance(node, ast.UnaryOp):
        name = _placeholder(node.operand)
    name = name.strip("_") or "value"
    if name.isupper():
        name = name.lower()          # APP_NAME -> {app_name}
    if not name.isidentifier() or keyword.iskeyword(name) or name in ("ctx", "self", "cls"):
        name = "value"
    return name


def _unique(name: str, taken: set[str]) -> str:
    if name not in taken:
        return name
    i = 2
    while f"{name}{i}" in taken:
        i += 1
    return f"{name}{i}"


# -- the whole run ---------------------------------------------------------------------------------------
def files_under(paths: list[str], root: Path = ROOT) -> list[Path]:
    out: list[Path] = []
    for p in paths:
        path = (root / p) if not Path(p).is_absolute() else Path(p)
        if path.is_dir():
            out += sorted(q for q in path.rglob("*.py") if "__pycache__" not in q.parts)
        elif path.suffix == ".py" and path.exists():
            out.append(path)
    keep = []
    for q in out:
        rel = q.resolve().relative_to(root.resolve()).as_posix() if q.resolve().is_relative_to(root.resolve()) else q.as_posix()
        if rel in EXCLUDE or rel.startswith("tests/") or "/tests/" in rel or Path(rel).name.startswith("test_"):
            continue
        keep.append(q)
    return keep


def build_index(root: Path = ROOT, extra: dict[str, bytes] | None = None) -> Index:
    """Read every file of the package (and ``extra``: {name: source}) to learn which parameters are text."""
    index = Index()
    for path in sorted((root / PACKAGE).rglob("*.py")) if (root / PACKAGE).is_dir() else []:
        if "__pycache__" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        if rel in ("tthostkit/i18n.py",):
            continue
        try:
            index.add_file(rel, ast.parse(path.read_bytes()))
        except SyntaxError:
            continue
    for rel, src in (extra or {}).items():
        index.add_file(rel, ast.parse(src))
    index.infer()
    return index


def wrap_source(source: bytes | str, file: str = "tthostkit/ui/example.py", index: Index | None = None, flow: bool = True,
                prose: bool | None = None) -> Result:
    """Wrap one source. For tests and for use from other tools: nothing is read from or written to disk
    unless an index is built from the real tree by the caller."""
    data = source.encode("utf-8") if isinstance(source, str) else source
    if index is None:
        index = Index()
        index.add_file(file, ast.parse(data))
        index.infer()
    return Wrapper(file, data, index, flow, prose).run()


def report_text(results: list[Result]) -> str:
    out: list[str] = []
    tot = Counter()
    for r in results:
        for n in r.notes:
            tot[n.what] += 1
    out.append("i18n_wrap report")
    out.append(f"files read: {len(results)}; files that change: {sum(1 for r in results if r.changed)}")
    out.append(f"literals wrapped: {tot['wrap']}; f-strings converted: {tot['fstring']}; left for a person: {tot['human']}; "
               f"set at import time: {tot['import-time']}; skipped as not text: {tot['skip']}; wrapped but worth a look: {tot['suspicious']}; "
               f"found by their looks among the wrapped: {tot['looks']}; reads like text but left alone: {tot['unknown']}")
    for r in results:
        if not r.notes and not r.error:
            continue
        out.append("")
        out.append(f"== {r.file}" + (f"   NOT CHANGED: {r.error}" if r.error else ""))
        for what, title in (("human", "for a person"), ("import-time", "set at import time"), ("suspicious", "wrapped, worth a look"),
                            ("unknown", "reads like text, left alone"), ("skip", "skipped"), ("looks", "wrapped by their looks"),
                            ("fstring", "f-strings converted"), ("wrap", "wrapped")):
            rows = [n for n in r.notes if n.what == what]
            if rows:
                out.append(f"  -- {title} ({len(rows)})")
                for n in rows:
                    out.append(f"  {n.line}: {n.text}" + (f"\n        -> {n.after}" if n.after and what == "fstring" else "") + (f"    [{n.why}]" if what != "wrap" else ""))
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Wrap user-visible text in tr(...).")
    ap.add_argument("paths", nargs="*", default=[PACKAGE], help="files or folders (default: the whole package)")
    ap.add_argument("--dry-run", action="store_true", help="change nothing; print what would change")
    ap.add_argument("--report", help="write the full report here (default: a file in the temp folder)")
    ap.add_argument("--samples", type=int, default=4, help="changes to print per file in a dry run")
    ap.add_argument("--no-flow", action="store_true", help="only literals written straight into a call; no variables, no returned values")
    ap.add_argument("--prose", choices=("ui", "all", "off"), default="ui",
                    help="also wrap what reads like a sentence in no known place: in the screens (default), everywhere, nowhere")
    ap.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    root = Path(args.root)
    index = build_index(root)
    results: list[Result] = []
    for path in files_under(args.paths, root):
        rel = path.resolve().relative_to(root.resolve()).as_posix()
        src = path.read_bytes()
        try:
            w = Wrapper(rel, src, index, flow=not args.no_flow, prose={"ui": None, "all": True, "off": False}[args.prose])
            res = w.run()
        except SyntaxError as e:
            res = Result(rel, error=f"cannot be read as Python: {e}")
            results.append(res)
            continue
        results.append(res)
        if res.changed and not args.dry_run:
            path.write_bytes(res.new_source)
    tot = Counter(n.what for r in results for n in r.notes)
    print(f"{'file':44} {'wrap':>5} {'f-str':>5} {'person':>6} {'import':>6} {'check':>5} {'skip':>5} {'left':>5}")
    for r in results:
        row = (r.count("wrap"), r.count("fstring"), r.count("human"), r.count("import-time"), r.count("suspicious"), r.count("skip"),
               r.count("unknown"))
        if any(row) or r.error:
            print(f"{r.file[-44:]:44} {row[0]:5} {row[1]:5} {row[2]:6} {row[3]:6} {row[4]:5} {row[5]:5} {row[6]:7}" + (f"   NOT CHANGED: {r.error}" if r.error else ""))
            if args.dry_run and args.samples:
                for n in [n for n in r.notes if n.what in ("wrap", "fstring")][:args.samples]:
                    print(f"      {n.line}: {n.text[:70]}  ->  {n.after[:90]}")
    print(f"\n{len(results)} files read, {sum(1 for r in results if r.changed)} {'would change' if args.dry_run else 'changed'}; "
          f"{tot['wrap']} literals wrapped, {tot['fstring']} f-strings converted, {tot['human']} left for a person, "
          f"{tot['import-time']} set at import time, {tot['suspicious']} wrapped but worth a look, {tot['skip']} skipped as not text, "
          f"{tot['looks']} of the wrapped were found by their looks, {tot['unknown']} read like text but were left alone, "
          f"{sum(1 for r in results if r.error)} files not changed because of a fault")
    target = Path(args.report) if args.report else Path(tempfile.gettempdir()) / "tthostkit_i18n_wrap_report.txt"
    target.write_text(report_text(results), encoding="utf-8")
    print(f"full report: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
