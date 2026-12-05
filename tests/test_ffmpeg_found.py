"""A file named ffmpeg that is not ffmpeg (a package manager's launcher whose program is gone) is passed over,
and what a failed ffmpeg says is kept whichever channel it says it on."""
import asyncio
import os
import sys

import pytest

from tthostkit import paths, plat


def _fake(folder, name: str, code: int, says: str = ""):
    """A stand-in for ffmpeg: it prints `says` and ends with `code`."""
    folder.mkdir(parents=True, exist_ok=True)
    if plat.IS_WIN:
        f = folder / f"{name}.cmd"
        f.write_text(f"@echo off\r\necho {says}\r\nexit /b {code}\r\n", encoding="ascii")
    else:
        f = folder / name
        f.write_text(f"#!/bin/sh\necho '{says}'\nexit {code}\n", encoding="ascii")
        f.chmod(0o755)
    return f


@pytest.fixture
def alone(monkeypatch):
    """No ffmpeg but the ones a test puts on PATH."""
    monkeypatch.setattr(paths, "FFMPEG_CANDIDATES", [])
    monkeypatch.setenv("LOCALAPPDATA", os.devnull)
    monkeypatch.setattr(paths, "_RUNS", {})
    monkeypatch.setattr(paths, "_PROBING", set())
    monkeypatch.setattr(paths, "_may_wait", lambda: True)   # these tests are the helper thread that asks


def test_the_window_thread_never_waits_for_the_answer(tmp_path, monkeypatch, alone):
    """Asked on the window's thread (or the engine's loop) before the answer is known: the first file there is
    used at once, as before 2.3.0, and the asking goes on in the background; the next lookup has the answer."""
    import threading
    import time
    monkeypatch.setattr(paths, "_may_wait", lambda: threading.current_thread() is not threading.main_thread())
    broken = _fake(tmp_path / "system32", "ffmpeg", -1 if plat.IS_WIN else 255, "Cannot find file at ../lib/ffmpeg.exe")
    good = _fake(tmp_path / "choco", "ffmpeg", 0, "ffmpeg version 9.1 Copyright")
    monkeypatch.setenv("PATH", os.pathsep.join([str(broken.parent), str(good.parent)]))
    assert os.path.samefile(paths.find_ffmpeg(""), broken)         # no waiting: the first one, unasked
    for _ in range(200):                                           # the helper thread finds it does not run
        if paths._RUNS:
            break
        time.sleep(0.05)
    assert paths._RUNS and not any(paths._RUNS.values())
    assert os.path.samefile(paths.find_ffmpeg(""), good)           # the next lookup passes it over


def test_a_launcher_that_is_not_ffmpeg_is_passed_over(tmp_path, monkeypatch, alone):
    broken = _fake(tmp_path / "system32", "ffmpeg", -1 if plat.IS_WIN else 255, "Cannot find file at ../lib/ffmpeg.exe")
    good = _fake(tmp_path / "choco", "ffmpeg", 0, "ffmpeg version 9.1 Copyright")
    monkeypatch.setenv("PATH", os.pathsep.join([str(broken.parent), str(good.parent)]))
    assert not paths.ffmpeg_runs(str(broken)) and paths.ffmpeg_runs(str(good))
    assert os.path.samefile(paths.find_ffmpeg(""), good)           # the second one on PATH, since the first does not run
    assert os.path.samefile(paths.find_ffmpeg(str(broken)), good)  # ... also when Settings names the broken one


def test_a_working_one_set_in_settings_comes_first(tmp_path, monkeypatch, alone):
    on_path = _fake(tmp_path / "a", "ffmpeg", 0, "ffmpeg version 1")
    chosen = _fake(tmp_path / "b", "ffmpeg", 0, "ffmpeg version 2")
    monkeypatch.setenv("PATH", str(on_path.parent))
    assert os.path.samefile(paths.find_ffmpeg(str(chosen)), chosen)


def test_when_none_runs_the_first_that_is_there_is_named(tmp_path, monkeypatch, alone):
    broken = _fake(tmp_path / "a", "ffmpeg", 3, "no")
    monkeypatch.setenv("PATH", str(broken.parent))
    assert os.path.samefile(paths.find_ffmpeg(""), broken)
    monkeypatch.setenv("PATH", str(tmp_path / "nothing"))
    assert paths.find_ffmpeg("") == "ffmpeg" and paths.find_ffmpeg("x:/gone/ffmpeg.exe") == "x:/gone/ffmpeg.exe"


def test_the_answer_is_asked_for_once_until_the_file_changes(tmp_path, monkeypatch, alone):
    f = _fake(tmp_path / "a", "ffmpeg", 0, "ffmpeg version 1")
    import subprocess
    calls = []
    real = subprocess.run
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: calls.append(1) or real(*a, **k))
    assert paths.ffmpeg_runs(str(f)) and paths.ffmpeg_runs(str(f)) and len(calls) == 1
    assert not paths.ffmpeg_runs(str(tmp_path / "missing"))


def test_what_a_failed_ffmpeg_says_on_its_other_channel_is_kept(tmp_path):
    """The broken launcher wrote "Cannot find file" where the app did not read, so the log said "it said nothing"."""
    from tthostkit.recorder import Recorder
    fake = _fake(tmp_path / "bin", "ffmpeg", 7, "Cannot find file at somewhere")

    async def go():
        r = Recorder(str(fake), "http://127.0.0.1:9/x.flv", tmp_path / "rec", "nova.demo")
        await r.start()
        await asyncio.wait_for(r.proc.wait(), 20)
        if r._errs is not None:
            await asyncio.wait_for(r._errs, 20)
        if r._watch is not None:
            r._watch.cancel()
        return r

    r = asyncio.run(go())
    assert r.exit_code == 7 and any("Cannot find file" in ln for ln in r.last_errors)
