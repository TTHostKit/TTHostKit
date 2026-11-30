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


# -- team battles: shape taken from a real capture of a two-against-two battle (ids and names invented) --
A1, A2, B1, B2 = "7000000000000000001", "7000000000000000002", "7000000000000000003", "7000000000000000004"


def team_armies(a1, a2, b1, b2, filed_under=(A1, B2)):
    """TikTok files each team's total under ONE member's id, and not always the same member."""
    sup_a = [{"userId": "91", "userIdStr": "91", "score": "500", "nickname": "Fan A"}]
    sup_b = [{"userId": "92", "userIdStr": "92", "score": "900", "nickname": "Fan B"}]
    return {"battleId": "888",
            "armies": {filed_under[0]: {"userArmies": sup_a, "hostscore": str(a1 + a2), "anchorIdStr": "1"},
                       filed_under[1]: {"userArmies": sup_b, "hostscore": str(b1 + b2), "anchorIdStr": "2"}},
            "teamArmies": [{"teamId": "1", "teamUser": [{"userId": A1, "userIdStr": A1, "score": str(a1)}, {"userId": A2, "userIdStr": A2, "score": str(a2)}],
                            "teamTotalScore": str(a1 + a2), "userArmies": {"userArmies": sup_a, "hostscore": str(a1 + a2), "anchorIdStr": "1"}},
                           {"teamId": "2", "teamUser": [{"userId": B1, "userIdStr": B1, "score": str(b1)}, {"userId": B2, "userIdStr": B2, "score": str(b2)}],
                            "teamTotalScore": str(b1 + b2), "userArmies": {"userArmies": sup_b, "hostscore": str(b1 + b2), "anchorIdStr": "2"}}],
            "battleSettings": {"startTimeMs": "1000000000", "duration": 301, "status": "BATTLE_STARTED", "battleType": "TEAM_BATTLE"}}


def team_battle_msg(action="OPEN", status="BATTLE_STARTED", final=None):
    d = {"battleId": "888", "action": action,
         "battleSettings": {"startTimeMs": "1000000000", "duration": 301, "status": status, "battleType": "TEAM_BATTLE"},
         "anchorsInfo": [{"key": k, "value": {"user": {"userId": k, "nickName": n, "displayId": h}}}
                         for k, n, h in ((A2, "Asha", "asha.demo"), (A1, "Ravi", "ravi.demo"), (B1, "Bina", "bina.demo"), (B2, "Bo", "bo.demo"))]}
    if final:
        d["teamBattleResult"] = [{"teamId": "2", "teamUser": [{"userId": B1, "score": str(final[2])}, {"userId": B2, "score": str(final[3])}], "totalScore": str(final[2] + final[3])},
                                 {"teamId": "1", "teamUser": [{"userId": A1, "score": str(final[0])}, {"userId": A2, "score": str(final[1])}], "result": 1, "totalScore": str(final[0] + final[1])}]
    return d


def test_team_battle_two_against_two():
    t0 = 1_000_000.0
    tr = battle.BattleTracker(host_id=A1, host_handle="ravi.demo", log_every=5)
    tr.on_battle(team_battle_msg(), t0 + 1)
    st = tr.on_armies(team_armies(16080, 5307, 8107, 21912), t0 + 200)
    assert st["team"] and st["type"] == "TEAM_BATTLE" and len(st["sides"]) == 2      # two teams, not six "sides"
    mine, theirs = st["sides"]
    assert mine["mine"] and mine["score"] == 21387 and theirs["score"] == 30019
    assert mine["nickname"] == "Ravi & Asha" and theirs["nickname"] == "Bo & Bina"    # each team named by its hosts
    assert [(m["nickname"], m["score"], m["mine"]) for m in mine["members"]] == [("Ravi", 16080, True), ("Asha", 5307, False)]
    assert sum(m["score"] for m in theirs["members"]) == theirs["score"]              # members add up to the team
    assert mine["top"][0]["nickname"] == "Fan A"
    # the same scores filed under the OTHER member of each team must give the same board
    st2 = tr.on_armies(team_armies(16080, 5307, 8210, 21912, filed_under=(A2, B1)), t0 + 210)
    assert len(st2["sides"]) == 2 and st2["sides"][1]["score"] == 30122 and st2["sides"][0]["nickname"] == "Ravi & Asha"
    rec = tr.record(t0 + 210, force=True)
    assert rec["team"] and len(rec["sides"]) == 2 and rec["sides"][0]["members"][0]["nickname"] == "Ravi"
    end = tr.on_battle(team_battle_msg("FINISH", "BATTLE_PUNISH_STARTED", final=(16586, 5312, 8210, 21912)), t0 + 302)
    assert end["status"] == "ended" and [s["score"] for s in end["sides"]] == [21898, 30122]
    last = tr.record(t0 + 302)
    bs = battle.battles_from_events([rec, last])
    assert (bs[0]["mine"], bs[0]["theirs"], bs[0]["result"], bs[0]["opponent"]) == (21898, 30122, "lost", "Bo & Bina")
    board = battle.board_at(battle.battle_records([rec, last]), [rec["ts"], last["ts"]], t0 + 250)
    assert board["team"] and board["sides"][0]["members"][1]["nickname"] == "Asha"


