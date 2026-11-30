"""Battle scoreboard: parsing TikTok's messages (shape taken from a real capture, names invented)."""
from tiktokwatch import battle

HOST, RIVAL = "1001", "2002"


def battle_msg(action="OPEN", status="BATTLE_STARTED"):
    return {"battleId": "777", "action": action,
            "battleSettings": {"battleId": "777", "startTimeMs": "1000000000", "duration": 300, "status": status},
            "anchorsInfo": [{"key": HOST, "value": {"user": {"userId": HOST, "nickName": "Host", "displayId": "host.demo"}}},
                            {"key": RIVAL, "value": {"user": {"userId": RIVAL, "nickName": "Rival", "displayId": "rival.demo"}}}]}


def armies_msg(mine, theirs, status="BATTLE_STARTED"):
    return {"battleId": "777",
            "armies": {RIVAL: {"hostscore": str(theirs), "anchorIdStr": RIVAL,
                               "userArmies": [{"userId": "9", "userIdStr": "9", "score": "3", "nickname": "Fan R"}]},
                       HOST: {"hostscore": str(mine), "anchorIdStr": HOST,
                              "userArmies": [{"userIdStr": "5", "score": "70", "nickname": "Fan A"},
                                             {"userIdStr": "6", "score": "20", "nickname": "Fan B"}]}},
            "battleSettings": {"startTimeMs": "1000000000", "duration": 300, "status": status}}


def test_parsing_real_shapes():
    b = battle.parse_battle(battle_msg())
    assert b["id"] == "777" and b["start"] == 1_000_000.0 and b["duration"] == 300
    assert b["hosts"][HOST] == {"id": HOST, "handle": "host.demo", "nickname": "Host"}
    a = battle.parse_armies(armies_msg(120, 45))
    assert a["scores"][HOST]["score"] == 120 and a["scores"][RIVAL]["score"] == 45
    assert a["scores"][HOST]["top"][0] == {"id": "5", "nickname": "Fan A", "score": 70}
    assert battle.parse_battle({}) is None and battle.parse_armies({"battleId": "0"}) is None


def test_tracker_scoreboard_and_log_throttle():
    t0 = 1_000_000.0
    tr = battle.BattleTracker(host_id=HOST, host_handle="host.demo", log_every=5)
    st = tr.on_battle(battle_msg(), t0 + 1)
    assert [s["nickname"] for s in st["sides"]] == ["Host", "Rival"] and st["sides"][0]["mine"]
    assert st["status"] == "running" and round(st["left"]) == 299
    assert tr.record(t0 + 1, force=True)["sides"][0]["score"] == 0
    st = tr.on_armies(armies_msg(120, 45), t0 + 2)
    assert (st["sides"][0]["score"], st["sides"][1]["score"]) == (120, 45)
    assert tr.record(t0 + 2) is None            # too soon after the last line
    rec = tr.record(t0 + 7)
    assert rec["t"] == "battle" and rec["sides"][0]["top"][0]["nickname"] == "Fan A"
    assert tr.record(t0 + 20) is None           # nothing changed: nothing to save
    tr.on_armies(armies_msg(200, 260), t0 + 30)
    end = tr.on_battle(battle_msg("FINISH", "BATTLE_FINISHED"), t0 + 300)
    assert end["status"] == "ended"
    assert tr.record(t0 + 300)["status"] == "ended"  # the end is always saved
    # a battle whose closing message was missed still ends when its clock runs out
    tr2 = battle.BattleTracker(host_id=HOST)
    tr2.on_armies(armies_msg(1, 2), t0 + 5)
    assert tr2.state(t0 + 10)["status"] == "running" and tr2.state(t0 + 400)["status"] == "ended"


def test_battles_from_log_and_state_at():
    t0 = 1_000_000.0
    tr = battle.BattleTracker(host_id=HOST, log_every=5)
    log = []
    tr.on_battle(battle_msg(), t0)
    log.append(tr.record(t0, force=True))
    for dt, m, o in ((10, 50, 20), (60, 90, 140), (200, 400, 380)):
        tr.on_armies(armies_msg(m, o), t0 + dt)
        log.append(tr.record(t0 + dt))
    tr.on_battle(battle_msg("FINISH", "BATTLE_FINISHED"), t0 + 300)
    log.append(tr.record(t0 + 300))
    log = [r for r in log if r]
    bs = battle.battles_from_events(log + [{"t": "comment", "ts": t0 + 5}])
    assert len(bs) == 1
    b = bs[0]
    assert (b["mine"], b["theirs"], b["result"], b["opponent"]) == (400, 380, "won", "Rival")
    assert len(b["series"]) == len(log)
    assert battle.state_at(bs, t0 + 70) == {"id": "777", "mine": 90, "theirs": 140, "opponent": "Rival",
                                           "left": 230.0, "over": False, "result": ""}
    assert battle.state_at(bs, t0 + 305)["result"] == "won"
    assert battle.state_at(bs, t0 + 2000) is None
    assert battle.result_of([{"score": 1, "mine": False}]) == ""  # we cannot tell which side is ours


def tickets(scores, match_id="55", play=False):
    rows = []
    for uid, pts in scores:
        x = {"userId": uid, "fanTicket": str(pts), "matchTotalScore": "0", "matchRank": 0}
        if play:
            x["playInfo"] = {"score": pts * 2, "rank": 0, "targetScore": 1000}
        rows.append(x)
    return {"fanTicketRoomNotice": {"userFanTicket": rows, "matchId": match_id, "totalLinkmicFanTicket": str(sum(p for _u, p in scores))}}


