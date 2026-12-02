"""Several people on the phone companion: each paired by name, some of them view-only. What a view-only
person is refused, how a person is cut off, and the notes people share. All names here are made up."""
import json
import re
import socket
import sqlite3
import time

import pytest

from tthostkit import companion as c
from tthostkit import notes, team
from tthostkit.db import Database
from tthostkit.settings import FIELDS
from tthostkit.settings_schema import HELP

from test_companion import KEY, call, phone, post  # noqa: F401 - `phone` is the fixture

JSON = {"Content-Type": "application/json", "X-TTHK": "1"}
NASTY = '<img src=x onerror="alert(1)"><script>alert(2)</script>'


def send(port, path, cookie, **body):
    s, _h, b = call(port, path, cookie, "POST", json.dumps(body).encode(), JSON)
    return s, json.loads(b)


@pytest.fixture()
def crew(phone):  # noqa: F811
    """The phone fixture with two people added: Maya (full access) and Leo (view only)."""
    phone["settings"].set("companion.notes", True)   # off unless the owner chooses to share notes
    t = phone["api"].team
    maya, maya_key = t.add("Maya", "full")
    leo, leo_key = t.add("Leo", "view")
    return phone | {"team": t, "maya": maya, "maya_key": maya_key, "leo": leo, "leo_key": leo_key}


# ---- pairing by name ---------------------------------------------------------------------------
def test_each_person_pairs_with_their_own_key_and_is_known_by_name(crew):
    p = crew["port"]
    s, h, _b = call(p, "/pair?k=" + crew["leo_key"], cookie="")
    assert s == 302 and f"{c.COOKIE}={crew['leo_key']}" in h["Set-Cookie"] and "HttpOnly" in h["Set-Cookie"] and "SameSite=Strict" in h["Set-Cookie"]
    st = json.loads(call(p, "/api/meta", crew["leo_key"])[2])["state"]
    assert st["me"] == {"name": "Leo", "access": "view", "owner": False} and st["control"] is False and st["notes"] is False
    st = json.loads(call(p, "/api/home", crew["maya_key"])[2])["state"]
    assert st["me"] == {"name": "Maya", "access": "full", "owner": False} and st["control"] is True and st["notes"] is True


def test_the_old_single_key_still_works_as_the_owner(crew):
    p = crew["port"]
    assert call(p, "/pair?k=" + KEY, cookie="")[0] == 302
    st = json.loads(call(p, "/api/home", KEY)[2])["state"]
    assert st["me"] == {"name": "Owner", "access": "full", "owner": True} and st["control"] is True
    assert post(p, "pause", on=True) == (200, {"ok": True}) and crew["engine"].paused is True


def test_only_a_salted_hash_of_a_key_is_kept(crew):
    secret = crew["maya_key"].split(".", 1)[1]
    assert len(secret) >= len(c.new_token()) and team.KEY_OK.match(crew["maya_key"])
    con = sqlite3.connect(crew["db"].path)
    rows = con.execute("SELECT * FROM companion_people").fetchall()
    con.close()
    assert len(rows) == 2 and not any(secret in str(v) or crew["maya_key"] in str(v) for r in rows for v in r)
    assert rows[0][3] != rows[1][3]                                        # a salt each
    assert "key_hash" not in crew["team"].people()[0] and "salt" not in crew["team"].people()[0]
    src = (c.WEB.parent / "team.py").read_text(encoding="utf-8")
    assert "compare_digest" in src and "==" not in src.split("def verify")[1].split("def ")[0]   # the key is never compared with ==


def test_keys_that_are_nobodys(crew):
    t = crew["team"]
    pid, secret = crew["leo_key"].split(".", 1)
    for bad in ("", "x", KEY, f"{pid}.", f"{pid}.{secret[:-1]}", f"{pid}.{secret}x", f"999.{secret}", f"0.{secret}", f"-1.{secret}",
                f"{crew['maya']['id']}.{secret}", f"{pid}.{secret}; Path=/", "1.1"):
        assert t.verify(bad) is None, bad
        if bad and bad != KEY and ";" not in bad:                              # (the owner's key is the owner's; a cookie ends at a semicolon)
            assert call(crew["port"], "/api/home", cookie=bad)[0] == 401, bad
    assert t.verify(crew["leo_key"])["name"] == "Leo"


