# Stage C.B: Groundwork for the natural gas study

Dates: 2026-11-17 | Trials counted: 0 | Running total after: 1,039

## What was asked

Finish the storage data, and work out how large an edge a natural gas rule would need before a test could see it.

## What ran

- The five-year storage average was derived from the weekly levels.
- The unusual holiday release time was checked against the official schedule.
- A power table was computed. Power is the chance that a test detects an edge that is really there. The table gives
  the smallest detectable edge for different trade counts and test lengths. It uses volatility and cost figures, not
  the results of any rule.

## Result

- 619 of the 880 weeks have a derived five-year average; the first is in 2015.
- The holiday release time was confirmed.
- With a 30-minute hold and a one-year test, a rule trading 250 times a year must average 14.9 ticks (149 dollars) a
  trade before costs to be detected. At 1,000 trades a year the figure is 7.8 ticks (78 dollars).
- In units of volatility the edge after costs must be 0.41 standard deviations a trade at 250 trades a year, and 0.19
  at 1,000.
- A rule that trades only on storage-report days, about 50 a year, needs 2.11 standard deviations. That is far beyond
  any plausible edge.
- These figures had no independent check in this stage.

## What was decided

A longer research stage (C.C) followed, with several topics studied separately and each report checked by a second
reader. It was limited to reading and design: no prices, no trials.