def test_guest_scores_standings_and_log():
    t0 = 1_000_000.0
    names = {"1": {"handle": "host.demo", "nickname": "Host"}, "2": {"handle": "ana.demo", "nickname": "Ana"}}
    gs = battle.GuestScores(host_id="1", log_every=5)
    st = gs.update(tickets([("1", 50), ("2", 300), ("3", 120)]), t0, names.get)
    assert [(r["place"], r["id"], r["score"]) for r in st["rows"]] == [(1, "2", 300), (2, "3", 120), (3, "1", 50)]
    assert st["rows"][0]["nickname"] == "Ana" and st["rows"][2]["host"] and st["rows"][1]["nickname"] == ""
    assert st["total"] == 470 and st["active"]
    rec = gs.record(t0 + 6)
    assert rec["t"] == "scores" and rec["rows"][0] == {"id": "2", "handle": "ana.demo", "nickname": "Ana", "score": 300,
                                                         "rank": 0, "host": False}
    assert gs.record(t0 + 7) is None                       # nothing moved: nothing saved
    gs.update(tickets([("1", 60), ("2", 300), ("3", 120)]), t0 + 8, names.get)
    assert gs.record(t0 + 9) is None and gs.record(t0 + 12) is not None    # at most one line every few seconds
    game = battle.parse_tickets(tickets([("1", 10)], play=True))
    assert game["scores"][0]["score"] == 20 and game["scores"][0]["target"] == 1000   # a game score wins over room points
    assert battle.parse_tickets({}) is None and battle.GuestScores().update({}, t0) is None
    quiet = battle.GuestScores()
    quiet.update(tickets([("1", 0), ("2", 0)]), t0)
    assert quiet.record(t0 + 60) is None                   # everyone on zero: not a game worth saving


def test_scores_in_replay_and_final_standings():
    t0 = 2_000_000.0
    ev = [{"t": "scores", "ts": t0 + 10, "match_id": "a", "play_id": "", "rows": [{"id": "1", "score": 5}, {"id": "2", "score": 9}]},
          {"t": "comment", "ts": t0 + 15},
          {"t": "scores", "ts": t0 + 60, "match_id": "a", "play_id": "", "rows": [{"id": "1", "score": 50}, {"id": "2", "score": 30}]},
          {"t": "scores", "ts": t0 + 400, "match_id": "b", "play_id": "", "rows": [{"id": "1", "score": 3}, {"id": "2", "score": 1}]}]
    assert battle.scores_at(ev, t0 + 5) is None
    assert battle.scores_at(ev, t0 + 20)["rows"][1]["score"] == 9
    assert battle.scores_at(ev, t0 + 100)["rows"][0]["score"] == 50
    assert battle.scores_at(ev, t0 + 300) is None           # long after the last update of that game
    fin = battle.final_scores(ev)
    assert [(f["match_id"], f["rows"][0]["score"], f["start"] - t0) for f in fin] == [("a", 50, 10.0), ("b", 3, 400.0)]


def test_board_and_ranking_at_a_moment():
    t0 = 3_000_000.0

    def rec(dt, a, b, status="running", named=True):
        return {"t": "battle", "ts": t0 + dt, "id": "b1", "status": status, "start": t0, "duration": 300,
                "sides": [{"id": "h", "nickname": "Host" if named else "", "handle": "", "score": a, "top": [{"nickname": "Fan", "score": 9}], "mine": True},
                          {"id": "r", "nickname": "Rival" if named else "", "handle": "", "score": b, "top": [], "mine": False}]}

    recs = battle.battle_records([rec(0, 0, 0), {"t": "comment", "ts": t0 + 1}, rec(60, 100, 40, named=False), rec(300, 500, 480, "ended")])
    ts = [r["ts"] for r in recs]
    assert battle.board_at(recs, ts, t0 - 5) is None                       # before the battle
    mid = battle.board_at(recs, ts, t0 + 90)
    assert mid["status"] == "running" and round(mid["left"]) == 210 and mid["replay"]
    assert [(s["nickname"], s["score"]) for s in mid["sides"]] == [("Host", 100), ("Rival", 40)]   # names kept from the first line
    assert mid["sides"][0]["top"][0]["nickname"] == "Fan"
    end = battle.board_at(recs, ts, t0 + 305)
    assert end["status"] == "ended" and end["sides"][0]["score"] == 500
    assert battle.board_at(recs, ts, t0 + 400) is None                     # the result stays up briefly, then goes
    ranks = [{"t": "rank", "ts": t0 + 10, "top": [{"id": "1", "nickname": "A", "score": 50}, {"id": "2", "nickname": "B", "score": 30}]},
             {"t": "rank", "ts": t0 + 70, "top": [{"id": "3", "nickname": "C", "score": 90}, {"id": "1", "nickname": "A", "score": 70}]}]
    rts = [e["ts"] for e in ranks]
    assert battle.ranking_at(ranks, rts, t0 + 5) == []
    assert [(r["nickname"], r["score"]) for r in battle.ranking_at(ranks, rts, t0 + 20)] == [("A", 50), ("B", 30)]
    assert [(r["nickname"], r["score"]) for r in battle.ranking_at(ranks, rts, t0 + 80)] == [("C", 90), ("A", 70), ("B", 30)]
