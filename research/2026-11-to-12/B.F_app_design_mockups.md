# Stage B.F: Design research and mockups for the app

Dates: 2026-11-20 | Trials counted: 0 | Running total after: 1,039

## What was asked

Before building a full front end and a native Linux app, study how commercial backtesting tools look and behave, then
produce several clearly different mockups on synthetic data so one direction could be chosen.

## What ran

- A survey of 14 products. Four of them refused the page fetches, so parts of that survey are marked unverified. None
  of the products shows a trial counter, a deflated Sharpe ratio, closed data windows, a data quote or prop-account
  value, which are exactly the features this program needs.
- Five mockup directions on one seeded demo data set: a docked-pane terminal, a report with a headline strip, a
  numbered tearsheet, a prop-first cockpit, and a runs-ledger view. All carry a "demo data" mark.
- An independent review, then one round that applied 22 should-fix defects.
- Groundwork for the build: a contract of 21 local endpoints and a parity list of 70 features of the old dashboard,
  with 15 gaps to close.

## Result

- 52 screenshots at 1440 by 900, each under 1 MB.
- The review ranked the report direction first and the cockpit second. The report direction put all four program rules
  (trial count, closed windows, quote and prop value) at the point of action; the cockpit was the only first screen that
  answered the program's own question.
- Six open questions were recorded, covering which direction to pick, a price chart with trade markers, and how a
  cancelled trial counts.

## What was decided

Nothing under the code or ledger changed. The choice of direction was made next, in favour of the report layout with
the cockpit's prop view as its first tab (Stage B.G).
