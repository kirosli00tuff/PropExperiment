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

### Every lead ruling in the readings file ({{RCOUNT}} entries; first words of each)

{{RLIST}}

Coder readings accepted under those rulings, with their IDs (DataCoder36-1 to -13, FeatureCoder, FeatureCoder2, LabelCoder, LabelCoder2, StatsCostCoder, SearchCoder, FixCoder, WatchCoder, FreezeCoder), are listed in the same file.
