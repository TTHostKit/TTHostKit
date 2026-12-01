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


def _supporters(lst) -> list[dict]:
    return [{"id": str(a.get("userIdStr") or a.get("userId") or a.get("user_id") or ""),
             "nickname": a.get("nickname") or a.get("nickName") or "", "score": _int(a.get("score"))}
            for a in (lst or []) if isinstance(a, dict)]


def _teams(lst) -> list[dict]:
    """TikTok's team list as [{id, score, members: [{id, score}], top: [supporters], result}].
    Works for the running score ('teamArmies') and the final one ('teamBattleResult')."""
    out = []
    for t in lst or []:
        if not isinstance(t, dict):
            continue
        tid = str(t.get("teamId") or t.get("team_id") or "")
        if not tid:
            continue
        members = [{"id": str(m.get("userIdStr") or m.get("userId") or m.get("user_id") or ""), "score": _int(m.get("score"))}
                   for m in (t.get("teamUser") or t.get("team_user") or []) if isinstance(m, dict)]
        ua = t.get("userArmies") or t.get("user_armies") or {}
        score = t.get("teamTotalScore") if "teamTotalScore" in t else t.get("team_total_score")
        if score is None:
            score = t.get("totalScore") if "totalScore" in t else t.get("total_score")
        out.append({"id": tid, "score": _int(score) or sum(m["score"] for m in members), "members": [m for m in members if m["id"]],
                    "top": _supporters(ua.get("userArmies") or ua.get("user_armies")), "result": _int(t.get("result"))})
    return out


def parse_battle(d: dict) -> dict | None:
    """The 'battle' message as {id, action, status, type, start, duration, hosts: {id: {id, handle, nickname}},
    teams: [...] (empty unless it is a team battle)}."""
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
    teams = _teams(d.get("teamArmies") or d.get("team_armies")) or _teams(d.get("teamBattleResult") or d.get("team_battle_result"))
    return {"id": bid, "action": str(d.get("action") or ""), "status": str(s.get("status") or ""),
            "type": str(s.get("battleType") or s.get("battle_type") or ""),
            "start": start_ms / 1000 if start_ms else 0.0, "duration": _int(s.get("duration")), "hosts": hosts, "teams": teams}


def parse_armies(d: dict) -> dict | None:
    """The 'score moved' message as {id, status, type, start, duration, scores: {host id: {score, top}}, teams: [...]}.

    In a team battle TikTok files each team's score under one of its members (a different one from
    message to message), so `scores` is not to be trusted there: `teams` is what counts."""
    bid = str(d.get("battleId") or d.get("battle_id") or "")
    if not bid or bid == "0":
        return None
    scores: dict[str, dict] = {}
    for key, val in _pairs(d.get("armies")):
        hid = str(key) if len(str(key)) > 6 else str(val.get("anchorIdStr") or val.get("anchor_id_str") or key)
        scores[hid] = {"score": _int(val.get("hostscore") if "hostscore" in val else val.get("host_score")),
                       "top": _supporters(val.get("userArmies") or val.get("user_armies"))}
    s = d.get("battleSettings") or d.get("battle_settings") or {}
    start_ms = _int(s.get("startTimeMs") or s.get("start_time_ms"))
    return {"id": bid, "status": str(s.get("status") or ""), "type": str(s.get("battleType") or s.get("battle_type") or ""),
            "start": start_ms / 1000 if start_ms else 0.0, "duration": _int(s.get("duration")), "scores": scores,
            "teams": _teams(d.get("teamArmies") or d.get("team_armies"))}


def _is_ended(*words: str) -> bool:
    text = " ".join(words).upper()
    return any(w in text for w in ENDED_WORDS)


def host_name(h: dict) -> str:
    """A host's name; one TikTok has not named yet shows as 'Host' with the end of their id, so
    two unnamed hosts can still be told apart."""
    if h.get("nickname"):
        return h["nickname"]
    if h.get("handle"):
        return "@" + h["handle"]
    tail = str(h.get("id") or "")[-4:]
    return f"Host {tail}" if tail.isdigit() else "Host"


