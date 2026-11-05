# B3 agreement (Stage E.36): pipeline A against implementation B on the 20 B3 dates

TestCoder-OpusXHigh, 2026-10-29 (times PDT from `date`). Script reports/stage_e36_briefs/work/pipeline/tests_b3/compare_b3.py
(tests: tests_b3/test_compare_b3.py, 12 passed, planted mismatches caught). Dates: reports/stage_e36_briefs/b3_dates.json,
the rule of R-B3-1 re-derived from cal36.oof_dates() and equal. RULES36 rule 4: labels are reported as agreement counts
and mismatch locations only; feature values may be shown. Per-run outputs: work/b3_runs/<run>.md and .log;
DERIVED/b3/<run>_summary.json, <run>_label_locations.parquet (locations only), <run>_feature_mismatches.parquet.

Tolerances: integer fields, booleans and classes exactly; nets, weights and mid_move within G7's numeric rule
(READING TestCoder-1; every non-bit-equal agreement is counted as "inexact", and labels have 0); the 43 feature columns
within G7 (|a - b| <= max(1e-9 max(|a|, |b|), 1e-12)); day statistics within G7 or exactly (fronts, segment, n_dates).

## Runs

| run | time (PDT) | compared | code sha12 (A / B), code files on disk = manifest | result |
|---|---|---|---|---|
| r1 | 19:32:01 | labels F15, F30, F60 and _excl | labels 04a866e75225 (8/8) / 2f79e9945403 (5/5) | 0 disagreeing cells in 20/20 columns x 3 labels (14,580 rows); _excl 26 mapped fields agree on 60/60 (label, date) |
| r2 | 19:54:03, re-run 20:05:12 with the code-file check of A's feature manifest (same counts) | labels F15..T30, _excl, features, day statistics | labels as r1; features 2dd55ec363f4 (2/2: feature_code) / ff998a905347 (7/7) | labels 0 disagreeing cells (24,800 rows, 5 labels x 20 columns; 0 inexact); _excl 0; day statistics 20/20 dates agree in all 6 fields; features 89 disagreeing cells, all in F10_8 |

Superseded trees not compared (lead's note): features A ab6510742133, 8262ba0a77e4; B 538af54ecda7; labels B 82ea8abdd64c.
A's TB labels used sigma from features/8262ba0a77e4 (the lead checked its sigma triples bit-equal to 2dd55ec363f4 on
the 20 dates); B's from implB/features/ff998a905347. r2's day table shows sigma_zl, sigma_zs and sigma_zm of A
2dd55ec363f4 and B ff998a905347 agree on 20/20 dates.

Coverage of these 20 dates (counts from A's _excl files, equal in B's by the _excl comparison): no P1.4-excluded date;
rows removed by r3 (releases: 192 F15, 252 F30, 372 F60 minutes, the same for T15/T30 at h 15/30) and r5 limit
proximity (381 F15, 355 F30, 325 F60); no entry or exit fallback, no entry not made, no limit or last-touch mark, no
bad, one-sided or locked book update inside a label span (LabelCoder's 08:35:00-13:13:02 count). So B3 on real data does
not exercise the fallback, not-made, excluded-date and bad-book paths; the LT4 tapes (tests_b4/test_lt4_clock36.py,
both implementations) and the synthetic run (SynthTestCoder) cover those.

## Disagreements and traced causes (r2): F10_8 only, 89 cells

All 89 cells are F10_8 (QIbar5, the mean of QI1s at the 300 one-second marks t - 299 s .. t). The other 42 feature
columns agree in 5,260/5,260 cells (12 of them with non-bit-equal agreements inside G7: C_4, L1_1-L1_4, L1_6, L1_8,
L2_7-L2_9, F10_8, F10_12, summation-order differences). A second-level trace with both implementations' own code
(tests_b3/trace_qi_seconds.py, log b3_runs/r2_trace_qi_seconds.log: QI1s at 13,260 one-second marks, 33 differ) and a
model of the two readings (tests_b3/trace_f10_8.py, log b3_runs/r2_trace_f10_8.log) give two causes; every one of the
89 cells is explained (19 + 14 runs x 5 = 89).

### Cause 1: 70 cells (14 runs of 5 consecutive minutes, each run = one one-second mark inside its five windows)

- Where: 2021-08-04 i 98-102 (mark 10:12:04), 2021-08-12 190-194 (11:44:36), 2021-11-11 26-30 (09:00:08) and 40-44
  (09:14:37), 2022-03-25 47-51 (09:21:56), 2022-04-25 103-107 (10:17:52), 2022-05-12 53-57 (09:27:50), 2022-10-21
  100-104 (10:14:48), 2023-06-07 142-146 (10:56:22), 2023-07-06 179-183 (11:33:29) and 242-246 (12:36:04), 2023-09-01
  10-14 (08:44:48), 2023-09-07 126-130 (10:40:01) and 201-205 (11:55:08). At each mark two or more book updates share
  one ts_recv inside the seasoning second (example removed: market data). Modelled readings differ at exactly these 14 marks (14/14).
- Protocol: v1.1 P4 F10.7 (line 433): "[quote removed: 18 words]"; 0.3 (lines 77-86): "[quote removed: 20 words]"; "'As of u' is the last good-or-bad book update with ts_recv <= u".
- A: every book update is a state, several may share a ts_recv (READING FeatureCoder-4 (i)): feat36.py:227-235
  (SideQI.update appends every update), feat36.py:237-247 (SideQI.value: min over the kept states), fed per F_LAST
  update at feat36.py:490.
- B: only the last update at each distinct ts_recv (READING FeatureCoder2-7, after E33:R-L11): bookB36.py:366-372
  (AsOfStates.of keeps the last update per ts_recv), used for F10.7's minimum and change detection in bookB36.py:395-449.
- Which side the text supports: A. F10.7 names "the book states with ts_recv in [t_c, t]", a set of book updates (0.3
  defines a state per F_LAST record), beside "the state as of t_c" for the one as-of value; it is not an interval of
  the as-of function. E33:R-L11 ruled F4.6's "max and min of M_ZM over [08:30, t]" (an interval of the as-of function)
  and F4 is absent from this program (INTERFACE36 0 (b)). B's reason (an update followed by another at the same
  ts_recv is never the state as of any instant) is R-L11's reason. The lead rules.

