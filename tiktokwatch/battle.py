"""Battles (host against host): the running score TikTok sends to every viewer, turned into a
scoreboard for the live viewer and a record for replays and reports. No Qt here.

TikTok sends two messages. One announces a battle: who is in it, when it started and how long
it runs. The other arrives every time the score moves and carries each host's points and their
top supporters in this battle."""
from __future__ import annotations

from typing import Any

ENDED_WORDS = ("FINISH", "END", "PUNISH", "CANCEL", "CLOSE")


def _int(v: Any) -> int:
    try:
        return int(v or 0)
    except (TypeError, ValueError):
        return 0


def _pairs(m: Any) -> list[tuple[str, dict]]:
    """TikTok's maps arrive either as {key: value} or as [{key, value}]."""
    if isinstance(m, dict):
        return [(str(k), v if isinstance(v, dict) else {}) for k, v in m.items()]
    if isinstance(m, list):
        return [(str(x.get("key")), x.get("value") if isinstance(x.get("value"), dict) else {})
                for x in m if isinstance(x, dict) and x.get("key") is not None]
    return []


def parse_battle(d: dict) -> dict | None:
    """The 'battle' message as {id, action, status, start, duration, hosts: {id: {id, handle, nickname}}}."""
    bid = str(d.get("battleId") or d.get("battle_id") or "")
    if not bid or bid == "0":
        return None
    s = d.get("battleSettings") or d.get("battle_settings") or {}
    hosts: dict[str, dict] = {}
    for key, val in _pairs(d.get("anchorsInfo") or d.get("anchors_info")):
        u = val.get("user") or {}
        uid = str(u.get("userId") or u.get("user_id") or key)
        hosts[uid] = {"id": uid, "handle": u.get("displayId") or u.get("display_id") or "",
                      "nickname": u.get("nickName") or u.get("nick_name") or u.get("nickname") or ""}
    start_ms = _int(s.get("startTimeMs") or s.get("start_time_ms"))
    return {"id": bid, "action": str(d.get("action") or ""), "status": str(s.get("status") or ""),
            "start": start_ms / 1000 if start_ms else 0.0, "duration": _int(s.get("duration")), "hosts": hosts}


def parse_armies(d: dict) -> dict | None:
    """The 'score moved' message as {id, status, start, duration, scores: {host id: {score, top: [...]}}}."""
    bid = str(d.get("battleId") or d.get("battle_id") or "")
    if not bid or bid == "0":
        return None
    scores: dict[str, dict] = {}
    for key, val in _pairs(d.get("armies")):
        hid = str(val.get("anchorIdStr") or val.get("anchor_id_str") or key)
        top = [{"id": str(a.get("userIdStr") or a.get("userId") or a.get("user_id") or ""),
                "nickname": a.get("nickname") or a.get("nickName") or "", "score": _int(a.get("score"))}
               for a in (val.get("userArmies") or val.get("user_armies") or []) if isinstance(a, dict)]
        scores[hid] = {"score": _int(val.get("hostscore") if "hostscore" in val else val.get("host_score")), "top": top}
    s = d.get("battleSettings") or d.get("battle_settings") or {}
    start_ms = _int(s.get("startTimeMs") or s.get("start_time_ms"))
    return {"id": bid, "status": str(s.get("status") or ""), "start": start_ms / 1000 if start_ms else 0.0,
            "duration": _int(s.get("duration")), "scores": scores}


def _is_ended(*words: str) -> bool:
    text = " ".join(words).upper()
    return any(w in text for w in ENDED_WORDS)


