"""Replay timeline: chat and gifts lined up with a recording."""
import time

from tthostkit import replay


def u(i):
    return {"id": str(i), "handle": f"viewer{i}", "nickname": f"Viewer {i}"}


def events(t0):
    return [
        {"t": "connect", "ts": t0},
        {"t": "stats", "ts": t0 + 1, "viewers": 40},
        {"t": "comment", "ts": t0 + 5, "user": u(1), "text": "hello"},
        {"t": "gift", "ts": t0 + 20, "user": u(2), "gift": "Rose", "count": 5, "diamonds": 5},
        {"t": "stats", "ts": t0 + 30, "viewers": 90},
        {"t": "follow", "ts": t0 + 31, "user": u(3)},
        {"t": "guests", "ts": t0 + 40, "guests": [{"key": "user:9", "id": "9", "handle": "guest9", "nickname": "Guest"}]},
        {"t": "guests", "ts": t0 + 50, "guests": [{"key": "user:9", "id": "9", "handle": "guest9", "nickname": "Guest"}]},
        {"t": "gift", "ts": t0 + 60, "user": u(1), "gift": "Lion", "count": 1, "diamonds": 500},
        {"t": "comment", "ts": t0 + 61, "user": u(2), "text": "WOW lion"},
    ]


def test_timeline_order_positions_and_totals():
    t0 = 1_000_000.0
    items = replay.build_timeline(events(t0), t0)
    assert [i["kind"] for i in items] == ["comment", "gift", "follow", "guest", "gift", "comment"]
    assert [round(i["pos"]) for i in items] == [5, 20, 31, 40, 60, 61]  # the guest is listed once, not per update
    assert items[0]["viewers"] == 40 and items[2]["viewers"] == 90
    tot = replay.Totals(items)
    assert tot.at(0) == {"diamonds": 0, "comments": 0, "gifts": 0, "follows": 0, "viewers": 0}
    assert tot.at(30)["diamonds"] == 5 and tot.at(30)["comments"] == 1
    end = tot.at(9999)
    assert (end["diamonds"], end["comments"], end["gifts"], end["follows"]) == (505, 2, 2, 1)
    assert end["diamonds"] == sum(i["diamonds"] for i in items)


def test_index_filter_markers_and_lines():
    t0 = 2_000_000.0
    items = replay.build_timeline(events(t0), t0)
    assert replay.index_at(items, 4) == -1 and replay.index_at(items, 5) == 0 and replay.index_at(items, 45) == 3
    assert len(replay.filtered(items, {"gift"})) == 2
    assert [i["text"] for i in replay.filtered(items, search="lion")] == ["Lion ×1", "WOW lion"]
    assert len(replay.filtered(items, user_id="1")) == 2
    assert len(replay.filtered(items, search="@viewer2")) == 2
    m = replay.markers(items)
    assert [x["kind"] for x in m] == ["gift", "guest", "gift"] and round(m[1]["pos"]) == 40
    assert replay.line(items[0]) == "0:05  Viewer 1: hello"
    assert replay.line(items[4]) == "1:00  Viewer 1 sent Lion ×1 · 500 diamonds"
    assert replay.clock(3725) == "1:02:05"


def test_recordings_are_matched_by_name_and_time(tmp_path):
    start = time.mktime(time.strptime("2026-03-01_20-00-00", "%Y-%m-%d_%H-%M-%S"))
    folder = tmp_path / "demo.host"
    folder.mkdir()
    for name in ("demo.host_2026-03-01_20-00-30.mp4", "demo.host_2026-03-01_20-45-00.ts",
                 "demo.host_2026-03-01_20-45-00.mp4", "demo.host_2026-02-27_20-00-00.mp4", "notes.txt"):
        (folder / name).write_bytes(b"x")
    assert replay.recording_start(folder / "demo.host_2026-03-01_20-00-30.mp4") == start + 30
    assert replay.recording_start(folder / "notes.txt") is None
    parts = replay.find_recordings(folder, start, start + 3600)
    assert [p["path"].rsplit("_", 1)[1] for p in parts] == ["20-00-30.mp4", "20-45-00.mp4"]  # .ts twin and old file left out
    assert parts[0]["start"] == start + 30
    b = {"handle": "demo.host", "start": start, "end": start + 3600, "open": False, "recordings": []}
    other = {"handle": "demo.host", "start": start - 86400 * 2, "end": start - 86400 * 2 + 600, "open": False, "recordings": []}
    assert replay.broadcast_for_recording([other, b], folder / "demo.host_2026-03-01_20-45-00.mp4") is b
    assert replay.broadcast_for_recording([b], tmp_path / "someone" / "someone_2026-03-01_20-10-00.mp4") is None


