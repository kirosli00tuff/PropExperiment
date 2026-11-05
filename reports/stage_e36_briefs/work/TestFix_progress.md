# TestFix progress (times from date, MST)
14:52:45 start: read brief, rulings, oracle, LT12 files; holdout unlocks_logged 0.
14:56:18 step 1 done: oracle at R-S5-A3 count times, plants _r3 rerun 800 cells 0 mismatches (was 12), table TestFix_oracle_r3.md, superseded copy kept.
14:56:18 step 2 edit: TAG _r4 set in test_synth36_features.py; _r4 outputs checked at the end.
14:56:18 step 3 hand values written (lt12_cases36.py: 5 probes as in B3_agreement r3, 4 R-S8-1 cases; no LT12 run yet since editing); REF and adapter_b edited.
14:59:21 step 3 done: 9 discriminating cases in lt12_cases36.py (5 probes, 4 R-S8-1), ref_qi1s rewritten, adapter_b on every_update; 21 first cases unchanged.
14:59:21 step 4 done: LT12_r4.json 30 cases 90 checks 90 agree; REF, A, B 30 of 30; table TestFix_lt12_r4.md; bookB36 009c81cd0b00 holds the R-S8-1 change.
14:59:21 step 5: tests_b4 89 passed 3 skipped at 14:58:45 (log TestFix_scratch/pytest_tests_b4.log); the 3 skips are test_synth36_features, _r4 not built yet.
15:01:01 follow-up done: 2 no_change_shared_ts cases promoted (lead ruling), LT12_r4.json 32 cases 96 checks 96 agree; test_lt12_cross36 6 passed; table updated; tests_b4 not re-run (lead re-runs it).
