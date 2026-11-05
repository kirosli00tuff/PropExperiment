# B4 record-level synthetic streams (protocol v1.1 P4.2 = E.32 P4.2 first bullet), planted mechanisms, LT5 canary

SynthTestCoder-OpusXHigh, Stage E.36, 2026-10-29 19:31-20:11 PDT (times from `date`). Synthetic data only. Code is
in reports/stage_e36_briefs/work/pipeline/tests_b4/ (files listed in section 6). Outputs are in
DERIVED/b4/synth/3602/ (canonical seed). Seed 3601 was the first pass before the LPbad and LP6 plants were added,
with the same label result (0 cells); 9998 and 9999 are one-date smoke folders. My readings:
work/SynthTestCoder_readings.md.

Code identities: label A 04a866e75225, label B 2f79e9945403; feature A 2dd55ec363f4, feature B ff998a905347.
DERIVED/b4/synth/3602/code_used.json holds the sha256 of every builder file, logged at each stage.

## 1. Generator and rates (deliverable 1)

`synth_streams36.py` and `synth_source36.py` generate 52 real trade dates: 30 targets (2023-02-10..2023-03-24) and
22 history dates (2023-01-10..2023-02-09), each with its real ZL.v.0 front. The injection replaces data36's three
raw loaders plus `_bar_month`, which cal36.tick reads. Everything else in both builders is unchanged and real:
calendars, Z3 symbology, release files (reading SynthTestCoder-1).

| quantity (seed 3602, 52 dates) | synthetic | data facts / protocol |
|---|---|---|
| records per date, median | 190,297 | 188,782 (sec. 3) |
| day-session records, median | 134,663 | 131,302 |
| action shares A / C / M / T / F | 43.2 / 39.4 / 7.0 / 10.2 / 0.10 % | 42.5 / 39.2 / 8.0 / 10.1 / 0.10 % |
| records with F_LAST | 86.9 % | 90 % |
| side N records | 1.24 % | 1.39 % |
| ts_event > ts_recv | 0.149 % | 0.146 % |
| snapshot-flagged records (P1.2 rule 1) | 53 (one a date, plus one planted) | 848 in 816 dates |
| rule 2: lag > 86,400 s / ts_event < 2020-11-30T22Z | 3 / 1 | 7 above 1 day |
| rule 3: other instrument id | 34 records on 11 dates | 83 on 14 dates |
| F_MAYBE_BAD_BOOK records | 17 | 476 in 816 dates |
| R records | 2 (one empty clear, one carrying F_MAYBE_BAD_BOOK) | 1 |
| ZL day-session sigma_1m (A = B, 30 targets) | 5.16 (5.08-5.62) ticks | 5.52 (protocol 0.5) |
| spread 1 tick, day-session updates (2023-03-09) | 97.4 % | mostly 1 tick |
| day-session bars ZL / ZS / ZM, median | 290 / 290 / 290 | 290 / 290 / 290 |
| bars per date ZL / ZS / ZM, median | 1,054 / 904 / 787 | 906 / 981 / 842 |

Stream features:
- Batches end in F_LAST.
- The post-fill reduction sits on the T record (35%), on a later C or M record of the batch (57%), or in a later
  batch (8%).
- Sweeps empty a touch level, and half of them are refilled 15-90 ms later.
- F records occur. Equal ts_recv appears across batches.
- Empty-side, crossed and locked books occur.
- A front C record loses its F_LAST-carrying batch end when that end is a dropped other-id record (target 9);
  likewise an A record whose batch end is a dropped rule-2 record (targets 0 and 12).
- An F_MAYBE_BAD_BOOK flag sits on a snapshot-flagged record that rule 1 drops (target 14).
- ZS and ZM bars have one clean ZM id change (2023-02-16). ZS carries two ids on 2023-03-02 (switch at 02:00 CT).
- There are stale stretches (ZM 10:00-10:04 on 03-22, ZS 11:00-11:02 on 03-23) and a single missing ZS bar (12:00
  on 03-24).
- Synthetic definitions give limits of +-4.50 c around each open, one date with UNDEF_PRICE limits (03-10) and one
  tight high limit (03-06). Expirations follow ZLH3 / ZLK3.

test_synth36_streams.py has 10 tests: calendars, order, one ts_event per batch, shares, drop rules and batch
reformation, plant isolation, and the oracle on hand cases.

## 2. Labels through both builders (deliverable 2, label part; deliverable 3, label plants)

`run_synth_labels36.py --seed 3602`: 52 dates generated in 116 s; 60 builder runs in 8 s at 2 processes.
- Phase 1 (labels only): TB used a fixed sigma_ZL of 5.5 ticks, injected through each builder's own path (A: the
  build_date task "sigma"; B: the "fixture:<json>" sigma spec).
- Phase 2: T15 and T30 were rebuilt with each implementation's own sigma from its own feature run on this stream.

| check | result |
|---|---|
| rows (F15, F30, F60, T15, T30) | 7,890 / 7,440 / 6,540 / 7,890 / 7,440 = 37,200 |
| row_ok A = B | 6,820 / 6,218 / 5,057 / 6,819 / 6,217 on both sides |
| disagreeing cells, all 20 INTERFACE36 3.2 columns x 5 labels x 30 dates | **0** |
| schema, t_ns = 08:35 CT + i min (DST date included) | 0 violations |
| TB with own sigma: sigma_ZL A = B (G7) | 30 / 30 dates |
| TB with own sigma: T15, T30 cells | **0** disagreeing |
| planted price paths: 8 windows, 34,548 hand cells (A and B each) | **0** mismatches |
| release dates 02-15, 03-08, 03-15: minutes whose [t, t + L + h] meets [R - 2, R + 30] but entry_ok or row_ok | 0 (A and B) |
| excluded dates 02-16, 02-17: entry_ok + row_ok + made | 0 (A and B) |

