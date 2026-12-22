# Stage E.B: One energy trial

Dates: 2026-12-17 | Trials counted: 1 | Running total after: 1,071

## What was asked

Does crude oil reverse its US-day move during the following Asian session?

## What ran

One rule with one setting and no stop, target or filter, on one full-size CL (crude oil) contract from 2010-07 to
2024-02. The rule file was frozen before any price was read. It also fixed what each outcome would mean and barred
testing the opposite direction afterwards. An independent review reproduced the figures with its own code.

## Result

The idea failed clearly, and did not pass the discovery gate.

| | Net, dollars | Per trade, dollars | z-score |
|---|---|---|---|
| Base costs | -104,028 | -31.47 | -4.02 |
| One extra tick a side | -170,148 | -51.47 | -6.58 |
| Two extra ticks a side | -236,268 | -71.47 | -9.13 |

- It made 3,306 trades and lost 40,530 dollars even before costs, so cheaper execution would not save it.
- None of the five sub-periods was profitable.
- Random entries at the same times of day did better in 94% of 1,000 draws.
- The published evidence came from Shanghai crude. The effect was absent in US crude both before and after Shanghai
  trading began in 2018.
- The deflated Sharpe ratio, a probability that adjusts for all trials so far, was effectively zero. The gate asks for
  0.95.
- The reverse rule is not a finding. It was seen after the fact, and its best t-statistic before costs is 1.64.

## What was decided

The idea was closed with no re-run. Commission rows were added for heating oil, gasoline and three currencies, which
fixed the gap found in Stage D.B. The six currency rules stopped there were not registered again. The next stage
tested K03's rule on other products (Stage E.C).
