# Stage B.E: Public portfolio copy of the backtester

Dates: 2026-11-19 | Trials counted: 0 | Running total after: 1,039

## What was asked

Produce a public version of the backtester that shows the engineering without any of the private research, data or
history behind it, so that it can stand as a portfolio piece.

## What ran

A cleaned copy was made from the private repository, with a new history, a new README and a fresh ledger at zero.
The copy includes a synthetic demo: a seeded fake Nasdaq-style store of about 850,000 one-minute bars, read through the
normal data gateway, then a check, a synthetic run, a prop Monte Carlo and the ledger status. The copy was checked
with secret scans, pattern scans and an independent review before it was accepted. It was then published.

## Result

- The demo runs end to end in 7.3 seconds with a trial count of 0.
- On the public copy, 2,489 tests passed, 25 were skipped and none failed; the linter was clean and the type checker
  reported no errors.
- The copy carries no vendor data, no private results and no keys, and needs nothing outside the repository.

## What was decided

The cleaned copy was published on 2026-11-19, with an MIT licence. The
private repository carries on unchanged.