Plant windows:
- LP1: FH up and down moves, TB vertical and up barrier, and a step exactly at t + h + L. All 5 labels, classes
  -1 / 0 / +1.
- LPbad: the update as of 10:15 is bad, so entry_ok and row_ok are false.
- LP2: entry fallback (flag 1), and bad updates that TB ignores, one of them spanning a whole second (mid_move
  NaN). TB-not-made (flag 32), TB down barrier.
- LP3 (twice): the bid empties before the close and stays empty past 13:20. The exit is marked at LL (flags 2|4)
  on 02-28 and at the last valid touch (2|8) on the no-limit date 03-10.
- LP4: the mid enters and leaves the high-limit band, with an exact-fraction edge.
- LP5: locked book at 11:45:00.
- LP6: no bid before the planned exit (flags 1|16).
Flags seen across all labels: 1, 2, 6, 10, 17, 32.

## 3. Features through both builders (deliverable 2, feature part; deliverable 3, feature plants)

`run_synth_features36.py --seed 3602 --tag _r2`:
- A pass 1 ran on 50 dates and pass 2 on 30, in 43 s. B ran 50 day raws and 30 targets in 22 s.
- Run 1 (no tag) differed only in segment numbering, because of empty bars on non-generated dates (reading
  SynthTestCoder-3). With stub bars, segments agree.

| check (30 dates, 7,890 rows, 43 columns, G7) | result |
|---|---|
| columns with 0 disagreeing cells | 25 of 43 |
| columns disagreeing (cells) | F10_1 7,855; F10_2 7,875; F10_3 7,885; F10_10 6,929; F10_11 6,719; C_13 265; L2_3 251; L2_2 249; L2_1 227; L1_5 213; L1_1 189; L1_6 189; L1_8 189; L1_4 179; F10_9 70; F10_8 63; L1_2 32; F10_7 1 |
| day statistics: sigma_zl, sigma_zs, sigma_zm, l13, fronts, segment | 0 disagreements on 30 dates |
| F09 flags C_11 / C_12 zero rows | 4,861 / 2,007 on both sides |
| F10 flag C_13 zero rows | A 1,057, B 792 |

All 18 disagreeing columns trace to five reading differences between the feature coders (section 4). None is a
generator artefact. F10_1-F10_3, F10_10 and F10_11 were attributed cell by cell (`attribute_f10_36.py`;
f10_attribution_r2.json): every disagreeing cell with both values valid has equal raw window statistics,
A x refA = B x refB. For F10_1 / 2 / 3 / 10 / 11 that is 7,785 / 7,673 / 7,513 / 6,902 / 6,694 cells, with 0 raw
differences. The rest are A-invalid windows (A 0, B non-zero): 70 / 202 / 371 / 27 / 25. One F10_3 cell is clipped.

Planted mechanisms. The hand values come from `oracle_feat36.py`, which works from the records, bars and plant
steps and imports no builder:

| plant | minutes checked | cells (A and B) | mismatches | example hand values |
|---|---|---|---|---|
| F09c (03-21; ZS +12 ticks at bar 11:20, ZL then +2 and +3 ticks at 11:40 and 11:52) | 11 | 372 | **0** | 11:25: zC30 -2.5495 (= (-3 + 0.4)/(3 sqrt(4/30 x 26/30))), zC120 -2.8565, oL30 0, rS_5 2.1403; 11:45: dzC5 0.4162, oL30 0.0683; 11:55: zC30 2.7464 and oL30 1.0 (ZL partly closes) |
| F09p (03-17; ZS +4/+5/+6 at t* - 25/-12/-3 min, ZM +4/-3 at -20/-4 min, ZL steps) | 8 | 268 | **0** | 11:30: rS_5/15/30 1.0595 / 1.1215 / 1.0814; rM_k -0.5034 / -0.2906 / 0.0685; gR_k -0.6066 / -0.3158 / -0.1142 |
| F10 (03-20, 10:48-11:20:30; buyer trades, rising bids, buy sweeps every 20 s with refills at 40 ms every 40 s, bid cancellations) | 9 | 160 | **0** | 11:20: OFI_5/15/30 raw 198 / 620 / 1,252; TI_k 0.809 / 0.811 / 0.813; QI1s 1.0; QIbar5 0.0964; CR5 -1.0; SW15 raw +45; RF15 raw -23 (clipped -5); lam60 raw 0.0373 (F10_12 3.758) |
| day statistics on the 3 plant dates | sigma_ZS, sigma_ZM, sigma_ZL, L1.3 (a, b_S, b_M, sd_e) | | equal to A and to B | |

F10 normalised features are checked as the hand window statistic / the builder's own reference (reading
SynthTestCoder-6). The references differ between A and B, for example on 03-20: Obar_5/15/30 A 319.91 / 559.67 /
807.39 vs B 318.09 / 553.27 / 793.36; sbar_15 34.090 vs 34.132; rbar_15 3.3804 vs 3.3738; lam_med equal.

## 4. A/B feature disagreements: causes (for the lead; nothing fixed)