class BattleTracker:
    """Keeps the current battle of one live room and says when there is something worth showing or saving."""

    def __init__(self, host_id: str = "", host_handle: str = "", log_every: float = 5.0):
        self.host_id, self.host_handle = str(host_id or ""), (host_handle or "").lower()
        self.log_every = log_every
        self.cur: dict | None = None
        self._last_log = 0.0
        self._last_logged: tuple | None = None

    def _mine(self, side: dict) -> bool:
        return bool((self.host_id and side["id"] == self.host_id) or
                    (self.host_handle and (side.get("handle") or "").lower() == self.host_handle))

    def _open(self, bid: str, now: float) -> dict:
        if self.cur is None or self.cur["id"] != bid:
            self.cur = {"id": bid, "status": "running", "start": now, "duration": 0, "sides": {}, "seen": now}
            self._last_logged = None
        return self.cur

    def on_battle(self, d: dict, now: float) -> dict | None:
        p = parse_battle(d)
        if p is None:
            return None
        b = self._open(p["id"], now)
        if p["start"]:
            b["start"] = p["start"]
        if p["duration"]:
            b["duration"] = p["duration"]
        for hid, h in p["hosts"].items():
            side = b["sides"].setdefault(hid, {"id": hid, "handle": "", "nickname": "", "score": 0, "top": []})
            side["handle"] = h["handle"] or side["handle"]
            side["nickname"] = h["nickname"] or side["nickname"]
        if _is_ended(p["action"], p["status"]):
            b["status"] = "ended"
            b["end"] = now
        return self.state(now)

    def on_armies(self, d: dict, now: float) -> dict | None:
        p = parse_armies(d)
        if p is None:
            return None
        b = self._open(p["id"], now)
        if p["start"]:
            b["start"] = p["start"]
        if p["duration"]:
            b["duration"] = p["duration"]
        for hid, sc in p["scores"].items():
            side = b["sides"].setdefault(hid, {"id": hid, "handle": "", "nickname": "", "score": 0, "top": []})
            side["score"] = sc["score"]
            side["top"] = sc["top"][:3]
        if _is_ended(p["status"]) and b["status"] != "ended":
            b["status"] = "ended"
            b["end"] = now
        b["seen"] = now
        return self.state(now)

    def name_host(self, user: dict) -> None:
        """Fill in a host's @username when it turns up elsewhere (the battle message may lack it)."""
        if self.cur and str(user.get("id") or "") in self.cur["sides"]:
            side = self.cur["sides"][str(user["id"])]
            side["handle"] = side["handle"] or user.get("handle") or ""
            side["nickname"] = side["nickname"] or user.get("nickname") or ""

    def state(self, now: float) -> dict | None:
        """What a scoreboard needs: both sides (ours first), who leads and how long is left."""
        b = self.cur
        if b is None:
            return None
        sides = [dict(s, mine=self._mine(s)) for s in b["sides"].values()]
        sides.sort(key=lambda s: (not s["mine"], -s["score"]))
        ends = b["start"] + b["duration"] if b["duration"] else 0.0
        status = b["status"]
        if status == "running" and ends and now > ends + 2:
            status = "ended"  # the clock ran out even if TikTok's closing message was missed
        return {"id": b["id"], "status": status, "start": b["start"], "duration": b["duration"], "ends": ends,
                "left": max(0.0, ends - now) if ends and status == "running" else 0.0, "sides": sides}

    def record(self, now: float, force: bool = False) -> dict | None:
        """A line for the chat log: at most one every few seconds, and always when the battle ends."""
        st = self.state(now)
        if st is None or not st["sides"]:
            return None
        key = (st["id"], st["status"], tuple((s["id"], s["score"]) for s in st["sides"]))
        if key == self._last_logged:
            return None
        ended = st["status"] == "ended"
        if not (force or ended or now - self._last_log >= self.log_every):
            return None
        self._last_log, self._last_logged = now, key
        return {"t": "battle", "ts": now, "id": st["id"], "status": st["status"], "start": st["start"],
                "duration": st["duration"],
                "sides": [{k: s[k] for k in ("id", "handle", "nickname", "score", "top", "mine")} for s in st["sides"]]}


def result_of(sides: list[dict]) -> str:
    """'won', 'lost' or 'draw' from our point of view; '' when we cannot tell which side is ours."""
    mine = [s for s in sides if s.get("mine")]
    others = [s for s in sides if not s.get("mine")]
    if not mine or not others:
        return ""
    a, b = max(s["score"] for s in mine), max(s["score"] for s in others)
    return "won" if a > b else "lost" if a < b else "draw"


def battles_from_events(events: list[dict]) -> list[dict]:
    """Every battle of a broadcast, oldest first:
    {id, start, end, duration, sides (final), mine, theirs, result, opponent, series: [(ts, mine, theirs)]}."""
    out: dict[str, dict] = {}
    for e in events:
        if e.get("t") != "battle" or not e.get("id"):
            continue
        sides = [s for s in (e.get("sides") or []) if isinstance(s, dict)]
        b = out.setdefault(e["id"], {"id": e["id"], "start": e.get("start") or e["ts"], "end": e["ts"],
                                     "duration": e.get("duration") or 0, "sides": sides, "series": [], "status": "running"})
        if e.get("start"):
            b["start"] = e["start"]
        b["end"] = max(b["end"], e["ts"])
        b["duration"] = e.get("duration") or b["duration"]
        b["status"] = e.get("status") or b["status"]
        if sides:
            # keep names learnt earlier: a later record may carry scores only
            known = {s["id"]: s for s in b["sides"]}
            for s in sides:
                old = known.get(s["id"], {})
                s["handle"] = s.get("handle") or old.get("handle", "")
                s["nickname"] = s.get("nickname") or old.get("nickname", "")
            b["sides"] = sides
        mine = max((s["score"] for s in sides if s.get("mine")), default=0)
        theirs = max((s["score"] for s in sides if not s.get("mine")), default=0)
        b["series"].append((e["ts"], mine, theirs))
    rows = sorted(out.values(), key=lambda b: b["start"])
    for b in rows:
        b["mine"] = max((s["score"] for s in b["sides"] if s.get("mine")), default=0)
        b["theirs"] = max((s["score"] for s in b["sides"] if not s.get("mine")), default=0)
        over = b["status"] == "ended" or (b["duration"] and b["end"] >= b["start"] + b["duration"] - 5)
        b["status"] = "ended" if over else "running"
        b["result"] = result_of(b["sides"]) if over else ""  # a battle still running has no winner yet
        opp = [s for s in b["sides"] if not s.get("mine")]
        b["opponent"] = ", ".join((s.get("nickname") or ("@" + s["handle"] if s.get("handle") else "host")) for s in opp)
        if b["duration"]:
            b["end"] = min(max(b["end"], b["start"]), b["start"] + b["duration"] + 30)
    return rows


def state_at(battles: list[dict], ts: float) -> dict | None:
    """The scoreboard as it stood at time `ts`: for replays. None when no battle was on."""
    for b in battles:
        if b["start"] - 1 <= ts <= b["end"] + 20:
            mine = theirs = 0
            for t, m, o in b["series"]:
                if t > ts:
                    break
                mine, theirs = m, o
            return {"id": b["id"], "mine": mine, "theirs": theirs, "opponent": b["opponent"],
                    "left": max(0.0, b["start"] + b["duration"] - ts) if b["duration"] else 0.0,
                    "over": ts >= b["end"], "result": b["result"] if ts >= b["end"] else ""}
    return None
