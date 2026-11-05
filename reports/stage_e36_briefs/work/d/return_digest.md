# E.36 return digest (StateDigest-SonnetHigh, extraction only; no conclusions)
Source: reports/stage_e36_STATE.md (859 lines at read time, 2026-11-05 05:12-05:14 MST) and reports/stage_e36_briefs/checks_start.txt.
"L<n>" = STATE line number. "CS<n>" = checks_start.txt line number. Numbers copied, not paraphrased.
Times as STATE gives them (PDT for 2026-10-29, "MST" label from 2026-11-04 on; STATE L360 says same UTC-7 offset).

## A. Start checks
Path: reports/stage_e36_briefs/checks.sh (script) and reports/stage_e36_briefs/checks_start.txt (output, 2243 lines, run Thu Oct 29 16:49:13 PDT 2026, CS3). Guard dry check file: reports/stage_e36_briefs/guard36_dry_check_1726.txt (L66).
- Holdout (CS2169-2174): top, holdout_2, MCL, MGC, MHG, NG each "all_ok True unlocks_logged 0 unlock_log_ok True". Soy seal (CS2176): "files_sealed': 114, 'files_ok': 114 ... 'unlocks_logged': 0, 'all_ok': True". L41: "holdout unlocks 0; soy seal 114/114".
- Guard dry check (CS2178): "dry-check: 4 of 4 refused" (guard33). Seal probe (CS2189): "seal probe: 8 of 8 refused". Guard36 dry check at 17:27 (L66): "13/13 refused, control allowed".
- REGISTRATION.md bytes (CS2192): 0 REGISTRATION.md.
- Harness sha (CS2194): "preflight OK: 2e908c81e01d0aad835b30ab7b95f628182666dd8d76301cdd4ea465bb41edd1" (L41 "harness v14 OK"; L829 preflight 2e908c81e01d).
- Spend ledger (CS2196-2197): 37290 ledger/databento_spend.jsonl; sha256 42589d7bc02696383cbf5d800ceb922491a4dea90fb2c3d3e2f82da36834c9bb. (L578, L829, L834: unchanged at 37,290 lines 42589d7bc0269638.)
- Protocol v1.0 sha256 (CS2215): 46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b (reports/stage_e34_zl_protocol.md); P10.4 list 17 files OK (CS2217-2233).
- Protocol v1.1 sha256 (reports/stage_e36_zl_protocol_v1.1.sha256, read from the file; L23 "v1.1 4c37e4b7... first, v1.0 46556059... second"): 4c37e4b793eb822830b884fb7bf386e3837a02a6205502332aa972c80b45012c (reports/stage_e34_zl_protocol_v1.1.md). Hashed 17:04:58 (L23).
- Pipeline freeze sha256 (L828): reports/stage_e36_pipeline_freeze.sha256 = add5451530204741d35fac313d6a2d53ddc17d3a7001549514255ea53edc25c2 (280 files: pipeline 156, documents 19, evidence 100, tools 5; plus the inputs line); inputs file reports/stage_e36_pipeline_inputs.sha256 d0d06d9d09b74e19 (2,030 files, 11.9 GiB). (Not an S1 value; freeze is B7, 04:11:55.)
- DATABENTO_API_KEY4 (CS2213): ".env DATABENTO_API_KEY4: absent" (KEY, KEY2 absent; KEY3 present (non-empty)). L42: "KEY4 absent". .env not opened by me.
- N before / after: before 838 (CS2203: "current_n 838 | registrations 10 | last r009-E33 538 -> 838 2026-10-28T14:23:13-07:00"; L42, L833 "N 838"); after 1038 (L830: "C1 REGISTERED: r010-E36, 200 ids, N 838 -> 1038 at 04:13:12 MST"; L834 "N 1038").
- Other S1 values: ledger/trial_registrations.jsonl 10 lines sha256 11777e468fa6f2db9e7d7da16bd57681a985b9370c8e6058f8dd6ae8bd75f24c (CS2205-2206); trial_amendments.jsonl 1 line 511ae4c377c45969259b8a8e02c6114990eb7eb47b407ac0893cc063832c7b40 (CS2208-2209); E.33 freeze list 227 OK, sha256 eb565a37f814953d0f86dd99e15a34c3bd19c7f0f670a8e7e1a44853a085173e (CS2236-2238); free -m available 10724 MB (CS2241); bar-stamp page databento_schemas_ohlcv.md sha256 c2bb1b93..., 2026-10-29T23:52:01Z (L20).
- End/other checks in STATE: S12 C1 gates (L829): holdout all_ok true, unlocks_logged 0 on every store; REGISTRATION.md 0; ledger 37,290 lines 42589d7bc0269638. After C3 (L834): holdout all_ok true, unlocks_logged 0; REGISTRATION.md 0 bytes; ledger 37,290 lines 42589d7bc0269638. Session starts: s3 L335, s4 L359, s5 L491, s6 L556, s9 L739, s11 L787 each unlocks_logged 0. Final end check for the stage: not yet in STATE (stage still running at L859).

