"""Overlays for OBS and other tools: a small web server on this PC only.

It serves three browser-source pages (a goal bar, a gifter leaderboard, recent gifts) and two
data addresses other tools can read: /api/state (what the pages show, as JSON) and /api/events
(gift-tier triggers as they happen, as a server-sent event stream). It listens on 127.0.0.1 only,
so nothing outside this PC can reach it, and it is off unless switched on in the settings.

A phone companion could later read the same /api/state; none is built here."""
from __future__ import annotations

import json
import logging
import queue
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

log = logging.getLogger("tiktokwatch.overlay")

PAGES = {"goal": "Goal bar", "leaderboard": "Gifter leaderboard", "gifts": "Recent gifts"}

CSS = """
html,body{margin:0;background:transparent;font-family:'Segoe UI',Arial,sans-serif;color:#fff;overflow:hidden}
.box{margin:10px;padding:12px 16px;border-radius:14px;background:rgba(14,16,21,.72);backdrop-filter:blur(4px)}
.k{font-size:13px;letter-spacing:2px;text-transform:uppercase;color:__ACCENT2__;font-weight:600}
.row{display:flex;align-items:center;gap:10px;padding:5px 0;font-size:22px;font-weight:600}
.row .n{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.row .v{font-variant-numeric:tabular-nums}
.rank{width:30px;height:30px;border-radius:50%;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center;font-size:15px}
.row:first-of-type .rank{background:__ACCENT2__;color:#101014}
.track{height:18px;border-radius:9px;background:rgba(255,255,255,.18);overflow:hidden;margin-top:8px}
.fill{height:100%;border-radius:9px;background:linear-gradient(90deg,__ACCENT__,__ACCENT2__);width:0;transition:width .6s}
.big{font-size:30px;font-weight:700}.sub{font-size:15px;color:rgba(255,255,255,.75)}
.gift{animation:in .35s}@keyframes in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
"""

JS = """
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fmt=n=>Number(n||0).toLocaleString('en-US');
async function tick(){try{const r=await fetch('/api/state',{cache:'no-store'});draw(await r.json())}catch(e){}}
setInterval(tick,1000);tick();
"""

BODIES = {
    "goal": ("<div class='box'><div class='k' id='k'>Goal</div><div class='big'><span id='v'>0</span> <span class='sub' id='t'></span></div>"
             "<div class='track'><div class='fill' id='f'></div></div></div>",
             "function draw(s){const g=s.goal;document.getElementById('k').textContent=g.target?('Goal · '+g.kind):'Diamonds';"
             "document.getElementById('v').textContent=fmt(g.value);document.getElementById('t').textContent=g.target?('of '+fmt(g.target)):'';"
             "document.getElementById('f').style.width=(g.target?Math.min(100,g.value/g.target*100):0)+'%'}"),
    "leaderboard": ("<div class='box'><div class='k'>Top gifters</div><div id='rows'></div></div>",
                    "function draw(s){document.getElementById('rows').innerHTML=s.leaders.map((r,i)=>"
                    "`<div class='row'><div class='rank'>${i+1}</div><div class='n'>${esc(r.name)}</div><div class='v'>${fmt(r.diamonds)}</div></div>`).join('')}"),
    "gifts": ("<div class='box'><div class='k'>Latest gifts</div><div id='rows'></div></div>",
              "let last='';function draw(s){const k=JSON.stringify(s.gifts);if(k===last)return;last=k;document.getElementById('rows').innerHTML=s.gifts.map(g=>"
              "`<div class='row gift'><div class='n'>${esc(g.name)} · ${esc(g.gift)} ×${g.count}</div><div class='v'>${fmt(g.diamonds)}</div></div>`).join('')}"),
}


def page_html(name: str, accent: str = "#7C6CFF", accent2: str = "#22D3EE") -> str:
    """One overlay page, self-contained, with a see-through background for OBS."""
    body, script = BODIES[name]
    css = CSS.replace("__ACCENT__", accent).replace("__ACCENT2__", accent2)
    return (f"<!doctype html><html><head><meta charset='utf-8'><title>{PAGES[name]}</title><style>{css}</style></head>"
            f"<body>{body}<script>{JS}{script}</script></body></html>")


def index_html(port: int) -> str:
    links = "".join(f"<li><a href='/{k}'>{v}</a> &nbsp; <code>http://127.0.0.1:{port}/{k}</code></li>" for k, v in PAGES.items())
    return ("<!doctype html><html><head><meta charset='utf-8'><title>Overlays</title><style>body{font-family:Segoe UI,Arial,sans-serif;"
            "margin:30px;color:#1b1d26}code{background:#eef;padding:2px 6px;border-radius:4px}</style></head><body><h2>Overlays</h2>"
            "<p>Add one of these as a Browser source in OBS. They only work on this PC.</p><ul>" + links + "</ul>"
            f"<p>For other tools: <code>http://127.0.0.1:{port}/api/state</code> (what the pages show) and "
            f"<code>http://127.0.0.1:{port}/api/events</code> (gift-tier triggers as they happen).</p></body></html>")


