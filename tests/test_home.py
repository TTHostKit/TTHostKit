"""The home screen: what `tthostkit.home` says (plain data, no Qt) and how the Dashboard draws it - readable at
first paint, after the window was small, minimised or in the tray, and without rebuilding what has not changed."""
from __future__ import annotations

import json
import os
import sys
import time
import types

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

DAY = 86400.0
PEOPLE = [("9001", "ana.demo", "Ana"), ("9002", "bo.demo", "Bo K"), ("9003", "cy.demo", "Cyrus"), ("9004", "dee.demo", "Dee Dee")]


def user(i: int) -> dict:
    uid, handle, nick = PEOPLE[i]
    return {"id": uid, "handle": handle, "nickname": nick}


def add_live(db, dp, handle: str, days_ago: float, minutes: int, gifts: list[tuple[int, int]], viewers: int = 100,
             now: float | None = None) -> None:
    """One finished fictional live with a chat log: gifts is [(person index, diamonds)]."""
    now = now or time.time()
    acc = db.account(handle=handle)
    start = now - days_ago * DAY
    recs = [{"t": "connect", "ts": start, "room_id": "r", "title": "Demo live"},
            {"t": "stats", "ts": start + 30, "viewers": viewers, "likes": 10}]
    for n, (who, d) in enumerate(gifts):
        recs.append({"t": "gift", "user": user(who), "gift": "Rose", "count": 1, "diamonds": d, "ts": start + 60 + n})
    recs.append({"t": "comment", "user": user(0), "text": "hello", "ts": start + minutes * 60})
    folder = dp.chatlogs / handle
    folder.mkdir(parents=True, exist_ok=True)
    f = folder / (time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(start)) + ".jsonl")
    f.write_text("\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")
    sid = db.start_session(acc["id"], str(int(start)), "Demo live", str(f))
    db.update_session(sid, started_ts=start, ended_ts=start + minutes * 60, peak_viewers=viewers,
                      diamonds=sum(d for _w, d in gifts))


def add_recording(dp, handle: str, days_ago: float, minutes: int = 50, size: int = 4096, now: float | None = None):
    now = now or time.time()
    start = now - days_ago * DAY
    d = dp.recordings / handle
    d.mkdir(parents=True, exist_ok=True)
    f = d / (handle + "_" + time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(start)) + ".mp4")
    f.write_bytes(b"0" * size)
    os.utime(f, (start + minutes * 60, start + minutes * 60))
    return f


