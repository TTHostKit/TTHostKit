"""Take the app screenshots that the front page shows, in every language of the site.

For each language the app is run on the demo data with TTHOSTKIT_LANG set to that language (docs/translating.md,
step 8), and the pictures the front page uses are copied to docs/images/<code>/. scripts/build_site.py then shows
them on that language's front page. The full run for each language is kept in the system temp folder, not the repository.

Once, first: build the demo data.
    .venv\\Scripts\\python -X utf8 scripts\\demo_seed.py <demo_dir>

Then, from the project folder (all languages, or only the ones named):
    .venv\\Scripts\\python -X utf8 scripts\\make_screenshots_i18n.py <demo_dir> [code ...]
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = ROOT / ".venv" / "Scripts" / "python.exe"
sys.path.insert(0, str(ROOT / "scripts"))
from build_site import HOME_PICS, LANGS  # noqa: E402  the same list the site is built from

# The site's picture name -> the name the app gives its screen (scripts/build_site.py uses the first)
APP_NAME = {"dark_analytics_giving.png": "dark_insights_giving.png",
            "dark_analytics_overview.png": "dark_insights_overview.png"}


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    demo = Path(sys.argv[1]).resolve()
    codes = sys.argv[2:] or LANGS[1:]
    settings = demo / "settings"
    if not settings.is_dir():
        sys.exit(f"No demo data in {demo}: run scripts/demo_seed.py on it first.")
    temp = Path(tempfile.gettempdir()) / "tthostkit_screens"
    for code in codes:
        if code == "en" or code not in LANGS:
            print(f"skipped {code}: not a translated language")
            continue
        out = temp / code
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        env = {**os.environ, "TTHOSTKIT_SETTINGS_DIR": str(settings), "TTHOSTKIT_DEMO": "1", "TTHOSTKIT_LANG": code}
        subprocess.run([str(PY), "-X", "utf8", "-m", "tthostkit", "--no-engine", "--screenshots", str(out)],
                       cwd=ROOT, env=env, check=True)
        dest = ROOT / "docs" / "images" / code
        dest.mkdir(parents=True, exist_ok=True)
        missing = []
        for name in HOME_PICS:
            source = out / APP_NAME.get(name, name)
            if source.is_file():
                shutil.copy2(source, dest / name)
            else:
                missing.append(name)
        print(f"{code}: {len(HOME_PICS) - len(missing)} of {len(HOME_PICS)} pictures" + (f", missing {missing}" if missing else ""))


if __name__ == "__main__":
    main()
