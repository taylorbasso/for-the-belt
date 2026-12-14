# Tasks: Trades Tab

**Input**: [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md),
[contracts/web-routes.md](contracts/web-routes.md)

## Phase 1: Foundation

- [x] T001 Add `id: int = 0` to `Player` and set it from `playerId` in `fetch_lineups()` in `src/belt/espn.py`
- [x] T002 Add `fetch_trade_activity()` and the cached `get_trade_activity()` to `src/belt/espn.py` (research §2)

## Phase 2: User Story 1 - Who won each trade (P1) 🎯 MVP

- [x] T003 [US1] Trade detection and points since the trade in `src/belt/trades.py` (research §1, §3)
- [x] T004 [US1] `/trades` blueprint, `templates/trades.html`, tab link in `layout.html`, register in `app.py`
- [x] T005 [P] [US1] Tests for detection and points in `tests/test_trades.py`

## Phase 3: User Story 2 - Roasts (P2)

- [x] T006 [US2] Verdict labels and bench/dumped callouts in `trades.py` and the template
- [x] T007 [P] [US2] Tests for verdict thresholds

## Phase 4: User Stories 3–4 - Spam King and Trade Police (P3)

- [x] T008 [US3] Offer leaderboard in `trades.py` and the template
- [x] T009 [US4] Veto board and vetoed trades (one vote per manager per trade) in `trades.py` and the template
- [x] T010 [P] Tests for vote counting and the leaderboard

## Phase 5: User Story 5 - Lowball hall of fame (P4)

- [x] T011 [US5] Top five dead offers by points gap, repeats collapsed, in `trades.py` and the template
- [x] T012 [P] [US5] Tests for the ranking

## Phase 6: Polish

- [x] T013 CSS for trade blocks at 375px in `src/belt/static/style.css`
- [x] T014 Add `trades.py` to "Where things are" in `CLAUDE.md`
- [x] T015 Run `./scripts/check.sh` and walk through [quickstart.md](quickstart.md)
