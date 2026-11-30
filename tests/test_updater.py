"""Updater logic: version comparison, archive layout, file replacement and rollback safety."""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

from tiktokwatch import updater


def test_version_compare():
    assert updater.is_newer("v1.0.1", "1.0.0")
    assert updater.is_newer("1.1", "1.0.9")
    assert not updater.is_newer("v1.0.0", "1.0.0")
    assert not updater.is_newer("0.9.9", "1.0.0")
    assert updater.parse_version("v2.3.4-beta1") == (2, 3, 4)


def _zip(files: dict[str, str], prefix: str = "tthostkit-tthostkit-abc123/") -> zipfile.ZipFile:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, body in files.items():
            z.writestr(prefix + name, body)
    buf.seek(0)
    return zipfile.ZipFile(buf)


def test_extract_root_finds_package_folder():
    z = _zip({"tiktokwatch/__init__.py": '__version__ = "9.9.9"', "README.md": "x"})
    assert updater._extract_root(z) == "tthostkit-tthostkit-abc123/"


def test_copy_tree_replaces_code_but_keeps_venv_and_screens(tmp_path: Path):
    src, dst = tmp_path / "new", tmp_path / "app"
    (src / "tiktokwatch").mkdir(parents=True)
    (src / "tiktokwatch" / "__init__.py").write_text("new", encoding="utf-8")
    (src / "README.md").write_text("new readme", encoding="utf-8")
    (dst / "tiktokwatch").mkdir(parents=True)
    (dst / "tiktokwatch" / "__init__.py").write_text("old", encoding="utf-8")
    (dst / "tiktokwatch" / "stale.py").write_text("old", encoding="utf-8")
    (dst / ".venv").mkdir()
    (dst / ".venv" / "keep.txt").write_text("venv", encoding="utf-8")
    (dst / "docs" / "screenshots").mkdir(parents=True)
    (dst / "docs" / "screenshots" / "mine.png").write_text("png", encoding="utf-8")
    (src / "docs").mkdir()
    (src / "docs" / "help.md").write_text("help", encoding="utf-8")
    updater._copy_tree(src, dst)
    assert (dst / "tiktokwatch" / "__init__.py").read_text(encoding="utf-8") == "new"
    assert not (dst / "tiktokwatch" / "stale.py").exists()
    assert (dst / ".venv" / "keep.txt").exists()
    assert (dst / "docs" / "screenshots" / "mine.png").exists()
    assert (dst / "docs" / "help.md").exists()
    assert (dst / "README.md").read_text(encoding="utf-8") == "new readme"
