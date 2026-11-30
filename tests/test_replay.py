"""Replay timeline: chat and gifts lined up with a recording."""
import time

from tiktokwatch import replay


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
    from tiktokwatch.db import Database
    from tiktokwatch.ui import people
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
                        "Supporter history", "Start watching this account"]
    by = {a.text(): a for a in m.actions()}
    by["View profile"].trigger()
    by["Supporter history"].trigger()
    by["Start watching this account"].trigger()
    assert ("browse", "new.demo") in calls and ("hist", "new.demo") in calls and "changed" in calls
    assert db.account(handle="new.demo") is not None
    assert "Already watched - open in Accounts" in texts(people.build_menu(win, None, {"handle": "watched.demo"}))
    nameless = people.build_menu(win, None, {"id": "123", "nickname": ""})
    assert [a.text() for a in nameless.actions() if a.isEnabled()] == []  # no username yet: nothing to open
    assert people.build_menu(win, None, None) is None
    assert people.profile_url("@a.b") == "https://www.tiktok.com/@a.b"
    # a table remembers who each row is about
    t = QTableWidget(1, 2)
    t.setItem(0, 0, people.tag(QTableWidgetItem("x"), {"handle": "row.demo", "nickname": "Row"}))
    assert t.item(0, 0).data(people.ROLE) == {"handle": "row.demo", "nickname": "Row", "id": ""}
