"""Trades tab: who won each trade so far, plus the league's trade-offer and veto shame.

ESPN doesn't publicly show who was in a trade, so trades are worked out from the weekly rosters
(see specs/005-trades-tab/research.md).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from flask import Blueprint, render_template

from belt import espn
from belt.espn import BENCH, IR, Lineups, Player
from belt.records import LEAGUE_TZ

bp = Blueprint("trades", __name__)

Rosters = dict[int, dict[int, tuple[int, Player]]]  # week -> player id -> (team id, player)
Transactions = list[dict[str, Any]]  # raw ESPN mTransactions2 entries


def rosters_by_week(lineups: Lineups) -> Rosters:
    rosters: Rosters = {}
    for tw in lineups.team_weeks:
        for p in tw.players:
            rosters.setdefault(tw.week, {})[p.id] = (tw.team_id, p)
    return rosters


def pickups(transactions: Transactions) -> set[tuple[int, int, int]]:
    """(week, player id, team id) for every waiver or free-agent add that went through."""
    return {
        (t["scoringPeriodId"], item["playerId"], item["toTeamId"])
        for t in transactions
        if t.get("type") in ("FREEAGENT", "WAIVER") and t.get("status") == "EXECUTED"
        for item in t.get("items", [])
        if item.get("type") == "ADD"
    }


def detect_trades(rosters: Rosters, picked_up: set[tuple[int, int, int]]) -> list[tuple[int, dict[int, list[int]]]]:
    """Trades as (first week on the new rosters, {receiving team id: player ids}), oldest first.

    A player who moves straight from one roster to another between two weeks, without the new
    team picking them up off waivers or free agency, was traded.
    """
    groups: dict[tuple[int, frozenset[int]], dict[int, list[int]]] = {}
    for week in sorted(rosters):
        after = rosters.get(week + 1)
        if after is None:
            continue
        for pid, (old, _) in rosters[week].items():
            new = after[pid][0] if pid in after else None
            if new is None or new == old:
                continue
            if (week, pid, new) in picked_up or (week + 1, pid, new) in picked_up:
                continue
            received = groups.setdefault((week + 1, frozenset((old, new))), {old: [], new: []})
            received[new].append(pid)
    return [(week, received) for (week, _), received in sorted(groups.items(), key=lambda g: g[0][0])]


@dataclass
class Received:
    name: str
    points: float = 0.0
    benched: float = 0.0
    weeks: int = 0
    left: bool = False  # gone from the roster before the last completed week


def since_trade(rosters: Rosters, pid: int, team: int, week: int) -> Received:
    """A traded player's points for their new team, from the trade week until they leave."""
    r = Received(rosters[week][pid][1].name)
    for w in range(week, max(rosters) + 1):
        team_id, p = rosters.get(w, {}).get(pid, (None, None))
        if team_id != team or p is None:
            r.left = True
            break
        r.points += p.points
        r.weeks += 1
        if p.slot in (BENCH, IR):
            r.benched += p.points
    return r


def verdict(high: float, low: float) -> str:
    """How lopsided a trade is: the winning side's total vs. the losing side's."""
    if high <= 0 or (low > 0 and high <= low * 1.1):
        return "Fair trade"
    if low <= 0 or high > low * 2:
        return "Highway robbery"
    if high > low * 1.5:
        return "Fleeced"
    return "Won it"


@dataclass
class Side:
    team_id: int
    name: str
    players: list[Received]

    @property
    def total(self) -> float:
        return sum(p.points for p in self.players)

    @property
    def benched(self) -> float:
        return sum(p.benched for p in self.players)


@dataclass
class Trade:
    week: int
    sides: list[Side]  # higher total first

    @property
    def verdict(self) -> str:
        return verdict(self.sides[0].total, self.sides[1].total)

    @property
    def roasts(self) -> list[str]:
        lines = []
        for s in self.sides:
            first = s.name.split()[0]
            if s.benched >= 10:
                lines.append(f"{first} benched {s.benched:.1f} of those points.")
            for p in s.players:
                if p.left:
                    weeks = f"{p.weeks} week{'s' if p.weeks != 1 else ''}"
                    lines.append(f"{first} was done with {p.name} after {weeks}.")
        return lines


def build_trades(rosters: Rosters, transactions: Transactions, names: dict[int, str]) -> list[Trade]:
    """Every trade this season, newest first."""
    trades = []
    for week, received in detect_trades(rosters, pickups(transactions)):
        sides = [
            Side(team, names.get(team, f"Team {team}"), [since_trade(rosters, pid, team, week) for pid in pids])
            for team, pids in received.items()
        ]
        sides.sort(key=lambda s: s.total, reverse=True)
        trades.append(Trade(week, sides))
    return trades[::-1]


def _dead_offers(transactions: Transactions) -> Transactions:
    """Offers the sender withdrew or that expired. ESPN hides declined offers' details."""
    return [t for t in transactions if t.get("type") == "TRADE_PROPOSAL" and t.get("status") != "EXECUTED"]


@dataclass
class OfferRow:
    name: str
    dead: int = 0
    declined: int = 0
    trades: int = 0


def offer_board(transactions: Transactions, trades: list[Trade], names: dict[int, str]) -> list[OfferRow]:
    """The Spam King leaderboard: most dead offers first."""
    rows = {team: OfferRow(name) for team, name in names.items()}
    for t in _dead_offers(transactions):
        if t.get("teamId") in rows:
            rows[t["teamId"]].dead += 1
    for t in transactions:
        if t.get("type") == "TRADE_DECLINE" and t.get("teamId") in rows:
            rows[t["teamId"]].declined += 1
    for trade in trades:
        for s in trade.sides:
            if s.team_id in rows:
                rows[s.team_id].trades += 1
    return sorted(rows.values(), key=lambda r: r.dead, reverse=True)