4.1 OFI pairs with a one-sided or bad state (F10_1-F10_3, Obar_k, and part of C_13).
- Protocol line 431, F10.1-F10.3: "a pair with a one-sided or bad state contributes 0 and is counted".
- A: the pair is not computable and any window holding one is invalid, both as a feature and in the trailing
  reference. feat36.py:472-476 (ofi_bad), :719-725 (_window_ok), :771-772 (ref_aofi), :1128 (F10.1-F10.3). READING
  FeatureCoder-2 (b), after E.33's R-B3-FD3b and M1 2.3 (a).
- B: the term is 0 and the window stays valid. bookB36.py:127-146 (ofi_terms). READING FeatureCoder2-16 ("the ZL
  text governs over E33:R-B3-FD3b").
- Effect on the synthetic stream: A invalidates the windows around every planted bad or one-sided state, which
  changes its Obar_k. So almost every F10_1-F10_3 cell differs by the reference ratio (A/B about 0.996, 0.989,
  0.979), and some cells are A-invalid.
- Real data: it fires wherever a bad batch (476 records) or a one-sided state falls in a window or in the 20-date
  references.

4.2 CR5 pairs (F10_9, part of C_13).
- Protocol line 435, F10.9: "[quote removed: 16 words]".
- A: the window is invalid. feat36.py:509-521 (_cr_close: cr_bad), :1140. FeatureCoder-2 extended to CR5.
- B: the pair contributes 0 and the window stays valid. bookB36.py:150ff (batch_removals). FeatureCoder2-9.
- 70 cells, all within 5 minutes after a planted bad batch, an empty side or an R clear.

4.3 Sweep tests at bad or one-sided states (F10_10, F10_11 and their references sbar_15 and rbar_15, part of C_13).
- Protocol lines 436-437.
- A: a set whose pre-state or batch-end update is bad, or whose pre-trade touch is undefined, is not computable,
  and every SW15 / RF15 window holding it is invalid, references included. Likewise a refill whose batch is bad.
  feat36.py:523-560 (_eval_set: sw_bad), :499 (rf_bad), :773-776, :1142-1144. FeatureCoder-6 (iii)/(iv),
  FeatureCoder-8.
- B: such a set is not evaluated and is counted, and the window stays valid. bookB36.py:240-256
  (sets_not_evaluated_bad). FeatureCoder2-12, -25.
- Effect: sbar_15 and rbar_15 differ. For example, on 2023-02-13 A pools 5,565 reference marks against B's
  5,580. The ratio is about 1.0007 / 0.999 on every cell; 27 / 25 cells are A-invalid.

4.4 QI1s states (F10_7, F10_8).
- Protocol lines 433-434.
- A: every update is a state, including updates that share a ts_recv. Each side resets to an undefined state at
  the start of every open interval. QI is invalid where M_ZL is undefined (locked, crossed or bad). feat36.py:201-247
  (SideQI), :486-490, :595 (E33:FA-9). FeatureCoder-4 (i), (iv), (v).
- B: the as-of function only, meaning the last update at each distinct ts_recv. Validity needs a two-sided state
  with no bad or closed-time state in the 1 s range. A locked or crossed book is valid. bookB36.py:351 (AsOfStates),
  :395-420 (qi1s). FeatureCoder2-7, -8.
- Effect: F10_7 differs at the locked minute 03-16 11:45 (A 0, B a value). F10_8 differs in 63 cells:
  - i = 0 on 10 dates (the 08:30 open seasoning);
  - 5-minute clusters after the bad, crossed and locked episodes;
  - 5 clusters with no planted episode. Each of those minutes holds updates that share a ts_recv, which fits
    the (i) difference, but the cause was not isolated per cluster.

4.5 F09 on a date whose ZS bars carry two ids (2023-03-02: L1_1, L1_2, L1_4-L1_6, L1_8, L2_1-L2_3).
- Protocol line 366, P4 G2: "[quote removed: 22 words]", together with "[quote removed: 20 words]".
- A: every F09 level or difference on such a date is invalid. feat36.py:810-813 (bar_id returns -2 for 0 or 2+ ids).
  FeatureCoder-17.
- B: a sample is valid if it lies in D's segment and carries the same bar id as the bar at t, so windows after the
  02:00 switch are valid. featB36.py:186-191 (_f09_inputs). FeatureCoder2-20; FeatureCoder2-28 flags the look-ahead
  in a date-level rule.
- Real data: 0 such dates (FeatureCoder2-6), so the difference is latent there.

Minor: build_featB36 `--dates` with a long comma list raises OSError (build_featB36.py:79 probes is_file() on the
whole string). The harness passes a dates file instead. No value is affected.

## 5. LT5 leak canary (deliverable 4)

`test_lt5_canary36.py` (3 passed, 20:10 PDT). LEAK(t) = y(t - 1 min) (FH15), on the synthetic ZL day of target 20
(a DST Monday) through lab36.
- LT1: production vs records truncated at t at 40 times (seed 20261029). The canary changes at 26 of them; the
  honest control (the 5-minute mid change) at 0.
- LT2: 262 of 262 defined canary rows reach past t; the control 0.
- CV through search36.run_fold / finalize_config (E36-LF15L010A, 60 synthetic dates with overlapping random-walk
  FH15 labels, the canary in F10_1): clean t = -2.16 (daily Sharpe -0.28, 685 trades); leaked t = 33.33 (daily
  Sharpe 4.30, 1,020 trades).
- The canary existed only in pytest tmp folders and was then removed.

## 6. Files and reruns

All files are in tests_b4/:
- synth_streams36.py, synth_source36.py (generator and injection)
- oracle_labels36.py, oracle_feat36.py (hand values)
- run_synth_labels36.py (gen, labels, compare, plants)
- run_synth_features36.py (feat, compare, tb, plants; --tag)
- attribute_f10_36.py
- test_synth36_streams.py (10), test_synth36_features.py (3), test_lt5_canary36.py (3)
- logs/

The full tests_b4 folder passed at 20:10 PDT (84 tests, 16 of them mine; logs/pytest_tests_b4.log).

Rerun after a B3 ruling, unchanged:
- `nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/tests_b4/run_synth_labels36.py --seed 3602 --stage labels,compare,plants`
- `... run_synth_features36.py --seed 3602 --stage feat,compare,tb,plants --tag _r2`
- then `attribute_f10_36.py <folder> _r2`.

New builder code writes into new code_sha12 folders. Delete or retag the old ones first, because the comparers
expect one code folder per side.

## Run r3 (SynthRerun-OpusXHigh, lead session 7, 2026-11-04 14:26-14:43 MST; times from `date`)

Synthetic data only, unchanged scripts, seed 3602. Earlier runs above stay as written. Evidence is in
work/SynthRerun_logs/ (logs, column_table_r3.json, scripts/). Nothing in either implementation was changed.

### r3.1 Code and moves

- Feature code: A feat36 b6c0249d60c7, B implB eee7b1119e28. The sha256 of every builder file is equal at the start and
  the end of the feature run (code_used.json).
- Label code is unchanged since r2: A 04a866e75225, B 2f79e9945403.
- Moves, all inside DERIVED/b4/synth/3602/, listed with times in superseded/MOVES_r3.txt: labels_A/04a866e75225 and
  labels_B/2f79e9945403 to superseded/labels_A and superseded/labels_B; labels_summary.json, labels_runs.json,
  label_mismatches.parquet and plants_labels.json to superseded/label_outputs_before_r3/.
- The feature folders needed no move, because the tag _r3 gives new ones. No file under derived/e36/features, labels,
  implB or proofs changed in this run, other than the lead's detached build in features/b6c0249d60c7 (find by mtime).

### r3.2 Results

| check | result |
|---|---|
| labels, 30 dates, 37,200 rows x 20 columns (744,000 cells) | **0** A vs B; row_ok A = B as in r1 |
| same label cells against the outputs before r3 | 0 changed, A and B |
| label plants, 8 windows, hand cells | 34,548: **0** mismatches |
| TB with each side's own sigma (T15, T30) | **0** cells; sigma_ZL A = B on 30 of 30 |
| features, 30 dates, 7,890 rows x 43 columns (339,270 cells) | 42 columns 0; **F10_8 10 cells on 2 dates** |
| day statistics: sigma_zl, sigma_zs, sigma_zm, l13, fronts, segment | 0 on 30 dates |
| day references: obar5, obar15, obar30, sbar15, rbar15, lam_med | 180 compared, 0 differ |
| schema and t_ns grid | 0 violations; 0 NaN cells on either side |
| flag zero rows C_11 / C_12 / C_13 | 4,861 / 2,007 / 1,057 on both sides (r2: C_13 A 1,057, B 792) |
| F09 plants, hand cells (A and B) | 640: 0 mismatches |
| F10 plants, hand cells (A and B) | 160: **12 mismatches**, all F10_10, A and B alike (r3.4 a) |
| attribute_f10_36 _r3 | 0 disagreeing cells in F10_1, F10_2, F10_3, F10_10, F10_11 |
| tests_b4 | 84 passed in 29.65 s, but see r3.4 c |
| tests_b3 | 12 passed in 0.51 s; they test compare_b3 on planted tables, not either builder |

### r3.3 Per column

Features. "Moved" counts the cells where a side's own r3 value differs from its own r2 value (G7). A hand cell is one
checked minute of one implementation.

| column | cells | A vs B r2 | A vs B r3 | A moved r2 to r3 | B moved r2 to r3 | hand cells (A, B each) | A vs hand | B vs hand |
|---|---|---|---|---|---|---|---|---|
| C_1 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_2 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_3 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_4 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_5 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_6 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_7 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_8 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_9 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_10 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_11 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_12 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| C_13 | 7,890 | 265 | 0 | 0 | 265 | - | - | - |
| C_15 | 7,890 | 0 | 0 | 0 | 0 | - | - | - |
| L1_1 | 7,890 | 189 | 0 | 189 | 0 | 19 | 0 | 0 |
| L1_2 | 7,890 | 32 | 0 | 32 | 0 | 16 | 0 | 0 |
| L1_3 | 7,890 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| L1_4 | 7,890 | 179 | 0 | 179 | 0 | 19 | 0 | 0 |
| L1_5 | 7,890 | 213 | 0 | 213 | 0 | 19 | 0 | 0 |
| L1_6 | 7,890 | 189 | 0 | 189 | 0 | 19 | 0 | 0 |
| L1_7 | 7,890 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| L1_8 | 7,890 | 189 | 0 | 189 | 0 | 19 | 0 | 0 |
| L2_1 | 7,890 | 227 | 0 | 227 | 0 | 19 | 0 | 0 |
| L2_2 | 7,890 | 249 | 0 | 249 | 0 | 19 | 0 | 0 |
| L2_3 | 7,890 | 251 | 0 | 251 | 0 | 19 | 0 | 0 |
| L2_4 | 7,890 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| L2_5 | 7,890 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| L2_6 | 7,890 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| L2_7 | 7,890 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| L2_8 | 7,890 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| L2_9 | 7,890 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| F10_1 | 7,890 | 7,855 | 0 | 0 | 7,855 | 8 | 0 | 0 |
| F10_2 | 7,890 | 7,875 | 0 | 0 | 7,875 | 6 | 0 | 0 |
| F10_3 | 7,890 | 7,885 | 0 | 0 | 7,885 | 3 | 0 | 0 |
| F10_4 | 7,890 | 0 | 0 | 0 | 0 | 8 | 0 | 0 |
| F10_5 | 7,890 | 0 | 0 | 0 | 0 | 6 | 0 | 0 |
| F10_6 | 7,890 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| F10_7 | 7,890 | 1 | 0 | 0 | 1 | 9 | 0 | 0 |
| F10_8 | 7,890 | 63 | 10 | 23 | 53 | 8 | 0 | 0 |
| F10_9 | 7,890 | 70 | 0 | 0 | 70 | 8 | 0 | 0 |
| F10_10 | 7,890 | 6,929 | 0 | 4,590 | 6,933 | 6 | 6 | 6 |
| F10_11 | 7,890 | 6,719 | 0 | 0 | 6,719 | 6 | 0 | 0 |
| F10_12 | 7,890 | 0 | 0 | 0 | 0 | 9 | 0 | 0 |

Labels, summed over F15, F30, F60, T15 and T30 (per label: column_table_r3.json). No hand value exists for i, t_ns or w.

| column | cells (5 labels) | A vs B | hand cells A | A vs hand | hand cells B | B vs hand |
|---|---|---|---|---|---|---|
| i | 37,200 | 0 | - | - | - | - |
| t_ns | 37,200 | 0 | - | - | - | - |
| entry_ok | 37,200 | 0 | 1027 | 0 | 1027 | 0 |
| row_ok | 37,200 | 0 | 1027 | 0 | 1027 | 0 |
| y | 37,200 | 0 | 1017 | 0 | 1017 | 0 |
| n_long | 37,200 | 0 | 1017 | 0 | 1017 | 0 |
| n_short | 37,200 | 0 | 1017 | 0 | 1017 | 0 |
| w | 37,200 | 0 | - | - | - | - |
| span_end_ns | 37,200 | 0 | 1017 | 0 | 1017 | 0 |
| long_made | 37,200 | 0 | 1013 | 0 | 1013 | 0 |
| long_net | 37,200 | 0 | 1013 | 0 | 1013 | 0 |
| long_entry_ns | 37,200 | 0 | 1013 | 0 | 1013 | 0 |
| long_exit_ns | 37,200 | 0 | 1013 | 0 | 1013 | 0 |
| long_flags | 37,200 | 0 | 1013 | 0 | 1013 | 0 |
| short_made | 37,200 | 0 | 1014 | 0 | 1014 | 0 |
| short_net | 37,200 | 0 | 1014 | 0 | 1014 | 0 |
| short_entry_ns | 37,200 | 0 | 1014 | 0 | 1014 | 0 |
| short_exit_ns | 37,200 | 0 | 1014 | 0 | 1014 | 0 |
| short_flags | 37,200 | 0 | 1014 | 0 | 1014 | 0 |
| mid_move | 37,200 | 0 | 1017 | 0 | 1017 | 0 |

### r3.4 Failures and non-passes

a) 12 F10_10 hand cells (A and B alike, 6 minutes on 2023-03-20: 11:05, 11:10, 11:15, 11:18, 11:19, 11:20). The oracle
departs; both builders follow the ruling.
- Hand 45 sweeps / sbar15 = 1.320108. Builders 44 / sbar15 = 1.290773 (11:05, 11:15, 11:19) or 46 / sbar15 = 1.349444
  (11:10, 11:18, 11:20). sbar15 is equal in A and B (34.0881).
