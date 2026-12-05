"""Comments and shares per post, colour for a status, Back and Forward, and the sidebar on either side."""
from __future__ import annotations

import os
import sqlite3
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tthostkit import cells, db as dbm, postintel  # noqa: E402
from tthostkit.db import Database  # noqa: E402
from tthostkit.navhistory import NavHistory  # noqa: E402

HOUR, DAY = 3600.0, 86400.0


# -- comments and shares: from the listing, into the database ------------------------------------------
def test_the_listing_brings_comments_and_shares():
    from tthostkit.tiktok import normalize_entry, parse_stories
    p = normalize_entry({"id": "7400000000000000001", "view_count": 900, "like_count": 80, "comment_count": 12,
                         "repost_count": 5}, "nova.demo")
    assert (p["views"], p["likes"], p["comments"], p["shares"]) == (900, 80, 12, 5)
    q = normalize_entry({"id": "7400000000000000002"}, "nova.demo")      # an older listing without them: unknown, not 0
    assert q["comments"] is None and q["shares"] is None
    s = parse_stories([[2, {"id": "7400000000000000003", "stats": {"playCount": 40, "commentCount": 3, "shareCount": 1}}]], "nova.demo")
    assert (s[0]["comments"], s[0]["shares"]) == (3, 1)


def test_a_new_database_and_an_upgraded_one_both_keep_comments_and_shares(tmp_path):
    new = Database(tmp_path / "new.sqlite3")
    assert new.schema_version() == dbm.SCHEMA_VERSION == 4
    aid = new.add_account("nova.demo")
    new.add_post(aid, {"id": "p1", "created_ts": 1.0, "views": 10, "likes": 2, "comments": 3, "shares": 4}, baseline=False)
    new.add_post_sample(aid, "p1", 5.0, 10, 2, 3, 4)
    new.add_post_sample(aid, "p1", 6.0, 11, 2)                          # a caller that does not know them yet
    assert [(r["comments"], r["shares"]) for r in new.post_samples(aid)] == [(3, 4), (None, None)]
    row = new.one("SELECT comments, shares FROM posts WHERE id='p1'")
    assert (row["comments"], row["shares"]) == (3, 4)

    # a version-3 file: the same tables without the four columns, and a reading already in it
    p = tmp_path / "v3.sqlite3"
    c = sqlite3.connect(p)
    c.executescript(dbm.DDL)
    for t, col in (("posts", "comments"), ("posts", "shares"), ("post_samples", "comments"), ("post_samples", "shares")):
        c.execute(f"ALTER TABLE {t} DROP COLUMN {col}")
    c.execute("INSERT INTO meta VALUES('schema_version', '3')")
    c.execute("INSERT INTO accounts(handle) VALUES('nova.demo')")
    c.execute("INSERT INTO post_samples(account_id, post_id, ts, views, likes) VALUES(1, 'old', 1, 50, 5)")
    c.commit()
    c.close()
    up = Database(p)
    assert up.schema_version() == 4
    assert [(r["views"], r["comments"], r["shares"]) for r in up.post_samples(1)] == [(50, None, None)]
    up.add_post_sample(1, "old", 2, 60, 6, 7, 8)
    assert up.post_samples(1)[-1]["shares"] == 8
    assert (tmp_path / "v3.before-v4.sqlite3").exists()                 # the copy taken before the upgrade


def test_an_upgrade_that_finds_a_column_already_there_carries_on(tmp_path):
    p = tmp_path / "half.sqlite3"
    c = sqlite3.connect(p)
    c.executescript(dbm.DDL)                                            # the columns are there already
    c.execute("INSERT INTO meta VALUES('schema_version', '3')")
    c.commit()
    c.close()
    assert Database(p).schema_version() == 4


