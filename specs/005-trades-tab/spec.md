# Feature Specification: Trades Tab

**Feature Branch**: `005-trades-tab` (spec directory; no branch created)

**Created**: 2026-12-13

**Status**: Draft

**Input**: User description: "I want to analyze the trades we have made this year, and see how
many points the players have got since they happened. Basically to see who 'won' the trade."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Settle who won each trade (Priority: P1)

A league member opens the Trades tab on their phone and sees every trade from this season,
newest first. Each trade shows the two managers, the week it took effect, the players each
side received, and how many fantasy points those players have scored for their new team since.
The side whose players have scored more is marked as winning the trade so far.

**Why this priority**: This is the whole feature. It turns "you fleeced me" arguments in the
group chat into numbers.

**Independent Test**: Open the tab and check one trade by hand: add up a traded player's weekly
points in ESPN from the week they joined the new team until they left it (or until now).

**Acceptance Scenarios**:

1. **Given** three trades went through this season, **When** a member opens the Trades tab,
   **Then** they see three trades, newest first, each with both managers, the week, and each
   side's players.
2. **Given** a traded player has played for the new team, **When** the trade is shown,
   **Then** the player's points since the trade and the number of weeks they count are shown,
   along with each side's total.
3. **Given** one side's total is higher, **When** the trade is shown, **Then** that manager is
   marked as winning the trade so far.
4. **Given** a traded player was later dropped or traded away, **When** the trade is shown,
   **Then** only the points from weeks on the receiving team's roster count.
5. **Given** a new week finishes, **When** a member reopens the tab, **Then** the totals
   include that week without anyone updating anything.

### User Story 2 - Roast each trade (Priority: P2)

Each trade gets a verdict label based on how lopsided it is so far, plus one-line callouts for
the embarrassing parts: points a manager left on their bench from a player they traded for, and
players a manager cut after trading for them.

**Why this priority**: The app is for grilling friends. Numbers settle it, labels rub it in.

**Independent Test**: Check one trade's label against FR-011's thresholds, and its callouts
against the players' weekly bench/start history in ESPN.

**Acceptance Scenarios**:

1. **Given** one side has more than double the other's points, **When** the trade is shown,
   **Then** it's labeled "Highway robbery".
2. **Given** Cody's Aaron Jones scored 95.0 for him but only 53.5 in his lineup, **When** the
   trade is shown, **Then** it calls out that Cody benched 41.5 of those points.
3. **Given** Colton traded for Alvin Kamara and he left Colton's roster after 2 weeks,
   **When** the trade is shown, **Then** it calls out that Colton cut him 2 weeks after the
   trade.

---

### User Story 3 - Trade spam leaderboard (Priority: P3)

A table of every manager's trade offers this season: how many offers they sent that died, how
many offers they declined, and how many trades they actually made. The manager with the most dead
offers gets a title.

**Why this priority**: Derek sent 59 offers. Everyone needs to know.

**Independent Test**: Count one manager's sent offers in ESPN's league activity and compare.

**Acceptance Scenarios**:

1. **Given** Derek sent the most offers that died, **When** a member opens the tab, **Then**
   Derek is at the top of the leaderboard with his dead offers, declines and trades, and the
   title.

---

### User Story 4 - Veto board (Priority: P3)

A table of how each manager voted on accepted trades: vetoes and upholds. The manager with the
most vetoes gets a title. Below it, the trades the league vetoed, with who voted to kill them.

**Why this priority**: Tate has vetoed every trade he's voted on.

**Independent Test**: Compare one trade's votes with ESPN's league activity.

**Acceptance Scenarios**:

1. **Given** Tate voted to veto 4 trades and upheld none, **When** a member opens the tab,
   **Then** Tate shows 4 vetoes and 0 upholds, and has the title.
2. **Given** the league vetoed two accepted trades, **When** a member opens the tab, **Then**
   both are listed with the managers involved and who voted to veto.

---

### User Story 5 - Offers that died (Priority: P4)

The five most lopsided trade offers that never went through: who sent them, to whom, the
players offered and asked for, and how many more points the asked-for players had scored that
season when the offer was sent.

**Why this priority**: The lowballs are funny, but listing all ~100 dead offers is too much.

**Independent Test**: For one listed offer, add up each player's points before the offer's week
in ESPN and compare the gap.

**Acceptance Scenarios**:

1. **Given** some offers were withdrawn or expired, **When** a member opens the tab, **Then**
   at most five are listed, most lopsided first, each with sender, recipient, players both
   ways, and the points gap.

---

### Edge Cases

- **No trades yet this season**: the tab says there have been no trades.
- **A trade the same week as an ordinary drop and pickup between the same two teams**: the
  pickup isn't part of the trade, since the team added that player from waivers or free agency.
- **ESPN is unavailable**: same as the other tabs. Show the last loaded data with its "as of"
  time and a short message, never an error page.
