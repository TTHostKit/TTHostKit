"""The pieces built side by side fit together: recordings and "Keep for ever", the team's notes, erasing a
person from everything added since, adding accounts safely, tables and their hints, the phone app's tables
and home, and the small faults found on the way. All names here are made up."""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QLabel, QMessageBox  # noqa: E402

from tthostkit import erase, games, logic, recstatus  # noqa: E402
from tthostkit.db import Database  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MAYA = {"id": "7001", "handle": "maya.demo", "nickname": "Maya"}
LEO = {"id": "7003", "handle": "leo.demo", "nickname": "Leo"}


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def pump(app, until=None, seconds=3.0):
    end = time.time() + seconds
    while time.time() < end:
        app.processEvents()
        if until is None or until():
            break
        time.sleep(0.01)
    app.processEvents()


@pytest.fixture(scope="module")
def win(app, tmp_path_factory):
    """The main window on a small made-up library, never the real settings or data."""
    tmp = tmp_path_factory.mktemp("fit")
    mp = pytest.MonkeyPatch()
    mp.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp / "settings"))
    mp.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp / "settings"))
    from tthostkit.engine import Engine
    from tthostkit.settings import Settings
    from tthostkit.ui import theme, widgets
    from tthostkit.ui.main_window import MainWindow
    from tthostkit.ui.pages import recordings as rec_mod

    mp.setattr(widgets, "_UI_STATE", {})
    mp.setattr(widgets, "save_ui_state", lambda: None)
    mp.setattr(rec_mod, "probe", lambda ffmpeg, path, thumb: (75.0, False))   # no ffmpeg in a test
    s = Settings(tmp / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp / "data"), "general.start_with_windows": False, "general.sidebar": "pinned"})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    now = time.time()
    for i, h in enumerate(("nova.demo", "kiran.demo")):
        aid = db.add_account(h)
        db.update_account(aid, user_id=str(100 + i), nickname=h.split(".")[0].title(), followers=10 + i)
        (dp.recordings / h).mkdir(parents=True, exist_ok=True)
        (dp.chatlogs / h).mkdir(parents=True, exist_ok=True)
        for k in range(2):
            start = now - (i * 2 + k + 1) * 86400
            stamp = time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(start))
            rec = dp.recordings / h / f"{h}_{stamp}.mp4"
            rec.write_bytes(b"x" * 2000)
            log = dp.chatlogs / h / f"{stamp}.jsonl"
            log.write_text(json.dumps({"t": "connect", "ts": start, "room_id": f"r{i}{k}", "title": "Demo"}) + "\n", encoding="utf-8")
            db.x("INSERT INTO live_sessions(account_id, room_id, started_ts, ended_ts, peak_viewers, comments, diamonds, "
                 "recording_path, chatlog_path) VALUES(?,?,?,?,?,?,?,?,?)",
                 (aid, f"room{i}{k}", start, start + 1800, 40 + i, 12, 300, str(rec), str(log)))
    theme.apply(app, "dark")
    w = MainWindow(app, s, db, Engine(s, db, dp))
    w.resize(1300, 820)
    yield w
    for p in list(w.pages.values()):
        if hasattr(p, "shutdown"):
            p.shutdown()
    w.hide()
    mp.undo()


def menu_of(app, open_menu, pick: str = "") -> list[str]:
    """Open a context menu, read what it offers, optionally choose one entry, and close it."""
    from PySide6.QtCore import QTimer
    seen: list[str] = []
    tries = [0]

    def look():
        m = QApplication.activePopupWidget()
        tries[0] += 1
        if m is None and tries[0] < 1500:
            QTimer.singleShot(20, look)
            return
        if m is not None:
            seen.extend(a.text() for a in m.actions())
            hit = next((a for a in m.actions() if a.text() == pick), None) if pick else None
            m.close()
            if hit is not None:
                hit.trigger()
    QTimer.singleShot(30, look)
    open_menu()
    return seen


# -- A. recordings and keep for ever ------------------------------------------------------------------
def test_removing_an_account_and_purging_orphans_know_every_per_account_store(tmp_path):
    db = Database(tmp_path / "a.sqlite3")
    gone, stays = db.add_account("old.demo"), db.add_account("nova.demo")

    def fill(aid, handle):
        db.x("INSERT INTO handover_notes(account_id, note, author, ts) VALUES(?,?,?,?)", (aid, "note", "Maya", 1.0))
        db.x("INSERT INTO studio_metrics(account_id, day, metric, value) VALUES(?,?,?,?)", (aid, "2026-11-01", "views", 5))
        recstatus.add_missed(db, aid, handle, "not_recorded", "The drive was full")
        for key in (f"giveaway_log:{aid}", f"schedule_plan:{aid}", f"schedule_ticks:{aid}", f"schedule_reminded:{aid}",
                    f"relations_done:{aid}", f"relations_hidden:{aid}:followers"):
            db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (key, "[]"))
    fill(gone, "old.demo")
    fill(stays, "nova.demo")
    db.x("INSERT OR REPLACE INTO meta VALUES('giveaway_log:1234', '[]')")      # left behind by an account removed long ago
    db.x("INSERT INTO missed_lives(account_id, handle, ts, kind, reason) VALUES(NULL, 'someone.demo', 1, 'unseen', 'x')")
    db.x("INSERT INTO kept_files(path, ts) VALUES('Recordings/old.demo/a.mp4', 1)")
    db.x("INSERT INTO companion_people(name, access, salt, key_hash) VALUES('Maya', 'view', 's', 'h')")
    db.x("INSERT INTO viewer_note_log(user_key, note, author, ts) VALUES('7001', 'kind', 'Maya', 1)")

    def left(aid):
        tables = sum(db.one(f"SELECT COUNT(*) n FROM {t} WHERE account_id=?", (aid,))["n"] for t in Database.ACCOUNT_TABLES)
        keys = [r["key"] for r in db.q("SELECT key FROM meta") if Database._meta_account(r["key"]) == aid]
        return tables, len(keys)
    assert left(gone) == (3, 6) and left(stays) == (3, 6)
    db.remove_account(gone)
    assert left(gone) == (0, 0) and left(stays) == (3, 6)
    assert db.purge_orphans() == 1                                               # only the stray draw log of account 1234
    assert db.one("SELECT COUNT(*) n FROM meta WHERE key='giveaway_log:1234'")["n"] == 0
    assert left(stays) == (3, 6)
    # what is not kept per account is never swept away with one
    assert db.one("SELECT COUNT(*) n FROM missed_lives WHERE account_id IS NULL")["n"] == 1
    for t in ("kept_files", "companion_people", "viewer_note_log"):
        assert db.one(f"SELECT COUNT(*) n FROM {t}")["n"] == 1
    # an orphan in each new table is found too
    for t, cols in (("handover_notes", "(account_id, note) VALUES(999, 'x')"), ("studio_metrics", "(account_id, day, metric) VALUES(999, 'd', 'm')"),
                    ("missed_lives", "(account_id, handle, ts, kind) VALUES(999, 'h', 1, 'unseen')")):
        db.x(f"INSERT INTO {t}{cols}")
    assert db.purge_orphans() == 3


