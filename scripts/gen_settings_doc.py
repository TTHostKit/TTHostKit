"""Generate docs/settings.md from the settings schema (run after changing settings_schema.py)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tiktokwatch.settings_schema import EVENT_KINDS, SCHEMA  # noqa: E402


def fmt_default(f) -> str:
    if f.type == "bool":
        return "On" if f.default else "Off"
    if f.type == "choice":
        return dict(f.choices).get(f.default, str(f.default))
    if f.default in ("", None):
        return "auto"
    return f"{f.default}{f.suffix}"


def main() -> None:
    out = ["# Settings reference", "",
           "Every setting lives on the **Settings** page and saves as you change it. This page is generated from "
           "`tiktokwatch/settings_schema.py`.", "",
           "**Per-account** settings can be overridden for one account under **Accounts → Overrides**. "
           "**Restart** means the change applies after restarting the app.", ""]
    for s in SCHEMA:
        out += [f"## {s.title}", ""]
        rows = [f for f in s.fields if f.group != "Events"]
        if rows:
            out += ["| Setting | Default | Notes |", "|---|---|---|"]
            for f in rows:
                tags = []
                if f.per_account:
                    tags.append("per-account")
                if f.restart:
                    tags.append("restart")
                note = (f.help or "").replace("|", "/")
                if tags:
                    note = (note + " " if note else "") + "_(" + ", ".join(tags) + ")_"
                out.append(f"| {f.label} | {fmt_default(f)} | {note} |")
            out.append("")
        if any(f.group == "Events" for f in s.fields):
            from tiktokwatch.settings_schema import _EVENT_DEFAULTS
            out += ["### Per-event notifications", "", "| Event | Windows toast | Phone (ntfy) | ntfy priority |",
                    "|---|---|---|---|"]
            for k, lab in EVENT_KINDS:
                t, n, p = _EVENT_DEFAULTS[k]
                out.append(f"| {lab} | {'On' if t else 'Off'} | {'On' if n else 'Off'} | {p} |")
            out.append("")
    (ROOT / "docs" / "settings.md").write_text("\n".join(out), encoding="utf-8")
    print("wrote docs/settings.md")


if __name__ == "__main__":
    main()