### Cause 2: 19 cells (i = 0 on 19 of 20 dates; not on 2023-09-07)

- Where: F10_8 at i = 0 (08:35:00), whose marks are 08:30:01 .. 08:35:00. Exactly one mark differs on each of those
  dates: 08:30:01, where A gives a value and B marks QI1s invalid (trace: "A NaN 0, B invalid 1" on each date). The
  second (08:30:00, 08:30:01] holds 137-321 updates after the 07:45-08:30 pause, and the state as of t - 1 s = 08:30:00
  is a pause state.
- Protocol: P4 F10.7 (line 433) (seasoning 1.000 s; "a change from an undefined bid_1 counts as an increase"), F10.8
  (line 434: "[quote removed: 17 words]"), the F10 preamble
  (line 428: "windows of k minutes run on ZL's open-time axis"), 0.3 (the pause is skipped time). The text does not say
  how the seasoning second treats a state from skipped time. E33:R-B3-FD3a (E.33 readings lines 71-77) excluded the
  skipped-time predecessor from OFI terms while keeping the windows valid.
- A: each side resets to a virtual undefined state at the start of every open interval (READING FeatureCoder-4 (iv)):
  feat36.py:575-579 (_qi_reset at the interval start lo), feat36.py:222-225 (SideQI.reset), applied at feat36.py:487-488
  and 591-592; QI1s valid when M_ZL at the instant is defined (READING FeatureCoder-4 (v), E33:FA-9): feat36.py:595.
- B: QI1s invalid when any state from the one as of t - 1 s to the one as of t lies in closed time, or none exists as of
  t - 1 s (READING FeatureCoder2-8): bookB36.py:418-424.
- Which side the text supports: neither by its words; the literal text would use the 08:30:00 pause state as "the state
  as of t_c", which both readings refuse. A keeps the mark and imputes an undefined state at 08:30:00 (the first open
  update then counts as a change from undefined); B drops the mark (F10.8: "invalid marks skipped"). FD3a's choice
  (exclude the skipped-time state, keep the window) is closer to A's structure; B is the one that adds no imputed state.
  One mark of 300 in one feature at one decision minute a date. The lead rules.

## The lead's other pointers (traced; no disagreement on the 20 dates)

- FeatureCoder-2 vs FeatureCoder2-16 (a one-sided or bad pair in OFI F10.1-F10.3 and CR5 F10.9: A makes the window
  invalid, B adds 0 and keeps it valid): F10_1-F10_3 and F10_9 agree in 5,260/5,260 cells, so no such pair falls in
  an open-time window of these dates. Latent difference confirmed on FeatureCoder's own one-sided stream
  (tests_b3/latent_f10_9_probe.py; test_feat36.py:697-705): F10_9 at i = 30 A invalid, B -1.0; at i = 32 both -1.0.
  Protocol: P4 F10.1-F10.3 (line 431) "a pair with a one-sided or bad state contributes 0 and is counted"; F10.9 (line
  435) "[quote removed: 16 words]". A: FeatureCoder-2 (b)
  (readings lines 31-40, citing M1 section 2.3 (a) and E33:R-B3-FD3b); B: FeatureCoder2-16 (the ZL text states the
  rule in full, INTERFACE36 0 (a)). Which side the text supports: B (the words "contributes 0"; A's reading rests on M1
  and E.33's ruling on E.32's different text). It will matter on dates with one-sided or bad open-time states.
- FeatureCoder2-3 (a stale ZS or ZM root at a window sample point makes that sample undefined; FeatureCoder2's note:
  878 cells on the 20 dates hinge on it): all 17 F09 columns agree within G7 on 5,260/5,260 rows, so A treats those
  sample points the same way (A cites E33:FA-5, every sample point defined). No disagreement to trace.
- LabelCoder2-6 (a TB span ending at the vertical counts h + 1 one-minute intervals in the P3.7 weights): w agrees in
  every joined TB row (T15 5,260, T30 4,960 rows; 0 inexact), so A counts the same. The text (E.32 P3.7 lines 348-352,
  "intersects m by more than one second") gives h + 1 for a span [t, t + h + 2 s]; both follow it.

## Pending

The B3 runs above use the B3-date trees. After the lead's rulings on causes 1 and 2, any changed builder gets a new
code sha and the comparison is re-run (r3) on the new trees.

## Run r2 tables (from work/b3_runs/r2.md)

### Labels: agree / disagree cells per column (sum over dates)

Tolerance: integer fields, booleans and y exactly; n_long, n_short, <side>_net, w, mid_move within G7 (READING TestCoder-1); `(k inexact)` = agreements within the tolerance that are not bit-equal.

| column | F15 | F30 | F60 | T15 | T30 |
|---|---|---|---|---|---|
| __row__ | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| t_ns | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| entry_ok | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| row_ok | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| y | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| n_long | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| n_short | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| w | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| span_end_ns | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| long_made | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| long_net | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| long_entry_ns | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| long_exit_ns | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| long_flags | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| short_made | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| short_net | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| short_entry_ns | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| short_exit_ns | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| short_flags | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| mid_move | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |
| rows joined / rows with any mismatch | 5260 / 0 | 4960 / 0 | 4360 / 0 | 5260 / 0 | 4960 / 0 |

