# FullCompare r3full (R-S8-4), counts only

Worker run 2026-11-04, America local per `date` (MST): start 15:09:27, end 15:10:18 (50.7 s). Log: lead_s7/full_compare_r3full.log (rc=0). Harness output: b3_runs/r3full.md, D/b3/r3full_summary.json, D/b3/r3full_feature_mismatches.parquet.

Command (run via a wrapper script, nice -n 10): `uv run python reports/stage_e36_briefs/work/pipeline/tests_b3/compare_b3.py --run r3full --families features,day --dates <796 dates> --day-dates common --a-features D/features/b6c0249d60c7 --b-features D/implB/features/d9190daf0083`, D = /mnt/large-storage/market_data/PropExperiment/derived/e36.

Deviations from the brief: (1) --dates does not accept "all" (compare_b3.py:608-611 takes "b3" or a comma list). The _day folder holds 816 names, but the feature trees hold 796 parquet files each (identical name sets in A and B, 2020-12-30..2024-02-29), and the features compare opens one parquet per date; I passed the 796 feature-file dates. The _day family used --day-dates common: 816 dates (A 816, B 816). (2) The 9 FD2 dates: lines 439-448 of B3_agreement.md name 3 (line 448: 2020-12-24, 2021-07-06, 2022-11-25); the 6 others sit in the table at lines 432-437. I report all 9.

## Totals
- Feature dates 796; rows joined 209,348; columns compared 46 (date, t_ns, and 43 feature columns, plus the row index i); feature cells compared 209,348 x 43 = 9,001,964 (NaN cells A 0, B 0).
- Cells disagreeing beyond G7: 2,588 (rows with any mismatch 164). Dates with any disagreement: 8.
- Inexact within G7 (not a difference): shown per column in b3_runs/r3full.md lines 14-60.
- _day: 816 dates x 6 keys (sigma_zl, sigma_zs, sigma_zm, l13, fronts, segment) = 4,896 keys compared; differing 0; segment partition equal: True.
- compare_b3.py's own conclusion lines: "features: rows 209348 rows_with_mismatch 164 cells_disagree 2588 nan A 0 B 0" and "day: dates 816 fields not agreeing 0 partition_equal True". Code on disk unchanged for both trees (A b6c0249d60c7, B d9190daf0083).

## Disagreeing cells per date (all 8 are FD2 dates)
| date | rows | cells |
|---|---|---|
| 2021-07-06 | 1 | 2 |
| 2021-11-26 | 53 | 980 |
| 2022-07-05 | 1 | 1 |
| 2022-11-25 | 53 | 670 |
| 2023-07-05 | 1 | 2 |
| 2023-11-24 | 53 | 930 |
| 2023-12-26 | 1 | 1 |
| 2024-01-02 | 1 | 2 |
Non-FD2 dates in the feature trees: 788, disagreeing cells 0.

## Disagreeing cells per column and date
Columns with any disagreement: C_11 (107), C_12 (102), L1_1..L1_8 (156, 156, 103, 164, 156, 156, 153, 156), L2_1..L2_9 (153, 153, 153, 102, 153, 153, 104, 104, 104). All other columns 0.
Per date x column (cells): the 5 "single-row" dates 2021-07-06, 2022-07-05, 2023-07-05, 2023-12-26, 2024-01-02 differ only in L1_4 (1 each) and, on 2021-07-06, 2023-07-05 and 2024-01-02, C_11 (1 each).
The 3 "53-row" dates 2021-11-26, 2022-11-25, 2023-11-24:
| column | 2021-11-26 | 2022-11-25 | 2023-11-24 |
|---|---|---|---|
| C_11 | 52 | 0 | 52 |
| C_12 | 51 | 0 | 51 |
| L1_1 | 52 | 52 | 52 |
| L1_2 | 52 | 52 | 52 |
| L1_3 | 51 | 0 | 52 |
| L1_4 | 53 | 53 | 53 |
| L1_5 | 52 | 52 | 52 |
| L1_6 | 52 | 52 | 52 |
| L1_7 | 51 | 51 | 51 |
| L1_8 | 52 | 52 | 52 |
| L2_1 | 51 | 51 | 51 |
| L2_2 | 51 | 51 | 51 |
| L2_3 | 51 | 51 | 51 |
| L2_4 | 51 | 51 | 0 |
| L2_5 | 51 | 51 | 51 |
| L2_6 | 51 | 51 | 51 |
| L2_7 | 52 | 0 | 52 |
| L2_8 | 52 | 0 | 52 |
| L2_9 | 52 | 0 | 52 |

## FD2 dates in the trees
- B3_agreement.md line 448 names 3 dates (2020-12-24, 2021-07-06, 2022-11-25); table lines 432-437 name 6 (2021-11-26, 2022-07-05, 2023-07-05, 2023-11-24, 2023-12-26, 2024-01-02). 9 in all.
- In the feature trees (796 dates): 8 (2020-12-24 is not: the features start 2020-12-30). In _day (816): all 9.
- Features on the 8 FD2 dates present: rows with a mismatch 164 (1 + 53 + 1 + 53 + 1 + 53 + 1 + 1), cells disagreeing 2,588. Features on the other 788 dates: 0.
- _day on all 9 FD2 dates: 0 differing keys (2020-12-24 sigma_zl both null; the other 8 agree or both null).