def make(tmp_path, seed: bool = True):
    from tthostkit.db import Database
    from tthostkit.settings import Settings
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "general.start_with_windows": False})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    if seed:
        now = time.time()
        for h, nick in (("nova.demo", "Nova Rivera"), ("kiran.demo", "Kiran Cooks"), ("trail.demo", "Pixel Trails")):
            aid = db.add_account(h)
            db.update_account(aid, nickname=nick, followers=1000)
            for k in range(6):
                db.add_history(aid, now - (6 - k) * DAY, 1000 + k * 10, 1, 1, 1)
        # nova: five lives, the newest far above the ones before; kiran: one live; trail: a live nobody gave in
        for days, d in ((12, 100), (10, 120), (8, 90), (5, 110)):
            add_live(db, dp, "nova.demo", days, 60, [(0, d // 2), (1, d // 2)], viewers=100, now=now)
        add_live(db, dp, "nova.demo", 1.0, 20, [(0, 600), (2, 300), (1, 100)], viewers=100, now=now)
        add_live(db, dp, "kiran.demo", 2.0, 30, [(3, 50)], viewers=40, now=now)
        add_live(db, dp, "trail.demo", 3.0, 30, [], viewers=20, now=now)
        add_recording(dp, "nova.demo", 1.0, now=now)
        add_recording(dp, "nova.demo", 0.01, minutes=10, now=now)
        add_recording(dp, "kiran.demo", 20.0, now=now)
        db.add_event("new_post", "Kiran Cooks (@kiran.demo) posted a new video", "A recipe #demo", db.account(handle="kiran.demo")["id"],
                     "kiran.demo", "", ts=now - 3 * DAY)
        db.add_event("live_end", "Nova Rivera (@nova.demo)'s live ended", "Lasted 0:20:00", db.account(handle="nova.demo")["id"],
                     "nova.demo", "", ts=now - 2 * DAY)
    return s, db, dp


@pytest.fixture
def no_helpers(monkeypatch):
    """As when the recording-status and thank-you parts of the app are not there."""
    monkeypatch.setitem(sys.modules, "tthostkit.recstatus", None)
    monkeypatch.setitem(sys.modules, "tthostkit.thanks", None)
    import tthostkit                     # once another test has imported them, the package itself hands them out too
    for name in ("recstatus", "thanks"):
        monkeypatch.delattr(tthostkit, name, raising=False)


def by_id(secs: list[dict]) -> dict:
    return {s["id"]: s for s in secs}


# -- the arrangement ----------------------------------------------------------------------------------
def test_layout_is_every_section_once_whatever_was_stored(tmp_path):
    from tthostkit import home
    _s, db, _dp = make(tmp_path, seed=False)
    assert home.layout(db) == {"order": home.IDS, "hidden": []}
    lay = home.set_layout(db, ["activity", "nonsense", "live", "activity"], ["disk", "nope"])
    assert lay["order"][:2] == ["activity", "live"] and sorted(lay["order"]) == sorted(home.IDS)
    assert lay["hidden"] == ["disk"]
    assert home.layout(db) == lay
    db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (home.LAYOUT_KEY, "{not json"))
    assert home.layout(db) == {"order": home.IDS, "hidden": []}
    home.set_layout(db, home.IDS[::-1], home.IDS)
    assert home.reset_layout(db) == {"order": home.IDS, "hidden": []} == home.layout(db)


def test_verdict_uses_the_middle_of_the_lives_before():
    from tthostkit import home
    before = [100, 120, 90, 110]
    assert home.verdict(1000, before) == {"verdict": "above", "usual": 105.0}
    assert home.verdict(40, before)["verdict"] == "below"
    assert home.verdict(120, before)["verdict"] == "usual"
    assert home.verdict(120, [100, 90]) == {"verdict": "not_enough", "usual": None}     # no guess from two lives
    assert home.verdict(None, before)["verdict"] == "unknown"
    assert home.verdict(5, [1] * 30 + [100] * 10)["usual"] == 100.0                      # only the ten before count


# -- the sections ---------------------------------------------------------------------------------------
def test_sections_say_what_is_there_and_are_plain_data(tmp_path, no_helpers):
    from tthostkit import home
    s, db, dp = make(tmp_path)
    ov = home.overview(db, dp, s, None)
    json.dumps(ov)                                   # nothing but dicts, lists, text and numbers
    secs = by_id(ov["sections"])
    assert [x["id"] for x in ov["sections"]] == [i for i in home.IDS if i in secs]   # the usual order
    assert "live" not in secs                        # nobody is live: the section has nothing to say
    assert home.sections(db, dp, s) and [x["id"] for x in home.sections(db, dp, s)] == list(secs)

    rec = secs["recorded"]
    assert [r["handle"] for r in rec["rows"]] == ["nova.demo", "nova.demo", "kiran.demo"]   # newest first
    assert rec["rows"][0]["length_text"] == "about 10m" and rec["rows"][0]["bytes"] == 4096
    assert rec["missed"] == [] and rec["tone"] == "normal"
    assert rec["summary"].startswith("2 recordings in the last 7 days")

    usual = {r["handle"]: r for r in secs["usual"]["rows"]}
    nova = {m["id"]: m for m in usual["nova.demo"]["measures"]}
    assert nova["diamonds"]["value"] == 1000 and nova["diamonds"]["verdict"] == "above" and nova["diamonds"]["usual"] == 105.0
    assert nova["peak_viewers"]["verdict"] == "usual"
    assert nova["length"]["verdict"] == "below"                       # 20 minutes against the usual hour
    assert usual["nova.demo"]["compared_with"] == 4 and usual["nova.demo"]["key"]
    assert {m["verdict"] for m in usual["kiran.demo"]["measures"]} == {"not_enough"}   # one live: no usual yet

    week = secs["week"]
    assert [r["handle"] for r in week["rows"]] == ["nova.demo", "kiran.demo"]   # trail.demo had no gifts: not shown
    assert week["diamonds"] == 1160 and week["rows"][0]["diamonds"] == 1000 + 110
    assert week["rows"][0]["take_home_text"] == "" and week["take_home_text"] == ""

    th = secs["thanks"]
    first = th["lives"][0]
    assert first["handle"] == "nova.demo" and [p["nickname"] for p in first["people"]] == ["Ana", "Cyrus", "Bo K"]
    assert [p["returning"] for p in first["people"]] == [True, False, True]     # Ana and Bo gave before, Cyrus is new
    assert "Ana (@ana.demo): 600 diamonds" in th["text"] and "tthostkit" not in th["text"].lower()

    assert secs["disk"]["rows"][0]["free"] > 0 and secs["disk"]["rows"][0]["label"] == "Data folder"
    assert secs["trend"]["points"] and secs["trend"]["change"] == 50 and len(secs["trend"]["accounts"]) == 3
    assert [r["kind"] for r in secs["activity"]["rows"]] == ["live_end", "new_post"]

    tiles = {t["id"]: t for t in ov["tiles"]}
    assert list(tiles) == ["live", "recorded", "posts", "attention"]            # no "accounts watched"
    assert tiles["live"]["value"] == 0 and tiles["recorded"]["value"] == 2
    assert tiles["recorded"]["note"] in ("", "1 today", "2 today")              # "today" depends on the hour the test runs
    assert tiles["attention"]["value"] == "All good" and ov["attention"] == []   # said, not a 0 beside "all good"


def test_hidden_sections_are_left_out_and_the_order_is_the_users(tmp_path, no_helpers):
    from tthostkit import home
    s, db, dp = make(tmp_path)
    home.set_layout(db, ["activity", "disk", "usual"], ["week", "thanks"])
    ids = [x["id"] for x in home.sections(db, dp, s)]
    assert ids[:3] == ["activity", "disk", "usual"] and "week" not in ids and "thanks" not in ids
    home.reset_layout(db)
    assert "week" in [x["id"] for x in home.sections(db, dp, s)]


def test_take_home_uses_the_accounts_own_settings(tmp_path, no_helpers):
    from tthostkit import home
    s, db, dp = make(tmp_path)
    a = db.account(handle="nova.demo")
    db.update_account(a["id"], overrides=json.dumps({"money.take_home": True, "money.platform_pct": 50, "money.agency_pct": 20,
                                                     "insights.diamond_value": 0.01, "insights.currency": "£"}))
    week = by_id(home.sections(db, dp, s))["week"]
    nova = week["rows"][0]
    assert nova["value_text"] == "£11.10" and nova["take_home_text"] == "£4.44"     # 1,110 diamonds, half, then four fifths
    assert week["take_home_text"] == ""            # not every account has take-home on: no total that would be half the story


def test_live_now_and_a_failing_account(tmp_path, no_helpers):
    from tthostkit import home
    s, db, dp = make(tmp_path)
    a = db.account(handle="trail.demo")
    db.update_account(a["id"], is_live=1, live_since=time.time() - 600, live_title="Q and A")
    db.update_account(db.account(handle="kiran.demo")["id"], last_error="timed out")
    ov = home.overview(db, dp, s, None)
    live = by_id(ov["sections"])["live"]
    assert live["rows"][0]["handle"] == "trail.demo" and live["rows"][0]["minutes"] == 10 and live["rows"][0]["viewers"] is None
    assert ov["sections"][0]["id"] == "live"
    assert len(ov["attention"]) == 1 and "kiran.demo" in ov["attention"][0]
    assert {t["id"]: t["value"] for t in ov["tiles"]}["attention"] == 1


def test_low_disk_is_a_warning(tmp_path, no_helpers, monkeypatch):
    from tthostkit import home
    s, db, dp = make(tmp_path)
    usage = types.SimpleNamespace(total=500 * 1024 ** 3, used=0, free=7 * 1024 ** 3)
    monkeypatch.setattr(home.shutil, "disk_usage", lambda _p: usage)
    ov = home.overview(db, dp, s, None)
    disk = by_id(ov["sections"])["disk"]
    assert disk["low"] and disk["tone"] == "warning" and not disk["rows"][0]["stops"] and disk["note"]
    assert any("7.0 GB" in x for x in ov["attention"])
    usage.free = 2 * 1024 ** 3
    assert by_id(home.sections(db, dp, s))["disk"]["rows"][0]["stops"]            # below the point where recording stops
    usage.free = 200 * 1024 ** 3
    disk = by_id(home.sections(db, dp, s))["disk"]
    assert not disk["low"] and disk["note"] == "" and disk["rows"][0]["text"] == "200.0 GB free of 500.0 GB"


def test_recording_status_is_used_when_it_is_there(tmp_path, monkeypatch):
    from tthostkit import home
    s, db, dp = make(tmp_path)
    now = time.time()
    fake = types.ModuleType("tthostkit.recstatus")
    fake.health = lambda engine, settings, dp: {"armed": True, "disk_free": 10, "disk_low": True, "limited_until": 0.0,
                                                "problems": ["ffmpeg was not found: recording cannot start."]}
    fake.missed = lambda db, limit=50: [{"account_id": 1, "handle": "nova.demo", "ts": now - 3600, "reason": "The PC was asleep."},
                                        {"account_id": 1, "handle": "nova.demo", "ts": now - 30 * DAY, "reason": "Too old to show."}]
    import tthostkit
    monkeypatch.setitem(sys.modules, "tthostkit.recstatus", fake)
    monkeypatch.setattr(tthostkit, "recstatus", fake, raising=False)     # (when another test has loaded the real one already)
    monkeypatch.setitem(sys.modules, "tthostkit.thanks", None)
    monkeypatch.delattr(tthostkit, "thanks", raising=False)
    ov = home.overview(db, dp, s, object())
    json.dumps(ov)
    rec = by_id(ov["sections"])["recorded"]
    assert [m["reason"] for m in rec["missed"]] == ["The PC was asleep."] and rec["missed"][0]["what"] == "not recorded"
    assert rec["problems"] == ["ffmpeg was not found: recording cannot start."] and rec["tone"] == "warning"
    assert by_id(ov["sections"])["disk"]["low"]
    assert ov["attention"] == ["ffmpeg was not found: recording cannot start.", "1 live was missed or not fully recorded in the last 24 hours."]


def test_a_helper_that_fails_does_not_take_the_screen_with_it(tmp_path, monkeypatch):
    from tthostkit import home
    s, db, dp = make(tmp_path)
    fake = types.ModuleType("tthostkit.recstatus")

    def boom(*_a, **_k):
        raise RuntimeError("no")
    fake.health = fake.missed = boom
    bad = types.ModuleType("tthostkit.thanks")
    bad.thank_you = boom
    monkeypatch.setitem(sys.modules, "tthostkit.recstatus", fake)
    monkeypatch.setitem(sys.modules, "tthostkit.thanks", bad)
    secs = by_id(home.sections(db, dp, s, object()))
    assert secs["recorded"]["rows"] and secs["thanks"]["lives"][0]["people"]     # the simple list stands in


def test_the_real_thank_you_list_is_used_when_it_is_there(tmp_path, monkeypatch):
    thanks = pytest.importorskip("tthostkit.thanks")
    from tthostkit import home
    monkeypatch.setitem(sys.modules, "tthostkit.recstatus", None)
    s, db, dp = make(tmp_path)
    th = by_id(home.sections(db, dp, s))["thanks"]
    assert hasattr(thanks, "thank_you")
    first = th["lives"][0]
    assert [p["diamonds"] for p in first["people"]] == [600, 300, 100] and first["people"][0]["name"] == "Ana (@ana.demo)"
    assert "Ana (@ana.demo)" in th["text"]
    json.dumps(th)


def test_nothing_to_say_with_no_accounts(tmp_path, no_helpers):
    from tthostkit import home
    s, db, dp = make(tmp_path, seed=False)
    ov = home.overview(db, dp, s, None)
    assert ov["accounts"] == 0 and [x["id"] for x in ov["sections"]] == ["disk"]


def test_trend_alone(tmp_path):
    from tthostkit import home
    _s, db, _dp = make(tmp_path)
    aid = db.account(handle="nova.demo")["id"]
    t = home.trend(db, aid, 3, now=time.time() + 1)   # a second on: the reading made exactly three days ago is out, whatever the clock's step
    assert len(t["points"]) == 2 and t["change"] == 10 and t["text"].endswith("followers · +10 in this range")
    assert home.trend(db, None, 7)["points"] == [] and home.trend(db, 999, 7)["text"] == ""


# -- the page ---------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture(scope="module")
def win(app, tmp_path_factory):
    tmp_path = tmp_path_factory.mktemp("home")
    mp = pytest.MonkeyPatch()
    mp.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp_path / "settings"))
    mp.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp_path / "settings"))
    from tthostkit.engine import Engine
    from tthostkit.ui import theme, widgets
    from tthostkit.ui.main_window import MainWindow
    mp.setattr(widgets, "_UI_STATE", {})
    mp.setattr(widgets, "save_ui_state", lambda: None)
    s, db, dp = make(tmp_path)
    db.update_account(db.account(handle="trail.demo")["id"], is_live=1, live_since=time.time() - 600, live_title="Q and A")
    theme.apply(app, "dark")
    # The home screen's facts are read on a helper thread. They are held back until a test has looked at the page
    # as it is before they arrive; on a slow machine (the Mac build) they were sometimes back before the look.
    import threading
    from tthostkit.ui.pages import dashboard as dash
    gate, read = threading.Event(), dash.home.overview

    def held(*a, **k):
        gate.wait(30)
        return read(*a, **k)

    mp.setattr(dash.home, "overview", held)
    w = MainWindow(app, s, db, Engine(s, db, dp))
    w.facts_may_come = gate
    yield w
    gate.set()
    for p in list(w.pages.values()):
        if hasattr(p, "shutdown"):
            p.shutdown()
    w.hide()   # (not deleted: taking the main window apart before the interpreter ends crashed the run on exit, after every test had passed)
    mp.undo()


