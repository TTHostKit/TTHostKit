"""The sign-in saved by the in-app browser is known from the start, not only after Browse was used."""
import sqlite3
import time

from tthostkit import session


def _cookies_db(path, rows):
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE cookies (host_key TEXT, path TEXT, name TEXT, value TEXT, encrypted_value BLOB, "
                "is_secure INTEGER, is_httponly INTEGER, expires_utc INTEGER, has_expires INTEGER)")
    con.executemany("INSERT INTO cookies VALUES (?, ?, ?, ?, x'', ?, ?, ?, ?)", rows)
    con.commit()
    con.close()


def test_the_saved_sign_in_is_read_from_the_browser_store(tmp_path):
    later = int((time.time() + 86400 * 30 + 11_644_473_600) * 1_000_000)   # Chromium counts from 1601
    db = tmp_path / "Cookies"
    _cookies_db(db, [(".tiktok.com", "/", "sessionid", "demo-value", 1, 1, later, 1),
                     (".example.com", "/", "sessionid", "other-site", 1, 1, later, 1),
                     (".tiktok.com", "/", "sid_tt", "", 1, 1, later, 1)])            # stored encrypted: left out
    got = session.read_profile_cookies(db)
    assert [(c["domain"], c["name"]) for c in got] == [(".tiktok.com", "sessionid")]
    assert abs(got[0]["expires"] - (time.time() + 86400 * 30)) < 5
    assert session.signed_in(got)


def test_no_store_or_a_broken_one_means_not_signed_in(tmp_path):
    assert session.read_profile_cookies(tmp_path / "Cookies") == []
    (tmp_path / "Cookies").write_bytes(b"not a database")
    assert session.read_profile_cookies(tmp_path / "Cookies") == []