### Labels: per date (rows with any mismatch / disagreeing cells [rows joined])

| date | F15 | F30 | F60 | T15 | T30 |
|---|---|---|---|---|---|
| 2021-08-04 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2021-08-12 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2021-08-16 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2021-09-22 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2021-11-11 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2021-12-08 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2022-01-28 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2022-03-25 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2022-04-25 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2022-05-12 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2022-07-19 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2022-10-10 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2022-10-21 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2023-06-07 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2023-07-06 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2023-09-01 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2023-09-07 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2023-12-21 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2024-01-16 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |
| 2024-01-22 | 0 / 0 [263] | 0 / 0 [248] | 0 / 0 [218] | 0 / 0 [263] | 0 / 0 [248] |

### _excl count files: per mapped field, (label, date) pairs agreeing / disagreeing (no values)

| field | agree | disagree | absent on a side |
|---|---|---|---|
| grid_minutes | 100 | 0 | 0 |
| entry_minutes | 100 | 0 | 0 |
| rows_kept | 100 | 0 | 0 |
| excluded_date | 100 | 0 | 0 |
| exclusion_reasons | 100 | 0 | 0 |
| front_iid | 100 | 0 | 0 |
| first_entry_r4_vs_p14 | 100 | 0 | 0 |
| first_entry_r1_open | 100 | 0 | 0 |
| first_entry_r2_close | 100 | 0 | 0 |
| first_entry_r3_release | 100 | 0 | 0 |
| first_entry_book_at_t | 100 | 0 | 0 |
| first_entry_r5_limit | 100 | 0 | 0 |
| long_entry_fallback | 100 | 0 | 0 |
| long_entry_not_made | 100 | 0 | 0 |
| long_exit_fallback | 100 | 0 | 0 |
| long_exit_last_touch_mark | 100 | 0 | 0 |
| long_exit_limit_mark | 100 | 0 | 0 |
| long_tb_entry_not_made | 100 | 0 | 0 |
| short_entry_fallback | 100 | 0 | 0 |
| short_entry_not_made | 100 | 0 | 0 |
| short_exit_fallback | 100 | 0 | 0 |
| short_exit_last_touch_mark | 100 | 0 | 0 |
| short_exit_limit_mark | 100 | 0 | 0 |
| short_tb_entry_not_made | 100 | 0 | 0 |
| long_made | 100 | 0 | 0 |
| short_made | 100 | 0 | 0 |

### Features: agree / disagree cells per column (sum over dates; G7)

Rows joined 5260; rows with any mismatch 89; NaN cells A 0, B 0.

| column | agree | disagree | inexact (within G7) |
|---|---|---|---|
| __row__ | 5260 | 0 | 0 |
| date | 5260 | 0 | 0 |
| t_ns | 5260 | 0 | 0 |
| C_1 | 5260 | 0 | 0 |
| C_2 | 5260 | 0 | 0 |
| C_3 | 5260 | 0 | 0 |
| C_4 | 5260 | 0 | 256 |
| C_5 | 5260 | 0 | 0 |
| C_6 | 5260 | 0 | 0 |
| C_7 | 5260 | 0 | 0 |
| C_8 | 5260 | 0 | 0 |
| C_9 | 5260 | 0 | 0 |
| C_10 | 5260 | 0 | 0 |
| C_11 | 5260 | 0 | 0 |
| C_12 | 5260 | 0 | 0 |
| C_13 | 5260 | 0 | 0 |
| C_15 | 5260 | 0 | 0 |
| L1_1 | 5260 | 0 | 3874 |
| L1_2 | 5260 | 0 | 3007 |
| L1_3 | 5260 | 0 | 4933 |
| L1_4 | 5260 | 0 | 4076 |
| L1_5 | 5260 | 0 | 0 |
| L1_6 | 5260 | 0 | 3677 |
| L1_7 | 5260 | 0 | 0 |
| L1_8 | 5260 | 0 | 3682 |
| L2_1 | 5260 | 0 | 0 |
| L2_2 | 5260 | 0 | 0 |
| L2_3 | 5260 | 0 | 0 |
| L2_4 | 5260 | 0 | 0 |
| L2_5 | 5260 | 0 | 0 |
| L2_6 | 5260 | 0 | 0 |
| L2_7 | 5260 | 0 | 1194 |
| L2_8 | 5260 | 0 | 1321 |
| L2_9 | 5260 | 0 | 1368 |
| F10_1 | 5260 | 0 | 0 |
| F10_2 | 5260 | 0 | 0 |
| F10_3 | 5260 | 0 | 0 |
| F10_4 | 5260 | 0 | 0 |
| F10_5 | 5260 | 0 | 0 |
| F10_6 | 5260 | 0 | 0 |
| F10_7 | 5260 | 0 | 0 |
| F10_8 | 5171 | 89 | 3070 |
| F10_9 | 5260 | 0 | 0 |
| F10_10 | 5260 | 0 | 0 |
| F10_11 | 5260 | 0 | 0 |
| F10_12 | 5260 | 0 | 4176 |