# ---- view only ---------------------------------------------------------------------------------
def test_a_view_only_person_cannot_post_any_action(crew):
    p, eng, db, leo = crew["port"], crew["engine"], crew["db"], crew["leo_key"]
    # the list the test walks is the list the server acts on: every action do() knows is in ACTIONS
    src = (c.WEB.parent / "companion.py").read_text(encoding="utf-8")
    body = src.split("    def do(self, action: str, args: dict) -> dict:")[1].split("\n    # ----")[0]
    assert set(re.findall(r'action == "(\w+)"', body)) == set(c.ACTIONS)
    assert set(re.findall(r'path == "(/api/[a-z]+)"', src.split("def do_POST")[1].split("def _stream")[0])) == set(c.POSTS)
    before = (len(db.accounts()), db.account(crew["aid"])["enabled"], dict(eng.recorders), list(eng.checked), eng.paused)
    args = {"on": True, "account_id": crew["aid"], "handle": "demo0.user", "key": "enabled", "post_id": "1", "note": "x"}
    for action in c.ACTIONS + ("format_disk", ""):
        s, b = post(p, action, cookie=leo, **args)
        assert s == 403 and b == {"error": "view only"}, action
    for path, need in list(c.POSTS.items()) + [("/api/anything-new", "full"), ("/api/do?x=1", "full"), ("/", "full")]:
        s, b = send(p, path, leo, action="pause", on=True, user="7001", account_id=crew["aid"], note="hello")
        assert (s == 200) if need == "any" else (s == 403 and b == {"error": "view only"}), path
    assert before == (len(db.accounts()), db.account(crew["aid"])["enabled"], dict(eng.recorders), list(eng.checked), eng.paused)
    assert notes.viewer_note(db, "7001")["note"] == "" and notes.handover(db, crew["aid"])["note"] == ""
    # and still reads everything a paired phone could read before
    for path in ("/api/home", "/api/accounts", f"/api/account/{crew['aid']}", "/api/lives", "/api/activity", "/api/storage", "/api/search?q=dem", "/app.js"):
        assert call(p, path, leo)[0] == 200, path
    # the same requests from a person with full access are done
    assert post(p, "pause", cookie=crew["maya_key"], on=True) == (200, {"ok": True}) and eng.paused is True
    assert post(p, "check", cookie=crew["maya_key"])[1]["ok"] and eng.checked == [None]


def test_a_refused_change_is_refused_before_it_is_read(crew):
    s, _h, b = call(crew["port"], "/api/do", crew["leo_key"], "POST", b"{not json", JSON)
    assert s == 403 and json.loads(b) == {"error": "view only"}
    assert call(crew["port"], "/api/do", crew["maya_key"], "POST", b"{not json", JSON)[0] == 400


def test_changing_access_takes_effect_on_the_next_request(crew):
    p, t = crew["port"], crew["team"]
    assert post(p, "pause", cookie=crew["leo_key"], on=True)[0] == 403
    t.set_access(crew["leo"]["id"], "full")
    assert post(p, "pause", cookie=crew["leo_key"], on=True) == (200, {"ok": True})
    t.set_access(crew["maya"]["id"], "view")
    assert post(p, "pause", cookie=crew["maya_key"], on=False)[0] == 403 and crew["engine"].paused is True
    with pytest.raises(ValueError):
        t.set_access(crew["leo"]["id"], "admin")


def test_view_only_people_write_notes_only_when_the_setting_allows(crew):
    p, leo, aid = crew["port"], crew["leo_key"], crew["aid"]
    assert FIELDS["companion.view_notes"].default is False and FIELDS["companion.notes"].default is False
    for key in ("companion.view_notes", "companion.notes"):
        assert 0 < len(HELP[key]) <= 140
    assert send(p, "/api/note", leo, user="7001", note="hi")[0] == 403
    crew["settings"].set("companion.view_notes", True)
    assert json.loads(call(p, "/api/meta", leo)[2])["state"]["notes"] is True
    s, b = send(p, "/api/note", leo, user="7001", note="likes roses")
    assert s == 200 and b["ok"] and b["note"]["author"] == "Leo"
    assert send(p, "/api/handover", leo, account_id=aid, note="battle at 9")[1]["ok"]
    assert post(p, "pause", cookie=leo, on=True)[0] == 403                 # and nothing else


