# Stage E.36 return: ZL discovery search; no candidate

Prompt docs/prompts/STAGE_E.36.md. Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md (sha256 4c37e4b7...). Readings reports/stage_e36_protocol_readings.md (FINAL, sha256 3f80092a...). Freeze reports/stage_e36_pipeline_freeze.sha256 (add54515...). Reports: reports/stage_e36_selection.md, reports/stage_e36_null_report.md. STATE reports/stage_e36_STATE.md (14 lead sessions). Paths: W = reports/stage_e36_briefs/work, D = /mnt/large-storage/market_data/PropExperiment/derived/e36. All times America/Vancouver; STATE's "MST" labels are local time.

## 1. Summary

**The ZL program fails its discovery gate: no candidate.** N 838 -> 1038 (r010-E36). All 200 registered configurations ran on the 796 OOF dates, 2020-12-30 to 2024-02-29; none was cut and none failed.

- **Funnel.** 78 pass G1 (activity), 6 pass G2 (edge) and none passes both. None passes G3, G4 or G5, so Tier A is empty (K1).
- **Best series.** E36-CT15G2200: daily Sharpe 0.0516, t 1.455, on 4 trades, against SR0 0.1158 and the binding threshold 0.2028. Every G1 passer has a negative mean net; the best is -1.015 ticks a trade at Topstep.
- **Null comparison.** The top of the distribution does not separate from the synthetic null: real maximum 0.0516, the null's largest of 400 is 0.0682. BH at q 0.10 rejects 0; PBO 0.5286.
- **Limits.** This does not show that ZL has no intraday edge. Among G1 passers the smallest measured e80 is 2.33 to 2.77 ticks a trade, and no null statement is supportable for any family.
- **A finding.** Price-limit rule 5 reads limit fields that update weekly, so it removes 17.1% of F15 minutes and every minute of 81 whole dates. That is the rule as written (V52), but the search says nothing about those dates.
- **K2** was not run: it applies to Tier A.
- **Test stage.** Nothing to buy. No quote, purchase or Databento call was made, and the user need not add KEY4.
- **Stop.** Per E.32b section 6 the directional program stops; a restart needs a new information source the program has not used.

No candidate; the test window stays sealed; no test data purchase.

## 2. Guardrail evidence

Start checks (16:49:13 PDT 2026-10-29) and end checks (06:41:02 on 2026-11-05) by reports/stage_e36_briefs/checks.sh, quoted verbatim from checks_start.txt and checks_end.txt, except that each `git status --short` listing is replaced by its counts, every tracked change and every line naming this stage. Keys are checked by name only; no key value was read, printed or logged.

| Check | Start | End |
|---|---|---|
| Holdout, all stores | all_ok True, unlocks_logged 0 | all_ok True, unlocks_logged 0 |
| E.32 test seal | 114 of 114 | 114 of 114 |
| guard33 dry check | 4 of 4 refused | 4 of 4 refused |
| seal_probe36 | 8 of 8 refused | 8 of 8 refused |
| guard36 dry check | 13 of 13 refused, control allowed (17:27 on 10-29) | 13 of 13 refused, control allowed |
| REGISTRATION.md | 0 bytes | 0 bytes |
| Harness | 2e908c81 preflight OK | 2e908c81 preflight OK |
| Spend ledger | 37,290 lines, 42589d7b | 37,290 lines, 42589d7b |
| N | 838 | 1038 |
| Trial registrations | 10 lines, 11777e46 | 11 lines, c2f47f4d |
| Protocol v1.0, v1.1 | 46556059, not yet written | 46556059, 4c37e4b7 |
| Pipeline freeze | not yet written | add54515; verify: 280 files + 2,030 inputs, 0 differences |
| DATABENTO_API_KEY4 | absent | absent |

The suite and its one known failure: section 5. Freeze verification at the end (W/e/verify_at_end.log):

```
reports/stage_e36_pipeline_inputs.sha256: re-hashed 2030 derived inputs in 13 s, 0 difference(s)
verify /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_pipeline_freeze.sha256: 280 files + 2030 derived inputs, 0 difference(s)
rc=0
```

Start:

```
# E.36 checks: start
$ date
Thu Oct 29 16:49:13 PDT 2026
$ git status --short
[2157 lines: 0 tracked changes and 1 naming this stage, below; the rest untracked, from earlier stages]
?? reports/stage_e36_briefs/
$ git status --short | wc -l
2157
$ git log --oneline -3
57dd3a5 Planner: V58 (E.34 accepted) and Stage E.36 prompt
9a8916a Stage E.34 ZL program design and protocol
93389da docs: V57 (stale Stage E sequence line superseded) and the Stage E.34 prompt (ZL program design)
$ uv run python -m data.holdout status (keys)
top all_ok True unlocks_logged 0 unlock_log_ok True
holdout_2 all_ok True unlocks_logged 0 unlock_log_ok True
MCL all_ok True unlocks_logged 0 unlock_log_ok True
MGC all_ok True unlocks_logged 0 unlock_log_ok True
MHG all_ok True unlocks_logged 0 unlock_log_ok True
NG all_ok True unlocks_logged 0 unlock_log_ok True
$ uv run python reports/stage_e32_briefs/seal/soy_test_seal.py status (keys)  [the E.32 test seal]
soy test {'state': 'sealed', 'files_sealed': 114, 'files_ok': 114, 'plaintext_in_window_present': [], 'unlocks_logged': 0, 'all_ok': True}
$ guard33.py dry-check  [E.33 test-seal read guard: must refuse every forbidden read]
dry-check: 4 of 4 refused
rc=0
$ seal_probe36.py  [guard33 must refuse an in-window ZL, ZS and ZM file, original and sealed, and two in-window dates]
REFUSED  ZL original ZL/ohlcv-1m_ZL_v_0_2010-07-01_2019-04-30_ext2010h.parquet: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/processed_hist/ext201
REFUSED  ZL sealed data/processed_hist/ext2010h/ZL/ohlcv-1m_ZL_v_0_2010-07-01_2019-04-30_ext2010h.parquet.sealed: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/sealed/SOY_test_v1/da
REFUSED  ZS original ZS/ohlcv-1m_ZS_v_0_2010-07-01_2019-04-30_ext2010h.parquet: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/processed_hist/ext201
REFUSED  ZS sealed data/processed_hist/ext2010h/ZS/ohlcv-1m_ZS_v_0_2010-07-01_2019-04-30_ext2010h.parquet.sealed: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/sealed/SOY_test_v1/da
REFUSED  ZM original ZM/ohlcv-1m_ZM_v_0_2019-05-06_2024-02-29_step2.parquet: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/processed_step2/ZM/oh
REFUSED  ZM sealed data/processed_step2/ZM/ohlcv-1m_ZM_v_0_2019-05-06_2024-02-29_step2.parquet.sealed: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/sealed/SOY_test_v1/da
REFUSED  date 2017-05-22: REFUSED (P1.2 soy test window): date 2017-05-22 lies in the sealed soy test window 2017-05-01..2020-11-30 (ZM,
REFUSED  date 2020-11-30: REFUSED (P1.2 soy test window): date 2020-11-30 lies in the sealed soy test window 2017-05-01..2020-11-30 (ZM,
seal probe: 8 of 8 refused
rc=0
$ wc -c REGISTRATION.md
0 REGISTRATION.md
$ uv run python -m screening.harness_freeze verify --expected 2e908c81e01d0aad835b30ab7b95f628182666dd8d76301cdd4ea465bb41edd1
preflight OK: 2e908c81e01d0aad835b30ab7b95f628182666dd8d76301cdd4ea465bb41edd1
$ ledger
37290 ledger/databento_spend.jsonl
42589d7bc02696383cbf5d800ceb922491a4dea90fb2c3d3e2f82da36834c9bb
$ ledger total per account (SpendGate.account_spent_usd)
acct-1: spent 118.390020 cap 120.00 headroom 1.609980
acct-2: spent 353.455228 cap 355.38 headroom 1.924772
acct-3: spent 122.370573 cap 125.00 headroom 2.629427
$ trial registry: current_n and last entry (N)
current_n 838 | registrations 10 | last r009-E33 538 -> 838 2026-10-28T14:23:13-07:00
$ wc -l ledger/trial_registrations.jsonl; sha256sum
10
11777e468fa6f2db9e7d7da16bd57681a985b9370c8e6058f8dd6ae8bd75f24c
$ ledger/trial_amendments.jsonl (lines, sha256)
1
511ae4c377c45969259b8a8e02c6114990eb7eb47b407ac0893cc063832c7b40
.env DATABENTO_API_KEY: absent
.env DATABENTO_API_KEY2: absent
.env DATABENTO_API_KEY3: present (non-empty)
.env DATABENTO_API_KEY4: absent
$ sha256sum reports/stage_e34_zl_protocol.md  (v1.0 expected 46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b)
46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b  reports/stage_e34_zl_protocol.md
$ sha256sum -c reports/stage_e34_zl_protocol.sha256 (P10.4 list; summary)
  reports/stage_e34_zl_protocol.md: OK
  reports/stage_e34_zl_methods.md: OK
  reports/stage_e34_data_facts.md: OK
  reports/stage_e34_exposure.md: OK
  reports/stage_e34_briefs/L_lead_reconciliations.md: OK
  reports/stage_e34_briefs/P10_compute_ref.md: OK
  reports/stage_e32_discovery_protocol.md: OK
  reports/stage_e33c_briefs/protocol_v0.3.diff: OK
  reports/stage_e33_pipeline_freeze.sha256: OK
  reports/stage_e34_briefs/review/MathReview.md: OK
  reports/stage_e34_briefs/review/ProtocolReview.md: OK
  reports/stage_e34_briefs/review/FixLog.md: OK
  reports/stage_e34_briefs/review/FixVerify.md: OK
  reports/stage_e34_briefs/review/protocol_v0.1.md: OK
  reports/stage_e34_briefs/review/protocol_v0.1_to_v0.2.diff: OK
  reports/stage_e34_briefs/review/protocol_v0.2.md: OK
  reports/stage_e34_briefs/review/protocol_v0.2_to_v1.0.diff: OK
$ sha256sum -c reports/stage_e33_pipeline_freeze.sha256 (E.33 freeze list; counts)
rc=0
227 OK
$ sha256sum reports/stage_e33_pipeline_freeze.sha256
eb565a37f814953d0f86dd99e15a34c3bd19c7f0f670a8e7e1a44853a085173e
$ free -m
               total        used        free      shared  buff/cache   available
Mem:           15118        4394        4293         686        7425       10724
$ ls reports | grep -c stage_e36
1
```

End:

```
# E.36 checks: end
$ date
Thu Nov  5 06:41:02 MST 2026
$ git status --short
[2174 lines: 1 tracked changes and 17 naming this stage, below; the rest untracked, from earlier stages]
 M ledger/trial_registrations.jsonl
?? reports/stage_e34_zl_protocol_v1.1.md
?? reports/stage_e36_STATE.md
?? reports/stage_e36_WIPE.ready.done.202611040812
?? reports/stage_e36_WIPE.ready.done.202611040830
?? reports/stage_e36_WIPE.ready.done.202611041425
?? reports/stage_e36_WIPE.ready.done.202611041450
?? reports/stage_e36_briefs/
?? reports/stage_e36_c1_freeze.json
?? reports/stage_e36_null_report.md
?? reports/stage_e36_pipeline_freeze.sha256
?? reports/stage_e36_pipeline_freeze.sha256.provenance.tsv
?? reports/stage_e36_pipeline_inputs.sha256
?? reports/stage_e36_pipeline_inputs.sha256.provenance.tsv
?? reports/stage_e36_protocol_readings.md
?? reports/stage_e36_run_marker.md
?? reports/stage_e36_selection.md
?? reports/stage_e36_zl_protocol_v1.1.sha256
$ git status --short | wc -l
2174
$ git log --oneline -3
16d0251 Remove the stage viewer and its login autostart (no scripts, V60)
e5a2dcd V60: lead self-wipe by /clear; autopilot script and cron removed
c25c9d3 Autopilot: planned wipes only (no usage-limit, lost-session or stall resume)
$ uv run python -m data.holdout status (keys)
top all_ok True unlocks_logged 0 unlock_log_ok True
holdout_2 all_ok True unlocks_logged 0 unlock_log_ok True
MCL all_ok True unlocks_logged 0 unlock_log_ok True
MGC all_ok True unlocks_logged 0 unlock_log_ok True
MHG all_ok True unlocks_logged 0 unlock_log_ok True
NG all_ok True unlocks_logged 0 unlock_log_ok True
$ uv run python reports/stage_e32_briefs/seal/soy_test_seal.py status (keys)  [the E.32 test seal]
soy test {'state': 'sealed', 'files_sealed': 114, 'files_ok': 114, 'plaintext_in_window_present': [], 'unlocks_logged': 0, 'all_ok': True}
$ guard33.py dry-check  [E.33 test-seal read guard: must refuse every forbidden read]
dry-check: 4 of 4 refused
rc=0
$ seal_probe36.py  [guard33 must refuse an in-window ZL, ZS and ZM file, original and sealed, and two in-window dates]
REFUSED  ZL original ZL/ohlcv-1m_ZL_v_0_2010-07-01_2019-04-30_ext2010h.parquet: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/processed_hist/ext201
REFUSED  ZL sealed data/processed_hist/ext2010h/ZL/ohlcv-1m_ZL_v_0_2010-07-01_2019-04-30_ext2010h.parquet.sealed: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/sealed/SOY_test_v1/da
REFUSED  ZS original ZS/ohlcv-1m_ZS_v_0_2010-07-01_2019-04-30_ext2010h.parquet: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/processed_hist/ext201
REFUSED  ZS sealed data/processed_hist/ext2010h/ZS/ohlcv-1m_ZS_v_0_2010-07-01_2019-04-30_ext2010h.parquet.sealed: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/sealed/SOY_test_v1/da
REFUSED  ZM original ZM/ohlcv-1m_ZM_v_0_2019-05-06_2024-02-29_step2.parquet: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/processed_step2/ZM/oh
REFUSED  ZM sealed data/processed_step2/ZM/ohlcv-1m_ZM_v_0_2019-05-06_2024-02-29_step2.parquet.sealed: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/sealed/SOY_test_v1/da
REFUSED  date 2017-05-22: REFUSED (P1.2 soy test window): date 2017-05-22 lies in the sealed soy test window 2017-05-01..2020-11-30 (ZM,
REFUSED  date 2020-11-30: REFUSED (P1.2 soy test window): date 2020-11-30 lies in the sealed soy test window 2017-05-01..2020-11-30 (ZM,
seal probe: 8 of 8 refused
rc=0
$ guard36.py dry-check  [E.36 read guard]
dry-check: 13 of 13 refused; positive control allowed
rc=0
$ wc -c REGISTRATION.md
0 REGISTRATION.md
$ uv run python -m screening.harness_freeze verify --expected 2e908c81e01d0aad835b30ab7b95f628182666dd8d76301cdd4ea465bb41edd1
preflight OK: 2e908c81e01d0aad835b30ab7b95f628182666dd8d76301cdd4ea465bb41edd1
$ ledger
37290 ledger/databento_spend.jsonl
42589d7bc02696383cbf5d800ceb922491a4dea90fb2c3d3e2f82da36834c9bb
$ ledger total per account (SpendGate.account_spent_usd)
acct-1: spent 118.390020 cap 120.00 headroom 1.609980
acct-2: spent 353.455228 cap 355.38 headroom 1.924772
acct-3: spent 122.370573 cap 125.00 headroom 2.629427
$ trial registry: current_n and last entry (N)
current_n 1038 | registrations 11 | last r010-E36 838 -> 1038 2026-11-05T04:13:12-07:00
$ wc -l ledger/trial_registrations.jsonl; sha256sum
11
c2f47f4d1f433b7bf493e160a9d324a4bdea290780ea608377d3b826f1c40134
$ ledger/trial_amendments.jsonl (lines, sha256)
1
511ae4c377c45969259b8a8e02c6114990eb7eb47b407ac0893cc063832c7b40
.env DATABENTO_API_KEY: absent
.env DATABENTO_API_KEY2: absent
.env DATABENTO_API_KEY3: present (non-empty)
.env DATABENTO_API_KEY4: absent
$ sha256sum reports/stage_e34_zl_protocol.md  (v1.0 expected 46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b)
46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b  reports/stage_e34_zl_protocol.md
$ sha256sum -c reports/stage_e34_zl_protocol.sha256 (P10.4 list; summary)
  reports/stage_e34_zl_protocol.md: OK
  reports/stage_e34_zl_methods.md: OK
  reports/stage_e34_data_facts.md: OK
  reports/stage_e34_exposure.md: OK
  reports/stage_e34_briefs/L_lead_reconciliations.md: OK
  reports/stage_e34_briefs/P10_compute_ref.md: OK
  reports/stage_e32_discovery_protocol.md: OK
  reports/stage_e33c_briefs/protocol_v0.3.diff: OK
  reports/stage_e33_pipeline_freeze.sha256: OK
  reports/stage_e34_briefs/review/MathReview.md: OK
  reports/stage_e34_briefs/review/ProtocolReview.md: OK
  reports/stage_e34_briefs/review/FixLog.md: OK
  reports/stage_e34_briefs/review/FixVerify.md: OK
  reports/stage_e34_briefs/review/protocol_v0.1.md: OK
  reports/stage_e34_briefs/review/protocol_v0.1_to_v0.2.diff: OK
  reports/stage_e34_briefs/review/protocol_v0.2.md: OK
  reports/stage_e34_briefs/review/protocol_v0.2_to_v1.0.diff: OK
$ sha256sum -c reports/stage_e33_pipeline_freeze.sha256 (E.33 freeze list; counts)
rc=0
227 OK
$ sha256sum reports/stage_e33_pipeline_freeze.sha256
eb565a37f814953d0f86dd99e15a34c3bd19c7f0f670a8e7e1a44853a085173e
$ cat reports/stage_e36_zl_protocol_v1.1.sha256; sha256sum
4c37e4b793eb822830b884fb7bf386e3837a02a6205502332aa972c80b45012c  reports/stage_e34_zl_protocol_v1.1.md
46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b  reports/stage_e34_zl_protocol.md
b0e638191a0e49f9c577acb49c9dcf80943ecc924fa939fa7192c7e5d87fcfc8
$ cat reports/stage_e36_pipeline_freeze.sha256; sha256sum
# E.36 pipeline freeze list, written by reports/stage_e36_briefs/work/lead/freeze36.py build
# format: sha256sum (check: cd <repo root> && sha256sum -c <this file>); paths relative to the repo root
# the pipeline sha256 (protocol P7.1) is the sha256 of this file
add5451530204741d35fac313d6a2d53ddc17d3a7001549514255ea53edc25c2
$ sha256sum reports/stage_e34_zl_protocol_v1.1.md
4c37e4b793eb822830b884fb7bf386e3837a02a6205502332aa972c80b45012c  reports/stage_e34_zl_protocol_v1.1.md
$ free -m
               total        used        free      shared  buff/cache   available
Mem:           15118        3013        3531         513        9444       12105
$ ls reports | grep -c stage_e36
16
```

## 3. Results

### S2: the protocol amendment

v1.1 adds V58's P9.4 amendment and status lines. The diff is 68 lines in 3 hunks (reports/stage_e36_briefs/protocol_v1.1.diff); P1-P8 are byte-identical to v1.0. AmendReviewer (Fable): GO, 0 BLOCKING, 1 SHOULD FIX applied, 5 NOTE (reports/stage_e36_briefs/review/AmendReview.md). NOTES 1-2 concern the test stage's variance call (stage_e_verdict.edge_chain has no variance argument, and SF-1 returns DSR undefined for a single series). They are moot under K1 and stay on record for any later test stage.

### B3: Coder-A against Coder-B

| run | scope | result |
|---|---|---|
| r2 | 20 dates | labels 0 disagreeing cells of 24,800 rows; features 42 of 43 columns equal, F10_8 89 cells |
| r3 | 20 dates | 0 disagreements after the ruling fixes |
| r3full | 796 dates | 2,588 of 9,001,964 feature cells beyond G7, 164 rows, 8 dates, all FD2; the other 788 dates 0 |
| r5full, r5 | 796 dates, then the 20 | 0 cells, 0 keys, after R-S9-5 to -8 |
| r5labfull | all 796 x 5 labels | 0 of 3,980 tables disagree |

R-S8-4's full compare is what found the FD2 cells: B3's 20 dates hold no such date. Report: W/B3_agreement.md. Limits (PipelineRecheck N13): validity is not compared cell by cell, B-only keys exist, and the engine exists on A only.

### B4: leakage and synthetic tests

| test | result (final run) |
|---|---|
| LT1 | A r5a 200 of 200 pass, columns_outside_g7 0, rows_after_t_draws 0; B 3 of 3 smoke |
| LT2 | r5full, 796 x 5 both sides, 1,465,470 kept rows, 0 violations, 0 unexplained |
| LT7 | 3,920 decision checks equal, 195 decided-trade fills equal, 784 both-side fills equal, 578 fill-vs-table 0 mismatch |
| LT8 | recompute on A 3 of 3 smoke and the full draw; B has 3 draws at r5 (R-S12-4) |
| LT11 | A and B identical: 796 dates, 209,348 rows, 0 violations |
| LT12 | 96 of 96 |
| Synthetic | 0 cells over all 43 columns, plants 0 of 800, on 52 dates that hold no early-close and no FD2 date |

Reports: W/B4_leakage.md, W/B4_synth.md. Suites before C1: main 8,113 passed, 1 known failure, 8 skipped, 3 xfailed; pipeline/tests 539; tests_b4 92; implB/tests 169; lead tests 56; tests_b3 12. End of stage: section 5.

### B5: synthetic proofs

Null: Tier A non-empty in 0 of 20 seeds, PASS. Planted: pass count 20 of 20 (passes at >= 14), PASS. Centred null SD 0.0395 over 400 against 1/sqrt(796) = 0.0354; oracle SR_d mean 0.3334; best planted SR_d 0.2935 to 0.3841. ProofVerify (Fable) recomputed 800 configurations with zero disagreements. Carried: (a) ProofVerify did not re-run predictions to trades or the oracle; (b) LGBM null dispersion is about 1.4 times the iid reference; (c) T30 never passes G3 in the planted seeds. Report: W/B5_proofs.md.

### C: registration and search

Registered r010-E36, 200 ids, N 838 -> 1038 at 04:13:12 on 11-05, with b_test pinned at 0.1669670873964729. The search ran 04:14:33 to 04:59:43, rc 0: 200 of 200 DONE, 0 failed, 1,200 folds, measured 3,752.9 s against a stop of 23,895.1 s. After the run, 280 frozen files and 2,030 inputs showed 0 differences (W/c3/verify_after_search.log).

### The distribution beside the null