def wait(app, cond, seconds: float = 20.0) -> None:
    end = time.time() + seconds
    while not cond() and time.time() < end:
        app.processEvents()
        time.sleep(0.01)
    for _ in range(4):
        app.processEvents()
    assert cond()


def loaded(win, app):
    win.facts_may_come.set()
    win.go("dashboard")
    page = win.page("dashboard")
    wait(app, lambda: page.data is not None and not page._busy)
    return page


def reload(page, app) -> None:
    gen = page._gen
    page.reload()
    wait(app, lambda: page._gen > gen and not page._busy)


def readable(page, app, settle: bool = True) -> list:
    """Every section on show is at least as wide as a section may be, as tall as what is in it needs, inside the
    page, and on top of no other section. Returns the sections."""
    from tthostkit.ui.pages import dashboard as dash
    from tthostkit.ui.rows import EventRow
    for _ in range(4 if settle else 0):
        app.processEvents()
    cards = [c for c in page.cards.values() if not c.isHidden()]
    assert cards
    host = cards[0].parentWidget()
    for c in cards:
        g = c.geometry()
        assert g.width() >= dash.CARD_MIN, (c.sid, g)
        assert g.height() >= max(c.heightForWidth(g.width()), c.minimumSizeHint().height()), (c.sid, g)
        assert g.left() >= 0 and g.right() <= host.width(), (c.sid, g, host.width())
        for other in cards:
            assert other is c or not g.intersects(other.geometry()), (c.sid, other.sid)
    act = page.cards["activity"]
    rows = act.findChildren(EventRow)
    assert rows
    for r in rows:
        assert r.height() in (EventRow.HEIGHT, EventRow.HEIGHT_ONE) and r.width() >= dash.CARD_MIN - 80, (r.width(), r.height())
    assert page.cards["trend"].chart.height() == dash.TrendCard.CHART_H
    return cards


