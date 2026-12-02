"""Lives are noticed sooner: checks run more often near an account's usual time, one failed look is tried
again at once, and the quicker defaults reach a PC that already has a settings file."""
from __future__ import annotations

import json
import time

from tthostkit import logic
from tthostkit.settings import DEFAULT_CHANGES, DEFAULTS_KEY, Settings
from tthostkit.settings_schema import FIELDS, HELP

DAY = 86400.0


def test_near_the_usual_time_needs_two_days_and_a_close_time_of_day():
    now = 2_000_000_000.0
    usual = [now - DAY + 600, now - 3 * DAY - 900, now - 9 * DAY + 300]      # about this time of day, three days
    assert logic.near_usual_start(usual, now)
    assert logic.near_usual_start(usual, now - 1500)                          # half an hour before the usual time
    assert logic.near_usual_start(usual, now + 3000)                          # and for an hour after it
    assert not logic.near_usual_start(usual, now + 4 * 3600)                  # four hours later is another time of day
    assert not logic.near_usual_start(usual[:1], now)                         # once is not "usually"
    assert not logic.near_usual_start([now - DAY + 600, now - DAY + 700], now)   # twice on one day is one day
    assert not logic.near_usual_start([now - 40 * DAY, now - 41 * DAY], now)  # too long ago to say anything about today
    assert not logic.near_usual_start([], now) and not logic.near_usual_start(None, now)
    assert not logic.near_usual_start(["x", None], now)
    late = [now - DAY - 6 * 3600, now - 2 * DAY - 6 * 3600]
    assert not logic.near_usual_start(late, now) and logic.near_usual_start(late, now - 6 * 3600)


def test_the_interval_is_halved_near_the_usual_time_but_never_under_the_floor():
    assert logic.live_check_interval(120, False) == 120
    assert logic.live_check_interval(120, True) == 60
    assert logic.live_check_interval(60, True) == 30
    assert logic.live_check_interval(40, True) == 30                           # the floor
    assert logic.live_check_interval(20, True) == 20                           # never slower than what was set


def test_the_new_setting_and_the_quicker_defaults():
    f = FIELDS["monitor.live_fast_near_usual"]
    assert f.type == "bool" and f.default is True and f.per_account
    assert 0 < len(HELP["monitor.live_fast_near_usual"]) <= 140
    assert FIELDS["monitor.live_interval"].default == 60 and FIELDS["monitor.backoff_max"].default == 600
    assert FIELDS["network.offline_retry"].default == 20


def test_a_settings_file_from_before_gets_the_quicker_defaults_once(tmp_path):
    f = tmp_path / "settings.json"
    f.write_text(json.dumps({"monitor.live_interval": 120, "monitor.backoff_max": 1800, "network.offline_retry": 60,
                             "notify.ntfy_topic": "tthostkit-test"}), encoding="utf-8")
    s = Settings(f)
    assert s.get("monitor.live_interval") == 60                                # still the old default: moved to the new one
    assert s.get("monitor.backoff_max") == 1800                                # the person chose this: left alone
    assert s.get("network.offline_retry") == 20
    saved = json.loads(f.read_text(encoding="utf-8"))
    assert saved[DEFAULTS_KEY] == len(DEFAULT_CHANGES) and saved["monitor.live_interval"] == 60
    s.set("monitor.live_interval", 120)                                        # the person goes back to two minutes
    assert Settings(f).get("monitor.live_interval") == 120                     # and it is not changed a second time


def test_a_new_settings_file_starts_with_the_defaults_of_today(tmp_path):
    s = Settings(tmp_path / "new" / "settings.json")
    assert s.get("monitor.live_interval") == 60
    saved = json.loads((tmp_path / "new" / "settings.json").read_text(encoding="utf-8"))
    assert saved[DEFAULTS_KEY] == len(DEFAULT_CHANGES)
    s.set("monitor.live_interval", 120)
    assert Settings(tmp_path / "new" / "settings.json").get("monitor.live_interval") == 120


def test_the_engine_reads_the_usual_times_from_the_lives_it_has_seen(tmp_path):
    from tthostkit.db import Database
    from tthostkit.engine_checks import AccountWorker, ChecksMixin

    class Eng(ChecksMixin):
        pass
    eng = Eng.__new__(Eng)
    eng.db = Database(tmp_path / "t.sqlite3")
    aid = eng.db.add_account("nova.demo")
    now = time.time()
    for days in (1, 2, 5, 60):
        eng.db.x("INSERT INTO live_sessions(account_id, started_ts) VALUES(?, ?)", (aid, now - days * DAY + 300))
    w = AccountWorker(aid)
    try:
        starts = eng._usual_starts(w)
        assert len(starts) == 3 and logic.near_usual_start(starts, now)        # the one from two months ago is not read
        eng.db.x("DELETE FROM live_sessions")
        assert len(eng._usual_starts(w)) == 3                                  # read once an hour, not at every check
    finally:
        w.loop.close()
