# Stage E.37: Census of intraday trading ideas

Dates: 2026-11-12 to 2026-11-13 | Trials counted: 0 | Running total after: 1,038

## What was asked

Is any directional idea, from published research or from what traders report online, strong enough to deserve a
test on real data? A "trial" here means one rule with fixed settings run on real prices. Every trial raises the bar
for the next one, so ideas were graded on paper first.

## What ran

Desk work only; no prices were read and no data was bought.

- A survey of 101 approaches that people report for automated trading of prop-firm accounts, graded by evidence.
- A list of 85 sources and research lines already used by the project: 38 that had been tested and 47 that had been
  examined but not tested.
- A scoring rule with seven criteria, frozen before any idea was scored. To qualify, an idea needed a total of at
  least 2.00 and no score of zero.
- Fifteen candidate ideas, scored and reviewed in several rounds. Seven scores changed in review.

## Result

- Nothing qualified, so nothing was proposed for testing.
- Of the 101 online approaches, 1 had evidence in the top grade, 20 in the middle grade and 80 in the lowest.
- One candidate reached 2.00, but it was a calculation about prop-firm rules that the project had already done, so
  it scored zero on novelty. The next best total was 1.50.
- The other 14 all scored zero on test power: no published effect turned into an edge per trade large enough to
  clear the cost of trading MNQ, MES or MCL (the micro Nasdaq, S&P 500 and crude oil futures) and still be
  detectable.
- This matches the earlier tests, which tended to miss by about one tick a trade after costs. A tick is the smallest
  price step.
- Limit: the last review rounds were less independent than planned. No other reading of the rule changed the result.

## What was decided

The result was accepted, nothing was registered, and the search for another directional idea was put on hold. Work
moved to building a separate backtester with prop-firm rules built in, which carried the trial count forward.