def side_name(s: dict) -> str:
    """What to call a side: a host, or a team as 'A & B'."""
    members = s.get("members") or []
    if len(members) > 1 or (members and s.get("team")):
        return " & ".join(host_name(m) for m in members)
    return s.get("nickname") or (("@" + s["handle"]) if s.get("handle") else host_name(s))


class BattleTracker:
    """Keeps the current battle of one live room and says when there is something worth showing or saving.

    A battle is a set of sides. A side is one host, or a team of hosts whose scores add up. There can
    be two sides or more, and any number of hosts in a team: TikTok says which it is, nothing is assumed."""

    def __init__(self, host_id: str = "", host_handle: str = "", log_every: float = 5.0):
        self.host_id, self.host_handle = str(host_id or ""), (host_handle or "").lower()
        self.log_every = log_every
        self.cur: dict | None = None
        self.names: dict[str, dict] = {}  # hosts named in any battle of this live: battles repeat with the same people
        self._last_log = 0.0
        self._last_logged: tuple | None = None

    def _is_me(self, uid: str, handle: str = "") -> bool:
        return bool((self.host_id and uid == self.host_id) or (self.host_handle and (handle or "").lower() == self.host_handle))

    def _open(self, bid: str, now: float) -> dict:
        if self.cur is None or self.cur["id"] != bid:
            self.cur = {"id": bid, "status": "running", "start": now, "duration": 0, "type": "",
                        "hosts": {k: dict(v) for k, v in self.names.items()}, "scores": {}, "teams": [], "seen": now}
            self._last_logged = None
        return self.cur

    def _common(self, b: dict, p: dict, now: float) -> None:
        if p["start"]:
            b["start"] = p["start"]
        if p["duration"]:
            b["duration"] = p["duration"]
        if p.get("type"):
            b["type"] = p["type"]
        if p.get("teams"):
            b["teams"] = p["teams"]
        b["seen"] = now

    def on_battle(self, d: dict, now: float) -> dict | None:
        p = parse_battle(d)
        if p is None:
            return None
        b = self._open(p["id"], now)
        self._common(b, p, now)
        for hid, h in p["hosts"].items():
            cur = b["hosts"].setdefault(hid, {"id": hid, "handle": "", "nickname": ""})
            cur["handle"] = h["handle"] or cur["handle"]
            cur["nickname"] = h["nickname"] or cur["nickname"]
            if cur["handle"] or cur["nickname"]:
                self.names[hid] = dict(cur)
        if _is_ended(p["action"], p["status"]):
            b["status"] = "ended"
            b["end"] = now
        return self.state(now)

    def on_armies(self, d: dict, now: float) -> dict | None:
        p = parse_armies(d)
        if p is None:
            return None
        b = self._open(p["id"], now)
        self._common(b, p, now)
        if not p["teams"]:
            for hid, sc in p["scores"].items():
                b["scores"][hid] = {"score": sc["score"], "top": sc["top"][:3]}
        if _is_ended(p["status"]) and b["status"] != "ended":
            b["status"] = "ended"
            b["end"] = now
        return self.state(now)

    def name_host(self, user: dict) -> None:
        """Fill in a host's name when it turns up elsewhere (the battle message may lack it)."""
        uid = str(user.get("id") or "")
        if self.cur and uid:
            cur = self.cur["hosts"].setdefault(uid, {"id": uid, "handle": "", "nickname": ""})
            cur["handle"] = cur["handle"] or user.get("handle") or ""
            cur["nickname"] = cur["nickname"] or user.get("nickname") or ""
            if cur["handle"] or cur["nickname"]:
                self.names[uid] = dict(cur)

    def unnamed(self) -> list[str]:
        """Host ids in the current battle that still have no name."""
        if not self.cur:
            return []
        ids = set(self.cur["scores"]) | {m["id"] for t in self.cur["teams"] for m in t["members"]}
        return [i for i in ids if not (self.cur["hosts"].get(i, {}).get("nickname") or self.cur["hosts"].get(i, {}).get("handle"))]

    def _sides(self) -> list[dict]:
        b = self.cur
        hosts = b["hosts"]

        def who(uid: str) -> dict:
            h = hosts.get(uid) or {}
            return {"id": uid, "handle": h.get("handle", ""), "nickname": h.get("nickname", ""),
                    "mine": self._is_me(uid, h.get("handle", ""))}

        if b["teams"]:
            sides = []
            for t in b["teams"]:
                members = [dict(who(m["id"]), score=m["score"]) for m in t["members"]]
                members.sort(key=lambda m: (not m["mine"], -m["score"]))
                side = {"id": "team:" + t["id"], "team": True, "handle": "", "score": t["score"], "top": t["top"][:3],
                        "members": members, "mine": any(m["mine"] for m in members)}
                side["nickname"] = side_name(side)
                sides.append(side)
            return sides
        ids = list(b["scores"]) or list(hosts)
        return [dict(who(i), score=(b["scores"].get(i) or {}).get("score", 0), top=(b["scores"].get(i) or {}).get("top", []),
                     team=False, members=[]) for i in ids]

    def state(self, now: float) -> dict | None:
        """What a scoreboard needs: the sides (ours first, then by score), and how long is left."""
        b = self.cur
        if b is None:
            return None
        sides = self._sides()
        sides.sort(key=lambda s: (not s["mine"], -s["score"]))
        ends = b["start"] + b["duration"] if b["duration"] else 0.0
        status = b["status"]
        if status == "running" and ends and now > ends + 2:
            status = "ended"  # the clock ran out even if TikTok's closing message was missed
        return {"id": b["id"], "status": status, "start": b["start"], "duration": b["duration"], "ends": ends,
                "type": b["type"], "team": bool(b["teams"]),
                "left": max(0.0, ends - now) if ends and status == "running" else 0.0, "sides": sides}

    def record(self, now: float, force: bool = False) -> dict | None:
        """A line for the chat log: at most one every few seconds, and always when the battle ends."""
        st = self.state(now)
        if st is None or len(st["sides"]) < 2:
            return None
        key = (st["id"], st["status"], tuple((s["id"], s["score"]) for s in st["sides"]))
        if key == self._last_logged:
            return None
        ended = st["status"] == "ended"
        if not (force or ended or now - self._last_log >= self.log_every):
            return None
        self._last_log, self._last_logged = now, key
        return {"t": "battle", "ts": now, "id": st["id"], "status": st["status"], "start": st["start"],
                "duration": st["duration"], "type": st["type"], "team": st["team"],
                "sides": [{k: s.get(k) for k in ("id", "handle", "nickname", "score", "top", "mine", "team", "members")}
                          for s in st["sides"]]}


