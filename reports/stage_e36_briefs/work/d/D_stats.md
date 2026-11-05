# Stage E.36 Part D statistics (branch N: Tier A empty, K1)

Written 2026-11-05 06:33:27 MST by reports/stage_e36_briefs/work/d/stats/make_md.py from W/d/D_stats.json (sha256 e144ee4400c8affd574a546e8d128c383323bb2da7e9550ee33ecc885166c037). W = reports/stage_e36_briefs/work. Reports, never gates. Paths starting derived/e36 are under /mnt/large-storage/market_data/PropExperiment/. No verdict here: the lead's.

## 0. Inputs

| item | value |
|---|---|
| protocol v1.1 sha256 (checked against reports/stage_e36_zl_protocol_v1.1.sha256) | 4c37e4b793eb822830b884fb7bf386e3837a02a6205502332aa972c80b45012c |
| readings sha256 | 3f80092ab1343ddd3fd349aeda306db13c9931e0ce386a9a8c5fced0f05b80da |
| P8_select36.json sha256 (checked against its .sha256 file) | 15686ec1258c8e9e12245bc10a0e5e6232300e7c09b54ae3d678a342ec98c611 |
| reports/stage_e36_briefs/work/c1/p7_2_at_N.json sha256 | a19367ec571ec2d424133da6fd84b26243be6fa896802ab517085ebc285e2aae |
| reports/stage_e36_briefs/work/B5_proofs.md sha256 | 35a8c5966673a120e0160f0ca9f232fd0eb0e89e852686a774f5a5cc80b612d7 |
| registry current_n() | 1038 |
| OOF dates | 796, 2020-12-30 .. 2024-02-29; every date inside the discovery window |
| feature store, label store | bf1ff5ecb006, 04a866e75225 |
| stats.json provenance over the 200 | feat_sha ['bf1ff5ecb006'], label_sha ['04a866e75225'], pipeline_sha ['44fb49e382517ac01162f15f6031797350841e256a0e5fd451d578c679d51060'], tables_fingerprint (one per label, checked) ['6bb8593d7a486fd1cb423dd838a619b8b8cc920c9f4938a51fffb6d5081aa824', 'b3dbc4c634388f71bc3accb27f500813911c1afdc0da559364ae1af42ea8ac43', 'be03737857cebd592ac5bf2ce867525b42b12eb1fa910b7b8c6e35a5c770748b', 'f1d908dd135080ef73d578045fbd9357fa803b48ca0b16cf882efd993ec28723', 'fe4cfdee3e8a9a56e73f5437cf3a0ec6a5f690af6a53e4a20e704ff3cb928227'], n_dates ['796'], failed ['False']; fold sizes [[133, 133, 133, 133, 132, 132]] |
| daily and trades sha256 of every configuration | /mnt/large-storage/market_data/PropExperiment/derived/e36/stats_d/inputs_manifest.json (sha256 f58fe9df60504e794672c70dd2545c0696d7ad9fd9d0fbaf46971afa4b40e724) |

Thresholds at N 1038 (source reports/stage_e36_briefs/work/c1/p7_2_at_N.json): SR0 0.1158; G3 0.1746; b_test 0.166967; G4 = binding 0.2028; SR80_test 0.1957; SR80 discovery 0.2330; T_disc 796, T_test 870.

## 1. D1: P8 on all 200

### 1.1 The funnel, as select36 wrote it and as recomputed

| gate | alone (select36) | alone (recomputed) | in order (select36) | in order (recomputed) |
|---|---|---|---|---|
| G1 | 78 | 78 | 78 | 78 |
| G2 | 6 | 6 | 0 | 0 |
| G3 | 0 | 0 | 0 | 0 |
| G4 | 0 | 0 | 0 | 0 |
| G5 | 0 | 0 | 0 | 0 |

