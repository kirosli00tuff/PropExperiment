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

{{CHECKS}}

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

{{DIST}}

Full tables and the figure: reports/stage_e36_null_report.md section 4 and W/d/stats/fig/D3_sharpe_hist.png. The null covers S_pool x {F15, T30} only. Its per-seed maxima are over 20 configurations, not 200.

On the null's own 20 configurations the real T30 series lose less than their null at 9 of 10 grid points and all stay negative; the real F15 series lose more at 8 of 10. The T30 gaps in net per trade run 0.07 to 1.28 ticks. A difference in costs or fills between the synthetic market and the real one could produce them, and so could direction information too small to cover costs; fewer trades also pull SR_d toward 0. The gap was not decomposed, so this return cannot say which. It is no evidence of a net edge.

### The selection table

All 200 in P8's total order: reports/stage_e36_selection.md section 5. The 10 best, gates ignored:

{{TOP10}}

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

Counts and reasoning: reports/stage_e36_null_report.md section 10. {{D5_ITEM13}}

### K1 and K2

K1 holds: Tier A is empty, so there is no test list, finalists file or purchase request. K2 applies to Tier A and was not run. Measured e80 for every configuration, the formula's figures and the null statement per family ("no statement" for all four) are in the null report, sections 6 and 8. Tier B (E36-CT15G2200, E36-PF15L010E) is moot.

## 4. Delegation record

{{DELEG}}

## 5. Verification

{{VERIF}}

## 6. Open choices

{{OPEN}}

## 7. Decisions for the user (each with a recommendation)

- **D1. Accept the stop of the directional program.** E.32b section 6 stops it when the ZL build fails its discovery gate, and MNQ F08, YM F08, the EQ3 F08 pool and RTY F09 are not fallbacks. Recommendation: accept, and keep the ZL test window and the data from 2024-03 onward closed.
- **D2. Rule 5's stale bands: re-run with daily limits, or leave it?** A re-run would be a logged amendment, with the affected configurations re-run and counted in N, and it would need a source for daily limits. Recommendation: leave it. The 78 active configurations have a best mean net of -1.015 ticks a trade against a 0.50-tick gate, and the 81 dates are not unusually large days within the session (median move 61 ticks against 57). Nothing suggests they would change the outcome, though this was not measured. Record it as a limit of the null.
- **D3. What comes after the stop.** E.32b's condition for a restart is a new information source with a documented intraday channel, for example options-dealer positioning, physical-market or fund-flow data, and not another product or family on the same bars and books. Recommendation: start nothing now. If you have a specific source in mind, the next stage is desk research only, with no purchase and no addition to N, on whether that source has such a channel.

Nothing here has been pushed. The commit is local.

## 8. Session cost

{{COST}}