# -- comments and shares: in the post analytics -------------------------------------------------------------
def _posts_and_samples(now: float, with_talk: bool = True):
    posts, samples = [], []
    for j in range(8):
        created = now - (j + 1) * 3 * DAY
        pid = f"p{j}"
        posts.append({"id": pid, "created_ts": created, "title": f"Post {j}", "kind": "video", "views": None, "likes": None})
        for h in range(0, 8 * 24, 2):
            v = int(1000 * (1 + j % 3) * min(1.0, (h + 1) / 30))
            samples.append({"post_id": pid, "ts": created + h * HOUR + 60, "views": v, "likes": v // 10,
                            "comments": (v // 50) if with_talk else None, "shares": (v // 100) if with_talk else None})
    return posts, samples


def test_the_scoreboard_shows_comments_shares_and_engagement():
    now = time.time()
    posts, samples = _posts_and_samples(now)
    v = postintel.scoreboard(posts, samples, now)
    every = next(t for t in v.tables if t.headers and "Comments" in t.headers)
    h = every.headers
    first = every.rows[0]                                               # newest post: views 1000 at the end
    assert first[h.index("Comments")] == "20" and first[h.index("Shares")] == "10"
    assert first[h.index("Engagement")] == "13.0%"                      # (100 likes + 20 + 10) / 1000
    tiles = {t.label: t for t in v.tiles}
    assert tiles["Comments"].value != "–" and tiles["Shares"].value != "–" and tiles["Engagement"].value.endswith("%")


def test_posts_read_before_comments_were_noted_show_a_dash_not_zero():
    now = time.time()
    posts, samples = _posts_and_samples(now, with_talk=False)
    v = postintel.scoreboard(posts, samples, now)
    every = next(t for t in v.tables if t.headers and "Comments" in t.headers)
    h = every.headers
    assert {r[h.index("Comments")] for r in every.rows} == {"–"} and {r[h.index("Engagement")] for r in every.rows} == {"–"}
    tiles = {t.label: t for t in v.tiles}
    assert tiles["Comments"].value == "–" and tiles["Comments"].note == "not noted yet"


# -- colour for a status --------------------------------------------------------------------------------------
@pytest.mark.parametrize("cell, tone", [
    ("1,234 (above)", "success"), ("870 (below)", "danger"), ("2,100 (usual)", "neutral"),
    ("3.2 times, taking off", "success"), ("+12%", "success"), ("−8%", "danger"), ("-8%", "danger"),
    ("+12% on the period before", "success"),
    ("1,234", None), ("–", None), ("", None), (None, None), ("above", None),   # a category alone is a chip, not this
    ("Morning routine (behind the scenes)", None), ("3.2 times", None),
    ("Studio tour (new)", None), ("Fight night (lost)", None),        # words with a bracket: no verdict, no colour
])
def test_status_tone_reads_the_status_beside_a_figure(cell, tone):
    assert cells.status_tone(cell) == tone


def test_dashboard_counters_say_how_they_stand():
    from tthostkit import home

    class F:
        enabled = [{"id": 1, "is_live": True, "last_error": None}]
        db = None
        engine = None
        now = time.time()

        def recordings(self):
            return [{"ts": self.now - 60}]

        def missed(self):
            return []

    class DB:
        def one(self, *_a):
            return {"n": 0}

    f = F()
    f.db = DB()
    tiles = {t["id"]: t for t in home._tiles(f, [])}
    assert tiles["live"]["status"] == "live" and tiles["recorded"]["status"] == "success"
    assert tiles["posts"]["status"] == "" and tiles["attention"]["status"] == "success"
    assert {t["id"]: t for t in home._tiles(f, ["low disk"])}["attention"]["status"] == "warning"
    f.enabled = [{"id": 1, "is_live": False, "last_error": "blocked"}]
    tiles = {t["id"]: t for t in home._tiles(f, ["@x could not be checked"])}
    assert tiles["attention"]["status"] == "danger" and tiles["live"]["status"] == ""


# -- Back and Forward: the history -------------------------------------------------------------------------------
def E(page, state=None):
    return NavHistory.entry(page, state)


def test_history_goes_back_and_forward_like_a_browser():
    h = NavHistory()
    assert not h.can_back() and not h.can_forward() and h.back(E("dashboard")) is None
    h.leave(E("dashboard"))                       # dashboard -> accounts
    h.leave(E("accounts", {"account": 2}))        # accounts -> insights
    assert [e["page"] for e in h.trail()] == ["dashboard", "accounts"]
    got = h.back(E("insights", {"tab": "postscore"}))
    assert got == E("accounts", {"account": 2}) and h.can_forward()
    assert h.forward(got) == E("insights", {"tab": "postscore"})
    h.back(E("insights"))
    h.leave(E("accounts"))                        # a new move after going back: nothing is ahead any more
    assert not h.can_forward()


def test_history_keeps_a_screen_once_and_only_the_newest_steps():
    h = NavHistory(limit=3)
    for p in ("a", "a", "b", "c", "d", "e"):
        h.leave(E(p))
    assert [e["page"] for e in h.trail(10)] == ["c", "d", "e"]
    assert h.trail(0) == [] and h.peek_back() == E("e")


def test_a_click_on_the_trail_goes_back_several_screens_and_forward_returns():
    h = NavHistory()
    for p in ("dashboard", "accounts", "insights"):
        h.leave(E(p))
    assert h.jump(3, E("search")) == E("dashboard")
    assert not h.can_back()
    assert [h.forward(None)["page"] for _ in range(3)] == ["accounts", "insights", "search"]


def test_a_hidden_page_leaves_the_history():
    h = NavHistory()
    for p in ("dashboard", "browse", "accounts"):
        h.leave(E(p))
    h.drop_page("browse")
    assert [e["page"] for e in h.trail()] == ["dashboard", "accounts"]


# -- Back and Forward, and the sidebar side, in the window ------------------------------------------------------------
@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture(scope="module")
def win(app, tmp_path_factory):
    tmp = tmp_path_factory.mktemp("navwin")
    mp = pytest.MonkeyPatch()
    mp.setenv("TIKTOKWATCH_SETTINGS_DIR", str(tmp / "settings"))
    mp.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp / "settings"))
    from tthostkit.engine import Engine
    from tthostkit.settings import Settings
    from tthostkit.ui import theme, widgets
    from tthostkit.ui.main_window import MainWindow
    mp.setattr(widgets, "_UI_STATE", {})
    mp.setattr(widgets, "save_ui_state", lambda: None)
    s = Settings(tmp / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp / "data"), "general.start_with_windows": False, "general.sidebar": "pinned"})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    for h in ("nova.demo", "kiran.demo"):
        db.add_account(h)
    theme.apply(app, "dark")
    w = MainWindow(app, s, db, Engine(s, db, dp))
    w.resize(1300, 820)
    w.show()
    app.processEvents()
    yield w
    for p in list(w.pages.values()):
        if hasattr(p, "shutdown"):
            p.shutdown()
    w.hide()
    mp.undo()


