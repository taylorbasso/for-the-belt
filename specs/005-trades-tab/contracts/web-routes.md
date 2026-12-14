# Web Routes: Trades Tab

Public, like the other tabs.

## `GET /trades`

Renders the Trades tab inside the shared layout. The tab bar shows Records, Transactions, Bench,
Trades and Parlays. Current season only, no season dropdown.

**ESPN unreachable**: the usual notice, with the "as of" time when there's data to show.

**Sections, top to bottom**:

1. **Heading** "Who won the trade?", then a one-line intro: points each player has scored for
   their new team since the trade, started or benched.
2. **Trades**, newest first, or "No trades yet this season." Each trade:
   - "Week N" and the verdict label.
   - One block per side, higher total first: "**Manager** got", then one row per player with
     points and weeks (marked "gone after N wk" when they left), and the side's total.
   - Callouts: "Cody benched 41.5 of those points." (when ≥ 10) and "Colton was done with Alvin
     Kamara after 2 weeks."
3. **Spam King**: table of Manager / Dead offers / Declined / Trades, the top manager titled.
   Footnote: dead = offers they sent that were withdrawn or expired.
4. **Trade Police**: table of Manager / Vetoes / Upheld, the top vetoer titled. Then each vetoed
   trade: "Week N: a trade Derek accepted. Vetoed by Cody, Anthony, Tate."
5. **Lowball hall of fame**: up to five dead offers, each: "Week N: **Sender** → **Recipient**",
   "Offered: A (52.1), B (3.0)", "Asked for: C (120.4)", "+65.3 pts" and "(sent 2×)" when repeated.
6. Footnote with the "Updated" time.

Always 200.
