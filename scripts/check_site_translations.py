"""Check one language's website translations before they are built (docs/translating.md, section 9).

    .venv/Scripts/python -X utf8 scripts/check_site_translations.py <code>

Checks the page texts (scripts/site_i18n/pages/<code>.json: every English text of the feature, privacy and download
pages has a translation) and the documents (scripts/site_docs/<code>/<name>.md: the same structure line for line as
docs/<name>). Prints what is wrong and exits with 1 if anything is."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site as b  # noqa: E402  the same checks the build makes


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in b.LANGS or sys.argv[1] == "en":
        sys.exit(f"usage: check_site_translations.py <code>   (one of: {' '.join(b.LANGS[1:])})")
    code = sys.argv[1]
    problems = []
    segs = json.loads((b.I18N / "page-segments-en.json").read_text(encoding="utf-8"))
    path = b.I18N / "pages" / f"{code}.json"
    if not path.is_file():
        problems.append(f"missing {path.relative_to(b.ROOT)}")
    else:
        tr = json.loads(path.read_text(encoding="utf-8"))
        missing = [s for s in segs if s not in tr]
        empty = [s for s in segs if s in tr and not str(tr[s]).strip()]
        extra = [s for s in tr if s not in segs]
        if missing:
            problems.append(f"{len(missing)} text(s) not translated, e.g. {missing[0]!r}")
        if empty:
            problems.append(f"{len(empty)} empty translation(s), e.g. {empty[0]!r}")
        if extra:
            problems.append(f"{len(extra)} key(s) that are not English texts of these pages, e.g. {extra[0]!r} (remove them)")
    for name in b.DOC_OF.values():
        if not b.doc_ok(code, name):
            problems.append(f"docs/{name}: scripts/site_docs/{code}/{name} is missing or not line for line like the English")
    if problems:
        print(f"{code}: NOT OK")
        for p in problems:
            print("  - " + p)
        return 1
    print(f"{code}: OK ({len(segs)} page texts, {len(b.DOC_OF)} documents)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
