# Stage E.36 null report (protocol v1.1 P10.5; E.32 P10; prompt Part E, K1)

Lead's report, composed by W/e/make_reports.py from the files listed in section 12. W = reports/stage_e36_briefs/work. Paths starting derived/e36 are under /mnt/large-storage/market_data/PropExperiment/. A date is a trade date; net is in ZL ticks per contract at Topstep (market order, L = 1 s, fee 0.880 ticks); one tick is USD 6.00.

## 1. Result

**No configuration of the 200 passes the gates, and the top of the distribution does not separate from the synthetic null.** Tier A is empty, K1 applies, and per E.32b section 6 the directional program stops (section 11).

- **The search.** 200 of 200 configurations ran on the 796 OOF dates, none cut and none failed, at registered N 1038 (838 before).
- **The funnel.** 78 configurations pass G1 (activity) and 6 pass G2 (edge), and none passes both. Every G1 passer has a negative mean net; the best is -1.015 ticks a trade. The 6 G2 passers trade 1 to 90 times over 796 dates. None passes G3, G4 or G5.
- **The best series.** E36-CT15G2200 has daily Sharpe (SR_d) 0.0516 and t 1.455, on 4 trades. A record of 4 trades supports no estimate of an edge. SR0 at N 1038 is 0.1158 and the binding threshold is 0.2028; no configuration reaches either.
- **Beside the null.** The real maximum is below the largest of the 400 synthetic series (0.0682). The best configuration of 20 in 4 of the 20 null seeds reached it. Those maxima are over 20 configurations, not 200, and the null grid is S_pool x {F15, T30} only. Below the top, the two differ at the grid points in both directions: real T30 series lose less than their null and real F15 series lose more. Section 4 shows it and why it is no evidence of a net edge.
- **Multiple comparisons.** BH at q = 0.10 rejects 0 of 200, smallest one-sided p 0.0728. Holm rejects 0. PBO is 0.5286, inside the band of about 0.13-0.83 the protocol quotes for a null search.

**What this does not show.** It does not show that ZL has no intraday edge. It shows that these 200 configurations, on these dates under these rules, show no edge of the size the gates need. Section 6 gives the sizes the search could not resolve, section 10 the dates it never looked at, and section 8 explains why no null statement is supportable for any family.

## 2. (a) The gate funnel

| gate | alone (select36) | alone (recomputed) | in order (select36) | in order (recomputed) |
|---|---|---|---|---|
| G1 | 78 | 78 | 78 | 78 |
| G2 | 6 | 6 | 0 | 0 |
| G3 | 0 | 0 | 0 | 0 |
| G4 | 0 | 0 | 0 | 0 |
| G5 | 0 | 0 | 0 | 0 |

Failed configurations: 0 of 200. Source: reports/stage_e36_briefs/work/select/P8_select36.json and derived/e36/search/<cid>/daily.parquet.

G1 passers and G2 passers:

Mean net per trade is at Topstep (market, L = 1 s, f 0.880 ticks). The protocol names Topstep only (P8, E.32b recs 4.5), so there is no per-firm table.

Over the 185 configurations with trades: mean net per trade min -9.607, median -2.511, max 26.370 ticks; 10 above 0. DSR at N 1038, per configuration, in W/d/selection_table_200.md; G3 passes 0. Largest DSR 0.0109. Source: derived/e36/search/<cid>/daily.parquet, derived/e36/search/<cid>/trades.parquet.

| label | configs | never trade | trades pooled | trades min (with trades) | median (with trades) | max | G1 | G2 | SR_d > 0 |
|---|---|---|---|---|---|---|---|---|---|
| F15 | 40 | 4 | 3424 | 16 | 65.5 | 296 | 0 | 2 | 6 |
| F30 | 40 | 4 | 41678 | 96 | 1036.5 | 2185 | 11 | 0 | 0 |
| F60 | 40 | 4 | 59036 | 1145 | 1650.5 | 2105 | 36 | 0 | 0 |
| T15 | 40 | 3 | 18412 | 1 | 276 | 1601 | 10 | 3 | 3 |
| T30 | 40 | 0 | 68108 | 90 | 1558.0 | 3602 | 21 | 1 | 1 |

G1 passers (78): largest mean net -1.015 ticks (E36-CF60G3200), largest SR_d -0.0347, 0 with SR_d > 0. G2 passers (6 of 6 fail G1):

| id | trades | dates with a trade | mean net | SR_d | t | G1 |
|---|---|---|---|---|---|---|
| E36-CT15G2200 | 4 | 3 | 26.370 | 0.0516 | 1.455 | N |
| E36-BT15G3050 | 1 | 1 | 24.120 | 0.0355 | 1.001 | N |
| E36-CT15G3200 | 1 | 1 | 10.120 | 0.0355 | 1.001 | N |
| E36-PF15L010E | 21 | 13 | 5.691 | 0.0469 | 1.323 | N |
| E36-CT30L001E | 90 | 47 | 1.842 | 0.0263 | 0.743 | N |
| E36-PF15L001A | 34 | 22 | 0.649 | 0.0048 | 0.136 | N |

## 3. (b) The 10 best by SR_d, with every P6.2 statistic

P8's total order, gates ignored. 0 of the 10 pass G1; their trade counts run from 1 to 90, against G1's floor of 796.

#### Moments and trades (P6.2; moments() and t_stat())

| rank | id | set | label | model | mean | SD | SR_d | skew | raw kurt | t | trades | trades/date | mean net | hit rate | dates share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | E36-CT15G2200 | S_crush | T15 | LGBM | 0.133 | 2.569 | 0.0516 | 22.53 | 542.2 | 1.455 | 4 | 0.005 | 26.370 | 1.000 | 0.004 |
| 2 | E36-PF15L010E | S_prop | F15 | LOGIT | 0.150 | 3.201 | 0.0469 | 7.72 | 146.9 | 1.323 | 21 | 0.026 | 5.691 | 0.619 | 0.016 |
| 3 | E36-CT15G3200 | S_crush | T15 | LGBM | 0.013 | 0.358 | 0.0355 | 28.16 | 794.0 | 1.001 | 1 | 0.001 | 10.120 | 1.000 | 0.001 |
| 4 | E36-BT15G3050 | S_book | T15 | LGBM | 0.030 | 0.854 | 0.0355 | 28.16 | 794.0 | 1.001 | 1 | 0.001 | 24.120 | 1.000 | 0.001 |
| 5 | E36-CT30L001E | S_crush | T30 | LOGIT | 0.208 | 7.912 | 0.0263 | 4.42 | 71.0 | 0.743 | 90 | 0.113 | 1.842 | 0.556 | 0.059 |
| 6 | E36-BF15L100E | S_book | F15 | LOGIT | 0.021 | 4.207 | 0.0051 | 14.36 | 326.3 | 0.144 | 42 | 0.053 | 0.406 | 0.381 | 0.031 |
| 7 | E36-PF15L001A | S_prop | F15 | LOGIT | 0.028 | 5.759 | 0.0048 | -2.90 | 116.5 | 0.136 | 34 | 0.043 | 0.649 | 0.529 | 0.028 |
| 8 | E36-PF15L100E | S_prop | F15 | LOGIT | 0.019 | 6.317 | 0.0029 | -5.34 | 138.8 | 0.083 | 48 | 0.060 | 0.307 | 0.521 | 0.036 |
| 9 | E36-BF15L010E | S_book | F15 | LOGIT | 0.006 | 3.952 | 0.0014 | 12.90 | 430.5 | 0.039 | 20 | 0.025 | 0.220 | 0.300 | 0.010 |
| 10 | E36-PF15G3200 | S_prop | F15 | LGBM | 0.005 | 3.796 | 0.0014 | 6.42 | 135.0 | 0.039 | 60 | 0.075 | 0.070 | 0.467 | 0.075 |

