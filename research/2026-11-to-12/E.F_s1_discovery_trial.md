# Stage E.F: The S1 discovery trial

Dates: 2026-12-19 | Trials counted: 1 | Running total after: 1,076

## What was asked

Does a faithful copy of K03's source paper do better than K03 did? The three possible verdicts were fixed before any
price was read.

## What ran

One trial of S1 on the Nasdaq future over the fitting window, 2010-06-07 to 2024-02-29, with K03's costs and haircut.
Position size was one unit, not the paper's volatility-based size.

## Result

- S1 made 175.2 trades a year and 70.43 dollars a trade after costs with one extra tick of slippage a side. K03 made
  141.7 and 61.68.
- Its yearly Sharpe ratio after the haircut was 0.6814 with Lucid's costs and 0.6766 with Topstep's, against 0.3813
  for K03.
- Four of five sub-periods were profitable.
- It did not pass the discovery gate: the deflated Sharpe ratio was 0.7647, against 0.95 needed.
- Its daily results have a correlation of 0.862 with K03's. It is the same signal with a better exit, not a second
  source of return.

The full account is in [../s1_k03_results.md](../s1_k03_results.md).

## What was decided

S1 replaced K03 as the project's reference strategy. It beat K03 but missed the 0.80 needed to go further, so the
pause on discovery stayed. S1 is not called an edge.