# ---- removing, and a new link ----------------------------------------------------------------------
def test_a_removed_person_is_cut_off_at_once_on_a_connection_that_is_still_open(crew):
    port, key = crew["port"], crew["maya_key"]
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        ask = f"GET /api/accounts HTTP/1.1\r\nHost: x\r\nCookie: {c.COOKIE}={key}\r\n\r\n".encode()
        s.sendall(ask)
        first = s.recv(65536)
        assert first.startswith(b"HTTP/1.1 200")
        size = int(first.split(b"Content-Length: ")[1].split(b"\r\n")[0])
        body = first.split(b"\r\n\r\n", 1)[1]
        while len(body) < size:
            body += s.recv(65536)
        crew["team"].remove(crew["maya"]["id"])
        s.sendall(ask)
        assert s.recv(65536).startswith(b"HTTP/1.1 401")
    assert call(port, "/pair?k=" + key, cookie="")[0] == 401                # the link is dead too
    assert post(port, "pause", cookie=key, on=True)[0] == 401
    assert call(port, "/api/home", crew["leo_key"])[0] == 200 and call(port, "/api/home")[0] == 200   # nobody else is touched


def test_the_live_stream_of_a_removed_person_ends(crew):
    with socket.create_connection(("127.0.0.1", crew["port"]), timeout=8) as s:
        s.sendall(f"GET /api/stream HTTP/1.1\r\nHost: x\r\nCookie: {c.COOKIE}={crew['leo_key']}\r\n\r\n".encode())
        assert b"text/event-stream" in s.recv(65536)
        crew["team"].remove(crew["leo"]["id"])
        t = time.time()
        while s.recv(65536):
            pass
        assert time.time() - t < 6


def test_a_new_link_ends_the_old_one(crew):
    p, t, old = crew["port"], crew["team"], crew["leo_key"]
    assert call(p, "/api/home", old)[0] == 200
    new = t.reissue(crew["leo"]["id"])
    assert new != old and new.split(".")[0] == old.split(".")[0]
    assert call(p, "/api/home", old)[0] == 401 and call(p, "/pair?k=" + old, cookie="")[0] == 401
    assert call(p, "/pair?k=" + new, cookie="")[0] == 302 and call(p, "/api/home", new)[0] == 200
    assert json.loads(call(p, "/api/meta", new)[2])["state"]["me"]["name"] == "Leo"
    with pytest.raises(ValueError):
        t.reissue(9999)


def test_a_number_is_never_given_to_a_second_person(crew):
    t = crew["team"]
    t.remove(crew["leo"]["id"])
    again, key = t.add("Leo", "full")
    assert again["id"] != crew["leo"]["id"] and t.verify(crew["leo_key"]) is None and t.verify(key)["access"] == "full"


def test_one_persons_wrong_tries_do_not_lock_another_out(crew):
    p = crew["port"]
    stale = crew["leo_key"]
    crew["team"].reissue(crew["leo"]["id"])                                   # Leo keeps opening his old link
    for _ in range(10):
        assert call(p, "/pair?k=" + stale, cookie="")[0] == 401
    assert call(p, "/pair?k=" + stale, cookie="")[0] == 429
    assert call(p, "/pair?k=" + crew["maya_key"], cookie="")[0] == 302       # Maya pairs, even from the same address
    assert call(p, "/api/home", crew["maya_key"])[0] == 200 and call(p, "/api/home")[0] == 200
    assert call(p, "/pair?k=" + KEY, cookie="")[0] == 302
    srv = crew["srv"]                                                         # and the count is kept per caller
    assert srv.lock.blocked("127.0.0.1") and not srv.lock.blocked("192.168.1.77")


