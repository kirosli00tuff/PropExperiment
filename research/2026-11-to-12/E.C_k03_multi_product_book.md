# Stage E.C: The K03 rule on other products

Dates: 2026-12-17 | Trials counted: 4 | Running total after: 1,075

## What was asked

K03 had passed the member test on the Nasdaq future. Does the same noise-band rule, applied to unrelated products,
add up to a steadier book that could trade a prop-firm account?

## What ran

Four new trials: gold, crude oil, the euro and wheat. Members, equal-risk weights and a volatility target were frozen
before any of their prices were read, and every member had to be kept whatever its result. K03's earlier run was
reused. "Stress" means a pre-set amount of extra slippage. The trials ran on the full-size contracts' price history
(GC, CL, 6E, ZW); the table gives the result for the contract named in each row.

## Result

No trial passed the discovery gate, and the book failed.

| Member (one contract) | Trades | Net at base costs, dollars | Net at stress, dollars |
|---|---|---|---|
| K03, micro Nasdaq | 1,986 | 13,246 | 9,274 |
| Micro gold | 1,791 | -2,697 | -9,861 |
| Micro crude oil | 2,018 | 511 | -7,561 |
| Micro euro | 1,948 | -14,953 | -19,823 |
| Wheat | 649 | -5,158 | -21,383 |

- The weighted book lost 172,010 dollars at base costs (Sharpe ratio -0.91) and 468,024 at stress (-2.47) with
  Topstep's costs. With Lucid's costs it lost 113,364 and 371,099.
- The members were nearly independent, with no daily correlation above 0.089 in size. Independence does not help when
  the parts lose money.
- Gold, crude oil and wheat were profitable before costs. Costs took all of it.
- Most of the euro loss came from 87 stop exits that may reflect a fault in the older price file. The result was kept.
- A review found an error in the estimate made before the trials. Members with "no edge" had been given zero profit
  after costs, when they should have paid their costs. With that corrected the plan would have stopped before the four
  trials.

## What was decided

The noise-band rule was closed outside equity index futures. From here on, an idea with an unknown edge is assumed to
make zero before costs, so it is charged its costs. A paper count of remaining candidates came next (Stage E.D).
