"""The engine is one class put together from several files (tthostkit/engine.py and engine_*.py).
These tests hold the shape: nothing that was a method of Engine went missing or is defined twice, every
name other modules import from tthostkit.engine is still there, the one-line hooks of other modules are
where they belong, every part logs under the same name, no part grew too long, and each part can be
imported on its own."""
from __future__ import annotations

import inspect
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "tthostkit"
PARTS = ("engine_checks", "engine_posts", "engine_live", "engine_record", "engine_services")
FAMILY = ("engine",) + PARTS
MAX_LINES = 500   # per file; the split aimed at 150 to 450

SIGNALS = ("accounts_changed", "account_updated", "event_added", "live_changed", "live_event", "recording_changed",
           "state_changed", "toast_action", "open_viewer", "busy", "app_update_state", "restart_requested")

# every method Engine had when it was one file, by the file it lives in now
METHODS = {
    "engine": (
        "__init__", "_run_loop", "start", "_warm_live_library", "_reset_live_state", "_remove_part_files", "submit", "call",
        "loop_of", "submit_for", "_spawn", "_close_handle", "shutdown", "_shutdown", "client", "who", "acc_get", "_busy_set",
        "_busy_clear", "activity", "doing_for", "relations_state", "money", "note_browsing", "browsing", "set_paused", "check_now", "emit_event",
        "_on_toast_action", "state"),
    "engine_checks": (
        "_start_worker", "_stop_worker", "_supervisor", "_wait", "_relations_due_in", "_relations_throttled", "_save_backoff",
        "_restore_backoff", "_loop_for", "_loop_body", "_usual_starts", "_note_offline", "_offline_probe"),
    "engine_posts": (
        "check_profile", "want_viewer_pic", "fetch_viewer_pics", "_fetch_viewer_pic", "_fetch_avatar", "_sample_posts",
        "check_posts", "check_relations", "check_stories", "_fetch_thumb", "post_folder", "_download", "playable_file",
        "download_post"),
    "engine_live": (
        "check_live", "_mark_ended", "_post_live_digest", "_number_alerts", "connect_live", "disconnect_live", "spot_sets",
        "_connect", "_resolve_user", "_flush_users", "emote_file", "fetch_emote", "_on_live", "_keyword_check", "mark_moment"),
    "engine_record": (
        "toggle_recording", "start_recording", "_begin_recording", "_start_recording", "_resume_recording", "_stop_recording",
        "_after_recording", "_shrink_file", "_keep_newest"),
    "engine_services": (
        "start_companion", "_start_overlay", "_overlay_account", "overlay_state", "_gift_seen", "_housekeeping", "busy_files",
        "auto_clean", "_digest_loop", "check_app_update", "install_app_update", "_install_app_update", "_updater",
        "update_specs", "run_updates"),
}
ASYNC = {"_close_handle", "_shutdown", "_supervisor", "_wait", "_loop_for", "_loop_body", "_note_offline", "_offline_probe",
         "check_profile", "_fetch_viewer_pic", "_fetch_avatar", "check_posts", "check_relations", "check_stories", "_fetch_thumb",
         "_download", "playable_file", "check_live", "_mark_ended", "_connect", "_begin_recording", "_start_recording",
         "_resume_recording", "_stop_recording", "_housekeeping", "_digest_loop", "check_app_update", "install_app_update",
         "_install_app_update", "_updater", "run_updates"}

# every name the one-file tthostkit.engine had at module level (other modules and tests import some of them)
EXPORTS = ("AccountWorker", "Any", "Blocked", "Callable", "Coroutine", "Database", "Engine", "Gate", "Hidden", "Limited",
           "LiveSession", "NotFound", "Notifier", "Path", "QObject", "Recorder", "Settings", "Signal", "Throttled",
           "TikTokClient", "TikTokError", "_seconds", "asyncio", "collections", "concurrent", "erase", "hashlib", "json",
           "live_proxy_kwargs", "log", "logging", "logic", "os", "paths", "plat", "recstatus", "run_proc", "safe_name",
           "shutil", "sys", "threading", "time")