| date | rows joined | rows with any mismatch | disagreeing cells |
|---|---|---|---|
| 2021-08-04 | 263 | 6 | 6 |
| 2021-08-12 | 263 | 6 | 6 |
| 2021-08-16 | 263 | 1 | 1 |
| 2021-09-22 | 263 | 1 | 1 |
| 2021-11-11 | 263 | 11 | 11 |
| 2021-12-08 | 263 | 1 | 1 |
| 2022-01-28 | 263 | 1 | 1 |
| 2022-03-25 | 263 | 6 | 6 |
| 2022-04-25 | 263 | 6 | 6 |
| 2022-05-12 | 263 | 6 | 6 |
| 2022-07-19 | 263 | 1 | 1 |
| 2022-10-10 | 263 | 1 | 1 |
| 2022-10-21 | 263 | 6 | 6 |
| 2023-06-07 | 263 | 6 | 6 |
| 2023-07-06 | 263 | 11 | 11 |
| 2023-09-01 | 263 | 6 | 6 |
| 2023-09-07 | 263 | 10 | 10 |
| 2023-12-21 | 263 | 1 | 1 |
| 2024-01-16 | 263 | 1 | 1 |
| 2024-01-22 | 263 | 1 | 1 |

First 89 of 89 feature mismatches (date, i, column, A, B):

[rows removed]

### Day statistics (_day/<D>.json; feature-layer values may be shown)

Segment partition over the 20 compared dates: equal.

| date | sigma_zl | sigma_zs | sigma_zm | l13 | fronts | segment | sigma_zl A / B |
|---|---|---|---|---|---|---|---|
| [rows removed] |

## Run r3

B3Check-OpusXHigh, lead session 7, 2026-11-04 (times MST from `date`). Briefs brief_B3Check.md and brief_B3Check_s7_restart.md.

Trees: A features b6c0249d60c7 (B3 dates only: a detached full build of the same sha is filling the other dates), B features eee7b1119e28, A labels 04a866e75225, B labels 2f79e9945403; code files on disk equal each manifest (A 2/2, B 7/7, labels 8/8, 5/5). The label trees predate the feature fixes: the sigma triples they read (A features/8262ba0a77e4, B implB/features/ff998a905347) are bit-equal to the final trees' on 60/60 cells each. Rulings read: R-B3, R-S3-E06, Fix-round R-S5-*, Session 7 R-S7-*.

### Result on the 20 B3 dates: 0 disagreements

| family | compared | outside tolerance | not bit-equal |
|---|---|---|---|
| labels F15 | 5260 rows x 20 columns | 0 | 0 |
| labels F30 | 4960 rows x 20 columns | 0 | 0 |
| labels F60 | 4360 rows x 20 columns | 0 | 0 |
| labels T15 | 5260 rows x 20 columns | 0 | 0 |
| labels T30 | 4960 rows x 20 columns | 0 | 0 |
| features | 5260 rows x 43 columns, date, t_ns | 0 (NaN cells A 0, B 0) | see below |
| _excl | 26 mapped fields x 100 (label, date) pairs | 0 | n/a |
| _day, compare_b3 fields | 20 dates x sigma_zl, sigma_zs, sigma_zm, l13, fronts, segment | 0; segment partition equal | n/a |
| _day, every shared key (B3Check_scratch/day_keys.py, day_keys.out) | 22 flat keys x 20 dates, refs.obar.<k> mapped to B's refs.obar<k> | 0 | refs.lam_med on 12 dates |

Labels: every column of every label bit-equal (values never printed; RULES36 rule 4). Features: 31 of 43 columns bit-equal, F10_10 and F10_11 among them. The 12 not bit-equal, all inside G7 (cells within tolerance but not bit-equal, of 5,260): C_4 256, L1_1 3874, L1_2 3007, L1_3 4933, L1_4 4076, L1_6 3677, L1_8 3682, L2_7 1194, L2_8 1321, L2_9 1368, F10_8 3119, F10_12 4176. The same 12 columns as r2 (summation order). Keys on one side only: A n_history; B code_sha12, counts, excluded, exclusion_reasons, f10_counts, invalid_rows, oof (A keeps its stream counts in _p1/<D>.DONE). Per-column and per-date tables: work/b3_runs/r3.md (197 lines); locations DERIVED/b3/r3_label_locations.parquet and r3_feature_mismatches.parquet (0 rows each).

r2's 89 F10_8 cells are gone (R-B3-F1, R-B3-F2). Coverage limit as in r1-r2: the 20 dates hold no P1.4-excluded date and no date on an FD2 axis.

### The stream counts on the 319 pass-1 dates: every gap is a definition, none a real difference

Set-by-set re-stream through each implementation's own code (B3Check_scratch/sets_319.py; A: feat36._eval_set wrapped in the process to log its verdict; B: bookB36.sweeps; nothing written under derived/). The record streams are identical on 319/319 dates. Several sets can share a test point, so sets are compared as multisets of (test point, count time, later-mark flag, buy, sell).

