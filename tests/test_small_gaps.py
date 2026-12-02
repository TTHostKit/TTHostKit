"""Three small gaps: the Remove-account question counts files off the screen's thread, a rest TikTok
asked for is still waited out after a restart, and the one-line Windows installer can be tried out in a
folder of its own."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LIBRARY_LABEL = ("Also remove its library: 3 files, {size} of posts, stories, recordings, chat logs, clips and exports "
                 "(moved to the Recycle Bin)")


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def pump(app, until, seconds: float = 10.0) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        app.processEvents()
        if until():
            return True
        time.sleep(0.01)
    return False


def library(tmp_path, handle: str = "nova.demo") -> list[Path]:
    """Two of an account's folders with three files in them."""
    folders = [tmp_path / "Recordings" / handle, tmp_path / "Downloads" / handle]
    for f in folders:
        f.mkdir(parents=True)
    (folders[0] / "a.mp4").write_bytes(b"x" * 100)
    (folders[0] / "b.mp4").write_bytes(b"x" * 50)
    (folders[1] / "c.jpg").write_bytes(b"x" * 10)
    return folders


# -- 1. the Remove-account question ---------------------------------------------------------------------------
def test_remove_box_counts_on_another_thread_and_says_so(app, tmp_path, monkeypatch):
    from tthostkit import paths
    from tthostkit.ui.pages.accounts import RemoveAccountBox
    from tthostkit.ui.pages.library import fmt_size
    folders, gate, where = library(tmp_path), threading.Event(), []
    real = paths.folder_stats

    def slow(f, stop=None):
        where.append(threading.current_thread())
        gate.wait(10)
        return real(f, stop)

    monkeypatch.setattr(paths, "folder_stats", slow)
    box = RemoveAccountBox(None, "nova.demo", folders, False)
    try:
        app.processEvents()
        # the count is running, and the box could be drawn and answered meanwhile
        assert box.files is None and box.also.text() == "Counting…" and not box.also.isEnabled()
        assert not box.also_remove()
        assert box.windowTitle() in ("Remove account", "") and box.text() == "Stop watching @nova.demo?"
        assert box.informativeText() == ("Its follower history, post list, live sessions, activity entries and guest "
                                         "records are deleted from the app.")
        gate.set()
        assert pump(app, lambda: box.files is not None)
        assert where and where[0] is not threading.main_thread()
        assert box.files == 3 and box.also.text() == LIBRARY_LABEL.format(size=fmt_size(160))
        assert box.also.isEnabled() and not box.also.isChecked() and not box.also_remove()
        box.also.setChecked(True)
        assert box.also_remove()
    finally:
        gate.set()
        box.stop_counting(5)
        box.deleteLater()


def test_remove_box_without_files_and_with_shared_folders(app, tmp_path):
    from tthostkit.ui.pages.accounts import RemoveAccountBox
    none = RemoveAccountBox(None, "nova.demo", [], False)
    assert none.files == 0 and none.also is None and none.checkBox() is None and none._thread is None
    assert none.informativeText().endswith("are deleted from the app. It has no saved files.")
    empty = RemoveAccountBox(None, "nova.demo", [tmp_path], False)                # folders, but nothing in them
    assert pump(app, lambda: empty.files is not None)
    assert empty.files == 0 and empty.checkBox() is None and empty.informativeText().endswith(" It has no saved files.")
    shared = RemoveAccountBox(None, "nova.demo", library(tmp_path), True)
    assert pump(app, lambda: shared.files is not None)
    assert shared.files == 3 and shared.also.text().startswith("Also remove its library: 3 files, ")
    assert not shared.also.isEnabled()
    assert shared.informativeText().endswith(" Another account shares these folders, so they are kept.")
    shared.also.setChecked(True)                                                  # however it came to be ticked
    assert not shared.also_remove()
    for b in (none, empty, shared):
        b.stop_counting(5)
        b.deleteLater()