# the lines by which other modules are hooked into the engine: (file, text, how many times in that file)
HOOKS = (
    ("engine", "self._restore_backoff()", 1),
    ("engine", "recstatus.on_start(self)", 1),
    ("engine", "recstatus.on_stop(self)", 1),
    ("engine", "self._start_overlay()", 1),
    ("engine", "self.start_companion()", 1),
    ("engine", "self.loop.create_task(schedule.reminder_loop(self))", 1),
    ("engine", "self.notifier.flush(3)", 1),
    ("engine_checks", "self._save_backoff()", 4),
    ("engine_checks", "INSERT OR REPLACE INTO meta VALUES('tiktok_backoff', ?)", 1),
    ("engine_posts", "hostjobs.post_takeoff(self, acc, listed, now)", 1),
    ("engine_live", "recstatus.on_check(self, acc, live, now)", 1),
    ("engine_live", "recstatus.on_live_end(self, acc, s, captured)", 1),
    ("engine_live", "hostjobs.live_report(self, acc)", 1),
    ("engine_live", "sess.keep_out = erase.guard(self.db)", 1),
    ("engine_live", "if erase.holds_back(self.db, p):", 1),
    ("engine_record", "recstatus.on_manual_stop(self, handle)", 1),
    ("engine_record", "recstatus.on_record_failed(self, handle, str(e))", 1),
    ("engine_record", "recstatus.on_record_start(self, handle, r)", 1),
    ("engine_record", "recstatus.on_record_stop(self, handle, r, out)", 1),
    ("engine_record", "recstatus.kept_strict(self.db)", 1),
    ("engine_services", "companion.Api(self.db, self.settings, self.dp, self)", 1),
    ("engine_services", "companion.CompanionServer(", 1),
    ("engine_services", "OverlayServer(", 1),
    ("engine_services", "hostjobs.digest_due(self)", 1),
    ("engine_services", "hostjobs.run_digest, self", 1),
    ("engine_services", "hostjobs.monthly_due(self)", 1),
    ("engine_services", "hostjobs.run_monthly, self", 1),
)


def _mod(name: str):
    import importlib
    return importlib.import_module("tthostkit." + name)


def _text(name: str) -> str:
    return (PKG / f"{name}.py").read_text(encoding="utf-8")


def _raw(cls, name: str):
    v = inspect.getattr_static(cls, name)
    return v.__func__ if isinstance(v, (staticmethod, classmethod)) else v


def test_the_family_is_exactly_these_files():
    assert sorted(p.stem for p in PKG.glob("engine*.py")) == sorted(FAMILY)


def test_every_method_is_still_a_method_of_engine_and_lives_where_the_table_says():
    from tthostkit.engine import Engine
    assert sum(len(v) for v in METHODS.values()) == 96
    for part, names in METHODS.items():
        for name in names:
            fn = _raw(Engine, name)
            assert inspect.isfunction(fn), name
            assert fn.__module__ == "tthostkit." + part, (name, fn.__module__)
            assert inspect.iscoroutinefunction(fn) == (name in ASYNC), name
    assert isinstance(inspect.getattr_static(Engine, "_spawn"), staticmethod)
    assert isinstance(inspect.getattr_static(Engine, "who"), staticmethod)


def test_no_method_is_defined_twice_and_none_is_new_without_being_listed():
    from tthostkit.engine import Engine
    listed = {n for names in METHODS.values() for n in names}
    seen: dict[str, str] = {}
    for cls in Engine.__mro__:
        if not cls.__module__.startswith("tthostkit."):
            continue
        for name, v in vars(cls).items():
            v = v.__func__ if isinstance(v, (staticmethod, classmethod)) else v
            if inspect.isfunction(v):
                assert name not in seen, f"{name} is defined in {seen[name]} and in {cls.__name__}"
                seen[name] = cls.__name__
    # a method added later belongs in the METHODS table above too, so that this file keeps saying where things are
    assert set(seen) == listed, (sorted(set(seen) - listed), sorted(listed - set(seen)))


def test_class_values_that_moved_are_still_reached_through_engine():
    import threading

    from tthostkit.engine import Engine
    from tthostkit.engine_record import RecordMixin
    assert Engine.REC_RESTARTS == 5
    assert Engine._shrink_lock is RecordMixin._shrink_lock and isinstance(Engine._shrink_lock, type(threading.Lock()))


def test_signals_are_declared_on_engine_itself_and_the_parts_are_plain_classes():
    from PySide6.QtCore import QObject, Signal

    from tthostkit.engine import Engine
    for name in SIGNALS:
        assert isinstance(vars(Engine).get(name), Signal), name
    mro = Engine.__mro__
    assert mro[0] is Engine and mro[1] is QObject and mro[-1] is object
    parts = [c for c in mro if c.__module__.startswith("tthostkit.") and c is not Engine]
    assert [c.__name__ for c in parts] == ["ChecksMixin", "PostsMixin", "LiveMixin", "RecordMixin", "ServicesMixin"]
    for c in parts:
        assert not issubclass(c, QObject) and c.__bases__ == (object,)
        assert "__init__" not in vars(c)                       # construction is Engine's alone
        assert not any(isinstance(v, Signal) for v in vars(c).values()), c.__name__
    # QObject comes first, so a part must not use a name QObject already has: it would never be reached
    theirs = set(dir(QObject))
    for part, names in METHODS.items():
        if part != "engine":
            assert not theirs & set(names), theirs & set(names)