- Cause: oracle_feat36.py:377-378 counts a set at its batch end's ts_recv, the rule before R-S5-A3. R-S5-A3 (ii) counts it
  at c_S = max(test point, closing record). In the frozen plant, a sweep's closing record comes up to 2 s later, so a sweep
  at xx:xx:59 falls on the other side of a window edge (for example 11:04:59 with c_S 11:05:01).
- Check: scripts/oracle_r3_cs.py recounts from the records with R-S5-A3's count times and imports no builder. It equals A
  and B on F10_10 and F10_11 at all 9 minutes (the 24 cells whose window lies in the plant: 0 mismatches; log
  oracle_r3_cs.log). F10_11 is clipped at -5 in the checked cells, and no refill moved (rf_count_late_mark 0, A and B).
- Open: oracle_feat36 is not updated (the brief says unchanged scripts). Until it is, this plant check reports these 12.

b) F10_8, 10 cells, A against B. Not decided squarely by any ruling; the lead rules.
- Cells: 2023-02-21 i = 237..241 and 2023-03-10 i = 58..62, differences 0.003 to 0.004. Each is one mark among the 300.
- All 480,600 second marks of the 30 targets (scripts/marks_all.py): both valid and equal 476,890; both invalid 3,708; both
  valid and different 0; **A valid and B invalid 2**; B valid and A invalid 0.
