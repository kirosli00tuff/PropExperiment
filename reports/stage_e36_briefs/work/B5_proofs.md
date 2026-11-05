# Stage E.36 B5 synthetic search proofs (protocol v1.1 P4.2)

Written 2026-10-29 22:16:28 PDT by run_proofs36.py from /mnt/large-storage/market_data/PropExperiment/derived/e36/proofs. Thresholds at N = 1038 (P0.4: the proofs run at the thresholds of P7.2). Configurations: S_pool x {F15, T30} x 10 grid points (20 per seed, 120 fits). Plant: F10_1 (OFI_5, the lead's declaration), beta = 0.6224 ticks per minute per unit of the latent z (synth36; generator equations in synth36.py's docstring and ProofCoder_calibration.json). The plant is the only source of signal; under it the ZL path features (L1, L2.7-L2.9, F10.4-F10.6, F10.12) carry derived information from the planted drift, so their weight in a planted fold model is not a leak (as E.33 ProofReview N1). The oracle (P3.5 with the true class probabilities and the class-level means) is a calibration anchor, not a ceiling (E.33 ProofReview N3). P4.2's figures after P0.4: P(at least 14 of 20) = 0.91 at a per-seed power of 0.8 and P(at least 2 of 20) = 0.26 at a true rate of 0.05 (binomial, independent of N); P7.2's joint select-and-pass probability 0.898 and selection alone 0.905 at a realised daily Sharpe of 0.25 and N 1038. If the registered N differs from 1038 the proofs are not rerun (E.32 P4.2).