def test_signals_work_on_a_built_engine(tmp_path, monkeypatch):
    from PySide6.QtCore import QCoreApplication

    from tthostkit import paths
    from tthostkit.db import Database
    from tthostkit.engine import Engine
    from tthostkit.settings import Settings
    QCoreApplication.instance() or QCoreApplication([])
    monkeypatch.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp_path / "cfg"))
    s = Settings(tmp_path / "cfg" / "settings.json")
    dp = paths.DataPaths(tmp_path / "data")
    dp.ensure()
    db = Database(dp.db)
    eng = Engine(s, db, dp)
    got = []
    eng.live_changed.connect(lambda aid, on: got.append((aid, on)))
    eng.recording_changed.connect(lambda h, on: got.append((h, on)))
    eng.live_changed.emit(7, True)
    eng.recording_changed.emit("nova.demo", False)
    assert got == [(7, True), ("nova.demo", False)]
    assert eng.state() == "ok" and eng.update_specs() is not None and eng.busy_files() == set()   # one method from three files
    assert eng._relations_due_in({"id": 1, "overrides": None}) == 0.0
    db.close()


def test_every_name_other_modules_import_is_still_in_tthostkit_engine():
    eng = _mod("engine")
    missing = [n for n in EXPORTS if not hasattr(eng, n)]
    assert not missing, missing
    assert eng.Gate is _mod("engine_checks").Gate and eng.AccountWorker is _mod("engine_checks").AccountWorker
    assert eng._seconds is _mod("engine_record")._seconds
    # what tests replace to stand in for ffmpeg and pip is found by the code that uses it
    assert _mod("engine_record").Recorder is eng.Recorder and _mod("engine_services").run_proc is eng.run_proc


def test_every_part_logs_under_the_one_name():
    for name in FAMILY:
        assert _mod(name).log.name == "tthostkit.engine", name
        assert _text(name).count('logging.getLogger("tthostkit.engine")') == 1, name


def test_the_hooks_of_other_modules_are_in_place():
    for part, line, times in HOOKS:
        assert _text(part).count(line) == times, (part, line)
    whole = "".join(_text(n) for n in FAMILY)
    for _part, line, times in HOOKS:
        assert whole.count(line) == times, line                # and nowhere else in the family


def test_start_keeps_its_order():
    from tthostkit.engine import Engine
    src = inspect.getsource(Engine.start)
    order = ["self._reset_live_state()", "self._restore_backoff()", "recstatus.on_start(self)", "self.loop_thread.start()",
             "self._start_overlay()", "self.start_companion()", "threading.Timer(5.0, self._warm_live_library)"]
    at = [src.index(x) for x in order]
    assert at == sorted(at)
    loops = inspect.getsource(Engine._run_loop)
    at = [loops.index(x) for x in ("self._supervisor()", "self._housekeeping()", "self._updater()", "self._digest_loop()",
                                   "schedule.reminder_loop(self)", "run_forever()")]
    assert at == sorted(at)


def test_no_file_of_the_family_is_too_long_and_all_keep_their_line_endings():
    for name in FAMILY:
        raw = (PKG / f"{name}.py").read_bytes()
        n = raw.count(b"\n")
        assert 100 <= n <= MAX_LINES, (name, n)
        assert raw.count(b"\r\n") in (0, n), name              # one kind of line ending in a file (a checkout on a Mac has LF)


def test_the_updater_and_the_builds_pick_the_new_files_up():
    from tthostkit import updater
    assert "tthostkit" in updater.MANAGED                      # the whole folder is copied, new files with it
    assert "tthostkit.engine" in (PKG / "updater.py").read_text(encoding="utf-8")   # and the import check loads the family


@pytest.mark.parametrize("name", FAMILY)
def test_each_part_imports_on_its_own(name):
    """A fresh interpreter, this module first: an import that only works in one order would fail here."""
    code = (f"import tthostkit.{name} as m, sys; "
            "from tthostkit.engine import Engine; "
            "assert Engine.__mro__[1].__name__ == 'QObject'; "
            "print(sorted(k for k in sys.modules if k.startswith('tthostkit.engine')))")
    r = subprocess.run([sys.executable, "-X", "utf8", "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-600:]
    assert all(f"tthostkit.{n}" in r.stdout for n in FAMILY)


def test_the_engine_does_not_hide_qobject_thread():
    """`self.thread = …` in Engine.__init__ put a threading.Thread where every QObject has the method thread()."""
    from PySide6.QtCore import QObject
    from tthostkit import engine
    from tthostkit.engine import Engine
    src = inspect.getsource(engine)
    assert "self.thread " not in src and "self.thread." not in src and "self.loop_thread = threading.Thread(" in src
    assert Engine.thread is QObject.thread                     # the class does not shadow it either
    for name, part in inspect.getmembers(engine, inspect.isclass):
        if name.endswith("Mixin"):
            assert "self.thread" not in inspect.getsource(part), name
