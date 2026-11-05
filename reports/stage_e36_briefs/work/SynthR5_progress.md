# SynthR5 progress (times from date, America/Vancouver)
2026-11-05 00:44:08 MST start; free -m available 7844 MB
2026-11-05 00:44:08 MST step 1a: label code now A 04a866e75225, B 2f79e9945403; labels_A and labels_B hold the same two folders: unchanged. Sigma check waits for step 2.
2026-11-05 00:47:28 MST step 2a: feature run done, rc 0 (2026-11-05 00:44:08 MST start to 2026-11-05 00:47:12 MST end)
2026-11-05 00:48:56 MST step 2b: attribute_f10_36 _r5 done rc 0; features_summary_r5 0 cells in 43 columns, day stats 0, TB 0, plants 800 checked 0 mismatches. Own recount: 0 cells at 1e-12. A r4 vs r5 and B r4 vs r5: 0 cells, exact.
2026-11-05 00:48:56 MST step 1b: sigma on the 30 targets identical r4 to r5 on both sides (A _day json exact; sigma_fixture_B_own_r4 and _r5 byte-equal); the label stage reads a fixed fixture of 5.5. No label code and no sigma changed: run_synth_labels36 not re-run.
2026-11-05 00:48:56 MST step 3: calendar check done (logs/calendar_r5.log): 52 synthetic dates, all 2 intervals ending 13:20; 0 early-close, 0 single-interval.
2026-11-05 00:50:07 MST step 4: TAG set to _r5 in tests_b4/test_synth36_features.py line 20
2026-11-05 00:50:21 MST step 5: LT12 done, 32 cases, 96 of 96 (REF, A, B 32 each), 0 mismatches, 0 errors; b4_runs/LT12_r5.json equal to LT12_r4.json as parsed JSON
2026-11-05 00:50:21 MST step 6: pytest started on tests_b3 and tests_b4, available 7881 MB
2026-11-05 00:52:10 MST step 6: pytest 104 passed, 0 failed, 0 skipped (00:50:21 to 00:51:19)
2026-11-05 00:52:10 MST step 7: Run r5 appended to B4_synth.md; LT12 unchanged, so no block in TestFix_lt12_r4.md. End.
