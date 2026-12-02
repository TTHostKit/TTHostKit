"""The live tools: the go-live checklist and weekly plan, voice alerts, the giveaway picker, chat polls,
clips with captions, and the co-pilot's panels. Fictional people only."""
from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tthostkit import clips, games, overlay, schedule, voice  # noqa: E402
from tthostkit.db import Database  # noqa: E402

BS = chr(92)


def u(i: int, name: str = "", handle: str = "") -> dict:
    return {"id": str(1000 + i), "handle": handle or f"viewer{i}.demo", "nickname": name or f"Viewer {i}"}


def at(y: int, mo: int, d: int, h: int = 0, mi: int = 0) -> float:
    return time.mktime((y, mo, d, h, mi, 0, 0, 0, -1))


@pytest.fixture
def db(tmp_path):
    d = Database(tmp_path / "t.sqlite3")
    yield d
    d.close()


# ---- schedule: the checklist -----------------------------------------------------------------------
def test_a_new_plan_has_the_standard_checklist_and_no_slots():
    p = schedule.new_plan()
    assert [it["text"] for it in p["items"]] == schedule.DEFAULT_CHECKLIST
    assert len({it["id"] for it in p["items"]}) == len(p["items"]) and p["slots"] == []
    assert any("Do Not Disturb" in t for t in schedule.DEFAULT_CHECKLIST)


def test_checklist_lines_can_be_added_removed_renamed_and_reordered():
    p = schedule.new_plan()
    first, second = p["items"][0]["id"], p["items"][1]["id"]
    new = schedule.add_item(p, "  Ring   light on ")
    assert p["items"][-1] == {"id": new, "text": "Ring light on"}
    assert schedule.add_item(p, "   ") is None
    assert schedule.move_item(p, first, -1) is False                      # already at the top
    assert schedule.move_item(p, second, -1) and p["items"][0]["id"] == second
    assert schedule.move_item(p, new, 1) is False                         # already at the bottom
    assert schedule.rename_item(p, new, "Ring light at full") and p["items"][-1]["text"] == "Ring light at full"
    assert schedule.remove_item(p, new) and not schedule.remove_item(p, new)
    for i in range(schedule.MAX_ITEMS):
        schedule.add_item(p, f"line {i}")
    assert len(p["items"]) == schedule.MAX_ITEMS


def test_ticks_stay_through_a_live_and_clear_when_it_is_over():
    ticks = schedule.set_tick({"ids": [], "live": None}, "a", True)
    ticks, changed = schedule.roll_ticks(ticks, False, None)
    assert ticks["ids"] == ["a"] and not changed                           # before the live: kept
    ticks, changed = schedule.roll_ticks(ticks, True, 5000.0)
    assert ticks == {"ids": ["a"], "live": 5000.0} and changed             # the live starts: they belong to it
    ticks, changed = schedule.roll_ticks(ticks, True, 5000.0)
    assert ticks["ids"] == ["a"] and not changed                           # still the same live
    ticks, changed = schedule.roll_ticks(ticks, False, None)
    assert ticks == {"ids": [], "live": None} and changed                  # over: ready for the next one
    # a live that ended unseen and another that began: the old ticks are spent
    ticks, _ = schedule.roll_ticks({"ids": ["a"], "live": 5000.0}, True, 9000.0)
    assert ticks == {"ids": [], "live": 9000.0}
    assert schedule.roll_ticks("rubbish", False, None)[0] == {"ids": [], "live": None}


def test_plan_and_ticks_are_stored_per_account(db):
    a, b = db.add_account("nova.demo"), db.add_account("kiran.demo")
    p = schedule.load(db, a)
    assert [it["text"] for it in p["items"]] == schedule.DEFAULT_CHECKLIST
    schedule.add_item(p, "Tripod is level")
    schedule.add_slot(p, 4, "19:00", 90, "Q&A")
    schedule.save(db, a, p)
    again = schedule.load(db, a)
    assert again["items"][-1]["text"] == "Tripod is level" and again["slots"][0]["time"] == "19:00"
    assert schedule.load(db, b)["slots"] == []
    acc = db.account(a)
    t = schedule.save_tick(db, acc, p["items"][0]["id"], True)
    assert schedule.progress(again, t) == (1, len(again["items"]))
    assert schedule.load_ticks(db, db.account(b))["ids"] == []
    db.update_account(a, is_live=1, live_since=1234.0)
    assert schedule.load_ticks(db, db.account(a))["live"] == 1234.0
    db.update_account(a, is_live=0)
    assert schedule.load_ticks(db, db.account(a)) == {"ids": [], "live": None}


def test_a_damaged_plan_is_tidied_not_trusted():
    p = schedule.tidy({"items": [{"text": "ok"}, {"text": ""}, "x", {"id": "k", "text": "y" * 500}],
                       "slots": [{"weekday": 9, "time": "10:00"}, {"weekday": 1, "time": "25:00"}, {"weekday": "2", "time": "7:5", "minutes": 99999}]})
    assert [it["text"] for it in p["items"]] == ["ok", "y" * schedule.MAX_TEXT]
    assert p["slots"] == [{"id": p["slots"][0]["id"], "weekday": 2, "time": "07:05", "minutes": 1440, "note": ""}]
    assert schedule.tidy(None) == {"items": [], "slots": []}


# ---- schedule: the weekly plan ----------------------------------------------------------------------
def test_next_and_last_slot():
    p = {"items": [], "slots": []}
    assert schedule.next_slot(p, at(2026, 6, 10, 12)) is None and schedule.last_slot(p, at(2026, 6, 10, 12)) is None
    assert schedule.add_slot(p, 4, "19:00", 60)           # Friday
    assert schedule.add_slot(p, 0, "08:30", 30)           # Monday
    assert schedule.add_slot(p, 4, "19:00") is None       # already there
    assert schedule.add_slot(p, 4, "24:00") is None
    now = at(2026, 6, 10, 12)                             # a Wednesday
    assert time.localtime(now).tm_wday == 2
    start, slot = schedule.next_slot(p, now)
    assert start == at(2026, 6, 12, 19) and slot["weekday"] == 4
    start, slot = schedule.last_slot(p, now)
    assert start == at(2026, 6, 8, 8, 30) and slot["weekday"] == 0
    # exactly at a slot's start it is the last slot, and the next is the one after
    assert schedule.last_slot(p, at(2026, 6, 12, 19))[0] == at(2026, 6, 12, 19)
    assert schedule.next_slot(p, at(2026, 6, 12, 19))[0] == at(2026, 6, 15, 8, 30)


def test_whether_the_last_planned_slot_happened():
    p = {"items": [], "slots": []}
    schedule.add_slot(p, 4, "19:00", 60)
    start = at(2026, 6, 12, 19)
    after = at(2026, 6, 13, 10)
    assert schedule.last_slot_report(p, [], after)["state"] == "missed"
    assert schedule.last_slot_report(p, [], start + 600)["state"] == "running"
    rep = schedule.last_slot_report(p, [(start - 900, start + 3000)], after)       # went live 15 minutes early
    assert rep["state"] == "happened" and rep["live"][0] == start - 900
    assert schedule.last_slot_report(p, [(start + 1800, start + 5000)], after)["state"] == "happened"   # half an hour late
    assert schedule.last_slot_report(p, [(start - 7200, start - 3600)], after)["state"] == "missed"     # over before it
    assert schedule.last_slot_report(p, [(start + 4000, start + 9000)], after)["state"] == "missed"     # after the slot ended
    assert schedule.last_slot_report({"items": [], "slots": []}, [], after) is None