Code sha256 (run manifest): `{"cal36.py": "fcc4e1274886cfa49852c4c3bc9480b7d6fe391625a392298a4044afd0bb4d01", "data/__init__.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "data/calendars/__init__.py": "a13255d8f91a806aa8c056ce2a4014d9eedfbbd969ec4e467ad8d6a295a7b86a", "data/calendars/grains.py": "a685731be437412fa8dcb9120f0f37392112d6b4d41a781db393351a38f7806f", "data/cme_calendar.py": "61218c13635ca73558fcf6ff73884e7cd6f09d5f5f5ceb0d7d7abd28ad968c89", "data/config.py": "74f509314ced19a1959f7c55c4b9057244b135fa820b05912ccc98a32c438372", "data/group_session.py": "2ed48dda5833eab49196684231da5d7829d1810014c9d28d63351c5fce47308b", "data/holdout.py": "a8df5d63d78604853781de5fcce94acd077b06f76b3f83e48767a6c4e98cc129", "data/intervals.py": "c7b22bfcbef68ea63d189115c32509331c610ff323d82180e6a0165620f47bf0", "data/research_bars.py": "c974fb21a01d053ee98219ab241d71151a04be68e1355b1c3af8ae40972e09a5", "data/session.py": "4f4196451b9470ec04db250a73362df247fbe53418bc0b069df10cd4663959d0", "data/splits.py": "cf2e0ca4adc174f4d7bd3a039169d435fb93cb23030e63a1ed318c7fb0a08b5a", "data36.py": "cf576d7d331e5516cc7eb6a4446be06b6a0d023337bb1367b7450745bdd9d87e", "funnel/__init__.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "funnel/multiple_comparisons.py": "6666cf229b981f8c1d29e6eb7b6b042953a39b7abce8e721bda9335552dd772f", "funnel/null_generator.py": "4537e5ba77c2d3376114e43e64b623bea76096c4f3f562f3cbf7306c47375346", "funnel/power_gate.py": "bf5aac6e6b131adcf72f0c9e802b2ec9afddf8c7c4c37cce683a272a0c52ed06", "funnel/quality_generator.py": "b57a693a8b648c6ca218930d3b32e8e47f04e88882fdbc7e7b324fdd3f4420d3", "funnel/simulator.py": "f4e093318c34bb562da7f8c54bfe19b77f153887190141ac3ad1eb4a99dabaa8", "guard36.py": "e8e75cbcaa00857d021baad928378dd622add4b34bf4d67ab69f354038370e57", "reports/stage_e31_briefs/work/pilot/kalgo31.py": "ca2016e7eed619e6a17da755256474f402c477a1c30e12fdf9aea334dc124676", "reports/stage_e31_briefs/work/pilot/mbo_book31.py": "619622865fff5a3d4bbe59e9fa4197b24626457450536e854ce0e1eac415b9b5", "reports/stage_e31_briefs/work/pilot/measure31.py": "61ff83fd668334886343b0166bb2b0e7a24c61208004d41f82284792da999059", "reports/stage_e31_briefs/work/pilot/measure31_core.py": "2277a92c0f30fe95ff1b9f0648007fc8073eff7a08e49a8b0a1e687791d62632", "reports/stage_e32_briefs/protocol/p7_final.py": "3db06f1276bf949529cb8b0d5f3e07c3d155db13fdb819666a7c51377385e828", "reports/stage_e32_briefs/protocol/p7_thresholds.py": "5d3590197bbc19ea2c48070910509f7fe976524ec39b9ad41e65af148b22d219", "rules/__init__.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "rules/xfa_rules.py": "c7a4a3750704210e4fdb8cee7664384e336cd7c117c592d8d9e4d5b77af54557", "run_proofs36.py": "2ac005a950fcb68d499c2bc6f072f1d78eba52a7abb0d43c27f3417324e37894", "run_search36.py": "f12fb11b595eec0149190193e4022c608dab9e58951322c9d2b3440c047c90e2", "screening/__init__.py": "38ca2f8eb4533a787d7307bd6fb3dece196c5a550b7229ac8b51d42074a47195", "screening/drift.py": "41d18d47feb61cb09005e98513780a071461f0d7eda5cca2efed97b52104329b", "screening/harness_freeze.py": "65b03bc2978e488f78ef6b82b84fc62f2c24ea6a51282db9697094940d26030d", "screening/runner.py": "da1612ef6b6056db1a72bd22a6292fbec18426804cae418a898797db08a1eee9", "screening/stage_e_stats.py": "ce87604b044afcceef722a952e81ab43b3fbe4b31616030480d8156839e0a0a4", "screening/stage_e_stats_power.py": "fcceb8e8ad1f80f45583d9223848dc860c5e5e52f730087e4a47311bf46521b0", "screening/stage_e_stats_start.py": "c6156b7f68c8c53df6b7b7bd0da53c1c0e86c57bbc7d77f609595f5d1890ba59", "screening/stage_e_stats_units.py": "2e48d220e4219c60ddf31c7875dbda05d7abf7c16faa8c993d26a424c855489b", "screening/stage_e_verdict.py": "54e10a296f4988d9f3ea303823e0e41dc26a2d32316c862c0dc2a4b7b53a6955", "screening/trips.py": "157062100644ea8526dab16c179e8e5ef9ba27347f33d72516167986f06b40ec", "search36.py": "04dba70a99b752a02dee783329b0e772a1ff1fa29651a53251c8341cea27f774", "select36.py": "00214d5780f098b6356669c54857eab315e8c8d799477e036bc6f0cfa290e4eb", "sim/__init__.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "sim/costs.py": "af3a21c97184da50dfec62fde200137b66e2cdcb878db3d0f569b74819609221", "sim/engine.py": "2f5f11b19e0f9e84551be89b60b9a3023ce7ddd3594f78d837e3cad79e4e735d", "sim/fill_model.py": "709d48928cb3e826a8cc57c7d2e9cfc4a2181e084c3b3607012bc550c7aeaab3", "strategy/__init__.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "strategy/interface.py": "defdd336ca02a6edb8bffbd27bf98d0e82358cc977b5cb19ff60948a4e9d64e7", "synth36.py": "1eb9d7c0a144d5795b57faaa47d9838331b4289d1b52f10969a5ac9d950f8f70"}`
Engine PIPELINE_SHA (manifest): `44fb49e382517ac01162f15f6031797350841e256a0e5fd451d578c679d51060`; versions (manifest): `{"lightgbm": "4.7.0", "numpy": "2.5.3", "pandas": "3.0.5", "pyarrow": "25.0.1", "python": "3.12.13", "scipy": "1.18.1", "sklearn": "1.9.1", "uv_lock_sha256": "7fecbfa47327208882aa67d8141994187a597f325bdcbb17cbb2d7eb6cdb459d"}`
run_proofs36.py that wrote this summary: `2ac005a950fcb68d499c2bc6f072f1d78eba52a7abb0d43c27f3417324e37894`
Starts (manifest): 2026-10-29 20:06:14 PDT seeds [1, 101, 2, 102, 3, 103, 4, 104, 5, 105, 6, 106, 7, 107, 8, 108, 9, 109, 10, 110, 11, 111, 12, 112, 13, 113, 14, 114, 15, 115, 16, 116, 17, 117, 18, 118, 19, 119, 20, 120]

