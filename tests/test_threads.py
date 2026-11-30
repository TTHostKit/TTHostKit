"""Each account runs on its own thread; shared limits and the follower table must cope with that."""
import asyncio
import threading
import time

from tiktokwatch.engine import Gate


def test_gate_limits_across_loops():
    gate = Gate(2)
    running, peak, lock = [0], [0], threading.Lock()

    async def job():
        async with gate:
            with lock:
                running[0] += 1
                peak[0] = max(peak[0], running[0])
            await asyncio.sleep(0.05)
            with lock:
                running[0] -= 1

    threads = [threading.Thread(target=lambda: asyncio.run(job())) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(10)
    assert peak[0] == 2 and running[0] == 0


def test_engine_gives_each_account_a_thread(tmp_path, monkeypatch):
    monkeypatch.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    from PySide6.QtWidgets import QApplication
    from tiktokwatch import paths
    from tiktokwatch.db import Database
    from tiktokwatch.engine import Engine
    from tiktokwatch.settings import Settings
    app = QApplication.instance() or QApplication([])  # noqa: F841
    s = Settings()
    s.set("storage.data_root", str(tmp_path / "data"))
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    ids = [db.add_account(h) for h in ("demo_one", "demo_two", "demo_three")]
    eng = Engine(s, db, dp)
    seen: dict[int, str] = {}

    async def fake(acc):
        seen[acc["id"]] = threading.current_thread().name
        await asyncio.sleep(0.01)

    for name in ("check_live", "check_profile", "check_posts", "check_stories", "check_relations"):
        monkeypatch.setattr(eng, name, fake)
    monkeypatch.setattr(eng, "_relations_due_in", lambda acc: 0.0)
    s.set("monitor.stagger", 0)
    eng.start()
    end = time.time() + 15
    while len(seen) < 3 and time.time() < end:
        time.sleep(0.1)
    names = {w.thread.name for w in eng.workers.values()}
    eng.shutdown(5)
    assert set(seen) == set(ids)
    assert len(set(seen.values())) == 3 and set(seen.values()) == names  # one thread per account
    assert not eng.workers


def test_relations_model_updates_in_place():
    from PySide6.QtWidgets import QApplication
    from tiktokwatch.ui.pages.relations import RelationsModel
    app = QApplication.instance() or QApplication([])  # noqa: F841
    m = RelationsModel()
    resets, inserts = [], []
    m.modelReset.connect(lambda: resets.append(1))
    m.rowsInserted.connect(lambda _p, a, b: inserts.append((a, b)))
    row = lambda i: (str(i), (f"Name {i}", f"@h{i}", "1", "01 Jan 2026"))  # noqa: E731
    m.set_rows([row(i) for i in range(3)])
    assert m.rowCount() == 3 and resets == [1]
    m.set_rows([row(9), row(8)] + [row(i) for i in range(3)])  # new people on top
    m.set_rows([row(9), row(8)] + [row(i) for i in range(5)])  # more at the end
    assert inserts == [(0, 1), (5, 6)] and resets == [1]  # no rebuild
    m.set_rows([row(9), row(8)] + [row(i) for i in range(5)])
    assert resets == [1] and m.rowCount() == 7 and m.handle_at(0) == "@h9"


def test_toggle_stays_in_place_when_switched_on():
    """The switch once animated a property called "pos" - QWidget's own position - and slid to the
    left edge of its row when turned on."""
    import time as _t
    from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QWidget
    from tiktokwatch.ui.widgets import Toggle
    app = QApplication.instance() or QApplication([])
    row = QWidget()
    h = QHBoxLayout(row)
    h.addWidget(QLabel("ntfy push to phone"), 1)
    tg = Toggle(False)
    h.addWidget(tg)
    row.resize(600, 50)
    row.show()
    app.processEvents()
    before = tg.geometry()
    assert before.x() > 400
    tg.click()
    end = _t.time() + 0.4
    while _t.time() < end:
        app.processEvents()
    assert tg.isChecked() and tg.geometry() == before
    assert abs(tg.knob - 1.0) < 0.01
    row.close()


def test_profile_checks_rest_when_tiktok_limits_them(tmp_path, monkeypatch):
    """A refused profile page rests every account's profile check instead of failing each one."""
    monkeypatch.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    import asyncio as aio
    from PySide6.QtWidgets import QApplication
    from tiktokwatch.db import Database
    from tiktokwatch.engine import Engine
    from tiktokwatch.settings import Settings
    from tiktokwatch.tiktok import Limited
    app = QApplication.instance() or QApplication([])  # noqa: F841
    s = Settings()
    s.set("storage.data_root", str(tmp_path / "data"))
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    ids = [db.add_account(h) for h in ("demo_a", "demo_b")]
    eng = Engine(s, db, dp)
    calls = {"profile": 0}

    async def refused(acc):
        calls["profile"] += 1
        raise Limited("no data")

    async def fine(acc):
        await aio.sleep(0.01)

    monkeypatch.setattr(eng, "check_profile", refused)
    for name in ("check_live", "check_posts", "check_stories", "check_relations"):
        monkeypatch.setattr(eng, name, fine)
    monkeypatch.setattr(eng, "_relations_due_in", lambda acc: 0.0)
    s.set("monitor.stagger", 0)
    eng.start()
    end = time.time() + 8
    while time.time() < end and not all((db.account(i).get("last_error") or "").startswith("TikTok is limiting") for i in ids):
        time.sleep(0.1)
    until, tried = eng.limit_until, calls["profile"]
    fails = [w.fails["profile"] for w in eng.workers.values()]
    eng.shutdown(5)
    assert until > time.time() + 800                      # rested for about fifteen minutes
    assert tried <= 2 and fails == [0, 0]                 # one refusal rests them all; no failure counted
    assert all((db.account(i).get("last_error") or "").startswith("TikTok is limiting") for i in ids)
