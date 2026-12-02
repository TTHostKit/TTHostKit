"""Fail on what a static check can prove is wrong: undefined names, syntax errors, bad string formats.

    python scripts/check_code.py

Unused imports and unused local names are listed by pyflakes too; they are untidy, not wrong, and
are left out here so that the check only ever fails for a real fault."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUIET = ("imported but unused", "assigned to but never used", "redefinition of unused", "unable to detect undefined names")


def main() -> int:
    out = subprocess.run([sys.executable, "-m", "pyflakes", "tthostkit", "scripts", "tests", "launch.pyw"],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    bad = [ln for ln in (out.stdout + out.stderr).splitlines() if ln.strip() and not any(q in ln for q in QUIET)]
    # the list of texts for translators (tthostkit/locale/en.json) must match the code
    texts = subprocess.run([sys.executable, "-X", "utf8", "scripts/i18n_extract.py", "--check"],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if texts.returncode:
        bad += [ln for ln in (texts.stdout + texts.stderr).splitlines() if ln.strip()]
    print("\n".join(bad) if bad else "static check: nothing wrong")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
