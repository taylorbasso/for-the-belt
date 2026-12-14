# Research: Trades Tab

All findings are from the 2026 season's public ESPN data (no login), checked on 2026-12-13.

## 1. Which players were in a trade

**Decision**: Work trades out from weekly rosters. A player on team A in week N and team B in
week N+1 was traded, unless ESPN has a waiver or free-agent add of that player by team B in
week N or N+1. Moves between the same two teams in the same week are one trade, effective
week N+1.

**Rationale**: ESPN doesn't publicly show the players in an executed trade. The proposal behind
an accepted trade isn't returned, even when asked for by id or type with `x-fantasy-filter`,
and the league activity feed (`kona_league_communication`) needs a login, which the app can't
use. The rosters are public, though: each week's `mMatchup` has every team's roster with
`playerId`, and each week's `mTransactions2` has every waiver and free-agent add with
`playerId` and `toTeamId`.

Checked against 2026: 31 team-to-team moves between weeks. 28 were pickups, and the other 3
groups are exactly the league's 3 trades. That matches ESPN's per-team trade counts (6 = 3 × 2),
and the LM confirmed the players.

**Alternatives considered**: Recording trades by hand in a JSON file, like the parlays. It's
always exact, but it's one more chore for the LM. Matching roster moves in both directions only:
that wrongly flags two teams that pick up each other's drops in the same week (it happened in
week 4).

## 2. Offers, declines and votes

**Decision**: Read `mTransactions2` for every week from 1 through the current week, one request
per week, 8 at a time, cached like the lineups. Use:

| Type | Meaning | Fields used |
|------|---------|-------------|
| `TRADE_PROPOSAL`, status `CANCELED` | an offer the sender withdrew or that expired | `teamId` (sender), `scoringPeriodId`, `items[]` (`playerId`, `fromTeamId`, `toTeamId`) |
| `TRADE_DECLINE` | an offer this team declined | `teamId` |
| `TRADE_ACCEPT` | the recipient accepted; the league then votes | `teamId` (accepter), `scoringPeriodId`, `relatedTransactionId` |
| `TRADE_UPHOLD` / `TRADE_VETO` | one manager's vote | `teamId`, `relatedTransactionId` (the accepted offer) |
| `FREEAGENT` / `WAIVER`, status `EXECUTED` | pickups, to rule them out as trades | `items[]` with `type: ADD` |

**What ESPN hides**: the 136 declined offers' players (their proposals aren't returned) and who
proposed an accepted trade. So dead offers are the 96 withdrawn or expired ones, and a vetoed
trade is named by the accepting manager and week.

**Vetoed or not**: there's no status for it. Counting votes works for all 5 accepted trades in
2026 (3 upheld 5–2, 4–2, 3–0; 2 vetoed 2–3, 2–3), so a trade is vetoed when it got more veto
votes than uphold votes. One manager voted twice on the same trade, so votes are counted once
per manager per trade.

**Alternatives considered**: Matching accepted trades to detected trades by accepter and week.
Colton accepted two trades in week 5 (one vetoed), so it's ambiguous.

## 3. Player names and points

**Decision**: Add the player's ESPN id to `espn.Player` (`id: int = 0`; the past-season snapshot
doesn't have ids and doesn't need them). Points, bench slots and names come from the lineups the
Bench tab already fetches. No new requests for them.

A traded player's points count from the trade week while they're on the receiving team's roster,
stopping at the first week they aren't. Benched means slot 20 (bench) or 21 (IR), as on the Bench
tab.

A dead offer's players are valued by their points that season in weeks before the offer's week,
on whatever roster they were on. Weeks in free agency count 0, since the lineups only cover
rostered players. Good enough to rank lowballs.

## 4. Verdict thresholds

Ratio of the winner's total to the loser's: ≤ 1.1 "Fair trade", > 1.1 "Won it", > 1.5 "Fleeced",
> 2 "Highway robbery". For 2026 that gives Anthony "Won it" (109.2 vs 95.0), Taylor "Fleeced"
(50.5 vs 31.7) and Derek "Highway robbery" (122.4 vs 59.6), which reads right.