def test_closing_the_remove_box_while_it_counts_is_safe(app, tmp_path, monkeypatch):
    from PySide6.QtCore import QCoreApplication, QEvent
    from tthostkit import paths
    from tthostkit.ui.pages.accounts import RemoveAccountBox
    folders, gate, errors, shown = library(tmp_path), threading.Event(), [], []
    real = paths.folder_stats
    monkeypatch.setattr(threading, "excepthook", lambda a: errors.append(a))
    monkeypatch.setattr(paths, "folder_stats", lambda f, stop=None: (gate.wait(10), real(f, stop))[1])
    monkeypatch.setattr(RemoveAccountBox, "_show_count", lambda self, n, size: shown.append(n))

    closed = RemoveAccountBox(None, "nova.demo", folders, False)                  # closed, still there
    closed.done(0)
    gone = RemoveAccountBox(None, "nova.demo", folders, False)                    # closed and deleted
    t = gone._thread
    gone.stop_counting()
    gone.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    app.processEvents()
    late = RemoveAccountBox(None, "nova.demo", folders, False)                    # deleted without being told to stop
    t2 = late._thread
    late.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    app.processEvents()
    gate.set()
    for th in (closed._thread, t, t2):
        th.join(10)
        assert not th.is_alive()                                                  # the threads end
    pump(app, lambda: False, 0.3)
    assert not shown and not errors                                               # nothing is called back, nothing raised
    assert closed.files is None and not closed.also_remove()
    closed.deleteLater()


def test_a_stopped_count_ends_early(tmp_path):
    from tthostkit import paths
    folders, stop = library(tmp_path), threading.Event()
    assert paths.folder_stats(folders, stop) == paths.folder_stats(folders) == (3, 160)
    stop.set()
    assert paths.folder_stats(folders, stop) == (0, 0)


@pytest.fixture()
def win(app, tmp_path, monkeypatch):
    monkeypatch.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    from tthostkit.db import Database
    from tthostkit.engine import Engine
    from tthostkit.settings import Settings
    from tthostkit.ui import theme
    from tthostkit.ui.main_window import MainWindow
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "general.start_with_windows": False})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    theme.apply(app, "dark")
    w = MainWindow(app, s, db, Engine(s, db, dp))
    yield w
    for p in list(w.pages.values()):
        if hasattr(p, "shutdown"):
            p.shutdown()
    w.hide()
    w.deleteLater()
    app.processEvents()


def test_removing_uses_what_is_true_when_remove_is_pressed(app, win, monkeypatch):
    """The box is answered in three ways: Remove with the library ticked, Remove pressed before the count
    was in, and Remove with the library ticked while another account came to share the folders."""
    from PySide6.QtCore import QFile
    from tthostkit.ui.pages import accounts
    db, dp = win.db, win.engine.dp
    win.go("accounts")
    page = win.page("accounts")
    binned, toasts = [], []
    monkeypatch.setattr(QFile, "moveToTrash", staticmethod(lambda p: (binned.append(Path(p)), True)[1]))
    monkeypatch.setattr(win, "toast", lambda text, tone="neutral": toasts.append(text))

    def files_of(handle):
        for root in (dp.recordings, dp.downloads):
            (root / handle).mkdir(parents=True, exist_ok=True)
            (root / handle / "a.bin").write_bytes(b"x" * 10)
        return [dp.downloads / handle, dp.recordings / handle]

    def answer(before_remove):
        def fake_exec(box):
            before_remove(box)
            box.rm.click()
            return 0
        monkeypatch.setattr(accounts.RemoveAccountBox, "exec", fake_exec)

    def counted_and_ticked(box):
        assert pump(app, lambda: box.files is not None) and box.files == 2
        box.also.setChecked(True)

    # 1. counted, ticked, removed: the library goes to the Recycle Bin
    page.selected = db.add_account("nova.demo")
    mine = files_of("nova.demo")
    answer(counted_and_ticked)
    page._remove()
    assert sorted(binned) == sorted(mine) and db.account(handle="nova.demo") is None
    assert toasts[-1] == "@nova.demo removed; library moved to the Recycle Bin"

    # 2. Remove pressed while it still says "Counting…": the account goes, its files stay
    del binned[:]
    gate = threading.Event()
    real = accounts.paths.folder_stats
    monkeypatch.setattr(accounts.paths, "folder_stats", lambda f, stop=None: (gate.wait(10), real(f, stop))[1])
    page.selected = db.add_account("orion.demo")
    files_of("orion.demo")
    boxes = []
    answer(lambda box: (boxes.append(box), box.also.setChecked(True)))            # ticked by force: still not counted
    page._remove()
    gate.set()
    boxes[0]._thread.join(10)
    assert not boxes[0]._thread.is_alive() and not binned and db.account(handle="orion.demo") is None
    assert toasts[-1] == "@orion.demo removed; its files stay in the data folder"
    monkeypatch.setattr(accounts.paths, "folder_stats", real)

    # 3. another account that uses the same folders is added while the box is open: nothing is binned
    page.selected = db.add_account("lyra.demo")
    files_of("lyra.demo")

    def ticked_then_shared(box):
        counted_and_ticked(box)
        db.add_account("lyra.demo_")

    answer(ticked_then_shared)
    page._remove()
    pump(app, lambda: False, 0.2)                                                 # the boxes are deleted without trouble
    assert not binned and db.account(handle="lyra.demo") is None and (dp.recordings / "lyra.demo" / "a.bin").is_file()
    assert toasts[-1] == "@lyra.demo removed; its files stay in the data folder"


