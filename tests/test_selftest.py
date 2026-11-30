"""Self-test result rows: what the user sees after 'Test with TikTok'."""
from tiktokwatch import selftest


def test_unreachable_stops_early():
    rows = selftest.lines({"tiktok_reachable": {"ok": True, "result": False}})
    assert rows == [("TikTok can be reached", False, "Check that the VPN is connected")]


def test_rows_for_accounts_live_and_login():
    res = {"tiktok_reachable": {"ok": True, "result": True},
           "accounts": {"ana.demo": {"profile": {"ok": True, "result": {"followers": 1200}},
                                     "posts": {"ok": False, "error": "TikTokError: no data"},
                                     "is_live": {"ok": True, "result": True}}},
           "live_handle": "ana.demo",
           "live": {"connected": True, "events": {"comment": 7}, "viewers": 40, "guests_by_id": 2, "guests_named": 1,
                    "recording_bytes": 900_000},
           "login_page": {"ok": True, "title": "Log in | TikTok"}}
    rows = {n: (ok, d) for n, ok, d in selftest.lines(res)}
    assert rows["TikTok can be reached"][0] is True
    assert rows["@ana.demo: profile"] == (True, "1,200 followers")
    assert rows["@ana.demo: posts list"] == (False, "TikTokError: no data")
    assert rows["@ana.demo: live check"] == (True, "live now")
    assert rows["@ana.demo: joined the live room"][0] is True
    assert rows["30-second recording"][0] is True
    assert rows["TikTok sign-in page opens in Browse"] == (True, "Log in | TikTok")


def test_nobody_live_is_skipped_not_failed():
    res = {"tiktok_reachable": {"ok": True, "result": True}, "accounts": {},
           "live": {"skipped": "nobody is live"}}
    rows = selftest.lines(res)
    assert ("Live connection and recording", None, "Nobody is live right now") in rows
    assert not [r for r in rows if r[1] is False]
