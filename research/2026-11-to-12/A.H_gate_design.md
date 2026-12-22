# Stage A.H: Gate design (desk only)

Dates: late November 2026 | Trials counted: 0 | Running total after: unchanged

## What was asked

By late November the bar a rule must clear had grown very high, because the discovery gate deflates every result for all
earlier tries. The question was whether any honest design could lower that bar. This was a paper and simulation
stage: nothing was adopted and no market data was read.

## What ran

- An audit of the 20 places in the code where the trial count enters, and what each does with it.
- A simulated design with two steps: discovery under the global count, then a single pre-registered "confirmation
  read" on data no line of either repository has ever read. Because such a read is a fresh, one-time test, it needs no
  allowance for how many ideas were tried before it. Instead a total error budget of 0.05 is spread over all reads in
  the program's life, each read getting a smaller share.
- A simulation with 200,000 lives per cell, with and without loopholes: re-running after a failure, picking the
  window after looking, peeking, one ledger per product, and a leaked window.
- Two other levers, an effective trial count and a pooled book of independent rules, were costed.

## Result

- Under the existing gate, a one-year test with 250 trades needed a t-statistic of about 5.95; luck in the trial count
  accounted for 55% of that. In this draft a first confirmation read needed about
  3.03; the adopted design gives 2.97.
- With every rule null, the false-pass rate of the design was 0.0248, 0.0406, 0.0449 and 0.0485 after 1, 5, 10 and 50
  reads, each under 0.05. Every loophole pushed it above 0.05, so most were closed by explicit clauses; a leak across
  product classes stayed open.
- An effective trial count could only be estimated, between 167 and 1,029, so it was not adopted as a bound.

## What was decided

The confirmation ledger was accepted as the design to build, with the present discovery gate, trial count and
deflated Sharpe left unchanged. Building it was the next stage (A.I).
