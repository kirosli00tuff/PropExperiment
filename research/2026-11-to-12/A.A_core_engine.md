# Stage A.A: The core backtesting engine

Dates: 2026-11-15 | Trials counted: 0 | Running total after: 1,038

## What was asked

Build the base of a new, separate backtester for futures strategies: read price bars safely, price trades with
realistic costs, simulate a strategy minute by minute, and record every run in a ledger that keeps one running count
of trials for the whole program. The count started at 1,038, inherited from the earlier research repository. A "trial"
here is one configuration tested on real data.

## What ran

The base was built as separate parts: a data gateway (the only door through which bars may be read, and it refuses
any date range on a closed list), instrument and calendar tables, a cost model, a fast simulation engine, a metrics
module, a ledger of begin and result records chained by hashes, and a command-line tool. A reference strategy and a
look-ahead check (does the rule use information it could not have had at the time?) were run on synthetic bars first
and then again on real bars.

The engine was compared trade by trade with the earlier repository's own simulator on the same strategy and data.
It was also timed on one Nasdaq future.

## Result

- With the earlier simulator's price-limit rule switched off, 21 of 21 trades matched to the cent on every field.
  With that rule left on, 18 matched and the other three fell into two classes (a refusal on the first day and
  price-limit exits) that both programs counted the same way.
- A first parity run failed on two unclassified trade pairs; a fourth class was ruled and the rerun passed.
- Speed: 10 years of one-minute bars (3.43 million bars) simulated in 31.8 seconds.
- The closed windows were registered, and no run touched one.
- 1,217 tests passed. The trial count was still 1,038, since only engine checks ran, and those add nothing.

## What was decided

The engine was accepted as the base. The next stage added the prop-firm rules and the Monte Carlo layer.
