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