- **Equal totals**: shown as even. (No tie-breaking; the league sorts it out.)
- **The same offer sent twice**: counts as two offers. That's the point.
- **A manager votes twice on one trade**: ESPN has recorded this. Count one vote per manager
  per trade.
- **A dead offer that's mostly a 1-for-1 swap of equal players**: it just won't rank in the
  top five.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The app MUST have a Trades tab in the main navigation next to the other tabs.
- **FR-002**: The tab MUST list every trade that went through in the current season, newest
  first. Trades that were vetoed or never accepted MUST NOT appear.
- **FR-003**: Trades MUST be worked out from ESPN without anyone recording them: a player
  who moves straight from one team's roster to another's from one week to the next, without
  the new team adding them from waivers or free agency, was traded. Players moving between
  the same two teams in the same week belong to one trade.
- **FR-004**: For each trade, the tab MUST show the two managers, the first week the players
  were on their new rosters, and the players each manager received.
- **FR-005**: For each traded player, the tab MUST show the fantasy points they have scored
  while on the receiving team's roster, started or benched, from the trade week through the
  last completed week, and how many weeks that covers. Counting stops at the first week the
  player is no longer on that roster.
- **FR-006**: For each trade, the tab MUST show each side's total points and mark the manager
  with the higher total as winning so far.
- **FR-007**: Managers MUST be shown by name, as on the other tabs.
- **FR-008**: The tab MUST be readable at phone width without the page scrolling sideways.
- **FR-009**: If ESPN can't be reached, the tab MUST show the last loaded data with its
  "as of" time instead of an error.
- **FR-010**: The tab MUST be viewable by anyone with the link, without logging in.
- **FR-011**: Each trade MUST get a verdict label from the winner's total compared with the
  loser's: within 10% is "Fair trade", more than 10% is "Won it", more than 50% is "Fleeced",
  and more than double is "Highway robbery". A loser with 0 points counts as more than double.
- **FR-012**: Each trade MUST call out, per receiving manager, points they left on the bench
  from players they received (when 10 or more), and each received player who left their roster,
  with how many weeks after the trade.
- **FR-013**: The tab MUST show a trade offer leaderboard: per manager, offers they sent that
  died (withdrawn or expired), offers they declined, and trades they made, ranked by dead
  offers. The top one is titled "Spam King".
- **FR-014**: The tab MUST show a veto board: per manager, how many accepted trades they voted
  to veto and to uphold, ranked by vetoes. The top vetoer is titled "Trade Police". Trades the
  league vetoed are listed with the two managers and who voted to veto.
- **FR-015**: The tab MUST list up to five offers that never went through, ranked by how many
  more points the players asked for had scored that season than the players offered, as of the
  week the offer was sent. Each shows sender, recipient, both sides' players, and the gap.

### Key Entities

- **Trade**: two managers, the week it took effect, and the players each one received.
- **Traded player**: a player, the manager who received them, their points on that roster since
  the trade, the points of those that were benched, and the number of weeks counted.
- **Trade offer**: sender, recipient, the players each side would give, the week sent, and
  whether it went through.
- **Trade vote**: a manager's veto or uphold on an accepted trade.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The tab shows exactly the trades that went through this season: the number of
  trades shown, times two, equals the sum of ESPN's per-team trade counts.
- **SC-002**: For every traded player, the points shown match the sum of their weekly points
  in ESPN for the weeks counted.
- **SC-003**: Each manager's dead offers, declines, vetoes and upholds match ESPN's league
  activity.
- **SC-004**: A member can open the tab from an iMessage link and see the trades within
  3 seconds on a phone.

## Assumptions

- Current season only. Past seasons' saved snapshot lacks the waiver and free-agent pickups
  needed to tell trades apart from ordinary roster moves, and the request was about this year.
- "Points since the trade" means every point the player scored while on the new roster, started
  or benched: it measures the player each manager got, not lineup decisions.
- A player's points count from the first week they were on the new roster. If the trade
  happened mid-week, that week counts in full for the new team.
- Draft picks, which this league doesn't trade, aren't covered.
- ESPN publicly shows the players in offers the sender withdrew or that expired, but not in
  offers the other manager declined: those only show up as a decline by that manager. So "dead
  offers" and the lopsided list cover withdrawn and expired offers, and declines are a count.
- A vetoed trade shows who accepted it, not who proposed it, so it's listed by the accepting
  manager and week. It counts as vetoed when it got more veto votes than uphold votes.
- A dead offer's players are valued by their points that season before the offer's week, in
  weeks any team rostered them. Weeks they sat in free agency count as 0.
- The labels and titles are written into the app. Changing the wording is a code change.
- The tab shows the score so far. A trade that's still close can change as weeks finish.
- Like the other tabs, the tab is public and needs no login.