def test_last_seen_is_noted_and_new_key_for_the_owner_keeps_people(crew):
    p, t = crew["port"], crew["team"]
    assert t.person(crew["leo"]["id"])["last_seen"] is None
    assert call(p, "/api/home", crew["leo_key"])[0] == 200
    seen = t.person(crew["leo"]["id"])
    assert seen["last_seen"] > time.time() - 30 and seen["last_ip"] == "127.0.0.1"
    # a second server with a different owner key (what "New key" does) still knows the people
    crew["srv"].stop()
    srv = c.CompanionServer(p, crew["api"], "another-owner-key-0123456789", host="127.0.0.1")
    assert srv.start()
    try:
        assert call(p, "/api/home", crew["leo_key"])[0] == 200 and call(p, "/api/home", KEY)[0] == 401
    finally:
        srv.stop()


# ---- names -------------------------------------------------------------------------------------
def test_names_are_one_plain_line_and_unique(crew):
    t = crew["team"]
    assert team.clean_name("  Maya \n\t Rivera\x00\x1b[31m ") == "Maya Rivera [31m"
    assert len(team.clean_name("x" * 200)) == team.NAME_MAX
    for bad in ("", "   ", "\n", "maya", "MAYA ", "Owner", "owner"):
        with pytest.raises(ValueError):
            t.add(bad, "view")
    with pytest.raises(ValueError):
        t.add("Noor", "root")
    p, key = t.add(NASTY, "view")
    assert p["name"] == NASTY[:team.NAME_MAX]                               # kept as typed: it is text, and shown as text
    me = json.loads(call(crew["port"], "/api/meta", key)[2])["state"]["me"]
    assert me["name"] == p["name"]
    assert t.rename(p["id"], "Noor") == "Noor" and t.verify(key)["name"] == "Noor"
    with pytest.raises(ValueError):
        t.rename(p["id"], "Leo")


# ---- notes about viewers -------------------------------------------------------------------------
def test_viewer_notes_say_who_wrote_them_and_keep_every_version(crew):
    p, db = crew["port"], crew["db"]
    db.set_viewer_note("7001", "written on the PC, long ago")              # as earlier versions saved it: no author
    was = notes.viewer_note(db, "7001")
    assert was["note"] == "written on the PC, long ago" and was["author"] == ""
    s, b = send(p, "/api/note", crew["maya_key"], user="7001", note="  her birthday is in May\r\n", base=was["ts"])
    assert s == 200 and b["ok"] and b["changed"] is False
    assert b["note"]["note"] == "her birthday is in May" and b["note"]["author"] == "Maya"
    assert db.viewer_note("7001") == "her birthday is in May"              # the same table the app on the PC reads
    got = json.loads(call(p, "/api/notes/7001", crew["leo_key"])[2])       # a view-only person can read it
    assert got["note"]["author"] == "Maya" and [h["note"] for h in got["history"]] == ["her birthday is in May", "written on the PC, long ago"]
    assert got["history"][1]["author"] == ""
    # clearing is a version too, and says who cleared it
    b = send(p, "/api/note", KEY, user="7001", note="", base=b["note"]["ts"])[1]
    assert b["ok"] and db.viewer_note("7001") == "" and notes.viewer_note(db, "7001") | {"ts": 0} == {"note": "", "ts": 0, "author": "Owner", "cleared": True}
    assert len(notes.viewer_history(db, "7001")) == 3


def test_two_people_editing_one_note_the_later_wins_and_nothing_is_lost(crew):
    p, db = crew["port"], crew["db"]
    start = notes.viewer_note(db, "7002")["ts"]                              # both open the empty note
    a = send(p, "/api/note", crew["maya_key"], user="7002", note="Maya's text", base=start)[1]
    assert a["ok"] and a["changed"] is False
    b = send(p, "/api/note", KEY, user="7002", note="the owner's text", base=start)[1]
    assert b["ok"] and b["changed"] is True and b["previous"]["note"] == "Maya's text" and b["previous"]["author"] == "Maya"
    assert db.viewer_note("7002") == "the owner's text"
    assert [(h["author"], h["note"]) for h in notes.viewer_history(db, "7002")] == [("Owner", "the owner's text"), ("Maya", "Maya's text")]
    # saving the same text again writes nothing new
    assert send(p, "/api/note", crew["maya_key"], user="7002", note="the owner's text")[1]["changed"] is False
    assert len(notes.viewer_history(db, "7002")) == 2