def test_the_page_is_there_at_once_and_fills_in(win, app):
    from tthostkit.ui.pages import dashboard as dash
    from PySide6.QtCore import QEvent, QObject
    from PySide6.QtWidgets import QDialog, QMainWindow, QMenu, QWidget

    class Spy(QObject):   # nothing may show itself as a window of its own while the sections are made (it flashes on Windows)
        stray: list = []

        def eventFilter(self, o, e):
            if (e.type() == QEvent.Show and isinstance(o, QWidget) and o.isWindow() and not isinstance(o, (QMainWindow, QDialog, QMenu))
                    and o.windowType().name not in ("ToolTip", "Popup")):
                self.stray.append(type(o).__name__)
            return False

    win.resize(1000, 650)
    win.show()
    app.processEvents()
    spy = Spy()
    app.installEventFilter(spy)
    try:
        win.go("dashboard")
        page = win.page("dashboard")
        assert page.data is None and page.skeletons and all(isinstance(s, dash.SkeletonCard) for s in page.skeletons)
        win.facts_may_come.set()
        wait(app, lambda: page.data is not None)
        reload(page, app)
    finally:
        win.facts_may_come.set()
        app.removeEventFilter(spy)
    assert spy.stray == []
    assert not page.skeletons
    assert set(page.cards) == set(dash.CARDS)                     # every section has something to say in this data
    assert "users" not in page.tiles and list(page.tiles) == ["live", "recorded", "posts", "attention"]
    assert page.tiles["live"].value.text() == "1"
    assert page.header.subtitle.text().startswith("Watching 3 accounts")


