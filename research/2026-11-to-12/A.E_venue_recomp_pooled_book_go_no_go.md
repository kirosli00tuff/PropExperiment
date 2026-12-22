# Stage A.E: Venue recomputation and the pooled-book go/no-go

Dates: 2026-11-16 to 2026-11-17 | Trials counted: 0 | Running total after: 1,039

## What was asked

Two questions, answered on paper before any new data was read. First: which prop-firm plans and which products give a
strategy the best chance, once costs and rules are counted? Second: could a "pooled book", many low-activity
configurations from earlier research combined into one portfolio, be tested with enough power to be worth a try?
Low activity means a configuration that the earlier research had closed because it traded too rarely to judge.

## What ran

- A recomputation of every firm plan by product, from the earlier repository's own tables.
- A desk count of the earlier configurations closed for low activity, then a power calculation for a pooled book of
  the positive ones.
- New engine features: a hypothesis type for books, event-window costs (extra cost for trading around scheduled data
  releases, equal to the earlier repository's version), and nine version-2 items such as price limits, artifact
  hashes and a cost-matched baseline.
- One review: 0 blocking, 5 should-fix, 16 notes; one round of repairs.

## Result

- 364 configurations had been closed for low activity; 21 had a positive average.
- Verdict: no-go. The average in-sample gain of the 20-member soy book, 12.09 dollars a trade, was far below the
  smallest edge a test could tell from luck. That average is itself an upper bound, because the members were chosen
  for being positive.
- At 1,039 trials, a one-year test could detect no gross edge below 0.112 standard deviations a trade. A standard
  deviation here is the spread of one trade's result.
- No trial was registered, and the ledger was unchanged.

## What was decided

The pooled-book idea was dropped. Event-window costs became available but unused, and the version-2 items went into
the codebase. A small fix stage followed (Stage A.F).
