# B4 leakage, pipeline and data tests (protocol v1.1 P4.1) on real data: TestCoder's part

TestCoder-OpusXHigh, Stage E.36, 2026-10-29 (times PDT from `date` and file mtimes). Tests and drivers live in
reports/stage_e36_briefs/work/pipeline/tests_b4/; run outputs in work/b4_runs/ and DERIVED/b4/. RULES36 rule 4: real-data
results below are counts only (labels are read only as row_ok, entry_ok, t_ns, span_end_ns and entry_ns). Readings:
work/TestCoder_readings.md (TestCoder-1..10). The shared tests_b4/ folder also holds SynthTestCoder's files
(synth_streams36.py, oracle_labels36.py, run_synth_labels36.py, synth_source36.py, test_synth36_streams.py): not mine;
one of its tests failed at 19:52:59 while that worker was editing it (b4_runs/pytest_tests_b3_b4_r1.log).

## Results

| LT | What ran | Counts | Status |
|---|---|---|---|
| LT2 span | lt2_span36.py, run r1 19:34:57-19:35:13 (FH, b4_runs/LT2_fh_r1.json) and r2 (all five labels, final trees; b4_runs/LT2_r2.json): every kept row of A (labels 04a866e75225) checked against B's book (labB36_book) and calendar (labB36_cal), and B's rows (2f79e9945403) against A's book (lab36.replay_mbp1 on data36.load_zl) and cal36; entry minutes against the entry rules; removed rows and non-entry minutes that no rule explains; feature rows' t_ns (A 2dd55ec363f4, B ff998a905347) | r2: 43,486 kept rows = 21,743 a side (F15 4,687, F30 4,353, F60 3,663, T15 4,687, T30 4,353), 43,486 entry minutes; 0 violations of every row rule and entry rule; 0 unexplained removals or non-entry minutes; the two calendars agree on 20/20 dates (fronts, releases, limits, exclusions, bounds); the two books agree on 3,466,752 updates (times, two-sidedness, touch prices); feature rows 5,260 a side, 0 bad t_ns | PASSED on the 20 B3 dates |
| LT4 clock | test_lt4_clock36.py on hand-built ZL MBP-1 tapes (hb36.py) through BOTH label implementations and data36 | 34 passed: a record with ts_recv <= t + L but ts_event later is used, one 1 ns after t + L with an earlier ts_event is not; exit updates exactly at t + h + L used, 1 ns later not; TB barrier by ts_recv (an update received 1 ns after the vertical with ts_event inside is not a barrier; one received exactly at it is); tapes in ts_event order give identical tables; grids = 08:35 CT + i min with 278 - h minutes on CST, CDT and both 2023 change weeks (both label codes and cal36.grid_ns); both P1.2 drop functions keep ts_recv < ts_event records; A and B tables equal on every LT4 tape | PASSED (labels and data36). The feature half of LT4 is LT1's job (feature cut-offs) |
| LT7 simulator causality | lt7_causality36.py (prepared): seed-1 null proof fold models (E36-LF15<g>, E36-LT30<g>), the 200 LT1 times, production vs truncated decision and fills (lab36), per-pair accounting | synthetic test (test_lt7_causality36.py, 7 passed): clean inputs 0 failures with every (draw, configuration) pair counted; a planted feature leak flips decisions, planted entry_ok and entry_ns table errors and a look-ahead fill are caught | READY; needs the proof run's seed-1 models and LT1's rebuilt rows (lead runs it) |
| LT11 fronts | lt11_fronts36.py (prepared): window instrument ids per F09 feature, L1.3 fit samples, segment breaks, ZL front changes as P1.4 rolls, per-family flag-0 shares by cause | synthetic test (test_lt11_fronts36.py, 7 passed). Calendar part run now (cal36 and labB36_cal): 25 ZL front changes on the 816 dates (DF34 section 5: 25), identical in both calendars; every change date and its next trade date excluded in both: 0 violations | READY for the full feature store (lead runs it) |
| LT12 F10 hand values (cross-run) | lt12_cross36.py with lt12_adapters36.py: A (feat36 stream_day + features_day), B (bookB36 qi1s, batch_removals + TestCoder's 5-minute window sum) and a reference computation, on TestCoder's 9 hand streams (lt12_cases36.py: B1 rise-then-fall, increase, decrease, both zero, old change; B2 both placements, next-batch reduction, side N), FeatureCoder's 4 (test_feat36.py) and FeatureCoder2's 8 (test_bookB36_f10.py, times moved onto a trading day) | run r1 (b4_runs/LT12_r1.json): 21 cases x 3 adapters, 63/63 equal to the hand values, 0 errors | PASSED. Note: no LT12 case holds two updates at one ts_recv, the B3 cause 1 of F10_8 (B3_agreement.md) |
| LT1 truncation | lt1_truncation36.py with lt_common36.py (both builders' own CLIs; A `build_features36.py --cutoff-ns t --prior recompute --root <scratch>`, B `build_featB36.py --dates D --cutoff-ns t --out <scratch>`); driver tests with a stand-in builder (test_lt1_lt8_drivers36.py) | timing run 20:03:13-20:04:22 on the first 3 official draws on B3 dates (draws 84, 118, 124; b4_runs/LT1_timing_draws.json, DERIVED/b4/lt1/timing_r1/): A 3/3 pass (43 columns within G7, t_ns equal), 13.9-18.4 s a draw, projection 53 min for 200 at 1 process; B 3/3 pass, 4.7-5.0 s a draw, projection 16 min. A writes only rows <= t; B writes rows after t too (115, 237, 1; reported only) | TIMED; the 200-draw run waits for the final code and the full builds (lead) |
| LT8 bar timing | lt8_bars36.py recompute through lt_patch36.py (bars stamped >= t deleted, then >= t - 1 min; book untouched) and count (the P4.1 share; READING TestCoder-3) | timing run ended 20:07:53 (after LT1's at 20:04:22) on the first 3 official LT8 draws on B3 dates (draws 3, 10, 17; b4_runs/LT8_timing_draws.json, DERIVED/b4/lt8/timing_r1/), builders' own CLIs without a cut-off, --processes/--workers 1: A 3/3 pass and B 3/3 pass: run 1 (bars stamped >= t deleted) equal to production in 43/43 columns; run 2 (rule-B bar deleted too) equal in every non-bar column, with 48 F09 cells changed per implementation (14, 17, 17: the test's power); the patch reached every bar read (A 2,511-2,517 loader calls a run, B 1,695-1,701), including cal36's and B's whole-store bar-id and segment tables, so every bar at or after the deletion instant on ANY date was hidden (stricter than the text). Run time 10.3-26.7 s; projection for 200 draws x 2 runs at 1 process: A 120 min, B 89 min. Count report: probe on 3 dates (2021-08-04, 2022-07-19, 2024-01-22) 0.4 s: 789 grid minutes, 789 with a T record in the rule-B bar by ts_event and by ts_recv, 0 with the last T record (by ts_event) received after t | TIMED; the 200-draw recompute and the 796-date count report wait for the lead |

Test suite (TestCoder's files only): 80 passed at 19:53:21 (b4_runs/pytest_testcoder_r1.log) and again at 20:07:28
after the LT12 adapters and the recursive table lookup were added (b4_runs/pytest_testcoder_r2.log).

## Pending (the lead messages to run them)

- LT1 on all 200 draws (A and B) and LT8 recompute on all 200 draws, on the final code after the full builds.
- LT8 count report on the 796 OOF dates (probe: 3 dates in 0.4 s at 1 process; about 2 minutes for 796).
- LT7 (needs the seed-1 proof models and LT1's A rows: DERIVED/b4/lt1/<run>/A_rows.parquet).
- LT11 on the full feature store (A and B).
- LT2 on the full label store after C1 (same script; the B3 run covers the 20 dates).
- B3 re-run (r3) on any builder changed by the lead's rulings.

## Run r3 (final code, lead session 6)

LTRunner-SonnetHigh, 2026-11-04 (times MST from `date`). Stores: A_FEAT = derived/e36/features/b6c0249d60c7, B_FEAT =
derived/e36/implB/features/d9190daf0083. Templates exactly as in brief_LTRunner.md (T_LT1_A, T_LT1_B, T_LT8_A, T_LT8_B);
no flag needed correcting. All runs at nice 10, one at a time, `free -m` available memory 8.4-8.5 GB before each. Logs in
work/b4_runs/ (each ends with rc and date). Counts and shares only (rule 4).

| Test | Command (repo root) | Result | Status |
|---|---|---|---|
| LT1 smoke | lt1_truncation36.py --run smoke_s6 --draw b4_runs/LT1_timing_draws.json, A and B templates, --a-prod A_FEAT --b-prod B_FEAT; 15:09:17-15:10:58, rc=0 (LT1_smoke_s6.log) | A 3/3 pass, B 3/3 pass; columns outside G7: 0; rows after t: A 0 draws, B 3 draws (as in timing r1; reported only); mean 28.2 s a draw for A (projection 94.1 min for 200 at 1 process, slower than r1's 53 min while a sibling job ran), 5.4 s for B (18.0 min) | PASSED |
| LT8 smoke | lt8_bars36.py recompute --run smoke_s6 --draw b4_runs/LT8_timing_draws.json, T_LT8_A and T_LT8_B; 15:11:03-15:13:48, rc=0 (LT8_smoke_s6.log) | A 3/3 pass, B 3/3 pass; run 2 changed 48 F09 columns in each implementation (as r1); projection for 200 draws: A 145.6 min, B 37.0 min | PASSED |
| LT11 A | lt11_fronts36.py --features A_FEAT --out b4_runs/LT11_A_r3.json; 15:13:55-15:14:14, rc=0 | 796 OOF dates, 209,348 rows, 0 violations (window 0, l13 0, segment 0, roll 0), 25 ZL front changes, 0 missing day files; flag-0 row shares F09c 0.24745, F09p 0.15128; dates with flag 0 on every row 0.15075 (both families) | PASSED |
| LT11 B | same with B_FEAT, LT11_B_r3.json; 15:14:18-15:14:37, rc=0 | 796 OOF dates, 209,348 rows, 0 violations (0/0/0/0), 25 ZL front changes, 0 missing; flag-0 row shares F09c 0.24791, F09p 0.15177; dates-all-rows 0.15075 | PASSED (row shares differ from A in the third decimal: B has slightly more flag-0 rows; not investigated, the lead decides) |
| LT8 count | lt8_bars36.py count --dates oof --out b4_runs/LT8_count_r3.json --procs 2; ended 15:14:58, rc=0 | 796 dates, 209,348 grid minutes; by ts_event: 208,788 minutes with a bar-B T record, 122 with the last T record received after t; by ts_recv: 208,788 bar minutes, 0 after t; 17.4 s | REPORTED (the 122 by-ts_event cases are the lead's to rule on) |

Long-run commands (written, not run): b4_runs/LT_long_commands_s6.sh (LT1 A r3a, LT1 B r3b, LT8 recompute A r3a; bash -n
clean; default draw files LT1_draw.json and LT8_draw.json; logs b4_runs/LT1_r3a.log, LT1_r3b.log, LT8_r3a.log).
LT8 recompute for B is not in the brief's list of three (37 min projected at 1 process); the lead adds it if wanted.

## Run r5 (final code, lead session 11)

LTRunner-SonnetHigh, 2026-11-05 (times MST as printed by `date`). Stores: A_FEAT = derived/e36/features/bf1ff5ecb006,
B_FEAT = derived/e36/implB/features/a7a3cff0a685. Templates exactly as in brief_LTRunner.md (T_LT1_A, T_LT1_B, T_LT8_A,
T_LT8_B); no flag needed correcting. All runs at nice 10, one at a time, `free -m` available memory 8.1-8.2 GB before each;
a sibling job ran during the smoke runs (timings below are with it). Logs in work/b4_runs/ (each ends with rc and date).
Counts and shares only (rule 4). The LT8 count report was skipped by the lead's note (no bar code changed; R-S9-4 stands).

| Test | Command (repo root) | Result | Status |
|---|---|---|---|
| LT1 smoke | lt1_truncation36.py --run smoke_s11 --draw b4_runs/LT1_timing_draws.json, A and B templates, --a-prod A_FEAT --b-prod B_FEAT; 00:43:56-00:47:07, rc=0 (LT1_smoke_s11.log) | A 3/3 pass, B 3/3 pass; columns outside G7: 0; rows after t: A 0 draws, B 3 draws (as in r1 and r3; reported only); mean 51.61 s a draw for A (projection 172.0 min for 200 at 1 process), 11.57 s for B (38.6 min) | PASSED |
| LT8 smoke | lt8_bars36.py recompute --run smoke_s11 --draw b4_runs/LT8_timing_draws.json, T_LT8_A and T_LT8_B; about 00:47:12-00:51:29, rc=0 (LT8_smoke_s11.log) | A 3/3 pass, B 3/3 pass; run 2 changed 48 F09 columns in each implementation (as r1 and r3); projection for 200 draws: A 211.3 min, B 63.9 min | PASSED |
| LT11 A | lt11_fronts36.py --features A_FEAT --out b4_runs/LT11_A_r5.json; 00:51:37-00:52:05, rc=0 (LT11_A_r5.log) | 796 OOF dates, 209,348 rows, 0 violations (window 0, l13 0, segment 0, roll 0), 25 ZL front changes, 0 missing day files; flag-0 row shares F09c 0.24795, F09p 0.15178; dates with flag 0 on every row 0.15075 (both families) | PASSED |
| LT11 B | same with B_FEAT, LT11_B_r5.json; 00:52:05-00:52:33, rc=0 (LT11_B_r5.log) | identical to A: 796 dates, 209,348 rows, 0 violations (0/0/0/0), 25 front changes, 0 missing; flag-0 row shares F09c 0.24795, F09p 0.15178; dates-all-rows 0.15075 (r3's third-decimal gap between A and B is gone) | PASSED |

Long-run commands (written, not run): b4_runs/LT_long_commands_s11.sh (LT1 A r5a, LT1 B r5b, LT8 recompute A r5a; bash -n
clean; default draw files work/LT1_draw.json and work/LT8_draw.json; logs b4_runs/LT1_r5a.log, LT1_r5b.log, LT8_r5a.log).
Projections at 1 process with a sibling job, from the smoke timings: LT1 A 172 min, LT1 B 39 min, LT8 recompute A 211 min
(LT8 recompute B, not in the list, 64 min).

## Run r5 long (final code, lead session 12)

Lead, 2026-11-05 (times MST from `date`). Commands: work/lead_s7/run_chain_LT_s11.sh, work/lead_s7/run_LT8_s11.sh. Counts only (rule 4).

| Test | Log, output | Result | Status |
|---|---|---|---|
| LT1 A r5a | b4_runs/LT1_r5a.log, DERIVED/b4/lt1/r5a/; ended 02:37:00, rc=0 | 200 of 200 pass; columns outside G7: 0; rows after t: 0 draws; 30.06 s a draw | PASSED |
| LT1 B r5b | b4_runs/LT1_r5b.log; 02:37:51-03:02:39, rc=0 | 200 of 200 pass; columns outside G7: 0; rows after t: 200 draws (B writes them; reported only); 7.39 s a draw | PASSED |
| LT7 r5a | b4_runs/LT7_r5a.json, LT7_r5a.log; ended 02:37:51, rc=0 | 3,920 decision checks, 195 decided-trade fills, 784 both-side fills, 578 fill-vs-table checks, 392 entry_ok checks: 0 mismatches; 0 missing inputs; F15 configurations 191 usable and 9 on excluded dates, T30 183 usable, 9 on excluded dates, 8 not in grid | PASSED |
| LT8 recompute A r5a | b4_runs/LT8_r5a.log, DERIVED/b4/lt8/r5a/summary.json; 00:54:41-04:03:07, rc=0 | 200 of 200 pass, no failed draw; run 2 changed 3,058 column cells, all in L1_1-8 and L2_1-9 | PASSED |
| LT8 count r5 | b4_runs/LT8_count_r5.json, LT8_count_r5.log; ended 04:05:40, rc=0 | 796 dates, 209,348 minutes; by ts_event 208,788 bar minutes, 122 after t; by ts_recv 0 after t; every scalar equal to r3 | REPORTED |
| LT2 r5full | b4_runs/LT2_r5full.json, LT2_r5full.log; 04:04:23-04:08:46, rc=0 | 796 dates x 5 labels on both sides: 1,465,470 kept rows and entry minutes, 0 violations, 0 unexplained, 0 calendar-disagreement dates, 0 errors; 209,348 feature rows a side, 0 bad t_ns | PASSED |

LT8's recompute on B ran on 3 draws only at r5 (smoke_s11, 3 of 3; readings R-S12-4). This replaces the "Pending" list above.