def test_every_table_with_an_account_id_is_on_the_list(tmp_path):
    """A table added later with an account_id column must be added to Database.ACCOUNT_TABLES."""
    db = Database(tmp_path / "t.sqlite3")
    with_account = set()
    for r in db.q("SELECT name FROM sqlite_master WHERE type='table'"):
        cols = {c["name"] for c in db.q(f"PRAGMA table_info({r['name']})")}
        if "account_id" in cols:
            with_account.add(r["name"])
    assert with_account == set(Database.ACCOUNT_TABLES)
    assert Database._meta_account("giveaway_log:12") == 12 and Database._meta_account("relations_hidden:7:followers") == 7
    assert Database._meta_account("home.layout") is None and Database._meta_account("giveaway_log:x") is None


def test_library_recording_menu_has_keep_and_send_to_phone(win, app, monkeypatch):
    from PySide6.QtCore import QPoint
    win.show()
    win.go("accounts")
    page = win.page("accounts")
    page.select(win.db.account(handle="nova.demo")["id"])
    page.open_library("recordings")
    pump(app)
    lib = page.library
    assert lib.rec.rowCount() == 2
    seen = menu_of(app, lambda: lib._rec_menu(QPoint(5, lib.rec.rowViewportPosition(0) + 5)))
    assert "Keep for ever" in seen and "Send to phone…" in seen and "Replay with chat and gifts" in seen
    recstatus.set_kept(win.db, lib.rec.item(0, 0).data(0x0100), True)
    seen = menu_of(app, lambda: lib._rec_menu(QPoint(5, lib.rec.rowViewportPosition(0) + 5)))
    assert "Remove Keep for ever" in seen
    recstatus.set_kept(win.db, lib.rec.item(0, 0).data(0x0100), False)
    win.hide()


def test_chat_log_of_a_kept_recording_is_never_deleted_without_its_own_question(win, app, monkeypatch):
    from PySide6.QtCore import QFile
    win.show()
    win.go("accounts")
    page = win.page("accounts")
    page.select(win.db.account(handle="kiran.demo")["id"])
    page.open_library("chat")
    pump(app)
    lib = page.library
    logs = lib._all_log_files()
    assert len(logs) == 2
    rec = win.db.one("SELECT recording_path p FROM live_sessions WHERE chatlog_path=?", (str(logs[0]),))["p"]
    recstatus.set_kept(win.db, rec, True)
    assert recstatus.protected(win.engine.dp, win.db).covers(logs[0])
    boxes: list[str] = []
    plain: list[str] = []
    trashed: list[str] = []
    answer = {"kept": "spare"}

    def kept_box(marked, others):
        boxes.append(" ".join(f.name for f in marked))
        return None if answer["kept"] == "cancel" else answer["kept"]
    monkeypatch.setattr(lib, "_kept_question", kept_box)
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda _p, _t, text, *a, **k: plain.append(text) or QMessageBox.Yes))
    monkeypatch.setattr(QFile, "moveToTrash", staticmethod(lambda p: trashed.append(p) or os.remove(p) or True))

    answer["kept"] = "cancel"
    lib._delete_logs(list(logs), "all")
    assert boxes == [logs[0].name] and plain == [] and trashed == []

    answer["kept"] = "spare"                                   # delete only the other one
    lib._delete_logs(list(logs), "all")
    assert len(boxes) == 2 and len(plain) == 1 and "left alone" in plain[0]
    assert trashed == [str(logs[1])] and logs[0].exists()

    lib._delete_logs([logs[0]], "selected")                    # the kept one alone, left alone: nothing more is asked
    assert len(boxes) == 3 and len(plain) == 1 and logs[0].exists()

    answer["kept"] = "every"                                   # said in as many words: now it goes, after the usual question
    lib._delete_logs([logs[0]], "selected")
    assert len(plain) == 2 and trashed[-1] == str(logs[0]) and not logs[0].exists()
    assert recstatus.is_kept(win.db, rec)                      # the recording and its mark are not touched
    recstatus.set_kept(win.db, rec, False)
    win.hide()


def test_a_chat_log_is_not_deleted_when_the_kept_list_cannot_be_read(win, app, monkeypatch):
    lib = win.page("accounts").library
    said: list[str] = []
    monkeypatch.setattr(recstatus, "protected", lambda dp, db: (_ for _ in ()).throw(RuntimeError("locked")))
    monkeypatch.setattr(win, "toast", lambda text, *a, **k: said.append(text))
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *a, **k: pytest.fail("nothing may be asked")))
    f = win.engine.dp.chatlogs / "nova.demo" / "stray.jsonl"
    f.write_text("{}\n", encoding="utf-8")
    lib._delete_logs([f], "selected")
    assert f.exists() and said and "could not be read" in said[0]
    f.unlink()


