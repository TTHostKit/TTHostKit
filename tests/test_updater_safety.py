"""The updater's safety: nothing is installed unchecked, and an update that cannot start is undone."""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import zipfile
from importlib.machinery import SourceFileLoader
from pathlib import Path

import pytest

from tthostkit import updater

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def no_signing_key(monkeypatch):
    """These tests are about the checksum and the undo. The signature has its own (test_signed_updates.py)."""
    from tthostkit import update_key
    monkeypatch.setattr(update_key, "PUBLIC_KEYS", ())


def make_zip(files: dict[str, str], prefix: str = "TTHostKit-9.9.9/") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, body in files.items():
            z.writestr(prefix + name, body)
    return buf.getvalue()


def sums_for(blob: bytes, name: str) -> str:
    return f"{'0' * 64}  TTHostKit-Setup.exe\r\n{hashlib.sha256(blob).hexdigest()}  {name}\r\n"


class FakeClient:
    """Stands in for the web: answers each address with the bytes given for it."""

    def __init__(self, pages: dict[str, bytes]):
        self.pages = pages

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        return False

    def get(self, url, **_k):
        body = self.pages[url]

        class R:
            content = body
            text = body.decode("utf-8", "replace")

            def raise_for_status(self):
                return None
        return R()


def release(**kw) -> updater.Release:
    base = dict(tag="v9.9.9", name="9.9.9", notes="", zip_url="https://x/zip", html_url="", published="",
                sums_url="https://x/sums", zip_name="TTHostKit-9.9.9.zip")
    return updater.Release(**(base | kw))


def test_the_checksum_list_is_read_with_either_line_ending():
    text = "aa" * 32 + "  TTHostKit-Setup.exe\r\n" + "bb" * 32 + " *TTHostKit-9.9.9.zip\n"
    assert updater.expected_sha256(text, "TTHostKit-9.9.9.zip") == "bb" * 32
    assert updater.expected_sha256(text, "TTHostKit-Setup.exe") == "aa" * 32
    assert updater.expected_sha256(text, "other.zip") == ""


def test_a_download_that_does_not_match_its_checksum_is_not_installed(monkeypatch):
    good = make_zip({"tthostkit/__init__.py": '__version__ = "9.9.9"\n'})
    swapped = make_zip({"tthostkit/__init__.py": '__version__ = "9.9.9"\nimport os\n'})
    monkeypatch.setattr(updater, "_client", lambda proxy="": FakeClient({"https://x/sums": sums_for(good, "TTHostKit-9.9.9.zip").encode(),
                                                                         "https://x/zip": swapped}))
    with pytest.raises(RuntimeError, match="does not match"):
        updater.download_and_stage(release())


def test_a_release_without_a_checked_download_is_refused(monkeypatch):
    blob = make_zip({"tthostkit/__init__.py": '__version__ = "9.9.9"\n'})
    monkeypatch.setattr(updater, "_client", lambda proxy="": FakeClient({"https://x/sums": b"nothing useful\n", "https://x/zip": blob}))
    with pytest.raises(RuntimeError, match="cannot be checked"):
        updater.download_and_stage(release())
    with pytest.raises(RuntimeError, match="no download that can be checked"):
        updater.download_and_stage(release(sums_url=""))
    with pytest.raises(RuntimeError, match="no download that can be checked"):
        updater.download_and_stage(release(zip_url="", zip_name=""))


def test_a_good_download_is_staged_and_a_wrong_version_inside_is_refused(monkeypatch):
    blob = make_zip({"tthostkit/__init__.py": '__version__ = "9.9.9"\n', "README.md": "hello", "newthing/a.txt": "x"})
    monkeypatch.setattr(updater, "_client", lambda proxy="": FakeClient({"https://x/sums": sums_for(blob, "TTHostKit-9.9.9.zip").encode(),
                                                                         "https://x/zip": blob}))
    stage = updater.download_and_stage(release())
    assert (stage / "README.md").read_text(encoding="utf-8") == "hello" and (stage / "newthing" / "a.txt").exists()
    other = make_zip({"tthostkit/__init__.py": '__version__ = "1.0.0"\n'})
    monkeypatch.setattr(updater, "_client", lambda proxy="": FakeClient({"https://x/sums": sums_for(other, "TTHostKit-9.9.9.zip").encode(),
                                                                         "https://x/zip": other}))
    with pytest.raises(RuntimeError, match="different version"):
        updater.download_and_stage(release())


def test_unpacking_never_writes_outside_the_staging_folder(tmp_path):
    stage = tmp_path / "stage"
    stage.mkdir()
    outside = tmp_path / "outside.txt"
    blob = make_zip({"tthostkit/__init__.py": "x", "../outside.txt": "bad", "/" + str(outside).replace("\\", "/"): "bad",
                     str(outside).replace("\\", "/"): "bad", "ok.txt": "fine"})
    updater.extract(blob, stage)
    assert (stage / "ok.txt").exists() and not outside.exists()
    assert all(p.resolve().is_relative_to(stage.resolve()) for p in stage.rglob("*"))


