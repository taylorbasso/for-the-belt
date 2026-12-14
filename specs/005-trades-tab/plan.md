# Implementation Plan: Trades Tab

**Branch**: `005-trades-tab` (spec directory; work happens on `master`) | **Date**: 2026-12-13 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/005-trades-tab/spec.md`

## Summary

A public Trades tab for the current season. It lists every trade with the points each side's
players have scored for their new team since, a verdict label ("Fair trade" to "Highway robbery")
and roasts (points benched, players dumped). Below that are three snark sections: the Spam King
leaderboard (dead trade offers), the Trade Police veto board, and the five most lopsided dead
offers.

ESPN doesn't publicly say who was in a trade, so trades are worked out from weekly roster
changes, leaving out waiver and free-agent pickups (research §1). Offers, declines and votes come
from ESPN's per-week transaction lists (research §2). See [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.11

**Primary Dependencies**: Flask, espn-api (unchanged)

**Storage**: None. In-memory cache, like the other ESPN data.

**Testing**: pytest for the logic that's easy to get wrong: trade detection, points since the
trade, verdict thresholds, vote counting and dead-offer ranking.

**Target Platform**: Same container and ECS service. No infrastructure changes.

**Project Type**: Web app, server-rendered

**Performance Goals**: Page in under 3 seconds on a cold cache (SC-004). The lineups are already
fetched for the Bench tab; the trade activity adds about 15 small requests, 8 at a time.

**Constraints**: 375px width. No ESPN login.

**Scale/Scope**: About 3 trades, 100–250 offers and a few dozen votes a season. One page.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|-----------|-------|--------|
| I. KISS | One module of pure functions, one template, one new ESPN fetch. No hand-entered data, no settings. Rare cases (two teams swapping players through free agency without an add record) aren't handled. | ✅ |
| II. ESPN read-only and unofficial | Reads only public views. On failure, the page shows a notice and whatever's cached, as the other tabs do. | ✅ |
| III. One small app | No new dependencies or infrastructure. | ✅ |
| IV. Phone-first | Trades are stacked blocks, not wide tables. The two tables have three narrow number columns. Public like the other tabs. | ✅ |
| V. Features are tabs | Own module, blueprint, template and tab. The one shared change is `Player.id` in `espn.py`, which has a default, so the Bench tab and the past-season snapshot are unaffected. | ✅ |
| Secrets & data | No secrets, nothing stored. | ✅ |

**Post-design re-check (after Phase 1)**: still passes.

## Project Structure

### Documentation (this feature)

```text
specs/005-trades-tab/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/web-routes.md
└── tasks.md
```

### Source Code (repository root)

```text
src/belt/
├── app.py               # register the trades blueprint
├── espn.py              # Player.id; fetch_trade_activity() + get_trade_activity() cache
├── trades.py            # NEW: detection, scoring, snark sections, /trades blueprint
├── templates/
│   ├── layout.html      # Trades tab link (before Parlays)
│   └── trades.html      # NEW
└── static/style.css     # small additions for trade blocks
tests/
└── test_trades.py       # NEW
```

`CLAUDE.md` gains `trades.py` under "Where things are".

**Structure Decision**: Same one-module-per-tab layout. `trades.py` takes plain data (rosters as
dicts, raw transaction dicts) so the tests don't need ESPN.

## Complexity Tracking

None.
