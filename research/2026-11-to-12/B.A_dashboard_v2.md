# Stage B.A: Dashboard version 2

Dates: 2026-11-17 | Trials counted: 0 | Running total after: 1,039

## What was asked

Rebuild the browser dashboard so that one person can take a strategy from pasted code to a counted result without
using the command line: dark theme, a left menu with Backtest, Runs and Venues pages, and five clear steps on the
Backtest page.

## What ran

Six items were built from a written design: the theme and menu; upload and a free check of a strategy; a data page
showing which windows are open, closed, on disk or missing, with a cost quote for a missing range (the quote uses a
free, metered-price lookup and cannot buy anything); a run step that shows the trial-count change before a counted
run; a results view and a Runs table; and a Venues page that ranks firm plans. Every run goes through the same
command-line tool in a subprocess, with a memory cap, a timeout and a lock that allows one run at a time. Apart from
the upload, run and quote modules, the dashboard stays read-only. No independent review was done in this stage.

## Result

- The full suite grew to about 2,768 tests, all passing, across four commits. One intermediate failure was a test
  that held a fake key as a literal; it was renamed.
- The ledger file was byte-identical before and after (the count stayed 1,039).
- A free check appends zero-count records to the ledger, as the command line does.
- The quote was not tested against the live service.

## What was decided

Several open choices were recorded, including a button to commit the strategy and hypothesis files from the page
(adopted in the next stage), keeping the check's ledger records, and the memory limit for real trials.