def test_recordings_page_has_the_status_strip_and_the_missed_lives_tab(win, app):
    from tthostkit.ui.recstatus import MissedLivesList, RecordingStatusCard
    win.show()
    win.go("recordings")
    page = win.page("recordings")
    pump(app, lambda: page._scanned_once, 8.0)
    assert isinstance(page.status_card, RecordingStatusCard) and isinstance(page.missed_list, MissedLivesList)
    assert page.stack.currentIndex() == 0 and page.model.rowCount() == 4
    assert page.armed.text().endswith(page.status_card.pill.text().lstrip("● ")) and page.armed_text.text() == page.status_card.summary.text()
    acc = win.db.account(handle="nova.demo")
    mid = recstatus.add_missed(win.db, acc["id"], "nova.demo", "not_recorded", "The recordings drive was full")
    page.refresh()
    assert page.missed_pill.text() == "1 missed"
    page.tabs.buttons["status"].click()
    pump(app)
    assert page.stack.currentIndex() == 1 and page.status_card.isVisible() and page.missed_list.isVisible()
    assert page.missed_pill.text() == ""                        # the list itself is on show now
    page.missed_list.mark([mid])
    page.tabs.buttons["list"].click()
    pump(app)
    assert page.stack.currentIndex() == 0 and page.missed_pill.text() == ""
    for w in (page.tabs, page.status_card, page.missed_list):
        assert w.accessibleName()
    win.hide()


def test_recordings_send_to_phone_opens_the_code_window_and_delete_asks_by_name(win, app, monkeypatch):
    from PySide6.QtCore import QFile, QPoint
    from tthostkit.ui import recstatus as rs_ui
    win.show()
    win.go("recordings")
    page = win.page("recordings")
    pump(app, lambda: page._scanned_once, 8.0)
    page.view.selectRow(0)
    pump(app)
    r = page.selected()[0]
    sent: list = []
    monkeypatch.setattr(rs_ui, "send_to_phone", lambda w, path: sent.append(path))
    acts = menu_of(app, lambda: page._menu(QPoint(8, page.view.rowViewportPosition(0) + 8)), pick="Send to phone…")
    assert "Send to phone…" in acts and not any("copy its link" in k for k in acts)
    assert sent == [r["path"]]

    # delete: a kept recording goes only through the question that names it
    recstatus.set_kept(win.db, r["path"], True)
    page._read_kept()
    named: list = []
    answers = iter([None, "others", "all"])

    def confirm(w, paths, parent=None):
        named.append([Path(p).name for p in paths])
        a = next(answers)
        if a is None:
            return None
        if a == "others":
            return [Path(p) for p in paths if not recstatus.is_kept(w.db, p)]
        for p in paths:
            recstatus.set_kept(w.db, p, False)                  # what "Delete it anyway" does
        return [Path(p) for p in paths]
    monkeypatch.setattr(rs_ui, "confirm_delete", confirm)
    asked: list[str] = []
    trashed: list[str] = []
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda _p, _t, text, *a, **k: asked.append(text) or QMessageBox.Yes))
    monkeypatch.setattr(QFile, "moveToTrash", staticmethod(lambda p: trashed.append(p) or os.remove(p) or True))
    page._delete()                                              # cancelled
    assert len(named) == 1 and trashed == [] and asked == []
    page._delete()                                              # "leave it alone"
    assert trashed == [] and asked == [] and recstatus.is_kept(win.db, r["path"])
    page._delete()                                              # "delete it anyway": that was the question, no second one
    assert trashed == [r["path"]] and asked == [] and not recstatus.is_kept(win.db, r["path"])
    assert page.model.rowCount() == 3
    win.hide()


def test_a_kept_mark_comes_back_when_the_second_question_is_answered_no(win, app, monkeypatch):
    from PySide6.QtCore import QFile
    from tthostkit.ui import recstatus as rs_ui
    win.show()
    win.go("recordings")
    page = win.page("recordings")
    pump(app, lambda: page._scanned_once, 8.0)
    page.view.selectAll()
    pump(app)
    rows = page.selected()
    recstatus.set_kept(win.db, rows[0]["path"], True)

    def every(w, paths, parent=None):
        for p in paths:
            recstatus.set_kept(w.db, p, False)
        return [Path(p) for p in paths]
    monkeypatch.setattr(rs_ui, "confirm_delete", every)
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *a, **k: QMessageBox.No))
    monkeypatch.setattr(QFile, "moveToTrash", staticmethod(lambda p: pytest.fail("nothing may be deleted")))
    page._delete()
    assert recstatus.is_kept(win.db, rows[0]["path"]) and page.model.rowCount() == len(rows)
    recstatus.set_kept(win.db, rows[0]["path"], False)
    win.hide()


# -- B. team and notes -------------------------------------------------------------------------------
def test_handover_note_sits_on_the_account_overview_and_follows_the_account(win, app):
    from tthostkit import notes
    from tthostkit.ui.team import HandoverNote
    win.show()
    win.go("accounts")
    page = win.page("accounts")
    nova, kiran = (win.db.account(handle=h)["id"] for h in ("nova.demo", "kiran.demo"))
    page.select(nova)
    page.open_library("overview")
    pump(app)
    note = page.handover
    assert isinstance(note, HandoverNote) and note.isVisible() and note.account_id == nova
    assert page.dv.indexOf(note) == page.dv.indexOf(page.section_row) + 1 and page.dv.indexOf(note) < page.dv.indexOf(page.chart_card)
    note.text.insertPlainText("Giveaway promised for Friday")    # typed and not saved
    page._data_sig = None
    page.refresh()                                               # a refresh of the same account leaves the typing alone
    assert note.text.toPlainText() == "Giveaway promised for Friday"
    page.select(kiran)                                           # leaving the account keeps what was typed
    pump(app)
    assert note.account_id == kiran and note.text.toPlainText() == ""
    assert notes.handover(win.db, nova)["note"] == "Giveaway promised for Friday"
    page.open_library("posts")
    pump(app)
    assert not note.isVisible()                                  # only on the Overview
    page.open_library("overview")
    win.hide()


def test_team_panel_text_is_whole_and_a_failing_panel_does_not_take_the_section(win, app, monkeypatch):
    from tthostkit.settings_schema import SCHEMA
    from tthostkit.ui import team as team_ui
    from tthostkit.ui.pages import settings_page as sp_mod
    win.show()
    win.resize(1040, 680)
    win.go("settings")
    sp = win.page("settings")
    sp.nav.setCurrentRow([s.id for s in SCHEMA].index("phone") + 1)
    pump(app)
    pump(app)
    panel = sp.findChild(team_ui.TeamPanel)
    assert panel is not None
    for lb in panel.findChildren(QLabel):
        if lb.wordWrap() and lb.isVisible() and lb.text():
            assert lb.height() >= lb.heightForWidth(lb.width()), lb.text()[:40]
    src = (ROOT / "tthostkit" / "ui" / "pages" / "settings_page.py").read_text(encoding="utf-8")
    assert "Every phone has to scan the new code again" not in src and "people you added keep their own links" in src

    # the card that cannot be built is left out; the section and its settings still open
    monkeypatch.setattr(team_ui, "TeamPanel", lambda *_a, **_k: (_ for _ in ()).throw(RuntimeError("no team")))
    page = sp_mod.SettingsPage(win)
    page.nav.setCurrentRow([s.id for s in SCHEMA].index("phone") + 1)
    pump(app)
    assert "companion.enabled" in page.section_of
    page.deleteLater()
    win.resize(1300, 820)
    win.hide()