# -- 2. a rest TikTok asked for is waited out after a restart ----------------------------------------------------
def engine_at(tmp_path, monkeypatch, app):
    monkeypatch.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    from tthostkit.db import Database
    from tthostkit.engine import Engine
    from tthostkit.settings import Settings
    s = Settings()
    s.set("storage.data_root", str(tmp_path / "data"))
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    return s, db, dp, (lambda: Engine(s, db, dp))


def saved(db) -> dict:
    row = db.one("SELECT value FROM meta WHERE key='tiktok_backoff'")
    return json.loads(row["value"]) if row else {}


def test_the_rest_is_remembered_and_only_what_is_left_is_waited(app, tmp_path, monkeypatch):
    _s, db, _dp, new = engine_at(tmp_path, monkeypatch, app)
    first = new()
    assert saved(db) == {}
    now = time.time()
    first.limit_until, first._limit_backoff = now + 1500, 2          # second refusal: half an hour, 25 minutes left
    first._relations_throttled("rate limited")                       # first refusal of a list read: fifteen minutes
    rel_until = first.rel_pause_until
    assert now + 890 < rel_until < now + 910 and first._rel_backoff == 1
    first._save_backoff()

    again = new()                                                    # the app is started again
    assert again.limit_until == 0.0 and again.rel_pause_until == 0.0
    again._restore_backoff()
    assert again.limit_until == first.limit_until and again._limit_backoff == 2      # never longer than without the restart
    assert again.rel_pause_until == rel_until and again._rel_backoff == 1


def test_a_rest_that_is_over_delays_nothing(app, tmp_path, monkeypatch):
    _s, db, _dp, new = engine_at(tmp_path, monkeypatch, app)
    old = time.time() - 3 * 86400
    db.x("INSERT OR REPLACE INTO meta VALUES('tiktok_backoff', ?)", (json.dumps({"limit": [old, 4], "rel": [time.time() - 1, 3]}),))
    eng = new()
    eng._restore_backoff()
    assert (eng.limit_until, eng._limit_backoff, eng.rel_pause_until, eng._rel_backoff) == (0.0, 0, 0.0, 0)


def test_a_clock_set_back_cannot_make_the_rest_endless(app, tmp_path, monkeypatch):
    _s, db, _dp, new = engine_at(tmp_path, monkeypatch, app)
    far = time.time() + 400 * 86400                                   # noted while the clock was a year ahead
    db.x("INSERT OR REPLACE INTO meta VALUES('tiktok_backoff', ?)", (json.dumps({"limit": [far, 1], "rel": [far, 99]}),))
    eng = new()
    eng._restore_backoff()
    now = time.time()
    assert now + 800 < eng.limit_until <= now + 900 and eng._limit_backoff == 1      # at most its own fifteen minutes
    assert now + 7000 < eng.rel_pause_until <= now + 7200 and eng._rel_backoff == 4  # at most the longest rest, two hours


@pytest.mark.parametrize("value", ["", "not json", "[1, 2]", '{"limit": "soon"}', '{"limit": [null, 2]}', '{"rel": [1e400, 1]}'])
def test_an_unreadable_note_delays_nothing(app, tmp_path, monkeypatch, value):
    _s, db, _dp, new = engine_at(tmp_path, monkeypatch, app)
    db.x("INSERT OR REPLACE INTO meta VALUES('tiktok_backoff', ?)", (value,))
    eng = new()
    eng._restore_backoff()
    now = time.time()
    assert eng.limit_until == 0.0 and eng._limit_backoff == 0
    assert eng.rel_pause_until <= now + 900                           # 1e400 reads as "for ever": capped like any other