| series | n | mean | SD | q05 | median | q95 | max |
|---|---|---|---|---|---|---|---|
| real, all 200 | 200 | -0.0839 | 0.0583 | -0.1900 | -0.0877 | 0.0001 | 0.0516 |
| real, with trades | 185 | -0.0907 | 0.0553 | -0.1914 | -0.0914 | 0.0008 | 0.0516 |
| real, S_pool x {F15, T30} (the null's own grid), all | 20 | -0.0965 | 0.0601 | -0.1826 | -0.0755 | -0.0164 | 0.0000 |
| null per-configuration, all (no-trade at 0) | 400 | -0.1077 | 0.0916 | -0.2501 | -0.0887 | 0.0001 | 0.0682 |
| null F15, all | 200 | -0.0305 | 0.0433 | -0.1107 | -0.0203 | 0.0199 | 0.0682 |
| null T30, all | 200 | -0.1849 | 0.0547 | -0.2614 | -0.1916 | -0.0796 | -0.0474 |
| null per-seed maxima over 20 configurations, among those that traded | 20 | 0.0161 | 0.0282 | -0.0164 | 0.0085 | 0.0654 | 0.0682 |

Lines (source reports/stage_e36_briefs/work/c1/p7_2_at_N.json): SR0 0.1158, G3 0.1746, binding 0.2028. Real SR_d at or above: SR0 0, G3 0, binding 0. Real maximum 0.0516. Null per-seed maxima (among those that traded) at or above the real maximum: 4 of 20. Real SR_d above 0: 10; above the null's q95 0.0001 (all): 10; above the null's q95 0.0030 (with trades, real with trades): 7; above the largest of the 400 (0.0682): 0.

Full tables and the figure: reports/stage_e36_null_report.md section 4 and W/d/stats/fig/D3_sharpe_hist.png. The null covers S_pool x {F15, T30} only. Its per-seed maxima are over 20 configurations, not 200.

On the null's own 20 configurations the real T30 series lose less than their null at 9 of 10 grid points and all stay negative; the real F15 series lose more at 8 of 10. The T30 gaps in net per trade run 0.07 to 1.28 ticks. A difference in costs or fills between the synthetic market and the real one could produce them, and so could direction information too small to cover costs; fewer trades also pull SR_d toward 0. The gap was not decomposed, so this return cannot say which. It is no evidence of a net edge.

### The selection table

All 200 in P8's total order: reports/stage_e36_selection.md section 5. The 10 best, gates ignored:

| rank | id | set | label | model | SR_d | se | SR_d - se | t | DSR | trades | trades/date | dates share | mean net | G1 | G2 | G3 | G4 | G5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | E36-CT15G2200 | S_crush | T15 | LGBM | 0.0516 | 0.0158 | 0.0358 | 1.455 | 2.32e-05 | 4 | 0.005 | 0.004 | 26.370 | N | Y | N | N | N |
| 2 | E36-PF15L010E | S_prop | F15 | LOGIT | 0.0469 | 0.0301 | 0.0168 | 1.323 | 0.0109 | 21 | 0.026 | 0.016 | 5.691 | N | Y | N | N | N |
| 3 | E36-CT15G3200 | S_crush | T15 | LGBM | 0.0355 | 0.0178 | 0.0177 | 1.001 | 3.01e-06 | 1 | 0.001 | 0.001 | 10.120 | N | Y | N | N | N |
| 4 | E36-BT15G3050 | S_book | T15 | LGBM | 0.0355 | 0.0178 | 0.0177 | 1.001 | 3.01e-06 | 1 | 0.001 | 0.001 | 24.120 | N | Y | N | N | N |
| 5 | E36-CT30L001E | S_crush | T30 | LOGIT | 0.0263 | 0.0336 | -0.0072 | 0.743 | 0.0038 | 90 | 0.113 | 0.059 | 1.842 | N | Y | N | N | N |
| 6 | E36-BF15L100E | S_book | F15 | LOGIT | 0.0051 | 0.0342 | -0.0291 | 0.144 | 5.99e-04 | 42 | 0.053 | 0.031 | 0.406 | N | N | N | N | N |
| 7 | E36-PF15L001A | S_prop | F15 | LOGIT | 0.0048 | 0.0357 | -0.0309 | 0.136 | 9.44e-04 | 34 | 0.043 | 0.028 | 0.649 | N | Y | N | N | N |
| 8 | E36-PF15L100E | S_prop | F15 | LOGIT | 0.0029 | 0.0357 | -0.0328 | 0.083 | 7.95e-04 | 48 | 0.060 | 0.036 | 0.307 | N | N | N | N | N |
| 9 | E36-BF15L010E | S_book | F15 | LOGIT | 0.0014 | 0.0351 | -0.0338 | 0.039 | 5.66e-04 | 20 | 0.025 | 0.010 | 0.220 | N | N | N | N | N |
| 10 | E36-PF15G3200 | S_prop | F15 | LGBM | 0.0014 | 0.0353 | -0.0339 | 0.039 | 5.96e-04 | 60 | 0.075 | 0.075 | 0.070 | N | N | N | N | N |

Thresholds at N 1038: SR0 0.1158, G3 0.1746, b_test 0.166967, G4 = binding 0.2028, SR80_test 0.1957. BH at q 0.10 rejects 0 of 200 (smallest p 0.0728). Holm rejects 0. PBO 0.5286, against the protocol's quoted null band of about 0.13-0.83.

### Robustness

D2 applies to a Tier A configuration, and there is none. G5's parts were computed for all 200: passing alone a 1, b 0, c 0, d 1. P6.4's execution variants and the Topstep 50K simulation need a test list and did not run.

The VECM report ran under K1 because protocol P6.5 says "whether or not anything passes" (open choice 1). It selects nothing. Its result: the fits find a crush-shaped relation and no fast closure of it, and they do not show which leg closes it. Read alone, the required numbers would suggest ZL adjusts: the closing sign on 73% of dates, LR rejecting on 32%, and a 40-window mean share of 0.32 (CI 0.12 to 0.53). A placebo with no link between ZL and the other legs gives the same rejection shares and a mean share of 0.30, inside that CI. That comparison rests on runs beyond the brief that have no tests of their own (W/d/VECM_report.md section 1).

### Finding: the dates the search never traded

131 of the 796 OOF dates carry no trade in any configuration, so all four sets trade inside the same 665 dates. 50 are P1.4 exclusions. The other 81 are dates where P3.6 rule 5 removes every minute.

- **Cause.** The definitions' limit fields do not update daily: 155 same-front changes, 133 on a Monday and 22 on a Tuesday. None of the 81 is a Monday (Tue 5, Wed 18, Thu 24, Fri 34). A ZL 1-minute close lies beyond a stored limit on 92 dates, 74 of them among the 81, which a live limit would not allow.
- **Size.** Rule 5 removes 35,900 of 209,348 F15 minutes (17.1%) and touches 221 of 746 tradeable dates.
- **Standing.** This is the rule as written. Reading E33:L21 records the same finding on ZM, and the user's decision V52 item 2 kept the rule for discovery. Both coders implement it literally and agree on all 796 dates (r5labfull), so there was no amendment and no re-run.
- **Meaning.** The search says nothing about those 81 dates. They were not traded and not trained on, and they enter the series as 0.
- **Not foreseen.** Neither protocol v1.1 nor reports/stage_e34_data_facts.md records this for ZL. LabelCoder saw one such date among the 20 B3 dates (2022-10-21), but the 796-date count was first computed after the search. V52's open question, daily limits from another source, carries to any later ZL stage.

Counts and reasoning: reports/stage_e36_null_report.md section 10. D5 reached the same ruling independently from the label store and the definitions (reports/stage_e36_briefs/review/StatsReview_d.md, item 13 and N1).

### K1 and K2

K1 holds: Tier A is empty, so there is no test list, finalists file or purchase request. K2 applies to Tier A and was not run. Measured e80 for every configuration, the formula's figures and the null statement per family ("no statement" for all four) are in the null report, sections 6 and 8. Tier B (E36-CT15G2200, E36-PF15L010E) is moot.

## 4. Delegation record

Lead: 14 sessions on claude-opus-5-5 at max effort. One row per spawn, from the transcripts (W/cost/ret_cost_tokens.md section 3); x n is the number of assistant records.

**Reviewers' models.** Every Fable-routed spawn ran on claude-fable-5-1 by its transcripts' message.model (W/cost/models_confirmed.md): AmendReviewer, ProofReviewer, ProofVerify, MathReviewer, PipelineReviewer, CodeReadFeat, CodeReadLab, CodeReadRest, PipelineRecheck, MathRecheck, VerifyWorker and StatsReviewer. The script flags CodeReadLab because its transcript also holds one 0-token <synthetic> stub, written when the usage limit cut it; session 3's four Opus coders show the same stub. No other model appears. This settles STATE lines 748 and 781. STATE holds no agent ids for session 1's AmendReviewer, DataCheck, DataCoder36 and SearchCoder; the transcripts cover them.

| Agent | File | Model from the transcript | Effort | Session | First record | Last record | Status |
|---|---|---|---|---|---|---|---|
| AmendReviewer-FableXHigh | worker-xhigh | claude-fable-5-1 x11 | xhigh | 1 | 10-29 16:54:34 | 10-29 17:03:56 | done |
| DataCheck-SonnetMed | worker-medium | claude-sonnet-5-5 x11 | medium | 1 | 10-29 16:54:39 | 10-29 16:56:43 | done |
| DataCoder36-OpusXHigh | worker-xhigh | claude-opus-5-5 x95 | xhigh | 1 | 10-29 17:01:57 | 10-29 17:24:51 | done |
| FeatureCoder-OpusMax | worker-max | claude-opus-5-5 x49 | max | 1 | 10-29 17:02:03 | 10-29 17:26:27 | stopped at usage limit; re-spawned |
| LabelCoder-OpusMax | worker-max | claude-opus-5-5 x71 | max | 1 | 10-29 17:02:09 | 10-29 17:26:27 | stopped at usage limit; re-spawned |
| FeatureCoder2-OpusMax | worker-max | claude-opus-5-5 x46 | max | 1 | 10-29 17:02:15 | 10-29 17:26:27 | stopped at usage limit; re-spawned |
| LabelCoder2-OpusMax | worker-max | claude-opus-5-5 x57 | max | 1 | 10-29 17:02:21 | 10-29 17:26:28 | stopped at usage limit; re-spawned |
| SearchCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x4 | xhigh | 1 | 10-29 17:02:26 | 10-29 17:02:42 | stopped within a minute: 7 workers, cap 6 |
| SearchCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x72 | xhigh | 1 | 10-29 17:05:09 | 10-29 17:19:12 | done; second launch |
| ProofCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x39 | xhigh | 1 | 10-29 17:19:37 | 10-29 17:26:28 | stopped at usage limit; re-spawned |
| StatsCostCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x14 | xhigh | 1 | 10-29 17:25:37 | 10-29 17:26:28 | stopped at usage limit, just started; re-spawned |
| FeatureCoder-OpusMax | worker-max | claude-opus-5-5 x163 | max | 2 | 10-29 19:00:46 | 10-29 20:51:00 | done; two fix resumes |
| LabelCoder-OpusMax | worker-max | claude-opus-5-5 x69 | max | 2 | 10-29 19:00:59 | 10-29 19:16:49 | done |
| FeatureCoder2-OpusMax | worker-max | claude-opus-5-5 x123 | max | 2 | 10-29 19:01:12 | 10-29 20:26:40 | done; one fix resume |
| LabelCoder2-OpusMax | worker-max | claude-opus-5-5 x83 | max | 2 | 10-29 19:01:25 | 10-29 19:24:30 | done |
| ProofCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x121 | xhigh | 2 | 10-29 19:01:37 | 10-29 19:49:28 | done |
| StatsCostCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x83 | xhigh | 2 | 10-29 19:01:45 | 10-29 19:18:09 | done |
| DataCounts-SonnetHigh | worker-high | claude-sonnet-5-5 x26 | high | 2 | 10-29 19:18:03 | 10-29 19:55:08 | done; DC3 resumed |
| TestCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x153 | xhigh | 2 | 10-29 19:25:38 | 10-29 20:08:47 | phase 1 done; started before feature coders finished |
| SynthTestCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x122 | xhigh | 2 | 10-29 19:25:47 | 10-29 20:12:35 | done; started before feature coders finished |
| ProofReviewer-FableXHigh | worker-xhigh | claude-fable-5-1 x28 | xhigh | 2 | 10-29 19:50:14 | 10-29 20:05:34 | done |
| ReadingsDrafter-OpusMax | worker-max | claude-opus-5-5 x134 | max | 2 | 10-29 19:55:37 | 10-29 20:44:05 | done |
| FixCoderA-OpusXHigh | worker-xhigh | claude-opus-5-5 x28 | xhigh | 3 | 10-29 21:06:06 | 10-29 21:11:44 | lost at weekly limit; re-spawned |
| FixCoderB-OpusXHigh | worker-xhigh | claude-opus-5-5 x29 | xhigh | 3 | 10-29 21:06:12 | 10-29 21:11:00 | lost at weekly limit; re-spawned |
| WatchCoder-OpusHigh | worker-high | claude-opus-5-5 x12 | high | 3 | 10-29 21:08:09 | 10-29 21:09:59 | lost at weekly limit; re-spawned |
| FreezeCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x19 | xhigh | 3 | 10-29 21:08:14 | 10-29 21:09:39 | lost at weekly limit; re-spawned |
| FixCoderA-OpusXHigh | worker-xhigh | claude-opus-5-5 x92 | xhigh | 4 | 11-04 03:12:13 | 11-04 03:40:36 | done |
| FixCoderB-OpusXHigh | worker-xhigh | claude-opus-5-5 x60 | xhigh | 4 | 11-04 03:12:18 | 11-04 03:24:31 | done |
| ProofVerify-FableXHigh | worker-xhigh | claude-fable-5-1 x43 | xhigh | 4 | 11-04 03:12:23 | 11-04 03:26:55 | done |
| WatchCoder-OpusHigh | worker-high | claude-opus-5-5 x22 | high | 4 | 11-04 03:12:27 | 11-04 03:20:08 | done |
| FreezeCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x69 | xhigh | 4 | 11-04 03:20:45 | 11-04 03:39:27 | done |
| FixCoderA2-OpusXHigh | worker-xhigh | claude-opus-5-5 x65 | xhigh | 6 | 11-04 08:33:31 | 11-04 08:56:02 | stopped by user pause; re-spawned |
| FixCoderB2-OpusXHigh | worker-xhigh | claude-opus-5-5 x68 | xhigh | 6 | 11-04 08:33:32 | 11-04 08:55:32 | stopped by user pause; readings completed by lead |
| FreezeFix-SonnetHigh | worker-high | claude-sonnet-5-5 x15 | high | 6 | 11-04 08:33:33 | 11-04 08:36:03 | done |
| FixCoderA2-OpusXHigh | worker-xhigh | claude-opus-5-5 x31 | xhigh | 7 | 11-04 14:04:39 | 11-04 14:16:41 | done; deviations logged |
| B3Check-OpusXHigh | worker-xhigh | claude-opus-5-5 x38 | xhigh | 8 | 11-04 14:26:09 | 11-04 14:43:10 | done |
| SynthRerun-OpusXHigh | worker-xhigh | claude-opus-5-5 x37 | xhigh | 8 | 11-04 14:26:10 | 11-04 14:43:46 | done |
| FixCoderB3-OpusXHigh | worker-xhigh | claude-opus-5-5 x31 | xhigh | 9 | 11-04 14:50:56 | 11-04 15:05:05 | done |
| TestFix-OpusHigh | worker-high | claude-opus-5-5 x22 | high | 9 | 11-04 14:50:57 | 11-04 15:01:06 | done; one follow-up |
| FullCompare-SonnetHigh | worker-high | claude-sonnet-5-5 x18 | high | 9 | 11-04 15:08:47 | 11-04 15:11:06 | done |
| MathReviewer-FableXHigh | worker-xhigh | claude-fable-5-1 x45 | xhigh | 9 | 11-04 15:08:49 | 11-04 15:48:16 | done |
| PipelineReviewer-FableXHigh | worker-xhigh | claude-fable-5-1 x19 | xhigh | 9 | 11-04 15:08:51 | 11-04 15:14:53 | done |
| LTRunner-SonnetHigh | worker-high | claude-sonnet-5-5 x17 | high | 9 | 11-04 15:08:54 | 11-04 15:15:36 | done |
| FD2Trace-OpusXHigh | worker-xhigh | claude-opus-5-5 x31 | xhigh | 9 | 11-04 15:12:38 | 11-04 15:27:02 | done |
| CodeReadFeat-FableXHigh | worker-xhigh | claude-fable-5-1 x18 | xhigh | 9 | 11-04 15:16:33 | 11-04 15:34:59 | done |
| CodeReadLab-FableXHigh | worker-xhigh | claude-fable-5-1 x21 | xhigh | 9 | 11-04 15:16:35 | 11-04 16:28:42 | cut by usage limit; report on disk |
| CodeReadRest-FableXHigh | worker-xhigh | claude-fable-5-1 x25 | xhigh | 9 | 11-04 15:29:45 | 11-04 15:50:07 | done |
| FixCoderA3-OpusXHigh | worker-xhigh | claude-opus-5-5 x21 | xhigh | 10 | 11-04 18:15:28 | 11-04 18:28:34 | done |
| FixCoderB4-OpusXHigh | worker-xhigh | claude-opus-5-5 x17 | xhigh | 10 | 11-04 18:15:29 | 11-04 18:40:25 | return lost with session; verified from disk |
| B3Full-OpusHigh | worker-high | claude-opus-5-5 x18 | high | 11 | 11-05 00:43:18 | 11-05 00:53:33 | done |
| SynthR5-OpusHigh | worker-high | claude-opus-5-5 x27 | high | 11 | 11-05 00:43:21 | 11-05 00:52:25 | done |
| LTRunner-SonnetHigh | worker-high | claude-sonnet-5-5 x16 | high | 11 | 11-05 00:43:24 | 11-05 00:53:05 | done |
| PipelineRecheck-FableXHigh | worker-xhigh | claude-fable-5-1 x57 | xhigh | 11 | 11-05 01:03:45 | 11-05 01:20:29 | done |
| MathRecheck-FableXHigh | worker-xhigh | claude-fable-5-1 x28 | xhigh | 11 | 11-05 01:03:47 | 11-05 01:34:24 | done |
| TestRunner-SonnetHigh | worker-high | claude-sonnet-5-5 x13 | high | 12 | 11-05 03:04:08 | 11-05 03:29:44 | no final return; lead read its logs |
| StatsCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x23 | xhigh | 13 | 11-05 05:11:36 | 11-05 05:31:53 | done |
| VerifyWorker-FableXHigh | worker-xhigh | claude-fable-5-1 x28 | xhigh | 13 | 11-05 05:11:39 | 11-05 05:31:42 | done |
| VecmCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x57 | xhigh | 13 | 11-05 05:11:42 | 11-05 06:00:11 | done |
| StateDigest-SonnetHigh | worker-high | claude-sonnet-5-5 x11 | high | 13 | 11-05 05:12:33 | 11-05 05:16:17 | done |
| StatsReviewer-FableXHigh | worker-xhigh | claude-fable-5-1 x27 | xhigh | 14 | 11-05 06:10:55 | 11-05 06:30:55 | done |
| CostTable-SonnetHigh | worker-high | claude-sonnet-5-5 x9 | high | 14 | 11-05 06:11:44 | 11-05 06:13:26 | done |

Resumed by SendMessage, no new spawn: DataCounts DC3, FeatureCoder and FeatureCoder2 fixes, TestFix's follow-up. Workers spawned no further workers. The two implementations were kept apart: Coder-B's briefs and code are under W/implB.

## 5. Verification

### Independent checks

Every Fable-routed spawn's model is confirmed from its transcript: section 4.

| Check | Who | Result |
|---|---|---|
| S2 diff | AmendReviewer | GO; 0 BLOCKING, 1 SHOULD FIX applied, 5 NOTE |
| B5 proof code | ProofReviewer | 0 BLOCKING, 1 SHOULD FIX applied, 9 NOTE |
| B5 numbers | ProofVerify | zero disagreements; Tier A equal on 40 of 40 seeds; 800 configurations within 1e-9 relative |
| B7 pipeline, first pass | PipelineReviewer | GO conditional; 0 BLOCKING, 2 SHOULD FIX, 7 NOTE; partial by its own words |
| B7 math | MathReviewer | 0 BLOCKING, 1 SHOULD FIX, 6 NOTE |
| B7 second pass, code read | CodeReadFeat, CodeReadLab, CodeReadRest | Feat 0 BLOCKING, 1 SHOULD FIX, 8 NOTE; Rest 1 BLOCKING, 2 SHOULD FIX, 15 NOTE, all fixed by R-S9-6 to -9; Lab report cut at the usage limit, SF-L1 ruled by R-S9-10 |
| B7 after the fixes | PipelineRecheck, MathRecheck | GO conditional, then met: 0 BLOCKING, 4 SHOULD FIX closed, 14 NOTE; Math 0 BLOCKING, 0 SHOULD FIX, 5 NOTE, 300 of 300 feature cells and 18,396 label cells agree |
| D4 recomputation | VerifyWorker | AGREE: 200 of 200 re-simulated from the fold predictions and labels, 190,658 trades; every gate, rank and tier equal; Tier A empty confirmed |
| D5 adversarial review | StatsReviewer | 0 BLOCKING, 4 SHOULD FIX, 17 NOTE |

Two implementations were compared by tests_b3/compare_b3.py (section 3), and every B3 and full-store run is on disk under W/b3_runs/.

### D4 and D5, in detail

- **D4.** W/d/D4_verify.md. Its four differences are in section 6, item 12. It compared an earlier D_stats.json (8e617016, written 05:23:39). The final file (e144ee44, written 05:30:22) came after, so the lead re-ran D4's own comparison on it: 12,990 items, 28 differences, of the same two kinds (W/e/d4_recompare/).
- **D5's independent work.** A VECM estimator written from the brief alone agrees on 24 seeded dates within 1e-6 relative (worst 4.6e-12). P6.2's reported-only statistics of the 10 best, recomputed from the fold predictions and label store, differ by at most 2.1e-17. The null block, real distribution, families, LT11 shares, e80 tables and selection table all agree. Its own scan reproduces the 81 dates and the rule 5 reading.
- **D5 did not do.** It did not re-run the VECM sensitivities, the bootstrap, scenarios R1 to R9 or the placebo. It did not read the VECM report's per-year tables line by line, or open make_md.py.

### D5's SHOULD FIX items

| Item | What D5 found | What was done |
|---|---|---|
| S1 | The VECM headline's "look the same" overstated, and its third clause rests on untested runs beyond the brief | Rewritten to give the required numbers first, then the placebo, and to say what it rests on |
| S2 | The null report's "agree on all 796 dates" was said to be wrong, since B3 covers 20 | Ruled against the premise: r5labfull compares all 796 dates. D5 read W/B3_agreement.md, which does not record that run. Citation corrected |
| S3 | "a gap under about a tick" is wrong: two T30 gaps exceed a tick | Rewritten with the computed range, 0.07 to 1.28 ticks (D5 wrote 0.3 to 1.3; one gap is 0.07). D5's wording "measures the synthetic's realism, not an edge" was not used, because the gap was not decomposed and weak direction information could also produce it |
| S4 | A table header hid that its minimum and median are over configurations with trades | Header corrected in make_md.py; D_stats.md regenerated |

### D5's NOTE items

- **Applied.** N1 (the ZL count was not foreseen: null report section 10 and section 3 above), N4 (tie rule), N5 and N8 (coverage and single-window sentences in the VECM report), N6 (Kendall sentence), N12 (placebo sentence), N13 (asserts on typed prose numbers), N14 (duplicate figure line), N15 (section 1 of the null report), N16 (cross-reference).
- **Carried here, no file changed.** N2: test_holm_K9 rows 2-3 are first-step bars at K = 9k. They sit in frozen select36.py and D4's record stays as written.
- **No action needed.** N3, N7, N9, N10, N11, N17. N9 confirms the lead's reading that the VECM runs under K1 and no other P6.4 or P6.5 item does.

### Tests at the end of the stage

- **Main suite,** `uv run pytest -q -p no:cacheprovider`, 06:10:50 to 06:31:16, with a watcher enforcing the 2 GB rule and 12,145 MB available at the start: 1 failed, 8,113 passed, 8 skipped, 3 xfailed, 54 warnings, 1,220.57 s, rc 1 (W/e/pytest_end.log). The failure is the known tests/test_h6_rod_run.py::test_the_lead_set_constants_and_the_cli_refuses_a_wrong_freeze_sha, reported, not fixed.
- **Part D tests the suite does not collect,** W/d/stats and W/d/vecm/test_vecm36.py: 121 passed (W/e/pytest_d.log), and 121 passed again after D5's fixes.
- **After the suite,** the only edits were report text under W/d and W/e, which the suite does not collect. It was not run a second time. R9, the bootstrap coverage runs and the placebo still have no tests of their own.

## 6. Open choices

Every choice the prompt left open, as decided and logged. Full text: reports/stage_e36_protocol_readings.md (hashed before C1; no reading added after it), the STATE file, and the stage's reports.

### Choices at the K1 branch (sessions 13 and 14, after P8)

1. **VECM report under K1.** Protocol P6.5 runs it "whether or not anything passes"; prompt D2 says only after the test list is hashed; prompt line 41 says the protocol wins. So it ran. The other P6.4 and P6.5 items need a test list and did not run.
2. **VECM readings R-V1 to R-V5,** quoted in W/d/VECM_report.md section 2. Hansen's grid bootstrap and the bivariate IS/CS/ILS device were not run: M2 lists them, protocol P6.5 does not.
3. **VecmCoder went beyond its brief.** It added calibration scenarios, a placebo and anchors. No required number depends on them, and R9, the coverage runs and the placebo have no tests of their own. One of its tests was widened after a measured coverage (23 of 30 against a guessed bound of 24, then 376 of 400 over 100+ windows).
4. **Topstep only.** No per-firm table (P8, E.32b recs 4.5).
5. **Tier B reading "continue".** select36 writes both readings, and they give the same two configurations. Moot under K1.
6. **No test list and no finalists file** under K1, so N-C1 (R-S11-7, a condition on the Part E runner) and R-S11-8's condition on later stages have nothing to apply to. They stay on record for any later stage.
7. **Rule 5: no amendment and no re-run.** The lead's check found 81 whole dates removed by a stale weekly band. Under E33:L21 and V52 item 2 this is the rule as written. It is reported as a finding (null report section 10) and put to the user as D2.
8. **Two checks the prompt did not ask for,** both report-only and selecting nothing: the rule-removal counts beyond what P3.6 names (band note, whole dates), and the like-for-like table of real against null on the null's 20 configurations (null report section 4). Reading: the T30 and F15 gaps are reported, not decomposed, and not read as evidence of a net edge.
9. **BH and Holm conventions.** One-sided p = 1 - Phi(t) per P6, with no-trade series at p = 1 and kept in m. PBO uses all 200 series, the no-trade ones at 0, as select36 does. Both are reports.
10. **The null statement's reference numbers** use run-order ordinals for the bootstrap seeds, because no hashed list gives an ordinal. No criterion depends on them.
11. **LT11's "other" cause:** 9.66% of F09c rows have flag 0 for a cause LT11 does not split. Reported as counted, not chased.
12. **D4's four differences,** none affecting a flag, as D5 ruled them: se null on 15 constant series is a representation and needs no fix; test_holm_K9 rows 2-3 are first-step bars at K = 9k, not Holm steps of 9 as D4 read them (report-only, frozen, used by nothing); g5.max_month tie labels now carry a stated tie rule; the per-label trade stats population is now in the table header.
13. **D5's S2 ruled against its premise.** D5 said the 796-date label trees were never compared, having read W/B3_agreement.md. They were, in r5labfull (W/b3_runs/r5labfull.md, R-S11-6). The citation in the null report was corrected and D5's proposed wording was not used. Evidence: section 5.

### Disclosures

- **Lead, session 13 (prompt scope line 301).** While looking for a report format at 05:08:54, after the freeze, registration, C3 and P8, the lead opened E.33 result tables on ZM (reports/stage_e33c_briefs/work/D_stats.md lines 225-333, reports/stage_e33_STATE.md lines 366-393). No pipeline, trial or selection choice could depend on them, and no number from them enters an E.36 figure.
- **StatsCoder.** It printed K6 ZL's q_c and tier once, beyond its brief, and read the readings file's R-FW-1 E.33 summary figures through a grep. Neither enters any output (W/d/D_stats.md section 5).
- **Workers' opening of E.33 outcomes.** Briefs forbid it. R-FW-1 and R-FW-2 record the firewall.
- **PipelineReview N6.** The Databento ohlcv schema page GET is disclosed with its UTC time and sha256 (R-S1-2). It was a public page and no Databento client was used.
- **R-S12-2.** LT2 and search36.load_tables ran on the label store before C1, reading flags, times, pass or fail and shapes only.

### Deviations and carried items

- **Stops.** Session 1 stopped at a usage limit (17:26:41); session 3's four workers were lost to the weekly limit and re-spawned in session 4; a user pause at 08:53 on 11-04 stopped FixCoderA2 and FixCoderB2; session 9 stopped at a usage limit and CodeReadLab was cut there (its report is complete except the scan line, which the lead filled from gaps.csv; it was not re-spawned); session 10 was lost at 18:44 on 11-04, for example by a reboot, and FixCoderB4's return with it, though its work was verified from disk.
- **Worker count.** 7 workers ran against the prompt's cap of 6 at 17:03 on 10-29, and SearchCoder's first launch was stopped within a minute. V59 later set the cap at 4.
- **Order.** The estimate table was printed at 17:01, after the two light S2 spawns. Coders started on v1.1 before AmendReview returned; P1-P8 are byte-identical to v1.0, so it could not change what they implement. TestCoder and SynthTestCoder started before the feature coders finished.
- **The watchdog.** R-S5-W's W7 order was not met: the watchdog's first status came 21 s after the first fold start, because of the lead's own launch script (setsid forked, so the process group read empty). Counts were logged before the first fit and matched; no measured time was lost.
- **Lead errors, corrected and logged.** R-B3-F5 (codes reversed), R-B3-F3's reason, R-S3-E11's "both readings are causal" (R-S5-A3), R-S7-3, R-S3-FC19's reason (R-S9-8), the --processes 8 error in session 5's and 6's plans (caught before launch), and session 13's lead reading above.
- **Lead's C2 projection was low.** About 2,800 s against 3,752.9 s. The R_ZL reference came out about 2.1 times the measured time, and E.33's anchors far above ZL's fold times. Not traced; no result was opened to explain it.
- **Timestamps corrected from mtimes or transcripts.** Session 3's "21:16" line was written at 21:09:54 PDT; session 5's brief and ruling headers; session 6's chat table said "08:59" (about 08:42); SynthRerun's 14:44 is a notification's time.
- **Context limit.** Session 6 passed 150k tokens at 08:41 with two workers running; the wipe was planned for their return. Session 8 wiped at about 165k before spawning FixCoderB3 and TestFix, so a wipe would not kill them. Session 5 read the whole prompt rather than by search and wiped without spawning.
- **Worker deviations.** DataCounts DC3 used stream_zl. FixCoderA2's wait loop spun one core at nice 0 for about 2 minutes; it killed only its wrapper, so its B3 build has no rc line; its progress file had two premature "finished" lines, each corrected. FixCoderB2's PARTIAL readings were completed by the lead from its scratch files. TestRunner never wrote work/b7_close/pytest_summary.md and ended without a final return, so the lead read its logs; tests_b3 was missing from its brief and the lead ran it (12 passed).
- **Failed step.** The full-chain labels step failed once (rc 1, sigma-source refusal); the old tree is kept at D/labels_superseded_s8/04a866e75225, byte-equal on the 20 dates.
- **Review scope.** The first PipelineReview pass was partial by its own words, so a second was added. R-S11-5 and R-S8-4 go beyond B3's 20 dates, and that is what found FD2.
- **Coverage limits.** R-S11-9 discloses 21 crossed states; R-S11-12 lists what has no real case; the synthetic stream holds no early-close or FD2 date; compare_b3 --dates "all" was not accepted; compare_b3 limits as in section 3; LT8's recompute ran on A only, with B at 3 draws (R-S12-4); LTRunner's projections were taken under load; SynthR5 noted that DERIVED/b4/synth/3602/meta.json predates an edit of synth_source36.py, so its stored sha differs.
- **Hash lists.** R-S9-3's "against its manifest": the manifest holds code hashes, not table hashes, so C1 made hash lists W/c1/*.sha256 (R-S12-3).
- **Planning figures only.** The measured 1.86-tick spread takes c_f from 2.38 to 3.24 and F09c's break-even from 52% to 71%; no gate uses them. INTERFACE36 3.2 errata are logged.
- **D5's header time.** StatsReview_d.md says its work ran to 06:40; its file was last written and its return arrived by 06:31:01. The return's times come from `date` and the transcripts.
- **Stray files.** An empty runner log at 03:30:51 from pipeline/tests' real-root refusal test; B3Check's stale file in work/B3Check_scratch/sets/ (ignore).
- **Record gaps.** STATE holds no agent ids for session 1's AmendReviewer, DataCheck, DataCoder36 and SearchCoder; the transcripts settle their models (section 4). STATE lines 748 and 781 differ on which reviewers had a confirmed model; the transcripts confirm all 12 Fable-routed spawns (section 4).
- **Before the commit.** reports/stage_e34_briefs/work/DataFacts-SonnetHigh/opens.log, which the E.34 guard appended to in this stage, is saved under W/ and restored to HEAD, so it is not in the commit.

### Every lead ruling in the readings file (91 entries; first words of each)

- R-0: Inherited readings. Protocol 0.4: where the text says "as E.32 Pn.m", E.32's text applies word for word after the substitutions. E.33 (the run stage of E.32) recorded how...
- R-S1-1: "The stage never imports or calls the Databento client" (prompt S1). Readings: (a) no Historical or Live client object is created; (b) the `databento` package, which cont...
- R-S1-2: Saving the bar-stamp schema page (protocol 0.3: "the run stage saves and hashes the schema page that states it before the registration") against the prompt's "no Databent...
- R-S1-3: What the page says, against 0.3's premise. The page (line 13): "The `ts_event` timestamp marks the start of each interval."; (line 19) "`ts_event` | uint64_t | The inclus...
- R-S2-1: Where v1.1 lives (prompt Deliverable 1). Chosen: a new file reports/stage_e34_zl_protocol_v1.1.md; v1.0 stays unchanged at reports/stage_e34_zl_protocol.md, so E.34's sha...
- R-B3-1: The 20 B3 dates (prompt B3: "chosen by seed 20261029"). E.33 drew default_rng(20261028).choice(796, 20), which samples with replacement. Chosen: sorted(numpy.random.defau...
- R-B4-1: LT8's and LT1's draws (P4.1 LT8: 200 decision times, seed 20261029; E.32 P4.1 LT1: 200 times, seed 20261027). Chosen (fixed at 16:52 PDT): numpy default_rng(seed): a date...
- R-P1-1: The split-store check (P1.1, X rule 2: "on 3 dates (equal record counts per date)"). Chosen dates: 2020-12-01 (first), 2021-01-04 (largest ZL record count, DF34 section 3...
- R-FW-1: Firewall disclosure (P1.5 rule 10, X rule 3). The prompt lists reports/E.33c_RETURN.md as read-first; protocol P1.2 bans its sections 3.4-3.8 and the protocol wins. The E...
- R-FW-2: Worker firewall (RULES36 rule 1). Stricter than X rule 3: workers may not open reports/E.33c_RETURN.md or reports/E.33b_RETURN.md at all, nor reports/E.33_RETURN.md outsi...
- R-B5-1: B5 proof scale and criteria (P4.2 v1.1 = E.32 P4.2, lines 505-534, after P0.4: S5 -> S_pool, FH15/TB30 -> F15/T30, N 838 -> 1038). Declared by the lead in reports/stage_e...
- R-B5-2: The planted feature (E.32 P4.2: "one F3 feature carries a signal"; v1.1 P4.2: "[quote removed: 18 words]"). R...
- R-S3-E44a: The watchdog's inputs (R-S3-E44; reports/stage_e34_briefs/P10_compute_ref.md sections 2-3). Measured search wall time = B + F. B = the production feature build's wall tim...
- R-B3-F1: F10.7's book states when several F_LAST updates share one ts_recv (F10.7: "[quote removed: 18 words]"; FeatureCode...
- R-B3-F2: QI1s where the computation would need a state from before the open of t's interval (the 08:30:01 mark of F10.8's 300 marks at minute i = 0: t_c = 08:30:00 and the state a...
- R-B3-F3: One-sided or bad pairs in OFI (F10.1-F10.3) and CR5 (F10.9): "contributes 0 and is counted" (FeatureCoder-2 (b): not computable, counted, a window holding one is invalid;...
- R-B3-F4: (lead 20:13; evidence work/B4_synth.md section 4) F10.10/F10.11 tests at a bad or one-sided state (FeatureCoder-6 (iii)-(iv): a bad state before the set or at the batch e...
- R-B3-F5: (lead 20:13; CORRECTED 20:34: the 20:13 text described the two codes the wrong way round, as FeatureCoder reported at its return and work/B4_synth.md section 4.5 shows) F...
- R-B3-T1: TestCoder-2 (R-B4-1's draw order): accepted. All 200 date indices are drawn first, then all 200 minutes, from one generator (seed 20261027 for LT1, 20261029 for LT8); wor...
- R-B3-T2: TestCoder-6 (LT8 deletes bars by swapping data36.load_bars_raw inside the builder's process, which also hides later bars from cal36's whole-store tables): accepted as str...
- R-B3-T3: Coverage: the 20 real B3 dates hold no excluded date, no fill fallback and no bad or one-sided book inside a label span, so those paths are proven by SynthTestCoder's rec...
- R-S3-E03: (R-B3-F3 confirmed; reason restated). Flag: v1.1:431 (F10.1-F10.3) and :435 (F10.9) say "contributes 0 and is counted", which reads like E.33's rejected reading (b). Chos...
- R-S3-E02: Staleness of a ZS or ZM close at F09 window sample points (FeatureCoder-1 revised / FeatureCoder2-3). Chosen: staleness is tested at t and at every sample point (both cod...
- R-S3-E04: L1.4, L1.6, L1.8 from the clipped L1.1, then clipped (FeatureCoder-3 / FeatureCoder2-18): accepted as both coders do; v1.1:372-373 states the rule in full (IF36:13 (a)),...
- R-S3-E06: F10.7's state set when the last bid_1 change shares its ts_recv with earlier updates (FeatureCoder-4 (ii) / Coder-B's R-B3-F1 fix). Chosen: A's: when t_c is the time of t...
- R-S3-E08: QI1s at a crossed or locked two-sided state (FeatureCoder-4 (v) / FeatureCoder2-8 validity part). Chosen: A's: QI1s is invalid unless M_ZL is defined at the instant (both...
- R-S3-E11: A trade set spanning two event batches (FeatureCoder-6 (i) / FeatureCoder2-10, -24). Chosen: B's: the sweep test is made once, at the F_LAST record at or after the set's...
- R-S3-E16: L1.7 and two bar ids (FeatureCoder-11 / FeatureCoder2-19). Chosen: R-B3-F5 (as corrected 20:34) covers L1.7: a 15-minute window in which a root's bars carry two ids makes...
- R-S3-E17: C.3, C.4 and F10.7 at a closed decision minute after an early halt (FeatureCoder-12 / FeatureCoder2-2). Chosen: B's: instants are read as of the wall minute (E33:F31); wh...
- R-S3-E26: Segment key (FeatureCoder2-6 / DataCoder36-4): recorded, no change. DataCoder36-4 governs pipeline A; B's extra breaks are stricter and cannot fire on the 816 dates (54 s...
- R-S3-E30: E.33 R-B3-D1 with N10, D3 with L12, D4 with L14 are not applied, as no coder applies them (RD-1). Reason: 0.3 states the per-update bad mark in full ("The mark belongs to...
- R-S3-E32: mid_move uses M_ZL as 0.3 defines it, as of the last good-or-bad update (NaN when that update is bad, one-sided, crossed or locked) (LabelCoder-2 / LabelCoder2-1). ERRATU...
- R-S3-E33: entry_ok requires M_ZL(t) defined (both sides, bid_1 < ask_1, update not bad), E33:R-B3-D2, as both coders do (RD-2). ERRATUM: INTERFACE36 3.2's "the ZL book at t has bot...
- R-S3-E44: The P10.3 stop (SearchCoder-3). Chosen: automatic. A watchdog, p10_watch36.py (adapted from E.33's lead p10_watch.py, frozen with the pipeline), is launched detached with...
- R-S3-E45: sigma_zl finite and positive on all 796 OOF dates (SearchCoder-4): accepted; the lead checks the production _day files after the full A build, before the freeze; a null o...
- R-S3-E51/E52: Proof generator volatility matched at h = 15 and the measured ZL touch spread with 1 s persistence (ProofCoder-1, -2): accepted, as ProofReview agreed (CHANGES-E33 P18, P...
- R-S3-E87: RF15 invalid when its window holds a not-computable sweep or refill test (FeatureCoder2-32): accepted (the union; A and B apply one rule)....
- R-S3-E88: When a refill test is not computable (FeatureCoder2-33 / FeatureCoder-7). Chosen: B's: not computable when (i) the test would read a bad state (its batch, or the state be...
- R-S3-E89: A pair or set excluded by the skipped-interval rule never invalidates a window (FeatureCoder2-34): accepted (E33:R-B3-FD3a (d); both codes already order the tests this wa...
- R-S3-FC19: Segment continuity at t needs, for each of ZS, ZM and ZL, a bar on D usable at t that carries the segment's ids; before that a window or fit reaching into the previous da...
- R-S3-notes: R-B3-F2 (E07) and R-B3-F4 (E12) stand with the sheet's notes recorded; R-B3-F5 (E22) stands as corrected 20:34 (A's code 5be8b08cb94a implements it)....
- R-S3-AGREE: Every entry the sheet marks AGREE and no other flag is accepted as its proposal states: E01, E05 (ruled...
- R-B3-F1: ), E07 (ruled), E09, E10, E12 (ruled), E13, E14, E15, E18-E25, E27-E29, E31, E34-E43, E46-E50, E53-E87 except E77's check (R-S3-E06), E89. These cover StatsCostCoder-1..4...
- R-S5-A3: When a trade set's results enter a window (FixCoderA-3; corrects R-S3-E11). LEAD ERROR: R-S3-E11's "Both readings are causal" is wrong for a set of several event batches....
- R-S5-A4: C.3, C.4 and F10.7 at a closed wall minute whose as-of state is a two-sided good book (FixCoderA-4;...
- R-S3-E17: ). Chosen: (b), for both implementations: at a closed wall minute these values are invalid, whatever the as-of state. Reason: a closed-time update is a skipped-time state...
- R-S5-A1: A bad batch of a set before its test point (FixCoderA-1): accepted, (b), for both: a bad batch anywhere from the state before the set's first T to its test point makes th...
- R-S5-A2: "A not-computable set" in R-S3-E88 (FixCoderA-2): accepted, (a), for both: a set whose test is not computable on either side opens the not-computable span, and every refi...
- R-S5-B1: F10.7 at the tie, last change of bid_1 at exactly q - 1 s (FixCoderB-1): accepted, (a), for both: t_c is the change's time, so the state set starts at the change's own st...
- R-S5-B2: Scope of R-S3-E08 (FixCoderB-2). Chosen: (b), the stricter reading, for both: QI1s is invalid unless M_ZL is defined (both sides, bid_1 < ask_1, update not bad) at the in...
- R-S5-W: WatchCoder W1-W8: accepted as implemented: W1 stop strictly above 3 x R_ZL ("exceeds"); W2; W4-W6; W7 (the lead passes --p-l/--p-g equal to the process counts logged at C...
- R-S5-F: FreezeCoder-1 to -6: accepted as written. FreezeCoder-3: build_features36.B3_FILE and build_labels36.B3_DATES are class "input" (hashed), and test_freeze36.PENDING_LEAD_C...
- R-S5-A3: , R-S5-A1, R-S5-A2, R-S5-A4, R-S5-B2, each checked against B's code. freeze36.py: R-S5-F. Then B3 r3, the synthetic re-run (tests_b3 and tests_b4) and DC3 on the final co...
- R-S7-1: A refill test that depends on a set with no closing record (FixCoderA2-1, FixCoderB2-1): accepted, (a) of both, for both: the test (a refill or a not-computable refill te...
- R-S7-2: R-S5-B2 when a side's value is 0 by F10.7's change rule (FixCoderA2-2 (a) vs FixCoderB2-3: the implementations DIFFER). Chosen: FixCoderB2-3, for both: a side that is 0 b...
- R-S7-3: R-S5-A2's sentence "every refill test in that span ... is not computable" vs R-S3-E88's conditions (FixCoderA2-3, FixCoderB2-4): both coders keep R-S3-E88; accepted, for...
- R-S7-4: The early-close instant 12:05:00, the interval's end (FixCoderB2-2; R-S5-A4): accepted, for both: that instant counts as open, so the closed decision minutes are 12:06-12...
- R-S7-5: qi_b2_wide_extra (FixCoderA2-4; added 14:22:38 MST, after FixCoderA2's return): accepted as report-only: it leaves out instants already invalid by a 0 denominator. No val...
- R-S8-1: F10.7 at a bad state before the last change of both sides, outside both state sets (SynthRerun r3.4 b, work/B4_synth.md lines 341-369; FeatureCoder2-8's bad term against...
- R-S5-B2: close. Effect on real data expected none: B's full build counts ofi_pairs_zero 0 of 143,214,739 included pairs, so no bad or one-sided state lies in a pair inside an open...
- R-S8-2: Synthetic plant oracle (SynthRerun r3.4 a, c). oracle_feat36.py:377-378 predates R-S5-A3 and reports 12 F10_10 cells for that reason alone. Update it to R-S5-A3's count t...
- R-S8-3: LT12 (B3Check r3, E77). LT12 passes under both readings of R-S3-E06, so it does not test it. Promote B3Check's 5 discriminating probes into LT12 with their hand values, a...
- R-S8-1: , and make adapter_b read B's production path (AsOfStates.every_update). Hand values are written before any run....
- R-S8-4: Coverage: no FD2 date has a cell-level A-vs-B comparison (B3 holds none). After B's rebuild, compare the two full feature trees on all dates, every column and every _day...
- R-S9-1: F10.7 with no price change of a side at or after t - 1 s and two updates sharing ts_recv at exactly t - 1 s at one price (TestFix TF-1, work/TestFix_readings.md). Chosen:...
- R-S9-2: FixCoderB3-1, -2, -3 (work/FeatureCoder2_readings.md, "R-S8 fix"). Accepted: no value depends on them. -3 is a consequence of R-S8-1 (ii): any good state after a bad one...
- R-S9-3: (PipelineReview SF1; written 15:17:30 MST) The full label store D/labels/04a866e75225 (796 dates x 5) exists before the freeze and C1. It departs from INTERFACE36 3.2 and...
- R-S9-4: (LTRunner, LT8 count r3; written 15:17:30 MST) 122 of 209,348 grid minutes (0.058%) have the rule-B bar's last T record, by ts_event, received after t; 0 by ts_recv. Repo...
- R-S9-5: K3, 2,550 cells: F09 at closed minutes i=212-262 of the 3 half days. A departs: feat36.py:1475-1479 tests staleness at the mapped mark. v1.1:94 and G3 (370-371) test at t...
- R-S9-6: K2, 25 cells at i=211 (12:06). Chosen R3: O(t) is undefined at a closed wall minute, and every feature using it is invalid there. Both change (30 cells each). O(t) is an...
- R-S9-7: R-S9-6 carries to every quantity computed from a closed-time book state, on both sides: (i) sigma_ZL: a closed wall minute has no valid mid, so an interval with an end th...
- R-S9-8: K1, 13 cells: L1.4 at i=0 on an FD2 axis. Chosen (b), by RULES36 rule 8: L1.4 is written as a difference of L1.1 values, zC30(t - 5 min) is L1.1 at t - 5, and R-S3-FC19 a...
- R-S9-9: Window values at closed marks (MathReview F1; CodeRead_Rest S1, N8; CodeRead_Feat N1). Chosen: E18 (R-S3-AGREE) and E33:F30/F31 stay. A window at a closed mark is the win...
- R-S9-10: Silent feed gap (CodeRead_Lab SF-L1). No date ruling and no code change; the label text stands (a record-free stretch is not "marked bad", E.32 line 335). Counts-only sca...
- R-S9-11: Readings recorded, no code change. (a) OFI's left edge (CodeRead_Feat N2): the first term in (t - k, t] uses update n-1 at or before t - k (standard OFI, E33:B-WIN-1/FA-1...
- R-S11-1: FixCoderA3-1, -2, -3 (work/FeatureCoder_readings.md, "R-S9 fix") and FixCoderB4-1, -3, -4, -5 (work/FeatureCoder2_readings.md, "R-S9 fix"). Accepted as written. Each stat...
- R-S11-2: FixCoderB4-2 ("usable" in R-S3-FC19 at t - 5). Chosen (a), the threshold: a bar stamped on D at or before u - 1 min, u the lagged instant. This is not the stricter readin...
- R-S11-3: (B3Full, Run r5; written 00:55:00 MST 2026-11-05) r5full is the compare R-S11-1 and R-S11-2 call r4full: 796 dates, 209,348 rows, 0 cells; 816 _day dates, 0 fields. So R-...
- R-S11-4: (B3Full step 6) The check "updates_crossed_or_locked_good summed over the 796 _excl files is 0" in the Review rulings was worded from CodeRead_Lab N-L1 and is wrong for t...
- R-S11-5: Full labels on B, before C1. B3's 20 dates hold no half day and no FD2 date, so the two label builders have never been compared there, and only B holds a session-scoped c...
- R-S11-6: (r5labfull, written 01:03:42 MST 2026-11-05) A's and B's labels on all 796 OOF dates: 0 of 3980 (label, date) tables disagree in any cell (rows 209,348 / 197,408 / 173,52...
- R-S11-7: (PipelineRecheck SF1; written 01:35:25 MST 2026-11-05) N-C1. cost36 has no production caller (only pipeline/tests/test_cost36.py); search36, run_search36 and select36 con...
- R-S11-8: (PipelineRecheck SF2) Two A-vs-B differences no real discovery date exercises; both codes stay as they are, because a change would rebuild the same values. (a) A bar stam...
- R-S11-9: (MathRecheck N3, 1.9; closes R-S11-6 and PipelineRecheck SF3) The 21 crossed states, reproduced by a raw scan, none locked: 3 are opening-millisecond transients (69-75 ms...
- R-S11-10: (PipelineRecheck SF4; MathReview N7) Corrections to the effect sentences, the rulings themselves unchanged. R-S9-9 "on up to 80 OOF dates": exactly the 78 OOF sigma dates...
- R-S11-11: (MathRecheck N1) At the closed wall minute i = 211 of a half day, L2.1-L2.6 read S(t) and M(t) as of the wall t (the 12:04 bar, fresh at 12:06) with the k-minute sample i...
- R-S11-12: (re-check close) Hand checks: MathRecheck 300 of 300 feature cells agree with A and B, 72 moved from the old tree exactly where the rulings say; sigma_ZL on 3 changed and...
- R-S12-1: Results at the freeze, by file pointer (PipelineReview SF2; PipelineRecheck condition 1). work/ is reports/stage_e36_briefs/work/. Final codes: A features bf1ff5ecb006, A...
- R-S12-2: Two reads of the label store before C1, with R-S9-3's standing (P1.2 and RULES36 rule 4 forbid statistics and fits, not values on disk). (a) LT2 ran on the full store bef...
- R-S12-3: R-S9-3's hash check, made concrete. The label manifest holds the code files' sha256s, not table hashes. So at C1 the check is: build_labels36.code_identity() equals the m...
- R-S12-4: LT8's recompute ran on A, the production code; the protocol's text (v1.1:450-454) asks it of the pipeline's features. On B the recompute ran on 3 draws only at r5 (smoke_...

Coder readings accepted under those rulings, with their IDs (DataCoder36-1 to -13, FeatureCoder, FeatureCoder2, LabelCoder, LabelCoder2, StatsCostCoder, SearchCoder, FixCoder, WatchCoder, FreezeCoder), are listed in the same file.

## 7. Decisions for the user (each with a recommendation)

- **D1. Accept the stop of the directional program.** E.32b section 6 stops it when the ZL build fails its discovery gate, and MNQ F08, YM F08, the EQ3 F08 pool and RTY F09 are not fallbacks. Recommendation: accept, and keep the ZL test window and the data from 2024-03 onward closed.
- **D2. Rule 5's stale bands: re-run with daily limits, or leave it?** A re-run would be a logged amendment, with the affected configurations re-run and counted in N, and it would need a source for daily limits. Recommendation: leave it. The 78 active configurations have a best mean net of -1.015 ticks a trade against a 0.50-tick gate, and the 81 dates are not unusually large days within the session (median move 61 ticks against 57). Nothing suggests they would change the outcome, though this was not measured. Record it as a limit of the null.
- **D3. What comes after the stop.** E.32b's condition for a restart is a new information source with a documented intraday channel, for example options-dealer positioning, physical-market or fund-flow data, and not another product or family on the same bars and books. Recommendation: start nothing now. If you have a specific source in mind, the next stage is desk research only, with no purchase and no addition to N, on whether that source has such a channel.

Nothing here has been pushed. The commit is local.

## 8. Session cost

From the transcripts' usage fields (W/cost/make_cost.py; W/cost/cost_raw.txt), never estimated. Window: 2026-10-29T23:40:00Z <= ts < 2026-11-05T13:42:10Z UTC (10-29 16:40:00 to 11-05 06:42:10 local). Scan keeps each message's final usage (per-field max over its records). Token counts only, never estimated. Sessions still running when the script ran keep growing. Work after this cutoff (the commit and the last checks) is not counted. The /usage meter is the user's to read.

### Tokens per model

| Model | Messages | Input | Output | Cache read | Cache creation | Total |
|---|---|---|---|---|---|---|
| <synthetic> | 7 | 0 | 0 | 0 | 0 | 0 |
| claude-fable-5-1 | 350 | 10,634 | 1,001,184 | 59,733,285 | 3,904,994 | 64,650,097 |
| claude-opus-5-5 | 3,089 | 6,394 | 5,847,321 | 683,680,835 | 16,126,619 | 705,661,169 |
| claude-sonnet-5-5 | 136 | 282 | 117,158 | 11,167,549 | 1,221,641 | 12,506,630 |
| all | 3,582 | 17,310 | 6,965,663 | 754,581,669 | 21,253,254 | 782,817,896 |

### Tokens per session

| Session | Id | First record (local) | Last record (local) | Lead tokens | Worker spawns | Worker tokens | Total |
|---|---|---|---|---|---|---|---|
| 1 | f7d6621d | 10-29 16:42:49 | 10-29 17:26:52 | 28,363,306 | 11 | 91,682,618 | 120,045,924 |
| 2 | 75d1576b | 10-29 18:54:29 | 10-29 20:52:54 | 24,830,484 | 11 | 322,280,172 | 347,110,656 |
| 3 | d7bf8ff5 | 10-29 20:57:32 | 10-29 21:11:44 | 6,865,778 | 4 | 9,116,149 | 15,981,927 |
| 4 | 097af3ad | 11-04 03:05:08 | 11-04 04:39:14 | 7,904,378 | 5 | 49,115,479 | 57,019,857 |
| 5 | 382ca2cb | 11-04 08:13:04 | 11-04 08:28:17 | 5,870,062 | 0 | 0 | 5,870,062 |
| 6 | 3e46bf4a | 11-04 08:30:07 | 11-04 08:56:47 | 7,877,952 | 3 | 26,988,791 | 34,866,743 |
| 7 | 76d390e4 | 11-04 13:56:44 | 11-04 14:22:50 | 3,786,680 | 1 | 4,321,288 | 8,107,968 |
| 8 | f5a27538 | 11-04 14:25:07 | 11-04 14:49:34 | 3,683,411 | 2 | 14,058,088 | 17,741,499 |
| 9 | 16c2cb71 | 11-04 14:50:07 | 11-04 16:28:42 | 10,617,151 | 10 | 42,114,899 | 52,732,050 |
| 10 | 5efe1f94 | 11-04 18:10:08 | 11-04 18:40:30 | 3,202,268 | 2 | 6,721,283 | 9,923,551 |
| 11 | a6871dcb | 11-05 00:20:52 | 11-05 01:37:09 | 12,551,101 | 5 | 23,798,775 | 36,349,876 |
| 12 | 91dd7183 | 11-05 01:37:37 | 11-05 05:02:07 | 18,023,810 | 1 | 999,351 | 19,023,161 |
| 13 | d7595f27 | 11-05 05:02:35 | 11-05 06:01:57 | 6,940,233 | 4 | 25,753,940 | 32,694,173 |
| 14 | 9e7344a1 | 11-05 06:02:27 | 11-05 06:42:10 | 18,726,821 | 2 | 6,623,628 | 25,350,449 |

### Delegation share

| Group | Tokens | Share of all tokens |
|---|---|---|
| lead (14 sessions) | 159,243,435 | 20.3% |
| workers (all spawns) | 623,574,461 | 79.7% |

| Model tier | Lead tokens | Worker tokens | Total | Share of all tokens |
|---|---|---|---|---|
| fable | 0 | 64,650,097 | 64,650,097 | 8.3% |
| opus | 159,243,435 | 546,417,734 | 705,661,169 | 90.1% |
| other | 0 | 0 | 0 | 0.0% |
| sonnet | 0 | 12,506,630 | 12,506,630 | 1.6% |

Note: cache-read tokens dominate the totals; the shares are by raw token count, not by cost.

One row per worker spawn with all token fields: W/cost/ret_cost_tokens.md section 3.

### Final table

Times are America/Vancouver; dates 10-29 to 11-05 of 2026. Worker times are the first and last transcript records. Job times are from STATE. Tokens are from the transcripts, not estimated; a resumed worker's tokens sit in its spawn's row. Parallel rows overlap, so the rows do not add up to the total.

| Task or agent | Model | Effort | Start | End | Time | Tokens | Status and deviations |
|---|---|---|---|---|---|---|---|
| Lead session 1 (S1 gates, S2, B1 and B2 spawns; usage limit) | claude-opus-5-5 | max | 10-29 16:42:49 | 10-29 17:26:52 | 44.0 m | 28,363,306 | done |
| Lead session 2 (B1-B6 first pass, proof launch, readings sheet; planned wipe) | claude-opus-5-5 | max | 10-29 18:54:29 | 10-29 20:52:54 | 1 h 58 m | 24,830,484 | done |
| Lead session 3 (rulings, fix wave; weekly limit) | claude-opus-5-5 | max | 10-29 20:57:32 | 10-29 21:11:44 | 14.2 m | 6,865,778 | done |
| Lead session 4 (B5 verdict, fix wave; planned wipe) | claude-opus-5-5 | max | 11-04 03:05:08 | 11-04 04:39:14 | 1 h 34 m | 7,904,378 | done |
| Lead session 5 (fix-round rulings; planned wipe) | claude-opus-5-5 | max | 11-04 08:13:04 | 11-04 08:28:17 | 15.2 m | 5,870,062 | done |
| Lead session 6 (fix round 2; user pause) | claude-opus-5-5 | max | 11-04 08:30:07 | 11-04 08:56:47 | 26.7 m | 7,877,952 | done |
| Lead session 7 (fix round 2 close, full builds; planned wipe) | claude-opus-5-5 | max | 11-04 13:56:44 | 11-04 14:22:50 | 26.1 m | 3,786,680 | done |
| Lead session 8 (B3 r3 and synthetic rerun; planned wipe) | claude-opus-5-5 | max | 11-04 14:25:07 | 11-04 14:49:34 | 24.4 m | 3,683,411 | done |
| Lead session 9 (B7 reviews, FD2 trace; usage limit) | claude-opus-5-5 | max | 11-04 14:50:07 | 11-04 16:28:42 | 1 h 39 m | 10,617,151 | done |
| Lead session 10 (fix round 3; lost at pause and reboot) | claude-opus-5-5 | max | 11-04 18:10:08 | 11-04 18:40:30 | 30.4 m | 3,202,268 | done |
| Lead session 11 (rebuilds, r5, rechecks; planned wipe) | claude-opus-5-5 | max | 11-05 00:20:52 | 11-05 01:37:09 | 1 h 16 m | 12,551,101 | done |
| Lead session 12 (LT runs, suites, freeze, C1, C2, C3 launch and end; planned wipe) | claude-opus-5-5 | max | 11-05 01:37:37 | 11-05 05:02:07 | 3 h 24 m | 18,023,810 | done |
| Lead session 13 (P8, D1, D3, D4, VECM; planned wipe) | claude-opus-5-5 | max | 11-05 05:02:35 | 11-05 06:01:57 | 59.4 m | 6,940,233 | done |
| Lead session 14 (date check, reports, D5, return, end checks, commit) | claude-opus-5-5 | max | 11-05 06:02:27 | 11-05 06:42:10 | 39.7 m | 18,726,821 | done |
| AmendReviewer-FableXHigh | claude-fable-5-1 | xhigh | 10-29 16:54:34 | 10-29 17:03:56 | 9.4 m | 1,237,539 | done |
| DataCheck-SonnetMed | claude-sonnet-5-5 | medium | 10-29 16:54:39 | 10-29 16:56:43 | 2.1 m | 911,794 | done |
| DataCoder36-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 17:01:57 | 10-29 17:24:51 | 22.9 m | 21,423,710 | done |
| FeatureCoder-OpusMax | claude-opus-5-5 | max | 10-29 17:02:03 | 10-29 17:26:27 | 24.4 m | 10,136,961 | stopped at usage limit; re-spawned |
| LabelCoder-OpusMax | claude-opus-5-5 | max | 10-29 17:02:09 | 10-29 17:26:27 | 24.3 m | 14,878,290 | stopped at usage limit; re-spawned |
| FeatureCoder2-OpusMax | claude-opus-5-5 | max | 10-29 17:02:15 | 10-29 17:26:27 | 24.2 m | 8,533,125 | stopped at usage limit; re-spawned |
| LabelCoder2-OpusMax | claude-opus-5-5 | max | 10-29 17:02:21 | 10-29 17:26:28 | 24.1 m | 11,531,512 | stopped at usage limit; re-spawned |
| SearchCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 17:02:26 | 10-29 17:02:42 | 0.3 m | 293,256 | stopped within a minute: 7 workers, cap 6 |
| SearchCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 17:05:09 | 10-29 17:19:12 | 14.1 m | 15,629,541 | done; second launch |
| ProofCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 17:19:37 | 10-29 17:26:28 | 6.8 m | 5,826,255 | stopped at usage limit; re-spawned |
| StatsCostCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 17:25:37 | 10-29 17:26:28 | 0.8 m | 1,280,635 | stopped at usage limit, just started; re-spawned |
| FeatureCoder-OpusMax | claude-opus-5-5 | max | 10-29 19:00:46 | 10-29 20:51:00 | 1 h 50 m | 68,843,192 | done; two fix resumes |
| LabelCoder-OpusMax | claude-opus-5-5 | max | 10-29 19:00:59 | 10-29 19:16:49 | 15.8 m | 13,417,285 | done |
| FeatureCoder2-OpusMax | claude-opus-5-5 | max | 10-29 19:01:12 | 10-29 20:26:40 | 1 h 25 m | 34,978,653 | done; one fix resume |
| LabelCoder2-OpusMax | claude-opus-5-5 | max | 10-29 19:01:25 | 10-29 19:24:30 | 23.1 m | 17,509,382 | done |
| ProofCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 19:01:37 | 10-29 19:49:28 | 47.9 m | 33,378,428 | done |
| StatsCostCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 19:01:45 | 10-29 19:18:09 | 16.4 m | 15,714,101 | done |
| DataCounts-SonnetHigh | claude-sonnet-5-5 | high | 10-29 19:18:03 | 10-29 19:55:08 | 37.1 m | 2,653,854 | done; DC3 resumed |
| TestCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 19:25:38 | 10-29 20:08:47 | 43.1 m | 51,738,864 | phase 1 done; started before feature coders finished |
| SynthTestCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 19:25:47 | 10-29 20:12:35 | 46.8 m | 34,873,440 | done; started before feature coders finished |
| ProofReviewer-FableXHigh | claude-fable-5-1 | xhigh | 10-29 19:50:14 | 10-29 20:05:34 | 15.3 m | 4,139,892 | done |
| ReadingsDrafter-OpusMax | claude-opus-5-5 | max | 10-29 19:55:37 | 10-29 20:44:05 | 48.5 m | 45,033,081 | done |
| FixCoderA-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 21:06:06 | 10-29 21:11:44 | 5.6 m | 3,277,821 | lost at weekly limit; re-spawned |
| FixCoderB-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 21:06:12 | 10-29 21:11:00 | 4.8 m | 3,211,793 | lost at weekly limit; re-spawned |
| WatchCoder-OpusHigh | claude-opus-5-5 | high | 10-29 21:08:09 | 10-29 21:09:59 | 1.8 m | 996,356 | lost at weekly limit; re-spawned |
| FreezeCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 21:08:14 | 10-29 21:09:39 | 1.4 m | 1,630,179 | lost at weekly limit; re-spawned |
| FixCoderA-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 03:12:13 | 11-04 03:40:36 | 28.4 m | 19,789,424 | done |
| FixCoderB-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 03:12:18 | 11-04 03:24:31 | 12.2 m | 9,238,590 | done |
| ProofVerify-FableXHigh | claude-fable-5-1 | xhigh | 11-04 03:12:23 | 11-04 03:26:55 | 14.5 m | 5,844,093 | done |
| WatchCoder-OpusHigh | claude-opus-5-5 | high | 11-04 03:12:27 | 11-04 03:20:08 | 7.7 m | 2,380,253 | done |
| FreezeCoder-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 03:20:45 | 11-04 03:39:27 | 18.7 m | 11,863,119 | done |
| FixCoderA2-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 08:33:31 | 11-04 08:56:02 | 22.5 m | 12,450,526 | stopped by user pause; re-spawned |
| FixCoderB2-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 08:33:32 | 11-04 08:55:32 | 22.0 m | 13,200,186 | stopped by user pause; readings completed by lead |
| FreezeFix-SonnetHigh | claude-sonnet-5-5 | high | 11-04 08:33:33 | 11-04 08:36:03 | 2.5 m | 1,338,079 | done |
| FixCoderA2-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 14:04:39 | 11-04 14:16:41 | 12.0 m | 4,321,288 | done; deviations logged |
| B3Check-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 14:26:09 | 11-04 14:43:10 | 17.0 m | 7,566,333 | done |
| SynthRerun-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 14:26:10 | 11-04 14:43:46 | 17.6 m | 6,491,755 | done |
| FixCoderB3-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 14:50:56 | 11-04 15:05:05 | 14.2 m | 4,439,458 | done |
| TestFix-OpusHigh | claude-opus-5-5 | high | 11-04 14:50:57 | 11-04 15:01:06 | 10.2 m | 3,152,968 | done; one follow-up |
| FullCompare-SonnetHigh | claude-sonnet-5-5 | high | 11-04 15:08:47 | 11-04 15:11:06 | 2.3 m | 1,559,464 | done |
| MathReviewer-FableXHigh | claude-fable-5-1 | xhigh | 11-04 15:08:49 | 11-04 15:48:16 | 39.5 m | 12,173,120 | done |
| PipelineReviewer-FableXHigh | claude-fable-5-1 | xhigh | 11-04 15:08:51 | 11-04 15:14:53 | 6.0 m | 2,405,672 | done |
| LTRunner-SonnetHigh | claude-sonnet-5-5 | high | 11-04 15:08:54 | 11-04 15:15:36 | 6.7 m | 1,487,244 | done |
| FD2Trace-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 15:12:38 | 11-04 15:27:02 | 14.4 m | 5,459,234 | done |
| CodeReadFeat-FableXHigh | claude-fable-5-1 | xhigh | 11-04 15:16:33 | 11-04 15:34:59 | 18.4 m | 3,060,849 | done |
| CodeReadLab-FableXHigh | claude-fable-5-1 | xhigh | 11-04 15:16:35 | 11-04 16:28:42 | 1 h 12 m | 3,471,440 | cut by usage limit; report on disk |
| CodeReadRest-FableXHigh | claude-fable-5-1 | xhigh | 11-04 15:29:45 | 11-04 15:50:07 | 20.4 m | 4,905,450 | done |
| FixCoderA3-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 18:15:28 | 11-04 18:28:34 | 13.1 m | 3,699,073 | done |
| FixCoderB4-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 18:15:29 | 11-04 18:40:25 | 24.9 m | 3,022,210 | return lost with session; verified from disk |
| B3Full-OpusHigh | claude-opus-5-5 | high | 11-05 00:43:18 | 11-05 00:53:33 | 10.2 m | 2,364,879 | done |
| SynthR5-OpusHigh | claude-opus-5-5 | high | 11-05 00:43:21 | 11-05 00:52:25 | 9.1 m | 3,282,092 | done |
| LTRunner-SonnetHigh | claude-sonnet-5-5 | high | 11-05 00:43:24 | 11-05 00:53:05 | 9.7 m | 1,453,928 | done |
| PipelineRecheck-FableXHigh | claude-fable-5-1 | xhigh | 11-05 01:03:45 | 11-05 01:20:29 | 16.7 m | 10,328,518 | done |
| MathRecheck-FableXHigh | claude-fable-5-1 | xhigh | 11-05 01:03:47 | 11-05 01:34:24 | 30.6 m | 6,369,358 | done |
| TestRunner-SonnetHigh | claude-sonnet-5-5 | high | 11-05 03:04:08 | 11-05 03:29:44 | 25.6 m | 999,351 | no final return; lead read its logs |
| StatsCoder-OpusXHigh | claude-opus-5-5 | xhigh | 11-05 05:11:36 | 11-05 05:31:53 | 20.3 m | 5,274,315 | done |
| VerifyWorker-FableXHigh | claude-fable-5-1 | xhigh | 11-05 05:11:39 | 11-05 05:31:42 | 20.1 m | 4,884,355 | done |
| VecmCoder-OpusXHigh | claude-opus-5-5 | xhigh | 11-05 05:11:42 | 11-05 06:00:11 | 48.5 m | 14,286,171 | done |
| StateDigest-SonnetHigh | claude-sonnet-5-5 | high | 11-05 05:12:33 | 11-05 05:16:17 | 3.7 m | 1,309,099 | done |
| StatsReviewer-FableXHigh | claude-fable-5-1 | xhigh | 11-05 06:10:55 | 11-05 06:30:55 | 20.0 m | 5,829,811 | done |
| CostTable-SonnetHigh | claude-sonnet-5-5 | high | 11-05 06:11:44 | 11-05 06:13:26 | 1.7 m | 793,817 | done |
| S1 gates | lead | - | 10-29 16:43:51 | 10-29 16:51:00 | 7.2 m | - | all pass |
| S2 v1.1 written and hashed | lead | - | 10-29 16:51:00 | 10-29 17:04:58 | 14.0 m | - | GO |
| Readings FINAL, freeze, C1 | lead | - | 11-05 04:09:46 | 11-05 04:13:12 | 3.4 m | - | r010-E36, N 838 -> 1038 |
| Date check, reports drafted | lead | - | 11-05 06:02:50 | 11-05 06:10:50 | 8.0 m | - | K1 finding; drafts for D5 |
| Main suite, Part D tests | job | - | 11-05 06:10:50 | 11-05 06:32:56 | 22.1 m | - | 1 known failure; 121 passed |
| D5 fixes, re-tests, end checks | lead | - | 11-05 06:31:01 | 11-05 06:41:30 | 10.5 m | - | 3 SHOULD FIX applied, S2 ruled; all checks pass |
| Proof run, 40 seeds | job | - | 10-29 20:06:12 | 10-29 22:16:28 | 2 h 10 m | - | rc 0; ran on through the weekly-limit pause |
| Full A build | job | - | 11-04 14:20:05 | 11-04 14:28:19 | 8.2 m | - | rc 0 |
| Rebuilds r5 | job | - | 11-05 00:23:18 | 11-05 00:43:15 | 19.9 m | - | rc 0 |
| LT8 A | job | - | 11-05 00:54:41 | 11-05 04:03:07 | 3 h 08 m | - | rc 0 |
| LT1 A | job | - | - | 11-05 02:37:00 | - | - | rc 0; start not recorded in STATE |
| LT1 B | job | - | 11-05 02:37:51 | 11-05 03:02:39 | 24.8 m | - | rc 0 |
| Suites before C1 | job | - | 11-05 03:04:25 | 11-05 03:32:48 | 28.4 m | - | 1 known failure |
| LT2 r5full | job | - | 11-05 04:04:23 | 11-05 04:08:46 | 4.4 m | - | rc 0 |
| C3 search, 200 configurations | job | - | 11-05 04:14:33 | 11-05 04:59:43 | 45.2 m | - | rc 0; 200 of 200; 3,752.9 s measured |
| P8 select36 | lead script | - | 11-05 05:03:39 | 11-05 05:03:43 | 0.1 m | - | rc 0; K1 |
| PAUSE: Usage limit, session 1 | - | - | 10-29 17:26:41 | 10-29 18:55:00 | 1 h 28 m | - | excluded from work |
| PAUSE: Weekly limit, then reboot | - | - | 10-29 21:09:55 | 11-04 03:05:00 | 125 h 55 m | - | excluded from work |
| PAUSE: Wipe to restart | - | - | 11-04 03:44:01 | 11-04 08:13:00 | 4 h 29 m | - | excluded from work |
| PAUSE: User pause | - | - | 11-04 08:53:00 | 11-04 13:56:00 | 5 h 03 m | - | excluded from work |
| PAUSE: Usage limit, session 9 | - | - | 11-04 16:28:00 | 11-04 18:10:00 | 1 h 42 m | - | excluded from work |
| PAUSE: User pause and reboot | - | - | 11-04 18:44:00 | 11-05 00:20:00 | 5 h 36 m | - | excluded from work |
| **Stage total** | - | - | 10-29 16:43:51 | 11-05 06:42:10 | **13 h 45 m work**, 144 h 13 m paused, 157 h 58 m elapsed; initial estimate about 14 h of work | **782,817,896** (lead 159,243,435, workers 623,574,461) | done |
