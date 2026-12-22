# Stage C.G: Preparing the natural gas trials

Dates: 2026-11-20 | Trials counted: 0 | Running total after: 1,039

## What was asked

Turn raw weather files into a daily signal, confirm the engine can run it, and draft both hypotheses so they could be
registered. Registering means fixing the rule, its settings and the pass conditions in writing before the first run.

## What ran

- State weights were built from the number of homes heated by gas, so that cold weather in a gas-heated state counts
  for more. They cover the 48 states and the District of Columbia.
- Code turned each forecast into heating and cooling degree days for the next two weeks.
- The signal was counted, without looking at prices.
- One technical run of the engine on natural gas bars was logged. It tests no idea, so it does not count as a trial.

## Result

- 1,933 of the 1,934 midday model runs were available.
- The signal is well balanced: the forecast turned "more demand" on 47.4% to 48.2% of usable days in the
  fitting years, depending on the forecast range. It was never exactly zero.
- A full year gives about 250 usable days, or about 244 after removing days with scheduled announcements.
- An independent review of the drafts raised 7 blocking items and 12 that should be fixed. Three of the blocking items
  and all 12 of the others were fixed at once; the other four had to be settled before registration.

## What was decided

- The early-morning model runs were also downloaded. The forecast-revision test therefore had four settings instead of
  two, fixed before any result existed.
- The engine would get a guarded way to read daily inputs that blocks any value not yet published at that moment.
- Both weather hypotheses then went to trial (Stage C.H).