def test_a_restart_does_not_send_the_checks_straight_back(app, tmp_path, monkeypatch):
    """TikTok refuses a profile page, the app is closed and opened again: the second run does not ask for
    a profile page, not by itself and not for "check now" (which never skipped a rest), and the other
    checks run as ever."""
    import asyncio
    from tthostkit.tiktok import Limited
    s, db, _dp, new = engine_at(tmp_path, monkeypatch, app)
    ids = [db.add_account(h) for h in ("nova.demo", "orion.demo")]
    s.set("monitor.stagger", 0)
    calls = {"first": 0, "second": 0, "live": 0}

    async def refused(acc):
        calls["first"] += 1
        raise Limited("no data")

    async def counted(acc):
        calls["second"] += 1

    async def fine(acc):
        calls["live"] += 1
        await asyncio.sleep(0.01)

    def run(profile):
        eng = new()
        monkeypatch.setattr(eng, "check_profile", profile)
        for name in ("check_live", "check_posts", "check_stories", "check_relations"):
            monkeypatch.setattr(eng, name, fine)
        monkeypatch.setattr(eng, "_relations_due_in", lambda acc: 0.0)
        monkeypatch.setattr(eng, "_start_overlay", lambda: None)
        monkeypatch.setattr(eng, "start_companion", lambda: None)
        eng.start()
        return eng

    eng = run(refused)
    end = time.time() + 10
    while time.time() < end and not eng.limit_until:
        time.sleep(0.05)
    until = eng.limit_until
    eng.shutdown(5)
    assert until > time.time() + 800 and saved(db)["limit"] == [until, 1]

    calls["live"] = 0
    eng = run(counted)
    try:
        assert eng.limit_until == until and eng._limit_backoff == 1
        end = time.time() + 10
        while time.time() < end and calls["live"] < 4:
            time.sleep(0.05)
        time.sleep(1.0)
        eng.check_now()
        time.sleep(1.5)
        assert calls["live"] >= 4 and calls["second"] == 0
        assert len(eng.workers) == len(ids) and all(w.fails["profile"] == 0 for w in eng.workers.values())
    finally:
        eng.shutdown(5)


def test_the_note_is_cleared_when_tiktok_serves_again(app, tmp_path, monkeypatch):
    """Once a profile page came back the count of refusals starts again; a restart must not bring the old one back."""
    import asyncio
    s, db, _dp, new = engine_at(tmp_path, monkeypatch, app)
    db.add_account("nova.demo")
    s.set("monitor.stagger", 0)
    eng = new()
    served = []

    async def fine(acc):
        served.append(1)
        await asyncio.sleep(0.01)

    for name in ("check_profile", "check_live", "check_posts", "check_stories", "check_relations"):
        monkeypatch.setattr(eng, name, fine)
    monkeypatch.setattr(eng, "_relations_due_in", lambda acc: 0.0)
    monkeypatch.setattr(eng, "_start_overlay", lambda: None)
    monkeypatch.setattr(eng, "start_companion", lambda: None)
    eng.limit_until, eng._limit_backoff = time.time() - 1, 3         # the rest has just ended
    eng.rel_pause_until, eng._rel_backoff = time.time() - 1, 2
    eng._save_backoff()
    monkeypatch.setattr(eng, "_restore_backoff", lambda: None)       # this run goes on as if it had never been closed
    eng.start()
    end = time.time() + 10
    while time.time() < end and (eng._limit_backoff or eng._rel_backoff):
        time.sleep(0.05)
    eng.shutdown(5)
    assert served and saved(db)["limit"][1] == 0 and saved(db)["rel"][1] == 0


# -- 3. the one-line Windows installer ----------------------------------------------------------------------------
GET, INSTALL = ROOT / "get.ps1", ROOT / "install.ps1"
POWERSHELL = shutil.which("powershell") if sys.platform == "win32" else None


def test_the_trial_switch_keeps_the_installer_inside_its_folder():
    text = GET.read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
    code = "\n".join(lines)
    # the trial is refused without a folder of its own, before anything is fetched or written
    refuse = code.index("if ($Trial -and -not $env:TTHOSTKIT_DIR) { throw")
    assert refuse < code.index("Invoke-WebRequest") and refuse < code.index("New-Item")
    assert "$Trial = ($env:TTHOSTKIT_GET_TEST -eq '1')" in code
    # a trial registers nothing, starts nothing and removes no other copy; a normal run is as it was
    assert "$more = if ($Trial) { @('-NoRegister', '-NoLaunch') } else { @('-RemoveOld') }" in code
    assert code.count("'install.ps1'") == 1 and code.count("-RemoveOld") == 1
    # install.ps1 is started in a way that also works where script files are refused (Windows as it ships)
    assert "& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Dir 'install.ps1') @more" in code
    assert "if ($LASTEXITCODE -ne 0) { throw" in code
    # only a release whose checksum matched is unpacked
    assert code.index("if ($got -ne $want)") < code.index("Expand-Archive")