def test_notes_are_plain_text_with_a_length_and_come_back_as_text(crew):
    p, db = crew["port"], crew["db"]
    b = send(p, "/api/note", crew["maya_key"], user="7003", note=NASTY + "\x00\x07" + "x" * 5000)[1]
    assert b["ok"] and b["note"]["note"].startswith(NASTY) and len(b["note"]["note"]) == notes.NOTE_MAX and "\x00" not in b["note"]["note"]
    s, h, raw = call(p, "/api/notes/7003", crew["leo_key"])
    assert h["Content-Type"] == "application/json" and h["X-Content-Type-Options"] == "nosniff"
    assert json.loads(raw)["note"]["note"].startswith(NASTY)                 # the very characters, for the page to show as text
    for bad in ("", "../../x", "a b", "x" * 81, "<script>"):
        assert send(p, "/api/note", crew["maya_key"], user=bad, note="x")[1]["ok"] is False, bad
    assert send(p, "/api/note", crew["maya_key"], user="7003", note=["a list"])[1]["ok"] is False
    assert call(p, "/api/notes/..%2Fx", crew["maya_key"])[0] == 404
    # the page puts text on the screen as text: nothing but its own icons and charts is ever set as markup
    js = (c.WEB / "app.js").read_text(encoding="utf-8")
    assert js.count("innerHTML") == 2 and "insertAdjacentHTML" not in js and "outerHTML" not in js


def test_notes_can_be_kept_on_the_pc_only(crew):
    p, db = crew["port"], crew["db"]
    notes.save_viewer_note(db, "7001", "private", "Owner")
    crew["settings"].set("companion.notes", False)
    assert call(p, "/api/notes/7001", crew["maya_key"])[0] == 404
    assert send(p, "/api/note", crew["maya_key"], user="7001", note="x")[1]["ok"] is False and db.viewer_note("7001") == "private"
    assert json.loads(call(p, "/api/meta", crew["maya_key"])[2])["state"]["show_notes"] is False
    assert crew["api"].people(crew["aid"])["people"] == []                     # (no supporters in this fixture; the flag is off with the setting)


def test_control_switched_off_stops_notes_too(crew):
    crew["settings"].set("companion.control", False)
    assert send(crew["port"], "/api/note", crew["maya_key"], user="7001", note="x")[1]["ok"] is False
    assert send(crew["port"], "/api/handover", KEY, account_id=crew["aid"], note="x")[1]["ok"] is False
    assert json.loads(call(crew["port"], "/api/meta", KEY)[2])["state"]["notes"] is False


def test_erasing_a_person_removes_every_version_of_their_note(tmp_path):
    from tthostkit import erase
    db = Database(tmp_path / "db.sqlite3")
    notes.save_viewer_note(db, "7001", "one", "Maya")
    notes.save_viewer_note(db, "7001", "two", "Leo")
    notes.save_viewer_note(db, "7003", "someone else", "Maya")
    who = erase.Who(ids={"7001"}, handles={"maya.demo"})
    db.write(lambda con: erase._rows(con, who, True))
    assert notes.viewer_history(db, "7001") == [] and db.viewer_note("7001") == ""
    assert len(notes.viewer_history(db, "7003")) == 1


# ---- the handover note ----------------------------------------------------------------------------
def test_the_handover_note_has_an_author_a_history_and_a_length(crew):
    p, db, aid = crew["port"], crew["db"], crew["aid"]
    assert json.loads(call(p, f"/api/account/{aid}", crew["leo_key"])[2])["handover"] == {"note": "", "author": "", "ts": 0.0}
    a = send(p, "/api/handover", crew["maya_key"], account_id=aid, note="Battle planned for 9 pm. " + NASTY, base=0)[1]
    assert a["ok"] and a["changed"] is False and a["note"]["author"] == "Maya"
    got = json.loads(call(p, f"/api/account/{aid}", crew["leo_key"])[2])["handover"]
    assert got["note"] == "Battle planned for 9 pm. " + NASTY and got["author"] == "Maya"
    b = send(p, "/api/handover", KEY, account_id=aid, note="y" * 2000, base=0)[1]     # the owner began before Maya saved
    assert b["changed"] is True and b["previous"]["author"] == "Maya" and len(b["note"]["note"]) == notes.HANDOVER_MAX
    hist = json.loads(call(p, f"/api/handover/{aid}", crew["leo_key"])[2])
    assert [h["author"] for h in hist["history"]] == ["Owner", "Maya"] and hist["note"]["author"] == "Owner"
    assert send(p, "/api/handover", KEY, account_id=aid, note="")[1]["ok"] and notes.handover(db, aid)["note"] == ""
    assert len(notes.handover_history(db, aid)) == 3
    for bad in (999, "abc", None):
        assert send(p, "/api/handover", KEY, account_id=bad, note="x")[1]["ok"] is False
    assert call(p, "/api/handover/999", KEY)[0] == 404
    db.remove_account(aid)
    assert notes.handover_history(db, aid) == []