def test_back_and_forward_return_to_the_pages_in_order(win, app):
    win.go("dashboard")
    win.history = NavHistory()
    win.navbar.update_state()
    assert not win.navbar.back_btn.isEnabled() and not win.navbar.fwd_btn.isEnabled()
    win.go("accounts")
    win.go("activity")
    assert win.navbar.back_btn.isEnabled() and "Accounts" in win.navbar.back_btn.toolTip()
    win.nav_back()
    assert win.current_key == "accounts" and win.navbar.fwd_btn.isEnabled()
    win.nav_back()
    assert win.current_key == "dashboard" and not win.navbar.back_btn.isEnabled()
    win.nav_forward()
    win.nav_forward()
    assert win.current_key == "activity" and not win.navbar.fwd_btn.isEnabled()
    win.nav_jump(2)                                   # the trail: Dashboard, two screens back
    assert win.current_key == "dashboard"


def test_back_brings_the_analytics_view_back_as_it_was(win, app):
    win.go("insights")
    page = win.page("insights")
    page.tab.go("postscore")
    app.processEvents()
    win.go("dashboard")
    page.tab.go("broadcasts")                          # the page changes while it is not on show
    win.nav_back()
    assert win.current_key == "insights" and page.tab.value() == "postscore"


def test_the_mouse_side_buttons_go_back_and_forward(win, app):
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    win.go("dashboard")
    win.go("accounts")
    from tthostkit.ui.main_window import side_buttons
    target = win.page("accounts")
    ev = QMouseEvent(QEvent.MouseButtonPress, QPointF(5, 5), QPointF(5, 5), Qt.BackButton, Qt.BackButton, Qt.NoModifier)
    assert side_buttons().eventFilter(target, ev) is True and win.current_key == "dashboard"
    ev = QMouseEvent(QEvent.MouseButtonPress, QPointF(5, 5), QPointF(5, 5), Qt.ForwardButton, Qt.ForwardButton, Qt.NoModifier)
    assert side_buttons().eventFilter(win.page("dashboard"), ev) is True and win.current_key == "accounts"
    left = QMouseEvent(QEvent.MouseButtonPress, QPointF(5, 5), QPointF(5, 5), Qt.LeftButton, Qt.LeftButton, Qt.NoModifier)
    assert side_buttons().eventFilter(target, left) is False                     # any other click passes straight on
    assert side_buttons() is side_buttons()                                       # one filter, however many windows