Source: derived/e36/search/<cid>/daily.parquet, derived/e36/search/<cid>/trades.parquet; equal to derived/e36/search/<cid>/stats.json.

#### DSR, G4 and G5

| id | DSR | se | SR_d - se | G1..G5 | G5 a..d | quarters > 0 | largest month share | largest month | min LOMO t | tercile means (low / mid / high sigma_ZL) |
|---|---|---|---|---|---|---|---|---|---|---|
| E36-CT15G2200 | 2.32e-05 | 0.0158 | 0.0358 | NYNNN | NNNN | 2 | 0.619 | 2021-07 | 1.001 | 0.000 / 0.000 / 0.397 |
| E36-PF15L010E | 0.0109 | 0.0301 | 0.0168 | NYNNN | NNNY | 5 | 0.378 | 2024-02 | 0.950 | 0.087 / 0.087 / 0.276 |
| E36-CT15G3200 | 3.01e-06 | 0.0178 | 0.0177 | NYNNN | NNNN | 1 | 1.000 | 2021-05 | 1.001 | 0.000 / 0.000 / 0.038 |
| E36-BT15G3050 | 3.01e-06 | 0.0178 | 0.0177 | NYNNN | NNNN | 1 | 1.000 | 2021-05 | 1.001 | 0.000 / 0.000 / 0.091 |
| E36-CT30L001E | 0.0038 | 0.0336 | -0.0072 | NYNNN | YNNN | 9 | 0.706 | 2023-12 | 0.237 | -0.008 / 0.145 / 0.486 |
| E36-BF15L100E | 5.99e-04 | 0.0342 | -0.0291 | NNNNN | NNNN | 3 | 5.465 | 2021-06 | -1.035 | -0.376 / -0.026 / 0.464 |
| E36-PF15L001A | 9.44e-04 | 0.0357 | -0.0309 | NYNNN | NNNN | 6 | 2.723 | 2023-04 | -0.252 | 0.207 / -0.043 / -0.080 |
| E36-PF15L100E | 7.95e-04 | 0.0357 | -0.0328 | NNNNN | NNNN | 5 | 4.352 | 2024-02 | -0.289 | 0.025 / 0.109 / -0.077 |
| E36-BF15L010E | 5.66e-04 | 0.0351 | -0.0338 | NNNNN | NNNN | 1 | 21.164 | 2021-06 | -1.448 | -0.215 / 0.000 / 0.231 |
| E36-PF15G3200 | 5.96e-04 | 0.0353 | -0.0339 | NNNNN | NNNN | 3 | 6.724 | 2022-09 | -0.261 | -0.056 / -0.225 / 0.295 |

Source: derived/e36/search/<cid>/daily.parquet, features/bf1ff5ecb006/_day (sigma_zl); equal to reports/stage_e36_briefs/work/select/P8_select36.json.

#### Reported only, never used by P8 (R5 E item 9, R1 7.1 A8), quoted from stats.json

| id | rho, all OOF rows | rho, trades | rows | mid-sign hit rate | trades used | top-decile mean net | top-decile rows |
|---|---|---|---|---|---|---|---|
| E36-CT15G2200 | -0.0115 | -0.1646 | 156458 | 0.7500 | 4 | -2.861 | 15646 |
| E36-PF15L010E | -0.0095 | -0.4807 | 156458 | 0.7000 | 20 | -3.304 | 15646 |
| E36-CT15G3200 | -0.0157 | - | 156458 | 1.0000 | 1 | -3.204 | 15646 |
| E36-BT15G3050 | -0.0175 | - | 156458 | 1.0000 | 1 | -2.917 | 15646 |
| E36-CT30L001E | -0.0079 | -0.0455 | 146566 | 0.5227 | 88 | -3.450 | 14657 |
| E36-BF15L100E | -0.0018 | 0.1884 | 156458 | 0.5882 | 34 | -2.661 | 15646 |
| E36-PF15L001A | -0.0089 | 0.0311 | 156458 | 0.6061 | 33 | -3.361 | 15646 |
| E36-PF15L100E | -0.0087 | -0.0313 | 156458 | 0.5833 | 48 | -3.380 | 15646 |
| E36-BF15L010E | -0.0038 | 0.4596 | 156458 | 0.5385 | 13 | -2.712 | 15646 |
| E36-PF15G3200 | -0.0077 | 0.0814 | 156458 | 0.5690 | 58 | -3.176 | 15646 |

Source: derived/e36/search/<cid>/stats.json reported_only.

Fold, quarter and month sums below: derived/e36/search/<cid>/daily.parquet; equal to derived/e36/search/<cid>/stats.json.

#### Per-fold sums (ticks)

| id | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| E36-CT15G2200 | 105.5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| E36-PF15L010E | 17.2 | 0.0 | 2.1 | 23.1 | 45.1 | 32.0 |
| E36-CT15G3200 | 10.1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| E36-BT15G3050 | 24.1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| E36-CT30L001E | -37.3 | 47.0 | 95.0 | 15.4 | 72.6 | -26.8 |
| E36-BF15L100E | 63.8 | -6.8 | 21.8 | 46.1 | -29.9 | -78.1 |
| E36-PF15L001A | 26.2 | 0.0 | -88.3 | -52.6 | 105.2 | 31.6 |
| E36-PF15L100E | 3.4 | 0.0 | -61.7 | -38.5 | 98.5 | 13.2 |
| E36-BF15L010E | 63.4 | 0.0 | -0.9 | 0.0 | 0.0 | -58.2 |
| E36-PF15G3200 | 0.0 | -111.3 | 0.0 | 115.5 | 0.0 | 0.0 |

#### Per-quarter sums (ticks; quarters named by first month)

| quarter | CT15G2200 | PF15L010E | CT15G3200 | BT15G3050 | CT30L001E | BF15L100E | PF15L001A | PF15L100E | BF15L010E | PF15G3200 |
|---|---|---|---|---|---|---|---|---|---|---|
| 2020-12 | 0.0 | -8.9 | 0.0 | 0.0 | 13.4 | -14.9 | 0.1 | -27.9 | 0.0 | 0.0 |
| 2021-03 | 40.2 | 0.0 | 10.1 | 24.1 | -67.2 | -14.4 | 0.0 | 0.0 | -29.7 | 0.0 |
| 2021-06 | 65.2 | 26.1 | 0.0 | 0.0 | -53.8 | 86.4 | 26.1 | 31.2 | 93.1 | 0.0 |
| 2021-09 | 0.0 | 0.0 | 0.0 | 0.0 | 22.5 | 0.0 | 0.0 | 0.0 | 0.0 | -63.9 |
| 2021-12 | 0.0 | 0.0 | 0.0 | 0.0 | 109.0 | 0.0 | 23.1 | 23.1 | 0.0 | -47.4 |
| 2022-03 | 0.0 | -0.0 | 0.0 | 0.0 | 80.8 | 21.8 | -81.7 | -55.1 | -0.9 | 0.0 |
| 2022-06 | 0.0 | 2.1 | 0.0 | 0.0 | 0.0 | 46.1 | -29.8 | -29.8 | 0.0 | 20.4 |
| 2022-09 | 0.0 | 23.1 | 0.0 | 0.0 | 21.2 | 0.0 | -52.6 | -38.5 | 0.0 | 57.0 |
| 2022-12 | 0.0 | 0.0 | 0.0 | 0.0 | 16.8 | 0.0 | 0.0 | -1.9 | 0.0 | 38.2 |
| 2023-03 | 0.0 | 0.0 | 0.0 | 0.0 | 15.5 | 0.0 | 60.1 | 55.2 | 0.0 | 0.0 |
| 2023-06 | 0.0 | 45.1 | 0.0 | 0.0 | 34.4 | -29.9 | 45.1 | 45.1 | 0.0 | 0.0 |
| 2023-09 | 0.0 | -13.2 | 0.0 | 0.0 | -42.8 | -44.0 | -2.8 | -26.4 | -52.4 | 0.0 |
| 2023-12 | 0.0 | 45.1 | 0.0 | 0.0 | 16.0 | -34.0 | 34.4 | 39.6 | -5.8 | 0.0 |