@pytest.mark.parametrize("size", [(1000, 650), (1320, 860), (1700, 1000)])
def test_readable_at_first_paint_and_after_coming_back(win, app, size):
    page = loaded(win, app)
    win.show()
    app.processEvents()   # (showing may fit the window to a small screen: size it after)
    win.resize(*size)
    cards = readable(page, app)
    cols = len({c.geometry().x() for c in cards})
    assert cols == page.grid.columns(page.grid.geometry().width()) and 1 <= cols <= 3
    win.showMinimized()                 # minimise and restore
    app.processEvents()
    win.show_window()
    readable(page, app)
    win.hide()                          # to the tray and back
    app.processEvents()
    win.toggle_visible()
    readable(page, app)
    win.resize(*size)                   # (coming back may have fitted the window to a small screen)
    readable(page, app)
    before = [(c.sid, c.geometry()) for c in cards]
    win.resize(win.minimumWidth(), win.minimumHeight())    # as small as the window goes, then back
    readable(page, app)
    win.resize(*size)
    readable(page, app)
    assert [(c.sid, c.geometry()) for c in cards] == before           # exactly where it was: nothing remembered the small size
    win.hide()


def test_columns_go_from_three_to_one(win, app):
    page = loaded(win, app)
    g = page.grid
    assert [g.columns(w) for w in (330, 660, 990, 1500, 4000)] == [1, 2, 3, 3, 3]
    win.show()
    app.processEvents()   # (showing may fit the window to a small screen: size it after)
    win.resize(1700, 1000)
    readable(page, app)
    assert len({c.geometry().x() for c in page.cards.values()}) == 3
    from PySide6.QtCore import QRect
    whole = g.geometry()
    g.setGeometry(QRect(whole.x(), whole.y(), 340, g.heightForWidth(340)))   # a page this narrow: one column
    cards = readable(page, app, settle=False)                                # each card still whole, the page taller
    assert len({c.geometry().x() for c in cards}) == 1
    assert g.heightForWidth(340) > g.heightForWidth(whole.width())
    g.setGeometry(whole)
    readable(page, app)
    assert len({c.geometry().x() for c in page.cards.values()}) == 3
    win.hide()


