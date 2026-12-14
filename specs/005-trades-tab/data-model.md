# Data Model: Trades Tab

Nothing is stored. Everything is worked out per request from cached ESPN data (see
[research.md](research.md)).

## Inputs

- `espn.Lineups` for the current season. `espn.Player` gains `id: int = 0`.
- `espn.get_trade_activity(season)`: the season's raw `mTransactions2` transactions (dicts), all
  weeks, cached like the lineups.

## Worked out in `trades.py`

### Trade

| Field | Notes |
|-------|-------|
| `week` | first week the players were on their new rosters |
| `sides` | two `Side`s, higher total first |
| `verdict` | "Fair trade", "Won it", "Fleeced" or "Highway robbery" (research §4) |

### Side

| Field | Notes |
|-------|-------|
| `team_id`, `name` | the receiving manager |
| `players` | list of `Received` |
| `total` | sum of the players' points |
| `benched` | sum of the players' benched points |

### Received

| Field | Notes |
|-------|-------|
| `name` | player name |
| `points`, `benched` | on the receiving roster since the trade; benched = slot 20 or 21 |
| `weeks` | weeks counted |
| `left` | true if they left the roster before the last completed week |

### OfferRow (spam leaderboard)

`name`, `dead` (withdrawn or expired offers sent), `declined`, `trades`. Ranked by `dead`, most
first.

### VoteRow (veto board)

`name`, `vetoes`, `upholds`. Ranked by vetoes (most first), then upholds (fewest first).

### VetoedTrade

`week`, `accepter` (name), `vetoed_by`, `upheld_by` (names).

### DeadOffer

`week`, `sender`, `recipient`, `gives` and `asks` (lists of (name, points before that week)),
`gap` (asks − gives), `times` (identical offers from the same sender to the same manager are
counted once with `times` > 1). Top five by `gap`, only positive gaps.
