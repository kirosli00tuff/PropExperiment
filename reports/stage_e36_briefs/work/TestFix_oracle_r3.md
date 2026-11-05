# Oracle hand values changed by R-S8-2 (seed 3602, tag _r3, 2023-03-20; times CT)

Rule change: a trade set counted at its batch end's ts_recv (before R-S5-A3) -> counted at c_S = max(test point, closing record) (R-S5-A3 (ii)).
Result: 800 cells checked, 0 mismatches (before: 12, all below). Superseded file: D/b4/synth/3602/superseded/plants_features_r3_before_oracle_fix.json.
Only F10_10 hand values changed, each in A and B cells alike (12 cells, 6 minutes). F10_11's raw counts equal under both rules at these minutes.
sbar15 34.0881 (A and B equal). Source: the F10_count_times key the oracle now writes into plants_features_r3.json.

| minute | i | old raw sw | new raw sw | old hand | new hand | A, B | reason: the buy sweep whose batch end and c_S lie across a window edge |
|---|---|---|---|---|---|---|---|
| 11:05 | 150 | 45 | 44 | 1.320108462966 | 1.290772719344 | equal | batch end 11:04:59.0 <= t, c_S 11:05:01.0 > t: not yet counted at t |
| 11:10 | 155 | 45 | 46 | 1.320108462966 | 1.349444206587 | equal | batch end 10:54:59.0 <= lo = 10:55, c_S 10:55:01.0 > lo: still in the window |
| 11:15 | 160 | 45 | 44 | 1.320108462966 | 1.290772719344 | equal | batch end 11:14:59.0 <= t, c_S 11:15:01.0 > t: not yet counted at t |
| 11:18 | 163 | 45 | 46 | 1.320108462966 | 1.349444206587 | equal | batch end 11:02:59.0 <= lo = 11:03, c_S 11:03:01.0 > lo: still in the window |
| 11:19 | 164 | 45 | 44 | 1.320108462966 | 1.290772719344 | equal | batch end 11:18:59.0 <= t, c_S 11:19:01.0 > t: not yet counted at t |
| 11:20 | 165 | 45 | 46 | 1.320108462966 | 1.349444206587 | equal | batch end 11:04:59.0 <= lo = 11:05, c_S 11:05:01.0 > lo: still in the window |

The oracle imports no builder (test_oracle_feat36.py, test_oracle_imports_no_builder); its count logic has 6 hand tests there. `_release_map` still
imports the calendar modules cal36 and labB36_cal, as before this change (calendars, not builders).