def test_part_for_maps_broadcast_time_to_a_file():
    parts = [{"offset": 30, "duration": 600}, {"offset": 2700, "duration": 900}]
    assert replay.part_for(parts, 10) is None  # before the first recording began
    assert replay.part_for(parts, 90) == (0, 60)
    assert replay.part_for(parts, 1000) is None  # the gap between two recordings
    assert replay.part_for(parts, 2760) == (1, 60)


def test_person_menu_items(tmp_path):
    import types
    from PySide6.QtWidgets import QApplication, QTableWidget, QTableWidgetItem
    from tthostkit.db import Database
    from tthostkit.ui import people
    app = QApplication.instance() or QApplication([])  # noqa: F841
    db = Database(tmp_path / "t.sqlite3")
    db.add_account("watched.demo")
    calls = []
    win = types.SimpleNamespace(db=db, browse=lambda h, *a: calls.append(("browse", h)), toast=lambda *a, **k: None,
                                engine=types.SimpleNamespace(accounts_changed=types.SimpleNamespace(emit=lambda: calls.append("changed")),
                                                             check_now=lambda aid: calls.append(("check", aid))),
                                show_window=lambda: None, go=lambda k: None, page=lambda k: None)
    texts = lambda m: [a.text() for a in m.actions() if not a.isSeparator()]  # noqa: E731
    m = people.build_menu(win, None, {"handle": "@new.demo", "nickname": "New"}, history=lambda u: calls.append(("hist", u["handle"])))
    assert texts(m) == ["New  @new.demo", "View profile", "Open profile in web browser", "Copy @username",
                        "Supporter history", "Start watching this account", "Erase this person's data…"]
    by = {a.text(): a for a in m.actions()}
    by["View profile"].trigger()
    by["Supporter history"].trigger()
    by["Start watching this account"].trigger()
    assert ("browse", "new.demo") in calls and ("hist", "new.demo") in calls and "changed" in calls
    assert db.account(handle="new.demo") is not None
    assert "Already watched - open in Accounts" in texts(people.build_menu(win, None, {"handle": "watched.demo"}))
    nameless = people.build_menu(win, None, {"id": "123", "nickname": ""})
    assert [a.text() for a in nameless.actions() if a.isEnabled() and not a.isSeparator()] == ["Erase this person's data…"]  # no username yet: nothing to open, but their id is enough to erase them
    assert people.build_menu(win, None, None) is None
    assert people.profile_url("@a.b") == "https://www.tiktok.com/@a.b"
    # a table remembers who each row is about
    t = QTableWidget(1, 2)
    t.setItem(0, 0, people.tag(QTableWidgetItem("x"), {"handle": "row.demo", "nickname": "Row"}))
    assert t.item(0, 0).data(people.ROLE) == {"handle": "row.demo", "nickname": "Row", "id": ""}