def test_the_words_for_when_a_note_was_edited():
    assert notes.edited_line({"note": "x", "author": "Maya", "ts": 5}, "2 h ago") == "Last edited by Maya, 2 h ago"
    assert notes.edited_line({"note": "", "author": "Leo", "ts": 5}, "just now") == "Cleared by Leo, just now"
    assert "on the PC" in notes.edited_line({"note": "x", "author": "", "ts": 5}, "yesterday")
    assert notes.edited_line({"note": "", "author": "", "ts": 0}, "") == ""


def test_new_tables_are_made_in_a_database_from_an_earlier_version(tmp_path):
    path = tmp_path / "old.sqlite3"
    db = Database(path)
    con = sqlite3.connect(path)
    for t in ("companion_people", "viewer_note_log", "handover_notes"):
        con.execute(f"DROP TABLE {t}")
    con.commit()
    con.close()
    db.close()
    db = Database(path)                                                        # the next start fills in what is missing
    assert team.Team(db).people() == [] and notes.handover(db, 1)["note"] == "" and notes.viewer_history(db, "1") == []
    assert db.schema_version() == __import__("tthostkit.db", fromlist=["SCHEMA_VERSION"]).SCHEMA_VERSION


# ---- the desktop side -----------------------------------------------------------------------------
def test_the_desktop_widgets_show_names_and_notes_as_text(tmp_path):
    pytest.importorskip("PySide6.QtWidgets")
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication, QLabel, QPlainTextEdit

    from tthostkit.settings import Settings
    from tthostkit.ui import team as ui_team

    app = QApplication.instance() or QApplication([])
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    aid = db.add_account("nova.demo")
    t = team.Team(db)
    t.add(NASTY, "view")
    notes.save_handover(db, aid, NASTY, NASTY)

    class Engine:
        companion = None

    class Win:
        def __init__(self):
            self.engine, self.settings, self.said = Engine(), s, []
            self.engine.db, self.engine.dp = db, dp

        def toast(self, text, *_a):
            self.said.append(text)

    win = Win()
    panel = ui_team.TeamPanel(win)
    hand = ui_team.HandoverNote(win, aid)
    from PySide6.QtWidgets import QWidget
    shown = [w for root in (panel, hand) for w in root.findChildren(QLabel) if "<img" in w.text()]
    assert shown and all(w.textFormat() == Qt.PlainText for w in shown)
    assert not [w for root in (panel, hand) for w in root.findChildren(QWidget) if "<img" in (w.toolTip() or "")]   # tooltips are escaped
    assert hand.findChild(QPlainTextEdit).toPlainText() == notes.handover(db, aid)["note"]
    hand.findChild(QPlainTextEdit).setPlainText("the next shift starts at 8")
    hand.save()
    got = notes.handover(db, aid)
    assert got["note"] == "the next shift starts at 8" and got["author"] == "Owner"
    assert len(panel.rows) == 1
    panel.deleteLater()
    hand.deleteLater()
    app.processEvents()


