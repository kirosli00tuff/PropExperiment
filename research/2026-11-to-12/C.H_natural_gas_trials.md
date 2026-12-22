# Stage C.H: Natural gas weather trials

Dates: 2026-11-25 | Trials counted: 10 | Running total after: 1,049

## What was asked

Do natural gas futures keep moving in the direction of new weather information, for long enough to trade?

- Idea 1, forecast revision: buy when the latest US weather model run implies more gas demand than an earlier run,
  sell when it implies less.
- Idea 2, outlook bulletin: trade in the direction of the government's 6-to-14-day temperature outlook.

## What ran

Both ideas were registered first, with their settings and pass conditions. Idea 1 had four settings and idea 2 had
six. All ten ran once on the registered fitting years, all before March 2024, with one full-size contract and costs
included. An independent review looked for use of future information and found none.

## Result

No trial passed the discovery gate, the set of conditions a rule must meet before it may be called an edge. All ten
lost money.

| | Forecast revision | Outlook bulletin |
|---|---|---|
| Settings tried | 4 | 6 |
| Trades per setting | 714 to 717 | 1,705 to 1,741 |
| Net result per setting | -17,678 to -30,472 dollars | -44,967 to -49,954 dollars |
| Daily Sharpe ratio | -0.063 to -0.109 | -0.267 to -0.294 |
| Best-of-group p-value (0.05 needed) | 0.645 | 0.35 |
| Validation paths above zero (4 of 5 needed) | 0 | 0 |

The Sharpe ratio is average return divided by its volatility. The best-of-group p-value allows for having tried
several settings.

By the registered rules both ideas were dropped. Three runs that had been budgeted for follow-up were not used, since
no setting earned one.

## What was decided

Research on natural gas was closed. A related variant with more forecast runs a day was not drafted, because the
first test showed not even a weak sign of an effect. The next product was the Dow future (Stage D.A).
