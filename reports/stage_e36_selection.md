# Stage E.36 selection report (protocol v1.1 P8, P6.3; prompt Part D)

Lead's report, composed by W/e/make_reports.py from the files listed in section 6. W = reports/stage_e36_briefs/work. Paths starting derived/e36 are under /mnt/large-storage/market_data/PropExperiment/. A date is a trade date; net is in ZL ticks per contract at Topstep (market order, L = 1 s, fee 0.880 ticks); one tick is USD 6.00.

**Result.** No configuration of the 200 passes the gates. Tier A is empty, so K1 applies: no test list, no finalists file, no purchase request. K2 applies to Tier A and was not run. Details and the stop: reports/stage_e36_null_report.md.

N 838 -> 1038 (r010-E36). 200 of 200 ran, none cut and none failed, on the 796 OOF dates 2020-12-30..2024-02-29. Selection ran once, by the frozen select36.py at N 1038. D4's independent re-simulation of all 200 agrees on every gate, rank, tier and the decision (W/d/D4_verify.md).

## 1. The gates and the funnel

G1 at least 1.0 trade per OOF date on average and a trade on at least 50% of dates. G2 mean net per trade >= 0.50 tick. G3 DSR at N 1038. G4 SR_d - se >= b_test. G5 stability (quarters, months, leave-one-month-out t >= 2.5, sigma_ZL terciles). Thresholds: SR0 0.1158, G3 0.1746, b_test 0.166967, G4 = binding 0.2028.

| gate | alone (select36) | alone (recomputed) | in order (select36) | in order (recomputed) |
|---|---|---|---|---|
| G1 | 78 | 78 | 78 | 78 |
| G2 | 6 | 6 | 0 | 0 |
| G3 | 0 | 0 | 0 | 0 |
| G4 | 0 | 0 | 0 | 0 |
| G5 | 0 | 0 | 0 | 0 |

Failed configurations: 0 of 200. Source: reports/stage_e36_briefs/work/select/P8_select36.json and derived/e36/search/<cid>/daily.parquet.

