# FeatureCoder2 progress (Stage E.36 B2, Coder-B features; re-spawned worker)

One line per milestone; times from `date` (America/Vancouver).

- 17:26:41 PDT: predecessor stopped by a usage limit (lead's note). On disk: calB36.py, dropsB36.py, bookB36.py, barsB36.py.
- 2026-10-29 19:10:54 PDT: re-spawned worker started; read brief, RULES36, INTERFACE36, protocol sections, E.33 readings 1-213 and the cited appendix entries; all four predecessor files parse (ast) and were read in full.
- 19:24:24-19:24:49 PDT (test-file mtimes; each run followed its file): sigma code tested (tests/test_featB36_sigma.py 4 passed, tests/test_bookB36_asof.py 2 passed: hand cases).
- 19:24:58-19:26:30 PDT: B3 build run 1 (code_sha12 538af54ecda7): 20 targets + 299 history dates = 319 day raws, rc 0, 92 s wall.
- 2026-10-29 19:26:56 PDT: **sigma for LabelCoder2**: DERIVED/implB/features/538af54ecda7/_day/<D>.json = /mnt/large-storage/market_data/PropExperiment/derived/e36/implB/features/538af54ecda7/_day/ (20 B3 dates; sigma_zl non-null on 20 of 20). Field `sigma_zl` (ZL ticks). If the sigma code changes later, a line below says so; a new code_sha12 from other edits does not change sigma unless noted.
- 19:36:25 PDT: tests written: tests/test_bookB36_f10.py (9), test_dayB36_windows.py (5, incl. G1 truncation invariance), test_featB36_features.py (10), test_calB36_bars.py (7), test_featB36_lateopen.py (2), plus sigma (4) and as-of (2); implB folder 113 passed (incl. LabelCoder2's). Code sha unchanged: 538af54ecda7.
- 19:37:07 PDT: LT1 smoke (2022-01-28, cutoff at row 100): rows 0-100 identical to production; peak probe 620 MB RSS on 2021-01-04; work/timing_featB.md written.
- 19:39:06 PDT: tests/test_featB36_more.py (2) added; readings file updated with the B3 counts and the FeatureCoder2-3 (d) effect (878 cells).
- 19:39:48-19:41:39 PDT: B3 build run 2 under the FINAL code (code_sha12 ff998a905347; build_featB36.py docstring only changed): 319 day raws, 20 targets, rc 0, 110 s wall.
- 2026-10-29 19:42:13 PDT: run 2 equals run 1 on all 20 B3 dates (day stats incl. sigma_zl, and the feature tables, identical). **sigma code unchanged.** Final directory for LabelCoder2 (same sigma values as 538af54ecda7): /mnt/large-storage/market_data/PropExperiment/derived/e36/implB/features/ff998a905347/_day/ ; the 538af54ecda7 directory stays in place.
- 2026-10-29 19:42:32 PDT: done; returning to the lead (readings final, holdout sealed_ok, REGISTRATION.md 0 bytes).
- 20:20:55 PDT: lead rulings R-B3-F1, R-B3-F3, R-B3-F4 applied in bookB36.py and dayB36.py (# READING R-B3-F*); tests/test_rulings_b3.py (10 hand cases) added; implB/tests 125 passed.
- 20:20:55-20:23:08 PDT: B3 build run 3 under the ruled code: code_sha12 **055a6b743dcc**, 319 day raws + 20 targets, rc 0, 132.8 s. Output: /mnt/large-storage/market_data/PropExperiment/derived/e36/implB/features/055a6b743dcc/
- 2026-10-29 20:26:05 PDT: vs ff998a905347: F10_8 110 cells changed (all from R-B3-F1's minimum), every other column 0; **sigma unchanged** (sigma_zl/zs/zm, l13, segment, fronts identical on 20 of 20). LabelCoder2 may read sigma_zl from either directory. Readings file and timing file updated.
