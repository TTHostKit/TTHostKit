"""The thank-you list, income by month and the TikTok Studio import. Names are made up; nothing touches the network.
No real TikTok Studio file was available: the files here are written by the tests in the shapes the reader is meant
to cope with, hostile ones included."""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import time
import zipfile
from pathlib import Path

import pytest

from tthostkit import companion, hostdata, hostintel, income, studio, thanks, views
from tthostkit.db import Database
from tthostkit.settings import Settings

DAY = 86400.0
TODAY = dt.date(2026, 12, 2)


def u(i: int, nick: str | None = None) -> dict:
    return {"id": str(100 + i), "handle": f"fan{i}.demo", "nickname": f"Fan {i}" if nick is None else nick}


def gift(who: dict, diamonds: int, ts: float, name: str = "Rose", count: int = 1) -> dict:
    return {"t": "gift", "user": who, "gift": name, "count": count, "diamonds": diamonds, "ts": ts}


def live(start: float, events: list[dict], key: str = "") -> dict:
    return {"start": start, "end": start + 3600, "key": key or f"k{int(start)}", "events": events}


# -- 1. the thank-you list ---------------------------------------------------------------------------------
def history_and_live():
    t = 1_700_000_000.0
    past = [live(t + i * DAY, ev) for i, ev in enumerate([
        [gift(u(1), 50, 1), gift(u(2), 500, 2), gift(u(5), 5, 3)],     # fan 2 gives here, then misses three lives
        [gift(u(1), 50, 1)],
        [gift(u(1), 50, 1), gift(u(3), 20, 2)],
        [gift(u(1), 50, 1), gift(u(3), 20, 2)],
    ])]
    now = live(t + 4 * DAY, [
        gift(u(1), 100, 10, "Rose", 100), gift(u(1), 1000, 11, "Galaxy"), gift(u(2), 300, 12, "Corgi"), gift(u(3), 30, 13),
        gift(u(4, "  Mía ✨  "), 700, 14, "Hat", 7), gift({"id": "999"}, 5, 15), gift(u(1), 100, 16, "Rose", 100),
        {"t": "follow", "user": u(7), "ts": 20}, {"t": "follow", "user": u(7), "ts": 21}, {"t": "follow", "user": u(4, "Mía ✨"), "ts": 22},
        {"t": "guests", "ts": 30, "guests": [{"key": "user:501", "id": "501", "handle": "", "nickname": ""}]},
        {"t": "guests", "ts": 31, "guests": [{"key": "user:501", "id": "501", "handle": "guest.demo", "nickname": "Guest One"}]},
        {"t": "comment", "user": u(8), "text": "hello", "ts": 40},
    ])
    return past, now


def test_thank_you_lists_who_gave_who_is_new_back_and_on_a_run():
    past, now = history_and_live()
    r = thanks.thank_you(now, past)
    assert [p["handle"] for p in r["top"]] == ["fan1.demo", "fan4.demo", "fan2.demo", "fan3.demo"]
    assert r["top"][0] == thanks.person(u(1)) | {"diamonds": 1200, "gifts": 201, "sent": "Galaxy ×1, Rose ×200"}
    assert r["top"][1]["name"] == "Mía ✨"                                   # the name as written, tidied of stray spaces only
    assert r["diamonds"] == 2235 and r["gifters"] == 5 and r["unnamed"] == 1 and r["history_lives"] == 4
    assert [p["handle"] for p in r["first_time"]] == ["fan4.demo"]
    assert [(p["handle"], p["missed"], p["before"]) for p in r["back"]] == [("fan2.demo", 3, 500)]
    assert [(p["handle"], p["lives"]) for p in r["streak"]] == [("fan1.demo", 5), ("fan3.demo", 3)]
    assert [p["handle"] for p in r["followers"]] == ["fan7.demo", "fan4.demo"]
    assert [(p["name"], p["handle"]) for p in r["guests"]] == [("Guest One", "guest.demo")]
    assert thanks.thank_you(now, past, top=2)["top"][-1]["handle"] == "fan4.demo"


def test_thank_you_takes_events_or_lives_and_never_guesses_without_history():
    past, now = history_and_live()
    same = thanks.thank_you(now["events"], [p["events"] for p in past])
    assert same["top"] == thanks.thank_you(now, past)["top"] and same["back"] and same["start"] == 0.0
    # every live handed in as history, the live itself and a later one included: they are left out
    later = live(now["start"] + DAY, [gift(u(4), 1, 1)])
    assert thanks.thank_you(now, list(reversed(past)) + [now, later])["first_time"] == thanks.thank_you(now, past)["first_time"]
    alone = thanks.thank_you(now, [])
    assert alone["history_lives"] == 0 and alone["first_time"] == [] and alone["back"] == [] and alone["streak"] == [] and alone["top"]
    nothing = thanks.thank_you([], [])
    assert nothing["top"] == [] and thanks.as_text(nothing, "short") == "" and thanks.as_text(nothing, "long") == ""


