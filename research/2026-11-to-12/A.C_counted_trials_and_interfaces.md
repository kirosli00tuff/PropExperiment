# Stage A.C: Counted trials, analysis suite and interfaces

Dates: 2026-11-16 | Trials counted: 1 | Running total after: 1,039

## What was asked

Finish version 1: make every real-data run a counted, pre-registered trial; add a standard set of analyses to every
run; and give both a person and a command-line session a way to use it.

## What ran

- Trial rules. A hypothesis file states the idea, the settings to be tried and a budget before any data is read.
  Registration checks it, and the ledger count rises when a trial begins. Every refusal path was tested.
- An analysis suite of seven parts: cost stress, a random-entry baseline, a power check (how large an
  edge a test could detect), walk-forward folds, a parameter neighbourhood, breakdowns by period and hour, and
  position sizing. Each has tests with known answers on synthetic data.
- One service layer shared by the command line, a server with 10 tools for automated sessions, and a read-only
  dashboard with three pages. A strategy template and a JSON result contract were added.
- One real-data plumbing trial, labelled a test, to prove the real engine runs under the trial rules.
- An independent review found 2 blocking and 5 should-fix items; one fix round repaired all seven.

## Result

- The planted-edge simulations had power of 0.81 to 0.88 against a 0.80 target.
- A zero-edge time-of-day rule fell inside the baseline's 5-to-95-percent range in 17 of 20 runs; a planted edge sat
  above every draw.
- The review found no way to run a counted configuration without raising the count.
- 1,990 tests passed.

## What was decided

Version 1 was declared complete. The plumbing trial moved the count from 1,038 to 1,039. Event-window costs and a
book-level hypothesis type were left for the next round.