def state_of(people: list[dict], gifts: list[dict], goal_kind: str, goal_target: int, follows: int, handle: str,
             rows: int = 5, recent: int = 6) -> dict:
    """What the overlays show. people: [{user, diamonds}] of the live so far; gifts: newest last."""
    lead = sorted((p for p in people if int(p.get("diamonds") or 0) > 0), key=lambda p: -int(p["diamonds"]))[:max(1, rows)]
    total = sum(int(p.get("diamonds") or 0) for p in people)

    def nm(u: dict | None) -> str:
        u = u or {}
        return (u.get("nickname") or "").strip() or ("@" + u["handle"] if u.get("handle") else "A viewer")
    return {"handle": handle, "goal": {"kind": goal_kind, "target": int(goal_target or 0), "value": total if goal_kind == "diamonds" else int(follows)},
            "leaders": [{"name": nm(p.get("user")), "diamonds": int(p["diamonds"])} for p in lead],
            "gifts": [{"name": nm(g.get("user")), "gift": str(g.get("gift") or "Gift"), "count": int(g.get("count") or 1),
                       "diamonds": int(g.get("diamonds") or 0)} for g in list(gifts)[-max(1, recent):][::-1]]}


class OverlayServer:
    """The server. state() is asked for on every request, so the pages always show the live as it is."""

    def __init__(self, port: int, state, colours=lambda: ("#7C6CFF", "#22D3EE")):
        self.port, self._state, self._colours = int(port), state, colours
        self._listeners: list[queue.Queue] = []
        self._lock = threading.Lock()
        self.recent_events: deque = deque(maxlen=50)
        self.httpd: ThreadingHTTPServer | None = None
        self.error = ""

    def start(self) -> bool:
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *_a):  # keep the app's log quiet
                pass

            def _send(self, code: int, kind: str, body: bytes) -> None:
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):  # noqa: N802 - the name the base class looks for
                path = self.path.split("?")[0].rstrip("/") or "/"
                try:
                    if path == "/":
                        self._send(200, "text/html; charset=utf-8", index_html(outer.port).encode())
                    elif path.lstrip("/") in PAGES:
                        self._send(200, "text/html; charset=utf-8", page_html(path.lstrip("/"), *outer._colours()).encode())
                    elif path == "/api/state":
                        self._send(200, "application/json", json.dumps(outer._state()).encode())
                    elif path == "/api/events":
                        self._events()
                    else:
                        self._send(404, "text/plain", b"not found")
                except (BrokenPipeError, ConnectionError):
                    pass
                except Exception:  # noqa: BLE001 - one bad request must not stop the server
                    log.exception("overlay request")

            def _events(self) -> None:
                q: queue.Queue = queue.Queue(maxsize=200)
                with outer._lock:
                    outer._listeners.append(q)
                try:
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream")
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    while True:
                        try:
                            ev = q.get(timeout=15)
                            self.wfile.write(f"event: {ev.get('type', 'event')}\ndata: {json.dumps(ev)}\n\n".encode())
                        except queue.Empty:
                            self.wfile.write(b": still here\n\n")  # keeps the connection open
                        self.wfile.flush()
                except (BrokenPipeError, ConnectionError, OSError):
                    pass
                finally:
                    with outer._lock:
                        if q in outer._listeners:
                            outer._listeners.remove(q)

        try:
            self.httpd = ThreadingHTTPServer(("127.0.0.1", self.port), H)  # this PC only
        except OSError as e:
            self.error = str(e)
            log.warning("overlays not started on port %s: %s", self.port, e)
            return False
        self.port = self.httpd.server_address[1]
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, name="overlay-server", daemon=True).start()
        log.info("overlays at http://127.0.0.1:%s/", self.port)
        return True

    def publish(self, event: dict) -> None:
        """Send an event to every tool listening on /api/events."""
        self.recent_events.append(event)
        with self._lock:
            for q in list(self._listeners):
                try:
                    q.put_nowait(event)
                except queue.Full:
                    pass

    def stop(self) -> None:
        if self.httpd is not None:
            try:
                self.httpd.shutdown()
                self.httpd.server_close()
            except Exception:  # noqa: BLE001
                pass
            self.httpd = None


def trigger_line(handle: str, user: dict | None, gift: str, count: int, diamonds: int, tier: int, ts: float | None = None) -> dict:
    """The record written for a gift that reached a tier."""
    u = user or {}
    return {"type": "gift_tier", "ts": ts or time.time(), "host": handle, "tier": int(tier), "diamonds": int(diamonds), "gift": str(gift or "Gift"),
            "count": int(count or 1), "user": {"handle": u.get("handle") or "", "nickname": u.get("nickname") or ""}}