| count | A | B | gap | what it is |
|---|---|---|---|---|
| sets in the stream | 5,997,285 | 5,997,285 | 0 | equal on 319/319 dates |
| tested | 5,971,792 (sets_tested) | 5,996,582 (sw_sets_tested) | 24,790 | definition, two parts: A counts at the test point, so its figure holds its 49 unclosed sets, B leaves its 50 out (A's closed sets 5,971,743); B's axis on the 6 FD2 dates also holds the previous trade date's overnight session, A's does not, so 24,839 sets are tested in B and not evaluated in A: 5,971,743 + 24,839 = 5,996,582 |
| to a later mark | 9,167 | 9,279 | 112 | definition: the 9,167 are the same sets on both sides; the other 112 lie in that overnight session |
| no closing record | 49 (47 dates) | 50 (48 dates) | 1 | definition: the same 49; the 50th lies in that overnight session |
| buy, sell sweeps | 1,564,990, 1,560,943 | 1,572,043, 1,567,196 | 7,053, 6,253 | definition: all in that overnight session |
| refills | 802,805 | 805,416 | 2,611 | definition: all in that overnight session (B3Check_scratch/refills_fd2.py, per date) |
| not evaluated | 25,493 (sets_bridge) | 653 (first record 6, skip 647) | 24,840 | the same 24,839 + 1 sets, seen from the other side |

FixCoderA's 5,971,792 at the earlier code is unchanged at b6c0249d60c7. Set-level result: 5,971,743 of A's 5,971,743 closed sets have an identical record in B (same test point, c_S, later-mark flag, buy, sell), 0 are A-only. B-only: 24,839, all on the 6 dates, all in B's interval 0, and A logs every one of their test points as not evaluated. On the 313 other dates the two lists are identical (5,785,209 sets, later mark 9,032, no closing 47).

| date | previous trade date (A's axis starts at its day session, R-B3-FD2) | B-only tested | B-only no closing | later mark A / B | farthest reach of any window from 08:35 (125 open minutes, B's LB_MIN; F10 at most 60) | that overnight session ends |
|---|---|---|---|---|---|---|
| 2021-11-26 | 2021-11-24 | 4166 | 0 | 30 / 47 | 11-24 11:20 | 11-24 07:45 |
| 2022-07-05 | 2022-07-01 | 5289 | 0 | 33 / 61 | 07-01 11:20 | 07-01 07:45 |
| 2023-07-05 | 2023-07-03 | 6385 | 0 | 18 / 43 | 07-03 11:20 | 07-03 07:45 |
| 2023-11-24 | 2023-11-22 | 4142 | 0 | 6 / 11 | 11-22 11:20 | 11-22 07:45 |
| 2023-12-26 | 2023-12-22 | 2580 | 1 | 28 / 45 | 12-22 11:20 | 12-22 07:45 |
| 2024-01-02 | 2023-12-29 | 2277 | 0 | 20 / 40 | 12-29 11:20 | 12-29 07:45 |

Causes in code: A build_features36.py:137-151 day_axis with feat36.py:141 build_axis (FD2 axis = the previous date's last open interval, then D's) and feat36.py:715-717 (k < 0: sets_bridge); B dayB36.py:122 cal.Axis.for_dates([prev, d]) (both whole sessions of the previous date) with bookB36.py:294-297. Neither departs from R-B3-FD1/FD2: the previous date's overnight session is too far back to matter, see below. Both streams read the previous date's records first, so these sets are also in the previous date's own counts, on both sides: the 50th no-closing set (2023-12-22 07:44:57.958268 CT, 2.04 s before the 07:45 end, record index 30931 of 2023-12-26's stream) is the one both implementations report on 2023-12-22. Each total sums per-date streams, so neither is a count of distinct sets.

Can these sets enter a window or a trailing reference? No, by reach and by measurement:
- Reach: a window from 08:35 reaches at most 11:20 of the previous date (table), 170 open minutes after that overnight session ends.
- Measured (B3Check_scratch/windows_319.py, windows_319.json): A's pass-1 counters against B's day raws at the 279 wall marks 08:35..13:13 on all 319 dates, 39 keys: every window count and validity flag behind F10.1-F10.6, F10.9-F10.11 and C.5, and the five series the trailing references pool (sbar_15, rbar_15, obar_5, _15, _30), lam_med's series within G7: 0 of 3,471,039 cells differ.
- Power: the same script on A's pre-R-S5-A3 tree 7017fed5ef61 finds 5,797 differing cells (swb15 1,452, sws15 1,468, sbar_15 series 2,877).
- F10.7, F10.8 and the closed-minute flag on all 319 dates (B3Check_scratch/qi_319.py): wall_is_open vs m_open 0 of 89,001 (R-S7-4), F10.7 valid flag 0 of 83,897, value 0 of 82,243, F10.8 valid marks 0 of 83,897, mean 0 of 83,897.
- R-S7-1: A rf_unclosed 0, B rf_refills_never_counted 0, rf_refill_tests_nc_never_counted 0 on the 319 dates. R-S7-2: qi_b2_wide_extra 0 on A and 0 cells above. R-S7-3: 0 not-computable sets on both.

