# Stage E.36 Part D4: independent recomputation of the selection (VerifyWorker-FableXHigh, 2026-11-05, branch N)

VERDICT: AGREE. Selection decision CONFIRMED: no configuration passes G1-G5; Tier A is empty (branch N, K1: no test
list, no purchase); Tier B under the "continue" reading is E36-CT15G2200 and E36-PF15L010E (rho -0.0024).

Times America/Vancouver. Work 05:11-05:30. Protocol v1.1 sha256 4c37e4b7... and readings file 3f80092a... verified
before any computation. Inputs compared: W/select/P8_select36.json (sha256 15686ec1...), W/c1/p7_2_at_N.json,
W/d/D_stats.json (sha256 8e617016..., 581,672 bytes, written 05:23:39; unchanged at 05:29), D/search/<cid>/
trades.parquet, daily.parquet, not_made.parquet, stats.json. D = /mnt/large-storage/market_data/PropExperiment/derived/e36,
W = reports/stage_e36_briefs/work.

## 0. Method and independence

Own code under W/d/verify/ (verify_sim.py, verify_select.py, compare_pipeline.py, compare_select.py,
compare_dstats.py). No pipeline search, select, label or implB code was read or imported; pipeline/cal36.py was used
for the OOF dates, the P1.4 exclusions and the grid only. My numbers (D/verify_d/<cid>/my_*.parquet, my_stats.json,
D/verify_d/my_select.json) were written at 05:19-05:21, before P8_select36.json, any stats.json or D_stats.json was
opened. Large outputs under D/verify_d/ (807 files, 15 MB, manifest D/verify_d/manifest.sha256).