## B. Per part (outcome line and artifacts as STATE records them)
S1 gates (L19, L41): done 16:43-16:51; all gates pass (checks_start.txt): v1.0 OK, 17 P10.4 files OK, holdout unlocks 0, soy seal 114/114, guard33 dry-check 4/4, seal_probe36 8/8, harness v14 OK, E.33 freeze 227 OK, N 838, ledger 37290 42589d7b..., KEY4 absent, REGISTRATION.md 0. Bar-stamp page (L20) reports/stage_e36_briefs/pages/databento_schemas_ohlcv.md. Disclosure: Databento ohlcv schema page GET with UTC time and sha256 must be disclosed (L752 PipelineReview N6, R-S1-2; L774).
S2 (L21-23, L44-47): v1.1 written (reports/stage_e34_zl_protocol_v1.1.md 4c37e4b7...), diff reports/stage_e36_briefs/protocol_v1.1.diff (68 lines, 3 hunks) (L21). AmendReviewer (Fable) done GO: 0 BLOCKING, 1 SHOULD FIX applied, 5 NOTE; review/AmendReview.md (L22). Hash L23 (17:04:58). L45: P1-P8 byte-identical to v1.0 (diff touches only header and P9.3-P9.4). L47: AmendReview NOTES 1-2 go to test purchase request (E3) and the return: edge_chain has no variance argument; SF-1 returns DSR undefined for a single series.
P1.1 data checks (L24): DataCheck-SonnetMed done PASS 4/4, 16:54-16:57; reports/stage_e36_briefs/work/DataCheck_report.md, bar_files_e36.sha256 (117).
B1 (Coder-A and shared infra):
- DataCoder36 (L25): done; 152 tests; dry-check 13/13 + control; LT9 899 drops; 53 excl (50 OOF); 54 segments; releases assert; limits 816/816; pipeline/guard36, data36, cal36; work/LT9_drops.md, G6_clock_report.md.
- SearchCoder (L34): done; 47 + 30 tests; make36 --check OK; P7.2 at N 1038 reproduced; 1 E36 CHANGE: BH q=0.10 report; pipeline/search36, run_search36, select36; work/reuse/REUSE.md. Lead spot check L64.
- FeatureCoder (L27, L173-180): done 19:52:47; 36 tests; probe times/memory; 20 B3 dates; vectorised real-data cross-check 0 mismatches; pipeline/feat36.py, build_features36.py. Final A code: feat36 bf1ff5ecb006 (L800; D/features/bf1ff5ecb006, 816 dates, 209,348 rows).
- LabelCoder (L28, L107-117): done 19:16:49; 115 tests; code 04a866e75225 unchanged; FH counts F15 5,260/4,687, F30 4,960/4,353, F60 4,360/3,663 on 20 B3 dates. Final A labels D/labels/04a866e75225 (796 x 5, sigma_source features/bf1ff5ecb006/_day) (L788, L800).
- Fix rounds A: FixCoderA 7017fed5ef61 (L425), FixCoderA2 b82b3cae3383 then b6c0249d60c7 (L640, L664), FixCoderA3 bf1ff5ecb006 (L783).
B2 (Coder-B):
- FeatureCoder2 (L30, L145-151): done 19:42:50; 115 implB tests; 20 B3 dates code ff998a905347. LabelCoder2 (L31, L132-141): done 19:24:30; 74 tests (brute-force recompute catches 6/6 mutations); FH counts equal to LabelCoder's in every cell.
- Fix rounds B: 055a6b743dcc (L231), bce18c22a887 (L398), eee7b1119e28 (L628), d9190daf0083 (L745), a7a3cff0a685 (FixCoderB4, L787, L800; implB 169 passed). Final B features D/implB/features/a7a3cff0a685; labels D/implB/labels/2f79e9945403 (796 x 5).
B3 (agreement, each run) (artifact work/B3_agreement.md; b3_runs/):
- r2 (L210, 20:08:47): labels 0 disagreeing cells (24,800 rows); features 42/43 columns equal on 5,260 rows, F10_8 89 cells (70 same-ts_recv states, 19 at the 08:30:01 mark).
- r3 (L704, L706-708; 14:43:14, B3Check): 0 disagreements on the 20 dates (labels bit-equal; 31 of 43 feature columns bit-equal, 12 within G7).
- r3full (L747, 15:11:22, FullCompare): 2,588 of 9,001,964 feature cells beyond G7, 164 rows, 8 dates, all FD2 (C_11, C_12, L1_1-8, L2_1-9); other 788 dates 0; _day 4,896 keys 0. Led to FD2Trace (L753: K1 13, K2 25, K3 2,550 cells) and R-S9-5 to -8.
- r5 (L791, 00:55:00, B3Full): r5full 0 cells, 0 keys; r5 0 cells (labels, excl, features, day). sigma_zl moved on 78 dates, +0.143477% to +0.616257%.
- r5labfull (L793): 0 of 3980 tables disagree; exclusion_reasons text on 5 dates, no value.
B4 (tests):
- Leakage (work/B4_leakage.md; B4_synth.md): LT2/LT4/LT12 pass, LT1/LT8 timed (L210, L284). Smoke r3 (L750): LT1 and LT8 3/3 on A and B; LT11 0 violations on both. r5 (L790): LT1 3/3, LT8 3/3, LT11 A and B identical (796 dates, 209,348 rows, 0 violations).
- Long runs r5 (L821, L822, L826): LT1 A r5a 200 of 200 pass, columns_outside_g7 0, rows_after_t_draws 0 (rc 0 02:37:00); LT7 r5a rc 0: 3,920 decision checks equal, 195 decided-trade fills equal, 784 both-side fills equal, 578 fill-vs-table 0 mismatch, 392 entry_ok equal, 0 missing inputs, 0 failures; LT1 B r5b 200 of 200, columns_outside_g7 0 (rows_after_t_draws 200, B writing rows after t, reported only); LT8 A r5a 200 of 200 pass, fail_draws empty, run 2 changed 3,058 column cells (11,304 s). LT8 recompute for B not run (R-S9-4, R-S12-4; B 3 draws at r5).
- LT2 r5full (L827): rc 0, 796 x 5 both sides, 1,465,470 kept rows, 0 violations, 0 unexplained. tests_b3 12 passed. LT8 count r5 equal to r3. "Run r5 long" written in B4_leakage.md.
- Synthetic (B4_synth.md): r2 (L212) labels A=B 37,200 rows, 34,548 label + 800 feature hand cells 0 mismatches, LT5 pass, 18 feature columns differ by 5 reading pairs. r3 (L705) 42 of 43 columns 0 cells, F10_8 10 cells, plants 12 of 800. r4 (L742, L745) plants 0 of 800, 0 cells all 43 columns. r5 (L789) 0 cells all 43 columns, plants 0 of 800, LT12_r5 96 of 96, tests_b3+b4 104 passed; 52 synthetic dates hold no early-close and no FD2 date.
- Test suites (L826): main suite 1 failed (the known test_h6_rod_run test only), 8,113 passed, 8 skipped, 3 xfailed, 1,495 s, rc 1, end 03:29:24; pipeline/tests 539 passed; tests_b4 92; implB/tests 169; lead tests 56. DC3 r5 byte-identical to r3 and r2 (L824-825).
B5 (proofs) (work/B5_proofs.md, DERIVED/proofs/summary.json; L367-370, L410-414):
- ProofCoder done 19:49:28 (L35); ProofReviewer (Fable) 0 BLOCKING, 1 SHOULD FIX applied, 9 NOTE (L36, L195-199). 40-seed run launched 20:06:12 (L201-205); ended rc=0 22:16:28 PDT 10-29 (L367).
- Null: Tier A non-empty 0/20, failed configurations 0, counted against 0 (fails at >= 2) -> PASS. Planted: pass count 20/20 (passes at >= 14) -> PASS. Centred null SD 0.0395 over 400 (df 0.0405; 0.0408 over 360 non-constant) vs 0.0354; oracle SR_d mean 0.3334; best planted SR_d 0.2935-0.3841 (L367-370). ProofVerify (Fable): zero disagreements, Tier A equal 40/40 seeds, 800 configurations rel 1e-9; b_test 0.1669670873964729; G3 0.174603, G4 0.202796, SR80_test 0.195715, SR80_disc 0.232951; centred SD 0.039507 over 400 (0.040806 over 360) vs 0.035444 (L404-409). Lead B5 VERDICT final: null PASS, planted PASS (L410-411). B5(iii) worked examples work/B5iii_stats_repro.md (L119, L411).
- Carry (L411-414): (a) ProofVerify did not re-run predictions -> trades or the oracle; (b) LGBM null daily-Sharpe dispersion ~1.4x iid reference; (c) T30 never passes G3 in planted seeds.
B6 (cost) (L26, L119-124): StatsCostCoder done 19:18:09; cost36.py (e6d60817...); tests 71 (test_cost36 41, test_stats_repro36 30); equality with lab36 7ab85a8c on 6,698 synthetic minutes + 10 hand cells, 3 mutations caught; fee 5.28 / 6.00 = 0.880 ticks; E.28's $3.70 fee flag reported, not applied; readings StatsCostCoder-1..4 open. work/B6_cost.md.
B7 (reviews; counts by severity and closure):
- AmendReview (S2; Fable): 0 BLOCKING, 1 SHOULD FIX (applied; hash note carried into C1 note, L830), 5 NOTE (L22).
- ProofReview (Fable): 0 BLOCKING, 1 SHOULD FIX (launch command: OMP/OPENBLAS/MKL=1 before numpy import; applied), 9 NOTE (L36, L195-199).
- PipelineReview first pass (Fable, L749): GO conditional, 0 BLOCKING, 2 SHOULD FIX, 7 NOTE; review/PipelineReview.md; partial read by its own words, so second pass added (L751, L774). SF1 = full label store before C1 -> R-S9-3, closed at C1 by re-hash under the frozen sha (L752, L811, L829, R-S12-3); SF2 = readings placeholder near line 388 -> removed, readings FINAL at 04:09:46 (L773, L827). N6 disclosure of schema page GET carried (L752).
- MathReview (Fable, L778): 0 BLOCKING, 1 SHOULD FIX, 6 NOTE; F1 early-close trailing references (68 closed marks), ruled R-S9-9 ("E18 stays, effect sentences corrected", L781).
- CodeReadFeat (L777): feat36 GO conditional on SF1, build_features36 GO; 0 BLOCKING, 1 SHOULD FIX (SF1 = R-S9-7), 8 NOTE; closed by R-S9-7 fix (FixCoderA3, FixCoderB4, rebuild L783, L787, L788). CodeReadRest (L779): 1 BLOCKING, 2 SHOULD FIX, 15 NOTE; B1 (dayB36.py:216-224) and S2 = R-S9-6/-7/-8 fixes; S1 = MathReview F1 -> R-S9-9; N15 answers R-S9-7. CodeReadLab (L781): cut by usage limit at 16:28:42; report complete except the scan line, lead filled it from gaps.csv; SF-L1 closed by the scan (R-S9-10, longest 207 s); its BLOCKING/SHOULD FIX/NOTE counts: not stated in STATE.
- PipelineRecheck (L794, L826): GO conditional on LT1, LT7, LT8 and 4 SHOULD FIX record items; 0 BLOCKING, 14 NOTE. SF1-4 closed by R-S11-7 to -10 and the FINAL status (L829); LT conditions met on the record (L826).
- MathRecheck (L795): 0 BLOCKING, 0 SHOULD FIX, 5 NOTE; 300 of 300 feature cells, sigma, fit, 18,396 label cells agree; 21 crossed states, 0 lookups land.
C1 (L829-831): gates read 04:13:11; REGISTERED r010-E36, 200 ids, N 838 -> 1038 at 04:13:12 MST; freeze file reports/stage_e36_c1_freeze.json 06ac02ed13857ca8; require_registered and P7.2 at N work/c1/p7_2_at_N.json; run marker reports/stage_e36_run_marker.md (04:14:33); b_test pinned 0.1669670873964729; G3 0.17460277, G4 0.20279623 binding; all 5 protocol table entries match. Label store re-hash lists work/c1/labels_04a866e75225.sha256 (11,941 lines, 2cb916ce), features_bf1ff5ecb006.sha256 (1,613 lines, fd8ff9e1); 0 problems.
C2 (L831, L833): process counts logged before first fit: --max-procs 8 (8 LOGIT at 1 thread), --lgbm-threads 4 (2 LGBM at a time); r_zl(8,2) = 7,965.04 s; stop strictly above 23,895.1 s; B = 1,041.6 s. Projection (L833, 04:35:57): fits end near 1,750 s, measured near 2,800 s; actual (L834): fits 2,710 s, measured 3,752.9 s (lead: "MY PROJECTION WAS LOW").
C3 (L832, L834): launched 04:14:33 (work/c3/run_search_real.sh; log work/c3/search_real.log); DONE rc 0 at 04:59:43: 200 of 200 DONE, 0 FAILED, 1,200 folds, 0 ERROR/Traceback; first fold start 04:14:33.868; measured 3,752.9 s (B 1,041.6) vs stop 23,895.1 s; no STOP file; all 200 DONE markers pipeline_sha 44fb49e38251, seed 20261027; tables_fingerprint per label 6bb8593d7a48, f1d908dd1350, be03737857ce, fe4cfdee3e8a, b3dbc4c63438; raw manifest work/c3/search_manifest.sha256 (5,800 files, 763a5355945c7a82); run manifest D/search/_logs/run_20261105_041433_276658.json; verify after run 280 files + 2,030 inputs 0 differences (work/c3/verify_after_search.log).
Part D so far (L854, L856-859): D1 P8 run 05:03:39-05:03:43 rc 0 (select36 --root D --all --n 1038 --feat-sha bf1ff5ecb006): work/select/P8_select36.json sha256 15686ec1258c8e9e12245bc10a0e5e6232300e7c09b54ae3d678a342ec98c611; N 1038, b_test 0.166967, T 796; funnel G1 78, G2 6, G3 0, G4 0, G5 0; failed 0; TIER A EMPTY: K1; Tier B (continue, moot): E36-CT15G2200, E36-PF15L010E; best non-constant E36-CT15G2200 SR_d 0.0516. D2-D5, VECM report, Part E: in progress at L859 (no outcome recorded).

