# FixCoderA (E.36 lead session 3; rulings R-S3-E11, E16, E17, E88 on pipeline A) progress

One line per step, times from `date` (America/Vancouver).

- 2026-10-29 21:08:31 PDT started; read brief, RULES36, rulings (protocol_readings B3 + ruling-sheet sections), sheet E11/E16/E17/E88, protocol 355-445, FeatureCoder readings/progress, feat36.py (sweeps, refills, L1.7, _context). Base code 5be8b08cb94a. free -m: 8.4 GB available.
- 2026-11-04 03:12:42 MST restart (lead session 4): first attempt cut by usage limit after reading only; no file but this one changed. Re-reading and continuing.
- 2026-11-04 03:25:04 MST code edits for R-S3-E11 (set_test_points, single test), E88 (ncwin, rf_cand classes), E16 (bars_one_id in vrel), E17 (wall_is_open for C.3/C.4/F10.7) in feat36.py; ruff clean; base backup work/FixCoderA_scratch/feat36_5be8b08cb94a.py
- 2026-11-04 03:29:40 MST tests: tests/test_feat36_rs3.py new (10 tests: E11 x4 incl. set_test_points unit and the reports-only late stat, E88 x3, E16 x1, E17 x2); test_feat36.py one L1.7 assertion changed (it encoded the overruled FeatureCoder-11); 51 passed on the new code; all 10 new tests fail on the 5be8b08cb94a backup (8 on a value or count, 2 on new names), via work/FixCoderA_scratch/run_old.py
- 2026-11-04 03:30:05 MST B3 20-date build started on code_sha12 d84569e4603f (--dates b3 --processes 2, nice 10; free 11.3 GB avail, load 0.9); log work/FixCoderA_scratch/build_d84569e4603f.log
- 2026-11-04 03:33:35 MST build d84569e4603f done rc=0 (pass 1 319 dates 192.8 s, pass 2 20 dates 8.5 s, 5,260 rows)
- 2026-11-04 03:34:38 MST d84569e4603f vs 5be8b08cb94a: 0 changed cells (46 columns x 5,260 rows), _day sigma/fronts/segment/l13/refs equal on 20/20; 319-date stream totals identical (sweeps 1,564,997/1,560,948, refills 802,805; 51 multi-batch sets; sw_bad, rf_bad 0). Added report-only stat sets_multi_straddle_mark (FixCoderA-3) -> code_sha12 7017fed5ef61; 51 tests pass; rebuild of the 20 B3 dates starting (free 11160 MB)
- 2026-11-04 03:38:36 MST build 7017fed5ef61 done rc=0 (pass 1 199.5 s, pass 2 6.7 s): vs 5be8b08cb94a 0 changed cells, _day equal on 20/20; 319-date totals as d84569e4603f; sets_multi_straddle_mark 0 (51 multi-batch sets on 39 dates). DC3 r2 starting.
- 2026-11-04 03:38:50 MST DC3 r2 done (dc3.py d63c0e8d4fc6ee9f unchanged, run through FixCoderA_scratch/run_dc3_r2.py): dc3_counts_r2.json byte-identical to dc3_counts.json (sha256 c253bb0c9eaa9753); 0 changed bucket cells. E17 probe starting.
- 2026-11-04 03:40:01 MST E17 probe: 4 early-close dates x 52 closed decision minutes, all 208 with a defined M_ZL from a closed-time update (FixCoderA-4). Readings section 'R-S3 fixes (FixCoderA)' appended to FeatureCoder_readings.md (FixCoderA-1..4).
- 2026-11-04 03:40:22 MST DONE. Final code_sha12 7017fed5ef61; tree /mnt/large-storage/market_data/PropExperiment/derived/e36/features/7017fed5ef61/ (superseded own: d84569e4603f). 51 tests pass.
