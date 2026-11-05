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
