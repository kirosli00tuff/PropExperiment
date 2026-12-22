# Stage A.I: The confirmation ledger and the book report

Dates: late November 2026 | Trials counted: 0 | Running total after: unchanged

## What was asked

Build the confirmation ledger designed in the previous stage, together with a report for books (portfolios of several
rules), and prove that the guard around never-read data cannot be bypassed.

## What ran

- Three new record types in the same hash-chained ledger (a confirmation read, its begin and its verdict). A read's
  index is spent when it is registered and never reused, and reads are counted apart from the trial count.
- A guard in the data gateway: any request for never-read data is refused unless it carries a grant that is checked
  against the ledger. Refusal was tested on every path, including the command line, the app, the server, two scripts
  and a forged permit.
- A verdict script that computes the outcome in exact arithmetic, records its own hash, and allows no re-run, no second
  read on a window and no change of members.
- A book report: pooled daily result to the cent, the plan's account cap applied, and a prop Monte Carlo of the book.
- Simulations of the final constants and of the size (false-pass rate) of the real code path.

## Result

- In a simulation of 40 cell and data-law pairs, none exceeded its nominal level by more than 2 standard errors; the
  largest ratio of rate to level was 0.607.
- When a design was set at the minimum trade count, 49% of simulated lives failed on trade count alone. The rule was
  left unchanged and the finding recorded.
- About 20 closed doors were refused by name on a temporary ledger while its bytes stayed equal.
- 4,289 tests passed, against 3,707 before the stage.

## What was decided

The confirmation mechanism is in force and no read has been spent. A confirmation read is a one-time test on data never
read before, and its verdict comes only from the script.
