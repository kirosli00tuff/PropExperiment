# Stage B.G: Building the app

Dates: 2026-11-20 to 2026-11-21 | Trials counted: 0 | Running total after: 1,039

## What was asked

Build the chosen design: a local web app over the existing engine, with the report layout and the prop cockpit, that
matches or beats the old dashboard and cannot weaken any trial rule.

## What ran

- A local API server (FastAPI) bound to the loopback address only, with a per-launch bearer token, host and origin
  checks and a 1 MiB body cap. It reuses the existing service code, so there is no second engine or ledger writer.
- A trial path of three steps: preview the full hypothesis, commit, then confirm with the exact text "N a to b".
  Guards refuse the run if the count changed, the hypothesis changed or the commit is missing. A cancelled or quit
  trial still counts, as a crash would.
- A price endpoint that serves bars only for open windows; a closed window is refused by the server.
- A web front end (React, TypeScript, a charting library) with a headline strip, an equity and price chart, and tabs for
  the prop cockpit, metrics, periods, trade analysis and trade list. New analysis modules added streaks and by-month
  breakdowns, and the prop Monte Carlo now records payout counts.
- An independent review, which found no blocking issues.

## Result

- Of the 70 features listed in the parity list, all but one were built or partly built. A few gaps remained, such as
  live power while editing and a unit switch.
- 60 new API tests were added. The full suite passed with 3,176 tests, 23 skipped and none failed.
- An engine check through the app took 20.8 seconds with a peak child memory of 0.88 GiB. The trial count stayed 1,039.

## What was decided

The price-quote call was kept, on the strength of the vendor's own statement that metadata calls are free. The chart
library's attribution was kept on every chart and in an About panel. Packaging as a desktop app came next.