def test_the_settings_section_list_never_scrolls_sideways_and_a_cut_name_is_in_its_tooltip(win, app):
    from PySide6.QtCore import Qt
    win.show()
    win.resize(1040, 680)
    win.go("settings")
    sp = win.page("settings")
    pump(app)
    nav = sp.nav
    assert nav.horizontalScrollBarPolicy() == Qt.ScrollBarAlwaysOff and nav.textElideMode() == Qt.ElideRight
    split = nav.parentWidget()
    split.setSizes([150, split.width() - 150])                 # the narrowest the list goes
    pump(app)
    wide = nav.viewport().width()
    assert nav.horizontalScrollBar().maximum() == 0            # nothing to scroll to: no row is wider than the list
    assert all(nav.visualItemRect(nav.item(i)).width() <= wide for i in range(nav.count()))
    fm, cut = nav.fontMetrics(), 0
    for i in range(nav.count()):
        it = nav.item(i)
        if fm.horizontalAdvance(it.text()) > wide - nav.iconSize().width() - 22:
            cut += 1
            assert it.toolTip().startswith(it.text().strip())  # the whole name, for a name that ends in "…"
        else:
            assert not it.toolTip().startswith(it.text().strip() + "\n")
    split.setSizes([380, split.width() - 380])
    pump(app)
    assert not any(nav.item(i).toolTip().startswith(nav.item(i).text().strip() + "\n") for i in range(nav.count()))
    win.resize(1300, 820)
    win.hide()


# -- C. erase reaches what was added since ---------------------------------------------------------------
def draw_of(*winners, ts=1.0):
    return {"id": "d%d" % ts, "ts": ts, "live": "", "rule": {}, "rule_text": "Typed JOIN", "entrants": 9, "entries": 9,
            "winners": [dict(w, entries=1) for w in winners], "redraw_of": ""}


