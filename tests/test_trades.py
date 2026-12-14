from datetime import datetime, timezone

from belt.espn import Lineups, Player, TeamWeek
from belt.trades import (
    build_trades,
    detect_trades,
    lowballs,
    offer_board,
    pickups,
    rosters_by_week,
    verdict,
    veto_board,
)

A, B, C = 1, 2, 3
NAMES = {A: "Anthony Naranjo", B: "Cody Buckingham", C: "Tate hathaway"}
BENCH = 20


def p(pid, points, slot=0):
    return Player(f"P{pid}", slot, points, frozenset(), pid)


def rosters(weeks):
    """weeks: {week: {team: [players]}}"""
    team_weeks = [TeamWeek(w, team, players) for w, teams in weeks.items() for team, players in teams.items()]
    return rosters_by_week(Lineups(2026, {}, team_weeks, [], datetime.now(timezone.utc)))


def add(week, pid, team):
    return {"type": "FREEAGENT", "status": "EXECUTED", "scoringPeriodId": week,
            "items": [{"type": "ADD", "playerId": pid, "fromTeamId": 0, "toTeamId": team}]}


def test_swap_between_two_teams_is_one_trade():
    r = rosters({
        1: {A: [p(10, 5)], B: [p(20, 5), p(21, 1)]},
        2: {A: [p(20, 8), p(21, 2)], B: [p(10, 3)]},
    })
    assert detect_trades(r, set()) == [(2, {A: [20, 21], B: [10]})]


def test_pickup_of_another_teams_drop_is_not_a_trade():
    r = rosters({1: {A: [p(10, 5)], B: []}, 2: {A: [], B: [p(10, 5)]}})
    assert detect_trades(r, pickups([add(2, 10, B)])) == []


def test_points_stop_when_the_player_leaves_the_new_roster():
    r = rosters({
        1: {A: [p(10, 5)], B: [p(20, 5)]},
        2: {A: [p(20, 10, BENCH)], B: [p(10, 7)]},
        3: {A: [p(20, 12)], B: [p(10, 6)]},
        4: {A: [p(20, 9)], B: []},  # B dropped player 10
    })
    [trade] = build_trades(r, [], NAMES)
    anthony, cody = trade.sides
    assert (anthony.name, anthony.total, anthony.benched) == ("Anthony Naranjo", 31, 10)
    assert (cody.total, cody.players[0].weeks, cody.players[0].left) == (13, 2, True)
    assert trade.verdict == "Highway robbery"
    assert trade.roasts == ["Anthony benched 10.0 of those points.", "Cody was done with P10 after 2 weeks."]


def test_verdict_thresholds():
    assert verdict(100, 95) == "Fair trade"
    assert verdict(115, 100) == "Won it"
    assert verdict(160, 100) == "Fleeced"
    assert verdict(201, 100) == "Highway robbery"
    assert verdict(10, 0) == "Highway robbery"
    assert verdict(0, 0) == "Fair trade"


def vote(kind, trade_id, team, at=0):
    return {"type": kind, "relatedTransactionId": trade_id, "teamId": team, "processDate": at}


def test_votes_count_once_per_manager_and_majority_veto_kills():
    activity = [
        {"type": "TRADE_ACCEPT", "relatedTransactionId": "x", "teamId": A, "scoringPeriodId": 4},
        vote("TRADE_VETO", "x", B, 1),
        vote("TRADE_VETO", "x", C, 2),
        vote("TRADE_UPHOLD", "x", C, 3),  # C voted again; the last vote counts
        {"type": "TRADE_ACCEPT", "relatedTransactionId": "y", "teamId": B, "scoringPeriodId": 5},
        vote("TRADE_VETO", "y", C),
        vote("TRADE_VETO", "y", A),
    ]
    board, vetoed = veto_board(activity, NAMES)
    # Same vetoes each; Tate's uphold ranks him lower.
    assert [(r.name, r.vetoes, r.upholds) for r in board] == [
        ("Anthony Naranjo", 1, 0), ("Cody Buckingham", 1, 0), ("Tate hathaway", 1, 1),
    ]
    assert [(v.week, v.accepter, v.vetoed_by) for v in vetoed] == [(5, "Cody Buckingham", ["Tate hathaway", "Anthony Naranjo"])]


def offer(sender, gives, asks, other, week, at=0):
    items = [{"playerId": pid, "fromTeamId": sender, "toTeamId": other} for pid in gives]
    items += [{"playerId": pid, "fromTeamId": other, "toTeamId": sender} for pid in asks]
    return {"type": "TRADE_PROPOSAL", "status": "CANCELED", "teamId": sender, "scoringPeriodId": week,
            "proposedDate": at, "items": items}


def test_lowballs_rank_by_points_gap_and_collapse_repeats():
    r = rosters({
        1: {A: [p(10, 2)], B: [p(20, 30), p(21, 10)]},
        2: {A: [p(10, 2)], B: [p(20, 30), p(21, 10)]},
    })
    activity = [
        offer(A, [10], [20], B, 3, 1),
        offer(A, [10], [20], B, 3, 2),
        offer(A, [10], [21], B, 3, 3),
        offer(B, [21], [10], A, 3, 4),  # B would give more than it gets: not a lowball
    ]
    worst = lowballs(activity, r, NAMES)
    assert [(o.asks[0][0], o.gap, o.times) for o in worst] == [("P20", 56, 2), ("P21", 16, 1)]
    assert worst[0].gives == [("P10", 4)]


def test_offer_board_counts_dead_offers_declines_and_trades():
    activity = [offer(A, [10], [20], B, 3), offer(A, [10], [21], B, 3), {"type": "TRADE_DECLINE", "teamId": B}]
    r = rosters({1: {A: [p(10, 5)], B: [p(20, 5)]}, 2: {A: [p(20, 5)], B: [p(10, 5)]}})
    rows = offer_board(activity, build_trades(r, [], NAMES), NAMES)
    assert [(x.name, x.dead, x.declined, x.trades) for x in rows][:2] == [
        ("Anthony Naranjo", 2, 0, 1), ("Cody Buckingham", 0, 1, 1),
    ]