## C. Delegation record (one row per spawn recorded in STATE; "-" = not recorded in STATE; model confirmed only where STATE says so)
Format: name | agent file | model | effort | agent id | session | start-end | model confirmed | status/deviation (L)
### Session 1 (f7d6621d-9f46-492a-af53-fda3f20c9c48; ids for first four not recorded)
- AmendReviewer-FableXHigh | worker-xhigh | fable | xhigh | - | s1 | 16:54:34-17:03:56 | claude-fable-5-1, 44 records (L22) | done GO (L22)
- DataCheck-SonnetMed | worker-medium | sonnet | medium | - | s1 | 16:54-16:57 | - | done PASS 4/4 (L24)
- DataCoder36-OpusXHigh | worker-xhigh | opus | xhigh | - | s1 | 17:02-17:25 | - | done (L25); coders started 17:01:57-17:02:21 (L46)
- SearchCoder-OpusXHigh | worker-xhigh | opus | xhigh | - | s1 | 17:05:09-17:19 | - | done (L34); first launch stopped within a minute (L43, 7 workers > cap 6)
- FeatureCoder-OpusMax | worker-max | opus | max | a0361df1a4cae542f | s1 | 17:02-17:26 (stopped, usage limit) | - | stopped (L79)
- LabelCoder-OpusMax | worker-max | opus | max | a54d7cd0024208c4b | s1 | 17:02-17:26 | - | stopped (L80)
- FeatureCoder2-OpusMax | worker-max | opus | max | a689c7c54b2253769 | s1 | 17:02-17:26 | - | stopped (L81)
- LabelCoder2-OpusMax | worker-max | opus | max | af5f2649005186ae4 | s1 | 17:02-17:26 | - | stopped (L82)
- ProofCoder-OpusXHigh | worker-xhigh | opus | xhigh | afb8a13edbf0bf5f0 | s1 | 17:19-17:26 | - | stopped (L83, L35)
- StatsCostCoder-OpusXHigh | worker-xhigh | opus | xhigh | ae29a62c533eb1723 | s1 | 17:26 | - | stopped, just started (L84, L26)
### Session 2 (75d1576b-ef65-416a-9a3f-7c9d779bf662; L287-292)
- FeatureCoder-OpusMax | worker-max | opus | max | a3048e545fc63d0df | s2 | 19:00:46-19:52:47 | - | done (L27)
- LabelCoder-OpusMax | worker-max | opus | max | a86160af0d587fa64 | s2 | 19:00:59-19:16:49 | - | done (L28)
- FeatureCoder2-OpusMax | worker-max | opus | max | aa7465d1935c0dd30 | s2 | 19:01:12-19:42:50 | - | done (L30)
- LabelCoder2-OpusMax | worker-max | opus | max | ae46c01eb9f5fb83c | s2 | 19:01:25-19:24:30 | - | done (L31)
- ProofCoder-OpusXHigh | worker-xhigh | opus | xhigh | a8c2f5b20faf0191b | s2 | 19:01:37-19:49:28 | - | done (L35)
- StatsCostCoder-OpusXHigh | worker-xhigh | opus | xhigh | a5bdb88b231ec6eec | s2 | 19:01:45-19:18:09 | - | done (L26)
- DataCounts-SonnetHigh | worker-high | sonnet | high | a9e05c2ea74a4dcca | s2 | 19:18:03-19:22:52; DC3 resumed 19:53, done 19:55:08 | - | done; times corrected from transcripts (L131); DC3 via stream_zl (deviation accepted L187-188)
- TestCoder-OpusXHigh | worker-xhigh | opus | xhigh | a59d9e9013cc8bd83 | s2 | 19:25:38-20:08:47 (phase 1) | - | phase 1 done (L32); launched early (L141-143)
- SynthTestCoder-OpusXHigh | worker-xhigh | opus | xhigh | a7eeb429ae77b0b22 | s2 | 19:25:47-20:12:35 | - | done (L33)
- ProofReviewer-FableXHigh | worker-xhigh | fable | xhigh | a36c3898356e9a19f | s2 | 19:50:14-20:05:34 | claude-fable-5-1, 128 records (L36) | done 0 BLOCKING
- ReadingsDrafter-OpusMax | worker-max | opus | max | a685c923a2bb84920 | s2 | 19:55:37-20:44:05 | - | done; 89 entries (L190, L250)
- Fix resumes by SendMessage in s2: FeatureCoder (20:13, 20:34), FeatureCoder2 (20:13) (L223-249).
### Session 3 (d7bf8ff5-055f-4a30-8a9d-336d86570196; weekly limit 21:09:55 PDT; L346-350, L361-364)
- FixCoderA-OpusXHigh | worker-xhigh | opus | xhigh | ab3ebd89b65e193c8 | s3 | 21:06-21:09; failed 21:11:44 | - | failed at weekly limit, reading only
- FixCoderB-OpusXHigh | worker-xhigh | opus | xhigh | ad349a0721835ada4 | s3 | 21:06-21:09; failed 21:11:00 | - | failed
- WatchCoder-OpusHigh | worker-high | opus | high | a76fab717a6197f0e | s3 | 21:06-21:09; failed 21:09:59 | - | failed
- FreezeCoder-OpusXHigh | worker-xhigh | opus | xhigh | ae476a995732a63ed | s3 | 21:06-21:09; failed 21:09:39 | - | failed
### Session 4 (097af3ad-56a0-45a4-90a5-cce4d82a4486; L377-379, L397, L483-485)
- FixCoderA-OpusXHigh | worker-xhigh | opus | xhigh | ad63ba39fa83d8028 | s4 | 03:12:38-03:42:08 (1,703 s, 309,605 tokens) | - | done
- FixCoderB-OpusXHigh | worker-xhigh | opus | xhigh | a5a0b6ee32ac7debd | s4 | 03:12:38-03:24:40 (733 s, 208,110) | - | done
- ProofVerify-FableXHigh | worker-xhigh | fable | xhigh | aab5c272a267dc32c | s4 | 03:12:38-03:27:29 (871 s, 216,289) | claude-fable-5-1 from transcript (L404-405) | done, 0 disagreements
- WatchCoder-OpusHigh | worker-high | opus | high | ac7e2d6aba67c746c | s4 | 03:12:38-03:20:50 (461 s, 142,427) | - | done
- FreezeCoder-OpusXHigh | worker-xhigh | opus | xhigh | a28f9077bf7fc0246 | s4 | 03:20:54-03:39:43 (1,122 s, 259,212) | - | done
### Session 6 (3e46bf4a-2ca0-4be1-9154-b74616da7d09; L559-560, L625-627)
- FixCoderA2-OpusXHigh | worker-xhigh | opus | xhigh | a6079604d4a54708b | s6 | 08:33:50-08:56:29 (1,351.4 s, 273,705) | - | stopped on user pause (L575, L640)
- FixCoderB2-OpusXHigh | worker-xhigh | opus | xhigh | a81f9593ac08f761b | s6 | 08:33:50-08:56:09 (1,319.5 s, 294,476) | - | stopped on pause (L628)
- FreezeFix-SonnetHigh | worker-high | sonnet | high | a2acec523ce31c917 | s6 | 08:33:50-08:36:54 (149.7 s, 99,323) | - | done (L561)
### Session 7 (76d390e4-01af-4954-aa36-db2799885b30)
- FixCoderA2-OpusXHigh | worker-xhigh | opus | xhigh | a32e62acf3e004802 | s7 | 14:04:44-14:22:38 (721.9 s, 187,628) | - | done (L663-664); deviations L695
### Session 8 (f5a27538-54e2-4e8a-a973-e384744fcff9; L703-705)
- B3Check-OpusXHigh | worker-xhigh | opus | xhigh | a4c5aa58e757bd942 | s8 | 14:26-14:43:14 (1,021.2 s, 291,555) | - | done
- SynthRerun-OpusXHigh | worker-xhigh | opus | xhigh | a3b5d4971a2b3d31a | s8 | 14:26-14:44 (1,055.5 s, 261,414) | - | done; 14:44 time is the notification's (L734)
### Session 9 (16c2cb71-7673-475a-bad5-3d616c674125; L740-751, L775-779, L781)
- FixCoderB3-OpusXHigh | worker-xhigh | opus | xhigh | adc137a2d01b661f7 | s9 | 14:51-15:08:13 (849.8 s, 184,313) | - | done
- TestFix-OpusHigh | worker-high | opus | high | a06d86438a5e7b3ef | s9 | 14:51-15:01:10 (515.5 s; 184,874 cumulative after follow-up) | - | done
- FullCompare-SonnetHigh | worker-high | sonnet | high | afc51334f85489e52 | s9 | 15:08:57-15:11:22 (139.0 s, 98,990) | - | done
- MathReviewer-FableXHigh | worker-xhigh | fable | xhigh | a21f8f49308df7582 | s9 | 15:08:57-15:48:35 (2,366.4 s, 418,292) | claude-fable-5-1 (L748, L781) | done
- PipelineReviewer-FableXHigh | worker-xhigh | fable | xhigh | ae1ec0ae8dc981ffb | s9 | 15:08:57-15:15:07 (362.4 s, 205,355) | claude-fable-5-1 (L749) | done
- LTRunner-SonnetHigh | worker-high | sonnet | high | a754712aee2ab7623 | s9 | 15:08:57-15:16:40 (402.1 s, 98,448) | - | done
- FD2Trace-OpusXHigh | worker-xhigh | opus | xhigh | aa67f1d9fc89d4b89 | s9 | 15:12:40-15:27:10 (864.0 s, 270,118) | - | done
- CodeReadFeat-FableXHigh | worker-xhigh | fable | xhigh | a45b7439345772f4e | s9 | 15:16:40-15:35:07 (1,106.7 s, 265,566) | claude-fable-5-1 (L781, all 4 CodeRead/Math) | done
- CodeReadLab-FableXHigh | worker-xhigh | fable | xhigh | af6202d26307ec0c4 | s9 | 15:16:40-cut 16:28:42 | claude-fable-5-1 (L781) | cut by usage limit; report complete except scan line (lead filled); not re-spawned
- CodeReadRest-FableXHigh | worker-xhigh | fable | xhigh | a77f1619fea74f9d4 | s9 | 15:16:40(approx; spawn "when a slot frees", L751)-15:50:15 (1,222.1 s, 346,289) | L775 "not yet checked"; L781 "Fable confirmed on all 4" | done
### Sessions 10-11 (L781-795, L816)
- FixCoderA3-OpusXHigh | worker-xhigh | opus | xhigh | a2193cd8f560a7999 | s10 (5efe1f94-1442-482f-b9c1-0830ff191570) | 18:15:34-18:28:27 (786.2 s, 231,887) | - | done
- FixCoderB4-OpusXHigh | worker-xhigh | opus | xhigh | adceb02bdc27574b1 | s10 | 18:15:34-18:40:10 per progress file | - | return lost with session; not re-spawned (L787)
- B3Full-OpusHigh | worker-high | opus | high | a574b1a5d792295c9 | s11 (a6871dcb-29b5-4c19-b1ec-6334c9b7d948) | 00:43:15 (spawn)-00:55:00 (614.5 s, 180,292) | - | done
- SynthR5-OpusHigh | worker-high | opus | high | a66a4f69298a04256 | s11 | 00:43:15-00:52:33 (543.9 s, 151,489) | - | done
- LTRunner-SonnetHigh | worker-high | sonnet | high | a5fabbdf57716da65 | s11 | 00:43:15-00:53:14 (581.1 s, 103,365) | - | done
- PipelineRecheck-FableXHigh | worker-xhigh | fable | xhigh | aa56878418ed89874 | s11 | 01:03:42-01:21:01 (1,004.3 s, 306,163) | claude-fable-5-1 from message.model (L794) | done
- MathRecheck-FableXHigh | worker-xhigh | fable | xhigh | a1562694a2b8b4f8e | s11 | 01:03:42-01:35:25 (1,836.8 s, 338,324) | claude-fable-5-1 (L794) | done
### Session 12 (91dd7183-38dc-4a85-9418-7fe162a0750e; L823, L826, L850)
- TestRunner-SonnetHigh | worker-high | sonnet | high | a478901a66e6ca5ef | s12 | spawned 03:04:16 (end not recorded; suites 03:04:25-03:32:48) | - | never wrote work/b7_close/pytest_summary.md, no final return; 81,861 tokens at last notice (L847(f), L850)
### Session 13 (d7595f27-af34-4aa6-a74b-1df8e6204c8b; L857-859)
- StatsCoder-OpusXHigh | worker-xhigh | opus | xhigh | a223586131a13e528 | s13 | spawned ~05:12 | claude-opus-5-5 (L858) | running at L859
- VerifyWorker-FableXHigh | worker-xhigh | fable | xhigh | ab8d87b039d2af660 | s13 | ~05:12 | claude-fable-5-1 (L858) | running
- VecmCoder-OpusXHigh | worker-xhigh | opus | xhigh | ace1431765d043927 | s13 | ~05:12 | claude-opus-5-5 (L858) | running
- StateDigest-SonnetHigh | worker-high | sonnet | high | acf1cc191379fdb07 | s13 | 05:12:38 | not recorded | this task (L859)
Resumed by SendMessage (no new id): DataCounts DC3 (L184, L185), FeatureCoder and FeatureCoder2 fixes (L223), TestFix follow-up (L744).
Not spawned/record gaps: no ids in STATE for AmendReviewer, DataCheck, DataCoder36, SearchCoder (session 1). STATE does not list per-spawn effort for TestCoder in a separate line beyond L32 (worker-xhigh). Lead briefs for FixCoderA2/B2 FreezeFix etc. under briefs/ (not listed here).
work/cost/ contents (ls): only agent_models.py (1,587 bytes, 41 lines, dated Oct 29 17:05). Docstring: "[quote removed: 28 words]" It takes a session id argument (default f7d6621d-...) and reads ~/.claude/projects/.../<session>/subagents/agent-*.jsonl. It holds no spawn list itself. make_cost.py (named in L817, L851, memory) is NOT present in work/cost/.