def test_erase_takes_the_person_out_of_giveaway_draws(tmp_path):
    from tthostkit.settings import Settings
    s = Settings(tmp_path / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    a, b = db.add_account("nova.demo"), db.add_account("kiran.demo")
    games.add_to_log(db, a, draw_of(MAYA, LEO, ts=1))
    games.add_to_log(db, a, draw_of(LEO, ts=2))
    games.add_to_log(db, b, draw_of({"id": "", "handle": "Maya.Demo", "nickname": "Maya"}, ts=3))   # known by username only
    pre = erase.preview(db, dp, MAYA)
    assert pre["draws"] == 2 and pre["total"] >= 2 and "2 wins in giveaway draws" in erase.summary(pre)
    assert len(games.load_log(db, a)[0]["winners"]) == 2                      # a preview touches nothing
    res = erase.erase(db, dp, MAYA)
    assert res["draws"] == 2
    log_a, log_b = games.load_log(db, a), games.load_log(db, b)
    assert [w["handle"] for w in log_a[0]["winners"]] == ["leo.demo"] and log_a[0]["removed"] == 1
    assert log_a[1]["winners"][0]["handle"] == "leo.demo" and log_b[0]["winners"] == [] and log_b[0]["entrants"] == 9
    assert "maya" not in json.dumps([log_a, log_b]).lower()
    assert erase.erase(db, dp, MAYA)["draws"] == 0                           # a second run finds nothing
    # without "do not store again" the draws are cleaned all the same
    games.add_to_log(db, a, draw_of(LEO, ts=4))
    assert erase.erase(db, dp, LEO, remember=False)["draws"] == 3
    assert all(not d["winners"] for d in games.load_log(db, a))


def test_erase_cleans_notes_and_their_history_and_leaves_the_team_alone(tmp_path):
    from tthostkit import team
    from tthostkit.settings import Settings
    s = Settings(tmp_path / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    db.add_account("nova.demo")
    t = team.Team(db)
    t.add("Maya", "view")                                                     # a helper who happens to share the viewer's name
    for key in ("7001", "@maya.demo"):
        db.x("INSERT INTO viewer_notes(user_key, note, updated_ts) VALUES(?,?,?)", (key, "sends roses", 1.0))
        db.x("INSERT INTO viewer_note_log(user_key, note, author, ts) VALUES(?,?,?,?)", (key, "older words", "Owner", 0.5))
    db.x("INSERT INTO viewer_note_log(user_key, note, author, ts) VALUES('7003', 'about Leo', 'Maya', 0.5)")
    res = erase.erase(db, dp, MAYA)
    assert res["db"]["notes"] == 2
    assert db.one("SELECT COUNT(*) n FROM viewer_notes")["n"] == 0
    assert [r["user_key"] for r in db.q("SELECT user_key FROM viewer_note_log")] == ["7003"]
    assert [p["name"] for p in t.people()] == ["Maya"]                       # the team is people who help, not viewers


def test_erase_counts_saved_reports_with_the_other_exports_and_deletes_none(tmp_path):
    from tthostkit.settings import Settings
    s = Settings(tmp_path / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    db.add_account("nova.demo")
    folder = Path(dp.exports) / "nova.demo"
    folder.mkdir(parents=True, exist_ok=True)
    report = folder / "nova.demo_2026-11-30_report.html"
    report.write_text("<p>Top gifter: Maya (@maya.demo)</p>", encoding="utf-8")
    words = folder / "nova.demo_2026-11-30_report.txt"
    words.write_text("Thank you @maya.demo and @leo.demo", encoding="utf-8")
    other = folder / "nova.demo_2026-11-29_report.txt"
    other.write_text("Thank you @leo.demo", encoding="utf-8")
    assert erase.preview(db, dp, MAYA)["exports"] == sorted([str(report), str(words)])
    res = erase.erase(db, dp, MAYA)
    assert res["exports"] == sorted([str(report), str(words)])
    assert report.exists() and words.exists() and other.exists()             # exports are the user's own files: told, not deleted


def test_a_running_poll_drops_the_vote_of_someone_erased_meanwhile():
    out: set = set()
    poll = games.Poll([{"key": "tea"}, {"key": "coffee"}], 60, kept_out=lambda uid, h="": str(uid) in out or str(h) in out, now=100.0)
    poll.feed({"t": "comment", "ts": 101.0, "user": MAYA, "text": "tea"})
    poll.feed({"t": "comment", "ts": 102.0, "user": LEO, "text": "coffee"})
    poll.feed({"t": "comment", "ts": 103.0, "user": {"handle": "sam.demo"}, "text": "tea"})
    assert poll.state(110.0)["total"] == 3
    out.update({"7001", "sam.demo"})
    st = poll.state(111.0)
    assert st["total"] == 1 and st["leaders"] == ["coffee"]


# -- D. add accounts safely ---------------------------------------------------------------------------------
def test_only_what_can_be_a_username_is_taken():
    ok, bad = logic.split_handles("@Nova.Demo, kiran_demo\nhttps://www.tiktok.com/@Trail.Demo?lang=en  tiktok.com/@maya.demo/video/7?x=1 @nova.demo")
    assert ok == ["nova.demo", "kiran_demo", "trail.demo", "maya.demo"] and bad == []
    ok, bad = logic.split_handles("Please add my friend's account, it's @nova.demo! Thanks :)")
    # plain words can be usernames, so they pass; what cannot be one is handed back to be shown
    assert ok == ["please", "add", "my", "account", "thanks"] and bad == ["friend's", "it's", "@nova.demo!", ":)"]
    for text in ("a", "@", "x" * 25, "nova.", "@nova.", "héllo", "nova@demo", "https://example.com/@nova.demo",
                 "https://www.tiktok.com/nova.demo", "tiktok.com/@", "#nova", "demo!", "(nova)", "nottiktok.com/@nova.demo"):
        assert logic.split_handles(text)[0] == [], text
    assert logic.split_handles("ab")[0] == ["ab"] and logic.split_handles("x" * 24)[0] == ["x" * 24]
    assert logic.split_handles("")[0] == [] and logic.split_handles(None) == ([], [])
    assert logic.split_handles("nova.demo; kiran.demo\tm.tiktok.com/@trail.demo")[0] == ["nova.demo", "kiran.demo", "trail.demo"]
    assert logic.parse_handles("@aa, bb\nhttps://www.tiktok.com/@cc?x=1  @aa") == ["aa", "bb", "cc"]
    ok, bad = logic.split_handles("nova.demo it's héllo! it's")
    assert ok == ["nova.demo"] and bad == ["it's", "héllo!"]
    assert logic.not_usernames_text(bad) == "Not a username: it's, héllo!"
    assert logic.not_usernames_text([]) == ""
    assert logic.not_usernames_text([str(i) + "!" for i in range(9)], limit=6).endswith("and 3 more")
    assert "…" in logic.not_usernames_text(["x" * 80 + "!"])


def test_add_accounts_dialog_shows_what_is_added_and_what_is_not(win, app):
    from tthostkit.ui.pages.accounts import AddDialog
    d = AddDialog(win.page("accounts"))
    assert not d.ok.isEnabled() and d.not_added.isHidden()
    d.edit.setPlainText("@maya.demo, it's héllo!\nhttps://www.tiktok.com/@trail.demo")
    assert d.handles() == ["maya.demo", "trail.demo"] and d.rejected() == ["it's", "héllo!"]
    assert d.will_add.text() == "Will add 2 accounts: @maya.demo, @trail.demo" and d.ok.isEnabled()
    assert d.not_added.text() == "Not a username: it's, héllo!" and not d.not_added.isHidden()
    d.edit.setPlainText("!!! ???")
    assert not d.ok.isEnabled() and "Nothing here can be a TikTok username" in d.will_add.text()
    d.edit.setPlainText("maya.demo")
    assert d.will_add.text() == "Will add 1 account: @maya.demo" and d.not_added.isHidden()
    d.deleteLater()


def test_first_run_step_one_reports_what_is_not_a_username(win, app):
    from tthostkit.ui import firstrun
    before = {a["handle"] for a in win.db.accounts()}
    d = firstrun.SetupDialog(win)
    d.handle_edit.setText("it's héllo!")
    assert d.add_note.text() == "Not a username: it's, héllo!."
    assert d._add() is False and d.add_note.text().startswith("That does not look like a username")
    assert "Not a username: it's, héllo!" in d.add_note.text()
    d.handle_edit.setText("@pixel.demo, héllo!")
    assert d.add_note.text() == "Will add: @pixel.demo. Not a username: héllo!."
    assert d._add() is True
    assert {a["handle"] for a in win.db.accounts()} - before == {"pixel.demo"}
    assert d.add_note.text() == "Added. The first check is starting. Not a username: héllo!."
    d.handle_edit.setText("nova.demo")
    assert d.add_note.text() == ""                                  # one plain username needs no preview
    win.db.remove_account(win.db.account(handle="pixel.demo")["id"])
    d.pairing.shutdown() if getattr(d, "pairing", None) is not None else None
    d.deleteLater()


# -- E. tables and hints ----------------------------------------------------------------------------------
HINT_FILES = ("ui/wholelive.py", "ui/livetabs.py", "ui/pages/relations.py", "ui/pages/live.py", "ui/pages/insights.py",
              "ui/pages/pastlive.py", "ui/pages/scorecards.py", "ui/pages/hosttools.py")


def test_every_analytics_table_has_the_row_look(app):
    from tthostkit.ui.pages.insights import make_table
    from tthostkit.ui.tablelook import RowLook
    t = make_table(["Viewer", "Segment", "Diamonds"])
    assert isinstance(t._row_look, RowLook) and t.itemDelegate() is t._row_look
    t.on_double(lambda r, c: None)
    t._row_look.forget()
    assert t._row_look._capabilities()[0] is True          # a double-click action shows as the arrow at the end of the row


def test_hints_name_what_is_on_screen_not_only_the_mouse():
    """A hint about a table row names the arrow or the three dots at the end of the row."""
    for rel in HINT_FILES:
        src = (ROOT / "tthostkit" / rel).read_text(encoding="utf-8")
        for n, line in enumerate(src.splitlines(), 1):
            code = line.split("#", 1)[0]
            if '"""' in code or '"' not in code or not re.search(r"(?i)\b(double|right)-click", code) or "heading" in code:
                continue
            if "Right-click an account" in code:
                continue    # the list of accounts draws its rows itself and has no row buttons: the hint is still true
            assert re.search(r"arrow at the end|three dots", code), f"{rel}:{n}: {line.strip()[:110]}"
    lib = (ROOT / "tthostkit" / "ui" / "pages" / "library.py").read_text(encoding="utf-8")
    assert "The arrow at the end of a row replays it" in lib and "row_look(self.rec" in lib


def test_phone_tables_say_what_their_columns_are_and_carry_copy_buttons():
    from tthostkit import cells, companion, views
    from tthostkit.drill import Section
    sec = Section("All gifters", ["Viewer", "Segment", "Diamonds", "Note"],
                  [["Maya  @maya.demo", "Whale", "1,200", "kind"], ["Leo  @leo.demo", "Regular", "–", "new here"]],
                  people=[dict(MAYA), dict(LEO)], kinds={0: "person"})
    v = views.View("gifters", "Who gives?", answer=["Two people."], tables=[sec])
    v.actions = [{"label": "Copy: short", "tip": "Copy the short text", "copy": "Thank you Maya and Leo"},
                 {"label": "Save as a spreadsheet (CSV)", "run": "income_export"},          # a file on the PC: not for the phone
                 {"label": "Empty", "copy": "  "}]
    j = companion.view_json(v)
    assert j["tables"][0]["kinds"] == {"0": "person", "1": "chip", "2": "number", "3": "text"}
    assert "hints" not in j["tables"][0]
    assert j["actions"] == [{"label": "Copy: short", "tip": "Copy the short text", "copy": "Thank you Maya and Leo"}]
    assert j["tones"]["whale"] == cells.TONES["whale"]
    json.dumps(j)
    js = (ROOT / "tthostkit" / "companion_web" / "app.js").read_text(encoding="utf-8")
    assert "t.kinds" in js and "t.hints" not in js and "col_hints" not in js and "copyText(a.copy)" in js
    css = (ROOT / "tthostkit" / "companion_web" / "app.css").read_text(encoding="utf-8")
    for tone in set(cells.TONES.values()) - {"neutral"}:
        assert f".pill.t-{tone}" in css, tone


@pytest.fixture()
def phone_api(tmp_path):
    from tthostkit import companion
    from tthostkit.settings import Settings
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    now = time.time()
    aid = db.add_account("nova.demo")
    db.update_account(aid, user_id="100", nickname="Nova", followers=10, is_live=1, live_since=now - 600)
    db.add_event("live_start", "Nova is LIVE", "body", aid, "nova.demo")
    folder = dp.recordings / "nova.demo"
    folder.mkdir(parents=True, exist_ok=True)
    rec = folder / f"nova.demo_{time.strftime('%Y-%m-%d_%H-%M-%S', time.localtime(now - 7200))}.mp4"
    rec.write_bytes(b"x" * 5000)
    recstatus.add_missed(db, aid, "nova.demo", "not_recorded", f"The Recordings folder cannot be reached ({dp.recordings})", ts=now - 3600)

    class Eng:
        recorders: dict = {}
        sessions: dict = {}
        paused = offline = False
    eng = Eng()
    eng.dp = dp
    return {"api": companion.Api(db, s, dp, eng), "db": db, "dp": dp, "aid": aid, "rec": rec, "tmp": tmp_path}


def test_phone_home_shows_the_home_sections_in_the_chosen_order_without_any_path(phone_api):
    from tthostkit import home
    api, db = phone_api["api"], phone_api["db"]
    d = api.home()
    ids = [s["id"] for s in d["sections"]]
    assert ids[:2] == ["live", "recorded"] and "disk" in ids and "activity" in ids
    assert [t["label"] for t in d["tiles"]] == ["Live right now", "Recorded · 7 days", "New posts · 7 days", "Needs attention"]
    assert not any(t["label"] == "Accounts watched" for t in d["tiles"])
    rec = next(s for s in d["sections"] if s["id"] == "recorded")
    row = rec["rows"][0]
    assert "path" not in row and row["url"].startswith("/media/file/r/") and row["plays"] is True and row["name"] == "Nova"
    token = row["url"].rsplit("/", 1)[1]
    assert recstatus.shared_file(phone_api["dp"], "r", token) == phone_api["rec"].resolve()
    assert rec["missed"][0]["reason"] == "The Recordings folder cannot be reached"        # the folder on the PC is not said
    blob = json.dumps(d)
    assert str(phone_api["tmp"]) not in blob and str(phone_api["tmp"]).replace("\\", "\\\\") not in blob
    assert phone_api["rec"].name not in blob.replace(row["name_of_file"], "")             # the file's name once, never its place
    # the order and what is hidden are the ones chosen on the PC
    home.set_layout(db, ["disk", "recorded", "live"] + [i for i in home.IDS if i not in ("disk", "recorded", "live")], ["week", "recorded"])
    api._home = None
    ids = [s["id"] for s in api.home()["sections"]]
    assert ids[0] == "disk" and "recorded" not in ids and ids.index("disk") < ids.index("live")


def test_phone_home_falls_back_to_the_plain_home_when_the_sections_fail(phone_api, monkeypatch):
    from tthostkit import home
    monkeypatch.setattr(home, "overview", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    d = phone_api["api"].home()
    assert d["sections"] is None and d["live"] and [t["label"] for t in d["tiles"]][0] == "Live right now"
    assert not any(t["label"] == "Accounts watched" for t in d["tiles"])


def test_sentences_for_the_phone_lose_the_folder_on_the_pc():
    from tthostkit.companion import _no_paths
    assert _no_paths(r"The Recordings folder cannot be reached (D:\Data\Recordings). Connect its drive.") == \
        "The Recordings folder cannot be reached. Connect its drive."
    assert _no_paths("The Recordings folder cannot be reached (/Volumes/Data/Recordings).") == "The Recordings folder cannot be reached."
    assert _no_paths("Only 1.2 GB is free (that is little).") == "Only 1.2 GB is free (that is little)."


# -- F. small faults ----------------------------------------------------------------------------------------
def test_every_event_kind_has_a_tag_and_a_style():
    from tthostkit.notifier import TAGS
    from tthostkit.settings_schema import EVENT_KINDS
    from tthostkit.ui.rows import EVENT_STYLE
    for kind, _label in EVENT_KINDS:
        assert kind in TAGS, kind
        assert kind in EVENT_STYLE, kind
    for kind in ("live_reminder", "missed_live", "post_takeoff", "app_update", "cleanup", "update"):
        assert kind in EVENT_STYLE


def test_segmented_knows_its_own_width(app):
    from tthostkit.ui.widgets import Segmented
    for opts in ([("all", "Everything"), ("comment", "Chat"), ("gift", "Gifts"), ("follow", "Follows"), ("guest", "Guests"), ("battle", "Battles")],
                 [("overview", "Overview"), ("posts", "Posts & stories"), ("recordings", "Recordings"), ("chat", "Chat logs"),
                  ("followers", "Followers"), ("following", "Following")]):
        s = Segmented(opts, opts[0][0])
        s.ensurePolished()
        m = s.layout().contentsMargins()
        real = sum(b.sizeHint().width() for b in s.buttons.values()) + m.left() + m.right() + s.layout().spacing() * (len(opts) - 1)
        est = s._width_for(False)
        assert real - 2 <= est <= real + 4 * len(opts), (est, real)      # it used to say some 15 px a button too many
        s.deleteLater()


def test_empty_state_text_always_has_its_height(app):
    from PySide6.QtWidgets import QStackedWidget, QVBoxLayout, QWidget
    from tthostkit.ui.widgets import Card, EmptyState, WrapLabel
    host = QWidget()
    v = QVBoxLayout(host)
    stack = QStackedWidget()
    card = Card()
    es = EmptyState("search", "Nothing found", "No saved comment, gift, follow, guest or battle fits these words and filters. "
                    "Try fewer words, another kind, or a longer period.", compact=True)
    card.add(es)
    stack.addWidget(card)
    v.addWidget(stack)
    for width in (220, 300, 900):
        host.resize(width, 600)
        host.grab()                                        # lays it out, without showing a window
        pump(app)
        labels = [lb for lb in es.findChildren(WrapLabel) if lb.text()]
        assert len(labels) == 2
        for lb in labels:
            assert lb.height() >= lb.heightForWidth(lb.width()) > 0, (width, lb.text()[:20], lb.height())
            assert lb.width() <= 380 or lb.text() == "Nothing found"
        text = labels[1]
        assert abs((text.x() + text.width() / 2) - es.width() / 2) <= 2      # in the middle of its place
    host.deleteLater()


def test_ticked_boxes_show_a_tick(app, tmp_path, monkeypatch):
    monkeypatch.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp_path / "settings"))
    monkeypatch.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    from tthostkit.ui import copilot, theme
    url = theme.tick_url("#FFFFFF")
    assert url and Path(url).is_file() and "<svg" in Path(url).read_text(encoding="utf-8") and str(tmp_path).replace("\\", "/") in url
    assert "QCheckBox::indicator:checked { image: url(" in theme._arrows(theme.current())
    sheet = copilot.sheet(12)
    assert re.search(r'QCheckBox::indicator:checked \{ image: url\("[^"]+\.svg"\); \}', sheet)


def test_demo_chat_never_repeats_a_line_twice_running(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("demo_seed_fit", ROOT / "scripts" / "demo_seed.py")
    ds = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ds)
    for seed in (1, 2, 3):
        f, _peak, com, _dia = ds.write_live(tmp_path / str(seed), time.time() - 7200, 40, seed, [0, 1, 2, 3], 4)
        said: dict[str, str] = {}
        before = ""
        n = 0
        for line in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["t"] != "comment":
                continue
            n += 1
            assert r["text"] != before and r["text"] != said.get(r["user"]["id"]), (seed, r)
            before = said[r["user"]["id"]] = r["text"]
        assert n == com > 50


def test_one_line_hooks_are_plain_imports():
    for rel in ("ui/replay.py", "ui/pages/live.py"):
        src = (ROOT / "tthostkit" / rel).read_text(encoding="utf-8")
        assert "__import__(" not in src, rel
    import tthostkit.ui.livetools  # noqa: F401 - and none of the three needs another to be loaded first
    import tthostkit.ui.pages.live  # noqa: F401
    import tthostkit.ui.replay  # noqa: F401


def test_any_saved_live_opens_on_the_live_page_however_old(win, app):
    now = time.time()
    aid = win.db.add_account("many.demo")
    win.db.update_account(aid, user_id="900", nickname="Many")
    for k in range(86):
        start = now - (k + 2) * 86400
        win.db.x("INSERT INTO live_sessions(account_id, room_id, started_ts, ended_ts, peak_viewers, comments, diamonds) "
                 "VALUES(?,?,?,?,?,?,?)", (aid, f"many{k}", start, start + 1800, 10, 1, 5))
    from tthostkit import hostdata
    lives = hostdata.grouped(win.db, aid)
    assert len(lives) == 86
    win.show()
    win.go("live")
    page = win.page("live")
    page.open_past(aid, lives[-1]["key"])                      # the oldest: far beyond the 80 the table lists
    pump(app)
    pane = page.pane
    assert pane is not None and len(pane.blist) == 86 and pane.table.rowCount() <= pane.LISTED
    assert pane.view is not None and pane.view.b["key"] == lives[-1]["key"] if hasattr(pane.view, "b") else pane.view is not None
    assert "newest 80" in pane.past_head.sub.text()
    pane.back()
    win.db.remove_account(aid)
    page._drop_pane()
    win.hide()


# -- the screenshot runner -------------------------------------------------------------------------------------
class _FakeSettings:
    def __init__(self):
        self.values = {"general.theme": "dark", "general.confirm_quit": True}
        self.saves = 0

    def get(self, k):
        return self.values.get(k)

    def set(self, k, v):
        self.values[k] = v
        self.save()

    def save(self):
        self.saves += 1

    def mark_setup_done(self, done=True):
        self.saves += 1


def test_screenshot_runner_waits_for_each_step_and_names_it_after_itself(app, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QWidget
    from tthostkit import screens

    class Win(QWidget):
        def __init__(self):
            super().__init__()
            self.settings = _FakeSettings()
            self.quit = 0

        def quit_app(self):
            self.quit += 1
    win = Win()
    run = screens.ScreenshotRunner(app, win, tmp_path / "shots", 0)
    state = {"where": "", "ready_at": 0.0}
    grabbed: list[tuple[str, str, bool]] = []
    monkeypatch.setattr(run, "_grab", lambda st: grabbed.append((st.name, state["where"], time.monotonic() >= state["ready_at"])))

    def go(name, delay):
        state.update(where=name, ready_at=time.monotonic() + delay)
    run._protect()
    run.steps = [screens.Step("slow_page", lambda: go("slow_page", 0.9), lambda: time.monotonic() >= state["ready_at"]),
                 screens.Step("theme", lambda: win.settings.set("general.theme", "light"), grab=False),
                 screens.Step("quick_page", lambda: go("quick_page", 0.0), lambda: True),
                 screens.Step("never_ready", lambda: go("never_ready", 99), lambda: False, timeout=0.8),
                 screens.Step("broken", lambda: 1 / 0)]
    run._next()
    pump(app, lambda: win.quit == 1, 15.0)
    assert win.quit == 1
    assert grabbed == [("slow_page", "slow_page", True), ("quick_page", "quick_page", True), ("never_ready", "never_ready", False)]
    assert run.late == ["never_ready"]
    assert win.settings.saves == 0 and win.settings.values["general.theme"] == "light"    # changed in memory, never written
    win.settings.mark_setup_done()
    assert win.settings.saves == 0
    win.deleteLater()


def test_screenshot_plan_covers_the_new_pages_and_never_opens_the_setup_by_itself(monkeypatch):
    from tthostkit import screens
    src = (ROOT / "tthostkit" / "screens.py").read_text(encoding="utf-8")
    assert "singleShot(700" not in src and "firstrun.open(" not in src and "maybe_open" not in src
    for word in ("recordings", "settings_essentials", "settings_phone_team", "dialog_first_run", "before_you_go_live", "clip_maker",
                 '("report", self._report)', "insights_summary_", "recordings_status"):
        assert word in src, word
    assert "recordings" in screens.PAGES and "search" in screens.PAGES and screens.PAGES[0] == "dashboard"
    app_src = (ROOT / "tthostkit" / "app.py").read_text(encoding="utf-8")
    assert re.search(r"if not args\.screenshots:\s+from \.ui import firstrun\s+firstrun\.maybe_open", app_src)
    from tthostkit.ui import firstrun
    monkeypatch.setenv("TTHOSTKIT_DEMO", "1")

    class S:
        def setup_done(self):
            return False

    class D:
        def accounts(self):
            return []
    assert firstrun.should_show(S(), D()) is False             # a demo run never opens it


def test_a_demo_screenshot_run_fills_the_live_viewer_and_never_dials_a_room(win, app, monkeypatch, tmp_path):
    from tthostkit import screens
    from tthostkit.ui import theme
    monkeypatch.setattr(screens, "DEMO", True)
    dialled = []
    win.engine.connect_live = lambda h: dialled.append(h)                    # what would dial; the run puts its own in place and takes both away
    nova = win.db.account(handle="nova.demo")["id"]
    win.db.update_account(nova, is_live=1, live_since=time.time() - 600)
    win.show()
    run = screens.ScreenshotRunner(app, win, tmp_path / "shots", 0)
    run._protect()
    try:
        assert win.engine.connect_live("nova.demo") is None and dialled == []    # for the run, nothing is dialled
        live_steps = [st for st in run.plan() if st.name in ("dark_live", "light_live")]
        assert [st.name for st in live_steps] == ["dark_live", "light_live"]
        win.go("live")
        page = win.page("live")
        page.select(nova, mode="watch")
        pump(app, live_steps[0].ready, 5.0)
        assert live_steps[0].ready()
        v = page.viewer
        assert v is not None and dialled == []                                   # the run's own stand-in took the call
        assert v.live_pill.text().endswith("LIVE") and "CONNECTING" not in v.live_pill.text()
        assert v.video.message == "" and not v.video.image.isNull()              # a picture, not "Connecting…" for ever
        said = v.chat.toPlainText()
        assert all(text in said for _h, _n, text in screens.DEMO_CHAT) and v.gifts.count() == len(screens.DEMO_GIFTS)
        assert all(h.endswith(".demo") for h, *_ in screens.DEMO_CHAT + screens.DEMO_GIFTS)
        assert v._demo_filled == theme.current().name
        v.chat.clear()
        assert live_steps[1].ready() and v.chat.toPlainText() == ""              # the same theme: not filled a second time
    finally:
        for undo in run._undo:
            undo()
        page = win.page("live")
        if page.pane is not None:
            page.pane.close_viewer()
        win.db.update_account(nova, is_live=0, live_since=None)
        win.hide()


def test_the_accounts_list_is_never_wider_than_its_panel_so_the_live_badge_is_whole(win, app):
    from tthostkit.ui.rows import AccountRow
    from tthostkit.ui.widgets import Pill
    nova = win.db.account(handle="nova.demo")["id"]
    win.db.update_account(nova, is_live=1, live_since=time.time() - 600)
    win.show()
    win.resize(1040, 680)
    win.go("accounts")
    page = win.page("accounts")
    page.refresh()
    pump(app)
    pump(app)
    try:
        card = page.list.parentWidget()
        while card is not None and card.minimumWidth() != page.LIST_MIN:
            card = card.parentWidget()
        panel = card.parentWidget()
        assert panel.minimumWidth() >= card.minimumWidth() == page.LIST_MIN      # the panel cannot be made narrower than its card
        split = panel.parentWidget()
        split.setSizes([1, split.width()])                                       # dragged as narrow as it goes
        pump(app)
        assert card.geometry().right() <= panel.width() and page.list.viewport().width() > 0
        seen = 0
        for i in range(page.list.count()):
            row = page.list.itemWidget(page.list.item(i))
            assert isinstance(row, AccountRow) and row.width() <= page.list.viewport().width()
            for pill in row.findChildren(Pill):
                if pill.text():
                    seen += 1
                    assert 0 <= pill.geometry().left() and pill.geometry().right() <= row.width()   # the whole badge is in the row
        assert seen >= 1
    finally:
        win.db.update_account(nova, is_live=0, live_since=None)
        page.refresh()
        win.resize(1300, 820)
        win.hide()