def test_other_combinations():
    t0 = 1_000_000.0
    # three hosts, every one for themselves: three sides, each a single host
    tr = battle.BattleTracker(host_id=B1)
    tr.on_battle(team_battle_msg(), t0)
    free = {"battleId": "888", "armies": {A1: {"hostscore": "50", "anchorIdStr": A1}, B1: {"hostscore": "90", "anchorIdStr": B1},
                                           B2: {"hostscore": "70", "anchorIdStr": B2}},
            "battleSettings": {"startTimeMs": "1000000000", "duration": 301, "status": "BATTLE_STARTED"}}
    st = tr.on_armies(free, t0 + 5)
    assert not st["team"] and [(s["nickname"], s["score"], s["mine"]) for s in st["sides"]] == [("Bina", 90, True), ("Bo", 70, False), ("Ravi", 50, False)]
    # uneven teams: one host against two
    tr2 = battle.BattleTracker(host_id=A1)
    tr2.on_battle(team_battle_msg(), t0)
    uneven = team_armies(100, 0, 40, 30)
    uneven["teamArmies"][0]["teamUser"] = uneven["teamArmies"][0]["teamUser"][:1]
    st = tr2.on_armies(uneven, t0 + 5)
    assert [(s["nickname"], len(s["members"])) for s in st["sides"]] == [("Ravi", 1), ("Bina & Bo", 2)]
    # three teams
    three = team_armies(10, 10, 20, 20)
    three["teamArmies"].append({"teamId": "3", "teamUser": [{"userId": "7000000000000000009", "score": "99"}], "teamTotalScore": "99"})
    st = tr2.on_armies(three, t0 + 9)
    assert len(st["sides"]) == 3 and st["sides"][1]["score"] == 99 and st["sides"][1]["nickname"] == "Host 0009"
    assert "7000000000000000009" in tr2.unnamed()
    tr2.name_host({"id": "7000000000000000009", "nickname": "Zed", "handle": "zed.demo"})
    assert tr2.state(t0 + 9)["sides"][1]["nickname"] == "Zed" and tr2.unnamed() == []
    # a line saved by an older version: scores under "1" and "2", four hosts on zero
    old = [{"id": A1, "nickname": "Ravi", "score": 0, "mine": True}, {"id": "1", "nickname": "", "score": 23728},
           {"id": "2", "nickname": "", "score": 19015}, {"id": B1, "nickname": "Bina", "score": 0}]
    fixed = battle.repair_sides(old)
    assert [(s["nickname"], s["score"]) for s in fixed] == [("Team 1", 23728), ("Team 2", 19015)]
    assert battle.repair_sides(old[:1] + old[3:]) == old[:1] + old[3:]            # an ordinary battle is left alone


def test_names_carry_over_to_the_next_battle():
    """Battles repeat with the same hosts; TikTok names them only when a battle starts."""
    t0 = 1_000_000.0
    tr = battle.BattleTracker(host_id=A1)
    late = tr.on_armies(team_armies(1, 2, 3, 4), t0)                      # joined mid-battle: nobody named yet
    assert late["sides"][0]["nickname"].startswith("Host ") and len(tr.unnamed()) == 4
    tr.on_battle(team_battle_msg("FINISH", "BATTLE_FINISHED"), t0 + 10)   # the closing message names all four
    nxt = team_armies(5, 5, 5, 5)
    nxt["battleId"] = "999"
    st = tr.on_armies(nxt, t0 + 60)                                       # a new battle, no opening message seen
    assert st["id"] == "999" and st["sides"][0]["nickname"] == "Ravi & Asha" and tr.unnamed() == []