def test_the_text_to_paste_has_names_as_written_and_handles_and_no_branding():
    past, now = history_and_live()
    r = thanks.thank_you(now, past)
    short = thanks.as_text(r, "short")
    assert short == ("Thank you to the top supporters of this live: Fan 1 (@fan1.demo), Mía ✨ (@fan4.demo), Fan 2 (@fan2.demo) and "
                     "Fan 3 (@fan3.demo). Welcome to 1 first-time gifter and 2 new followers.")
    long = thanks.as_text(r, "long").splitlines()
    assert long[0] == "Thank you to the top supporters of this live:" and long[1] == "1. Fan 1 (@fan1.demo): 1,200 diamonds"
    assert "First gift here: Mía ✨ (@fan4.demo)" in long and "Welcome back: Fan 2 (@fan2.demo)" in long
    assert "Giving live after live: Fan 1 (@fan1.demo), 5 lives in a row and Fan 3 (@fan3.demo), 3 lives in a row" in long
    assert "Thank you to the guests: Guest One (@guest.demo)" in long
    assert thanks.as_text(r, "handles") == "@fan1.demo @fan4.demo @fan2.demo @fan3.demo"
    for style, _label in thanks.STYLES:
        assert "hostkit" not in thanks.as_text(r, style).lower()
    many = dict(r, followers=[thanks.person(u(i)) for i in range(40)])
    assert "and 10 more" in thanks.as_text(many, "long")
    assert thanks.mention({"name": "@solo.demo", "handle": "solo.demo"}) == "@solo.demo"
    assert thanks.mention({"name": "No Handle", "handle": ""}) == "No Handle"


def test_the_thank_you_view_brings_its_copy_buttons_and_says_when_there_is_nothing():
    past, now = history_and_live()
    v = thanks.view(now, past)
    assert v.key == "thanks" and not v.empty and [t.title for t in v.tables][:2] == ["Top givers", "First-time givers"]
    assert v.tables[0].rows[0][0] == "Fan 1  @fan1.demo" and v.tables[0].people[0]["id"] == "101"
    assert [a["label"] for a in v.actions] == ["Copy: short, for a caption", "Copy: longer, for a pinned comment", "Copy: only the @handles"]
    assert v.actions[0]["copy"] == thanks.as_text(thanks.thank_you(now, past), "short")
    assert "1 giver had no name" in v.note
    assert thanks.view(None, []).empty and "No live was saved" in thanks.view(None, []).answer[0]
    quiet = thanks.view(live(5.0, [{"t": "comment", "user": u(1), "text": "hi", "ts": 6}]), [])
    assert quiet.empty and not quiet.actions and "nobody to list" in quiet.answer[0]
    first = thanks.view(now, [])
    assert "first saved live" in " ".join(first.answer) and first.tiles[1].value == "–"
    json.dumps(companion.view_json(v))