def test_a_test_install_registers_nothing():
    """With -NoRegister, install.ps1 leaves the Start Menu, the Desktop and the registry alone: all of that
    sits inside one block, and what is outside it writes only below the install folder."""
    text = INSTALL.read_text(encoding="utf-8")
    start, end = text.index("if (-not $NoRegister) {"), text.index("}  # -NoRegister")
    assert start < end
    outside = text[text.index("Installing TT HostKit"):start] + text[end:]
    for word in ("New-Shortcut $", "Set-ItemProperty", "New-Item -Path $", "Remove-ItemProperty"):
        assert word not in outside, word
        assert word in text[start:end], word
    after = text[end:]
    # what else reaches outside the folder is behind a switch of its own
    assert after.index("if ($RemoveOld) {") < after.index("Remove-Item $OldDir")
    assert after.index("if (-not $NoLaunch) {") < after.index("Stop-App") < after.index("Start-Process")


def test_a_warning_from_the_self_tests_does_not_end_the_install():
    """Found by running the one line for real: the tests printed a warning, Windows PowerShell made an
    error of it and the install stopped before the app was started."""
    lines = INSTALL.read_text(encoding="utf-8").splitlines()
    at = next(i for i, ln in enumerate(lines) if "-m pytest" in ln)
    assert lines[at - 1].strip() == "$ErrorActionPreference = 'Continue'"
    assert "2>&1 | Where-Object { $_ -isnot [Management.Automation.ErrorRecord] } | Select-Object -Last 1" in lines[at]
    assert lines[at + 1].strip() == "$ErrorActionPreference = 'Stop'"


@pytest.mark.skipif(not POWERSHELL, reason="needs Windows PowerShell")
def test_error_output_is_only_text_the_way_the_self_tests_are_run(tmp_path):
    """The same three lines as in install.ps1, around a program that writes to its error output."""
    script = tmp_path / "t.ps1"
    script.write_text("$ErrorActionPreference = 'Stop'\n$ErrorActionPreference = 'Continue'\n"
                      "& $args[0] -c \"import sys; sys.stderr.write('a warning\\n'); print('3 passed')\" 2>&1 | "
                      "Where-Object { $_ -isnot [Management.Automation.ErrorRecord] } | Select-Object -Last 1\n"
                      "$ErrorActionPreference = 'Stop'\n'went on'\n",
                      encoding="utf-8")
    r = subprocess.run([POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), sys.executable],
                       capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
    assert r.returncode == 0 and r.stdout.splitlines() == ["3 passed", "went on"], r.stdout + r.stderr  # the result, not the warning


@pytest.mark.skipif(not POWERSHELL, reason="needs Windows PowerShell")
def test_both_scripts_are_read_without_errors(tmp_path):
    check = tmp_path / "parse.ps1"
    check.write_text("param($a, $b)\n$bad = 0\nforeach ($f in @($a, $b)) {\n  $e = $null\n"
                     "  [void][System.Management.Automation.Language.Parser]::ParseFile($f, [ref]$null, [ref]$e)\n"
                     "  foreach ($x in $e) { Write-Output \"$f : $x\"; $bad = 1 }\n}\nexit $bad\n", encoding="utf-8")
    r = subprocess.run([POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(check), str(GET), str(INSTALL)],
                       capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
    assert r.returncode == 0, r.stdout + r.stderr


@pytest.mark.skipif(not POWERSHELL, reason="needs Windows PowerShell")
def test_a_trial_without_a_folder_stops_before_doing_anything(tmp_path):
    env = {k: v for k, v in os.environ.items() if k.upper() != "TTHOSTKIT_DIR"}
    # were the check missing, the script would have nowhere to go: no network, no folders of the user
    env.update({"TTHOSTKIT_GET_TEST": "1", "LOCALAPPDATA": str(tmp_path / "local"), "TEMP": str(tmp_path / "temp"),
                "TMP": str(tmp_path / "temp"), "HTTPS_PROXY": "http://127.0.0.1:9", "HTTP_PROXY": "http://127.0.0.1:9"})
    r = subprocess.run([POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(GET)],
                       capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL, env=env, cwd=str(tmp_path))
    assert r.returncode != 0 and "TTHOSTKIT_GET_TEST needs TTHOSTKIT_DIR" in (r.stdout + r.stderr).replace("\n", "")
    assert "web installer" not in r.stdout and not (tmp_path / "local").exists()
    assert not list((tmp_path / "temp").glob("tthostkit-*"))                      # PowerShell itself makes the TEMP folder