- Mark 02-21 12:31:43.000: A -1, B invalid. Bad update at 12:31:41.700, the state as of q - 1 s. Both sides change at
  12:31:42.721596 (bid up, qb~ = 0; ask up, qa~ = min(38, 38, 38, 45) = 38). By hand from F10.7's formula: -1.
- Mark 03-10 09:32:18.000: A +1, B invalid. Bad batch at 09:32:17.300, inside the second. Both sides change at
  09:32:17.561233 (ask down, qa~ = 0; bid down, qb~ = min(13, 10) = 10). By hand: +1.
- At both marks no state of either side's set is undefined, and the state before each change is good. So neither value
  reads the bad update.
- Code. A: feat36.py:618-619 (a bad update enters SideQI as undefined), :254, :272 (change rule), :806-817 (validity:
  M_ZL at the instant and at the sets). B: bookB36.py:551 (`clean`: no bad state from the state as of q - 1 s to the state
  as of q), which is the bad-state part of FeatureCoder2-8.
- Single cause, shown by a scratch variant of B's qi1s with the bad term removed from `clean` (bookB36.py not edited): it
  equals A at both marks, and the 10 F10_8 cells recomputed from its marks equal A's within 1e-9. B's own marks reproduce B's
  cells (log marks_all_r3.log).
