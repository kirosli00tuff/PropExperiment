# Stage D.B: The first book

Dates: 2026-11-26 | Trials counted: 21 | Running total after: 1,070

## What was asked

Can several small, independent intraday rules be combined into one portfolio (a "book") that is strong enough for a
confirmation test, even if no single rule is?

## What ran

Twenty-one rules, one setting each, on index, currency, gold and Treasury futures. The rule for choosing members was
committed before the first run: at least two members, each profitable with extra slippage and stable over time. All
runs used the fitting window, 2010-06-07 to 2024-02-29, or the part of it for which bars were held.

## Result

- Fifteen rules completed. Fourteen failed and one passed the member test.
- Six currency rules stopped at the start because their commission was missing from the fee table. They read no prices
  but still count as trials.
- The one that passed is K03. It trades the Nasdaq future when price leaves the range that is normal for that time of
  day (the "noise band").
- K03 made 1,986 trades and 142,351 dollars after base costs on one full-size contract, and 102,631 dollars with two
  extra ticks of slippage a side. Four of five consecutive sub-periods were profitable.
- Its z-score (average result divided by its uncertainty) was 3.116 at base costs and 2.248 at the higher costs.
- K03 was the best of 21, so its edge was discounted by a "haircut" for that choice. What remains is 0.032 standard
  deviations a trade.
- No trial passed the discovery gate, K03 included. The gate deflates for all 1,070 trials.
- With one member there was no book. At its discounted edge K03 alone would need about 61 years of new data for a
  convincing test.

## What was decided

No book was formed and no confirmation read was spent. A missing fee row now stops a run before it is counted. The
next step was a wider search on paper (Stage D.C).