def test_the_latest_release_never_falls_back_to_an_unchecked_zip(monkeypatch):
    data = {"tag_name": "v9.9.9", "html_url": "h", "zipball_url": "https://api/zipball", "assets": [
        {"name": "SHA256SUMS.txt", "browser_download_url": "https://x/sums"},
        {"name": "TTHostKit-9.9.9-mac-x86_64.tar.gz", "browser_download_url": "https://x/mac"}]}

    class C(FakeClient):
        def get(self, url, **_k):
            class R:
                status_code = 200

                def raise_for_status(self):
                    return None

                def json(self):
                    return data
            return R()
    monkeypatch.setattr(updater, "_client", lambda proxy="": C({}))
    rel = updater.latest_release()
    assert rel.zip_url == "" and rel.sums_url == "https://x/sums"          # no zip asset: nothing to install, not GitHub's source zip
    data["assets"].append({"name": "TTHostKit-9.9.9.zip", "browser_download_url": "https://x/zip"})
    rel = updater.latest_release()
    assert rel.zip_url == "https://x/zip" and rel.zip_name == "TTHostKit-9.9.9.zip"


def test_an_update_installs_what_a_newer_version_adds_but_never_the_protected_names(tmp_path):
    stage = tmp_path / "stage"
    for f in ("tthostkit/__init__.py", "brandnew/x.txt", ".venv/evil.txt", ".git/config", "work-orders/a.txt", "NEWFILE.txt"):
        (stage / f).parent.mkdir(parents=True, exist_ok=True)
        (stage / f).write_text("new", encoding="utf-8")
    names = updater.managed_names(stage)
    assert "brandnew" in names and "NEWFILE.txt" in names and "tthostkit" in names
    assert not {".venv", ".git", "work-orders", ".update.json"} & set(names)
    app = tmp_path / "app"
    (app / ".venv").mkdir(parents=True)
    (app / ".venv" / "keep.txt").write_text("mine", encoding="utf-8")
    updater._copy_tree(stage, app, names + [".venv"])               # even if asked, a protected name is skipped
    assert (app / "brandnew" / "x.txt").exists() and (app / "NEWFILE.txt").exists()
    assert not (app / ".venv" / "evil.txt").exists() and (app / ".venv" / "keep.txt").read_text(encoding="utf-8") == "mine"


def _old_and_new(tmp_path):
    """An install that was just updated from "old" to "new", with the backup and marker the updater leaves."""
    app, backup = tmp_path / "app", tmp_path / "backup"
    for base, word in ((app, "new"), (backup, "old")):
        (base / "tthostkit").mkdir(parents=True)
        (base / "tthostkit" / "__init__.py").write_text(word, encoding="utf-8")
        (base / "README.md").write_text(word, encoding="utf-8")
    (app / "tthostkit" / "added_by_new.py").write_text("new", encoding="utf-8")
    (app / ".venv").mkdir()
    (app / ".venv" / "keep.txt").write_text("venv", encoding="utf-8")
    (app / updater.MARKER).write_text(json.dumps({"from": "1.0.0", "to": "2.0.0", "ts": 1, "backup": str(backup),
                                                  "names": ["tthostkit", "README.md", ".venv"]}), encoding="utf-8")
    return app, backup


def test_an_update_that_cannot_start_is_undone(tmp_path):
    app, _backup = _old_and_new(tmp_path)
    assert updater.undo_update(app, "ImportError: boom")
    assert (app / "tthostkit" / "__init__.py").read_text(encoding="utf-8") == "old"
    assert not (app / "tthostkit" / "added_by_new.py").exists()
    assert (app / ".venv" / "keep.txt").exists() and not (app / updater.MARKER).exists()
    assert updater.failed_version(app) == "2.0.0"                         # so the app does not install it again by itself
    assert not updater.undo_update(app)                                   # nothing left to undo: no loop


def test_the_launcher_carries_its_own_copy_of_the_undo(tmp_path):
    """launch.pyw must be able to undo an update when the package itself will not import."""
    spec = importlib.util.spec_from_loader("launch_for_test", SourceFileLoader("launch_for_test", str(ROOT / "launch.pyw")))
    launch = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launch)                                       # imports nothing from the app
    app, _backup = _old_and_new(tmp_path)
    assert launch.undo_update(str(app), "boom")
    assert (app / "tthostkit" / "__init__.py").read_text(encoding="utf-8") == "old"
    assert not (app / "tthostkit" / "added_by_new.py").exists() and (app / ".venv" / "keep.txt").exists()
    assert json.loads((app / ".update-failed.json").read_text(encoding="utf-8"))["to"] == "2.0.0"
    assert not launch.undo_update(str(app))


def test_a_started_update_is_made_final(tmp_path, monkeypatch):
    app, backup = _old_and_new(tmp_path)
    (app / updater.FAILED).write_text("{}", encoding="utf-8")
    older = tmp_path / "tthostkit-backup-older"
    older.mkdir()
    monkeypatch.setattr(updater.tempfile, "gettempdir", lambda: str(tmp_path))
    updater.confirm_started(app)
    assert not (app / updater.MARKER).exists() and not (app / updater.FAILED).exists()
    assert not older.exists() and backup.exists()                         # the newest backup is kept as a way back