#### Per-month sums (ticks)

| month | CT15G2200 | PF15L010E | CT15G3200 | BT15G3050 | CT30L001E | BF15L100E | PF15L001A | PF15L100E | BF15L010E | PF15G3200 |
|---|---|---|---|---|---|---|---|---|---|---|
| 2020-12 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2021-01 | 0.0 | -8.9 | 0.0 | 0.0 | -3.8 | -14.9 | 0.1 | -27.9 | 0.0 | 0.0 |
| 2021-02 | 0.0 | 0.0 | 0.0 | 0.0 | 17.1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2021-03 | 0.0 | 0.0 | 0.0 | 0.0 | -33.4 | -6.7 | 0.0 | 0.0 | 1.1 | 0.0 |
| 2021-04 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2021-05 | 40.2 | 0.0 | 10.1 | 24.1 | -33.8 | -7.8 | 0.0 | 0.0 | -30.8 | 0.0 |
| 2021-06 | 0.0 | 26.1 | 0.0 | 0.0 | -8.6 | 93.1 | 26.1 | 31.2 | 93.1 | 0.0 |
| 2021-07 | 65.2 | 0.0 | 0.0 | 0.0 | 35.2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2021-08 | 0.0 | 0.0 | 0.0 | 0.0 | -80.4 | -6.8 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2021-09 | 0.0 | 0.0 | 0.0 | 0.0 | 22.5 | 0.0 | 0.0 | 0.0 | 0.0 | -6.7 |
| 2021-10 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | -45.3 |
| 2021-11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | -11.9 |
| 2021-12 | 0.0 | 0.0 | 0.0 | 0.0 | 85.5 | 0.0 | 0.0 | 0.0 | 0.0 | -47.4 |
| 2022-01 | 0.0 | 0.0 | 0.0 | 0.0 | 9.4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2022-02 | 0.0 | 0.0 | 0.0 | 0.0 | 14.1 | 0.0 | 23.1 | 23.1 | 0.0 | 0.0 |
| 2022-03 | 0.0 | 3.2 | 0.0 | 0.0 | 83.7 | 30.4 | 3.2 | 34.5 | 0.0 | 0.0 |
| 2022-04 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 1.1 | 1.1 | 0.0 | 0.0 |
| 2022-05 | 0.0 | -3.3 | 0.0 | 0.0 | -2.9 | -8.5 | -86.0 | -90.7 | -0.9 | 0.0 |
| 2022-06 | 0.0 | 2.1 | 0.0 | 0.0 | 0.0 | 0.0 | -29.8 | -29.8 | 0.0 | 0.0 |
| 2022-07 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2022-08 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 46.1 | 0.0 | 0.0 | 0.0 | 20.4 |
| 2022-09 | 0.0 | 0.0 | 0.0 | 0.0 | 21.2 | 0.0 | 0.0 | 14.1 | 0.0 | 28.2 |
| 2022-10 | 0.0 | 23.1 | 0.0 | 0.0 | 0.0 | 0.0 | -52.6 | -52.6 | 0.0 | 18.2 |
| 2022-11 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10.5 |
| 2022-12 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 23.8 |
| 2023-01 | 0.0 | 0.0 | 0.0 | 0.0 | -5.9 | 0.0 | 0.0 | 0.0 | 0.0 | 14.4 |
| 2023-02 | 0.0 | 0.0 | 0.0 | 0.0 | 22.7 | 0.0 | 0.0 | -1.9 | 0.0 | 0.0 |
| 2023-03 | 0.0 | 0.0 | 0.0 | 0.0 | -6.8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2023-04 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 60.1 | 55.2 | 0.0 | 0.0 |
| 2023-05 | 0.0 | 0.0 | 0.0 | 0.0 | 22.2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2023-06 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2023-07 | 0.0 | 0.0 | 0.0 | 0.0 | 34.4 | -29.9 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2023-08 | 0.0 | 45.1 | 0.0 | 0.0 | 0.0 | 0.0 | 45.1 | 45.1 | 0.0 | 0.0 |
| 2023-09 | 0.0 | 0.0 | 0.0 | 0.0 | 43.1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2023-10 | 0.0 | 0.0 | 0.0 | 0.0 | -3.8 | -16.9 | -30.9 | -30.9 | 0.0 | 0.0 |
| 2023-11 | 0.0 | -13.2 | 0.0 | 0.0 | -82.2 | -27.2 | 28.1 | 4.4 | -52.4 | 0.0 |
| 2023-12 | 0.0 | 0.0 | 0.0 | 0.0 | 117.1 | -18.5 | -8.9 | -22.8 | -5.9 | 0.0 |
| 2024-01 | 0.0 | 0.0 | 0.0 | 0.0 | 13.2 | 0.0 | -1.9 | -1.9 | 0.0 | 0.0 |
| 2024-02 | 0.0 | 45.1 | 0.0 | 0.0 | -114.3 | -15.5 | 45.1 | 64.2 | 0.1 | 0.0 |

## 4. (c) The 200 OOF daily Sharpes beside the synthetic null and SR0

Figure: W/d/stats/fig/D3_sharpe_hist.png. The per-seed maxima are maxima over 20 configurations, not the null of the maximum over 200. SD is the population SD; 'all' counts no-trade series at SR_d 0.