def test_live_spans_come_from_connected_lives_and_from_activity(db):
    a = db.add_account("nova.demo")
    sid = db.start_session(a, "r1", "t")
    db.x("UPDATE live_sessions SET started_ts=?, ended_ts=? WHERE id=?", (1000.0, 2000.0, sid))
    db.x("INSERT INTO events(ts, account_id, handle, kind, title) VALUES(?,?,?,?,?)", (5000.0, a, "nova.demo", "live_start", "x"))
    db.x("INSERT INTO events(ts, account_id, handle, kind, title) VALUES(?,?,?,?,?)", (6000.0, a, "nova.demo", "live_end", "x"))
    assert schedule.live_spans(db, a, 0) == [(1000.0, 2000.0), (5000.0, 6000.0)]


def test_reminder_is_due_once_inside_the_lead_time():
    p = {"items": [], "slots": []}
    schedule.add_slot(p, 4, "19:00", 60, "Q&A")
    start = at(2026, 6, 12, 19)
    assert schedule.due_reminder(p, start - 3600, 15) is None
    assert schedule.due_reminder(p, start - 600, 15)[0] == start
    assert schedule.due_reminder(p, start - 600, 15, already=start) is None        # told already
    assert schedule.due_reminder(p, start - 600, 0) is None                        # reminders off
    assert schedule.due_reminder(p, start + 1, 15) is None                         # it has started
    title, body = schedule.reminder_text("Nova", start, p["slots"][0], start - 600, 3, 9)
    assert title == "Nova goes live in 10 minutes" and "19:00" in body and "Q&A" in body and "3 of 9" in body


def test_check_reminders_alerts_once_and_not_while_live(db):
    a = db.add_account("nova.demo")
    p = schedule.load(db, a)
    schedule.add_slot(p, 4, "19:00", 60)
    schedule.save(db, a, p)
    start = at(2026, 6, 12, 19)
    sent = []

    class Eng:
        settings = {"schedule.remind_minutes": 15}

        def __init__(self):
            self.db = db

        @staticmethod
        def who(acc):
            return acc["handle"]

        def emit_event(self, kind, title, body, acc, **k):
            sent.append((kind, title, acc["id"]))
    eng = Eng()
    assert schedule.check_reminders(eng, start - 3600) == 0
    assert schedule.check_reminders(eng, start - 600) == 1
    assert schedule.check_reminders(eng, start - 300) == 0
    assert sent == [("live_reminder", "nova.demo goes live in 10 minutes", a)]
    db.update_account(a, is_live=1, live_since=start + 7 * 86400 - 1200)
    assert schedule.check_reminders(eng, start + 7 * 86400 - 600) == 0             # already live: no need to say so


def test_when_text_reads_naturally():
    now = at(2026, 6, 10, 12)
    assert schedule.when_text(at(2026, 6, 10, 19), now) == "today at 19:00"
    assert schedule.when_text(at(2026, 6, 11, 8, 5), now) == "tomorrow at 08:05"
    assert schedule.when_text(at(2026, 6, 9, 8), now) == "yesterday at 08:00"
    assert schedule.when_text(at(2026, 6, 12, 19), now) == "Friday 12 June at 19:00"
    assert schedule.slot_text({"weekday": 4, "time": "19:00", "minutes": 90}) == "Friday 19:00 for 1 h 30 min"


def test_best_time_says_not_enough_rather_than_guess():
    assert schedule.best_time([])["ok"] is False and "Not enough lives" in schedule.best_time([])["text"]
    t0 = at(2026, 6, 12, 19)

    def live(start, diamonds):
        return {"bin": 60, "series": [{"t": start + i * 60, "comments": 5, "diamonds": diamonds, "viewers": 40} for i in range(30)]}
    two = [live(t0, 10), live(t0 + 86400, 10)]
    assert schedule.best_time(two)["ok"] is False
    short = [{"bin": 60, "series": [{"t": t0 + k * 86400, "comments": 1, "diamonds": 1, "viewers": 1}]} for k in range(3)]
    assert schedule.best_time(short)["ok"] is False                                 # three lives, but no hour with ten minutes
    res = schedule.best_time([live(t0, 100), live(t0 + 86400, 5), live(t0 + 2 * 86400, 5)])
    assert res["ok"] and (res["weekday"], res["hour"]) == (4, 19) and "Friday at 19:00" in res["text"] and res["lives"] == 3


def test_the_reminder_is_an_alert_kind_with_a_lead_time_setting():
    from tthostkit import settings_schema as ss
    assert "live_reminder" in dict(ss.EVENT_KINDS) and "live_reminder" in ss.EVENT_HELP
    assert ss.FIELDS["notify.ev.live_reminder.toast"].default is True
    assert ss.FIELDS["schedule.remind_minutes"].default == 15
    for k, f in ss.FIELDS.items():
        if k.startswith(("voice.", "schedule.")):
            assert f.help and len(f.help) <= 140, k
    assert ss.FIELDS["voice.enabled"].default is False
    assert ss.FIELDS["voice.follower"].default == "off" and ss.FIELDS["voice.question"].default == "off"


# ---- voice ----------------------------------------------------------------------------------------
def test_names_are_read_as_written_without_emoji_or_control_characters():
    assert voice.clean_spoken("Maya 🌸✨") == "Maya"
    assert voice.clean_spoken("  ma" + chr(0) + "ya" + chr(0x202E) + "\t\n x ") == "maya x"
    assert voice.clean_spoken("★彡 Léa-Marie 彡★") == "彡 Léa Marie 彡"
    assert voice.clean_spoken("علي") == "علي" and voice.clean_spoken("हिन्दी") == "हिन्दी"      # marks that letters need are kept
    assert voice.clean_spoken("👍🏽") == "" and voice.clean_spoken("1️⃣") == "1"
    assert voice.clean_spoken("a" * 80) == "a" * voice.NAME_LIMIT
    assert voice.clean_spoken("Alexandra Maria Josephine Smith") == "Alexandra Maria"
    assert voice.spoken_name({"nickname": "🔥🔥", "handle": "leo.demo"}) == "leo demo"
    assert voice.spoken_name({"nickname": "💎"}) == "Someone" and voice.spoken_name(None) == "Someone"


def test_the_lines_that_are_spoken():
    assert voice.gift_line(u(1, "Maya"), "Lion") == "Maya sent a Lion"
    assert voice.gift_line(u(1, "Maya"), "Ice Cream Cone 🍦") == "Maya sent an Ice Cream Cone"
    assert voice.gift_line(u(1, "Maya"), "Rose", 5) == "Maya sent 5 Rose"
    assert voice.gift_line(u(1, "Maya"), "") == "Maya sent a gift"
    assert voice.supporter_line(u(1, "Maya")) == "Maya is here"
    assert voice.follower_line(u(1, "Maya")) == "Maya followed"
    assert voice.question_line(u(1, "Maya"), "where are you from? 😀") == "Maya asks: where are you from"
    assert voice.question_line(u(1, "Maya"), "???") == ""