Columns: Tier A members; failed fits = configurations that failed (P5; they fail G1 and have no series); the best configuration over all (P8 total order, gates ignored, among configurations that traded: E33:Q9) and its SR_d; the funnel in order G1 / G1..G2 / ... / G1..G5 (and each gate alone); search wall minutes.
Counting rule (E.33 ProofReview SF1, compiled P12): a seed with any failed configuration is never a clean empty Tier A. Null: it counts against the proof together with the seeds whose Tier A is non-empty. Planted: it does not count toward the pass count, even with Tier A non-empty. Both raw counts are printed.

## Null seeds

| seed | Tier A | failed | best | best SR_d | funnel | search min |
|---|---|---|---|---|---|---|
| 1 | - | failed fits: 0 | LF15L100E | -0.0026 | 9 / 0 / 0 / 0 / 0 (alone 9 / 0 / 0 / 0 / 0) | 3.8 |
| 2 | - | failed fits: 0 | LF15L001A | -0.0217 | 9 / 0 / 0 / 0 / 0 (alone 9 / 0 / 0 / 0 / 0) | 3.4 |
| 3 | - | failed fits: 0 | LF15L100E | 0.0093 | 9 / 0 / 0 / 0 / 0 (alone 9 / 1 / 0 / 0 / 0) | 4.3 |
| 4 | - | failed fits: 0 | LF15G2200 | 0.0682 | 8 / 0 / 0 / 0 / 0 (alone 8 / 1 / 0 / 0 / 0) | 3.7 |
| 5 | - | failed fits: 0 | LF15G3200 | 0.0492 | 8 / 0 / 0 / 0 / 0 (alone 8 / 2 / 0 / 0 / 0) | 3.2 |
| 6 | - | failed fits: 0 | LF15G3200 | 0.0534 | 6 / 0 / 0 / 0 / 0 (alone 6 / 1 / 0 / 0 / 0) | 3.3 |
| 7 | - | failed fits: 0 | LF15G2200 | -0.0111 | 6 / 0 / 0 / 0 / 0 (alone 6 / 0 / 0 / 0 / 0) | 3.0 |
| 8 | - | failed fits: 0 | LF15G2050 | 0.0653 | 6 / 0 / 0 / 0 / 0 (alone 6 / 2 / 0 / 0 / 0) | 3.0 |
| 9 | - | failed fits: 0 | LF15L010A | -0.0076 | 8 / 0 / 0 / 0 / 0 (alone 8 / 0 / 0 / 0 / 0) | 2.9 |
| 10 | - | failed fits: 0 | LF15L010E | 0.0116 | 9 / 0 / 0 / 0 / 0 (alone 9 / 1 / 0 / 0 / 0) | 2.8 |
| 11 | - | failed fits: 0 | LF15G2050 | 0.0553 | 5 / 0 / 0 / 0 / 0 (alone 5 / 2 / 0 / 0 / 0) | 2.8 |
| 12 | - | failed fits: 0 | LF15G3050 | 0.0355 | 7 / 0 / 0 / 0 / 0 (alone 7 / 1 / 0 / 0 / 0) | 3.2 |
| 13 | - | failed fits: 0 | LF15L010A | -0.0161 | 9 / 0 / 0 / 0 / 0 (alone 9 / 0 / 0 / 0 / 0) | 2.6 |
| 14 | - | failed fits: 0 | LF15L010E | 0.0070 | 9 / 0 / 0 / 0 / 0 (alone 9 / 1 / 0 / 0 / 0) | 2.7 |
| 15 | - | failed fits: 0 | LF15L010E | -0.0110 | 7 / 0 / 0 / 0 / 0 (alone 7 / 0 / 0 / 0 / 0) | 3.0 |
| 16 | - | failed fits: 0 | LF15G2050 | 0.0077 | 9 / 0 / 0 / 0 / 0 (alone 9 / 1 / 0 / 0 / 0) | 2.7 |
| 17 | - | failed fits: 0 | LF15G2050 | 0.0266 | 5 / 0 / 0 / 0 / 0 (alone 5 / 1 / 0 / 0 / 0) | 2.8 |
| 18 | - | failed fits: 0 | LF15G2050 | -0.0082 | 9 / 0 / 0 / 0 / 0 (alone 9 / 0 / 0 / 0 / 0) | 3.3 |
| 19 | - | failed fits: 0 | LF15G3200 | -0.0078 | 7 / 0 / 0 / 0 / 0 (alone 7 / 0 / 0 / 0 / 0) | 2.7 |
| 20 | - | failed fits: 0 | LF15G2050 | 0.0196 | 9 / 0 / 0 / 0 / 0 (alone 9 / 3 / 0 / 0 / 0) | 3.5 |