def test_the_sidebar_goes_to_the_side_the_setting_asks_for(win, app):
    from tthostkit.ui.main_window import SIDE_OPEN
    win.settings.set("general.sidebar_side", "right")
    app.processEvents()
    win._settings_changed({"general.sidebar_side"})
    app.processEvents()
    assert win.side_right() and win.side.x() == win.root.width() - SIDE_OPEN
    assert win.root_lay.indexOf(win.side_spacer) == win.root_lay.count() - 1 and win.side.property("edge") == "right"
    win.settings.set("general.sidebar_side", "left")
    win._settings_changed({"general.sidebar_side"})
    app.processEvents()
    assert not win.side_right() and win.side.x() == 0 and win.root_lay.indexOf(win.side_spacer) == 0
    win.settings.set("general.sidebar_side", "auto")
    win._settings_changed({"general.sidebar_side"})
    assert not win.side_right()                          # English reads left to right


def test_back_and_forward_can_be_hidden_but_the_account_switch_stays(win, app):
    win.settings.set("general.nav_bar", False)
    win._settings_changed({"general.nav_bar"})
    assert win.navbar.back_btn.isHidden() and win.navbar.fwd_btn.isHidden()
    assert not win.navbar.isHidden() and not win.navbar.focus.isHidden()     # the one way to choose the account
    win.settings.set("general.nav_bar", True)
    win._settings_changed({"general.nav_bar"})
    assert not win.navbar.back_btn.isHidden() and not win.navbar.fwd_btn.isHidden()


def test_a_chosen_account_is_said_at_the_top_of_every_page(win, app):
    nova = next(a["id"] for a in win.db.accounts() if a["handle"] == "nova.demo")
    win.set_focus(nova)
    assert win.navbar.focus_note.text() == "Showing @nova.demo only" and not win.navbar.show_all.isHidden()
    win.navbar.show_all.click()
    assert win.focus_id is None and win.navbar.focus_note.isHidden() and win.navbar.show_all.isHidden()


def test_opening_another_account_is_not_undone_by_the_next_refresh(win, app):
    accs = {a["handle"]: a["id"] for a in win.db.accounts()}
    win.set_focus(accs["nova.demo"])
    win.go("live")
    live = win.page("live")
    live.select(accs["kiran.demo"])                                  # a toast's Watch, a right-click
    live._data_sig = None
    win._refresh_current()
    assert live.selected == accs["kiran.demo"]
    win.set_focus(accs["kiran.demo"])                                # a new focus is still followed
    win.set_focus(accs["nova.demo"])
    win.go("live")
    assert live.selected in (None, accs["nova.demo"])
    win.set_focus(None)


def test_the_button_beside_the_pin_moves_the_menu_to_the_other_side(win, app):
    win.settings.set("general.sidebar_side", "left")
    win._settings_changed({"general.sidebar_side"})
    assert not win.side_right() and "right" in win.side_btn.toolTip()
    win.side_btn.click()
    win._settings_changed({"general.sidebar_side"})
    assert win.settings.get("general.sidebar_side") == "right" and win.side_right() and "left" in win.side_btn.toolTip()
    win.side_btn.click()
    win._settings_changed({"general.sidebar_side"})
    assert win.settings.get("general.sidebar_side") == "left" and not win.side_right()
    win.settings.set("general.sidebar_side", "auto")
    win._settings_changed({"general.sidebar_side"})


# -- every table sorts and every column with a heading can be sized ------------------------------------------
def test_sort_items_sort_by_their_key_or_as_a_person_reads_them(app):
    from tthostkit.ui.widgets import SortItem
    sizes = [SortItem("412 MB", key=412e6), SortItem("1.2 GB", key=1.2e9), SortItem("90 KB", key=9e4)]
    assert [x.text() for x in sorted(sizes)] == ["90 KB", "412 MB", "1.2 GB"]
    nums = [SortItem("1,234"), SortItem("999"), SortItem("–"), SortItem("12")]
    assert [x.text() for x in sorted(nums)] == ["12", "999", "1,234", "–"]           # numbers as numbers, empty last