def repair_sides(sides: list[dict]) -> list[dict]:
    """Lines saved by versions before 1.7.1 filed a team battle's scores under 'side 1' and 'side 2'
    and left the hosts on zero. Keep the sides that carry the scores and call them teams."""
    odd = [s for s in sides if len(str(s.get("id") or "")) <= 3 and str(s.get("id") or "").isdigit()]
    if len(sides) > 2 and len(odd) >= 2:
        return [dict(s, team=True, members=[], nickname=s.get("nickname") or f"Team {s['id']}", mine=False) for s in odd]
    return sides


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
        sides = repair_sides([s for s in (e.get("sides") or []) if isinstance(s, dict)])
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
        b["opponent"] = ", ".join(side_name(s) for s in opp)
        if b["duration"]:
            b["end"] = min(max(b["end"], b["start"]), b["start"] + b["duration"] + 30)
    return rows


BATTLE_GRACE = 5.0  # a gift sent as a battle ends is logged a moment after its last score line


def in_battle(ts: float, battles: list, grace: float = BATTLE_GRACE) -> bool:
    """Whether a gift at ts counts as given during a battle. battles: battles_from_events rows, or
    (start, end) pairs. Every screen uses this one rule, so their battle shares agree."""
    for x in battles:
        start, end = (x["start"], x["end"]) if isinstance(x, dict) else (x[0], x[1])
        if start <= ts <= end + grace:
            return True
    return False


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