def test_decide_follows_the_settings_the_threshold_the_host_and_the_erased_list():
    r = voice.Rules(gift_min=100)
    gift = {"user": u(1, "Maya"), "gift": "Lion", "count": 1, "diamonds": 500}
    assert voice.decide(r, "gift", gift) == ("gift", "speak", "Maya sent a Lion")
    assert voice.decide(r, "gift", {**gift, "diamonds": 99}) is None
    assert voice.decide(r, "gift", {**gift, "diamonds": 100}) is not None                    # at the threshold counts
    assert voice.decide(r, "vip_join", {"user": u(1, "Maya")}) == ("supporter", "speak", "Maya is here")
    assert voice.decide(r, "follow", {"user": u(1, "Maya")}) is None                         # off by default
    assert voice.decide(r, "question", {"user": u(1, "Maya"), "text": "hi?"}) is None        # off by default
    assert voice.decide(r, "comment", {"user": u(1, "Maya")}) is None
    on = voice.Rules(follower="sound", question="speak")
    assert voice.decide(on, "follow", {"user": u(1, "Maya")})[:2] == ("follower", "sound")
    assert voice.decide(on, "question", {"user": u(1, "Maya"), "text": "what song?"})[2] == "Maya asks: what song"
    assert voice.decide(r, "gift", {**gift, "user": u(9, "Host", "nova.demo")}, host="@Nova.Demo") is None
    assert voice.decide(r, "gift", gift, kept_out=lambda uid, h: uid == "1001") is None      # erased: never named

    def broken(_uid, _h):
        raise RuntimeError("no database")
    assert voice.decide(r, "gift", gift, kept_out=broken) is None                            # in doubt, silence
    assert voice.Rules(gift="nonsense").mode("gift") == "off"


def test_queue_drops_the_oldest_keeps_a_gap_and_never_overlaps():
    q = voice.SpeechQueue(cap=3, gap=2.0, max_wait=20)
    for i in range(10):
        q.push(f"line {i}", 100.0)
    assert len(q) == 3 and q.dropped == 7                         # a storm: only the newest three wait
    assert q.take(100.0) == "line 7"
    assert q.take(100.5) is None                                  # one at a time
    q.done(103.0)
    assert q.take(104.0) is None and round(q.wait(104.0), 1) == 1.0   # the pause after a line
    assert q.take(105.0) == "line 8"
    q.done(106.0)
    assert q.take(140.0) is None and q.dropped == 8               # line 9 waited too long: no longer news
    q.push("same", 200.0)
    q.push("same", 200.0)
    q.push("  ", 200.0)
    assert len(q) == 1
    q.clear()
    assert len(q) == 0 and q.wait(300.0) == 0.0


def test_announcer_speaks_sounds_mutes_and_falls_back(tmp_path):
    from tthostkit.settings import Settings
    s = Settings(tmp_path / "settings.json")
    said, played = [], []
    a = voice.Announcer(s, kept_out=lambda uid, h: uid == "1002", host="nova.demo", say=said.append, sound=played.append)
    gift = {"user": u(1, "Maya"), "gift": "Lion", "count": 1, "diamonds": 500}
    assert a.handle("gift", gift) is None and not said             # off until switched on
    s.set("voice.enabled", True)
    assert a.handle("gift", gift) == ("gift", "speak", "Maya sent a Lion") and said == ["Maya sent a Lion"]
    assert a.handle("gift", {**gift, "user": u(2, "Erased")}) is None and len(said) == 1
    s.set("voice.muted", True)
    assert a.handle("gift", gift) is None and len(said) == 1
    s.set_many({"voice.muted": False, "voice.gift": "sound"})
    assert a.handle("gift", gift, now=10.0)[1] == "sound" and played == ["gift"]
    a.handle("gift", gift, now=10.2)
    assert played == ["gift"]                                      # a burst of gifts is one sound
    a.handle("gift", gift, now=20.0)
    assert played == ["gift", "gift"]
    # no voice on this computer: the sound stands in for the spoken line
    s.set("voice.supporter", "speak")
    b = voice.Announcer(s, say=lambda _line: False, sound=played.append)
    assert b.handle("vip_join", {"user": u(1, "Maya")}, now=50.0)[1] == "sound" and played[-1] == "supporter"