def test_the_people_card_says_what_helpers_can_read_as_the_notes_switches_stand(tmp_path):
    pytest.importorskip("PySide6.QtWidgets")
    from PySide6.QtWidgets import QApplication

    from tthostkit.settings import Settings
    from tthostkit.ui import team as ui_team

    app = QApplication.instance() or QApplication([])
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    db = Database(s.data_paths().ensure().db)

    class Win:
        settings = s
        engine = type("Engine", (), {"db": db, "companion": None})()

        def toast(self, *_a):
            pass

    panel = ui_team.TeamPanel(Win())
    assert s.get("companion.notes") is False                                  # as installed: viewer notes stay on the PC
    assert "read the handover notes" in panel.reads.text() and "stay on this PC" in panel.reads.text()
    assert "notes about viewers and the handover notes" not in panel.reads.text() and "write" not in panel.reads.text()
    s.set_many({"companion.notes": True})
    panel.reload()
    assert "read the notes about viewers and the handover notes" in panel.reads.text() and "stay on this PC" not in panel.reads.text()
    assert "write" not in panel.reads.text()
    s.set_many({"companion.view_notes": True})
    panel.reload()
    assert "View-only people can also write" in panel.reads.text()
    s.set_many({"companion.control": False})                                  # nobody writes from a phone then
    panel.reload()
    assert "write" not in panel.reads.text()
    panel.deleteLater()
    app.processEvents()
    db.close()


def test_new_key_says_what_it_did_and_leaves_the_helpers_links_alone(tmp_path):
    pytest.importorskip("PySide6.QtWidgets")
    from PySide6.QtWidgets import QApplication

    from tthostkit.settings import Settings
    from tthostkit.ui.pages.settings_page import PhonePairing

    app = QApplication.instance() or QApplication([])
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "companion.token": c.new_token()})
    db = Database(s.data_paths().ensure().db)
    _maya, maya_key = team.Team(db).add("Maya", "view")
    old = s.get("companion.token")
    said = []
    engine = type("Engine", (), {"db": db, "companion": None})()
    pairing = PhonePairing(s, engine, lambda text, *_a: said.append(text))
    pairing.new_key()
    assert s.get("companion.token") != old and c.good_token(s.get("companion.token"))
    assert team.Team(db).verify(maya_key)["name"] == "Maya"                    # what the code did: only the owner's key changed
    assert len(said) == 1 and "your own code" in said[0] and "people you added keep their links" in said[0]
    assert "each phone" not in said[0]
    pairing.shutdown()
    pairing.deleteLater()
    app.processEvents()
    db.close()


def test_the_note_box_on_the_pc_does_not_write_over_a_note_changed_from_a_phone(tmp_path, monkeypatch):
    pytest.importorskip("PySide6.QtWidgets")
    from PySide6.QtWidgets import QApplication, QPlainTextEdit, QPushButton, QWidget

    from tthostkit.settings import Settings
    from tthostkit.ui.pages import hosttools

    app = QApplication.instance() or QApplication([])
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    db = Database(s.data_paths().ensure().db)
    aid = db.add_account("nova.demo")
    notes.save_viewer_note(db, "7001", "likes roses", "Owner")

    class Page(QWidget):
        settings = s

        def _rate(self):
            return 0.005, "$"

    page = Page()
    page.db = db
    asked = []

    def open_box(choice):
        box = hosttools.SupporterDialog(page, {"id": aid, "handle": "nova.demo"}, {"id": "7001", "handle": "maya.demo", "nickname": "Maya"}, [])
        monkeypatch.setattr(box, "_ask", lambda theirs, mine: (asked.append((theirs["note"], theirs["author"], mine)), choice)[1])
        return box

    def typed(box, text):
        box.note.setPlainText(text)
        box.note.document().setModified(True)

    # nobody else touched it: saved as before, with no question
    box = open_box("back")
    typed(box, "likes roses and lilies")
    box.accept()
    assert notes.viewer_note(db, "7001")["note"] == "likes roses and lilies" and asked == [] and box.result() == 1
    # a helper saves from the phone while the box is open: nothing is written until the person chooses
    box = open_box("back")
    time.sleep(0.02)
    notes.save_viewer_note(db, "7001", "birthday 3 May", "Leo")
    typed(box, "likes roses, lilies and tulips")
    box.accept()
    assert asked == [("birthday 3 May", "Leo", "likes roses, lilies and tulips")]             # both were shown
    assert notes.viewer_note(db, "7001")["note"] == "birthday 3 May" and box.result() == 0        # go back: still open, theirs untouched
    assert box.note.toPlainText() == "likes roses, lilies and tulips"
    # keep theirs: the window closes and the helper's note stays
    box = open_box("theirs")
    time.sleep(0.02)
    notes.save_viewer_note(db, "7001", "birthday 4 May", "Leo")
    typed(box, "mine")
    box.accept()
    assert notes.viewer_note(db, "7001") | {"ts": 0} == {"note": "birthday 4 May", "ts": 0, "author": "Leo", "cleared": False}
    assert box.result() == 1
    # keep mine: saved, and theirs is still in the history
    box = open_box("mine")
    time.sleep(0.02)
    notes.save_viewer_note(db, "7001", "birthday 5 May", "Leo")
    typed(box, "birthday 5 May, likes roses")
    box.accept()
    got = notes.viewer_note(db, "7001")
    assert got["note"] == "birthday 5 May, likes roses" and got["author"] == "Owner" and box.result() == 1
    assert "birthday 5 May" in [h["note"] for h in notes.viewer_history(db, "7001")]
    # an untouched box never writes, and the same text as theirs is no conflict
    n_asked = len(asked)
    box = open_box("back")
    notes.save_viewer_note(db, "7001", "changed again", "Leo")
    box.accept()
    assert notes.viewer_note(db, "7001")["note"] == "changed again" and len(asked) == n_asked
    # the window that shows both: plain text, three choices, closing it means "go back"
    win = hosttools.NoteConflict({"note": "<b>theirs</b>", "author": "Leo", "ts": 1.0}, "mine", page)
    boxes = win.findChildren(QPlainTextEdit)
    assert [b.toPlainText() for b in boxes] == ["<b>theirs</b>", "mine"] and all(b.isReadOnly() for b in boxes)
    assert win.choice == "back" and [b.text() for b in win.findChildren(QPushButton)] == ["Go back", "Keep theirs", "Keep mine"]
    next(b for b in win.findChildren(QPushButton) if b.text() == "Keep mine").click()
    assert win.choice == "mine"
    page.deleteLater()
    app.processEvents()
    db.close()