| check | result |
|---|---|
| G1..G5 flags, 200 configurations | 0 with a mismatch |
| G5 parts a..d | 0 with a mismatch |
| order of all 200 (P8's total order) | equal: True; first difference None |
| funnel alone and in order | equal: True |
| largest absolute difference, any select36 field (SR_d, t, DSR, se, SR_d - se, counts, mean net, G5 values) | 0.0e+00 |
| largest absolute difference against stats.json (moments, t, counts, mean net, hit rate, fold, quarter and month sums, terciles) | 3.6e-15 |
| one-sided p, largest difference | 0.0e+00 |
| BH q 0.10, BH q 0.05, Holm counts | equal: True, True, True |
| PBO fields | equal: True |
| trades.parquet against daily.parquet, 190658 trades pooled over the 200 | largest daily sum difference 0.0e+00; largest daily count difference 0; trade dates outside the series 0 |
| net + 0.880 on a whole number of ZL ticks (fee check) | 0 trades off |

No disagreement with select36. The gate code is this worker's (W/d/stats/dstats_lib.py, from the protocol text); moments(), t_stat(), deflated_sharpe_ratio() and pbo() are the program's functions in both, so an error inside those functions would not show here.

## 2. Trades, net and DSR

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

## 3. Reports that are never gates

### BH and Holm

m = 200 one-sided p-values of the OOF daily t (P6: one-sided p = 1 - Phi(daily t), H0 mean daily net <= 0; no t (constant series): p = 1, in m). Smallest p 0.0728 (E36-CT15G2200). p below 0.10: 2; below 0.05: 0.

| procedure | level | rejections | first step: line, p_(1) / line | smallest p_(k) / line over all ranks (rank k) |
|---|---|---|---|---|
| Benjamini-Hochberg (P6) | q = 0.10 | 0 | 0.000500, 145.5 | 10.0 (k = 200) |
| Benjamini-Hochberg (E.33's level, beside it) | q = 0.05 | 0 | 0.000250, 291.1 | 20.0 (k = 200) |
| Holm (reference) | alpha 0.05 | 0 | 0.000250, 291.1 | - |
| Holm (reference) | alpha 0.10 | 0 | 0.000500, 145.5 | - |

A ratio at or below 1 would reject at that rank. The largest ranks are the no-trade series at p = 1.

Source: derived/e36/search/<cid>/daily.parquet; reports/stage_e36_briefs/work/select/P8_select36.json reports.bh_q010 and reports.bh_holm.

### Discovery PBO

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

### G5's parts

| part | rule | passing alone |
|---|---|---|
| a | mean daily net > 0 in at least 9 of 13 quarters | 1 |
| b | total net > 0 and no month above 25% of the total | 0 |
| c | leave-one-month-out t >= 2.5 for each of 39 months | 0 |
| d | mean daily net > 0 in each sigma_ZL tercile | 1 |

Total net above 0 in 10 of 200. A tie for the largest month goes to the last tied month. Largest month's share of total net where the total is positive: min 0.378, median 1.861, max 21.164. Most quarters positive 9. Largest minimum leave-one-month-out t 1.001. Per configuration: W/d/D_stats.json configs.<id>.g5. Source: derived/e36/search/<cid>/daily.parquet, features/bf1ff5ecb006/_day (sigma_zl).

### Tier A and Tier B

Tier A: [] (empty; K1). Tier B, reading 'continue': ['E36-CT15G2200', 'E36-PF15L010E']; correlation of the second with the first -0.0024. Tier B is moot: it exists to supply the program verdict's variance and PBO on the test window, and with Tier A empty there is no test read. Passing all gates: 0. Best by SR_d, gates ignored: E36-CT15G2200 at 0.0516. Source: reports/stage_e36_briefs/work/select/P8_select36.json.

### Other counts

Configurations that never trade: 15 (E36-BF15L001E, E36-BF30L001E, E36-BF60L001E, E36-BT15G3200, E36-CF15L001E, E36-CF30L001E, E36-CF60L001E, E36-CT15G3050, E36-LF15L001E, E36-LF30L001E, E36-LF60L001E, E36-LT15G3050, E36-PF15L001E, E36-PF30L001E, E36-PF60L001E). SR_d > 0: 10.

Mean pairwise correlation of the 185 non-constant daily series: 0.1435 over 17020 pairs; share of pairs above 0.70: 0.0232 (395 pairs); largest 1.0000 (E36-CT15G3200, E36-BT15G3050). Source: derived/e36/search/<cid>/daily.parquet.

Best per set (P8's total order among configurations with trades):

| set | configs | never trade | SR_d > 0 | G1 | G2 | best | SR_d | t | trades | mean net | median SR_d, with trades |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S_crush | 50 | 4 | 3 | 17 | 3 | E36-CT15G2200 | 0.0516 | 1.455 | 4 | 26.370 | -0.0887 |
| S_prop | 50 | 3 | 4 | 17 | 2 | E36-PF15L010E | 0.0469 | 1.323 | 21 | 5.691 | -0.0914 |
| S_book | 50 | 4 | 3 | 19 | 1 | E36-BT15G3050 | 0.0355 | 1.001 | 1 | 24.120 | -0.1013 |
| S_pool | 50 | 4 | 0 | 25 | 0 | E36-LF15G3200 | -0.0173 | -0.488 | 86 | -1.020 | -0.0893 |

Source: derived/e36/search/<cid>/daily.parquet, derived/e36/search/<cid>/trades.parquet.

Per-label trade counts: section 1.3.

## 4. The distribution of the 200 daily Sharpes (D3)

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

## 5. The selection table: all 200 in P8's total order

Order: SR_d rounded to 4 decimals (Python round) descending; fewer trades; LOGIT before LGBM; set S_crush, S_prop, S_book, S_pool; shorter h, FH before TB at equal h; earlier grid point (E.32 P8, protocol P8). SR_d = mean / population SD on 796 OOF dates, Topstep, market, L = 1 s, f 0.880 ticks. DSR at N 1038, V = 1/795. Mean net in ZL ticks per trade. '-' marks a value undefined for a series with no trade.

| rank | id | set | label | model | SR_d | se | SR_d - se | t | DSR | trades | trades/date | dates share | mean net | G1 | G2 | G3 | G4 | G5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | E36-CT15G2200 | S_crush | T15 | LGBM | 0.0516 | 0.0158 | 0.0358 | 1.455 | 2.32e-05 | 4 | 0.005 | 0.004 | 26.370 | N | Y | N | N | N |
| 2 | E36-PF15L010E | S_prop | F15 | LOGIT | 0.0469 | 0.0301 | 0.0168 | 1.323 | 0.0109 | 21 | 0.026 | 0.016 | 5.691 | N | Y | N | N | N |
| 3 | E36-CT15G3200 | S_crush | T15 | LGBM | 0.0355 | 0.0178 | 0.0177 | 1.001 | 3.01e-06 | 1 | 0.001 | 0.001 | 10.120 | N | Y | N | N | N |
| 4 | E36-BT15G3050 | S_book | T15 | LGBM | 0.0355 | 0.0178 | 0.0177 | 1.001 | 3.01e-06 | 1 | 0.001 | 0.001 | 24.120 | N | Y | N | N | N |
| 5 | E36-CT30L001E | S_crush | T30 | LOGIT | 0.0263 | 0.0336 | -0.0072 | 0.743 | 0.0038 | 90 | 0.113 | 0.059 | 1.842 | N | Y | N | N | N |
| 6 | E36-BF15L100E | S_book | F15 | LOGIT | 0.0051 | 0.0342 | -0.0291 | 0.144 | 5.99e-04 | 42 | 0.053 | 0.031 | 0.406 | N | N | N | N | N |
| 7 | E36-PF15L001A | S_prop | F15 | LOGIT | 0.0048 | 0.0357 | -0.0309 | 0.136 | 9.44e-04 | 34 | 0.043 | 0.028 | 0.649 | N | Y | N | N | N |
| 8 | E36-PF15L100E | S_prop | F15 | LOGIT | 0.0029 | 0.0357 | -0.0328 | 0.083 | 7.95e-04 | 48 | 0.060 | 0.036 | 0.307 | N | N | N | N | N |
| 9 | E36-BF15L010E | S_book | F15 | LOGIT | 0.0014 | 0.0351 | -0.0338 | 0.039 | 5.66e-04 | 20 | 0.025 | 0.010 | 0.220 | N | N | N | N | N |
| 10 | E36-PF15G3200 | S_prop | F15 | LGBM | 0.0014 | 0.0353 | -0.0339 | 0.039 | 5.96e-04 | 60 | 0.075 | 0.075 | 0.070 | N | N | N | N | N |
| 11 | E36-CF15L001E | S_crush | F15 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 12 | E36-CF30L001E | S_crush | F30 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 13 | E36-CF60L001E | S_crush | F60 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 14 | E36-PF15L001E | S_prop | F15 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 15 | E36-PF30L001E | S_prop | F30 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 16 | E36-PF60L001E | S_prop | F60 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 17 | E36-BF15L001E | S_book | F15 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 18 | E36-BF30L001E | S_book | F30 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 19 | E36-BF60L001E | S_book | F60 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 20 | E36-LF15L001E | S_pool | F15 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 21 | E36-LF30L001E | S_pool | F30 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 22 | E36-LF60L001E | S_pool | F60 | LOGIT | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 23 | E36-CT15G3050 | S_crush | T15 | LGBM | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 24 | E36-BT15G3200 | S_book | T15 | LGBM | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 25 | E36-LT15G3050 | S_pool | T15 | LGBM | 0.0000 | - | - | - | - | 0 | 0.000 | 0.000 | - | N | N | N | N | N |
| 26 | E36-BT30G3200 | S_book | T30 | LGBM | -0.0014 | 0.0355 | -0.0369 | -0.039 | 4.75e-04 | 598 | 0.751 | 0.317 | -0.041 | N | N | N | N | N |
| 27 | E36-BF15L010A | S_book | F15 | LOGIT | -0.0019 | 0.0359 | -0.0379 | -0.055 | 5.25e-04 | 45 | 0.057 | 0.033 | -0.147 | N | N | N | N | N |
| 28 | E36-PF15L100A | S_prop | F15 | LOGIT | -0.0024 | 0.0352 | -0.0375 | -0.067 | 3.90e-04 | 56 | 0.070 | 0.044 | -0.237 | N | N | N | N | N |
| 29 | E36-BF15L100A | S_book | F15 | LOGIT | -0.0061 | 0.0368 | -0.0429 | -0.172 | 4.63e-04 | 48 | 0.060 | 0.035 | -0.443 | N | N | N | N | N |
| 30 | E36-CF15L010E | S_crush | F15 | LOGIT | -0.0085 | 0.0374 | -0.0459 | -0.239 | 4.49e-04 | 16 | 0.020 | 0.008 | -1.380 | N | N | N | N | N |
| 31 | E36-CF15L100E | S_crush | F15 | LOGIT | -0.0096 | 0.0369 | -0.0466 | -0.272 | 3.39e-04 | 36 | 0.045 | 0.023 | -0.797 | N | N | N | N | N |
| 32 | E36-PF15L010A | S_prop | F15 | LOGIT | -0.0102 | 0.0342 | -0.0444 | -0.287 | 1.13e-04 | 50 | 0.063 | 0.036 | -1.120 | N | N | N | N | N |
| 33 | E36-BT30G3050 | S_book | T30 | LGBM | -0.0117 | 0.0354 | -0.0471 | -0.329 | 1.60e-04 | 785 | 0.986 | 0.435 | -0.311 | N | N | N | N | N |
| 34 | E36-BF15L001A | S_book | F15 | LOGIT | -0.0125 | 0.0389 | -0.0514 | -0.353 | 4.78e-04 | 27 | 0.034 | 0.019 | -1.436 | N | N | N | N | N |
| 35 | E36-PT15L001E | S_prop | T15 | LOGIT | -0.0129 | 0.0350 | -0.0480 | -0.365 | 1.18e-04 | 26 | 0.033 | 0.023 | -1.303 | N | N | N | N | N |
| 36 | E36-CT15G2050 | S_crush | T15 | LGBM | -0.0130 | 0.0343 | -0.0473 | -0.366 | 8.77e-05 | 8 | 0.010 | 0.006 | -2.880 | N | N | N | N | N |
| 37 | E36-CF15L001A | S_crush | F15 | LOGIT | -0.0152 | 0.0379 | -0.0531 | -0.429 | 2.76e-04 | 21 | 0.026 | 0.013 | -2.070 | N | N | N | N | N |
| 38 | E36-CF15L010A | S_crush | F15 | LOGIT | -0.0153 | 0.0365 | -0.0518 | -0.430 | 1.67e-04 | 37 | 0.046 | 0.023 | -1.339 | N | N | N | N | N |
| 39 | E36-LF15G3200 | S_pool | F15 | LGBM | -0.0173 | 0.0358 | -0.0531 | -0.488 | 1.00e-04 | 86 | 0.108 | 0.094 | -1.020 | N | N | N | N | N |
| 40 | E36-BT30G2200 | S_book | T30 | LGBM | -0.0239 | 0.0357 | -0.0596 | -0.675 | 4.52e-05 | 422 | 0.530 | 0.263 | -0.816 | N | N | N | N | N |
| 41 | E36-LF15L010E | S_pool | F15 | LOGIT | -0.0248 | 0.0342 | -0.0590 | -0.700 | 2.01e-05 | 103 | 0.129 | 0.073 | -1.288 | N | N | N | N | N |
| 42 | E36-PT15G3200 | S_prop | T15 | LGBM | -0.0276 | 0.0348 | -0.0624 | -0.780 | 1.87e-05 | 78 | 0.098 | 0.072 | -1.457 | N | N | N | N | N |
| 43 | E36-CF15G2200 | S_crush | F15 | LGBM | -0.0288 | 0.0327 | -0.0615 | -0.811 | 4.92e-06 | 118 | 0.148 | 0.085 | -1.422 | N | N | N | N | N |
| 44 | E36-CF60G3200 | S_crush | F60 | LGBM | -0.0347 | 0.0355 | -0.0702 | -0.979 | 1.13e-05 | 1527 | 1.918 | 0.727 | -1.015 | Y | N | N | N | N |
| 45 | E36-CF15L100A | S_crush | F15 | LOGIT | -0.0360 | 0.0364 | -0.0724 | -1.017 | 1.50e-05 | 42 | 0.053 | 0.024 | -3.070 | N | N | N | N | N |
| 46 | E36-LF15G2050 | S_pool | F15 | LGBM | -0.0396 | 0.0344 | -0.0741 | -1.118 | 3.18e-06 | 203 | 0.255 | 0.111 | -0.993 | N | N | N | N | N |
| 47 | E36-BT30G2050 | S_book | T30 | LGBM | -0.0398 | 0.0347 | -0.0745 | -1.124 | 3.56e-06 | 505 | 0.634 | 0.343 | -1.322 | N | N | N | N | N |
| 48 | E36-PF30L010E | S_prop | F30 | LOGIT | -0.0404 | 0.0357 | -0.0761 | -1.141 | 5.88e-06 | 568 | 0.714 | 0.368 | -1.641 | N | N | N | N | N |
| 49 | E36-LF15L001A | S_pool | F15 | LOGIT | -0.0444 | 0.0336 | -0.0780 | -1.253 | 8.95e-07 | 147 | 0.185 | 0.112 | -2.417 | N | N | N | N | N |
| 50 | E36-BF15G3050 | S_book | F15 | LGBM | -0.0470 | 0.0330 | -0.0800 | -1.326 | 4.03e-07 | 45 | 0.057 | 0.057 | -3.080 | N | N | N | N | N |
| 51 | E36-PT15G2050 | S_prop | T15 | LGBM | -0.0487 | 0.0330 | -0.0817 | -1.374 | 3.04e-07 | 106 | 0.133 | 0.080 | -2.550 | N | N | N | N | N |
| 52 | E36-LF60L001A | S_pool | F60 | LOGIT | -0.0497 | 0.0353 | -0.0850 | -1.401 | 1.39e-06 | 1903 | 2.391 | 0.823 | -1.299 | Y | N | N | N | N |
| 53 | E36-PT15G3050 | S_prop | T15 | LGBM | -0.0506 | 0.0323 | -0.0830 | -1.428 | 1.33e-07 | 73 | 0.092 | 0.054 | -2.633 | N | N | N | N | N |
| 54 | E36-PF60L100A | S_prop | F60 | LOGIT | -0.0522 | 0.0355 | -0.0876 | -1.472 | 1.08e-06 | 1522 | 1.912 | 0.793 | -1.592 | Y | N | N | N | N |
| 55 | E36-LF60L010A | S_pool | F60 | LOGIT | -0.0526 | 0.0355 | -0.0880 | -1.483 | 1.02e-06 | 2083 | 2.617 | 0.825 | -1.288 | Y | N | N | N | N |
| 56 | E36-CF60G3050 | S_crush | F60 | LGBM | -0.0555 | 0.0356 | -0.0911 | -1.566 | 7.66e-07 | 1386 | 1.741 | 0.655 | -1.677 | Y | N | N | N | N |
| 57 | E36-LF60L100A | S_pool | F60 | LOGIT | -0.0559 | 0.0354 | -0.0913 | -1.577 | 6.33e-07 | 2105 | 2.644 | 0.827 | -1.362 | Y | N | N | N | N |
| 58 | E36-PF15G2200 | S_prop | F15 | LGBM | -0.0570 | 0.0361 | -0.0931 | -1.609 | 8.54e-07 | 109 | 0.137 | 0.136 | -2.284 | N | N | N | N | N |
| 59 | E36-BF60G3050 | S_book | F60 | LGBM | -0.0570 | 0.0353 | -0.0923 | -1.607 | 4.95e-07 | 1145 | 1.438 | 0.656 | -2.111 | Y | N | N | N | N |
| 60 | E36-LT15G3200 | S_pool | T15 | LGBM | -0.0575 | 0.0162 | -0.0737 | -1.621 | 0.0000 | 5 | 0.006 | 0.005 | -9.480 | N | N | N | N | N |
| 61 | E36-PF30G3200 | S_prop | F30 | LGBM | -0.0577 | 0.0352 | -0.0928 | -1.627 | 4.13e-07 | 1077 | 1.353 | 0.290 | -1.241 | N | N | N | N | N |
| 62 | E36-LF60L100E | S_pool | F60 | LOGIT | -0.0582 | 0.0354 | -0.0936 | -1.641 | 4.45e-07 | 2068 | 2.598 | 0.825 | -1.437 | Y | N | N | N | N |
| 63 | E36-BF60L100E | S_book | F60 | LOGIT | -0.0593 | 0.0355 | -0.0948 | -1.673 | 4.00e-07 | 1644 | 2.065 | 0.803 | -1.682 | Y | N | N | N | N |
| 64 | E36-CF30L010E | S_crush | F30 | LOGIT | -0.0599 | 0.0352 | -0.0951 | -1.690 | 3.04e-07 | 553 | 0.695 | 0.332 | -2.224 | N | N | N | N | N |
| 65 | E36-BF60L100A | S_book | F60 | LOGIT | -0.0604 | 0.0355 | -0.0959 | -1.705 | 3.33e-07 | 1668 | 2.095 | 0.808 | -1.686 | Y | N | N | N | N |
| 66 | E36-BT15G2200 | S_book | T15 | LGBM | -0.0621 | 0.0352 | -0.0973 | -1.751 | 2.25e-07 | 17 | 0.021 | 0.019 | -7.704 | N | N | N | N | N |
| 67 | E36-LF15G2200 | S_pool | F15 | LGBM | -0.0633 | 0.0344 | -0.0976 | -1.785 | 9.38e-08 | 82 | 0.103 | 0.065 | -3.282 | N | N | N | N | N |
| 68 | E36-PF60L100E | S_prop | F60 | LOGIT | -0.0638 | 0.0355 | -0.0993 | -1.800 | 2.05e-07 | 1487 | 1.868 | 0.791 | -1.997 | Y | N | N | N | N |
| 69 | E36-PF30L001A | S_prop | F30 | LOGIT | -0.0644 | 0.0364 | -0.1008 | -1.816 | 3.68e-07 | 759 | 0.954 | 0.462 | -2.163 | N | N | N | N | N |
| 70 | E36-BF60L010A | S_book | F60 | LOGIT | -0.0645 | 0.0355 | -0.1000 | -1.819 | 1.89e-07 | 1657 | 2.082 | 0.804 | -1.814 | Y | N | N | N | N |
| 71 | E36-CF15G3050 | S_crush | F15 | LGBM | -0.0657 | 0.0165 | -0.0823 | -1.855 | 0.0000 | 16 | 0.020 | 0.009 | -8.943 | N | N | N | N | N |
| 72 | E36-LT15G2050 | S_pool | T15 | LGBM | -0.0662 | 0.0315 | -0.0977 | -1.869 | 3.61e-09 | 23 | 0.029 | 0.024 | -7.054 | N | N | N | N | N |
| 73 | E36-LT15G2200 | S_pool | T15 | LGBM | -0.0682 | 0.0280 | -0.0962 | -1.924 | 2.57e-11 | 11 | 0.014 | 0.014 | -9.607 | N | N | N | N | N |
| 74 | E36-LF15L100E | S_pool | F15 | LOGIT | -0.0685 | 0.0330 | -0.1015 | -1.933 | 1.12e-08 | 221 | 0.278 | 0.151 | -3.079 | N | N | N | N | N |
| 75 | E36-PF60L010A | S_prop | F60 | LOGIT | -0.0687 | 0.0355 | -0.1042 | -1.937 | 1.01e-07 | 1499 | 1.883 | 0.793 | -2.127 | Y | N | N | N | N |
| 76 | E36-LT30G3200 | S_pool | T30 | LGBM | -0.0700 | 0.0358 | -0.1058 | -1.975 | 1.07e-07 | 922 | 1.158 | 0.405 | -1.636 | N | N | N | N | N |
| 77 | E36-CT30G3050 | S_crush | T30 | LGBM | -0.0727 | 0.0352 | -0.1080 | -2.052 | 4.35e-08 | 761 | 0.956 | 0.345 | -1.938 | N | N | N | N | N |
| 78 | E36-LF15L100A | S_pool | F15 | LOGIT | -0.0730 | 0.0327 | -0.1056 | -2.059 | 3.73e-09 | 245 | 0.308 | 0.163 | -3.166 | N | N | N | N | N |
| 79 | E36-BT15G2050 | S_book | T15 | LGBM | -0.0734 | 0.0305 | -0.1039 | -2.070 | 2.65e-10 | 16 | 0.020 | 0.015 | -7.630 | N | N | N | N | N |
| 80 | E36-PF60G2050 | S_prop | F60 | LGBM | -0.0745 | 0.0356 | -0.1101 | -2.101 | 4.65e-08 | 1905 | 2.393 | 0.807 | -2.010 | Y | N | N | N | N |
| 81 | E36-LT30G3050 | S_pool | T30 | LGBM | -0.0749 | 0.0349 | -0.1098 | -2.114 | 2.29e-08 | 1126 | 1.415 | 0.476 | -1.668 | N | N | N | N | N |
| 82 | E36-LF15L010A | S_pool | F15 | LOGIT | -0.0761 | 0.0326 | -0.1087 | -2.148 | 1.86e-09 | 230 | 0.289 | 0.155 | -3.389 | N | N | N | N | N |
| 83 | E36-CT15L001E | S_crush | T15 | LOGIT | -0.0762 | 0.0161 | -0.0923 | -2.149 | 0.0000 | 9 | 0.011 | 0.008 | -7.102 | N | N | N | N | N |
| 84 | E36-BF60G2050 | S_book | F60 | LGBM | -0.0770 | 0.0357 | -0.1127 | -2.173 | 3.23e-08 | 1677 | 2.107 | 0.809 | -2.195 | Y | N | N | N | N |
| 85 | E36-BF15G2200 | S_book | F15 | LGBM | -0.0772 | 0.0366 | -0.1138 | -2.177 | 6.92e-08 | 83 | 0.104 | 0.083 | -3.651 | N | N | N | N | N |
| 86 | E36-CF30G3050 | S_crush | F30 | LGBM | -0.0773 | 0.0274 | -0.1047 | -2.181 | 9.39e-13 | 96 | 0.121 | 0.029 | -6.567 | N | N | N | N | N |
| 87 | E36-CF60L010E | S_crush | F60 | LOGIT | -0.0779 | 0.0352 | -0.1131 | -2.199 | 1.78e-08 | 1369 | 1.720 | 0.753 | -2.410 | Y | N | N | N | N |
| 88 | E36-PF60L001A | S_prop | F60 | LOGIT | -0.0792 | 0.0354 | -0.1146 | -2.234 | 1.82e-08 | 1305 | 1.639 | 0.761 | -2.653 | Y | N | N | N | N |
| 89 | E36-CF30L001A | S_crush | F30 | LOGIT | -0.0793 | 0.0346 | -0.1139 | -2.238 | 8.28e-09 | 744 | 0.935 | 0.416 | -2.537 | N | N | N | N | N |
| 90 | E36-LF60G3050 | S_pool | F60 | LGBM | -0.0809 | 0.0355 | -0.1164 | -2.282 | 1.48e-08 | 1535 | 1.928 | 0.745 | -2.446 | Y | N | N | N | N |
| 91 | E36-LF60L010E | S_pool | F60 | LOGIT | -0.0813 | 0.0356 | -0.1168 | -2.294 | 1.48e-08 | 1719 | 2.160 | 0.817 | -2.196 | Y | N | N | N | N |
| 92 | E36-PF60G3050 | S_prop | F60 | LGBM | -0.0816 | 0.0354 | -0.1169 | -2.301 | 1.21e-08 | 1346 | 1.691 | 0.740 | -2.790 | Y | N | N | N | N |
| 93 | E36-PF60L010E | S_prop | F60 | LOGIT | -0.0828 | 0.0355 | -0.1182 | -2.335 | 1.08e-08 | 1145 | 1.438 | 0.701 | -2.964 | Y | N | N | N | N |
| 94 | E36-CF30G2200 | S_crush | F30 | LGBM | -0.0830 | 0.0349 | -0.1178 | -2.341 | 5.90e-09 | 1561 | 1.961 | 0.320 | -1.783 | N | N | N | N | N |
| 95 | E36-PF60G3200 | S_prop | F60 | LGBM | -0.0853 | 0.0357 | -0.1210 | -2.407 | 8.69e-09 | 1569 | 1.971 | 0.776 | -2.606 | Y | N | N | N | N |
| 96 | E36-LF30L001A | S_pool | F30 | LOGIT | -0.0860 | 0.0360 | -0.1221 | -2.428 | 1.05e-08 | 1308 | 1.643 | 0.673 | -2.060 | Y | N | N | N | N |
| 97 | E36-LF60G3200 | S_pool | F60 | LGBM | -0.0862 | 0.0356 | -0.1218 | -2.431 | 7.20e-09 | 1678 | 2.108 | 0.784 | -2.534 | Y | N | N | N | N |
| 98 | E36-CF60G2200 | S_crush | F60 | LGBM | -0.0863 | 0.0355 | -0.1219 | -2.436 | 6.19e-09 | 1889 | 2.373 | 0.774 | -2.462 | Y | N | N | N | N |
| 99 | E36-BF60L001A | S_book | F60 | LOGIT | -0.0873 | 0.0354 | -0.1227 | -2.464 | 4.76e-09 | 1481 | 1.861 | 0.776 | -2.638 | Y | N | N | N | N |
| 100 | E36-CF60L001A | S_crush | F60 | LOGIT | -0.0875 | 0.0353 | -0.1228 | -2.468 | 4.42e-09 | 1543 | 1.938 | 0.786 | -2.528 | Y | N | N | N | N |
| 101 | E36-LF30L010E | S_pool | F30 | LOGIT | -0.0878 | 0.0356 | -0.1235 | -2.478 | 5.44e-09 | 919 | 1.155 | 0.529 | -2.593 | Y | N | N | N | N |
| 102 | E36-CF30L100A | S_crush | F30 | LOGIT | -0.0879 | 0.0346 | -0.1226 | -2.481 | 2.00e-09 | 1102 | 1.384 | 0.562 | -2.326 | Y | N | N | N | N |
| 103 | E36-LT30G2200 | S_pool | T30 | LGBM | -0.0891 | 0.0357 | -0.1248 | -2.513 | 4.70e-09 | 980 | 1.231 | 0.438 | -2.022 | N | N | N | N | N |
| 104 | E36-CF30L100E | S_crush | F30 | LOGIT | -0.0894 | 0.0347 | -0.1241 | -2.522 | 1.71e-09 | 1031 | 1.295 | 0.536 | -2.441 | Y | N | N | N | N |
| 105 | E36-LF30L010A | S_pool | F30 | LOGIT | -0.0895 | 0.0355 | -0.1250 | -2.524 | 3.83e-09 | 1711 | 2.149 | 0.746 | -1.797 | Y | N | N | N | N |
| 106 | E36-PT30G2200 | S_prop | T30 | LGBM | -0.0909 | 0.0347 | -0.1256 | -2.564 | 1.36e-09 | 1471 | 1.848 | 0.484 | -1.765 | N | N | N | N | N |
| 107 | E36-LF15G3050 | S_pool | F15 | LGBM | -0.0911 | 0.0320 | -0.1232 | -2.571 | 5.32e-11 | 79 | 0.099 | 0.080 | -5.627 | N | N | N | N | N |
| 108 | E36-PF30G2050 | S_prop | F30 | LGBM | -0.0914 | 0.0343 | -0.1257 | -2.579 | 8.01e-10 | 1078 | 1.354 | 0.286 | -2.487 | N | N | N | N | N |
| 109 | E36-LF30L100E | S_pool | F30 | LOGIT | -0.0918 | 0.0357 | -0.1275 | -2.590 | 2.96e-09 | 1679 | 2.109 | 0.744 | -1.875 | Y | N | N | N | N |
| 110 | E36-CT30G2200 | S_crush | T30 | LGBM | -0.0924 | 0.0328 | -0.1252 | -2.608 | 1.12e-10 | 539 | 0.677 | 0.309 | -2.850 | N | N | N | N | N |
| 111 | E36-CT30G2050 | S_crush | T30 | LGBM | -0.0924 | 0.0342 | -0.1266 | -2.606 | 5.64e-10 | 668 | 0.839 | 0.352 | -2.624 | N | N | N | N | N |
| 112 | E36-BF30L100A | S_book | F30 | LOGIT | -0.0951 | 0.0344 | -0.1295 | -2.682 | 4.54e-10 | 855 | 1.074 | 0.480 | -2.850 | N | N | N | N | N |
| 113 | E36-CF30L010A | S_crush | F30 | LOGIT | -0.0952 | 0.0345 | -0.1297 | -2.687 | 4.74e-10 | 1042 | 1.309 | 0.540 | -2.578 | Y | N | N | N | N |
| 114 | E36-CT15L001A | S_crush | T15 | LOGIT | -0.0954 | 0.0308 | -0.1262 | -2.692 | 3.49e-12 | 276 | 0.347 | 0.170 | -2.956 | N | N | N | N | N |
| 115 | E36-BF60G2200 | S_book | F60 | LGBM | -0.0958 | 0.0356 | -0.1314 | -2.702 | 1.39e-09 | 1637 | 2.057 | 0.788 | -2.777 | Y | N | N | N | N |
| 116 | E36-PT30L001E | S_prop | T30 | LOGIT | -0.0960 | 0.0336 | -0.1296 | -2.708 | 1.44e-10 | 98 | 0.123 | 0.082 | -6.492 | N | N | N | N | N |
| 117 | E36-PF15G2050 | S_prop | F15 | LGBM | -0.0962 | 0.0291 | -0.1253 | -2.715 | 1.54e-13 | 71 | 0.089 | 0.074 | -3.274 | N | N | N | N | N |
| 118 | E36-CT30L010E | S_crush | T30 | LOGIT | -0.0967 | 0.0360 | -0.1327 | -2.729 | 1.78e-09 | 1828 | 2.296 | 0.727 | -1.600 | Y | N | N | N | N |
| 119 | E36-BF30L010A | S_book | F30 | LOGIT | -0.0985 | 0.0340 | -0.1326 | -2.780 | 1.51e-10 | 828 | 1.040 | 0.462 | -3.038 | N | N | N | N | N |
| 120 | E36-CF15G2050 | S_crush | F15 | LGBM | -0.0988 | 0.0226 | -0.1214 | -2.789 | 0.0000 | 187 | 0.235 | 0.137 | -4.463 | N | N | N | N | N |
| 121 | E36-CT15L010A | S_crush | T15 | LOGIT | -0.0989 | 0.0337 | -0.1326 | -2.790 | 9.13e-11 | 352 | 0.442 | 0.211 | -2.616 | N | N | N | N | N |
| 122 | E36-CF60G2050 | S_crush | F60 | LGBM | -0.0990 | 0.0355 | -0.1345 | -2.794 | 7.23e-10 | 1793 | 2.253 | 0.784 | -2.787 | Y | N | N | N | N |
| 123 | E36-PF30L100E | S_prop | F30 | LOGIT | -0.0998 | 0.0358 | -0.1355 | -2.815 | 8.34e-10 | 921 | 1.157 | 0.519 | -3.084 | Y | N | N | N | N |
| 124 | E36-PT30G3050 | S_prop | T30 | LGBM | -0.0998 | 0.0347 | -0.1345 | -2.815 | 2.54e-10 | 1152 | 1.447 | 0.457 | -2.165 | N | N | N | N | N |
| 125 | E36-LF30L100A | S_pool | F30 | LOGIT | -0.1006 | 0.0355 | -0.1362 | -2.839 | 5.50e-10 | 1773 | 2.227 | 0.758 | -1.971 | Y | N | N | N | N |
| 126 | E36-PF30G3050 | S_prop | F30 | LGBM | -0.1018 | 0.0335 | -0.1353 | -2.872 | 4.04e-11 | 687 | 0.863 | 0.291 | -3.851 | N | N | N | N | N |
| 127 | E36-LF60G2050 | S_pool | F60 | LGBM | -0.1019 | 0.0356 | -0.1375 | -2.875 | 4.60e-10 | 1814 | 2.279 | 0.800 | -2.871 | Y | N | N | N | N |
| 128 | E36-CT30G3200 | S_crush | T30 | LGBM | -0.1035 | 0.0350 | -0.1386 | -2.921 | 1.91e-10 | 610 | 0.766 | 0.299 | -3.031 | N | N | N | N | N |
| 129 | E36-BF30L100E | S_book | F30 | LOGIT | -0.1041 | 0.0343 | -0.1384 | -2.937 | 7.34e-11 | 816 | 1.025 | 0.456 | -3.239 | N | N | N | N | N |
| 130 | E36-CT30L001A | S_crush | T30 | LOGIT | -0.1045 | 0.0358 | -0.1403 | -2.949 | 3.65e-10 | 1921 | 2.413 | 0.739 | -1.646 | Y | N | N | N | N |
| 131 | E36-PF60G2200 | S_prop | F60 | LGBM | -0.1054 | 0.0357 | -0.1411 | -2.972 | 2.89e-10 | 1676 | 2.106 | 0.788 | -3.092 | Y | N | N | N | N |
| 132 | E36-BF15G2050 | S_book | F15 | LGBM | -0.1058 | 0.0342 | -0.1400 | -2.985 | 4.56e-11 | 296 | 0.372 | 0.173 | -2.218 | N | N | N | N | N |
| 133 | E36-LF60G2200 | S_pool | F60 | LGBM | -0.1073 | 0.0355 | -0.1428 | -3.028 | 1.54e-10 | 1906 | 2.394 | 0.775 | -2.977 | Y | N | N | N | N |
| 134 | E36-PF30L010A | S_prop | F30 | LOGIT | -0.1079 | 0.0359 | -0.1438 | -3.044 | 2.41e-10 | 939 | 1.180 | 0.525 | -3.303 | Y | N | N | N | N |
| 135 | E36-LF30G2050 | S_pool | F30 | LGBM | -0.1082 | 0.0332 | -0.1414 | -3.052 | 7.97e-12 | 1188 | 1.492 | 0.303 | -2.894 | N | N | N | N | N |
| 136 | E36-BF30L010E | S_book | F30 | LOGIT | -0.1087 | 0.0334 | -0.1421 | -3.067 | 9.19e-12 | 482 | 0.606 | 0.309 | -4.241 | N | N | N | N | N |
| 137 | E36-PF30L100A | S_prop | F30 | LOGIT | -0.1087 | 0.0359 | -0.1447 | -3.068 | 2.09e-10 | 972 | 1.221 | 0.538 | -3.273 | Y | N | N | N | N |
| 138 | E36-PT15G2200 | S_prop | T15 | LGBM | -0.1097 | 0.0304 | -0.1401 | -3.095 | 5.52e-14 | 89 | 0.112 | 0.072 | -5.947 | N | N | N | N | N |
| 139 | E36-CT15L010E | S_crush | T15 | LOGIT | -0.1103 | 0.0318 | -0.1422 | -3.113 | 5.95e-13 | 241 | 0.303 | 0.149 | -3.668 | N | N | N | N | N |
| 140 | E36-BF30G3050 | S_book | F30 | LGBM | -0.1105 | 0.0313 | -0.1418 | -3.118 | 2.43e-13 | 412 | 0.518 | 0.147 | -4.062 | N | N | N | N | N |
| 141 | E36-PT30G3200 | S_prop | T30 | LGBM | -0.1124 | 0.0344 | -0.1468 | -3.172 | 1.60e-11 | 1306 | 1.641 | 0.442 | -2.294 | N | N | N | N | N |
| 142 | E36-CT30L010A | S_crush | T30 | LOGIT | -0.1141 | 0.0357 | -0.1498 | -3.219 | 5.86e-11 | 2149 | 2.700 | 0.764 | -1.748 | Y | N | N | N | N |
| 143 | E36-CT30L100E | S_crush | T30 | LOGIT | -0.1143 | 0.0357 | -0.1499 | -3.224 | 5.51e-11 | 2150 | 2.701 | 0.764 | -1.740 | Y | N | N | N | N |
| 144 | E36-BF30L001A | S_book | F30 | LOGIT | -0.1144 | 0.0344 | -0.1488 | -3.228 | 1.09e-11 | 664 | 0.834 | 0.391 | -3.778 | N | N | N | N | N |
| 145 | E36-BF60G3200 | S_book | F60 | LGBM | -0.1147 | 0.0355 | -0.1502 | -3.235 | 4.31e-11 | 1581 | 1.986 | 0.724 | -3.280 | Y | N | N | N | N |
| 146 | E36-CT15L100E | S_crush | T15 | LOGIT | -0.1149 | 0.0334 | -0.1483 | -3.242 | 2.41e-12 | 353 | 0.443 | 0.209 | -3.002 | N | N | N | N | N |
| 147 | E36-CT15L100A | S_crush | T15 | LOGIT | -0.1156 | 0.0345 | -0.1501 | -3.262 | 9.76e-12 | 372 | 0.467 | 0.225 | -2.979 | N | N | N | N | N |
| 148 | E36-BT30L001E | S_book | T30 | LOGIT | -0.1170 | 0.0361 | -0.1531 | -3.302 | 5.42e-11 | 608 | 0.764 | 0.398 | -3.048 | N | N | N | N | N |
| 149 | E36-PF30G2200 | S_prop | F30 | LGBM | -0.1170 | 0.0345 | -0.1515 | -3.300 | 7.95e-12 | 2185 | 2.745 | 0.418 | -2.280 | N | N | N | N | N |
| 150 | E36-BF60L010E | S_book | F60 | LOGIT | -0.1172 | 0.0354 | -0.1526 | -3.307 | 2.30e-11 | 1303 | 1.637 | 0.735 | -3.790 | Y | N | N | N | N |
| 151 | E36-LT15L001E | S_pool | T15 | LOGIT | -0.1189 | 0.0329 | -0.1518 | -3.356 | 4.56e-13 | 155 | 0.195 | 0.117 | -4.519 | N | N | N | N | N |
| 152 | E36-CF60L100E | S_crush | F60 | LOGIT | -0.1195 | 0.0354 | -0.1549 | -3.371 | 1.52e-11 | 1797 | 2.258 | 0.818 | -3.150 | Y | N | N | N | N |
| 153 | E36-CF60L010A | S_crush | F60 | LOGIT | -0.1203 | 0.0354 | -0.1557 | -3.393 | 1.31e-11 | 1807 | 2.270 | 0.818 | -3.163 | Y | N | N | N | N |
| 154 | E36-CF15G3200 | S_crush | F15 | LGBM | -0.1207 | 0.0210 | -0.1417 | -3.406 | 0.0000 | 77 | 0.097 | 0.044 | -6.231 | N | N | N | N | N |
| 155 | E36-BT30L010E | S_book | T30 | LOGIT | -0.1207 | 0.0353 | -0.1560 | -3.406 | 1.01e-11 | 2862 | 3.595 | 0.807 | -1.589 | Y | N | N | N | N |
| 156 | E36-CT30L100A | S_crush | T30 | LOGIT | -0.1219 | 0.0356 | -0.1575 | -3.440 | 1.16e-11 | 2182 | 2.741 | 0.769 | -1.840 | Y | N | N | N | N |
| 157 | E36-PT30L010E | S_prop | T30 | LOGIT | -0.1229 | 0.0354 | -0.1583 | -3.468 | 7.74e-12 | 1645 | 2.067 | 0.665 | -2.078 | Y | N | N | N | N |
| 158 | E36-LF30G3200 | S_pool | F30 | LGBM | -0.1233 | 0.0341 | -0.1574 | -3.479 | 1.18e-12 | 1866 | 2.344 | 0.371 | -2.577 | N | N | N | N | N |
| 159 | E36-PF15G3050 | S_prop | F15 | LGBM | -0.1253 | 0.0288 | -0.1542 | -3.536 | 5.55e-17 | 139 | 0.175 | 0.103 | -4.477 | N | N | N | N | N |
| 160 | E36-BF15G3200 | S_book | F15 | LGBM | -0.1253 | 0.0258 | -0.1511 | -3.536 | 0.0000 | 284 | 0.357 | 0.095 | -2.401 | N | N | N | N | N |
| 161 | E36-CF60L100A | S_crush | F60 | LOGIT | -0.1255 | 0.0352 | -0.1607 | -3.540 | 3.46e-12 | 1867 | 2.345 | 0.820 | -3.267 | Y | N | N | N | N |
| 162 | E36-PT30L001A | S_prop | T30 | LOGIT | -0.1293 | 0.0354 | -0.1648 | -3.649 | 2.32e-12 | 1729 | 2.172 | 0.676 | -2.153 | Y | N | N | N | N |
| 163 | E36-LF30G3050 | S_pool | F30 | LGBM | -0.1307 | 0.0310 | -0.1616 | -3.687 | 8.33e-16 | 662 | 0.832 | 0.177 | -4.826 | N | N | N | N | N |
| 164 | E36-CF30G2050 | S_crush | F30 | LGBM | -0.1308 | 0.0339 | -0.1647 | -3.691 | 1.62e-13 | 1815 | 2.280 | 0.367 | -2.943 | N | N | N | N | N |
| 165 | E36-BF30G2200 | S_book | F30 | LGBM | -0.1321 | 0.0348 | -0.1668 | -3.726 | 5.25e-13 | 2084 | 2.618 | 0.387 | -2.535 | N | N | N | N | N |
| 166 | E36-LT30G2050 | S_pool | T30 | LGBM | -0.1334 | 0.0353 | -0.1687 | -3.764 | 8.39e-13 | 1228 | 1.543 | 0.557 | -2.860 | Y | N | N | N | N |
| 167 | E36-BF30G2050 | S_book | F30 | LGBM | -0.1357 | 0.0336 | -0.1693 | -3.828 | 3.51e-14 | 1495 | 1.878 | 0.362 | -2.911 | N | N | N | N | N |
| 168 | E36-BF30G3200 | S_book | F30 | LGBM | -0.1373 | 0.0335 | -0.1708 | -3.875 | 2.03e-14 | 1806 | 2.269 | 0.367 | -2.782 | N | N | N | N | N |
| 169 | E36-BT30L010A | S_book | T30 | LOGIT | -0.1387 | 0.0351 | -0.1738 | -3.914 | 1.95e-13 | 3202 | 4.023 | 0.820 | -1.734 | Y | N | N | N | N |
| 170 | E36-BT30L100E | S_book | T30 | LOGIT | -0.1390 | 0.0351 | -0.1741 | -3.921 | 1.99e-13 | 3185 | 4.001 | 0.819 | -1.758 | Y | N | N | N | N |
| 171 | E36-BT30L001A | S_book | T30 | LOGIT | -0.1402 | 0.0351 | -0.1753 | -3.956 | 1.51e-13 | 3007 | 3.778 | 0.813 | -1.760 | Y | N | N | N | N |
| 172 | E36-PT30G2050 | S_prop | T30 | LGBM | -0.1410 | 0.0343 | -0.1753 | -3.979 | 3.54e-14 | 1293 | 1.624 | 0.446 | -2.843 | N | N | N | N | N |
| 173 | E36-BT15L001E | S_book | T15 | LOGIT | -0.1417 | 0.0326 | -0.1743 | -3.998 | 1.33e-15 | 159 | 0.200 | 0.122 | -5.257 | N | N | N | N | N |
| 174 | E36-CF30G3200 | S_crush | F30 | LGBM | -0.1434 | 0.0337 | -0.1772 | -4.047 | 7.66e-15 | 1853 | 2.328 | 0.405 | -2.884 | N | N | N | N | N |
| 175 | E36-LF30G2200 | S_pool | F30 | LGBM | -0.1472 | 0.0337 | -0.1810 | -4.154 | 3.16e-15 | 2147 | 2.697 | 0.389 | -2.873 | N | N | N | N | N |
| 176 | E36-BT30L100A | S_book | T30 | LOGIT | -0.1496 | 0.0351 | -0.1847 | -4.220 | 2.00e-14 | 3220 | 4.045 | 0.819 | -1.849 | Y | N | N | N | N |
| 177 | E36-LT30L001E | S_pool | T30 | LOGIT | -0.1523 | 0.0359 | -0.1883 | -4.298 | 4.34e-14 | 659 | 0.828 | 0.433 | -3.850 | N | N | N | N | N |
| 178 | E36-PT30L100E | S_prop | T30 | LOGIT | -0.1570 | 0.0356 | -0.1926 | -4.430 | 9.10e-15 | 1938 | 2.435 | 0.724 | -2.468 | Y | N | N | N | N |
| 179 | E36-PT30L100A | S_prop | T30 | LOGIT | -0.1604 | 0.0357 | -0.1960 | -4.524 | 4.94e-15 | 1959 | 2.461 | 0.730 | -2.493 | Y | N | N | N | N |
| 180 | E36-PT30L010A | S_prop | T30 | LOGIT | -0.1606 | 0.0356 | -0.1963 | -4.532 | 4.39e-15 | 1945 | 2.443 | 0.727 | -2.517 | Y | N | N | N | N |
| 181 | E36-BT15L010E | S_book | T15 | LOGIT | -0.1721 | 0.0355 | -0.2076 | -4.855 | 2.78e-16 | 1102 | 1.384 | 0.575 | -2.591 | Y | N | N | N | N |
| 182 | E36-BT15L001A | S_book | T15 | LOGIT | -0.1799 | 0.0361 | -0.2159 | -5.074 | 1.11e-16 | 1154 | 1.450 | 0.585 | -2.577 | Y | N | N | N | N |
| 183 | E36-LT30L010A | S_pool | T30 | LOGIT | -0.1805 | 0.0352 | -0.2156 | -5.091 | 0.0000 | 3590 | 4.510 | 0.824 | -2.173 | Y | N | N | N | N |
| 184 | E36-LT30L100A | S_pool | T30 | LOGIT | -0.1809 | 0.0352 | -0.2161 | -5.105 | 0.0000 | 3602 | 4.525 | 0.825 | -2.155 | Y | N | N | N | N |
| 185 | E36-LT30L001A | S_pool | T30 | LOGIT | -0.1824 | 0.0348 | -0.2172 | -5.146 | 0.0000 | 3388 | 4.256 | 0.823 | -2.270 | Y | N | N | N | N |
| 186 | E36-LT30L100E | S_pool | T30 | LOGIT | -0.1824 | 0.0352 | -0.2176 | -5.147 | 0.0000 | 3576 | 4.492 | 0.824 | -2.176 | Y | N | N | N | N |
| 187 | E36-LT30L010E | S_pool | T30 | LOGIT | -0.1861 | 0.0351 | -0.2212 | -5.252 | 0.0000 | 3209 | 4.031 | 0.818 | -2.327 | Y | N | N | N | N |
| 188 | E36-PT15L001A | S_prop | T15 | LOGIT | -0.1879 | 0.0315 | -0.2194 | -5.302 | 0.0000 | 431 | 0.541 | 0.276 | -4.574 | N | N | N | N | N |
| 189 | E36-PT15L010A | S_prop | T15 | LOGIT | -0.1893 | 0.0319 | -0.2212 | -5.340 | 0.0000 | 501 | 0.629 | 0.308 | -4.283 | N | N | N | N | N |
| 190 | E36-LT15L100A | S_pool | T15 | LOGIT | -0.1899 | 0.0348 | -0.2247 | -5.357 | 0.0000 | 1601 | 2.011 | 0.678 | -2.453 | Y | N | N | N | N |
| 191 | E36-PT15L010E | S_prop | T15 | LOGIT | -0.1918 | 0.0315 | -0.2233 | -5.411 | 0.0000 | 401 | 0.504 | 0.266 | -4.868 | N | N | N | N | N |
| 192 | E36-LT15L010A | S_pool | T15 | LOGIT | -0.1942 | 0.0345 | -0.2287 | -5.478 | 0.0000 | 1583 | 1.989 | 0.673 | -2.511 | Y | N | N | N | N |
| 193 | E36-LT15L100E | S_pool | T15 | LOGIT | -0.1954 | 0.0348 | -0.2302 | -5.513 | 0.0000 | 1573 | 1.976 | 0.673 | -2.541 | Y | N | N | N | N |
| 194 | E36-LT15L010E | S_pool | T15 | LOGIT | -0.1973 | 0.0348 | -0.2321 | -5.567 | 0.0000 | 1315 | 1.652 | 0.617 | -2.787 | Y | N | N | N | N |
| 195 | E36-PT15L100A | S_prop | T15 | LOGIT | -0.1980 | 0.0317 | -0.2297 | -5.585 | 0.0000 | 509 | 0.639 | 0.315 | -4.477 | N | N | N | N | N |
| 196 | E36-LT15L001A | S_pool | T15 | LOGIT | -0.1996 | 0.0348 | -0.2344 | -5.632 | 0.0000 | 1401 | 1.760 | 0.631 | -2.740 | Y | N | N | N | N |
| 197 | E36-PT15L100E | S_prop | T15 | LOGIT | -0.2022 | 0.0311 | -0.2333 | -5.704 | 0.0000 | 502 | 0.631 | 0.310 | -4.569 | N | N | N | N | N |
| 198 | E36-BT15L010A | S_book | T15 | LOGIT | -0.2083 | 0.0358 | -0.2441 | -5.877 | 0.0000 | 1314 | 1.651 | 0.628 | -2.816 | Y | N | N | N | N |
| 199 | E36-BT15L100A | S_book | T15 | LOGIT | -0.2100 | 0.0356 | -0.2456 | -5.926 | 0.0000 | 1337 | 1.680 | 0.631 | -2.834 | Y | N | N | N | N |
| 200 | E36-BT15L100E | S_book | T15 | LOGIT | -0.2103 | 0.0356 | -0.2459 | -5.933 | 0.0000 | 1313 | 1.649 | 0.629 | -2.850 | Y | N | N | N | N |

## 6. Sources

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

Figure: W/d/stats/fig/D3_sharpe_hist.png.
