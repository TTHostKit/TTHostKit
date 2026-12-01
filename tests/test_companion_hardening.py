"""The phone companion against a hostile or broken caller: what it must refuse, and what must not stall it."""
import json
import socket
import time

from tthostkit import companion as c

from test_companion import KEY, call, phone, post  # noqa: F401 - `phone` is the fixture


def raw(port, text: bytes, wait: float = 5.0) -> bytes:
    """Send bytes as they are and return whatever comes back before the server hangs up."""
    with socket.create_connection(("127.0.0.1", port), timeout=wait) as s:
        s.sendall(text)
        got = b""
        try:
            while chunk := s.recv(65536):
                got += chunk
        except TimeoutError:
            pass
        return got


def test_only_addresses_on_this_pc_or_the_local_network_are_answered():
    for ok in ("127.0.0.1", "192.168.1.20", "10.0.0.5", "172.16.4.4", "169.254.3.3", "::1", "fe80::1%12", "::ffff:192.168.1.9"):
        assert c.local_peer(ok), ok
    for no in ("8.8.8.8", "100.106.24.7", "2001:4860:4860::8888", "0.0.0.0", "not-an-address", ""):
        assert not c.local_peer(no), no


def test_a_pairing_key_has_to_be_long_and_plain():
    assert c.good_token(c.new_token())
    for bad in ("", "short", "a" * 23, "has space " * 4, "semi;colon" * 4, "x" * 200):
        assert not c.good_token(bad), bad


def test_a_negative_length_is_refused_and_not_read(phone):
    """Content-Length: -1 used to mean "read until the caller hangs up", from anyone on the network."""
    t = time.time()
    got = raw(phone["port"], b"POST /api/do HTTP/1.1\r\nHost: x\r\nContent-Length: -1\r\n\r\n" + b"x" * 1000)
    assert got.startswith(b"HTTP/1.1 413") and time.time() - t < 4


def test_an_unpaired_post_is_refused_without_reading_its_body(phone):
    t = time.time()
    got = raw(phone["port"], b"POST /api/do HTTP/1.1\r\nHost: x\r\nContent-Length: 20000\r\n\r\n")   # promises a body, sends none
    assert got.startswith(b"HTTP/1.1 401") and time.time() - t < 4


def test_numbers_that_make_no_sense_are_a_bad_request_not_a_crash(phone):
    p = phone["port"]
    for path in ("/api/live/1/timeline?count=inf", "/api/account/abc", f"/api/account/{phone['aid']}?days=nan", "/api/lives?limit=x"):
        s, _h, b = call(p, path)
        assert s == 400 and json.loads(b)["error"], path
    assert call(p, "/api/home")[0] == 200                       # and the server carries on


def test_a_new_key_cuts_off_a_connection_that_is_still_open(phone):
    """Stopping the server closes the door; a phone already inside must find its key gone too."""
    with socket.create_connection(("127.0.0.1", phone["port"]), timeout=5) as s:
        ask = f"GET /api/home HTTP/1.1\r\nHost: x\r\nCookie: {c.COOKIE}={KEY}\r\n\r\n".encode()
        s.sendall(ask)
        first = s.recv(65536)
        assert first.startswith(b"HTTP/1.1 200")
        size = int(first.split(b"Content-Length: ")[1].split(b"\r\n")[0])
        body = first.split(b"\r\n\r\n", 1)[1]
        while len(body) < size:                                   # the whole first answer, so the next read is the second one
            body += s.recv(65536)
        phone["srv"].stop()                                       # what "New key" and switching the phone app off do
        s.sendall(ask)
        got = s.recv(65536)
        assert got == b"" or got.startswith(b"HTTP/1.1 401")


def test_the_live_stream_ends_when_the_server_stops(phone):
    with socket.create_connection(("127.0.0.1", phone["port"]), timeout=8) as s:
        s.sendall(f"GET /api/stream HTTP/1.1\r\nHost: x\r\nCookie: {c.COOKIE}={KEY}\r\n\r\n".encode())
        assert b"text/event-stream" in s.recv(65536)
        phone["srv"].stop()
        t = time.time()
        while s.recv(65536):
            pass
        assert time.time() - t < 6


def test_an_action_that_fails_does_not_tell_the_phone_why(phone):
    def boom(_handle):
        raise OSError(r"C:\Users\someone\secret\path.sqlite3 is locked")
    phone["engine"].toggle_recording = boom
    s, b = post(phone["port"], "record", handle="demo0.user")
    assert s == 200 and b["ok"] is False and "secret" not in b["error"] and "OSError" not in b["error"]


def test_activity_pages_past_the_newest_rows_in_the_database(phone):
    db, now = phone["db"], time.time()
    for i in range(130):
        db.add_event("new_post", f"post {i}", "", phone["aid"], "demo0.user")
    first = phone["api"].activity(limit=60)
    assert len(first["events"]) == 60 and first["more"] and "new_post" in first["kinds"]
    oldest = first["events"][-1]["ts"]
    nxt = phone["api"].activity(before=oldest, limit=60)
    assert nxt["events"] and all(e["ts"] < oldest for e in nxt["events"]) and nxt["events"][0]["ts"] <= now + 5