def test_a_save_that_must_match_refuses_a_note_that_moved_and_writes_nothing(tmp_path):
    db = Database(tmp_path / "a.sqlite3")
    first = notes.save_viewer_note(db, "7001", "one", "Owner")["note"]
    time.sleep(0.02)                                                           # two saves are told apart by their time
    notes.save_viewer_note(db, "7001", "two", "Leo")
    out = notes.save_viewer_note(db, "7001", "three", "Owner", base=first["ts"], must_match=True)
    assert out["ok"] is False and out["conflict"] is True and out["note"]["note"] == "two" and out["note"]["author"] == "Leo"
    assert notes.viewer_note(db, "7001")["note"] == "two" and len(notes.viewer_history(db, "7001")) == 2
    ok = notes.save_viewer_note(db, "7001", "three", "Owner", base=out["note"]["ts"], must_match=True)
    assert ok["ok"] and notes.viewer_note(db, "7001")["note"] == "three"
    db.close()


def test_the_handover_box_is_two_lines_when_empty_and_grows_with_its_note(tmp_path):
    pytest.importorskip("PySide6.QtWidgets")
    from PySide6.QtWidgets import QApplication

    from tthostkit.settings import Settings
    from tthostkit.ui import team as ui_team

    app = QApplication.instance() or QApplication([])
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data")})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    aid = db.add_account("nova.demo")

    class Engine:
        companion = None

    class Win:
        def __init__(self):
            self.engine, self.settings = Engine(), s
            self.engine.db, self.engine.dp = db, dp

        def toast(self, *_a):
            pass

    hand = ui_team.HandoverNote(Win(), aid)
    hand.resize(700, 400)
    hand.show()
    app.processEvents()
    line = hand.text.fontMetrics().lineSpacing()
    empty = hand.text.height()
    assert empty == hand.box_height(0) == hand.box_height(2) and empty < 3 * line + 20     # two lines, not a tall empty box
    hand.text.setPlainText("one\ntwo\nthree\nfour\nfive")
    app.processEvents()
    assert hand.text.height() == hand.box_height(5) == empty + 3 * line                    # it grew by the lines added
    hand.text.setPlainText("\n".join(str(n) for n in range(40)))
    app.processEvents()
    assert hand.text.height() == hand.box_height(hand.LINES_MOST)                          # and stops: a long note scrolls inside
    hand.text.setPlainText("")
    app.processEvents()
    assert hand.text.height() == empty
    hand.close()
    hand.deleteLater()
    db.close()
