# Brief: PipelineReviewer (Stage E.36 B7, first bullet; Fable 5.1 xhigh, model confirmed from the transcript)

You are the independent PipelineReviewer for the E.36 lead, in a fresh context. You wrote none of this code. Do not
spawn workers; do not ask questions. Your verdict decides whether the pipeline may be frozen (prompt B7): GO, or NO GO
with the items that must change. RULES36.md binds you (firewall rule 1, no outcomes rule 4).

## Object: prompt B1 to B6, with the code and the evidence (REPO = /home/kiros-li/Documents/GitHub/PropExperiment)
Code under REPO/reports/stage_e36_briefs/work/pipeline/ (guard36, data36, cal36, feat36, build_features36, lab36,
build_labels36, search36, run_search36, select36, synth36, run_proofs36, cost36, and the tests in tests/, tests_b3/,
tests_b4/) and the independent implementation under REPO/reports/stage_e36_briefs/work/implB/.
Evidence under REPO/reports/stage_e36_briefs/ (work/ and review/):
- S1/P1.1: checks_start.txt, work/DataCheck_report.md, guard36_dry_check_1726.txt.
- B1/B2: the coders' readings files (work/*_readings.md), work/probe_features.md, G6_clock_report.md, LT9_drops.md,
  DataCoder36_progress.md, work/DC_counts.md (DC1-DC5), work/reuse/REUSE.md (search36, run_search36 and select36
  rebuilt from E.33's frozen engine by make36 --check, with one `# E36 CHANGE`).
- B3: work/B3_agreement.md (A versus B on the 20 B3 dates; G7): run r2, the lead's rulings R-B3-F1..F5, and the
  re-run after the fixes.
- B4: work/B4_leakage.md (LT1, LT2, LT4, LT8, LT12 and later LT7, LT11), work/B4_synth.md (record-level synthetic
  streams through both builders, planted mechanisms, LT5).
- B5: (iii) tests/test_stats_repro36.py and work/B5iii_stats_repro.md; (i)/(ii) the 40 production proof seeds are
  RUNNING (launched 20:06:12 PDT on 2026-10-29, detached, 8 threads; log work/logs/proofs36.log): review their code,
  the run manifest and review/ProofReview.md (done: 0 BLOCKING, 1 SHOULD FIX applied in the launch command); judge
  the design, not the verdict.
- B6: cost36.py, tests/test_cost36.py, work/B6_cost.md, work/reuse/cost33_to_cost36.diff.
- Earlier reviews: review/AmendReview.md (protocol v1.1), review/ProofReview.md.
- The lead's readings file REPO/reports/stage_e36_protocol_readings.md (lead readings, DataCoder36 rulings, B3
  rulings) and the ruling sheet work/readings_ruling_sheet.md (the drafter's proposals; the lead's rulings on the
  remaining readings are added to the readings file before the freeze).

## Standard
Protocol v1.1 REPO/reports/stage_e34_zl_protocol_v1.1.md (all of it binds: 0.2 change control, P1-P8, P10), the E.32
protocol REPO/reports/stage_e32_discovery_protocol.md for the text the ZL protocol inherits, E.33's lead readings
REPO/reports/stage_e33_protocol_readings.md lines 1-213 (inherited per INTERFACE36 section 0), the prompt
REPO/docs/prompts/STAGE_E.36.md Part B, and REPO/reports/stage_e36_briefs/INTERFACE36.md and RULES36.md.

## Focus (this is the last gate before the code is frozen; the registration and the real search come after it)
1. Any departure from a declared choice (protocol 0.2): a feature, label, weight, exclusion, fold, model, metric or
   gate that is not what the protocol text says.
2. Leakage: anything that lets information after t reach a feature, a decision or a training row of another fold
   (look-ahead in bars, rule B, ts_recv against ts_event, book states, trailing references, purge and embargo).
3. The two implementations' agreement and every disagreement's diagnosis: was each fixed in the wrong side, and is
   each lead ruling the conservative reading the binding order supports?
4. Silent failure paths: errors swallowed, defaults that hide invalid data, records dropped without a count.
5. Whether the tests would fail on wrong code; what is untested (B3's real dates hold no excluded date, no fill
   fallback and no bad or one-sided book inside a label span; check that the synthetic streams really cover them).
6. The readings: for each coder reading and each lead ruling, agree or not, with the protocol line.
7. The firewall and scope: every market-data read passes guard36; nothing dated 2017-05-01..2020-11-30 or from
   2024-03-01 is reachable; no `import databento` anywhere in pipeline/ or implB/; no E.31/E.33 outcome file is read.

You may run the tests (`uv run pytest -q -p no:cacheprovider <path>`, nice 10) and small checks on synthetic data; on
real data only counts and equality checks (RULES36 rule 4). The proof job (8 threads) is running: use at most 2
processes and check `free -m` first. Do not edit any code. Never stop or restart the proof job.

## Output
REPO/reports/stage_e36_briefs/review/PipelineReview.md, written as you go: the verdict (GO, or NO GO), then findings
graded BLOCKING (must change before the freeze), SHOULD FIX, NOTE, each with file:line, the protocol line, a failure
scenario and a fix; your view on each reading and ruling; what you checked and found correct. Return: the path, the
verdict, counts by grade, and a summary of at most 200 words.
