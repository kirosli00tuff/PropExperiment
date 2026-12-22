# S1: the frozen rule

This rule was written down and committed before the strategy was registered and before any bar was read for it. It is
a port of one published variant of the intraday momentum rule in Carlo Zarattini, Andrew Aziz and Andrea Barbon,
"Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)" (2024). The idea is theirs. The port
to Nasdaq-100 futures and any mistake in it are ours.

Code: [backtester/strategies/s1_nq_noise_vwap.py](../backtester/strategies/s1_nq_noise_vwap.py).
Results: [s1_k03_results.md](s1_k03_results.md).

## 1. The rule

One contract of NQ (the E-mini Nasdaq-100 future). All clocks are Chicago time (CT).

- **Band.** For each half-hour mark, take the average absolute move from the 08:30 open to that mark over the 14
  previous trade dates. The upper band is the higher of today's 08:30 open and yesterday's 15:00 close, raised by that
  average. The lower band is the lower of the two, reduced by it. Inside the band is the "noise area".
- **Marks.** Every 30 minutes from 09:00 to 14:30. The rule acts only at marks.
- **Entry.** When flat at a mark: long if the close is above the upper band, short if it is below the lower band.
- **Exit.** At a mark: a long closes when the price is at or below the higher of the upper band and the VWAP (the
  volume-weighted average price since 08:30). A short closes when the price is at or above the lower of the lower band
  and the VWAP.
- **Re-entry.** After an exit on the same date, a new entry needs the close to be outside the band and also beyond the
  VWAP on that side.
- **No fixed stop and no target.** Any open position closes at 15:00.
- **One configuration.** No grid, no tuning, no second market.

Three points are readings, because the paper does not settle them: the last mark is 14:30, re-entry follows the condition
above, and the VWAP uses the typical price (high + low + close) / 3 from 08:30.

## 2. How the engine expresses it

- A mark's decision uses the last bar completed by the mark. The order fills at the open of the next bar.
- Comparisons use exact integers. No rounding decides a trade.
- The engine has no one-step reversal. If a mark closes a long and also qualifies for a short, the exit fills first and
  the short fills one bar later.
- With fewer than 14 earlier dates for a mark, nothing happens at that mark.

## 3. The primary figure, fixed in advance

The primary figure is the yearly net Sharpe ratio with one extra tick of slippage a side, after a haircut for the number
of candidates tried:

- z = Sharpe × sqrt(days / 252), and p is its one-sided normal p-value;
- p is multiplied by 21, the number of candidates in the stage that first tried this idea (a Bonferroni correction);
- the corrected p is turned back into a z, and the Sharpe ratio is scaled by the ratio of the two.

It is computed with the commissions of two prop firms, Topstep and Lucid.

## 4. The decision rule, fixed in advance

| Outcome | Condition | Consequence |
|---|---|---|
| Promising | haircut Sharpe at least 0.80, still positive with one extra tick of slippage, and a positive simulated account value | propose a confirmation read |
| Better anchor | haircut Sharpe above K03's 0.38, but not promising | S1 replaces K03 as the reference strategy; discovery stays paused |
| No better | haircut Sharpe at or below 0.38 | no further variant of this idea |

The discovery gate gives its own verdict beside this rule. The rule does not replace it.