## D. Verification (who, of what, verdict)
- AmendReviewer (Fable, claude-fable-5-1): v1.1 diff -> GO, 0 BLOCKING, 1 SHOULD FIX applied, 5 NOTE (L22).
- DataCheck (Sonnet): P1.1 data checks -> PASS 4/4 (L24).
- Lead: SearchCoder spot check 17:19 (make36 --check equal; all_config_ids('E36') == c1_freeze36 order, 200; 43 columns) (L64); guard36 dry-check re-run 13/13 + 152 tests pass (L66); sigma triples bit-identical 20/20 across A trees (L181); lead 19:49 etc.
- ProofReviewer (Fable): synth36/run_proofs36 -> 0 BLOCKING, 1 SHOULD FIX applied; P8 in select36 matches protocol v1.1 P8 line by line (L195-199).
- ProofVerify (Fable, claude-fable-5-1 from transcript): B5 numbers recomputed -> zero disagreements, 800 configs rel 1e-9 (L404-409). Did not re-run predictions -> trades or the oracle (L412).
- TestCoder (Opus): B3 r2 labels 0 disagreeing cells, features 42/43 (L210). SynthTestCoder (Opus): labels A=B, plants 0 mismatches (L212).
- B3Check (Opus): r3, 0 disagreements on 20 dates (L704). SynthRerun (Opus): r3 results (L705). B3Full (Opus): r5full 0 cells, 0 keys (L791). SynthR5 (Opus): 0 cells (L789). FullCompare (Sonnet): r3full 2,588 cells on 8 FD2 dates (L747). FD2Trace (Opus): 3 causes K1 13, K2 25, K3 2,550 (L753).
- Reviews (Fable): MathReviewer, PipelineReviewer, CodeReadFeat/Lab/Rest, PipelineRecheck, MathRecheck, with counts in section B7 (L749, L777-781, L794-795).
- Lead checks: FixCoderB2 verified from disk (L658); FixCoderA2 verified (L664-666); FixCoderB3 verified (L745); LT1/LT7/LT8 results read by lead (L826, L829); C1 gates (L829); lead dry checks of freeze and registration guards (L820, "No contradiction found"); post-run freeze verify 0 differences (L834).
- Independent two-implementation design: A (pipeline/) vs B (implB/), compared by tests_b3/compare_b3.py (L26-31, L704, L791).
- Pending at L859: VerifyWorker (Fable) D4 from OOF predictions, labels and trade lists alone (L845, L857); StatsReviewer (D5) brief written, not spawned (L859). Verdict for D4: not in STATE.