def test_speaker_degrades_with_a_clear_message_when_there_is_no_voice(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from PySide6 import QtTextToSpeech
    from tthostkit.settings import Settings
    s = Settings(tmp_path / "settings.json")
    monkeypatch.setattr(QtTextToSpeech.QTextToSpeech, "availableEngines", staticmethod(lambda: ["mock"]))
    sp = voice.Speaker(s, app)
    ok, why = sp.available()
    assert ok is False and why == voice.NO_VOICE and sp.voices() == []
    assert sp.say("Maya sent a Lion") is False and len(sp.queue) == 0
    sp.hush()
    sp.deleteLater()


# ---- giveaway ---------------------------------------------------------------------------------------
def room() -> list[dict]:
    ev = []
    t = 1000.0
    for i, text in ((1, "WIN!"), (1, "win win"), (2, "winner"), (3, "i want to Win please"), (4, "hello"), (9, "win")):
        ev.append({"t": "comment", "ts": t, "user": u(i, handle="nova.demo" if i == 9 else ""), "text": text})
        t += 1
    ev.append({"t": "gift", "ts": t, "user": u(3), "gift": "Rose", "count": 1, "diamonds": 1})
    ev.append({"t": "gift", "ts": t + 1, "user": u(4), "gift": "Lion", "count": 1, "diamonds": 500})
    ev.append({"t": "gift", "ts": t + 2, "user": u(4), "gift": "Rose", "count": 3, "diamonds": 3})
    ev.append({"t": "follow", "ts": t + 3, "user": u(5)})
    ev.append({"t": "join", "ts": t + 4, "user": u(6)})
    ev.append({"t": "comment", "ts": t + 5, "user": {}, "text": "win"})
    return ev


def ids(rows) -> list[str]:
    return sorted(r["id"] for r in rows)


def test_keyword_matches_whole_words_only():
    assert games.has_phrase("WIN!", "win") and games.has_phrase("i want to Win please", "win")
    assert not games.has_phrase("winner", "win") and not games.has_phrase("11", "1")
    assert games.has_phrase("pick me, PLEASE!!", "pick me") and not games.has_phrase("pick", "pick me")
    assert not games.has_phrase("anything", "") and not games.has_phrase("", "win")


def test_entrants_by_each_rule_and_their_combinations():
    ev = room()
    assert ids(games.entrants(ev, games.make_rule("win"), host="nova.demo")) == ["1001", "1003"]      # the host is never in
    assert ids(games.entrants(ev, games.make_rule(gifted=True))) == ["1003", "1004"]
    assert ids(games.entrants(ev, games.make_rule(min_diamonds=100))) == ["1004"]                    # a diamond floor implies a gift
    assert ids(games.entrants(ev, games.make_rule(followed=True))) == ["1005"]
    assert ids(games.entrants(ev, games.make_rule("win", gifted=True), host="nova.demo")) == ["1003"]
    assert ids(games.entrants(ev, games.make_rule("win", gifted=True, match="any"), host="nova.demo")) == ["1001", "1003", "1004"]
    assert ids(games.entrants(ev, games.make_rule(), host="nova.demo")) == ["1001", "1002", "1003", "1004", "1005"]   # joining alone is not taking part
    assert ids(games.entrants(ev, games.make_rule("win"), host="nova.demo", exclude=["1001"])) == ["1003"]
    assert ids(games.entrants(ev, games.make_rule("win"), host="nova.demo", exclude=["@Viewer3.Demo"])) == ["1001"]
    assert ids(games.entrants(ev, games.make_rule("win"), host="nova.demo", kept_out=lambda uid, h: uid == "1003")) == ["1001"]


def test_entries_one_each_or_one_per_action_with_a_cap():
    ev = room()
    one = {r["id"]: r["entries"] for r in games.entrants(ev, games.make_rule("win"), host="nova.demo")}
    assert one == {"1001": 1, "1003": 1}
    per = {r["id"]: r["entries"] for r in games.entrants(ev, games.make_rule("win", weight="entries"), host="nova.demo")}
    assert per == {"1001": 2, "1003": 1}
    capped = {r["id"]: r["entries"] for r in games.entrants(ev, games.make_rule("win", weight="entries", entry_cap=1), host="nova.demo")}
    assert capped == {"1001": 1, "1003": 1}
    gifts = {r["id"]: r["entries"] for r in games.entrants(ev, games.make_rule(gifted=True, weight="entries"))}
    assert gifts == {"1003": 1, "1004": 2}


def test_the_rule_in_plain_words():
    assert games.rule_text(games.make_rule("win")) == 'Everyone who commented "win": one entry each.'
    assert games.rule_text(games.make_rule("win", min_diamonds=1000, followed=True, match="any", weight="entries", entry_cap=5)) == \
        'Everyone who commented "win" or sent gifts worth at least 1,000 diamonds or followed during the live: one entry for each time, at most 5 each.'
    assert games.rule_text(games.make_rule()) == "Everyone who commented, sent a gift or followed during the live: one entry each."


class Fixed:
    """A stand-in for `secrets`: hands out the numbers it was given."""

    def __init__(self, *nums):
        self.nums, self.asked = list(nums), []

    def randbelow(self, n):
        self.asked.append(n)
        return self.nums.pop(0) % n


def test_the_draw_uses_secrets_and_is_weighted_by_entries_without_repeats():
    import secrets
    assert games.secrets is secrets
    rows = [{"id": "a", "entries": 1}, {"id": "b", "entries": 3}, {"id": "c", "entries": 1}]
    rng = Fixed(0)
    assert [w["id"] for w in games.pick(rows, 1, rng)] == ["a"] and rng.asked == [5]       # five tickets in all
    assert [w["id"] for w in games.pick(rows, 1, Fixed(1))] == ["b"]
    assert [w["id"] for w in games.pick(rows, 1, Fixed(3))] == ["b"]
    assert [w["id"] for w in games.pick(rows, 1, Fixed(4))] == ["c"]
    rng = Fixed(1, 1, 0)
    assert [w["id"] for w in games.pick(rows, 3, rng)] == ["b", "c", "a"] and rng.asked == [5, 2, 1]   # nobody twice
    assert len(games.pick(rows, 10)) == 3 and games.pick([], 1) == [] and games.pick(rows, 0) == []
    assert len(rows) == 3                                                                  # the list given is not changed


def test_the_real_draw_is_roughly_fair():
    rows = [{"id": "a", "entries": 1}, {"id": "b", "entries": 1}]
    wins = sum(games.pick(rows, 1)[0]["id"] == "a" for _ in range(2000))
    assert 800 < wins < 1200


def test_a_draw_is_logged_and_a_redraw_is_recorded_as_one(db):
    aid = db.add_account("nova.demo")
    ev = room()
    d1 = games.draw(ev, games.make_rule("win"), 1, host="nova.demo", live="the live on now", now=1700000000.0, rng=Fixed(0))
    assert d1["entrants"] == 2 and d1["entries"] == 2 and d1["redraw_of"] == "" and len(d1["winners"]) == 1
    games.add_to_log(db, aid, d1)
    out = games.previous_winners(games.load_log(db, aid))
    d2 = games.draw(ev, games.make_rule("win"), 1, host="nova.demo", exclude=out, redraw_of=d1["id"], now=1700000060.0)
    games.add_to_log(db, aid, d2)
    log = games.load_log(db, aid)
    assert [d["id"] for d in log] == [d1["id"], d2["id"]] and log[1]["redraw_of"] == d1["id"]
    assert d2["winners"][0]["id"] != d1["winners"][0]["id"] and d2["entrants"] == 1          # the first winner was left out
    text = games.draw_text(log[1])
    assert text.startswith("Re-draw on ") and 'Rule: Everyone who commented "win"' in text and "1 person entered" in text
    assert games.draw_text(log[0]).startswith("Draw on ") and "2 people entered" in games.draw_text(log[0])
    nobody = games.draw(ev, games.make_rule("no such word"), 1)
    assert nobody["winners"] == [] and "nobody" in games.draw_text(nobody)
    for i in range(games.LOG_KEEP + 5):
        games.add_to_log(db, aid, {"id": str(i), "winners": []})
    assert len(games.load_log(db, aid)) == games.LOG_KEEP


def test_an_erased_person_leaves_the_draw_log(db):
    aid = db.add_account("nova.demo")
    games.add_to_log(db, aid, {"id": "x", "ts": 1.0, "rule_text": "r", "entrants": 3, "entries": 3, "redraw_of": "",
                               "winners": [{"id": "1001", "handle": "viewer1.demo", "nickname": "Viewer 1"},
                                           {"id": "1002", "handle": "viewer2.demo", "nickname": "Viewer 2"}]})
    gone = lambda uid, h="": str(uid) == "1001"  # noqa: E731
    log = games.load_log(db, aid, gone)
    assert [w["id"] for w in log[0]["winners"]] == ["1002"] and log[0]["removed"] == 1
    stored = json.loads(db.one("SELECT value FROM meta WHERE key=?", (f"giveaway_log:{aid}",))["value"])
    assert "viewer1.demo" not in json.dumps(stored)                                       # gone from what is stored, not just hidden
    assert games.forget(db, lambda uid, h="": str(uid) == "1002") == 1
    assert games.load_log(db, aid)[0]["winners"] == []


# ---- polls ------------------------------------------------------------------------------------------
def test_options_as_typed():
    assert games.parse_options("1 = Pizza\n2: Burgers\n\n  tacos  \n1 = again\n") == [
        {"key": "1", "label": "Pizza"}, {"key": "2", "label": "Burgers"}, {"key": "tacos", "label": "tacos"}]
    assert len(games.parse_options("\n".join(str(i) for i in range(30)))) == games.MAX_OPTIONS
    assert games.parse_options("Team Red!! = Red side") == [{"key": "team red", "label": "Red side"}]
    assert games.parse_options("") == []


def test_what_the_host_says_out_loud():
    opts = games.parse_options("1 = Pizza\n2 = Burgers\ntacos")
    assert games.say_text("What shall we eat", opts) == "What shall we eat? Type 1 for Pizza, 2 for Burgers or tacos."
    assert games.say_text("", opts[:2]) == "Type 1 for Pizza or 2 for Burgers."
    assert games.say_text("Ready?", opts[:1]) == "Ready? Type 1 for Pizza."
    assert games.say_text("x", []) == ""


def vote(i: int, text: str, ts: float, handle: str = "") -> dict:
    return {"t": "comment", "ts": ts, "user": u(i, handle=handle), "text": text}


def test_poll_counts_one_vote_per_person_inside_the_window():
    opts = games.parse_options("1 = Pizza\n2 = Burgers\ntacos")
    p = games.Poll(opts, 60, "first", "Dinner", host="nova.demo", kept_out=lambda uid, h: uid == "1008", now=1000.0)
    assert p.feed(vote(1, "1", 1001))
    assert not p.feed(vote(1, "2", 1002))                       # first vote counts: the change is ignored
    assert p.feed(vote(2, "2!!", 1003)) and p.feed(vote(3, "TACOS please", 1004))
    assert not p.feed(vote(4, "11", 1005))                      # not the number 1
    assert not p.feed(vote(5, "1 or 2", 1006)) and p.ignored == 1   # names two options
    assert not p.feed(vote(6, "1", 999))                        # before it opened
    assert not p.feed(vote(6, "1", 1061))                       # after the window
    assert not p.feed(vote(7, "1", 1010, handle="nova.demo"))   # the host
    assert not p.feed(vote(8, "1", 1010))                       # erased
    assert not p.feed({"t": "gift", "ts": 1010, "user": u(9)})
    assert not p.feed({"t": "comment", "ts": 1010, "user": {}, "text": "1"})
    st = p.state(1030.0)
    assert [(o["key"], o["votes"]) for o in st["options"]] == [("1", 1), ("2", 1), ("tacos", 1)]
    assert st["total"] == 3 and st["open"] and st["remaining"] == 30.0 and st["tie"] and len(st["leaders"]) == 3
    assert p.feed(vote(10, "1", 1040))
    st = p.state(1061.0)
    assert not st["open"] and st["leaders"] == ["1"] and st["options"][0]["pct"] == 50.0
    assert p.result_text(1061.0) == "Pizza wins with 2 votes out of 4 (50 %)."


def test_poll_last_vote_counts_ending_early_and_empty_results():
    opts = games.parse_options("1 = Yes\n2 = No")
    p = games.Poll(opts, 60, "last", now=1000.0)
    assert p.result_text(1001.0) == "Nobody voted."
    assert p.state(1001.0)["leaders"] == [] and p.state(1001.0)["tie"] is False
    p.feed(vote(1, "1", 1001))
    assert p.feed(vote(1, "2", 1002)) and not p.feed(vote(1, "2", 1003))     # changed their mind once
    p.feed(vote(2, "1", 1004))
    assert p.result_text(1005.0) == "A tie between Yes and No, with 1 vote each out of 2."
    p.end(1010.0)
    assert not p.open(1011.0) and not p.feed(vote(3, "1", 1020))             # closed early: later votes do not count
    assert p.state(1011.0)["remaining"] == 0.0


def test_overlay_pages_for_the_poll_and_the_winner():
    assert {"poll", "winner"} <= set(overlay.PAGES)
    for name in overlay.PAGES:
        html = overlay.page_html(name)
        assert "function draw(s)" in html and "__ACCENT" not in html
    assert overlay.extra_state() == {"poll": None, "winner": None}
    opts = games.parse_options("1 = Pizza\n2 = Burgers")
    p = games.Poll(opts, 60, now=1000.0)
    p.feed(vote(1, "1", 1001))
    try:
        overlay.set_extra("poll", overlay.poll_view(p.state(1002.0)))
        overlay.set_extra("winner", overlay.winner_view(["  Maya  ", ""], 37))
        overlay.set_extra("other", {"x": 1})
        st = overlay.extra_state()
        assert st["poll"]["options"][0] == {"key": "1", "label": "Pizza", "votes": 1, "pct": 100.0, "lead": True}
        assert st["winner"] == {"names": ["Maya"], "entrants": 37} and "other" not in st
        srv = overlay.OverlayServer(0, lambda: {"goal": {}})
        assert srv.start()
        try:
            import urllib.request
            with urllib.request.urlopen(f"http://127.0.0.1:{srv.port}/api/state", timeout=5) as r:
                got = json.loads(r.read())
            assert got["winner"]["names"] == ["Maya"] and got["poll"]["total"] == 1 and "goal" in got
        finally:
            srv.stop()
    finally:
        overlay.set_extra("poll", None)
        overlay.set_extra("winner", None)
    assert overlay.winner_view([]) is None and overlay.poll_view(None) is None


# ---- clips with captions ------------------------------------------------------------------------------
def test_chat_text_is_made_safe_to_draw():
    assert clips.clean_text("hello 😀👍🏽 there ❤️") == "hello there"
    assert clips.clean_text("a\r\nb\tc" + chr(0) + chr(0x202E) + chr(0x200D)) == "a b c"
    assert clips.clean_text("hi 😀", keep_emoji=True) == "hi 😀"
    assert clips.clean_text("x" * 300).endswith("…") and len(clips.clean_text("x" * 300)) == 140
    assert clips.clean_text("علي 你好 हिन्दी é") == "علي 你好 हिन्दी é"
    assert clips.ass_escape("{" + BS + "an8}C:" + BS + "x\nnext") == "(/an8)C:/x next"
    assert clips.ass_time(0) == "0:00:00.00" and clips.ass_time(3725.678) == "1:02:05.68"


def chat() -> list[dict]:
    return [{"t": "comment", "ts": 99.0, "user": u(1, "Early"), "text": "before"},
            {"t": "comment", "ts": 100.5, "user": u(1, "Maya 🌸"), "text": "hello {" + BS + "b1} everyone"},
            {"t": "gift", "ts": 101.0, "user": {"id": "7", "handle": "leo.demo"}, "gift": "Lion", "count": 2, "diamonds": 1000},
            {"t": "comment", "ts": 102.0, "user": u(3, "Sam"), "text": "😀😀"},
            {"t": "comment", "ts": 103.0, "user": u(4, "Erased"), "text": "secret"},
            {"t": "follow", "ts": 103.5, "user": u(5)},
            {"t": "comment", "ts": 110.0, "user": u(6, "Late"), "text": "after"}]


def test_cues_are_the_chat_of_the_stretch_only():
    cs = clips.cues(chat(), 100.0, 110.0, hold=4.0, kept_out=lambda uid, h: uid == "1004")
    assert [(c["t0"], c["t1"], c["kind"], c["text"]) for c in cs] == [
        (0.5, 4.5, "comment", "Maya: hello {" + BS + "b1} everyone"), (1.0, 5.0, "gift", "@leo.demo sent Lion x2")]
    assert [c["text"] for c in clips.cues(chat(), 100.0, 110.0, gifts=False, kept_out=lambda uid, h: uid == "1004")] == \
        ["Maya: hello {" + BS + "b1} everyone"]
    assert clips.cues(chat(), 100.0, 101.2, hold=4.0)[-1]["t1"] == pytest.approx(1.2)        # never past the end of the clip
    assert any("😀" in c["text"] for c in clips.cues(chat(), 100.0, 110.0, keep_emoji=True))
    assert clips.cues([], 0, 10) == []


def test_no_more_than_the_chosen_number_of_lines_at_once():
    cs = [{"t0": float(i), "t1": float(i) + 10, "text": str(i), "kind": "comment"} for i in range(6)]
    out = clips.limit_lines(cs, 2)
    for t in [x / 2 for x in range(0, 40)]:
        assert sum(1 for c in out if c["t0"] <= t < c["t1"]) <= 2
    assert [c["t1"] for c in out][:4] == [2.0, 3.0, 4.0, 5.0] and cs[0]["t1"] == 10.0      # the input is not changed
    assert clips.limit_lines([{"t0": 0.0, "t1": 5.0, "text": "a", "kind": "comment"}, {"t0": 0.1, "t1": 5.0, "text": "b", "kind": "comment"}], 1) == \
        [{"t0": 0.1, "t1": 5.0, "text": "b", "kind": "comment"}]                             # a line cut to a blink is dropped


def test_captions_sit_inside_the_safe_zones():
    from tthostkit import cards
    left, top, right, bottom = cards.SAFE_9x16
    b, t, m = clips.style("bottom"), clips.style("top", "large", False), clips.style("middle", "small")
    assert b["align"] == 2 and b["margin_v"] >= bottom and b["margin_l"] >= left and b["margin_r"] >= right
    assert t["align"] == 8 and t["margin_v"] >= top and t["box"] is False and t["font_px"] > b["font_px"] > m["font_px"]
    assert m["align"] == 5 and clips.style("sideways", "huge")["position"] == "bottom"
    ass = clips.ass_text(clips.cues(chat(), 100.0, 110.0), b, "Test Font")
    assert "PlayResX: 1080" in ass and "PlayResY: 1920" in ass and "Style: Chat,Test Font,52," in ass
    line = [ln for ln in ass.splitlines() if "Maya" in ln][0]
    assert line == "Dialogue: 0,0:00:00.50,0:00:04.50,Chat,,0,0,0,,Maya: hello (/b1) everyone"   # a viewer cannot open a style tag
    gift = [ln for ln in ass.splitlines() if "Lion" in ln][0]
    assert "{" + BS + "c&H44B5F5&}@leo.demo sent Lion x2" in gift                              # gifts are highlighted
    assert ",3," in ass.split("Style: Chat")[1].splitlines()[0] and ",1," in clips.ass_text([], t).split("Style: Chat")[1].splitlines()[0]


def test_the_subtitle_path_is_escaped_for_the_filter_and_never_for_a_shell():
    p = "C:" + BS + "My clips" + BS + "it's [1], 100%; ok.ass"
    esc = clips.filter_path(p)
    assert esc == "C" + BS * 2 + ":/My clips/it" + BS * 3 + "'s " + BS + "[1" + BS + "]" + BS + ", 100%" + BS + "; ok.ass"
    args = clips.clip_args("ffmpeg", "in put.mp4", 12.3456, 30, p, "out put.mp4")
    assert isinstance(args, list) and args[0] == "ffmpeg" and args[-1] == "out put.mp4"
    assert args[args.index("-i") + 1] == "in put.mp4" and args[args.index("-ss") + 1] == "12.346" and args[args.index("-t") + 1] == "30.000"
    vf = args[args.index("-vf") + 1]
    assert vf.startswith("scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920") and f"subtitles=filename={esc}" in vf
    assert "subtitles" not in clips.clip_args("ffmpeg", "a.mp4", 0, 5, None, "b.mp4")[clips.clip_args("ffmpeg", "a.mp4", 0, 5, None, "b.mp4").index("-vf") + 1]
    assert args.index("-ss") < args.index("-i")                                               # captions count from the clip's start


def test_a_clip_never_overwrites_and_picks_the_right_recording(tmp_path):
    f = tmp_path / "clip.mp4"
    assert clips.free_path(f) == f
    f.write_bytes(b"x")
    assert clips.free_path(f) == tmp_path / "clip (2).mp4"
    (tmp_path / "clip (2).mp4").write_bytes(b"x")
    assert clips.free_path(f) == tmp_path / "clip (3).mp4"
    assert clips.clip_name("nova.demo", at(2026, 6, 12, 19), 3725) == "nova.demo_2026-06-12_01-02-05_captions.mp4"
    parts = [{"path": "a.mp4", "offset": 10.0, "duration": 100.0}, {"path": "b.mp4", "offset": 200.0, "duration": 50.0}]
    assert clips.pick_part(parts, 20, 50) == (parts[0], 20, 50, "")
    part, a, z, note = clips.pick_part(parts, 100, 150)
    assert (part["path"], a, z) == ("a.mp4", 100, 110.0) and "recording stops" in note
    assert clips.pick_part(parts, 150, 160) is None and clips.pick_part(parts, 5, 20) is None and clips.pick_part([], 0, 5) is None


def test_ffmpeg_without_the_subtitles_filter_is_detected(monkeypatch):
    class R:
        def __init__(self, out):
            self.stdout = out
    with_it = b" T.. scale  V->V  Scale.\n ... subtitles  V->V  Render text subtitles.\n"
    without = b" T.. scale  V->V  Scale.\n ... drawtext  V->V  Draw text.\n"
    monkeypatch.setattr(clips, "_FILTER_MEMO", {})
    monkeypatch.setattr(clips.subprocess, "run", lambda *a, **k: R(with_it))
    assert clips.has_subtitles_filter("ff-a") is True
    monkeypatch.setattr(clips.subprocess, "run", lambda *a, **k: R(without))
    assert clips.has_subtitles_filter("ff-a") is True and clips.has_subtitles_filter("ff-b") is False   # asked once per ffmpeg

    def missing(*a, **k):
        raise FileNotFoundError("ffmpeg")
    monkeypatch.setattr(clips.subprocess, "run", missing)
    assert clips.has_subtitles_filter("ff-c") is None
    assert "subtitles" in clips.NO_FILTER and "not what was said" in clips.NOT_SPEECH


def _ffmpeg() -> str | None:
    from tthostkit import paths
    ff = paths.find_ffmpeg("")
    try:
        return ff if clips.has_subtitles_filter(ff) else None
    except Exception:  # noqa: BLE001
        return None


def test_a_real_clip_with_awkward_paths_and_text(tmp_path):
    """The whole thing with the real ffmpeg: a folder and files with a quote, brackets, a comma, a semicolon,
    a percent sign, spaces and letters outside ASCII (and, on Windows, a drive colon); chat that tries to
    open a style tag. Skipped where ffmpeg (with the subtitles filter) is not installed."""
    ff = _ffmpeg()
    if not ff:
        pytest.skip("ffmpeg with the subtitles filter is not installed")
    folder = tmp_path / "It's [my] clips, 100% ünï 日本; ok"
    folder.mkdir()
    src = folder / "sörce 'a' [1].mp4"
    made = subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=10:duration=2",
                           "-f", "lavfi", "-i", "sine=frequency=440:duration=2", "-shortest", "-pix_fmt", "yuv420p", str(src)],
                          capture_output=True)
    if made.returncode != 0 or not src.exists():
        pytest.skip("this ffmpeg cannot make the test video")
    ev = [{"t": "comment", "ts": 100.2, "user": u(1, "Maya 🌸"), "text": "it's {" + BS + "an8} 100% [great], right; C:" + BS + "x 😀"},
          {"t": "gift", "ts": 100.6, "user": u(2, "Leo"), "gift": "Lion", "count": 2, "diamonds": 1000},
          {"t": "comment", "ts": 101.0, "user": u(3, "علي"), "text": "مرحبا 你好"}]
    cs = clips.limit_lines(clips.cues(ev, 100.0, 102.0), 3)
    seen: list[float] = []
    out, err = clips.run(ff, src, 0.0, 2.0, cs, clips.style("bottom", "large", True), folder / "out, 'clip' [1].mp4",
                         progress=seen.append, tmp_root=folder)
    assert err == "" and Path(out).is_file() and Path(out).stat().st_size > 1000
    assert seen and seen[-1] == 1.0 and all(0.0 <= f <= 1.0 for f in seen)
    probe = subprocess.run([ff, "-hide_banner", "-i", out], capture_output=True).stderr.decode("utf-8", "replace")
    assert "1080x1920" in probe                                                    # vertical 9:16
    again, err = clips.run(ff, src, 0.0, 2.0, cs, clips.style(), folder / "out, 'clip' [1].mp4", tmp_root=folder)
    assert err == "" and Path(again).name == "out, 'clip' [1] (2).mp4"             # never overwritten
    plain, err = clips.run(ff, src, 0.0, 1.0, [], clips.style(), folder / "no captions.mp4", tmp_root=folder)
    assert err == "" and Path(plain).is_file()                                     # a stretch with no chat still cuts
    left = sorted(p.name for p in folder.iterdir())
    assert not [n for n in left if ".part" in n or n.startswith("tthk_clip_")]     # nothing half-made is left behind
    job = clips.Job()
    job.cancel()
    assert clips.run(ff, src, 0.0, 2.0, cs, clips.style(), folder / "cancelled.mp4", job=job, tmp_root=folder) == ("", "cancelled")
    assert not (folder / "cancelled.mp4").exists() and not (folder / "cancelled.part.mp4").exists()
    bad, err = clips.run(ff, folder / "missing.mp4", 0.0, 1.0, [], clips.style(), folder / "bad.mp4", tmp_root=folder)
    assert bad == "" and err and not (folder / "bad.mp4").exists()


