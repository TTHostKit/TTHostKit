"""Overlays and triggers: what they show, and that the server only answers on this PC."""
import json
import threading
import urllib.request

from tiktokwatch import overlay


def test_state_for_the_pages():
    people = [{"user": {"nickname": "Ana", "handle": "ana.demo"}, "diamonds": 500}, {"user": {"handle": "bo.demo"}, "diamonds": 900},
              {"user": {"nickname": "Quiet"}, "diamonds": 0}]
    gifts = [{"user": {"nickname": "Ana"}, "gift": "Rose", "count": 5, "diamonds": 5}, {"user": {"handle": "bo.demo"}, "gift": "Galaxy", "count": 1, "diamonds": 1000}]
    s = overlay.state_of(people, gifts, "diamonds", 2000, 3, "nova.demo", rows=1, recent=1)
    assert s["goal"] == {"kind": "diamonds", "target": 2000, "value": 1400}
    assert s["leaders"] == [{"name": "@bo.demo", "diamonds": 900}]               # rows=1, and nobody with nothing given
    assert s["gifts"] == [{"name": "@bo.demo", "gift": "Galaxy", "count": 1, "diamonds": 1000}]   # newest first, recent=1
    assert overlay.state_of(people, gifts, "follows", 10, 3, "nova.demo")["goal"]["value"] == 3


def test_pages_carry_the_brand_colours_and_no_outside_links():
    for name in overlay.PAGES:
        html = overlay.page_html(name, "#FF0080", "#00FF88")
        assert "#FF0080" in html and "#00FF88" in html and "background:transparent" in html
        assert "http://" not in html and "https://" not in html                   # nothing is fetched from anywhere else
    assert "127.0.0.1:8765/goal" in overlay.index_html(8765)


def test_server_answers_on_this_pc_and_streams_triggers():
    srv = overlay.OverlayServer(0, lambda: {"goal": {"kind": "diamonds", "target": 0, "value": 7}, "leaders": [], "gifts": []})
    assert srv.start()
    try:
        assert srv.httpd.server_address[0] == "127.0.0.1"
        base = f"http://127.0.0.1:{srv.port}"
        assert json.loads(urllib.request.urlopen(base + "/api/state", timeout=5).read())["goal"]["value"] == 7
        assert b"Top gifters" in urllib.request.urlopen(base + "/leaderboard", timeout=5).read()
        got = []

        def listen():
            r = urllib.request.urlopen(base + "/api/events", timeout=8)
            for _ in range(6):
                line = r.readline().decode()
                if line.startswith("data:"):
                    got.append(json.loads(line[5:]))
                    break
        t = threading.Thread(target=listen, daemon=True)
        t.start()
        import time
        time.sleep(0.5)
        srv.publish(overlay.trigger_line("nova.demo", {"handle": "bo.demo", "nickname": "Bo"}, "Galaxy", 1, 1000, 1000, ts=5.0))
        t.join(6)
        assert got and got[0] == {"type": "gift_tier", "ts": 5.0, "host": "nova.demo", "tier": 1000, "diamonds": 1000, "gift": "Galaxy",
                                  "count": 1, "user": {"handle": "bo.demo", "nickname": "Bo"}}
    finally:
        srv.stop()