- Rulings:
  - R-B3-F2 covers the pre-open part of FeatureCoder2-8 and R-S3-E08 the crossed or locked part. Neither names a bad state
    outside the sets. FixCoderB kept the rest as "FeatureCoder2-8's other checks (R-B3-F2) stay".
  - R-S5-B2 and R-S7-2 say "invalid unless M_ZL is defined" at the sets, and "The state before the change is not in the
    set". A's two values satisfy them.
  - If those sets are read as exhaustive, B is the side that departs. "Invalid unless" is only a necessary condition, and B's
    check is the more conservative (RULES36 rule 8), so the text does not settle it.
- If the lead rules for A's values, removing the term from `clean` is not enough. The same variant then gives +1 at 02-22
  10:12:01 and 10:30:02, where A is invalid, because B's change detection (bookB36.py:567-571) reads a bad update's raw prices,
  while A treats it as undefined, so both sides are 0 (trace_var_r3.log). If the lead rules for B's check, A needs that check
  added at feat36.py:806.
- Real data: latent on the 816 dates. B's full build counts ofi_pairs_zero 0 of 143,214,739 included pairs, so no bad or
  one-sided state lies in a pair inside an open interval (counts only, B's _day files). A later test window could hold one.

c) test_synth36_features.py has TAG = "_r2", so its 3 tests inside the 84 passes read the r2 files, not this run. A scratch
copy with TAG = "_r3" (scripts/test_synth36_features_r3tag.py, log pytest_features_tag_r3.log): 2 passed, 1 failed
(test_feature_plants_match_hand_values_in_both_builders: `12 == 0`, the cells of a). The file itself is unchanged.

### r3.5 The reading pairs of section 4 and the named rulings