def test_the_tables_that_were_fixed_sort_and_size(win, app):
    from PySide6.QtWidgets import QHeaderView
    from tthostkit.ui.liveslist import KEYS, LivesList
    from tthostkit.ui.pages.relations import RelationsPanel
    lst = LivesList(win)
    hh = lst.table.horizontalHeader()
    modes = {k: hh.sectionResizeMode(i) for i, k in enumerate(KEYS)}
    assert modes.pop("when") == QHeaderView.Stretch and set(modes.values()) == {QHeaderView.Interactive}
    assert lst.table.isSortingEnabled()
    rel = RelationsPanel(win)
    rh = rel.table.horizontalHeader()
    assert [rh.sectionResizeMode(i) for i in range(4)] == [QHeaderView.Stretch] + [QHeaderView.Interactive] * 3
    from tthostkit.ui.pages.library import LibraryPanel
    rec = LibraryPanel(win).rec                                                      # Accounts → Recordings
    assert [rec.horizontalHeader().sectionResizeMode(i) for i in range(4)] == [QHeaderView.Stretch] + [QHeaderView.Interactive] * 3


# -- the account focus: one account on every page, or all of them -------------------------------------------
def test_the_account_focus_is_shown_remembered_and_cleared(win, app):
    from tthostkit.ui import widgets
    nova = next(a for a in win.db.accounts() if a["handle"] == "nova.demo")
    win.set_focus(nova["id"])
    assert win.focus_id == nova["id"] and widgets.ui_state()["account_focus"] == nova["id"]
    assert win.navbar.focus.currentData() == nova["id"] and not win.navbar.clear_btn.isHidden()
    assert win.focus_accounts(win.db.accounts()) == [a for a in win.db.accounts() if a["id"] == nova["id"]]
    win.navbar.clear_btn.click()
    assert win.focus_id is None and win.navbar.focus.currentData() is None and win.navbar.clear_btn.isHidden()
    assert widgets.ui_state()["account_focus"] is None
    win.set_focus(987654)                                           # an account that is not there is no focus
    assert win.focus_id is None
    assert len(win.focus_accounts(win.db.accounts())) == len(win.db.accounts())


def test_pages_follow_the_focus_and_their_own_pick_sets_it(win, app):
    accs = {a["handle"]: a["id"] for a in win.db.accounts()}
    nova, kiran = accs["nova.demo"], accs["kiran.demo"]
    win.set_focus(nova)
    for key in ("activity", "search"):
        win.go(key)
        page = win.page(key)
        assert page.acc.currentData() == nova, key
        i = page.acc.findData(kiran)
        page.acc.setCurrentIndex(i)
        page.acc.activated.emit(i)                                  # the user picks another account there
        assert win.focus_id == kiran, key
        win.set_focus(nova)
    win.go("accounts")
    assert win.page("accounts").selected == nova                    # the list keeps every account; the focus is shown
    win.go("live")
    live = win.page("live")
    shown = [live.people.item(i).data(0x0100) for i in range(live.people.count())]
    assert nova in shown and kiran not in shown
    win.set_focus(None)
    win.go("live")
    shown = [live.people.item(i).data(0x0100) for i in range(live.people.count())]
    assert {nova, kiran} <= set(shown)


def test_the_dashboard_data_shows_only_the_account_in_focus(win, app):
    from tthostkit import home
    accs = {a["handle"]: a["id"] for a in win.db.accounts()}
    win.db.add_event("new_post", "nova posted", "", accs["nova.demo"], "nova.demo")
    win.db.add_event("new_post", "kiran posted", "", accs["kiran.demo"], "kiran.demo")
    every = home.overview(win.db, win.engine.dp, win.settings, None)
    one = home.overview(win.db, win.engine.dp, win.settings, None, focus=accs["kiran.demo"])
    rows = lambda o: [r for s in o["sections"] if s["id"] == "activity" for r in s["rows"]]  # noqa: E731
    assert {r["account_id"] for r in rows(every)} >= {accs["nova.demo"], accs["kiran.demo"]}
    assert {r["account_id"] for r in rows(one)} == {accs["kiran.demo"]}
    assert one["accounts"] == 1 and every["accounts"] == len(accs)


def test_removing_the_account_in_focus_ends_the_focus(win, app):
    extra = win.db.add_account("gone.demo")
    win.engine.accounts_changed.emit()
    win.set_focus(extra)
    assert win.focus_id == extra
    win.db.x("DELETE FROM accounts WHERE id=?", (extra,))
    win._accounts_changed()
    assert win.focus_id is None and win.navbar.focus.findData(extra) < 0