# ---- the co-pilot window ------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def cp_win(tmp_path_factory):
    from PySide6.QtCore import QObject, Signal
    from PySide6.QtWidgets import QApplication, QWidget
    app = QApplication.instance() or QApplication([])
    tmp = tmp_path_factory.mktemp("livetools")
    mp = pytest.MonkeyPatch()
    mp.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp / "settings"))
    from tthostkit import paths
    from tthostkit.settings import Settings
    from tthostkit.ui import theme
    s = Settings(tmp / "settings" / "settings.json")
    dp = paths.DataPaths(tmp / "data").ensure()
    d = Database(dp.db)
    d.add_account("nova.demo")
    theme.apply(app, "light")          # the co-pilot keeps its own dark look whatever the theme

    class Eng(QObject):
        live_event = Signal(str, str, object)

        def __init__(self):
            super().__init__()
            self.settings, self.db, self.dp = s, d, dp
            self.sessions, self.chat_buffers, self.overlay = {}, {}, None

        def acc_get(self, acc, key):
            return s.get(key, acc.get("overrides"))

    class Win(QWidget):
        def __init__(self):
            super().__init__()
            self.db, self.settings, self.engine = d, s, Eng()
            self.toasts = []

        def toast(self, *a):
            self.toasts.append(a)
    w = Win()
    yield w
    w.deleteLater()
    app.processEvents()
    d.close()
    mp.undo()


