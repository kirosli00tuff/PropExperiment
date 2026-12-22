# S1 and K03: results

**Neither strategy cleared the discovery gate.** The power test is false for both, and their deflated Sharpe ratios are
0.7647 (S1) and 0.4311 (K03) at 1,076 counted trials, against the 0.95 the gate asks for. The two correlate at 0.86, so they are one idea with two exits and
not two sources of return. Neither has had a confirmation read, a single registered test on data never read before: that
test is still ahead, and by the frozen rule S1 is not yet strong enough to propose one.
Nothing here is evidence of a tradable edge, and nothing here has traded.

Both rules port the intraday noise band of Zarattini, Aziz and Barbon, "Beat the Market: An Effective Intraday Momentum
Strategy for S&P500 ETF (SPY)" (2024), to Nasdaq-100 futures.

- **K03** came first (2026-11-26, trial 1,052). It trades at most once a day, exits when the price falls back inside the
  band, and adds a fixed stop that the paper does not have.
- **S1** (2026-12-19, trial 1,076) follows the paper more closely: the exit also uses the VWAP, re-entry is allowed and
  there is no fixed stop. Its rule was [frozen before the run](s1_rule.md).

Code, in [backtester/strategies](../backtester/strategies): `s1_nq_noise_vwap.py`, `k03_nq_noise.py` and
`k03_mnq_noise.py` (the same rule as `k03_nq_noise.py` on the micro contract; it has not been run on real data).

## Figures

One NQ contract, one-minute bars, 2010-06-07 to 2024-02-29, 3,531 trade dates. Net figures are after commission and a
measured slippage model. "Extra ticks" adds that many NQ ticks of slippage to each side of every trade.

| Figure | S1 | K03 |
|---|---|---|
| Trades | 2,455 | 1,986 |
| Trades a year | 175.21 | 141.74 |
| Standard deviation of a trade's net, USD | 1,031.33 | 1,023.87 |
| Gross a trade, USD (in standard deviations) | 96.01 (0.0931) | 87.46 (0.0854) |
| Net a trade, no extra ticks, USD | 80.43 (0.0780) | 71.68 (0.0700) |
| Net a trade, 1 extra tick, USD | 70.43 (0.0683) | 61.68 (0.0602) |
| Net a trade, 2 extra ticks, USD | 60.43 (0.0586) | 51.68 (0.0505) |
| Yearly net Sharpe, 0 / 1 / 2 extra ticks | 1.056 / 0.925 / 0.793 | 0.833 / 0.717 / 0.601 |
| z-score, 0 / 1 / 2 extra ticks | 3.954 / 3.461 / 2.967 | 3.116 / 2.682 / 2.248 |
| Total net, no extra ticks, USD | 197,452 | 142,351 |
| Walk-forward folds with a positive net | 4 of 5 | 4 of 5 |
| Deflated Sharpe ratio at N 1,076 | 0.7647 | 0.4311 |
| Power test passed | false | false |
| Net a trade against the minimum the power test needs, USD | 80.42 against 120.78 | 71.67 against 133.38 |
| Correlation of daily nets | 0.8624 over 3,531 dates | |

The power test row cuts to the cent where the rows above round. These are historical simulations of one contract on data that was open to research. The deflated Sharpe ratio asks how
likely the result is to beat the best of 1,076 lucky tries. K03's own trial record shows 0.4338, because the count was
1,052 when it ran.

## After the haircut

The haircut corrects for the 21 candidates of the stage that first tried the idea. Section 3 of the
[frozen rule](s1_rule.md) gives the method. All rows use one extra tick a side.

| Haircut figure | S1, Topstep commission | S1, Lucid commission | K03, Topstep commission |
|---|---|---|---|
| Yearly net Sharpe before the haircut | 0.9245 | 0.9282 | 0.7166 |
| z-score | 3.4607 | 3.4745 | 2.6824 |
| One-sided p-value | 0.000269 | 0.000256 | 0.003655 |
| Share of the Sharpe kept | 0.7319 | 0.7341 | 0.5321 |
| **Yearly net Sharpe after the haircut** | **0.6766** | **0.6814** | **0.3813** |
| Gain per trade implied by the z-score, before the haircut, in standard deviations | 0.0698 | 0.0701 | 0.0602 |

Without the extra tick, the haircut Sharpe would be 0.8426 for S1 and 0.5530 for K03. The rule named the one-tick figure
as primary before the run, so the higher figures decide nothing.

## Reading

- By the frozen decision rule, S1 is the "better anchor": above K03's 0.38 and below the 0.80 that would have
  proposed a confirmation read. It replaced K03 as the reference strategy, and discovery stayed paused.
- The closer port earns more per trade and trades more often than K03. The raw Sharpe is still below what the paper
  reports, so the missing rules explain only part of the gap.
- The power test fails because the gain per trade is smaller than the smallest gain this many trials allows us to tell
  from luck.

Left out of this page: trade lists, daily series, individual trade dates, any data window that has not been read, and
the simulated value of prop-firm accounts.