def test_dive_menus(tmp_path):
    """The shared right-click menus offer the right ways in for an account, a past live and an event."""
    import types
    from PySide6.QtWidgets import QApplication
    from tthostkit.db import Database
    from tthostkit.ui import dive
    app = QApplication.instance() or QApplication([])  # noqa: F841
    db = Database(tmp_path / "d.sqlite3")
    aid = db.add_account("host.demo")
    db.update_account(aid, nickname="Host", is_live=1)
    calls = []
    eng = types.SimpleNamespace(recorders={}, dp=types.SimpleNamespace(recordings=tmp_path / "rec"),
                                check_now=lambda a: calls.append(("check", a)),
                                toggle_recording=lambda h: calls.append(("rec", h)),
                                accounts_changed=types.SimpleNamespace(emit=lambda: calls.append("changed")))
    win = types.SimpleNamespace(db=db, engine=eng, watch=lambda h: calls.append(("watch", h)),
                                browse=lambda h, *a: calls.append(("browse", h)), toast=lambda *a, **k: None,
                                reveal=lambda p: None, open_url=lambda u: calls.append(("url", u)),
                                open_path=lambda p: None, open_post=lambda r: None)
    names = lambda m: [a.text() for a in m.actions() if not a.isSeparator()]  # noqa: E731
    m = dive.account_build(win, None, db.account(aid))
    assert names(m)[:4] == ["Host (@host.demo)  · LIVE", "Watch live", "Record this live", "Past lives and replays"]
    by = {a.text(): a for a in m.actions()}
    by["Watch live"].trigger(); by["Record this live"].trigger(); by["Check now"].trigger(); by["Pause monitoring"].trigger()
    assert ("watch", "host.demo") in calls and ("rec", "host.demo") in calls and ("check", aid) in calls
    assert db.account(aid)["enabled"] == 0 and "changed" in calls
    db.update_account(aid, is_live=0)
    m2 = dive.account_build(win, None, db.account(aid))
    assert "Watch live" not in names(m2) and "Resume monitoring" in names(m2)
    b = {"account_id": aid, "key": f"{aid}:1", "start": 1_700_000_000.0, "end": 1_700_003_600.0, "open": False,
         "handle": "host.demo", "recordings": []}
    m3 = dive.broadcast_build(win, None, b)
    assert names(m3)[1:5] == ["Replay with chat and gifts", "Numbers and minute-by-minute", "Gifts and gifters",
                              "People: chatters, guests, followers"]
    assert not {a.text(): a for a in m3.actions()}["Show the recording in its folder"].isEnabled()
    ev = {"kind": "guest_join", "title": "@guest.demo joined", "body": "", "ts": 1.0, "account_id": aid, "handle": "host.demo",
          "url": "https://www.tiktok.com/@host.demo/live", "data": '{"handle": "guest.demo", "nickname": "Guest", "id": "9"}'}
    assert dive.event_person(ev) == {"handle": "guest.demo", "nickname": "Guest", "id": "9"}
    m4 = dive.event_build(win, None, ev)
    subs = [a.text() for a in m4.actions() if a.menu()]
    assert subs == ["The person: Guest", "The account: @host.demo"]
    assert dive.event_build(win, None, None) is None and dive.account_build(win, None, None) is None


def test_people_tables_show_100_then_more():
    """Long people lists show 100 rows and a 'Show more' button that adds the next 100."""
    from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget
    from tthostkit.ui import people
    from tthostkit.ui.pages.insights import PAGE, fill, make_table
    app = QApplication.instance() or QApplication([])  # noqa: F841
    host = QWidget()
    lay = QVBoxLayout(host)
    t = make_table(["Viewer", "Diamonds"])
    lay.addWidget(t)
    who = [{"handle": f"v{i}", "nickname": f"V {i}", "id": str(i)} for i in range(250)]
    fill(t, [[u["nickname"], i] for i, u in enumerate(who)], people=who)
    assert PAGE == 100 and t.rowCount() == 100
    b = t._more_btn
    assert not b.isHidden() and "150" in b.text() and lay.indexOf(b) == lay.indexOf(t) + 1
    b.click()
    assert t.rowCount() == 200 and "50" in b.text()
    assert t.item(199, 0).data(people.ROLE)["handle"] == "v199"  # later rows still know who they are
    b.click()
    assert t.rowCount() == 250 and b.isHidden()
    fill(t, [[u["nickname"], 1] for u in who[:30]], people=who[:30])  # a new, short list starts again
    assert t.rowCount() == 30 and b.isHidden()
    short = make_table(["Viewer", "Diamonds"])
    lay.addWidget(short)
    fill(short, [["a", 1]])
    assert getattr(short, "_more_btn", None) is None  # short lists get no button at all


def test_replay_list_stays_fast_with_a_huge_live():
    """A busy live has over 100,000 moments: finding the current line and moving it must not walk them all."""
    import time as _t
    from PySide6.QtWidgets import QApplication
    from tthostkit.ui.replay import ReplayModel
    app = QApplication.instance() or QApplication([])  # noqa: F841
    items = [{"pos": i * 0.05, "ts": 1_000_000 + i * 0.05, "kind": "comment", "text": "hi", "diamonds": 0, "viewers": 0,
              "user": {"id": str(i % 900), "handle": "v", "nickname": "V"}} for i in range(150_000)]
    m = ReplayModel()
    m.set_items(items)
    assert m.row_at(-1) == -1 and m.row_at(0) == 0 and m.row_at(items[-1]["pos"] + 5) == 149_999
    changed = []
    m.dataChanged.connect(lambda a, b: changed.append(b.row() - a.row()))
    t = _t.perf_counter()
    for k in range(2000):
        m.set_current(m.row_at(k * 3.7))
    assert _t.perf_counter() - t < 1.0            # 2,000 moves in well under a second
    assert max(changed) <= 800                    # a long jump repaints only the lines near the play head