Failed configurations: 0 of 200. Source: reports/stage_e36_briefs/work/select/P8_select36.json and derived/e36/search/<cid>/daily.parquet.

### 1.2 Agreement of the recomputation with select36 and with the search output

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

### 1.3 Mean net per trade, trade counts, DSR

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

### 1.4 BH and Holm (reports, never gates; P6, E.32 P8 line 744)

m = 200 one-sided p-values of the OOF daily t (P6: one-sided p = 1 - Phi(daily t), H0 mean daily net <= 0; no t (constant series): p = 1, in m). Smallest p 0.0728 (E36-CT15G2200). p below 0.10: 2; below 0.05: 0.

| procedure | level | rejections | first step: line, p_(1) / line | smallest p_(k) / line over all ranks (rank k) |
|---|---|---|---|---|
| Benjamini-Hochberg (P6) | q = 0.10 | 0 | 0.000500, 145.5 | 10.0 (k = 200) |
| Benjamini-Hochberg (E.33's level, beside it) | q = 0.05 | 0 | 0.000250, 291.1 | 20.0 (k = 200) |
| Holm (reference) | alpha 0.05 | 0 | 0.000250, 291.1 | - |
| Holm (reference) | alpha 0.10 | 0 | 0.000500, 145.5 | - |

A ratio at or below 1 would reject at that rank. The largest ranks are the no-trade series at p = 1.

Source: derived/e36/search/<cid>/daily.parquet; reports/stage_e36_briefs/work/select/P8_select36.json reports.bh_q010 and reports.bh_holm.

### 1.5 Discovery PBO (P6.3; screening.stage_e_verdict.pbo; a report, not a gate)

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

### 1.6 G5's parts and the largest month's share

| part | rule | passing alone |
|---|---|---|
| a | mean daily net > 0 in at least 9 of 13 quarters | 1 |
| b | total net > 0 and no month above 25% of the total | 0 |
| c | leave-one-month-out t >= 2.5 for each of 39 months | 0 |
| d | mean daily net > 0 in each sigma_ZL tercile | 1 |

Total net above 0 in 10 of 200. A tie for the largest month goes to the last tied month. Largest month's share of total net where the total is positive: min 0.378, median 1.861, max 21.164. Most quarters positive 9. Largest minimum leave-one-month-out t 1.001. Per configuration: W/d/D_stats.json configs.<id>.g5. Source: derived/e36/search/<cid>/daily.parquet, features/bf1ff5ecb006/_day (sigma_zl).

### 1.7 Tier A and Tier B, as select36 wrote them

Tier A: [] (empty; K1). Tier B, reading 'continue': ['E36-CT15G2200', 'E36-PF15L010E']; correlation of the second with the first -0.0024. Tier B is moot: it exists to supply the program verdict's variance and PBO on the test window, and with Tier A empty there is no test read. Passing all gates: 0. Best by SR_d, gates ignored: E36-CT15G2200 at 0.0516. Source: reports/stage_e36_briefs/work/select/P8_select36.json.

## 2. D3: the 200 real SR_d beside B5's null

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

### 2.1 The null, verified from B5_proofs.md and the files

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

### 2.2 Expected null maximum (a report, not a gate)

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

## 3. P10.5's numeric items

### (a) The funnel

Alone: {'G1': 78, 'G2': 6, 'G3': 0, 'G4': 0, 'G5': 0}. In order: {'G1': 78, 'G1..G2': 0, 'G1..G3': 0, 'G1..G4': 0, 'G1..G5': 0}. Section 1.1.

### (b) The 10 best by SR_d, with every P6.2 statistic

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

### (c) The distribution beside the null

Section 2.

### (d) The discovery PBO

0.5286. Section 1.5.

### (e) Minimum detectable net edge per trade at 80% power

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

### (f) F09 flags by construction (LT11), beside the F09 sets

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

### (g) Per family: results and the null statement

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

## 4. Other counts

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

## 5. Not done, and limits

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