Not run: the 3 FD2 dates outside the 319 (2020-12-24, 2021-07-06, 2022-11-25) and the full 796-date trees (A's build is still filling). B3 on real data holds no FD2 date, so features on FD2 dates have no cell-level A-vs-B comparison yet; only their pass-1 windows, flags and QI above.

### E77: LT12 against R-S3-E06

Run: b4_runs/LT12_r3.log and .json (final code): 21 cases x REF, A, B = 63 checks, 63 agree, 0 errors. Per case (B3Check_scratch/lt12_per_case.json): pass on REF, A and B for each of qi_rise_then_fall, qi_bid_increase, qi_ask_decrease, qi_both_zero, qi_old_change, cr_reduction_on_t, cr_reduction_on_later_record, cr_reduction_in_next_batch, cr_side_n_trade, fc_f10_7_rise_then_fall_0905, fc_f10_7_rise_0906, fc_f10_9_placement_on_t, fc_f10_9_placement_later, fc2_qi1s_rise_then_fall, fc2_cr_on_t, fc2_cr_on_c, fc2_cr_fall_filled_by_a, fc2_cr_side_n_fill, fc2_cr_side_b_at_bid, fc2_cr_ask_rose, fc2_cr_no_carry. The 8 F10_7 cases also pass on B's production state set. test_compare_b3.py + test_lt12_cross36.py: 16 passed.

Finding: no hand value encodes the other reading, and no hand value was changed. But none tests the ruling either: in all 8 F10_7 cases every state has its own ts_recv, so no old-price state ever shares t_c. LT12 passes under both readings. Three test-code points, reported and not edited (the brief allows correcting a hand value only; none needed it):
1. lt12_cases36.py:179-182 ref_qi1s holds the overruled reading (`inside` keeps every state with ts_recv == t_c), as TestCoder-10 words it, and has no M_ZL check (R-S5-B2, R-S7-2).
2. lt12_adapters36.py:86 adapter_b reads AsOfStates.of (last update per ts_recv); B's production path is AsOfStates.every_update (dayB36.py:293, R-B3-F1). LT12's B run is not B's production state set.
3. LT12 has no case for R-S3-E06, R-S5-B1, R-S5-B2 or R-S7-2.

Discriminating probes, hand values written first, outside LT12 (B3Check_scratch/lt12_per_case.py):

| probe | hand value | other reading | A | B production | B LT12 adapter | REF |
|---|---|---|---|---|---|---|
| e06_bid_shared_ts_fall (R-S3-E06) | -1/7 | -0.6 | pass | pass | pass | FAIL -0.6 |
| e06_ask_shared_ts_rise (R-S3-E06, ask) | 1/3 | 9/11 | pass | pass | pass | FAIL 9/11 |
| b1_tie_change_at_t_minus_1s (R-S5-B1) | -1/7 | -5/11 | pass | pass | pass | FAIL -5/11 |
| b2_locked_state_in_minimum (R-S5-B2) | invalid | 1/9 | pass | pass | pass | FAIL 1/9 |
| s7_2_zero_side_locked_state (R-S7-2) | invalid | -1 | pass | pass | pass | FAIL -1 |

Both implementations follow the rulings on these streams; REF does not, and no LT12 case reaches the difference. For the lead: whether to promote the 5 probes into LT12 and bring ref_qi1s and adapter_b in line (test code, in freeze36's EVIDENCE_DIRS).

### Commands (repo root; nice 10; at most 2 processes)

```
D=/mnt/large-storage/market_data/PropExperiment/derived/e36; W=reports/stage_e36_briefs/work
uv run python $W/pipeline/tests_b3/compare_b3.py --run r3 --a-features $D/features/b6c0249d60c7 --b-features $D/implB/features/eee7b1119e28 --a-labels $D/labels/04a866e75225 --b-labels $D/implB/labels/2f79e9945403   # 14:27, 8.4 s
uv run python $W/B3Check_scratch/day_keys.py; .../stream_counts.py; .../windows_319.py; .../windows_power.py; .../qi_319.py; .../refills_fd2.py
uv run python $W/B3Check_scratch/sets_319.py --processes 2; .../sets_summary.py   # 222 s; results in B3Check_scratch/sets2/, sets_summary.out
uv run python $W/pipeline/tests_b4/lt12_cross36.py --out $W/b4_runs/LT12_r3.json; .../B3Check_scratch/lt12_per_case.py
(cd $W/pipeline && uv run pytest -q tests_b3/test_compare_b3.py tests_b4/test_lt12_cross36.py)
```

## Run r5

B3Full-OpusHigh, lead session 11, 2026-11-05 (times from `date`, America/Vancouver, printed as MST). Brief brief_B3Full_s11.md. Final trees: A features bf1ff5ecb006, B features a7a3cff0a685, A labels 04a866e75225 (sigma source features/bf1ff5ecb006/_day), B labels 2f79e9945403 (last run 2026-11-05 00:34:01, sigma features:a7a3cff0a685, all 20 _info sigma paths under a7a3cff0a685). Code on disk equals each manifest (changed 0, absent 0, all four trees). Rulings read: R-S9-5 to -11, R-S11-1, R-S11-2. No implementation changed. Scripts: work/B3Full_scratch/.

### A against B: 0 disagreements

r5full: 796 dates, 209,348 rows, 0 cells; 816 _day dates, 0 fields, segment partition equal. r5: 20 dates, 0 cells in all five labels and features, 0 _excl fields, 0 _day fields. No difference to trace (step 3). So R-S11-1 (FixCoderA3, FixCoderB4 readings) and R-S11-2 (FixCoderB4-2) are not reopened by this run; r5full is the compare those rulings call r4full (no r4full output exists in b3_runs/). Tables: b3_runs/r5full.md, b3_runs/r5.md.

| run, family | rows | columns | outside tolerance | not bit-equal cells |
|---|---|---|---|---|
| r5full, features | 209348 | 46 | 0 | see r5full.md, r5.md |
| r5, labels F15 | 5260 | 20 | 0 | 0 |
| r5, labels F30 | 4960 | 20 | 0 | 0 |
| r5, labels F60 | 4360 | 20 | 0 | 0 |
| r5, labels T15 | 5260 | 20 | 0 | 0 |
| r5, labels T30 | 4960 | 20 | 0 | 0 |
| r5, features | 5260 | 46 | 0 | see r5full.md, r5.md |

Every _day key (B3Full_scratch/day_keys_r5.out), G7 on floats, refs.obar.<k> mapped to B's refs.obar<k>:

| run | dates | shared keys | outside G7 | keys with inexact values |
|---|---|---|---|---|
| r5full | 816 | 22 | 0 | refs.lam_med on 519 |
| r5 | 20 | 22 | 0 | refs.lam_med on 12 |

Keys on one side only, as at r3: A n_history; B code_sha12, counts, excluded, exclusion_reasons, f10_counts, invalid_rows, oof.

### Old against new, per side (step 4)

Previous trees: A b6c0249d60c7, B d9190daf0083. 796 parquets and 816 _day files on each side; same columns, rows, date, i and t_ns on every file.

| side | parquets byte-equal | dates changed | rows changed | cells changed | closed-row cells | FD2 i=0 cells | sigma-date cells | cells outside the list |
|---|---|---|---|---|---|---|---|---|
| A | 715 | 81 (78 + 3 half days) | 20,670 | 78,541 | 2,580 (i=212-262 2,550; i=211 30) | 0 | 75,961 | 0 |
| B | 710 | 86 (78 + 8 FD2 dates, 3 of them half days) | 20,525 | 76,004 | 30 (i=211 only) | 13 (L1_4 8, C_11 5) | 75,961 | 0 |

| A column | cells | dates | max abs change, all | closed rows i=211-262: cells | i=0 FD2: cells | sigma-date rows: cells, dates, max abs |
|---|---|---|---|---|---|---|
| C_6 | 20514 | 78 | 0.00614366 | 0 | 0 | 20514, 78, 0.00614366 |
| L1_3 | 9092 | 39 | 5 | 104 | 0 | 8988, 37, 0.0270729 |
| L2_7 | 15580 | 61 | 3.3187 | 104 | 0 | 15476, 59, 0.0279308 |
| L2_8 | 15589 | 61 | 3.00833 | 104 | 0 | 15485, 59, 0.0285292 |
| L2_9 | 15602 | 61 | 2.07972 | 104 | 0 | 15498, 59, 0.0288335 |
| C_11 | 104 | 2 | 1 | 104 | 0 | 0 |
| C_12 | 104 | 2 | 1 | 104 | 0 | 0 |
| L1_1 | 156 | 3 | 3.53953 | 156 | 0 | 0 |
| L1_2 | 156 | 3 | 2.37967 | 156 | 0 | 0 |
| L1_4 | 156 | 3 | 2.46421 | 156 | 0 | 0 |
| L1_5 | 156 | 3 | 0.730088 | 156 | 0 | 0 |
| L1_6 | 156 | 3 | 2.532 | 156 | 0 | 0 |
| L1_7 | 153 | 3 | 0.339758 | 153 | 0 | 0 |
| L1_8 | 156 | 3 | 0.889623 | 156 | 0 | 0 |
| L2_1 | 153 | 3 | 1.57496 | 153 | 0 | 0 |
| L2_2 | 153 | 3 | 1.03835 | 153 | 0 | 0 |
| L2_3 | 153 | 3 | 1.4017 | 153 | 0 | 0 |
| L2_4 | 102 | 2 | 0.970552 | 102 | 0 | 0 |
| L2_5 | 153 | 3 | 0.715664 | 153 | 0 | 0 |
| L2_6 | 153 | 3 | 1.0121 | 153 | 0 | 0 |

| B column | cells | dates | max abs change, all | closed rows i=211-262: cells | i=0 FD2: cells | sigma-date rows: cells, dates, max abs |
|---|---|---|---|---|---|---|
| C_6 | 20514 | 78 | 0.00614366 | 0 | 0 | 20514, 78, 0.00614366 |
| L1_3 | 8990 | 39 | 5 | 2 | 0 | 8988, 37, 0.0270729 |
| L2_7 | 15478 | 61 | 3.17525 | 2 | 0 | 15476, 59, 0.0279308 |
| L2_8 | 15487 | 61 | 2.92552 | 2 | 0 | 15485, 59, 0.0285292 |
| L2_9 | 15500 | 61 | 2.02116 | 2 | 0 | 15498, 59, 0.0288335 |
| C_11 | 7 | 5 | 1 | 2 | 5 | 0 |
| L1_4 | 11 | 8 | 5 | 3 | 8 | 0 |
| C_12 | 2 | 2 | 1 | 2 | 0 | 0 |
| L1_1 | 3 | 3 | 3.4212 | 3 | 0 | 0 |
| L1_2 | 3 | 3 | 2.27639 | 3 | 0 | 0 |
| L1_5 | 3 | 3 | 0.61875 | 3 | 0 | 0 |
| L1_6 | 3 | 3 | 3.2871 | 3 | 0 | 0 |
| L1_8 | 3 | 3 | 1.13626 | 3 | 0 | 0 |

Each expectation tested:

| expectation | result |
|---|---|
| R-S9-5: A at i=212-262 of the 3 half days moves to 0, flags 0; B unchanged | confirmed: A 2,550 cells, every new value 0; B 0 cells at i=212-262 in any column |
| R-S9-6: i=211 moves on both, 30 cells each, new value 0 | confirmed: 30 and 30, over the 12 columns F09_USES_O + C_11, C_12; i=211 is 12:06 CT, i=262 is 12:57 CT |
| Closed rows in the final trees | F09 columns are 0 on all 156 rows except at i=211: L1_7, L2_1, L2_2, L2_3, L2_5, L2_6 on 3 rows, L2_4 on 2, same on A and B. These do not use O(t), so R-S9-6 does not reach them (R-S9-9 names L1.7; no line names L2_1-L2_6, for the lead) |
| R-S9-8: FD2 i=0 on B only, L1_4 and C_11 | confirmed: B 13 cells on the 8 dates, new value 0; A 0 cells at i=0 of those dates in any column |
| R-S9-7: sigma_zl on 78 dates | confirmed: 78 on A and B, the same set, all OOF, first 2020-12-30, last 2023-12-22. Relative change smallest +0.143477%, largest +0.616257%, none negative (ruling: +0.14% to +0.62%) |
| sigma_zs, sigma_zm unchanged | confirmed: 0 dates on each side |
| C_6 moves on those dates | confirmed: 78 of 78, 263 rows each, 20,514 cells |
| L1_3 moves on those dates | partly, as the fit allows: 37 of 78. No move on 41: on 22 the fit window holds no closed sample (l13 unchanged), on 19 l13 is null (L1_3 is 0) |
| L2_7, L2_8, L2_9 move on those dates | partly: 59 of 78. No move on the same 19 null-l13 dates (L2_7-L2_9 are 0 on every row) |
| Nothing else moves | confirmed at row level: 0 cells outside the list. No half day or FD2 date is a sigma date |

_day keys changed. A: sigma_zl 78 dates; l13.a, b_M, b_S, n_samples, sd_e 38 dates (37 sigma dates plus 2020-12-29, pre-OOF, sigma null, no feature row; n_samples falls by 1 at most, a window of 10 dates after each early close). refs.* and n_history: 0. B: the same sigma_zl and l13 changes; code_sha12 on 816 by construction; invalid_rows.* on 2020-12-24 (pre-OOF), the 3 half days and the FD2 dates, which follows R-S9-6 and R-S9-8. Row lists: B3Full_scratch/old_new_{A,B}_day.tsv, sigma_dates_moves.tsv.

### Labels (step 5, counts and locations only)

New D/labels/04a866e75225 against D/labels_superseded_s9/04a866e75225. Label code_sha12 04a866e75225, unchanged; code_files identical; the only manifest key that differs is sigma_source, now features/bf1ff5ecb006/_day. sigma_zl finite and positive on 796 of 796 OOF dates on A and on B; 816 _day files on each side (the 20 non-OOF dates null).

| label | parquets | byte-equal | differ | differ outside the sigma dates | sigma dates byte-equal |
|---|---|---|---|---|---|
| F15 | 796 | 796 | 0 | 0 | 78 |
| F30 | 796 | 796 | 0 | 0 | 78 |
| F60 | 796 | 796 | 0 | 0 | 78 |
| T15 | 796 | 786 | 10 | 0 | 68 |
| T30 | 796 | 784 | 12 | 0 | 66 |

T15 differs on 2021-01-19, 2021-01-25, 2021-12-06, 2021-12-14, 2021-12-15, 2021-12-20, 2022-12-08, 2022-12-21, 2023-11-29, 2023-12-06. T30 differs on 2020-12-31, 2021-01-08, 2021-01-25, 2021-01-26, 2021-11-30, 2021-12-03, 2021-12-06, 2021-12-21, 2023-11-28, 2023-11-29, 2023-12-05, 2023-12-13. Why so few: _excl differs on exactly the 78 sigma dates (sigma_zl, barrier_half_width_ticks only; 718 equal) and the barrier moves on 72 (6 sigma dates are excluded dates with no barrier), but it equals sigma_zl * sqrt(h) on 746 of 746 kept dates and a parquet differs only where 2 * barrier crosses an integer: T15 11 such dates, 10 differ; T30 14, 12 differ; 0 differ without a crossing. (That integer test comes from arithmetic on the barrier and these locations; no label value was read.) No old B label tree was kept (rebuilt in place), so this table is A only; B's rebuild is checked by r5.

### Counts at the B7 close (step 6): one fails as worded

| check (R-S9 Other NOTEs) | result |
|---|---|
| updates_crossed_or_locked_good summed over the 796 _excl files is 0 | **NOT 0: 39,885** in each of the five labels (> 0 on all 796 dates, max 8,203; kept dates 37,091, excluded dates 2,794) |
| records_zl > 0 on all dates | confirmed: 816 of 816 A _p1 DONE files; B stream_records > 0 on 816 of 816 |
| definition found on all dates | confirmed on B: definition_found True on 816 of 816. A writes no such flag; r5full agrees on C_7 on all 796 dates |

Trace of the 39,885: lab36.py:345-346 counts every good update of the loaded stream, not the session. On 2021-08-04 A's `updates` is 222,739 and B's session_updates 138,520. On the 20 B3 dates A's field sums to 979 (> 0 on all 20), while B's session_crossed_or_locked (labB36_book.py:132, inside [lo, hi)) sums to 0 on all 20, and A's and B's total updates agree on 20 of 20. So on the 20 dates the crosses lie outside B's session window. CodeRead_Lab N-L1's "(0 on the 20 dates, L03)" holds for B's session count, not for this field. No file holds a session-scoped count on the 796 dates, so the claim N-L1 wants (no crossed good update inside a span) is not verified beyond the 20 dates. No ruling decides this. For the lead. Nothing fixed.

### FD2Trace claim from the new label tree (step 7, flags only)

164 rows (date, i) from FD2Trace_scratch/s1_diff.tsv, 8 dates; the per-date row counts equal s5_flags.tsv.

| label | rows present | row_ok non-zero | entry_ok non-zero |
|---|---|---|---|
| F15 | 164 | 0 | 0 |
| F30 | 119 | 0 | 0 |
| F60 | 29 | 0 | 0 |
| T15 | 164 | 0 | 0 |
| T30 | 119 | 0 | 0 |

### Commands (repo root; nice 10; one process at a time; times in B3Full_progress.md)

```
D=/mnt/large-storage/market_data/PropExperiment/derived/e36; W=reports/stage_e36_briefs/work; S=$W/B3Full_scratch
DATES=<comma list of the 796 parquet names under $D/features/bf1ff5ecb006>
uv run python $W/pipeline/tests_b3/compare_b3.py --run r5full --families features,day --dates "$DATES" --day-dates common --a-features $D/features/bf1ff5ecb006 --b-features $D/implB/features/a7a3cff0a685
uv run python $W/pipeline/tests_b3/compare_b3.py --run r5 --a-features $D/features/bf1ff5ecb006 --b-features $D/implB/features/a7a3cff0a685 --a-labels $D/labels/04a866e75225 --b-labels $D/implB/labels/2f79e9945403
uv run python $S/day_keys_r5.py; uv run python $S/old_new.py; uv run python $S/classify.py; uv run python $S/labels_flags.py
(cd $S; python moves.py; python moves2.py; python cross_barrier.py; python cross20.py)   # uv run --project <repo root>
```