# -- 2. income by month ---------------------------------------------------------------------------------------
def write_log(path: Path, recs: list[dict]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")
    return str(path)


def ts(y: int, m: int, d: int, h: int = 12, mi: int = 0) -> float:
    return time.mktime((y, m, d, h, mi, 0, 0, 0, -1))


@pytest.fixture()
def shop(tmp_path):
    hostdata._CACHE.clear()
    s = Settings(tmp_path / "settings" / "settings.json")
    s.set_many({"storage.data_root": str(tmp_path / "data"), "insights.diamond_value": 0.01, "insights.currency": "$"})
    dp = s.data_paths().ensure()
    db = Database(dp.db)
    nova, kiran = db.add_account("nova.demo"), db.add_account("kiran.demo")

    def add(aid: int, name: str, start: float, minutes: int, gifts: list[tuple[float, int]], end: float | None = -1, stats: bool = True,
            room: str = "") -> None:
        recs: list[dict] = [{"t": "connect", "ts": start, "room_id": name}]
        if stats:
            recs += [{"t": "stats", "ts": start + m * 60 + 1, "viewers": 10, "likes": 0, "total_viewers": 10} for m in range(minutes)]
        recs += [gift(u(1), d, start + off) for off, d in gifts]
        recs.sort(key=lambda r: r["ts"])
        log = write_log(dp.chatlogs / f"{name}.jsonl", recs)
        db.x("INSERT INTO live_sessions(account_id, room_id, started_ts, ended_ts, chatlog_path) VALUES(?,?,?,?,?)",
             (aid, room or name, start, start + minutes * 60 if end == -1 else end, log))

    yield type("Shop", (), {"db": db, "dp": dp, "s": s, "nova": nova, "kiran": kiran, "add": staticmethod(add)})
    hostdata._CACHE.clear()
    db.close()


def test_income_adds_up_by_month_with_the_apps_own_take_home_sum(shop):
    shop.add(shop.nova, "a", ts(2025, 12, 31, 23, 30), 60, [(600, 1000), (2400, 3000)])   # runs past midnight into 2026
    shop.add(shop.nova, "b", ts(2026, 1, 10), 30, [(60, 500)])
    shop.add(shop.nova, "c", ts(2026, 3, 5), 120, [(60, 2000), (3000, 4000)])
    shop.add(shop.kiran, "k", ts(2026, 3, 6), 60, [(60, 100)])
    shop.db.update_account(shop.nova, overrides={"money.take_home": True, "money.platform_pct": 50.0, "money.agency_pct": 20.0})
    now = ts(2026, 4, 15)
    rows = income.by_month(shop.db, shop.dp, shop.s, [shop.nova], 2026, now)
    assert [r["label"] for r in rows] == ["January", "February", "March", "April", "Whole year"] and rows[-1]["kind"] == "year"
    jan, feb, mar, apr, year = rows
    assert (jan["lives"], jan["diamonds"], round(jan["seconds"])) == (1, 3500, 3600)      # the gift after midnight, and half an hour of that live
    assert (feb["lives"], feb["diamonds"], feb["seconds"]) == (0, 0, 0.0)
    assert (mar["lives"], mar["diamonds"], round(mar["seconds"])) == (1, 6000, 7200) and apr["diamonds"] == 0
    th = hostintel.take_home(6000, 0.01, "$", 50.0, 20.0)                                  # the one calculation the app has
    assert (mar["gross"], mar["platform"], mar["agency"], mar["net"]) == (th["gross"], th["platform"], th["agency"], th["net"]) == (60.0, 30.0, 6.0, 24.0)
    assert year["diamonds"] == 9500 and year["lives"] == 2 and year["net"] == pytest.approx(jan["net"] + mar["net"])
    assert all(r["partial"] == 0 for r in rows)
    last = income.by_month(shop.db, shop.dp, shop.s, [shop.nova], 2025, now)
    assert len(last) == 13 and last[11]["diamonds"] == 1000 and last[11]["lives"] == 1 and round(last[11]["seconds"]) == 1800
    assert income.by_month(shop.db, shop.dp, shop.s, [shop.nova], 2027, now)[-1]["diamonds"] == 0   # a year not begun: only its empty total
    both = income.by_month(shop.db, shop.dp, shop.s, [shop.nova, shop.kiran], 2026, now)
    k_year = [r for r in both if r["kind"] == "year"][1]
    assert k_year["handle"] == "kiran.demo" and k_year["gross"] == k_year["net"] == 1.0 and k_year["platform"] == 0.0   # take-home is off for it
    assert both[-1]["kind"] == "total" and both[-1]["diamonds"] == 9600 and both[-1]["net"] == pytest.approx(year["net"] + 1.0)
    shop.db.update_account(shop.kiran, overrides={"insights.currency": "£"})
    assert income.by_month(shop.db, shop.dp, shop.s, [shop.nova, shop.kiran], 2026, now)[-1]["kind"] == "year"   # two currencies are never added
    assert income.years_with_lives(shop.db, [shop.nova]) == [2026, 2025]


def test_income_flags_months_with_lives_the_app_only_partly_saw(shop):
    shop.add(shop.nova, "whole", ts(2026, 2, 3), 30, [(60, 100)])
    shop.add(shop.nova, "crashed", ts(2026, 3, 3), 30, [(60, 100)], end=None)                       # no end time was ever written
    shop.add(shop.nova, "gap1", ts(2026, 4, 3), 20, [(60, 100)], room="G")                          # the same live, joined again 10 minutes later
    shop.add(shop.nova, "gap2", ts(2026, 4, 3, 12, 30), 20, [(60, 100)], room="G")
    start = ts(2026, 5, 3)
    recs = [{"t": "connect", "ts": start}] + [{"t": "stats", "ts": start + m * 60 + 1, "viewers": 9} for m in list(range(10)) + list(range(25, 40))]
    shop.db.x("INSERT INTO live_sessions(account_id, room_id, started_ts, ended_ts, chatlog_path) VALUES(?,?,?,?,?)",
              (shop.nova, "silent", start, start + 2400, write_log(shop.dp.chatlogs / "silent.jsonl", recs + [gift(u(1), 50, start + 5)])))
    shop.add(shop.nova, "old", ts(2026, 6, 3), 30, [(60, 100)], stats=False)                        # no viewer readings at all: not called a gap
    rows = income.by_month(shop.db, shop.dp, shop.s, [shop.nova], 2026, ts(2026, 7, 1))
    assert [r["partial"] for r in rows[:6]] == [0, 0, 1, 1, 1, 0] and rows[-1]["partial"] == 3
    v = income.view(rows, income.assumptions(shop.db, shop.s, [shop.nova]), 2026)
    assert "3 lives were only partly seen" in " ".join(v.answer) and v.tables[0].rows[2][-1] == "1 of 1 lives"


def test_the_income_export_states_its_assumptions_and_the_estimate_warning(shop):
    shop.add(shop.nova, "c", ts(2026, 3, 5), 120, [(60, 2000)])
    shop.db.update_account(shop.nova, overrides={"money.take_home": True, "money.platform_pct": 50.0, "money.agency_pct": 10.0,
                                                 "insights.currency": "=evil"})
    ids = [shop.nova, shop.kiran]
    rows = income.by_month(shop.db, shop.dp, shop.s, ids, 2026, ts(2026, 3, 20))
    assume = income.assumptions(shop.db, shop.s, ids)
    text = income.as_csv(rows, assume, 2026, ts(2026, 3, 20))
    table = list(csv.reader(io.StringIO(text)))
    head = table.index(income.HEADS)
    top = " ".join(r[0] for r in table[:head] if r)
    assert "estimates" in top and "not TikTok's payout figures" in top and "20 March 2026" in top
    assert "@nova.demo: one diamond counted as =evil0.01; platform's share 50%, agency's fee 10%" in top
    assert "@kiran.demo: one diamond counted as $0.01; no share taken off" in top and "tax" not in text.lower() and "hostkit" not in text.lower()
    march = next(r for r in table[head:] if r[:2] == ["nova.demo", "March"])
    assert march == ["nova.demo", "March", "1", "2.00", "2000", "20.00", "10.00", "1.00", "9.00", "'=evil", "0"]   # a symbol is never a formula
    assert not any(c.startswith(("=", "+", "@")) for r in table for c in r)
    page = income.as_html(rows, assume, 2026, ts(2026, 3, 20))
    assert "not TikTok&#x27;s payout figures" in page and "<td>9.00</td>" in page and "<script" not in page and "http" not in page
    v = income.view([r for r in rows if r["account_id"] == shop.nova], assume[:1], 2026, [2026, 2025])
    assert v.answer[0] == income.ESTIMATE and "2025" in v.note and v.tiles[2].value == "=evil9.00"
    assert [a["run"] for a in v.actions] == ["income_export"] * 3 and v.actions[0]["account_ids"] == [shop.nova]
    none = income.view(income.by_month(shop.db, shop.dp, shop.s, [shop.kiran], 2026, ts(2026, 3, 20)), assume[1:], 2026)
    assert none.empty and "No live was saved in 2026" in none.answer[0]


def test_the_three_views_reach_the_page_and_the_phone_through_one_builder(shop, monkeypatch):
    now = ts(2026, 4, 15)
    monkeypatch.setattr(time, "time", lambda: now)
    shop.add(shop.nova, "b", ts(2026, 1, 10), 30, [(60, 500)])
    shop.add(shop.nova, "c", ts(2026, 3, 5), 120, [(60, 2000)])
    acc = shop.db.account(shop.nova)
    v = income.build("thanks", shop.db, shop.dp, shop.s, acc, now, 0.0, now)
    assert v.key == "thanks" and v.tables[0].rows[0][1] == "2,000" and "1 saved live before it" in " ".join(v.answer)
    assert "No live was saved" in income.build("thanks", shop.db, shop.dp, shop.s, acc, now, now - 3600, now).answer[0]
    assert income.build("income", shop.db, shop.dp, shop.s, acc, now, 0.0, now).title.startswith("What did the lives bring in each month of 2026")
    assert "2025" in income.build("income", shop.db, shop.dp, shop.s, acc, now, 0.0, ts(2026, 1, 1, 0, 0)).title   # a period ending as the year turns
    assert income.build("studio", shop.db, shop.dp, shop.s, acc, now, 0.0, now).actions[0]["run"] == "studio_import"
    assert income.build("income", shop.db, shop.dp, shop.s, {}, now, 0.0, now).title == "Pick an account"
    api = companion.Api(shop.db, shop.s, shop.dp, None)
    tabs = dict(companion.INSIGHTS)
    assert (tabs["thanks"], tabs["income"], tabs["studio"]) == ("Thank-you list", "Income by month", "From TikTok Studio")
    for tab in income.VIEWS:
        r = api.insight(tab, shop.nova, "all")
        json.dumps(r)
        assert r["view"]["key"] == tab and r["view"]["answer"] and r["empty"] == ""


# -- 3. reading a TikTok Studio file ----------------------------------------------------------------------------
def test_cells_are_read_as_numbers_and_days_without_working_anything_out():
    n = studio.parse_number
    assert [n("1,234"), n("1.234,5"), n("1,234.5"), n("12,5"), n("1.234.567"), n("1.234"), n("12.5K"), n("2M"), n("45%"), n(" 1 234 "), n("-7")] == \
        [1234.0, 1234.5, 1234.5, 12.5, 1234567.0, 1.234, 12500.0, 2e6, 45.0, 1234.0, -7.0]
    assert n("1:02:03") == 3723.0 and n("4:05") == 245.0 and n("1.200", True) == 1200.0 and n("12.5", True) == 12.5
    assert studio.dots_group(["1.200", "900", "12.345.678"]) and not studio.dots_group(["1.200", "3.5"]) and not studio.dots_group(["0.125"])
    assert not studio.dots_group(["900", "1,200"])
    for bad in ("", "-", "N/A", "=1+1", "=cmd|' /C calc'!A0", "+1+1", "@SUM(A1)", "1e9999", "abc", "12 apples", "--5"):
        assert n(bad) is None, bad
    d = lambda s, order="dmy": studio.parse_day(s, order, TODAY)  # noqa: E731
    assert d("2026-11-03") == d("2026/11/3") == d("2026-11-03T00:00:00Z") == d("20261103") == d("3 Nov 2026") == d("Nov 3, 2026") == "2026-11-03"
    assert d("03/11/2026") == "2026-11-03" and d("03/11/2026", "mdy") == "2026-03-11" and d("3.11.26") == "2026-11-03"
    assert d("3 de noviembre de 2026") == d("3. November 2026") == d("2026年11月3日") == "2026-11-03"
    assert d("November 3") == "2026-11-03" and d("December 25") == "2025-12-25" and d("11月3日") == "2026-11-03"   # no year: the latest not in the future
    assert d("46329") == "2026-11-03"                                                                              # a spreadsheet's day number
    for bad in ("", "Total", "2026-13-40", "31/02/2026", "1999-01-01", "2031-01-01", "12345", "hello 3"):
        assert d(bad) is None, bad
    assert studio.guess_order(["13/01/2026", "14/01/2026"]) == ("dmy", True) and studio.guess_order(["01/13/2026"]) == ("mdy", True)
    assert studio.guess_order(["01/02/2026", "01/03/2026", "01/04/2026"]) == ("mdy", True)       # the order that makes the days follow each other
    assert studio.guess_order(["01/02/2026", "02/02/2026", "03/02/2026"]) == ("dmy", True)
    assert studio.guess_order(["05/06/2026"]) == ("dmy", False) and studio.guess_order(["2026-01-02"]) == ("dmy", True)
    assert studio.role_of("  Vidéo  Views ") == "video_views" and studio.role_of("FECHA") == "date" and studio.role_of("Net_Followers") == "net_followers"
    assert studio.role_of("Mystery score") == "" and studio.custom_role(" Mystery   score ") == "x:Mystery score"


def put(tmp_path, name: str, data: bytes) -> Path:
    p = tmp_path / name
    p.write_bytes(data)
    return p


def test_a_csv_is_read_whatever_its_encoding_separator_or_first_lines(tmp_path):
    plain = "Date,Video views,Profile views,Likes,Mystery\n2026-11-01,\"1,200\",30,=1+1,x\n2026-11-02,1500,,7,y\nTotal,2700,30,7,\n"
    pv = studio.preview(put(tmp_path, "overview.csv", plain.encode("utf-8")), today=TODAY)
    assert pv.how == "CSV, UTF-8, separated by commas" and pv.ok and pv.order_certain
    assert [(c.header, c.role, c.known) for c in pv.columns] == [("Date", "date", True), ("Video views", "video_views", True),
                                                                  ("Profile views", "profile_views", True), ("Likes", "likes", True), ("Mystery", "", False)]
    assert pv.days == [("2026-11-01", {"video_views": 1200.0, "profile_views": 30.0}), ("2026-11-02", {"video_views": 1500.0, "likes": 7.0})]
    assert [c.header for c in pv.unrecognised] == ["Mystery"] and pv.columns[1].samples == ["1,200", "1500", "2700"]
    said = " ".join(pv.problems)
    assert "1 row has no date" in said and "1 cell is not a plain number" in said          # the totals row, and the formula that was not worked out
    semi = "﻿sep=;\nFecha;Visualizaciones de vídeos;Me gusta\n01/11/2026;1.200;5\n02/11/2026;1.500;6\n13/11/2026;900;7\n"
    for raw, how in ((semi.encode("utf-8"), "UTF-8"), (semi.replace("﻿", "").encode("utf-16"), "UTF-16"),
                     (semi.replace("﻿", "").encode("utf-16-le"), "UTF-16"), (semi.replace("﻿", "").encode("cp1252"), "Windows-1252")):
        pv = studio.preview(put(tmp_path, "es.csv", raw), today=TODAY)
        assert pv.how == f"CSV, {how}, separated by semicolons", pv.how
        assert pv.days[0] == ("2026-11-01", {"video_views": 1200.0, "likes": 5.0}) and pv.days[-1][0] == "2026-11-13" and pv.order == "dmy"
        assert "a dot is read as separating thousands" in " ".join(pv.problems)
    tabs = "Overview export\nAccount\t@nova.demo\n\nDay\tFollowers\tNew followers\nNovember 30\t48,210\t12\nDecember 1\t48,300\t90\n"
    pv = studio.preview(put(tmp_path, "followers.tsv", tabs.encode("utf-8")), today=TODAY)
    assert pv.how.endswith("separated by tabs") and pv.days == [("2026-11-30", {"followers": 48210.0, "new_followers": 12.0}),
                                                                 ("2026-12-01", {"followers": 48300.0, "new_followers": 90.0})]


def test_what_is_not_recognised_is_shown_and_can_be_set_by_hand(tmp_path):
    p = put(tmp_path, "odd.csv", b"When,Plays,Fans,Likes\n05/06/2026,10,3,1\n07/06/2026,20,4,2\n")
    pv = studio.preview(p, today=TODAY)
    assert pv.date_column.header == "When" and "holds dates" in pv.problems[0] and not pv.order_certain and not pv.columns[1].known
    assert pv.days == [("2026-06-05", {"likes": 1.0}), ("2026-06-07", {"likes": 2.0})] and "day/month or month/day" in " ".join(pv.problems)
    pv = studio.preview(p, {1: "video_views", 2: studio.custom_role("Fans"), 3: ""}, "mdy", today=TODAY)
    assert pv.order_certain and pv.days == [("2026-05-06", {"video_views": 10.0, "x:Fans": 3.0}), ("2026-07-06", {"video_views": 20.0, "x:Fans": 4.0})]
    assert [c.label for c in pv.columns] == ["Date", "Video views", "Fans", ""] and pv.columns[1].known is False
    twice = studio.preview(p, {1: "likes"}, today=TODAY)
    assert "Two columns are both set to “Likes”. The first one is used; “Likes” is left out." in twice.problems and twice.columns[3].role == ""
    assert studio.preview(p, {1: "no_such_thing"}, today=TODAY).columns[1].role == ""
    none = studio.preview(put(tmp_path, "none.csv", b"Name,City\nMaya,Lisbon\nLeo,Porto\n"), today=TODAY)
    assert not none.ok and "No column of dates" in none.problems[0]
    posts = studio.preview(put(tmp_path, "posts.csv", b"Date,Video views\n2026-11-01,5\n2026-11-01,7\n"), today=TODAY)
    assert posts.days == [("2026-11-01", {"video_views": 12.0})] and "shares a date" in " ".join(posts.problems)
    assert not studio.preview(put(tmp_path, "head.csv", b"Date,Likes\n"), today=TODAY).ok


SHEET_NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'


def xlsx(path: Path, sheet: str, strings: str = "", extra: dict | None = None, sheet_path: str = "xl/worksheets/data.xml") -> Path:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("xl/workbook.xml", f'<workbook {SHEET_NS}><sheets><sheet name="Overview" sheetId="1" r:id="rId7"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   f'<Relationship Id="rId7" Target="{sheet_path[3:]}"/></Relationships>')
        if strings:
            z.writestr("xl/sharedStrings.xml", strings)
        z.writestr(sheet_path, sheet)
        for name, data in (extra or {}).items():
            z.writestr(name, data)
    return path


GOOD_STRINGS = (f'<sst {SHEET_NS}><si><t>Date</t></si><si><r><t>Video </t></r><r><t>views</t></r><rPh><t>ignored</t></rPh></si>'
                '<si><t>Likes</t></si><si><t>Total</t></si></sst>')
GOOD_SHEET = (f'<worksheet {SHEET_NS}><sheetData>'
              '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c><c r="D1" t="s"><v>2</v></c></row>'
              '<row r="2"><c r="A2"><v>46327</v></c><c r="B2"><v>1200</v></c><c r="D2"><f>1+1</f><v>2</v></c></row>'
              '<row r="3"><c r="A3" t="inlineStr"><is><t>2026-11-02</t></is></c><c r="B3" t="str"><f>CONCAT("1","5")</f><v>15</v></c>'
              '<c r="D3" t="e"><v>#DIV/0!</v></c></row>'
              '<row r="4"><c r="A4" t="s"><v>3</v></c><c r="B4"><v>1215</v></c></row></sheetData></worksheet>')


def test_an_xlsx_is_read_with_the_standard_library_alone(tmp_path):
    pv = studio.preview(xlsx(tmp_path / "overview.xlsx", GOOD_SHEET, GOOD_STRINGS), today=TODAY)
    assert pv.how == "XLSX, sheet “Overview”" and [c.header for c in pv.columns] == ["Date", "Video views", "Column 3", "Likes"]
    assert pv.days == [("2026-11-01", {"video_views": 1200.0, "likes": 2.0}), ("2026-11-02", {"video_views": 15.0})]
    renamed = tmp_path / "really_a_sheet.csv"                      # the kind is told from the file's first bytes, not its name
    renamed.write_bytes((tmp_path / "overview.xlsx").read_bytes())
    assert studio.preview(renamed, today=TODAY).days == pv.days
    with zipfile.ZipFile(tmp_path / "bare.xlsx", "w") as z:        # no workbook part: the first sheet by name
        z.writestr("xl/worksheets/sheet1.xml", GOOD_SHEET.replace(' t="s"', ' t="str"').replace("<v>0</v>", "<v>Date</v>").replace(
            '<c r="B1" t="str"><v>1</v></c>', '<c r="B1" t="str"><v>Likes</v></c>'))
    assert studio.preview(tmp_path / "bare.xlsx", today=TODAY).days[0] == ("2026-11-01", {"likes": 1200.0})


def refused(path: Path, words: str) -> None:
    with pytest.raises(studio.StudioError) as e:
        studio.preview(path, today=TODAY)
    assert words in str(e.value), str(e.value)


def test_a_hostile_file_is_refused_and_nothing_outside_it_is_read(tmp_path, monkeypatch):
    secret = tmp_path / "secret.txt"
    secret.write_text("TOP-SECRET-TOKEN", encoding="utf-8")
    xxe = (f'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY leak SYSTEM "{secret.as_uri()}">]><worksheet {SHEET_NS}><sheetData>'
           '<row r="1"><c r="A1" t="inlineStr"><is><t>Date</t></is></c><c r="B1" t="inlineStr"><is><t>Likes</t></is></c></row>'
           '<row r="2"><c r="A2" t="inlineStr"><is><t>2026-11-01</t></is></c><c r="B2" t="inlineStr"><is><t>&leak;</t></is></c></row>'
           '</sheetData></worksheet>')
    refused(xlsx(tmp_path / "xxe.xlsx", xxe), "instructions that a spreadsheet of numbers has no need for")
    laughs = ('<?xml version="1.0"?><!DOCTYPE lolz [<!ENTITY a "ha"><!ENTITY b "&a;&a;&a;&a;&a;&a;&a;&a;"><!ENTITY c "&b;&b;&b;&b;&b;&b;&b;&b;">]>'
              f'<sst {SHEET_NS}><si><t>&c;</t></si></sst>')
    refused(xlsx(tmp_path / "laughs.xlsx", GOOD_SHEET, laughs), "instructions that a spreadsheet of numbers has no need for")
    for name, doc in (("xxe16.xlsx", xxe.replace('<?xml version="1.0"?>', '<?xml version="1.0" encoding="UTF-16"?>').encode("utf-16")),
                      ("param.xlsx", f'<!DOCTYPE x [<!ENTITY % p SYSTEM "{secret.as_uri()}"> %p;]><worksheet {SHEET_NS}/>'.encode())):
        refused(xlsx(tmp_path / name, doc), "instructions that a spreadsheet of numbers has no need for")   # type: ignore[arg-type]
    # a zip bomb: a part that says it is small but is not, parts that add up to too much, and too many parts
    monkeypatch.setattr(studio, "MAX_PART", 200_000)
    big = f'<worksheet {SHEET_NS}><sheetData>' + "<row><c><v>1</v></c></row>" * 20000 + "</sheetData></worksheet>"
    refused(xlsx(tmp_path / "bomb.xlsx", big), "unpacks to far more")
    monkeypatch.setattr(studio, "MAX_UNZIPPED", 300_000)
    refused(xlsx(tmp_path / "bomb2.xlsx", GOOD_SHEET, GOOD_STRINGS, {"xl/media/a.bin": b"0" * 200_000, "xl/media/b.bin": b"0" * 200_000}), "unpacks to far more")
    monkeypatch.setattr(studio, "MAX_ENTRIES", 10)
    refused(xlsx(tmp_path / "many.xlsx", GOOD_SHEET, GOOD_STRINGS, {f"xl/x{i}.xml": "<a/>" for i in range(12)}), "unpacks to far more")
    monkeypatch.undo()
    # other ways a file can be wrong
    refused(put(tmp_path, "not.xlsx", b"PK\x03\x04 this is not a zip at all"), "could not be opened as one")
    refused(put(tmp_path, "old.xls", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 64), "old Excel format")
    refused(put(tmp_path, "empty.csv", b""), "empty")
    refused(tmp_path / "missing.csv", "could not be opened")
    refused(xlsx(tmp_path / "broken.xlsx", "<worksheet><sheetData><row>"), "damaged")
    with zipfile.ZipFile(tmp_path / "nosheet.xlsx", "w") as z:
        z.writestr("readme.txt", "hello")
    refused(tmp_path / "nosheet.xlsx", "no sheet was found")
    escape = xlsx(tmp_path / "escape.xlsx", GOOD_SHEET, GOOD_STRINGS, sheet_path="xl/../../../secret.txt")   # a sheet "outside" the file is only a name inside it
    assert studio.preview(escape, today=TODAY).days
    monkeypatch.setattr(studio, "MAX_BYTES", 1000)
    refused(put(tmp_path, "huge.csv", b"Date,Likes\n" + b"2026-11-01,1\n" * 200), "are not opened")
    monkeypatch.undo()
    monkeypatch.setattr(studio, "MAX_ROWS", 50)
    long = studio.preview(put(tmp_path, "long.csv", b"Date,Likes\n" + b"".join(f"2026-{1 + i // 28:02d}-{1 + i % 28:02d},1\n".encode() for i in range(200))), today=TODAY)
    assert len(long.days) == 49 and "only its first 50 rows" in " ".join(long.problems)
    wide = studio.preview(put(tmp_path, "wide.csv", ("Date," + ",".join(f"c{i}" for i in range(500)) + "\n2026-11-01," + ",".join("1" * 500) + "\n").encode()), today=TODAY)
    assert len(wide.columns) == studio.MAX_COLS
    weird = studio.preview(put(tmp_path, "weird.csv", b"Date,Likes\n2026-11-01,\x00\xff\xfe5\n\"unclosed,1\n"), today=TODAY)
    assert weird.columns[0].role == "date"                                                    # odd bytes do not stop the reader


def test_imported_numbers_are_stored_once_and_shown_beside_the_apps_own(shop, tmp_path, monkeypatch):
    now = ts(2026, 12, 2)
    monkeypatch.setattr(time, "time", lambda: now)
    assert shop.db.one("SELECT name FROM sqlite_master WHERE name='studio_metrics'") is not None      # born with the database
    acc = shop.db.account(shop.nova)
    empty = studio.view(shop.db, acc)
    assert empty.empty and "Nothing has been imported for @nova.demo yet." == empty.answer[0] and [a["run"] for a in empty.actions] == ["studio_import"]
    p = put(tmp_path, "live.csv", b"Date,Followers,Net followers,Diamonds,Video views\n2026-11-01,1000,,300,50\n2026-11-02,1010,10,,70\n2026-11-03,1030,20,90,\n")
    out = studio.import_file(shop.db, shop.nova, p)
    assert out == {"days": 3, "values": 9, "new": 9, "replaced": 0, "metrics": ["followers", "live_diamonds", "net_followers", "video_views"],
                   "first": "2026-11-01", "last": "2026-11-03"}
    again = studio.import_file(shop.db, shop.nova, p)
    assert (again["new"], again["replaced"]) == (0, 9) and shop.db.one("SELECT COUNT(*) n FROM studio_metrics")["n"] == 9
    fixed = put(tmp_path, "live2.csv", b"Date,Diamonds\n2026-11-03,95\n2026-11-04,5\n")
    assert (studio.import_file(shop.db, shop.nova, fixed)["new"], studio.stored(shop.db, shop.nova)["live_diamonds"]) == \
        (1, [("2026-11-01", 300.0), ("2026-11-03", 95.0), ("2026-11-04", 5.0)])
    row = shop.db.one("SELECT * FROM studio_metrics WHERE day='2026-11-03' AND metric='live_diamonds'")
    assert row["source_file"] == "live2.csv" and row["imported_ts"] == now and row["account_id"] == shop.nova
    assert [s["file"] for s in studio.sources(shop.db, shop.nova)] == ["live2.csv", "live.csv"] and studio.stored(shop.db, shop.kiran) == {}
    with pytest.raises(studio.StudioError):
        studio.import_file(shop.db, shop.nova, put(tmp_path, "none.csv", b"Name,City\nMaya,Lisbon\n"))
    # what the app measured itself on the same days
    shop.add(shop.nova, "n1", ts(2026, 11, 1), 30, [(60, 250)])
    for day, n in ((31, 990), (1, 1000), (2, 1012)):
        shop.db.x("INSERT INTO profile_history(account_id, ts, followers) VALUES(?,?,?)", (shop.nova, ts(2026, 10 if day == 31 else 11, day, 20), n))
    own = studio.measured(shop.db, shop.nova, "2026-11-01", "2026-11-04")
    assert own["followers"] == {"2026-11-01": 1000.0, "2026-11-02": 1012.0} and own["net_followers"] == {"2026-11-01": 10.0, "2026-11-02": 12.0}
    assert own["live_diamonds"] == {"2026-11-01": 250.0} and own["live_duration"]["2026-11-01"] == pytest.approx(30, abs=1.5)
    v = studio.view(shop.db, acc)
    assert "numbers you imported from TikTok for @nova.demo: 4 kinds of number over 4 days, 2026-11-01 to 2026-11-04" in v.answer[0]
    assert v.tables[0].headers == ["Day", "Video views", "Followers (total)", "Followers, change in the day", "Diamonds (LIVE)"]
    assert v.tables[0].rows[-1] == ["2026-11-01", "50", "1,000", "–", "300"]
    beside = v.tables[1]
    assert beside.headers[1:3] == ["Followers (total) (TikTok)", "Followers, as the app read them"] and beside.rows[-1][1:3] == ["1,000", "1,000"]
    assert "Diamonds (LIVE): TikTok's file says 300 over the 1 days both have; the app saw 250." in v.answer
    assert "imported from TikTok" in v.chart.label and "did not measure them and cannot check them" in v.note
    assert [a["run"] for a in v.actions] == ["studio_import", "studio_clear"]
    outside = studio.view(shop.db, acc, ts(2026, 11, 20), now)
    assert "None of the imported days fall in the period" in " ".join(outside.answer)
    json.dumps(companion.view_json(v))
    # removing the account removes what was imported for it; clearing removes only the imported numbers
    studio.import_file(shop.db, shop.kiran, p)
    assert studio.clear(shop.db, shop.nova) == 10 and studio.stored(shop.db, shop.nova) == {} and studio.stored(shop.db, shop.kiran)
    assert shop.db.one("SELECT COUNT(*) n FROM live_sessions WHERE account_id=?", (shop.nova,))["n"] == 1
    shop.db.remove_account(shop.kiran)
    assert shop.db.one("SELECT COUNT(*) n FROM studio_metrics")["n"] == 0


def test_views_are_plain_views_and_the_field_they_add_is_optional():
    assert views.View("x", "y").actions == [] and views.View("x", "y").empty
    assert set(income.VIEWS) == {"thanks", "income", "studio"}