def test_a_refresh_leaves_what_has_not_changed_alone(win, app):
    from PySide6.QtWidgets import QWidget
    page = loaded(win, app)
    win.show()
    app.processEvents()   # (showing may fit the window to a small screen: size it after)
    win.resize(1320, 860)
    readable(page, app)

    def rows() -> dict:
        return {sid: [w for w in c.findChildren(QWidget) if hasattr(w, "set_row") or type(w).__name__ == "EventRow"]
                for sid, c in page.cards.items()}
    cards, before = dict(page.cards), rows()
    places = {sid: c.geometry() for sid, c in cards.items()}
    assert all(before[sid] for sid in ("live", "recorded", "usual", "week", "thanks", "disk", "activity"))
    fills = []
    for c in cards.values():
        c.fill = (lambda s, c=c, f=type(c).fill: (fills.append(c.sid), f(c, s))[1])
    reload(page, app)
    assert page.cards == cards and rows() == before          # the very same widgets
    assert {sid: c.geometry() for sid, c in cards.items()} == places
    assert set(fills) <= {"live", "disk"}                    # at most the minutes of the live or the free space moved on
    # something new happens: only the section it belongs to is touched, and its other rows stay
    page.db.add_event("new_post", "Nova Rivera (@nova.demo) posted a new video", "Morning #demo", 1, "nova.demo", "",
                      ts=time.time() - 5 * DAY)
    fills.clear()
    reload(page, app)
    assert [f for f in fills if f not in ("live", "disk")] == ["activity"]
    after = rows()
    assert len(after["activity"]) == len(before["activity"]) + 1 and all(w in after["activity"] for w in before["activity"])
    assert after["usual"] == before["usual"]
    readable(page, app)
    for c in cards.values():
        del c.fill
    win.hide()


