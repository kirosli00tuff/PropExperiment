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