# -- multi-guest games: a score for everyone on screen -------------------------------------------
def parse_tickets(d: dict) -> dict | None:
    """The 'points of everyone on screen' message as {match_id, play_id, total, scores: [{id, score, rank, target}]}.

    TikTok carries several numbers per person (points in this room, a match total, a game score).
    The one shown is the game score when a game is on, else the match total, else the room points."""
    n = d.get("fanTicketRoomNotice") or d.get("fan_ticket_room_notice") or d
    lst = n.get("userFanTicket") or n.get("user_fan_ticket") or []
    if not isinstance(lst, list) or not lst:
        return None
    match_id = str(n.get("matchId") or n.get("match_id") or "")
    play_id = str(n.get("playId") or n.get("play_id") or "")
    scores = []
    for x in lst:
        if not isinstance(x, dict):
            continue
        uid = str(x.get("userId") or x.get("user_id") or "")
        if not uid or uid == "0":
            continue
        play = x.get("playInfo") or x.get("play_info") or {}
        ticket = _int(x.get("fanTicket") if "fanTicket" in x else x.get("fan_ticket"))
        match = _int(x.get("matchTotalScore") if "matchTotalScore" in x else x.get("match_total_score"))
        game = _int(play.get("score"))
        score = game if game else match if match else ticket
        rank = _int(play.get("rank")) or _int(x.get("matchRank") or x.get("match_rank")) or _int(x.get("topGuestRank") or x.get("top_guest_rank"))
        scores.append({"id": uid, "score": score, "rank": rank, "target": _int(play.get("targetScore") or play.get("target_score")),
                       "points": ticket, "match_total": match, "game": game})
    if not scores:
        return None
    return {"match_id": match_id if match_id != "0" else "", "play_id": play_id if play_id != "0" else "",
            "total": _int(n.get("totalLinkmicFanTicket") or n.get("total_linkmic_fan_ticket")), "scores": scores}


class GuestScores:
    """The running score of everyone on screen in a multi-guest live."""

    def __init__(self, host_id: str = "", log_every: float = 5.0):
        self.host_id = str(host_id or "")
        self.log_every = log_every
        self.cur: dict | None = None
        self._last_log = 0.0
        self._last_logged: tuple | None = None

    def update(self, d: dict, now: float, namer=None) -> dict | None:
        """Take one message; returns the standings, best first. `namer(user id)` gives {handle, nickname}."""
        p = parse_tickets(d)
        if p is None:
            return None
        rows = []
        for s in p["scores"]:
            who = (namer(s["id"]) if namer else None) or {}
            rows.append({"id": s["id"], "handle": who.get("handle") or "", "nickname": who.get("nickname") or "",
                         "score": s["score"], "rank": s["rank"], "target": s["target"],
                         "host": bool(self.host_id and s["id"] == self.host_id)})
        rows.sort(key=lambda r: (-r["score"], r["rank"] or 99))
        for i, r in enumerate(rows, 1):
            r["place"] = i
        self.cur = {"match_id": p["match_id"], "play_id": p["play_id"], "total": p["total"] or sum(r["score"] for r in rows),
                    "rows": rows, "ts": now, "active": any(r["score"] > 0 for r in rows)}
        return self.cur

    def record(self, now: float) -> dict | None:
        """A line for the chat log: at most one every few seconds, and only when a score moved."""
        st = self.cur
        if st is None or not st["active"]:
            return None
        key = (st["match_id"], st["play_id"], tuple((r["id"], r["score"]) for r in st["rows"]))
        if key == self._last_logged or now - self._last_log < self.log_every:
            return None
        self._last_log, self._last_logged = now, key
        return {"t": "scores", "ts": now, "match_id": st["match_id"], "play_id": st["play_id"], "total": st["total"],
                "rows": [{k: r[k] for k in ("id", "handle", "nickname", "score", "rank", "host")} for r in st["rows"]]}