def test_copilot_panels_have_empty_states_and_can_be_chosen(cp_win):
    from PySide6.QtWidgets import QApplication
    from tthostkit.ui import copilot
    cp = copilot.CoPilotWindow(cp_win, "nova.demo")
    try:
        assert set(cp.panels) == {"alerts", "questions", "returning", "first"} == set(copilot.EMPTY)
        assert cp.minimumWidth() == copilot.MIN_W and cp.minimumHeight() == copilot.MIN_H
        cp.isVisible = lambda: True
        cp._render()
        for pn in cp.panels.values():
            assert pn.stack.currentWidget() is pn.hint and pn.hint.toolTip() and pn.hint.accessibleName()
        now = time.time()
        cp.feed({"t": "comment", "user": u(1, "Maya"), "text": "what song is this?", "ts": now})
        cp._render()
        assert cp.panels["questions"].stack.currentWidget() is cp.panels["questions"].list
        assert cp.panels["first"].list.count() == 1 and cp.panels["alerts"].stack.currentWidget() is cp.panels["alerts"].hint
        cp._toggle_panel("first", False)
        assert cp_win.settings.get("copilot.panels") == "alerts, questions, returning, goal"
        assert cp.panels["first"].isHidden() and "first" not in cp.lists and cp.none.isHidden()
        for k in ("alerts", "questions", "returning", "goal"):
            cp._toggle_panel(k, False)
        assert copilot.panels_shown(cp_win.settings) == [] and not cp.none.isHidden()    # "none" is not "all"
        cp._toggle_panel("questions", True)
        assert copilot.panels_shown(cp_win.settings) == ["questions"] and cp.none.isHidden()
        # every control can be reached and named
        for b in (cp.voice_btn, cp.menu_btn, *cp.tab_btns.values()):
            assert b.toolTip() and b.accessibleName()
        # a tool page can be as narrow as the window: a long entry in a drop-down must not widen it
        # (widths in pixels are not compared here: the test screen has no real fonts)
        from PySide6.QtWidgets import QComboBox, QSizePolicy
        cp.resize(copilot.MIN_W, copilot.MIN_H)
        for key in ("giveaway", "poll"):
            cp.show_tab(key)
            QApplication.processEvents()
            page = cp._tab_pages[key]
            assert cp.pages.currentWidget() is page and cp.tab_btns[key].isChecked()
            combos = page.findChildren(QComboBox)
            assert combos and all(c.sizePolicy().horizontalPolicy() == QSizePolicy.Ignored for c in combos), key
            for w in page.widget().findChildren(type(cp.voice_btn)):
                assert w.toolTip() and w.accessibleName(), w.text()
    finally:
        cp_win.settings.set("copilot.panels", "alerts, questions, returning, first, goal")
        cp.close()


