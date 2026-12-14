# Quickstart: Trades Tab

## Run

```bash
./scripts/check.sh                       # includes tests/test_trades.py
./scripts/dev-server.sh restart          # then open http://127.0.0.1:5002/trades
```

## Check against 2026

1. Three trades, newest first: week 9 Taylor ↔ Derek (Charbonnet / McConkey), week 6 Colton ↔
   Derek (Deebo Samuel Sr., Alvin Kamara / Cam Skattebo, Steelers D/ST), week 3 Cody ↔ Anthony
   (Aaron Jones Sr. / George Kittle). (SC-001: ESPN's trade counts sum to 6.)
2. Week 3 shows "Won it" for Anthony, and Cody's callout says he benched about 41.5 points.
   Week 6 is "Highway robbery" for Derek, and Colton was done with Kamara after 2 weeks.
3. Spam King is Derek (59 dead offers when planned). Trade Police is Tate (4 vetoes, 0 upheld).
   Two vetoed trades are listed: one Derek accepted in week 4, one Colton accepted in week 5.
4. At 375px wide, nothing scrolls sideways.
5. With ESPN blocked (for example, a wrong `ESPN_LEAGUE_ID` in `.env`), the page still loads
   with a notice.