| section 4 | rulings | r2 to r3 | difference | side that moved |
|---|---|---|---|---|
| 4.1 OFI, one-sided or bad pairs | R-B3-F3 (R-S3-E03) | F10_1 7,855 to 0; F10_2 7,875 to 0; F10_3 7,885 to 0; C_13 265 to 0 (with 4.2, 4.3) | gone | B |
| 4.2 CR5 pairs | R-B3-F3 | F10_9 70 to 0 | gone | B |
| 4.3 sweep tests | R-B3-F4, R-S3-E11, R-S3-E88, R-S5-A3 | F10_10 6,929 to 0; F10_11 6,719 to 0; sbar15, rbar15 equal 30 of 30 | gone | F10_10: A 4,590, B 6,933 cells; F10_11: B only |
| 4.4 QI1s, F10_7 | R-S3-E08 | 1 to 0 (03-16 11:45: A 0; B 1.0 in r2, 0 in r3) | gone | B |
| 4.4 QI1s, F10_8 | R-B3-F1, R-B3-F2, R-S3-E06, R-S3-E08, R-S5-B1, R-S5-B2, R-S7-2 | 63 to 10 | **53 gone, 10 remain** (r3.4 b) | A 23, B 53 cells |
| 4.5 F09, two ids on 03-02 | R-B3-F5, R-S3-E16 | L1_1, L1_2, L1_4, L1_5, L1_6, L1_8, L2_1, L2_2, L2_3: 1,718 to 0 | gone | A (B's F09 cells did not move) |

The 53 F10_8 cells gone: i = 0 on 10 dates (R-B3-F2), 03-17 i = 1..3, and 8 five-minute clusters. The 2 clusters that remain
were among r2's clusters after bad episodes.

Rulings this stream does not exercise, so r3 says nothing about them (their proofs are the coders' unit tests, not run here):
- R-S3-E02: 0 cells in r2, and B's F09 cells did not move.
- R-S3-E11: 0 multi-batch sets on both sides.
- R-S3-E16 on L1.7: L1_7 0 cells in r2 and r3, A moved 0.
- R-S3-E17, R-S5-A4, R-S7-4: no early-close date among the 30 targets.
- R-S3-E88, R-S5-A2, R-S7-3: 2 not-computable sets on both sides (R-S5-A1), but 0 not-computable refill tests on both.
- R-S7-1: 0 refills or tests withheld on both sides.
The two-id date 03-02 agrees between A and B but has no hand value; the plants lie on other dates.

Counters exercised, summed over the 30 targets, A / B: sweeps buy 14,804 / 14,804, sell 14,629 / 14,629; refills 16,655 /
16,655; sets moved to a later mark by R-S5-A3 3,247 / 3,247; sets with no closing record 8 / 8; not-computable sets 2 / 2;
OFI bad or one-sided pairs 30 / 30. Sets tested 521,435 / 521,427: the difference equals the 8 unclosed sets, which fits
R-S7-1's wording difference (A keeps their test, B does not; I did not check set by set, and no value reads this counter).
A's qi_b2_invalid 3, qi_b2_wide_extra 0.

### r3.6 Reruns

- `nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/tests_b4/run_synth_labels36.py --seed 3602 --stage labels,compare,plants`
  (60 builder runs in 8 s; log SynthRerun_logs/labels_r3.log)
- `... run_synth_features36.py --seed 3602 --stage feat,compare,tb,plants --tag _r3` (A 55.3 s, B 23.2 s; features_r3.log)
- `uv run python .../attribute_f10_36.py DERIVED/b4/synth/3602 _r3` (attribute_r3.log)
- `uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests_b4` and `.../tests_b3`
  (pytest_tests_b4_r3.log, pytest_tests_b3_r3.log)
- Outputs: DERIVED/b4/synth/3602/ features_A_r3/, features_B_r3/, labels_A/, labels_B/, labels_tb_A_r3/, labels_tb_B_r3/,
  features_summary_r3.json, feature_mismatches_r3.parquet, tb_summary_r3.json, plants_features_r3.json,
  f10_attribution_r3.json, labels_summary.json, plants_labels.json.
- The attribution scripts of r3.4 are copied to SynthRerun_logs/scripts/. They read the synthetic source, and write only logs
  and column_table_r3.json.

### Run r4 (FixCoderB3)

Seed 3602, 15:01:31-15:02:58 MST 2026-11-04. Code A b6c0249d60c7 (unchanged), B d9190daf0083 (bookB36.qi1s by R-S8-1 (i), (ii);
was eee7b1119e28). Command: `run_synth_features36.py --seed 3602 --stage feat,compare,tb,plants --tag _r4` (A 52.8 s, B 23.3 s),
then `attribute_f10_36.py DERIVED/b4/synth/3602 _r4`. Logs: FixCoderB3_scratch/logs/features_r4.log, attribute_r4.log, marks_r4.log.

| check | r3 | r4 |
|---|---|---|
| features, 30 dates, 7,890 rows x 43 columns (339,270 cells), within G7 | 42 columns 0; F10_8 10 cells on 2 dates | **0 in all 43 columns** (F10_8 0) |
| own recount, every column, absolute 1e-12 (FixCoderB3_scratch/recount_r4.py) | not run | 0 cells in 43 columns |
| missing cells; t_ns or schema violations | 0; 0 | 0; 0 |
| day statistics (sigma_zl, sigma_zs, sigma_zm, segment, fronts, l13) | 0 | 0 |
| F10 attribution cells (F10_1, F10_2, F10_3, F10_10, F10_11; f10_attribution_r4.json) | 0 in all five | 0 in all five |
| flag zero rows C_11 / C_12 / C_13 | 4,861 / 2,007 / 1,057 on both sides | 4,861 / 2,007 / 1,057 on both sides |
| TB labels, A against B, T15 7,890 rows, T30 7,440 rows | 0 cells; sigma A = B on 30 of 30 | 0 cells; sigma A = B on 30 of 30 |
| plants, hand cells (A and B) | F09 640: 0; F10 160: 12, all F10_10, A and B alike | 800 checked: **0 mismatches** (F09p 0, F09c 0, F10 0) |

Plants: the 12 F10_10 cells of r3.4 a are gone because this run used TestFix's oracle_feat36.py (mtime 14:53:49 MST, R-S8-2), not
because of this fix. I did not edit the oracle, and I have not reviewed its edit.

Exact float equality is not the test here: 43,471 cells in 12 columns (L1_1-L1_4, L1_6, L1_8, L2_7-L2_9, C_4, F10_8, F10_12) differ in
exact value, all by no more than 1e-12 absolute. F10_8 accounts for 5,179 of them.

All second marks of the 30 targets (FixCoderB3_scratch/marks_r4.py, from scripts/marks_all.py without the variant):

| 480,600 marks | r3 | r4 |
|---|---|---|
| both valid and equal | 476,890 | 476,892 |
| both invalid | 3,708 | 3,708 |
| both valid and different | 0 | 0 |
| A valid and B invalid | 2 | **0** |
| B valid and A invalid | 0 | 0 |

The four marks of r3.4 b:

| mark (CT) | A | B, r3 | B, (i) only (trace_var_r3.log) | B, r4 | by hand |
|---|---|---|---|---|---|
| 2023-02-21 12:31:43.000 | -1 | invalid | -1 | **-1** | -1 |
| 2023-03-10 09:32:18.000 | +1 | invalid | +1 | **+1** | +1 |
| 2023-02-22 10:12:01.000 | invalid | invalid | +1 | **invalid** | invalid by (ii) |
| 2023-02-22 10:30:02.000 | invalid | invalid | +1 | **invalid** | invalid by (ii) |

Hand check of the two invalid marks (trace_var_r3.log; FixCoderB3_scratch/trace_1030.py): bad update at 10:12:00.300, first good state at
10:12:00.600; bad update at 10:30:00.500 (the state as of q - 1 s), first good state at 10:30:01.500. Neither has a later change before its
mark, so by R-S8-1 (ii) both sides are 0 and the mark is invalid. Read raw, both prices fall at the good state, which gives the +1 of r3.4 b.

### Run r5 (SynthR5)

Seed 3602, 00:44:08-00:47:12 MST 2026-11-05. Final codes: A bf1ff5ecb006 (was b6c0249d60c7), B a7a3cff0a685 (was d9190daf0083); files changed since r4 by code_used.json: feat36.py, featB36.py, dayB36.py. Label codes unchanged (A 04a866e75225, B 2f79e9945403). Command: `run_synth_features36.py --seed 3602 --stage feat,compare,tb,plants --tag _r5` (A 111.7 s, B 51.8 s, with another worker's LT8 smoke run on the machine), then `attribute_f10_36.py DERIVED/b4/synth/3602 _r5`. Logs: SynthR5_scratch/logs/ (features_r5, attribute_r5, checks_r5, marks_r5, calendar_r5, axis_r5, lt12_r5, pytest_r5). No file moved; each r5 tree holds one code folder.

| check | r4 | r5 |
|---|---|---|
| features, 30 dates, 7,890 rows x 43 columns (339,270 cells), within G7 | 0 in all 43 columns | **0 in all 43 columns** |
| own recount, every column, absolute 1e-12 (SynthR5_scratch/r5_checks.py) | 0 cells in 43 columns | 0 cells in 43 columns |
| missing cells; t_ns or schema violations | 0; 0 | 0; 0 |
| day statistics (sigma_zl, sigma_zs, sigma_zm, segment, fronts, l13) | 0 | 0 |
| F10 attribution cells (F10_1, F10_2, F10_3, F10_10, F10_11; f10_attribution_r5.json) | 0 in all five | 0 in all five |
| flag zero rows C_11 / C_12 / C_13 | 4,861 / 2,007 / 1,057 on both sides | 4,861 / 2,007 / 1,057 on both sides |
| TB labels, A against B, T15 7,890 rows, T30 7,440 rows | 0 cells; sigma A = B on 30 of 30 | 0 cells; sigma A = B on 30 of 30 |
| plants, hand cells (A and B) | 800 checked: 0 mismatches | 800 checked: **0 mismatches** (F09p 0, F09c 0, F10 0) |
| all second marks of the 30 targets, 480,600 (SynthR5_scratch/marks_r5.py, a copy of marks_r4.py) | 476,892 valid and equal; 3,708 both invalid; 0 otherwise | 476,892 valid and equal; 3,708 both invalid; 0 otherwise |

As in r4, exact float equality is not the test: 43,471 cells in 12 columns differ in exact value, all by no more than 1e-12 absolute (F10_8 5,179).

**r5 reproduces r4 exactly.** Features A r4 against A r5 and B r4 against B r5: 0 cells at exact equality, in all 43 columns on all 30 dates. Sigma on all 30 targets is unchanged on A (_day json, exact) and on B (sigma_fixture_B_own_r4 and _r5 are byte-equal). The T15 and T30 parquet files are byte-equal r4 to r5 on both sides. plants_features_r5 equals r4 as parsed JSON. So the session 9 and 11 fixes leave regular dates alone, and this run gives no evidence about what they fix (below).

Labels: not re-run. run_synth_labels36.py is keyed on neither changed thing: both label codes are the folders labels_A and labels_B already hold, and its sigma is the fixed 5.5 fixture, not a computed sigma. labels_summary.json stays that of 11-04 14:28 MST (0 cells).

**Early-close and FD2 dates: the synthetic calendar holds neither.** The generator writes 52 dates, 2023-01-10..2023-03-24, and both builders keep the real grains calendar (synth_source36.py docstring). session_intervals on all 52: 2 intervals each, 19:00 to 07:45 and 08:30 to 13:20 (calendar_r5.log; calB36's grains() gives the same). build_features36.day_axis on all 52: 0 dates with a previous-session axis, n_prev 0 at most, 0 wall minutes mapped to an earlier mark (axis_r5.log). The same test over the 816 program dates finds the known ones, so it is able to find them: early close 2020-12-24, 2021-11-26, 2022-11-25, 2023-11-24; single interval 2021-07-06, 2021-11-26, 2022-07-05, 2022-11-25, 2023-07-05, 2023-11-24, 2023-12-26, 2024-01-02. None lies in the span. The two weekdays the span skips, 2023-01-16 and 2023-02-20, are holidays and not trade dates. Excluded inside the span: 2023-02-16 (roll) and 2023-02-17 (after roll), not closures. The earliest date the run's day files reach is 2023-01-12, so no lookback touches an early-close date either.

**R-S9-5, -6, -7 and -8 are not exercised by this run.** Only the fixers' unit tests and the real compare carry them. The same holds for R-S9-9, R-S9-11 (c) and R-S11-2, which also act only at closed marks or on FD2 axes. Those unit tests (pipeline/tests/test_feat36_rs9.py, implB/tests/test_rulings_s9.py) are outside tests_b3 and tests_b4, so step 6 below did not run them.

LT12 r5 (`lt12_cross36.py --out b4_runs/LT12_r5.json`, 00:50:07-00:50:11 MST): 32 cases, 96 checks, 96 agree, 0 mismatches, 0 errors; REF, A and B 32 of 32 each. The JSON equals LT12_r4.json as parsed, so no case changed and TestFix_lt12_r4.md gets no block.

pytest (`uv run pytest -q -p no:cacheprovider -rfEs` on tests_b3 and tests_b4, the brief's command plus -rfEs to show any reasons, at nice 10, 00:50:21-00:51:19 MST): **104 passed, 0 failed, 0 skipped** (tests_b3 12, tests_b4 92; test_synth36_features.py with TAG = "_r5").

Note: meta.json records synth_source36.py as sha256 d388f09e...; the file is now 4aca3e9d... (mtime 10-29 20:01:45, after the 19:51 generation). This is not new in r5: the mtime predates r3 and r4 (it falls in the same minutes as r2, which I did not order to the second), and the cause is not traced (the file is untracked, so git holds no earlier copy). synth_streams36.py matches meta.json. The zl/ and bars/ data were not regenerated.