def scores_at(events: list[dict], ts: float) -> dict | None:
    """The on-screen standings as they stood at `ts` (for replays); None before the first one or
    more than two minutes after the last."""
    last = None
    for e in events:
        if e.get("t") != "scores":
            continue
        if e["ts"] > ts:
            break
        last = e
    if last is None or ts - last["ts"] > 120:
        return None
    return last


def final_scores(events: list[dict]) -> list[dict]:
    """The last standings of each game in a live, oldest first: [{ts, match_id, play_id, total, rows}].
    A new game starts when the match or game id changes, or when the scores drop back."""
    out: list[dict] = []
    prev = None
    for e in events:
        if e.get("t") != "scores":
            continue
        total = sum(r.get("score") or 0 for r in e.get("rows") or [])
        same = prev is not None and (e.get("match_id"), e.get("play_id")) == (prev.get("match_id"), prev.get("play_id")) \
            and total >= prev["_total"] * 0.5
        rec = dict(e, _total=total, start=(out[-1]["start"] if same and out else e["ts"]))
        if same and out:
            out[-1] = rec
        else:
            out.append(rec)
        prev = rec
    for r in out:
        r.pop("_total", None)
    return out


def battle_records(events: list[dict]) -> list[dict]:
    """The saved battle lines of a live, in time order (for board_at)."""
    return sorted((e for e in events if e.get("t") == "battle" and e.get("id")), key=lambda e: e["ts"])


def board_at(records: list[dict], ts_list: list[float], ts: float) -> dict | None:
    """The battle bar as it stood at `ts`, in the same shape the live viewer draws:
    {status, sides: [{nickname, handle, score, top, mine}], ends, left, replay: True}.
    None when no battle was on (or it ended more than 20 seconds earlier)."""
    import bisect
    i = bisect.bisect_right(ts_list, ts) - 1
    if i < 0:
        return None
    r = records[i]
    start, dur = r.get("start") or r["ts"], r.get("duration") or 0
    ends = start + dur if dur else 0.0
    ended = r.get("status") == "ended" or (ends and ts > ends)
    if ended and ts - max(r["ts"], ends or r["ts"]) > 20:
        return None  # the result stays up for a moment, then the bar goes
    if not ended and ends == 0.0 and ts - r["ts"] > 120:
        return None
    sides = repair_sides([dict(s) for s in (r.get("sides") or []) if isinstance(s, dict)])
    if len(sides) < 2:
        return None
    # names learnt in an earlier line of the same battle
    for j in range(i - 1, max(-1, i - 40), -1):
        if records[j]["id"] != r["id"]:
            break
        known = {s.get("id"): s for s in records[j].get("sides") or []}
        for s in sides:
            old = known.get(s.get("id")) or {}
            s["nickname"] = s.get("nickname") or old.get("nickname", "")
            s["handle"] = s.get("handle") or old.get("handle", "")
    sides.sort(key=lambda s: (not s.get("mine"), -(s.get("score") or 0)))
    return {"id": r["id"], "status": "ended" if ended else "running", "sides": sides, "ends": ends,
            "team": any(x.get("team") for x in sides),
            "left": max(0.0, ends - ts) if ends and not ended else 0.0, "replay": True}


def ranking_at(rank_events: list[dict], ts_list: list[float], ts: float) -> list[dict]:
    """Everyone TikTok had ranked up to `ts`, best score first: the same growing list the live viewer keeps."""
    import bisect
    best: dict[str, dict] = {}
    for e in rank_events[:bisect.bisect_right(ts_list, ts)]:
        for x in e.get("top") or []:
            k = str(x.get("id") or x.get("handle") or "")
            if not k:
                continue
            sc = _int(x.get("score"))
            if k not in best or sc >= _int(best[k].get("score")):
                best[k] = dict(x, score=sc)
    return sorted(best.values(), key=lambda r: -_int(r.get("score")))