def test_the_switch_at_the_top_is_the_only_account_picker(win, app):
    win.set_focus(None)
    for key in ("activity", "search", "recordings", "insights"):
        win.go(key)
        assert win.page(key).acc.isHidden(), key                   # the page's own box only follows the switch
    page = win.page("insights")
    page.tab.go("postscore")                                       # a view that needs no saved live: every account is offered
    page.refresh(force=True)
    assert page.acc_note.text().startswith("Showing @") and not page.acc_note.isHidden()
    win.set_focus(page.acc.itemData(0))
    page.refresh(force=True)
    assert page.acc_note.isHidden()                                # one account at the top: nothing more to say
    win.set_focus(None)


# -- a background refresh leaves what is on screen alone: no blink, no lost place -----------------------------
def _rows(lst):
    return [lst.itemWidget(lst.item(i)) for i in range(lst.count())]


def test_a_refresh_keeps_the_account_you_are_looking_at_and_its_rows(win, app):
    accs = {a["handle"]: a["id"] for a in win.db.accounts()}
    for focus in (None, accs["nova.demo"]):
        win.set_focus(focus)
        win.go("accounts")
        page = win.page("accounts")
        page.select(accs["kiran.demo"])                            # reading another account than the one in focus
        before = _rows(page.list)
        page._data_sig = None                                      # what the clock does every 30 seconds
        win._refresh_current()
        assert page.selected == accs["kiran.demo"], focus          # the focus no longer pulls the page back
        assert page.list.currentItem().data(0x0100) == accs["kiran.demo"]
        assert _rows(page.list) == before                          # the same row widgets: nothing was built again
    win.set_focus(accs["kiran.demo"])                              # but changing the focus does pick the account
    win.go("accounts")
    assert win.page("accounts").selected == accs["kiran.demo"]
    win.set_focus(None)


def test_a_refresh_rebuilds_only_the_rows_that_changed(win, app):
    accs = {a["handle"]: a["id"] for a in win.db.accounts()}
    win.set_focus(None)
    for key in ("accounts", "live"):
        win.go(key)
        page = win.page(key)
        lst = page.list if key == "accounts" else page.people
        before = {lst.item(i).data(0x0100): lst.itemWidget(lst.item(i)) for i in range(lst.count())}
        win.db.update_account(accs["kiran.demo"], nickname="Kiran Renamed")
        page._data_sig = None
        win._refresh_current()
        after = {lst.item(i).data(0x0100): lst.itemWidget(lst.item(i)) for i in range(lst.count())}
        assert after[accs["kiran.demo"]] is not before[accs["kiran.demo"]], key    # the changed row is new
        same = [k for k in before if k != accs["kiran.demo"] and before[k] is not None]
        assert same and all(after[k] is before[k] for k in same), key              # every other row is untouched
        win.db.update_account(accs["kiran.demo"], nickname="Kiran")


def test_a_refresh_does_not_reload_the_open_section_of_an_account(win, app, monkeypatch):
    accs = {a["handle"]: a["id"] for a in win.db.accounts()}
    win.set_focus(None)
    win.go("accounts")
    page = win.page("accounts")
    page.select(accs["nova.demo"])
    page.section.buttons["followers"].click()
    loads = []
    monkeypatch.setattr(page.relations, "show_section", lambda *a: loads.append(a))
    page._data_sig = None
    win._refresh_current()
    assert loads == []                                             # same account, same section: no reload, no scroll
    page.section.buttons["following"].click()
    assert loads and loads[-1][0] == "following"                   # a section picked by the person still loads
    page.section.buttons["overview"].click()


def test_saved_posts_keep_their_newest_counts(tmp_path):
    db = Database(tmp_path / "c.sqlite3")
    aid = db.add_account("nova.demo")
    db.add_post(aid, {"id": "p1", "created_ts": 1.0, "views": 10, "likes": 1, "comments": 0, "shares": 0}, baseline=False)
    db.update_post_counts(aid, [{"id": "p1", "views": 900, "likes": 80, "comments": 300, "shares": 12},
                                {"id": "p1", "kind": "story", "views": 1}, {"id": "nope", "views": 5}])
    r = db.one("SELECT views, likes, comments, shares FROM posts WHERE id='p1'")
    assert (r["views"], r["likes"], r["comments"], r["shares"]) == (900, 80, 300, 12)
    db.update_post_counts(aid, [{"id": "p1", "views": 950}])           # a listing without some counts keeps them
    r = db.one("SELECT views, comments FROM posts WHERE id='p1'")
    assert (r["views"], r["comments"]) == (950, 300)
