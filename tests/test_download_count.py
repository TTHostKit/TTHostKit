"""The website's download count: which files count, the sum over every release, and writing it into the pages."""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("download_count_for_test", ROOT / "scripts" / "download_count.py")
dc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dc)


def test_only_installers_count_not_updates_checksums_or_scripts():
    assert dc.counted("TTHostKit-Setup.exe") and dc.counted("TTHostKit-2.2.4-mac-x86_64.dmg")
    assert dc.counted("TTHostKit-2.2.4-mac-x86_64.tar.gz")
    for name in ("TTHostKit-2.2.4.zip", "SHA256SUMS.txt", "SHA256SUMS.txt.sig", "get.ps1", "install.ps1", "get.sh", ""):
        assert not dc.counted(name), name


def test_every_release_is_added_up():
    releases = [{"assets": [{"name": "TTHostKit-Setup.exe", "download_count": 7}, {"name": "TTHostKit-2.2.4.zip", "download_count": 50},
                            {"name": "TTHostKit-2.2.4-mac-x86_64.dmg", "download_count": 1}]},
                {"assets": [{"name": "TTHostKit-Setup.exe", "download_count": 11}, {"name": "SHA256SUMS.txt", "download_count": 9}]},
                {"assets": []}, {}]
    assert dc.total(releases) == 19


def test_the_number_is_written_into_every_page_that_shows_it(tmp_path):
    (tmp_path / "a.html").write_text('<p>x</p><div class="small dl-line">Downloaded <span class="dl-count">50</span> times</div>', encoding="utf-8")
    (tmp_path / "b.html").write_text("<p>no count here</p>", encoding="utf-8")
    assert dc.fill(tmp_path, 1234) == 1
    assert '<span class="dl-count">1,234</span>' in (tmp_path / "a.html").read_text(encoding="utf-8")
    assert (tmp_path / "b.html").read_text(encoding="utf-8") == "<p>no count here</p>"


def test_no_number_when_github_cannot_be_read(monkeypatch, capsys):
    def broken():
        raise OSError("offline")
    monkeypatch.setattr(dc, "fetch", broken)
    assert dc.downloads() is None and dc.main(["nowhere"]) == 0
    assert "keep the number they have" in capsys.readouterr().err
