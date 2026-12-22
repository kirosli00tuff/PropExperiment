# Stage C.A: Free input data for natural gas research

Dates: 2026-11-17 | Trials counted: 0 | Running total after: 1,039

## What was asked

Natural gas was the first product chosen for research on the new backtester. Which inputs that move its price,
mainly storage and weather, can be had free and with terms that allow automated download?

## What ran

Two public-domain sources were downloaded and joined to the known release times of the weekly US storage report:

- weekly gas in storage for the Lower 48 states, from the US Energy Information Administration (EIA);
- daily heating and cooling degree days from the US Climate Prediction Center. A degree day measures how far a
  day's temperature is from 65 F, a common proxy for heating or cooling demand.

No price was read and no trading rule was run.

## Result

- 880 weeks of storage levels, starting in 2010. Every known release time matched a storage week.
- 6,163 days of degree-day data with no gap.
- Two gaps remained. The published five-year storage average sits on a site that refuses automated access, so it was
  skipped. Analysts' forecasts of the storage number are not free, so a true "surprise" could not be measured.
- The weekly change is a difference between two published levels, which can differ slightly from the official change.
- There was no independent review of this small stage.

## What was decided

The five-year average would be computed from the 880 weeks and labelled as derived. One unusual holiday release time
would be confirmed before use. Both were done in Stage C.B.