def test_customise_hides_reorders_and_resets(win, app):
    from PySide6.QtCore import Qt
    from tthostkit import home
    from tthostkit.ui.pages import dashboard as dash
    page = loaded(win, app)
    win.show()
    app.processEvents()   # (showing may fit the window to a small screen: size it after)
    win.resize(1320, 860)
    d = dash.CustomiseDialog(page)
    assert [d.list.item(i).text() for i in range(d.list.count())] == [home.TITLES[i] for i in home.IDS]
    d.list.setCurrentRow(home.IDS.index("activity"))
    for _ in range(home.IDS.index("activity")):
        d.up.click()
    d.list.item(home.IDS.index("week") + 1).setCheckState(Qt.Unchecked)      # "This week", one lower now
    order, hidden = d.chosen()
    assert order[0] == "activity" and hidden == ["week"]
    home.set_layout(page.db, order, hidden)
    page._layout_ver += 1
    win._refresh_current()
    wait(app, lambda: not page._busy and page.data["layout"]["hidden"] == ["week"])
    cards = readable(page, app)
    assert page.cards["week"].isHidden() and page.cards["week"] not in cards
    top_left = min(cards, key=lambda c: (c.geometry().y(), c.geometry().x()))
    assert top_left.sid == "activity"
    d2 = dash.CustomiseDialog(page)                       # it opens on what was chosen, and Reset puts all of it back
    assert d2.chosen() == (order, hidden)
    d2._fill(home.clean_layout(None, None))
    assert d2.chosen() == (home.IDS, [])
    home.set_layout(page.db, home.IDS, home.IDS)          # everything hidden: the page says so and offers the way back
    page._layout_ver += 1
    reload(page, app)
    assert page._empty_kind == "hidden" and all(c.isHidden() for c in page.cards.values())
    home.reset_layout(page.db)
    page._layout_ver += 1
    reload(page, app)
    assert page._empty_kind == "" and not page.cards["week"].isHidden()
    readable(page, app)
    for dlg in (d, d2):
        dlg.deleteLater()
    win.hide()


def test_the_buttons_do_what_they_say(win, app, monkeypatch):
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtWidgets import QPushButton
    from tthostkit.ui.pages import dashboard as dash
    page = loaded(win, app)
    page.cards["thanks"].copy.click()
    assert "Ana" in QGuiApplication.clipboard().text()
    went = []
    monkeypatch.setattr(dash, "goto_live", lambda w, aid, key, tab: went.append((aid, key, tab)))
    row = page.cards["usual"].rows.widgets()[0]
    row.findChild(QPushButton).click()
    assert went == [(row.r["account_id"], row.r["key"], "replay")]
    played = []
    monkeypatch.setattr(page, "play_recording", lambda p: played.append(p))
    rec = page.cards["recorded"].rows.widgets()[0]
    rec.findChild(QPushButton).click()
    assert played == [rec.path] and os.path.exists(rec.path)
    for b in page.findChildren(QPushButton):               # every button can be found by a screen reader and says what it does
        if not b.isHidden() and not b.text():
            assert b.accessibleName() and b.toolTip(), b