@dataclass
class VoteRow:
    name: str
    vetoes: int = 0
    upholds: int = 0


@dataclass
class VetoedTrade:
    week: int
    accepter: str
    vetoed_by: list[str]
    upheld_by: list[str]


def veto_board(transactions: Transactions, names: dict[int, str]) -> tuple[list[VoteRow], list[VetoedTrade]]:
    """Each manager's votes on accepted trades, and the trades the league killed.

    One vote per manager per trade (ESPN has recorded a manager voting twice). A trade with
    more vetoes than upholds was vetoed.
    """
    ballots: dict[str, dict[int, str]] = {}
    for t in sorted(transactions, key=lambda t: t.get("processDate") or 0):
        if t.get("type") in ("TRADE_VETO", "TRADE_UPHOLD"):
            ballots.setdefault(t["relatedTransactionId"], {})[t["teamId"]] = t["type"]

    rows = {team: VoteRow(name) for team, name in names.items()}
    for ballot in ballots.values():
        for team, vote in ballot.items():
            if team in rows:
                if vote == "TRADE_VETO":
                    rows[team].vetoes += 1
                else:
                    rows[team].upholds += 1

    vetoed = []
    for t in transactions:
        if t.get("type") != "TRADE_ACCEPT":
            continue
        ballot = ballots.get(t.get("relatedTransactionId"), {})
        no = [names.get(team, f"Team {team}") for team, vote in ballot.items() if vote == "TRADE_VETO"]
        yes = [names.get(team, f"Team {team}") for team, vote in ballot.items() if vote == "TRADE_UPHOLD"]
        if len(no) > len(yes):
            vetoed.append(VetoedTrade(t["scoringPeriodId"], names.get(t["teamId"], f"Team {t['teamId']}"), no, yes))

    board = sorted(rows.values(), key=lambda r: (-r.vetoes, r.upholds))
    return board, sorted(vetoed, key=lambda v: v.week)


@dataclass
class DeadOffer:
    week: int
    sender: str
    recipient: str
    gives: list[tuple[str, float]]  # (player name, points that season before the offer's week)
    asks: list[tuple[str, float]]
    times: int = 1

    @property
    def gap(self) -> float:
        return sum(pts for _, pts in self.asks) - sum(pts for _, pts in self.gives)


def value_before(rosters: Rosters, pid: int, week: int) -> tuple[str, float]:
    """A player's name and points that season before `week`, in weeks someone rostered them."""
    name, points = "Unknown player", 0.0
    for w, players in rosters.items():
        if pid in players:
            name = players[pid][1].name
            if w < week:
                points += players[pid][1].points
    return name, points


def lowballs(transactions: Transactions, rosters: Rosters, names: dict[int, str], limit: int = 5) -> list[DeadOffer]:
    """The most lopsided dead offers: biggest points gap in the sender's favor first.

    The same offer to the same manager again counts once, with `times` > 1.
    """
    seen: dict[tuple[Any, ...], DeadOffer] = {}
    for t in sorted(_dead_offers(transactions), key=lambda t: t.get("proposedDate") or 0):
        sender = t.get("teamId")
        items = [i for i in t.get("items", []) if i.get("fromTeamId") and i.get("toTeamId")]
        gives = sorted(i["playerId"] for i in items if i["fromTeamId"] == sender)
        asks = sorted(i["playerId"] for i in items if i["toTeamId"] == sender)
        others = {i["toTeamId"] for i in items if i["fromTeamId"] == sender}
        others |= {i["fromTeamId"] for i in items if i["toTeamId"] == sender}
        if not others:
            continue
        recipient = min(others)
        key = (sender, recipient, tuple(gives), tuple(asks))
        if key in seen:
            seen[key].times += 1
            continue
        week = t.get("scoringPeriodId", 0)
        seen[key] = DeadOffer(
            week,
            names.get(sender, f"Team {sender}"),
            names.get(recipient, f"Team {recipient}"),
            [value_before(rosters, pid, week) for pid in gives],
            [value_before(rosters, pid, week) for pid in asks],
        )
    ranked = sorted((o for o in seen.values() if o.gap > 0), key=lambda o: o.gap, reverse=True)
    return ranked[:limit]


@bp.route("/trades")
def index() -> str:
    seasons, espn_error = espn.get_seasons()
    current = seasons[-1] if seasons else None
    trades: list[Trade] = []
    offers: list[OfferRow] = []
    votes: list[VoteRow] = []
    vetoed: list[VetoedTrade] = []
    worst: list[DeadOffer] = []
    if current:
        names = {m.team_id: m.name for m in current.managers}
        lineups, lineup_error = espn.get_lineups([current])
        activity, activity_error = espn.get_trade_activity(current)
        espn_error = espn_error or lineup_error or activity_error
        # Without the pickups, every waiver claim would look like a trade.
        if lineups and activity:
            rosters = rosters_by_week(lineups[0])
            trades = build_trades(rosters, activity, names)
            worst = lowballs(activity, rosters, names)
        if activity:
            offers = offer_board(activity, trades, names)
            votes, vetoed = veto_board(activity, names)
    return render_template(
        "trades.html",
        trades=trades,
        offers=offers,
        votes=votes,
        vetoed=vetoed,
        worst=worst,
        current=current,
        updated=current.fetched_at.astimezone(LEAGUE_TZ) if current else None,
        espn_error=espn_error,
    )