## E. Open choices and rulings (one line each; content of R- rulings is in reports/stage_e36_protocol_readings.md, not in STATE, unless a gloss is given)
Fixed rules declared before computation (L7-14): B3 dates rule (fixed 16:52 PDT; default_rng 20261029, size=20); LT8 draw rule (200 times, seed 20261029); LT1 draw rule (E.32 P4.1, seed 20261027); split-store check dates 2020-12-01, 2021-01-04, 2024-02-29.
Deviations/notes (S1-S2): 7 workers vs cap 6 at 17:03 (L43); estimate table printed 17:01, after two spawns (L44); coders started on v1.1 before AmendReview returned (L45); guard34 opens.log restore before commit (L48).
Open items from SearchCoder: SC-3 no P10.3 wall stop (adapt p10_watch, L65); SC-4 null sigma_zl refusal (L65).
Rulings/readings by line:
- L66 DataCoder36's 13 readings accepted. L107-117 readings to rule (entry_ok bid_1 < ask_1; mid_move per M_ZL) provisionally accepted; INTERFACE36 3.2 erratum. L123-124 StatsCostCoder-1..4 open (fee flag $3.70 not applied). L141 LabelCoder2-1, -6; L146-150 FeatureCoder2-3, -13, -16, -18. L160-169 ProofCoder generator readings 1-3. L173-180 FeatureCoder-1, -6, -2 (CONFLICT with FeatureCoder2-16), -12, -13.
- L220-224 R-B3-F1..F5, R-B3-T1..T3. L245-249 LEAD ERROR corrected (R-B3-F5 codes reversed). L263-264 R-B3-F3 reason corrected.
- L250-261 ReadingsDrafter sheet: 89 entries (RULED 7, CONFLICT 8, OVERRIDE 8, CHANGES-E33 5, ERRATUM 2, AGREE 67); flagged E02, E04, E06, E08, E11, E16, E17, E26, E30, E32/E33, E44, E51/E52, E88; E45, E67 unsettled.
- L337-345 R-S3-* rulings: E03 R-B3-F3 CONFIRMED with new reason; fixes ordered E11, E16, E17, E88 (A), E02, E06, E08 (B); E44 watchdog p10_watch36.py.
- L381-384 R-B5-1, R-B5-2 (F10_1 by position; L372-374 R-B5-2 check), R-S3-E44a. L171 R-L3 (proofs run once per code hash).
- L390-396 WatchCoder W1-W8 to rule (W1 strict >, W2, W3, W7, W8). L422-424 FreezeCoder-1..6; two B3 path constants; hashed spend ledger. L431-434 FixCoderA-3, -4, -1, -2; FixCoderB-1, -2.
- L493-501 session 5: R-S5-A3 (LEAD ERROR corrected: R-S3-E11 look-ahead), R-S5-A4, R-S5-A1 (b), R-S5-A2 (a), R-S5-B1 (a), R-S5-B2 ((b) stricter), R-S5-W (W1-W8 accepted, W3 reporting rule), R-S5-F (FreezeCoder-1..6 accepted; B3 constants class "input"; spend ledger class "state").
- L636-653 TO RULE FixCoderB2-1..4, FixCoderA2-1..3. L659-660 R-S7-1 to -4 (R-S7-2 overrules FixCoderA2-2). L666 R-S7-5. L696 R-S7-3 lead error.
- L709 R-S8-1 to -4 (R-S8-1 overrules a coder's stricter check, L724; R-S8-4 full compare). L743 R-S9-1 (TF-1). L745 R-S9-2. L752 R-S9-3 (SF1 label store: re-hash or rebuild), R-S9-4 (LT8 count report only). L754 R-S9-5 (K3 fix A), R-S9-6 (K2 R3 fix both), R-S9-7 (closed-time state leaves sigma_ZL pool/L1.3 fit, fix both), R-S9-8 (K1 (b) fix B). L781 R-S9-9 (F1/S1: E18 stays), R-S9-10 (SF-L1 closed, longest 207 s), R-S9-11 (readings recorded). L774 R-S3-FC19 reason corrected by R-S9-8.
- L787 R-S11-1, R-S11-2. L791 R-S11-3 to -5 (R-S11-5 goes beyond B3's 20 dates, L815). L793 R-S11-6. L795 R-S11-7 to -12 (R-S11-7 N-C1 condition on Part E runner; R-S11-8 closed-time bars/FD2 after a roll; R-S11-9 crossed states; R-S11-12 no-real-case list; readings line 433 amended).
- L827 R-S12-1 to -4 (R-S12-2 LT2/load_tables on label store before C1; R-S12-3 re-hash not rebuild, hash lists; R-S12-4 LT8 recompute A only). L854 TIER A EMPTY: K1. L855 DISCLOSURE (opened reports/stage_e33c_briefs/work/D_stats.md lines 225-333 and reports/stage_e33_STATE.md lines 366-393 after freeze, registration, C3 and P8). L856 reading: protocol P6.5 runs VECM report whether or not anything passes; prompt D2 says after test list hashed; protocol wins (prompt line 41); VECM under K1 as new code W/d/vecm.
Carry lists (verbatim topics):
- L540-549: B5 items (a)-(c); 1.86-tick measured spread (c_f 2.38 -> 3.24; F09c break-even 52% -> 71%); INTERFACE36 3.2 errata; lead errors corrected (R-B3-F5 codes reversed; R-B3-F3 reason; R-S3-E11 -> R-S5-A3); timestamp corrections (session 3's "21:16" line written at 21:09:54 PDT; session 5's brief and ruling header times from mtimes); deviations (DataCounts DC3 via stream_zl; TestCoder/SynthTestCoder started before feature coders finished; session 3's four workers lost to weekly limit and re-spawned in session 4; session 5 read the whole prompt and wiped without spawning); pauses 21:09:55 PDT 10-29 to 03:05 MST 11-04 and 03:44:01 to 08:13 MST 11-04; restore opens.log before commit.
- L622-624: session 6 passed 150k at 08:41 with two workers running; chat status table said "08:59" (estimate; time about 08:42); user pause 08:53 stopped FixCoderA2 and FixCoderB2; pause 08:53 MST to resume excluded.
- L694-697: pause 08:53 to 13:56 MST excluded; FixCoderA2 deviations (wait loop spun one core at nice 0 ~2 min; killed only its wrapper so B3 build has no rc line, summary JSON 319 + 20; two premature "finished" lines corrected); FixCoderB2 PARTIAL readings completed by lead; R-S7-3 lead error; "--processes 8" error in session 5/6 plans caught before launch; full builds before B3 r3.
- L733-734: full-chain labels step failed once (rc 1, sigma-source refusal; run_labels_s8.sh; old tree D/labels_superseded_s8/04a866e75225, byte-equal on 20 dates); B3Check stale file in work/B3Check_scratch/sets/; session 8 wiped at ~165k before spawning FixCoderB3/TestFix; 14:44 SynthRerun time is the notification's.
- L774: PipelineReview N6 (disclose schema page GET with UTC time and sha256, R-S1-2); first PipelineReview pass partial; R-S3-FC19's reason corrected by R-S9-8; R-S8-4's full compare found FD2 (B3's 20 dates hold none); compare_b3 --dates "all" not accepted; LT8 recompute for B not run (R-S9-4); FD2Trace's limits (its section 8).
- L815: N-C1 condition on Part E runner (R-S11-7); R-S11-8 condition on later stages; R-S11-9 crossed states disclosed; R-S11-12 no-real-case list; synthetic stream holds no early-close or FD2 date; SynthR5 note: DERIVED/b4/synth/3602/meta.json written 19:51:04 10-29, synth_source36.py edited 20:01:45 that night, stored sha differs (predates r3, r4); compare_b3 limits (PipelineRecheck N13: validity not compared cell by cell, B-only keys, engine on A only); R-S11-5 beyond B3's 20 dates; FixCoderB4's lost return; LTRunner projections taken under load; pauses 16:28 to 18:10 MST 11-04 (usage limit), 18:44 MST 11-04 to 00:20 MST 11-05.
- L847-848: (a) R-S5-W W7 order not met (watchdog first status 21 s after first fold start; launch script setsid forked, empty process group; counts logged before first fit and matched; no measured time lost); (b) R-S12-2; (c) lead C2 projection low (~2,800 s vs 3,752.9 s); (d) LT8 recompute A only, B 3 draws (R-S12-4); (e) R-S9-3 manifest holds code hashes not table hashes, C1 made hash lists (R-S12-3); (f) TestRunner never wrote pytest_summary.md, no final return, lead read all logs, tests_b3 missing from its brief (lead ran it, 12 passed); (g) R_ZL reference ~2.1 x measured time, E.33 anchors far above ZL's fold times, not traced; (h) empty runner log 03:30:51 from pipeline/tests' real-root refusal test. Pauses excluded so far: 16:28 to 18:10 MST 11-04, 18:44 MST 11-04 to 00:20 MST 11-05; none in session 12.
- L47 AmendReview NOTES 1-2 (E3 purchase request; variance argument; SF-1 DSR undefined for single series).
- L412-414 B5 carry (a)-(c). L48 guard34 opens.log (117 lines from DataCheck at 16:55; save to reports/stage_e36_briefs/work/guard34_opens_e36.log, restore E.34 file to HEAD).
- L744 TestFix: freeze evidence hashes tests_b4 (changes later). L850: TestRunner token count to be taken from transcript.

## F. Timeline (STATE times exactly as given; Oct 29 = PDT, Nov 4-5 = "MST" label)
- Session 1 f7d6621d-9f46-492a-af53-fda3f20c9c48: started 16:43:51 PDT 2026-10-29 (L3); stopped 17:26:41 PDT, usage limit (L68). Pause 17:26:41-18:55 (L89, L106).
- 18:55 PDT Planner restarted lead (L90). Session 2 75d1576b-ef65-416a-9a3f-7c9d779bf662: 18:55-20:52:17 (L93, L277); planned wipe: READY FOR WIPE 20:52:17 (L276).
- 20:58 PDT Planner restarted lead (L332). Session 3 d7bf8ff5-055f-4a30-8a9d-336d86570196: started 20:58 (L334); stopped at WEEKLY usage limit 21:09:55 PDT 10-29 ("resets Nov 4, 1am", L361); its four workers failed 21:09:39-21:11:44 PDT (L362-363). Pause 21:09:55 PDT 10-29 to 03:05 MST 11-04 (weekly limit, then reboot; machine booted 02:39:55 MST, L360).
- 03:05 MST 11-04 Autopilot restarted lead (L356). Session 4 097af3ad-56a0-45a4-90a5-cce4d82a4486: 03:05-03:44:01 MST (L358, L436); planned wipe READY FOR WIPE 03:44:01 (L487). Proof run ended rc=0 22:16:28 PDT 10-29 (L367; ran during the pause).
- Pause 03:44:01 to 08:13 MST (wipe to autopilot restart, L548). 08:13 MST Autopilot restart (L488). Session 5 382ca2cb-cb40-40e5-8b09-efc407dceeff: 08:13-08:27:37 (L490, L508); planned wipe READY 08:27:37 (L554).
- 08:30 MST Autopilot restart (L555). Session 6 3e46bf4a-2ca0-4be1-9154-b74616da7d09: from 08:30 (first line 08:33:27, L556); 08:53 PAUSE requested by user (L575); RESUME HERE written 08:55:52 (L576; no WIPE.ready). Pause 08:53 to 13:56 MST (L624, L694).
- 13:56 MST Planner: user asked to resume (L654); Autopilot restart (L655). Session 7 76d390e4-01af-4954-aa36-db2799885b30: from 13:56 (first line 14:04:35, L656); planned wipe READY FOR WIPE 14:22:38 (L700).
- 14:25 MST Autopilot restart (L701). Session 8 f5a27538-54e2-4e8a-a973-e384744fcff9: from 14:25 (first line 14:26:20, L702); planned wipe READY FOR WIPE 14:49:26 (L737).
- 14:50 MST Autopilot restart (L738). Session 9 16c2cb71-7673-475a-bad5-3d616c674125: from 14:50 (first line 14:51:00, L739); RESUME HERE 15:30:30 "Not yet READY" (L756); last session-9 line 15:50:15 (L779); stopped at a usage limit (L780); CodeReadLab cut 16:28:42 (L781). Pause 16:28 to 18:10 MST (usage limit, L815).
- 18:10 MST Autopilot restart (L780). Session 10 5efe1f94-1442-482f-b9c1-0830ff191570: from 18:10 (first line 18:15:12, L781). 18:44 MST Autopilot restarted lead (session lost, e.g. reboot, L784); 18:44 Planner killed the session the old @reboot entry started at 18:43; autopilot paused (L785). Pause 18:44 MST 11-04 to 00:20 MST 11-05 (L815; "user pause and reboot").
- 00:20 MST 2026-11-05 Planner restarted lead (L786). Session 11 a6871dcb-29b5-4c19-b1ec-6334c9b7d948: from 00:20 (first line 00:23:18, L787); planned wipe READY FOR WIPE 01:37:02 (L818); "Lead self-wipe done 01:38:02 MST 2026-11-05 (session 12...)" (L819).
- Session 12 91dd7183-38dc-4a85-9418-7fe162a0750e: from 01:37:54 (L837); planned wipe READY FOR WIPE 05:02:04 (L852). "Lead self-wipe done 05:02:58 MST 2026-11-05. Session 13 = d7595f27-af34-4aa6-a74b-1df8e6204c8b" (L853).
- Session 13 d7595f27-af34-4aa6-a74b-1df8e6204c8b: from 05:02:58; last STATE line 05:12:38 (L859); running.
- Session 12 times for the final table (L849): dry check 01:38-01:52; LT1 A end 02:37:00; LT7 end 02:37:51; LT1 B 02:37:51-03:02:39; LT8 A 00:54:41-04:03:07; TestRunner suites 03:04:25-03:32:48 (main 1,495 s); LT2 r5full 04:04:23-04:08:46; readings FINAL 04:09:46; freeze about 04:11; register 04:13:12; C3 04:14:33-04:59:43.
- Planned wipes listed: 20:52:17 (s2), 03:44:01 (s4), 08:27:37 (s5), 14:22:38 (s7), 14:49:26 (s8), 01:37:02 (s11), 05:02:04 (s12). Not planned: s1 (usage limit), s3 (weekly limit), s6 (user pause), s9 (usage limit), s10 (session lost / planner kill).
- Other times: proof run 20:06:12-22:16:28 PDT (L201, L367); full A build 14:20:05-14:28:19 MST (L668, L706); rebuilds 00:23:18-00:43:15 (L788); B build s7 14:04:35-14:09:17 (L667). Pauses excluded from work time per STATE L815, L847-848: 16:28-18:10 MST 11-04; 18:44 MST 11-04-00:20 MST 11-05 (plus 17:26:41-18:55, 21:09:55 PDT-03:05 MST, 03:44:01-08:13, 08:53-13:56 per L89, L547-548, L624).

## G. Needs the lead
- Discrepancy L775 vs L781: CodeReadRest model "not yet checked" at L775, then "Fable confirmed on all 4" at L781 (counted as four: MathReviewer, CodeReadFeat, CodeReadLab, CodeReadRest vs L748 naming PipelineReviewer and MathReviewer). Which 4 are meant is not stated; lead to confirm from transcripts.
- Missing in STATE: agent ids for AmendReviewer, DataCheck, DataCoder36, SearchCoder (s1); model confirmation for most Opus/Sonnet workers; spawn and end times for TestRunner; CodeReadLab severity counts; FixCoderB4 return/token count (L816 says from transcript); work/cost/make_cost.py not present in work/cost/ (L817 names it).
- L850 TestRunner tokens "take the final count from its transcript"; no token numbers computed by me.
- Session 6 / 9 / 10 end times: session 6 has no READY FOR WIPE (user pause 08:53); session 9 and 10 ended by usage limit / lost session with no RESUME-end time beyond 15:50:15 / 18:44.
- Classification of items as deviations vs readings (e.g. L853-855 disclosure scope S3) is judgment: not made here.
- Ruling contents (R-S5..R-S12 text) live in the readings file; STATE gives glosses only for those quoted above.
- Section A "guard dry check": checks_start.txt has the guard33 dry check (4 of 4); the guard36 dry check (13/13) is at L66 and in guard36_dry_check_1726.txt (not opened by me).
- Final stage end checks (holdout at end, full pytest, progress entry, Session cost) are not yet in STATE.