| series | n | mean | SD | q05 | median | q95 | max |
|---|---|---|---|---|---|---|---|
| real, all 200 | 200 | -0.0839 | 0.0583 | -0.1900 | -0.0877 | 0.0001 | 0.0516 |
| real, with trades | 185 | -0.0907 | 0.0553 | -0.1914 | -0.0914 | 0.0008 | 0.0516 |
| real, S_pool x {F15, T30} (the null's own grid), all | 20 | -0.0965 | 0.0601 | -0.1826 | -0.0755 | -0.0164 | 0.0000 |
| real, S_pool x {F15, T30}, with trades | 19 | -0.1016 | 0.0573 | -0.1828 | -0.0761 | -0.0241 | -0.0173 |
| null per-configuration, all (no-trade at 0) | 400 | -0.1077 | 0.0916 | -0.2501 | -0.0887 | 0.0001 | 0.0682 |
| null per-configuration, with trades | 360 | -0.1197 | 0.0888 | -0.2524 | -0.1128 | 0.0030 | 0.0682 |
| null F15, all | 200 | -0.0305 | 0.0433 | -0.1107 | -0.0203 | 0.0199 | 0.0682 |
| null F15, with trades | 160 | -0.0382 | 0.0453 | -0.1200 | -0.0329 | 0.0355 | 0.0682 |
| null T30, all | 200 | -0.1849 | 0.0547 | -0.2614 | -0.1916 | -0.0796 | -0.0474 |
| null T30, with trades | 200 | -0.1849 | 0.0547 | -0.2614 | -0.1916 | -0.0796 | -0.0474 |
| real F15, all | 40 | -0.0375 | 0.0429 | -0.1209 | -0.0211 | 0.0048 | 0.0469 |
| real F15, with trades | 36 | -0.0417 | 0.0432 | -0.1219 | -0.0324 | 0.0049 | 0.0469 |
| real F30, all | 40 | -0.0909 | 0.0381 | -0.1376 | -0.0969 | 0.0000 | 0.0000 |
| real F30, with trades | 36 | -0.1010 | 0.0244 | -0.1389 | -0.1002 | -0.0593 | -0.0404 |
| real F60, all | 40 | -0.0727 | 0.0325 | -0.1195 | -0.0786 | 0.0000 | 0.0000 |
| real F60, with trades | 36 | -0.0807 | 0.0228 | -0.1197 | -0.0811 | -0.0515 | -0.0347 |
| real T15, all | 40 | -0.1066 | 0.0806 | -0.2084 | -0.1100 | 0.0355 | 0.0516 |
| real T15, with trades | 37 | -0.1153 | 0.0777 | -0.2086 | -0.1149 | 0.0355 | 0.0516 |
| real T30, all | 40 | -0.1118 | 0.0501 | -0.1824 | -0.1157 | -0.0112 | 0.0263 |
| real T30, with trades | 40 | -0.1118 | 0.0501 | -0.1824 | -0.1157 | -0.0112 | 0.0263 |
| null per-seed maxima over 20 configurations, among those that traded | 20 | 0.0161 | 0.0282 | -0.0164 | 0.0085 | 0.0654 | 0.0682 |
| null per-seed maxima over 20 configurations, no-trade series at 0 | 20 | 0.0204 | 0.0240 | 0.0000 | 0.0085 | 0.0654 | 0.0682 |

Lines (source reports/stage_e36_briefs/work/c1/p7_2_at_N.json): SR0 0.1158, G3 0.1746, binding 0.2028. Real SR_d at or above: SR0 0, G3 0, binding 0. Real maximum 0.0516. Null per-seed maxima (among those that traded) at or above the real maximum: 4 of 20. Real SR_d above 0: 10; above the null's q95 0.0001 (all): 10; above the null's q95 0.0030 (with trades, real with trades): 7; above the largest of the 400 (0.0682): 0. Source: derived/e36/search/<cid>/daily.parquet, derived/e36/proofs/seed1..seed20/search/<cid>/daily.parquet.

### Grid point by grid point: the null's own 20 configurations

| id | real SR_d | real trades | real net a trade | null mean SR_d | null SD | null mean trades | null net a trade | seeds at or above real, of 20 |
|---|---|---|---|---|---|---|---|---|
| E36-LF15G2050 | -0.0396 | 203 | -0.993 | -0.0295 | 0.0574 | 168 | -2.306 | 14 |
| E36-LF15G2200 | -0.0633 | 82 | -3.282 | -0.0321 | 0.0564 | 182 | -2.313 | 15 |
| E36-LF15G3050 | -0.0911 | 79 | -5.627 | -0.0489 | 0.0507 | 153 | -3.013 | 16 |
| E36-LF15G3200 | -0.0173 | 86 | -1.020 | -0.0373 | 0.0560 | 168 | -2.623 | 8 |
| E36-LF15L001A | -0.0444 | 147 | -2.417 | -0.0298 | 0.0302 | 55 | -2.722 | 17 |
| E36-LF15L001E | 0.0000 | 0 | - | 0.0000 | 0.0000 | 0 | - | 20 |
| E36-LF15L010A | -0.0761 | 230 | -3.389 | -0.0345 | 0.0335 | 79 | -2.659 | 17 |
| E36-LF15L010E | -0.0248 | 103 | -1.288 | -0.0237 | 0.0290 | 32 | -3.366 | 11 |
| E36-LF15L100A | -0.0730 | 245 | -3.166 | -0.0377 | 0.0336 | 82 | -2.714 | 17 |
| E36-LF15L100E | -0.0685 | 221 | -3.079 | -0.0318 | 0.0339 | 76 | -2.491 | 16 |
| E36-LT30G2050 | -0.1334 | 1228 | -2.860 | -0.1746 | 0.0407 | 1966 | -2.926 | 4 |
| E36-LT30G2200 | -0.0891 | 980 | -2.022 | -0.1746 | 0.0396 | 2099 | -2.830 | 0 |
| E36-LT30G3050 | -0.0749 | 1126 | -1.668 | -0.1573 | 0.0525 | 1677 | -2.924 | 2 |
| E36-LT30G3200 | -0.0700 | 922 | -1.636 | -0.1643 | 0.0418 | 1795 | -2.921 | 0 |
| E36-LT30L001A | -0.1824 | 3388 | -2.270 | -0.2135 | 0.0346 | 3420 | -2.655 | 4 |
| E36-LT30L001E | -0.1523 | 659 | -3.850 | -0.0902 | 0.0226 | 576 | -2.813 | 20 |
| E36-LT30L010A | -0.1805 | 3590 | -2.173 | -0.2231 | 0.0339 | 3763 | -2.628 | 3 |
| E36-LT30L010E | -0.1861 | 3209 | -2.327 | -0.2043 | 0.0346 | 3132 | -2.650 | 8 |
| E36-LT30L100A | -0.1809 | 3602 | -2.155 | -0.2242 | 0.0318 | 3816 | -2.627 | 1 |
| E36-LT30L100E | -0.1824 | 3576 | -2.176 | -0.2228 | 0.0328 | 3737 | -2.637 | 3 |

Same statistic (moments() on X_D), same 796 dates, the 20 null seeds as run. Lead's check: W/e/null_like_for_like.py, W/e/null_like_for_like.json.

- **T30.** The real series lose less than their null at 9 of 10 grid points (mean SR_d -0.1432 against -0.1849), and real net per trade is higher at the same 9. All 10 stay negative. At E36-LT30G2200 and E36-LT30G3200 no null seed reaches the real SR_d, and those two trade about half as often as their null.
- **F15.** The real series lose more at 8 of 10, 1 ties at no trades, and 1 loses less (mean SR_d -0.0498 against -0.0305). Real net per trade is higher at 4 of the 9 that trade.
- **How to read the T30 gap.** Real net a trade is higher by 0.07 to 1.28 ticks at those 9 points. The null's mids, touch prices and labels are generated to match the data facts' rates, not the real market, so a difference in costs or fills could produce gaps of this size, and fewer trades also pull a cost-dominated SR_d toward 0. Direction information too small to cover costs could produce them too. The gap was not decomposed, so this report cannot say which. All 10 points stay negative, so it is no evidence of a net edge. Nothing here selects and no gate depends on it.

### The null, verified

| check | result |
|---|---|
| seeds, configurations, series | 20 x 20 = 400 |
| grid S_pool x {F15, T30} x 10 points | True |
| dates of every series equal the real 796 OOF dates (the loader refuses otherwise) | True |
| statistic | screening.stage_e_verdict.moments() sharpe on X_D of daily.parquet, 796 dates |
| no-trade series, series with trades | 40, 360 |
| never trades in any seed | E36-LF15L001E |
| best configuration and SR_d per seed against B5's null table | 20 of 20 agree |
| centred SD against B5 line 41 (printed values) | reproduced: True; [[0.0395, 0.0405, 400], [0.0408, 0.0419, 360]] |
| SR_d against each seed's stats.json, largest difference | 0.0e+00 |
| trades per series with trades: min, median, max | 1, 832, 4669 |

### Expected null maximum (a report, not a gate)

Method: sigma_c = P4.2's statistic: the population SD of the 400 null daily Sharpes, each centred on its configuration's mean over the 20 seeds, no-trade series at 0 (sigma_c,df = sigma_c x sqrt(20/19)). Zero-edge rows: every configuration's true daily Sharpe 0, independent errors of SD sigma_c: E[max over n] = funnel.multiple_comparisons.expected_max_sharpe(n, sigma_c^2). Costed rows: the null configurations' own means (the never-trading one left out) recycled to length n, errors N(0, sigma_c,df^2), Monte Carlo 20000 draws, seed 20261105.

| n | zero edge, sigma_c | zero edge, sigma_c,df | costed null, sigma_c,df |
|---|---|---|---|
| 20 | 0.0751 | 0.0770 | - |
| 200 | 0.1093 | 0.1121 | 0.0691 |
| 1038 | 0.1290 | 0.1324 | 0.0906 |

sigma_c 0.0395, sigma_c,df 0.0405; 1/sqrt(795) = 0.0355.

Check: At n = 20 the construction E[max_c (mu_c + error_c)] is compared with the mean of the 20 observed per-seed maxima (among configurations that traded). A: all 20 mu_c, common sigma_c,df. B: as A without the configuration that never traded in any seed. C: as B with each configuration's own SD over the seeds. Monte Carlo 100000 draws, seed 20261105.

| construction | E[max over 20] | minus observed, in observed SEs |
|---|---|---|
| observed mean of the 20 per-seed maxima (SE 0.0065) | 0.0161 | - |
| A: all 20 means, common sigma_c,df | 0.0353 | 2.97 |
| B: without the never-trading configuration, common sigma_c,df | 0.0272 | 1.71 |
| C: as B, each configuration's own SD | 0.0337 | 2.71 |

The construction overstates the observed maxima at n = 20 in all three forms, so the n = 200 and n = 1038 rows likely read high as well; correlated errors point the same way (mean pairwise correlation of the null's Sharpe errors 0.099, over 171 pairs, each from 20 seeds). Caveats: independent errors overstate the maximum of correlated configurations; the zero-edge rows ignore costs; the null's own means are at or below 0; the null covers S_pool x {F15, T30} only, not all 4 sets and 5 labels.

## 5. (d) The discovery PBO, with BH and Holm

| item | value |
|---|---|
| PBO | 0.5286 |
| null band the protocol quotes | about 0.13-0.83 for a null search on 39 months (E.32 P6.3 line 639: M5a e's null band) |
| strategies, dates | 200 (all 200 series, the no-trade series included at 0 (as select36)); 796 dates |
| blocks | 8 of 99 dates (n_days // 8); 4 tail dates unused: ['2024-02-26', '2024-02-27', '2024-02-28', '2024-02-29'] |
| splits, degenerate | 70, False |
| IS winner's mean OOS net | -1504.77 ticks over 396 dates, -3.800 ticks a date |
| share of splits with the IS winner's OOS net > 0 | 0.1571 |

Unit: the function's field name is inherited from MES; here the unit is ZL ticks per contract, the mean over the 70 splits of the IS winner's summed net over the 4 test blocks. Source: derived/e36/search/<cid>/daily.parquet; equal to reports/stage_e36_briefs/work/select/P8_select36.json reports.pbo.

m = 200 one-sided p-values of the OOF daily t (P6: one-sided p = 1 - Phi(daily t), H0 mean daily net <= 0; no t (constant series): p = 1, in m). Smallest p 0.0728 (E36-CT15G2200). p below 0.10: 2; below 0.05: 0.

| procedure | level | rejections | first step: line, p_(1) / line | smallest p_(k) / line over all ranks (rank k) |
|---|---|---|---|---|
| Benjamini-Hochberg (P6) | q = 0.10 | 0 | 0.000500, 145.5 | 10.0 (k = 200) |
| Benjamini-Hochberg (E.33's level, beside it) | q = 0.05 | 0 | 0.000250, 291.1 | 20.0 (k = 200) |
| Holm (reference) | alpha 0.05 | 0 | 0.000250, 291.1 | - |
| Holm (reference) | alpha 0.10 | 0 | 0.000500, 145.5 | - |

A ratio at or below 1 would reject at that rank. The largest ranks are the no-trade series at p = 1.

Source: derived/e36/search/<cid>/daily.parquet; reports/stage_e36_briefs/work/select/P8_select36.json reports.bh_q010 and reports.bh_holm.

## 6. (e) Minimum detectable net edge per trade at 80% power

The formula assumes independent trades with sigma_h and does not apply to TB labels (P7.2). Measured = SR80 x population SD of X_D / mean trades a date over the 796 dates (K2's form).

Formula (SR80_test 0.1957, SR80 discovery 0.2330; SR80 from reports/stage_e36_briefs/work/c1/p7_2_at_N.json; sigma_h and caps from protocol 0.5). The first three rows are P7.2's grid-cap figures and the last three its h 30 rows; W/d/stats/test_dstats_lib.py reproduces the test column to the printed digits.

| h | sigma_h | trades a date | e80, test SR80 (ticks) | e80, discovery SR80 (ticks) |
|---|---|---|---|---|
| 15 | 20.37 | 17 | 0.97 | 1.15 |
| 30 | 28.10 | 8 | 1.94 | 2.31 |
| 60 | 38.21 | 4 | 3.74 | 4.45 |
| 30 | 28.10 | 1 | 5.50 | 6.55 |
| 30 | 28.10 | 2 | 3.89 | 4.63 |
| 30 | 28.10 | 4 | 2.75 | 3.27 |

Measured per configuration, by label:

| label | SR80 | with trades | min | q25 | median | G1 passers | G1 min | G1 median | configurations with mean net >= own e80 |
|---|---|---|---|---|---|---|---|---|---|
| F15 | test | 36 | 3.75 | 8.83 | 11.81 | 0 | - | - | 0 |
| F15 | discovery | 36 | 4.46 | 10.51 | 14.06 | 0 | - | - | 0 |
| F30 | test | 36 | 3.76 | 4.17 | 5.33 | 11 | 3.83 | 5.30 | 0 |
| F30 | discovery | 36 | 4.47 | 4.97 | 6.35 | 11 | 4.56 | 6.31 | 0 |
| F60 | test | 36 | 4.77 | 5.39 | 5.63 | 36 | 4.77 | 5.63 | 0 |
| F60 | discovery | 36 | 5.68 | 6.42 | 6.70 | 36 | 5.68 | 6.70 | 0 |
| T15 | test | 37 | 2.53 | 2.95 | 6.06 | 10 | 2.53 | 2.65 | 0 |
| T15 | discovery | 37 | 3.01 | 3.51 | 7.22 | 10 | 3.01 | 3.15 | 0 |
| T30 | test | 40 | 2.33 | 2.86 | 3.55 | 21 | 2.33 | 2.95 | 0 |
| T30 | discovery | 40 | 2.77 | 3.40 | 4.23 | 21 | 2.77 | 3.51 | 0 |

Source: reports/stage_e36_briefs/work/c1/p7_2_at_N.json; derived/e36/search/<cid>/daily.parquet. Ticks a trade net. K2 is not run: it applies to Tier A, which is empty.

**Reading.** Among the 78 configurations active enough to pass G1, the smallest measured e80 is 2.77 ticks a trade at discovery's SR80 and 2.33 at the test's (both T30). On a read of about this length, a true edge smaller than that would not reliably reach the threshold. The G1 passers' best mean net is -1.015 ticks, well short of it, but the search does not exclude an edge smaller than its e80.

## 7. (f) F09 flags invalid by construction (LT11)

Both files on 796 OOF dates and 209348 rows; violations A 0, B 0. A and B agree on every field compared (True: {'flag0_dates': True, 'flag0_rows': True, 'oof_dates': True, 'rows': True, 'shares': True, 'violations': True}). Sources: reports/stage_e36_briefs/work/b4_runs/LT11_A_r5.json, reports/stage_e36_briefs/work/b4_runs/LT11_B_r5.json.

| family | dates share A | dates share B | dates | rows share A | rows share B | rows by first cause: l13_null / multi_id / stale / other | rows share, named causes | rows share, other |
|---|---|---|---|---|---|---|---|---|
| F09c | 0.1508 | 0.1508 | 120 | 0.2479 | 0.2479 | 31560 / 0 / 119 / 20228 | 0.1513 | 0.0966 |
| F09p | 0.1508 | 0.1508 | 120 | 0.1518 | 0.1518 | 31560 / 0 / 119 / 96 | 0.1513 | 0.0005 |

First cause per lt11_fronts36.py: l13_null (segment start or too few fit dates), multi_id_window, stale (ZS or ZM last usable bar stamped earlier than t - 2 min), other. Protocol P4 G3: a family flag is 0 for a row if any feature of the family is invalid.

Dates share = dates on which the flag is 0 on every row. 'other' is not one of the two causes the protocol names (segment starts, stale roots); LT11 does not split it further.

| family | set | configs | with trades | G1 | SR_d > 0 | best with trades | SR_d | t | trades | mean net |
|---|---|---|---|---|---|---|---|---|---|---|
| F09c | S_crush | 50 | 46 | 17 | 3 | E36-CT15G2200 | 0.0516 | 1.455 | 4 | 26.370 |
| F09c | S_pool | 50 | 46 | 25 | 0 | E36-LF15G3200 | -0.0173 | -0.488 | 86 | -1.020 |
| F09p | S_prop | 50 | 47 | 17 | 4 | E36-PF15L010E | 0.0469 | 1.323 | 21 | 5.691 |
| F09p | S_pool | 50 | 46 | 25 | 0 | E36-LF15G3200 | -0.0173 | -0.488 | 86 | -1.020 |

Source of the set columns: derived/e36/search/<cid>/daily.parquet, derived/e36/search/<cid>/trades.parquet.

## 8. (g) Per family: results and the null statement

| set | P2 idea family | configs | with trades | G1 | SR_d > 0 | best with trades | SR_d | null statement |
|---|---|---|---|---|---|---|---|---|
| S_crush | F09c Crush residual with ZL as the adjusting leg (the E.32 F1 mirror) (+ C) | 50 | 46 | 17 | 3 | E36-CT15G2200 | 0.0516 | no statement |
| S_prop | F09p Propagation: ZS and ZM lead ZL at minutes (the E.32 F2 mirror) (+ C) | 50 | 47 | 17 | 4 | E36-PF15L010E | 0.0469 | no statement |
| S_book | F10 ZL order flow and book state on MBP-1 (the E.32 F3 mirror) (+ C) | 50 | 46 | 19 | 3 | E36-BT15G3050 | 0.0355 | no statement |
| S_pool | pooled F09c, F09p, F10 (+ C) | 50 | 46 | 25 | 0 | E36-LF15G3200 | -0.0173 | no statement |

Source of the set columns: derived/e36/search/<cid>/daily.parquet, derived/e36/search/<cid>/trades.parquet; idea families: protocol v1.1 P2 headings.

A null statement is not supportable for any family: no statement, per family. ZL in the K6 list (reports/stage_e22_k6_confirmation_list.json, sha256 ebb3d034ed001498b3c87e8f1e47616e839dddde04868c11e95aa4153aa39e39): window 2019-05-06..2024-02-29; eps 11 ZL ticks per contract per day; members ['K6-cp1-01 ZL', 'K6-cp2-01 ZL', 'K6-cp3-01 ZL']. Any E.36 configuration a member: False.

Each criterion, quoted from docs/NULL_CRITERIA_E.md (sha256 b27ca69cf8f3ec411c0bc174b50c277e8b769e38f38581af171022ea3bef0cdd) and found verbatim by script, with the script's check:

- Section 1: "The statement is made per cluster, never for" Found verbatim: True. Check: not met. E.36's sets ['S_crush', 'S_prop', 'S_book', 'S_pool'] are not clusters; ZL sits in cluster K6 with 27 members, of which 3 are on ZL
- Section 1: "tested on the pre-registered confirmation windows (trade dates S_X to 2024-02-29 for each exposure X" Found verbatim: True. Check: not met. K6 ZL window 2019-05-06..2024-02-29; the E.36 OOF series runs 2020-12-30..2024-02-29 and is a discovery search, not a confirmation read
- Section 1: "Members and their definitions: {reports/stage_e1_confirmation_list_K#.md, sha256}" Found verbatim: True. Check: not met. 0 of the 200 E.36 ids are K6 members; ZL members are ['K6-cp1-01 ZL', 'K6-cp2-01 ZL', 'K6-cp3-01 ZL']
- Section 1: "the members executed through the engine with market orders at the per-product modelled retail cost" Found verbatim: True. Check: not met. 13 modules of W/pipeline scanned for ['sim.engine', 'from sim ', 'import sim', 'screening.runner', 'sim.fill_model']: 0 with a hit; the series come from the label store's book-touch fills (INTERFACE36 3.2)
- Section 1: "A cluster with any inconclusive member gets no statement" Found verbatim: True. Check: not met. S_crush: 4 configurations with zero trades; S_prop: 3 configurations with zero trades; S_book: 4 configurations with zero trades; S_pool: 4 configurations with zero trades
- Section 2: "Operative eps_X = min(eps_X^tr, eps_X^funnel), fixed in the hashed confirmation list" Found verbatim: True. Check: reference. K6 list: eps 11 ZL ticks per contract per day, USD [66.0] a day at the list's size
- Section 3: "[quote removed: 27 words]" Found verbatim: True. Check: not applicable (no member). reference numbers per family below; they cannot support a statement because no configuration is a member
- Section 3: "Rules found by the Stage E ML route are pre-registered and tested as ordinary members" Found verbatim: True. Check: not met. Tier A is []: nothing is pre-registered as a member or tested on a sealed window
- Section 6: "[quote removed: 17 words]" Found verbatim: True. Check: reference. S_crush: 4 zero-trade configurations would be inconclusive; S_prop: 3 zero-trade configurations would be inconclusive; S_book: 4 zero-trade configurations would be inconclusive; S_pool: 4 zero-trade configurations would be inconclusive
- Section 6: "[quote removed: 19 words]"null by inactivity"" Found verbatim: True. Check: reference. S_crush: 7; S_prop: 2; S_book: 5; S_pool: 3
- Section 6: "signals needing order-book data; constructions not on the frozen lists" Found verbatim: True. Check: not met. protocol text found {'C.3': True, 'C.4': True, 'F10': True}: every set holds C.3 and C.4 from the ZL book; S_book and S_pool hold F10 on MBP-1

Reference for section 3's numeric conditions. These numbers cannot support a statement, because no configuration is a member; they show only that the numeric conditions are not what blocks it:

| set | traded configurations | UCB95 < eps | power >= 0.80 | largest UCB95 (ticks a day) | smallest power |
|---|---|---|---|---|---|
| S_crush | 46 | 46 | 46 | 1.323 | 0.9996 |
| S_prop | 47 | 47 | 47 | 0.477 | 0.9999 |
| S_book | 46 | 46 | 46 | 1.116 | 0.9998 |
| S_pool | 46 | 46 | 46 | 0.509 | 0.9994 |

Method: screening.stage_e_verdict resampled_means, summarize_means and null_power on X_D, B 10000, seed 20260923 + the configuration's 1-based P7.1 run-order position (no hashed list gives an ordinal), eps of the K6 ZL list. Reference only.

## 9. The VECM report (P6.5): the plain result

Protocol P6.5 runs this report "whether or not anything passes"; the prompt's D2 places it after the test list is hashed; prompt line 41 says the protocol wins. So it ran under K1, after P8's result was written and hashed. It selects nothing. P6.4's execution variants, the Topstep 50K simulation and P6.5's other diagnostics need a test list and did not run. Full report: W/d/VECM_report.md.

**In short.** The fits find a crush-shaped relation and no fast closure of it. They do not show which leg closes it. Read alone, the required numbers would suggest ZL adjusts: alpha_L has the closing sign on 73% of dates, LR rejects on 32% of dates and 15 of 40 windows, and the 40-window mean share is 0.32 (CI 0.12 to 0.53). But when ZL is replaced by another window's ZL, which has no link to the other two legs, the rejection shares come out the same (LR 32.0%, t 39.3%), the closing sign holds more often (82.8%) and the mean share is 0.30, inside that CI. So the required numbers do not separate ZL's share from the estimator's own bias. That comparison rests on the placebo and calibration runs, which go beyond the brief and have no tests of their own. This report selects and gates nothing.

**The relation.** Median beta_S is -8.29 and beta_M 1.50, against physical -9.09 and 2, with physical signs on 572 of 796 dates. Date by date it is noisy: q05 to q95 is -27.9 to 25.5 and -7.8 to 6.0, and both lie within 10% of physical on 34 dates. In the placebo the medians are -0.82 and 0.11, physical signs 41.5%, and none lie within 10%.

**Speed.** Median hl is 248 min (q05 78, q95 768), 328 after the Kendall correction and 652 at physical beta. It is below 30 on no date and below 60 on 15 of 796. The fit can see fast closure at the real noise: at M2's hl of 17.56 (R9) it returns 16.7 (q05 13.9, q95 20.2), with median lambda_1 0.018 against the real 0.0023. Read this as "no fast closure", not as a measured 248 minutes; the placebo gives 259.

**Which leg.**
- **Real numbers:** median s~_L is 0.31, s~_S 0.15, s~_M 0.25. The 40-window mean of s~_L is 0.32 (CI 0.12 to 0.53). alpha_L < 0 holds on 580 of 796 dates and 29 of 40 windows. LR rejects on 257 dates (208 with alpha_L < 0, 49 with alpha_L > 0) and 15 of 40 windows; the CR1 t rejects on 326 dates and 16 of 40.
- **Placebo:** the rejection shares do not separate from it, and the closing sign holds more often there. LR rejects 32.0%, the t 39.3%, alpha_L < 0 holds on 82.8%, and s~_L has mean 0.30 and median 0.20. The real median of 0.31 is higher, but the real 40-window CI holds the placebo's mean.
- **Test quality:** on synthetic windows with hl near 189, LR rejects 9.8% when ZL does not adjust (24.6% with measured tails) and only 24.6% when true s~_L is 0.69.
- **Single windows:** s~_L runs -0.57 to 1.38 (q05 to q95) and lies outside [0, 1] on 336 dates.
- **Physical beta:** LR rejects 7.8% against the placebo's 17%, with median s~_L 0.47 in both.

**Kill lines (never a gate).** s~_L is at or above 0.26 on 53.0% of dates and at or above 0.40 on 44.0% (placebo 45.3% and 35.0%). Dates with the closing sign, LR rejecting, hl < h and s~_L above break-even number 0, 0 and 3 at h = 15, 30, 60.

**Sensitivities.** Lag 4 and the last-segment fit stay close to the primary. One constant per session gives hl 30 and LR 65.8%, but it returns about 38 at true hl 189, 41 under no cointegration and 33 on the placebo, so it says nothing about speed.

**Limits.**
- Overlapping windows are heavily dependent, and rank 1 is imposed, not tested.
- hl ignores Gamma, as M2 writes it.
- The CR1 t also over-rejects (16.0% under H0, 35.4% with measured tails).
- Bootstrap coverage of the 95% CI is 88 of 100 at real scale and 376 of 400 at M2's loadings.
- The kill lines assume z is the physical crush, which only sensitivity (a) satisfies.
- The placebo's 400 fits are dependent, and it removes ZL's contemporaneous correlation with the other two legs while ZS and ZM keep whatever they share, so it is a diagnostic rather than a test with known properties.
- M2's Kendall correction uses the window's total T while the constants are per segment, so hl_c understates the correction when a window has more than one segment (median 2).
- R5 to R8 hold no within-session volatility clustering, and their night scale is assumed.

## 10. Rows and minutes each rule removes, and the dates the search never traded

P3.6's last line asks how many rows and minutes each rule removes. Each removed minute counts under its first failing rule, in the code's order. The other rules (r1_open, r2_close, r5_book_at_t, p37_mid_t, tb_m0, r5_locked_span) removed nothing. Source: derived/e36/labels/04a866e75225/<label>/_excl/<date>.json.

| label | grid minutes | rows kept | share kept | P1.4 rolls and calendar | r3 release | r5 limit | r5 limit share of grid | dates touched by r5 limit, of 746 | non-excluded dates with no row |
|---|---|---|---|---|---|---|---|---|---|
| F15 | 209,348 | 156,458 | 0.747 | 13,150 | 3,840 | 35,900 | 0.171 | 221 | 81 |
| F30 | 197,408 | 146,566 | 0.742 | 12,400 | 5,040 | 33,402 | 0.169 | 219 | 81 |
| F60 | 173,528 | 126,687 | 0.730 | 10,900 | 7,440 | 28,501 | 0.164 | 216 | 82 |
| T15 | 209,348 | 156,458 | 0.747 | 13,150 | 3,840 | 35,900 | 0.171 | 221 | 81 |
| T30 | 197,408 | 146,566 | 0.742 | 12,400 | 5,040 | 33,402 | 0.169 | 219 | 81 |

P1.4 excludes 50 of the 796 OOF dates, counted by reason (after_roll_day 24, cme_holiday_or_early_close 3, roll_day 24, scheduled_late_open 5; a date counts under each of its reasons). That leaves 746 dates that can trade.

**Rule 5 removes a large share of the search.** It removes 35,900 of 209,348 F15 minutes (17.1%), and every minute of 81 whole dates (82 at F60). By year: 2021 40, 2022 32, 2023 9. With the 50 P1.4 dates, this is why every configuration's trades lie inside the same 665 dates, and why 131 of the 796 daily values are 0 in all 200.

- **The cause is the input, not the code.** Rule 5 reads HL and LL from the front's last definition record at or before 08:30 CT. Those fields do not move daily: they changed 155 times without a front change, 133 on a Monday and 22 on a Tuesday. None of the 81 is a Monday (Tue 5, Wed 18, Thu 24, Fri 34), so whole dates are lost more often as the week goes on. A 1-minute ZL close lies beyond a stored limit on 92 dates, 74 of them among the 81. A live limit would not allow that, so on those dates the stored band is stale: the rule measures distance to an old limit, not the day's. On the other 7 whole dates no close lies beyond a stored limit, and this report does not say whether those bands are stale.
- **This is the rule as written, and it was decided.** The same finding on ZM is reading E33:L21, and the user's decision V52 item 2 (docs/DECISIONS.md) reads: "price-limit rule 5 is kept for discovery as written." The protocol carries the rule to ZL at P3.6 rule 5. Coder-A and Coder-B both implement it literally, and their labels and _excl counts agree on all 796 dates (r5labfull, R-S11-6: 0 of 3,980 tables disagree). So this is no pipeline defect and no amendment was made. D5 reached the same ruling independently from the label store and the definitions (W/d/review_vecm/scan_dates.json).
- **What the protocol did not foresee.** Neither protocol v1.1 nor reports/stage_e34_data_facts.md records the stale limit fields for ZL. LabelCoder saw one such whole date among the 20 B3 dates (2022-10-21; STATE line 108), but the count over the 796 dates was first computed after the search, so the size of the effect played no part in any declared choice.
- **What it means for the result.** The search says nothing about those 81 dates: they are not traded, not trained on and enter the series as 0. Median absolute move within the session is 61 ticks on them against 57 on the other 665, so they are not unusually large days within the session; they are days when price sat near or beyond a stored band. What they would have given was not measured.
- **Why the V52 question does not arise now.** V52 left open whether the test stage would use daily limits from another source. With Tier A empty there is no test stage.

Script and counts: W/e/rule_counts.py, W/e/rule_counts.json. Reports only; nothing here selects.

## 11. What follows

**K1.** Tier A is empty. There is no test list, no finalists file and no purchase request. K2 applies to Tier A and was not run. Tier B (E36-CT15G2200, E36-PF15L010E) exists to supply the program verdict's variance and PBO on the test window, so it is moot.

**The directional program stops.** E.32b section 6 (reports/stage_e32b_recommendations.md:1014-1022) makes this the last registered build: "If it fails its discovery gate or its sealed test, the directional program stops." and "[quote removed: 39 words]" Protocol P10.2 repeats this. The ZL program failed its discovery gate.

**N.** N rises by 200 whatever the outcome: 838 -> 1038 (r010-E36). Every configuration stays in N.

## 12. Sources and limits

| file | sha256 |
|---|---|
| reports/stage_e36_briefs/work/d/D_stats.md | b631795450c71b6d5a8d064c7d6b5cb33b36057988bb84316f126be80bce3022 |
| reports/stage_e36_briefs/work/d/D_stats.json | e144ee4400c8affd574a546e8d128c383323bb2da7e9550ee33ecc885166c037 |
| reports/stage_e36_briefs/work/d/selection_table_200.md | 2313fcb87e810f29036b97bf5d265e58dab89037c60db36f20d28a0ce946430a |
| reports/stage_e36_briefs/work/d/VECM_report.md | ba8006519f071a85b0e6a919b205ced489c74e3ce71b438a39f67de765b4590e |
| reports/stage_e36_briefs/work/select/P8_select36.json | 15686ec1258c8e9e12245bc10a0e5e6232300e7c09b54ae3d678a342ec98c611 |
| reports/stage_e36_briefs/work/c1/p7_2_at_N.json | a19367ec571ec2d424133da6fd84b26243be6fa896802ab517085ebc285e2aae |
| reports/stage_e36_briefs/work/e/rule_counts.json | 6d3e4043d9e5f109b7a523ce34800d7a4bdab5ae6ed8c5be7fa46afa9c6df84b |
| reports/stage_e36_briefs/work/d/D4_verify.md | a4321fdd2fd241f38c704cd1c21e57b0b22a57cca0a45efda51c453bb1d0fd93 |

D5's adversarial review, by StatsReviewer on Fable: reports/stage_e36_briefs/review/StatsReview_d.md, 0 BLOCKING, 4 SHOULD FIX, 17 NOTE. D4 compared an earlier D_stats.json (8e617016); its own script, re-run on the final file (W/e/d4_recompare/), checks 12,990 items and finds the same two kinds of difference (g5.max_month tie labels, per-label trade stats population).

**The lead's disclosure (prompt scope line 301).** While looking for a report format at 05:08 MST, after the freeze, registration, C3 and P8, the lead opened E.33 result tables on ZM (reports/stage_e33c_briefs/work/D_stats.md lines 225-333 and reports/stage_e33_STATE.md lines 366-393). No pipeline, trial or selection choice could depend on them, and no number from them enters an E.36 figure.

**The StatsCoder's list of what was not done, and limits** (W/d/D_stats.md section 5):

- D2 (robustness), P6.4's execution variants, the Topstep 50K simulation and P6.5's diagnostics are not run: they apply to Tier A or follow a hashed test list, and Tier A is empty. Stability by session segment (E.33 D1's wording) is therefore not computed; months, quarters and sigma_ZL terciles are.
- The VECM report and the null report's prose belong to other workers or the lead. P10.5's closing sentence is the lead's and is not written here.
- Selection is reported, not repeated: no Tier A or Tier B walk was re-run here. The verification of the walk belongs to the VerifyWorker. Nothing in W/d/verify/ was read.
- The gates, order and BH and Holm counts are recomputed by this worker's code; moments(), t_stat(), deflated_sharpe_ratio(), pbo() and the bootstrap functions are the program's own, shared with select36. The p7_2_at_N.json thresholds are read, and a test recomputes them with p7_final's functions.
- P6.2's reported-only statistics are quoted from stats.json, as the brief says, and not recomputed: they need the OOF rows and fold predictions.
- The null covers S_pool x {F15, T30} only, so it says nothing direct about F30, F60, T15 or the three single-family sets. Its 20 per-seed maxima are over 20 configurations, not 200.
- The expected-maximum rows rest on independent normal errors and overstate the observed maxima at n = 20 (section 2.2). They are a report.
- e80 by the formula assumes independent trades with sigma_h: floors, by P7.2's own note. sigma_h values are the protocol's standard numbers, not measured here.
- The one-sided p uses the normal approximation P6 specifies (1 - Phi(t)) on daily series with heavy tails; no bootstrap p is computed for the FDR report.
- The bootstrap in (g) is a reference run with run-order ordinals, since no hashed list exists for these configurations; no criterion depends on it.
- LT11's 'other' cause (F09c rows above all) is reported as LT11 counted it; its split is not in the LT11 files and was not chased.
- A first look at the K6 list's structure printed q_c and tier for the three ZL members, beyond the brief's 'window, eps and member names'. Neither enters any output, and the code reads only window, eps and names.
- The E.33c stats code was read as code (dstats_lib, dstats_io, run_dstats, plot_dstats, test_dstats_lib); make_md.py was not opened. Source hashes: W/d/stats/SOURCES.sha256. No E.33 result file was opened. A test scans the adapted code and the outputs for E.33 constants.
- The brief's grep of the readings file for BH reached R-FW-1 (lines 66-72), and this worker read those lines. They quote E.33's summary figures for ZM, which the readings file discloses. No such figure enters any output or choice here; a one-off scan of the outputs for them found none.

## 13. Closing

No candidate; the test window stays sealed; no test data purchase.