def test_copilot_voice_button_mutes_and_events_reach_the_announcer(cp_win):
    from tthostkit.ui import copilot
    s = cp_win.settings
    s.set_many({"voice.enabled": True, "voice.muted": False, "voice.question": "speak", "voice.follower": "sound"})
    cp = copilot.CoPilotWindow(cp_win, "nova.demo")
    said, played = [], []
    cp.announcer._say, cp.announcer._sound = said.append, played.append
    try:
        now = time.time()
        cp.feed({"t": "gift", "user": u(1, "Maya"), "gift": "Lion", "count": 1, "diamonds": 500, "ts": now})
        cp.feed({"t": "gift", "user": u(2, "Leo"), "gift": "Rose", "count": 1, "diamonds": 1, "ts": now})        # under the threshold
        cp.feed({"t": "comment", "user": u(3, "Sam"), "text": "where are you from?", "ts": now})
        cp.feed({"t": "follow", "user": u(4, "Ana"), "ts": now})
        cp.feed({"t": "gift", "user": u(9, "Host", "nova.demo"), "gift": "Lion", "count": 1, "diamonds": 900, "ts": now})
        assert said == ["Maya sent a Lion", "Sam asks: where are you from"] and played == ["follower"]
        assert "mute" in cp.voice_btn.toolTip().lower()
        cp._voice_clicked()
        assert s.get("voice.muted") is True and "muted" in cp.voice_btn.toolTip()
        cp.feed({"t": "gift", "user": u(1, "Maya"), "gift": "Lion", "count": 1, "diamonds": 500, "ts": now + 1})
        assert len(said) == 2
        cp._voice_clicked()
        assert s.get("voice.muted") is False
    finally:
        s.set_many({"voice.enabled": False, "voice.muted": False, "voice.question": "off", "voice.follower": "off"})
        cp.close()