- Seeds run: 20 of 20. Tier A non-empty: 0; seeds with any failed configuration: 0; counted against the null proof (either): 0 (P4.2 criterion: the null proof fails at 2 or more of 20).
- Seeds with at least one failed configuration (P5): 0.
- Best SR_d over seeds: min -0.0217, median 0.0085, max 0.0682; values [-0.0217, -0.0161, -0.0111, -0.011, -0.0082, -0.0078, -0.0076, -0.0026, 0.007, 0.0077, 0.0093, 0.0116, 0.0196, 0.0266, 0.0355, 0.0492, 0.0534, 0.0553, 0.0653, 0.0682].
- SD of the null daily Sharpes centred on each configuration's mean: 0.0395 (df-corrected 0.0405) over 400 (all series; 40 constant no-trade series count as 0) and 0.0408 (df-corrected 0.0419) over 360 non-constant series; reference 1/sqrt(796) = 0.0354 (0.0345 for the uncorrected centred SD over 20 seeds).

## Planted seeds

| seed | Tier A | failed | best | best SR_d | oracle SR_d (F15) | funnel | search min |
|---|---|---|---|---|---|---|---|
| 101 | LF15L001E, LF15L100E, LF15G2200 | failed fits: 0 | LF15L001E | 0.3788 | 0.3886 | 20 / 20 / 10 / 10 / 10 (alone 20 / 20 / 10 / 10 / 11) | 3.9 |
| 102 | LF15L001A, LF15G2200 | failed fits: 0 | LF15L001A | 0.3797 | 0.3392 | 20 / 18 / 10 / 9 / 9 (alone 20 / 18 / 10 / 9 / 14) | 3.3 |
| 103 | LF15L001E, LF15G3050 | failed fits: 0 | LF15L001E | 0.3379 | 0.3252 | 20 / 16 / 10 / 10 / 10 (alone 20 / 16 / 10 / 10 / 11) | 3.6 |
| 104 | LF15L001E, LF15L010A, LF15G3200 | failed fits: 0 | LF15L001E | 0.3511 | 0.3336 | 20 / 11 / 10 / 10 / 10 (alone 20 / 11 / 10 / 10 / 10) | 3.5 |
| 105 | LF15L001E, LF15G2200 | failed fits: 0 | LF15L001E | 0.3841 | 0.3432 | 20 / 19 / 10 / 10 / 10 (alone 20 / 19 / 10 / 10 / 17) | 3.5 |
| 106 | LF15L001E | failed fits: 0 | LF15L001E | 0.3332 | 0.3538 | 20 / 14 / 9 / 6 / 6 (alone 20 / 14 / 9 / 6 / 10) | 4.0 |
| 107 | LF15L001E, LF15G2200, LF15G3050 | failed fits: 0 | LF15L001E | 0.3701 | 0.3424 | 20 / 18 / 10 / 10 / 10 (alone 20 / 18 / 10 / 10 / 15) | 3.0 |
| 108 | LF15L001E, LF15L001A, LF15G3200 | failed fits: 0 | LF15L001E | 0.3155 | 0.2851 | 20 / 20 / 10 / 10 / 10 (alone 20 / 20 / 10 / 10 / 13) | 3.0 |
| 109 | LF15L001E, LF15G2050 | failed fits: 0 | LF15L001E | 0.2935 | 0.2815 | 20 / 13 / 10 / 10 / 10 (alone 20 / 13 / 10 / 10 / 11) | 3.1 |
| 110 | LF15L001E, LF15G2200 | failed fits: 0 | LF15L001E | 0.3019 | 0.2854 | 20 / 11 / 9 / 7 / 7 (alone 20 / 11 / 9 / 7 / 11) | 3.3 |
| 111 | LF15L001E, LF15L001A, LF15G3200 | failed fits: 0 | LF15L001E | 0.3749 | 0.3441 | 20 / 16 / 10 / 10 / 10 (alone 20 / 16 / 10 / 10 / 13) | 2.8 |
| 112 | LF15L001E, LF15G3050 | failed fits: 0 | LF15L001E | 0.3755 | 0.3140 | 20 / 20 / 10 / 10 / 10 (alone 20 / 20 / 10 / 10 / 12) | 3.0 |
| 113 | LF15L001E, LF15G3050 | failed fits: 0 | LF15L001E | 0.3181 | 0.3136 | 20 / 14 / 10 / 10 / 10 (alone 20 / 14 / 10 / 10 / 11) | 2.9 |
| 114 | LF15L001E, LF15L100A | failed fits: 0 | LF15L001E | 0.3686 | 0.3425 | 20 / 20 / 10 / 10 / 10 (alone 20 / 20 / 10 / 10 / 16) | 3.0 |
| 115 | LF15L001E, LF15G3200, LF15L001A | failed fits: 0 | LF15L001E | 0.3456 | 0.3475 | 20 / 20 / 10 / 10 / 10 (alone 20 / 20 / 10 / 10 / 12) | 3.1 |
| 116 | LF15L001E, LF15L010E, LF15G3050 | failed fits: 0 | LF15L001E | 0.3467 | 0.3668 | 20 / 11 / 10 / 7 / 7 (alone 20 / 11 / 10 / 7 / 10) | 3.3 |
| 117 | LF15L010E, LF15G2050 | failed fits: 0 | LF15L010E | 0.3426 | 0.3305 | 20 / 16 / 10 / 10 / 10 (alone 20 / 16 / 10 / 10 / 11) | 3.3 |
| 118 | LF15L001E, LF15G2050 | failed fits: 0 | LF15L001E | 0.3696 | 0.3300 | 20 / 18 / 10 / 10 / 10 (alone 20 / 18 / 10 / 10 / 11) | 3.3 |
| 119 | LF15L001E, LF15G2050 | failed fits: 0 | LF15L001E | 0.3520 | 0.3144 | 20 / 14 / 10 / 9 / 9 (alone 20 / 14 / 10 / 9 / 11) | 3.2 |
| 120 | LF15L001E, LF15L100A, LF15G2050 | failed fits: 0 | LF15L001E | 0.3821 | 0.3867 | 20 / 15 / 10 / 10 / 10 (alone 20 / 15 / 10 / 10 / 11) | 2.7 |

- Seeds run: 20 of 20. Tier A non-empty: 20; seeds with any failed configuration: 0; pass count (Tier A non-empty and no failed configuration): 20 (P4.2 criterion: passes at 14 or more of 20).
- Seeds with at least one failed configuration (P5): 0.
- Oracle SR_d at F15 on the seeds' own series: mean 0.3334 (calibrated target 0.35 in expectation).
- Seeds in which each configuration entered Tier A: LF15L001A 4, LF15L001E 18, LF15L010A 1, LF15L010E 2, LF15L100A 2, LF15L100E 1, LF15G2050 5, LF15G2200 5, LF15G3050 5, LF15G3200 4, LT30L001A 0, LT30L001E 0, LT30L010A 0, LT30L010E 0, LT30L100A 0, LT30L100E 0, LT30G2050 0, LT30G2200 0, LT30G3050 0, LT30G3200 0