Re-simulation (P3.5, P3.8; E.33 readings S03 (a), S04, S06 inherited by R-0): from fold<k>.npz p (one row per grid
minute of each fold date; the fold's dates equal P6.1 block k for all 1,200 folds) and mu_long, mu_short, EV = p @ mu;
long iff EV_long > max(EV_short, 0), short iff EV_short > max(EV_long, 0); at a grid minute with entry_ok, flat, and
fewer than 20 entries made, the chosen side's realised trade (s_made, s_net, s_entry_ns, s_exit_ns, s_flags) is taken
from the label store; next decision = first grid minute with t_ns >= exit_ns; an entry not made leaves the account flat
and is not counted; X_D = sum of nets, 0 on dates without a trade. mu check: mu_long_k and mu_short_k recomputed from
the label store (w-weighted means of n_long / n_short over row_ok rows with y = k on the P6.1 training dates: 642, 642,
642, 642, 643, 664 dates) equal the npz values exactly (max abs diff 0) for all 200 x 6 folds; my training-row counts
equal the npz meta n_train_rows for every fold (F15 fold 1: 133,554).

Tolerance: 1e-9 relative, 1e-12 absolute for floats; integers, flags, memberships and orders exactly.

## 1. Re-simulation against the pipeline's outputs (200 of 200 agree)

| group | mine | pipeline (D/search) | result |
|---|---|---|---|
| trades.parquet, 200 configurations, 190,658 trades | own trades | row for row, every column (date, i, side, net, entry_ns, exit_ns, flags, ev_long, ev_short) | AGREE 200/200 |
| daily.parquet, 796 dates (X_D, n_trades) | own series | row for row | AGREE 200/200 |
| not_made.parquet | 0 rows in every configuration | 0 rows | AGREE 200/200 |
| stats.json: moments (n, mean, sd, skew, kurtosis, sharpe), t_stat, trade_count, trades_per_date, mean_net_per_trade, hit_rate, share_dates_with_trade, per_fold sums, per_quarter and per_month sums and means, vol_terciles means and n_dates, counts | own statistics | all fields | AGREE 200/200, no "failed" flag set |

Fallback and mark counts summed over the 200 configurations: entries_not_made 0, entry_fallback_fills 0,
exit_fallback_fills 0, exit_limit_marks 0, exit_last_touch_marks 0, not_made_flag16 0, not_made_flag32 0 (mine =
pipeline = StatsCoder counts_p32).

## 2. Thresholds at N = 1038 (T_disc 796, T_test 870, V = 1/795)

| item | mine, program functions | mine, formula (NormalDist) | pipeline c1/p7_2_at_N.json | P8_select36.json | StatsCoder D_stats.json | protocol P7.2 | result |
|---|---|---|---|---|---|---|---|
| SR0 = E[max SR] discovery | 0.11582289021555615 | 0.11582289031... (diff 1.0e-10) | 0.11582289021555615 | - | 0.11582289021555615 | - | AGREE |
| G3 (DSR >= 0.95 as SR_d) | 0.17460277196285492 | diff 1.0e-10 | 0.17460277196285492 | - | 0.17460277196285492 | 0.1746 | AGREE |
| t bar 3/sqrt(870) | 0.10170952554312156 | same | 0.10170952554312156 | - | - | - | AGREE |
| DSR bar at the test | 0.1669670873964729 | diff 9.6e-11 | 0.1669670873964729 | - | - | - | AGREE |
| b_test = max of the two | 0.1669670873964729 | diff 9.6e-11 | 0.1669670873964729 | 0.1669670873964729 | 0.1669670873964729 | 0.166967 | AGREE |
| G4 (SR_d - se >= b_test) | 0.20279622691690619 | diff 9.6e-11 | 0.20279622691690619 | - | 0.20279622691690619 | 0.2028 | AGREE |
| binding max(G3, G4) | 0.20279622691690619 | same | 0.20279622691690619 | - | 0.20279622691690619 | - | AGREE |
| SR80_test | 0.19571542329743702 | diff 9.6e-11 | 0.19571542329743702 | - | 0.19571542329743702 | 0.1957 | AGREE |
| SR80 discovery | 0.2329507915179493 | diff 9.6e-11 | 0.2329507915179493 | - | 0.2329507915179493 | 0.2330 | AGREE |
| SR0 test (V 1/869) | 0.11078171244487556 | - | 0.11078171244487556 | - | - | - | AGREE |
| T_disc, T_test from the calendars | 796, 870 | - | 796, 870 | 796 | 796, 870 | 796, 870 | AGREE |
| N | 1038 | - | 1038 | 1038 | 1038 | 1038 | AGREE |

The formula column uses statistics.NormalDist; the library's Acklam inverse normal differs by about 1e-10 absolute
(9e-10 relative), inside tolerance. DSR per configuration: library and own formula agree to 1e-10 absolute on all 200.

## 3. Gates, funnel, ranking and walks

| item | mine | pipeline P8_select36.json | StatsCoder D_stats.json | result |
|---|---|---|---|---|
| funnel alone G1 / G2 / G3 / G4 / G5 | 78 / 6 / 0 / 0 / 0 | 78 / 6 / 0 / 0 / 0 | same | AGREE |
| funnel in order G1, G1..G2, G1..G3, G1..G4, G1..G5 | 78, 0, 0, 0, 0 | same | same | AGREE |
| failed configurations | 0 | 0 | 0 | AGREE |
| per configuration: G1..G5 flags, passes_all, G5 a/b/c/d flags, quarters_positive (of 13), total_net, max_month_sum, max_month_share, min_lomo_t, lomo_undefined, tercile_means (3), quarter_means (13), moments (6), t, DSR, se, sr_lower, sharpe, trade_count, trades_per_date, mean_net_per_trade, hit_rate, share_dates_with_trade, dates_with_trade, constant, defined, failed, rank, one-sided p | 200 x all | 11,068 items checked | 12,990 items checked | AGREE except the representation items in section 6 |
| passers of all gates | none | none (ranking_pass empty) | none | AGREE |
| G5 parts alone (a / b / c / d) | 1 (E36-CT30L001E, 9 of 13 quarters) / 0 / 0 / 1 (E36-PF15L010E) | - | 1 / 0 / 0 / 1 | AGREE |
| total order of the 200 (key: round(SR_d, 4) desc, trades per date, LOGIT first, set C1 P2 B3 L4, h, FH first, grid) | own order | ranking_all identical | ranking_all identical | AGREE |
| best configuration, SR_d | E36-CT15G2200, 0.05158874846296215 | same | same | AGREE |
| Tier A (walk over passers, rho <= 0.70, at most 3) | empty; nothing examined | empty, tier_a_log empty | empty | AGREE |
| Tier B reading | continue (R-L8); start position 0 | continue, start_position 0 | continue | AGREE |
| Tier B | E36-CT15G2200 (rank 1), E36-PF15L010E (rank 2); rho(1,2) = -0.002419589364681006; no fill | same, filled none | same | AGREE |
| Tier B restart-from-top variant | same two | same two | - | AGREE |
| decision | Tier A empty: no test list, no purchase (K1) | - | branch "N (Tier A empty, K1)" | CONFIRMED |
| never-trade (constant series) configurations | 15 (E36-{C,P,B,L}F{15,30,60}L001E, E36-CT15G3050, E36-BT15G3200, E36-LT15G3050) | 15, constant = true | 15 | AGREE |
| counts: SR_d > 0 / t > 0 / mean net > 0 / total net > 0 | 10 / 10 / 10 / 10 | - | 10 / 10 / 10 / 10 | AGREE |
| G1 passers: n, best mean net, best SR_d, with mean net > 0 | 78, -1.014905042567125 (E36-CF60G3200), -0.03471434992511855, 0 | - | same | AGREE |
| G2 passers (all fail G1): rank, trades | E36-CT15G2200 (1, 4), E36-PF15L010E (2, 21), E36-CT15G3200 (3, 1), E36-BT15G3050 (4, 1), E36-CT30L001E (5, 90), E36-PF15L001A (7, 34) | - | same six, same fields | AGREE |
| per-label counts (n_G1, n_G2, never-trade, SR_d > 0, pooled trades) | F15 0/2/4/6/3,424; F30 11/0/4/0/41,678; F60 36/0/4/0/59,036; T15 10/3/3/3/18,412; T30 21/1/0/1/68,108 | - | same | AGREE (min and median: section 6 (iv)) |
| pairwise correlation over the 185 non-constant series | 17,020 pairs, max 0.9999999999999863 (E36-CT15G3200, E36-BT15G3050), mean 0.14349113243309325, 395 pairs above 0.70 (2.32%) | - | same | AGREE |
| trade integrity | 190,658 trades; gross = net + 0.880 an integer tick count for all; daily sums and counts equal the series; 0 trades on dates outside the series | - | same | AGREE |
| reports (never gates): BH q 0.10 and 0.05 rejections, Holm at 0.05 and 0.10 | 0, 0, 0, 0; min p 0.07276576211899533 (E36-CT15G2200); 2 of 200 p < 0.10, 0 < 0.05 | same | same | AGREE |
| report PBO (CSCV, 8 blocks of 99 dates, 70 splits, 200 series) | 0.5285714285714286, p(winner OOS > 0) 0.15714285714285714, winner mean OOS -1504.7748571428567 | same | same | AGREE |
| report MDE (P10.5): e80 formula rows at the FH caps 17/8/4 and at h 30 with 1/2/4 trades; measured SR80 x SD(X_D) / trades a date per label (quantiles over configurations with trades and over G1 passers; count at or above) | own | - | same (all fields) | AGREE |

## 4. The 10 best by SR_d (key order; identical to the order by raw SR_d), every P6.2 statistic

Mine = pipeline stats.json = StatsCoder top10 for all fields below and for the per-fold, per-quarter and per-month
sums (in D/verify_d/my_select.json "ranking" and <cid>/my_stats.json).

| rank | config | SR_d | mean | pop. SD | skew | raw kurt | t | trades | per date | mean net | hit | dates with trade | DSR | SR_d - se | quarters > 0 | max month share | min LOMO t | tercile means 1 / 2 / 3 | G1..G5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | E36-CT15G2200 | 0.051589 | 0.13251 | 2.5686 | 22.53 | 542.19 | 1.455 | 4 | 0.0050 | 26.370 | 1.000 | 0.0038 | 2.32e-05 | 0.0358 | 2 | 0.619 | 1.001 | 0 / 0 / 0.397 | 01000 |
| 2 | E36-PF15L010E | 0.046901 | 0.15015 | 3.2014 | 7.72 | 146.86 | 1.323 | 21 | 0.0264 | 5.691 | 0.619 | 0.0163 | 0.01093 | 0.0168 | 5 | 0.378 | 0.950 | 0.087 / 0.087 / 0.276 | 01000 |
| 3 | E36-CT15G3200 | 0.035466 | 0.01271 | 0.3585 | 28.16 | 794.00 | 1.001 | 1 | 0.0013 | 10.120 | 1.000 | 0.0013 | 3.01e-06 | 0.0177 | 1 | 1.000 | 1.001 | 0 / 0 / 0.038 | 01000 |
| 4 | E36-BT15G3050 | 0.035466 | 0.03030 | 0.8544 | 28.16 | 794.00 | 1.001 | 1 | 0.0013 | 24.120 | 1.000 | 0.0013 | 3.01e-06 | 0.0177 | 1 | 1.000 | 1.001 | 0 / 0 / 0.091 | 01000 |
| 5 | E36-CT30L001E | 0.026326 | 0.20829 | 7.9121 | 4.42 | 71.01 | 0.743 | 90 | 0.1131 | 1.842 | 0.556 | 0.0590 | 0.00383 | -0.0072 | 9 | 0.706 | 0.237 | -0.008 / 0.145 / 0.486 | 01000 |
| 6 | E36-BF15L100E | 0.005089 | 0.02141 | 4.2066 | 14.36 | 326.33 | 0.144 | 42 | 0.0528 | 0.406 | 0.381 | 0.0314 | 0.00060 | -0.0291 | 3 | 5.465 | -1.035 | -0.376 / -0.026 / 0.464 | 00000 |
| 7 | E36-PF15L001A | 0.004817 | 0.02774 | 5.7588 | -2.90 | 116.46 | 0.136 | 34 | 0.0427 | 0.649 | 0.529 | 0.0276 | 0.00094 | -0.0309 | 6 | 2.723 | -0.252 | 0.207 / -0.043 / -0.080 | 01000 |
| 8 | E36-PF15L100E | 0.002935 | 0.01854 | 6.3172 | -5.34 | 138.85 | 0.083 | 48 | 0.0603 | 0.307 | 0.521 | 0.0364 | 0.00079 | -0.0328 | 5 | 4.352 | -0.289 | 0.025 / 0.109 / -0.077 | 00000 |
| 9 | E36-BF15L010E | 0.001399 | 0.00553 | 3.9523 | 12.90 | 430.49 | 0.039 | 20 | 0.0251 | 0.220 | 0.300 | 0.0101 | 0.00057 | -0.0338 | 1 | 21.164 | -1.448 | -0.215 / 0 / 0.231 | 00000 |
| 10 | E36-PF15G3200 | 0.001390 | 0.00528 | 3.7958 | 6.42 | 135.00 | 0.039 | 60 | 0.0754 | 0.070 | 0.467 | 0.0754 | 0.00060 | -0.0339 | 3 | 6.724 | -0.261 | -0.056 / -0.225 / 0.295 | 00000 |

Ranks 3 and 4 tie on round(SR_d, 4) = 0.0355 and on trades per date; LGBM both; set C (index 1) before B (3).

## 5. Configurations within 10% of a gate threshold

Definition used: |value - threshold| <= 10% of the threshold (G1 count 796 and share 0.5, G2 0.50, G3 DSR 0.95, G4
SR_d - se against b_test 0.166967, G5 (b) 25%, G5 (c) 2.5); G5 (a) count within 1 of 9; G5 (d) |tercile mean| <= 0.1
tick. Full list: D/verify_d/my_select.json "near_threshold" (136 rows).

- G1 trade count (716.4..875.6): 7 configurations: E36-CF30L001A 744, E36-CT30G3050 761, E36-BF30L010A 828,
  E36-BF30L100A 855, E36-BF30L100E 816, E36-BT30G3050 785, E36-PF30L001A 759.
- G1 share of dates with a trade (0.45..0.55): 13: E36-LF30L010E 0.5289, E36-LT30G3050 0.4761, E36-CF30L010A 0.5402,
  E36-CF30L100E 0.5364, E36-BF30L010A 0.4623, E36-BF30L100A 0.4799, E36-BF30L100E 0.4560, E36-PF30L001A 0.4623,
  E36-PF30L010A 0.5251, E36-PF30L100A 0.5377, E36-PF30L100E 0.5188, E36-PT30G2200 0.4837, E36-PT30G3050 0.4573.
- G2 (0.45..0.55): none. Nearest miss E36-BF15L100E 0.4057 (fails G1 as well, 42 trades). Among the 78 G1 passers the
  best mean net is -1.0149 (E36-CF60G3200), 1.51 ticks below the bar.
- G3 (DSR 0.855..1.0): none. Highest DSR 0.01093 (E36-PF15L010E).
- G4 (SR_d - se within 0.150..0.184): none. Highest 0.0358 (E36-CT15G2200).
- G5 (a) 8..10 of 13 quarters: 1 (E36-CT30L001E, 9; passes (a)). (b) max month share 0.225..0.275 with total > 0:
  none; the smallest share among the 10 with total > 0 is 0.378 (E36-PF15L010E). (c) min LOMO t within 2.25..2.75:
  none; the highest 1.0006 (E36-CT15G2200). (d) 115 tercile means within 0.1 tick of 0 (40 / 42 / 33 in terciles
  1 / 2 / 3), nearly all from configurations with few trades; the one configuration with all three terciles > 0 is
  E36-PF15L010E.

No configuration is within 10% of G2, G3 or G4, so no rounding or tolerance question can change the decision.

## 6. Every difference found (none changes a gate, a rank, a tier or the decision)

(i) P8_select36.json, configs[*].se and sr_lower, 15 configurations (the constant series listed in section 3):
the pipeline writes null; mine (from moments() on an sd-0 series: skew 0, kurtosis 3) is se = sqrt(1/795) =
0.03546634510659543 and sr_lower = -0.03546634510659543. D_stats.json writes null for the same 15. Representation of
an undefined quantity on a no-trade series; G4 is false under both (0 - 0.0355 < 0.166967). 30 of the 32 items
differing against P8_select36.json.

(ii) P8_select36.json, reports.reference_thresholds.test_holm_K9 rows "2" and "3" (report only, "never a gate"): the
file holds 2.772921294608662 and 2.902353478942126 = z(1 - 0.05/18) and z(1 - 0.05/27); my Holm step-down reading
alpha/(K - j + 1) gives 2.4977 and 2.4500. Row "1" (2.539184813651313 = z(1 - 0.05/9)) agrees. The file's values are
the frozen E.33 figures that SearchCoder-5 names ("the test's Holm 2.539 / 2.773 / 2.902 (unchanged)"), so the pipeline
reproduces its declared constants; the two readings of "step j" differ. For the lead's note; nothing in P8 uses them.

(iii) D_stats.json, configs[*].g5.max_month, 20 configurations: a tie label. For each the two months carry the identical
per-month net (checked, 20 of 20): the 15 constant series tie at 0 over all 39 months (mine "2020-12", the StatsCoder's
"2024-02"); E36-BT15G2200 "2020-12" vs "2023-09", E36-CT15L001E "2020-12" vs "2024-01", E36-CF15G3050 and
E36-LT15G3200 "2020-12" vs "2024-02" (ties at a maximum of 0); E36-PF15L010E "2023-08" vs "2024-02" (both 45.12).
max_month_sum and max_month_share agree for all 200.

(iv) D_stats.json, counts.per_label.{F15, F30, F60, T15}.trades_min and trades_median: the StatsCoder's figures are
over configurations with at least one trade (F15 16 / 65.5, F30 96 / 1036.5, F60 1145 / 1650.5, T15 1 / 276); mine
over all 40 of the label (0 / 53.0, 0 / 955.5, 0 / 1609.0, 0 / 200.0). Restricted to configurations with trades my
values equal the StatsCoder's exactly; T30 (no never-trade configuration) and every trades_max and trades_pooled
agree. A population choice in a report count, not a selection number.

## 7. Not verified (outside the brief's scope)

D_stats.json blocks null (the B5 synthetic seeds), real_distribution, families / k6, lt11, boot_reference per
configuration, and the per_config_full.json file under D/stats_d/. The per-configuration reported_only block
(rho of EV and net, top-decile mean, mid-sign hit rate) in stats.json and D_stats top10 was not recomputed (P6.2
reported only, never used by P8).

## 8. Files

- Code: W/d/verify/verify_sim.py, verify_select.py, compare_pipeline.py, compare_select.py, compare_dstats.py.
- Own numbers: D/verify_d/<cid>/my_trades.parquet, my_daily.parquet, my_not_made.parquet, my_stats.json (200
  folders); D/verify_d/my_select.json (thresholds, gates, funnel, ranking, walks, near-threshold list, reports);
  D/verify_d/mu_check.json; D/verify_d/sim_summary.json; D/verify_d/sim.log.
- Comparisons: D/verify_d/compare_pipeline.json, compare_select.json, compare_dstats.json.
- Manifest: D/verify_d/manifest.sha256 (807 files).
- Progress: W/d/VerifyWorker_progress.md.