def test_copilot_poll_tab_counts_the_chat_and_says_it_cannot_post(cp_win):
    from PySide6.QtWidgets import QLabel
    from tthostkit.ui import copilot
    cp = copilot.CoPilotWindow(cp_win, "nova.demo")
    try:
        cp.show_tab("poll")
        pl = cp._tab_pages["poll"]
        pl.options.setPlainText("only one")
        assert not pl.start_btn.isEnabled()
        pl.question.setText("Dinner")
        pl.options.setPlainText("1 = Pizza\n2 = Burgers")
        assert pl.start_btn.isEnabled() and pl.say_setup.text() == "Say this out loud: Dinner? Type 1 for Pizza or 2 for Burgers."
        pl._start()
        now = time.time()
        for i, text in enumerate(["1", "1", "2", "hello"]):
            cp.feed({"t": "comment", "user": u(20 + i), "text": text, "ts": now + 0.01})
        assert pl.poll.state()["total"] == 3 and pl.bars.state["options"][0]["votes"] == 2
        pl._end()
        assert pl.outcome.text() == "Pizza wins with 2 votes out of 3 (67 %)." and not pl.outcome.isHidden()
        assert overlay.extra_state()["poll"] is None                                 # shown on the overlay only when asked
        pl._overlay()
        assert overlay.extra_state()["poll"]["total"] == 3
        cp.show_tab("giveaway")
        texts = " ".join(lb.text() for page in (pl, cp._tab_pages["giveaway"]) for lb in page.findChildren(QLabel))
        assert "cannot write in the chat" in texts and "Say this out loud" in texts
    finally:
        cp.close()
    assert overlay.extra_state()["poll"] is None                                     # closing the co-pilot clears the overlay


def test_an_erased_winner_leaves_the_last_draw_the_copilot_still_shows(cp_win):
    import types
    from tthostkit import erase
    from tthostkit.ui import copilot
    from tthostkit.ui import erase as ui_erase
    cp = copilot.CoPilotWindow(cp_win, "nova.demo")
    cp_win._copilot = cp
    cp_win.engine.accounts_changed = types.SimpleNamespace(emit=lambda: None)
    dp = cp_win.engine.dp

    def draw(*winners):
        return {"id": "d1", "ts": time.time(), "rule_text": "r", "entrants": 5, "entries": 5, "redraw_of": "", "live": "the live on now",
                "winners": [dict(w) for w in winners]}
    try:
        cp.show_tab("giveaway")
        gp = cp._tab_pages["giveaway"]
        # two winners, one of them erased: the other stays, on the page and on the overlay
        gp._show_draw(draw(u(1, "Maya"), u(2, "Leo")), "saved", "")
        gp._overlay()
        assert gp.win_lbl.text() == "Maya\nLeo" and overlay.extra_state()["winner"]["names"] == ["Maya", "Leo"]
        erase.erase(cp_win.db, dp, u(1, "Maya"))
        ui_erase.after_erase(cp_win, u(1, "Maya"))
        assert gp.win_lbl.text() == "Leo" and [w["id"] for w in gp.last["winners"]] == ["1002"]
        assert overlay.extra_state()["winner"]["names"] == ["Leo"] and "Maya" not in games.draw_text(gp.last)
        # the only winner erased (and not even put on the keep-out list): nothing of the draw is left to show or copy
        gp._show_draw(draw(u(3, "Sam")), "saved", "")
        gp._overlay()
        assert gp.win_lbl.text() == "Sam" and not gp.result.isHidden()
        erase.erase(cp_win.db, dp, u(3, "Sam"), remember=False)
        ui_erase.after_erase(cp_win, u(3, "Sam"))
        assert gp.last is None and gp.win_lbl.text() == "" and gp.result.isHidden() and overlay.extra_state()["winner"] is None
        # somebody else erased: the draw on show is left alone
        gp._show_draw(draw(u(4, "Ana")), "saved", "")
        erase.erase(cp_win.db, dp, u(5, "Zoe"))
        ui_erase.after_erase(cp_win, u(5, "Zoe"))
        assert gp.win_lbl.text() == "Ana" and gp.last["winners"][0]["id"] == "1004"
    finally:
        for i in (1, 3, 5):
            erase.allow_again(cp_win.db, u(i))
        cp_win._copilot = None
        cp.close()


def test_hooks_and_dialogs_open(cp_win):
    from PySide6.QtWidgets import QApplication
    from tthostkit.ui import livetools
    aid = cp_win.db.accounts()[0]["id"]
    dlg = livetools.ChecklistDialog(cp_win, aid)
    try:
        assert dlg.rows.count() == len(schedule.DEFAULT_CHECKLIST) and "0 of 9" in dlg.progress_lbl.text()
        first = dlg.plan["items"][0]["id"]
        dlg._tick(first, True)
        assert "1 of 9" in dlg.progress_lbl.text() and schedule.load_ticks(cp_win.db, cp_win.db.account(aid))["ids"] == [first]
        dlg.new_item.setText("Tripod is level")
        dlg._add_item()
        assert schedule.load(cp_win.db, aid)["items"][-1]["text"] == "Tripod is level"
        assert "Nothing planned yet" in dlg.next_lbl.text()
        dlg._add_slot()
        assert len(schedule.load(cp_win.db, aid)["slots"]) == 1 and dlg.next_lbl.text().startswith("Next: ")
        dlg._add_slot()
        assert len(dlg.plan["slots"]) == 1 and cp_win.toasts                         # the same slot twice is refused, and said
        deadline = time.time() + 10
        while dlg.best_lbl.text().startswith("Working") and time.time() < deadline:
            QApplication.processEvents()
            time.sleep(0.02)
        assert "Not enough lives yet" in dlg.best_lbl.text() and dlg.best_btn.isHidden()
    finally:
        dlg.close()
    b = livetools.checklist_button(cp_win, aid)
    assert b.toolTip() and b.accessibleName() == "Before you go live"

    class Panel:
        win, b, pos, parts = cp_win, {"start": 0}, 12.0, []
    assert livetools.clip_button(Panel()).isHidden()                                 # no recording: no button
    Panel.parts = [{"path": "x.mp4", "offset": 0, "duration": 10}]
    cb = livetools.clip_button(Panel())
    assert not cb.isHidden() and cb.toolTip()
    b0 = {"account_id": aid, "handle": "nova.demo", "start": time.time() - 3600, "end": time.time() - 1800, "logs": [], "recordings": [],
          "open": False, "key": "k", "title": ""}
    clip = livetools.ClipDialog(cp_win, b0, 60.0, None)
    try:
        assert clip._secs(clip.t0) == 60 and clip._secs(clip.t1) == 90
        assert "no recording" in clip.problem.text() and not clip.go.isEnabled()
        from PySide6.QtWidgets import QLabel
        assert any(lb.text() == clips.NOT_SPEECH for lb in clip.findChildren(QLabel))
    finally:
        clip.close()
