# Stage A.B: Prop-firm rules and Monte Carlo

Dates: 2026-11-16 | Trials counted: 0 | Running total after: 1,038

## What was asked

A prop firm sells an evaluation: you trade a simulated account and must reach a profit target without breaking a
loss limit, then you are funded and can withdraw payouts. This stage asked for those rules to be written as data,
run by one general rule engine, and used to turn a backtest into the odds of passing and the value of being funded.

## What ran

- A file format for firm rules, where every value carries its source and anything unknown is marked unknown.
- One rule engine, in a plain version and a fast version that agree on every field. It covers trailing and fixed
  loss floors, daily loss limits, consistency rules, size limits, payout conditions and fees.
- Monte Carlo on top: it rebuilds many possible trade sequences from one run (a stationary block bootstrap, which
  resamples blocks of days so streaks survive) and reports the chance of passing, days to pass, cost to reach
  funding and the chance of breach before the first payout, each with its sampling error.
- Twelve plan files for five firms.
- Tests against known answers, and against the earlier repository's own funnel code.

An independent review found 1 blocking issue, 5 should-fix items and 12 notes; all blocking and should-fix items were
repaired in one round.

## Result

- On 2,000 paths the new engine and the earlier funnel code agreed on pass or fail, days and payouts.
- A coin-flip strategy with a known 0.6 pass rate came out at 0.60335, with a standard error of 0.00346.
- The 45 rule items of the first firm plan were each tied to a recorded source.
- A demo run on the losing reference strategy gave pass chances of 7.5% to 22.5% across the 12 plans.
- 1,510 tests passed.

## What was decided

The prop layer was accepted. Trial counting, the analysis suite and the interfaces came next.
