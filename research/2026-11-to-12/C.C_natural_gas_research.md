# Stage C.C: Natural gas research and desk design

Dates: 2026-11-18 | Trials counted: 0 | Running total after: 1,039

## What was asked

Is there a documented reason for natural gas futures to move predictably within the day, by enough to beat costs and
be detected? If so, which ideas should be tested first?

## What ran

Ten research reports covered the storage report, weather model runs, order flow, traders' accounts, test design,
flow data, links to other markets, outlook bulletins, execution, and the reliability of archive time stamps. Each
report was checked once and corrected once. No price was read.

- The reports made 573 claims. The checks covered the 194 that conclusions rested on.
- 172 of those were confirmed, 8 were wrong and 14 were not supported by the source. The errors were corrected.

## Result

- No natural gas mechanism had checked evidence of an edge large enough to detect.
- In a one-year test, a rule trading 250 times a year with a 30-minute hold must average 14.9 ticks a trade before
  costs (one tick is 10 dollars). The closest documented effect, prices continuing in the same direction before the
  daily settlement, was 2.14 to 2.65 ticks.
- A round trip was estimated to cost 1.67 ticks.
- The ideas were therefore ranked by how cleanly they could be tested, not by expected profit. First was a change in
  the weather forecast between two runs of the main US model. Second was the US government's 6-to-14-day weather
  outlook. For both, no one had measured an intraday price reaction.
- The expected outcome was stated in advance: probably no edge, but weather was the one natural gas driver the
  project had never tested.

## What was decided

The free weather downloads were approved. Checks on time stamps and missing files had to pass before either weather
idea could become a trial. Nothing was bought. A small library of statistical methods was also requested (Stage C.F).
