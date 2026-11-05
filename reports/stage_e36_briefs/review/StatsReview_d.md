# Stage E.36 Part D5: StatsReviewer (Fable xhigh, fresh context), adversarial review of D1 to D4, the VECM report and the lead's drafts

Written 2026-11-05, work 06:11 to 06:40 (America/Vancouver, which this machine prints as MST, -0700; every time from `date`).
Brief: reports/stage_e36_briefs/briefs/brief_StatsReviewer_d.md (14 items, addendum included); common rules brief_D_common.md.
Protocol v1.1 sha256 4c37e4b7... equals reports/stage_e36_zl_protocol_v1.1.sha256; readings file sha256 3f80092a... (both checked at 06:11).
`screening.trial_registry.current_n()` quoted at 06:12: 1038. No E.31, E.33, E.33b or E.33c outcome file opened; the E.33 protocol readings file was opened at L21 only (a reading, allowed by the addendum). No frozen file edited; nothing re-run, added, dropped or re-selected.

Scripts and outputs (mine, under W/d/review_vecm/; nice 10, 1 process at a time, free memory never below 8.7 GB):
- scan_dates.py, scan_dates.json: item 13 from the label store, cal36 and the 200 daily series (run 06:17, before any line of W/e/rule_counts.py or null report section 10 was read; see the disclosure below).
- vecm_review.py, review_vecm.json, vecm_review.log: item 7(a), an independent estimator written from the VecmCoder brief's specification alone; nothing under W/d/vecm imported or read before the comparison (run 06:19-06:20).
- check_d10.py, check_d10.json: item 10 (reported-only statistics of the 10 best from fold<k>.npz and the label store; the null block, real_distribution, families with S_crush's reference bootstrap, LT11, e80, selection_table_200.md, rule 5's band on the 81 dates) (run 06:24-06:25).

Disclosure. The addendum asks for item 13 to be done before reading null report section 10 and also asks me to read make_reports.py's asserts. I read the asserts first (make_reports.py lines 42-43 carry 81, 74, 155, 133 and 22), then wrote and ran scan_dates.py without reading rule_counts.py or section 10. The scan's counts (81 whole dates, 50 exclusions by reason, weekday pattern) and my definition-feed check (weekly Sunday records; 155 same-front limit changes, Mon 133, Tue 22) were computed from the stores, not copied; they match the lead's.

## Coverage of the 14 items

| item | checked | how |
|---|---|---|
| 1 gates, funnel, K1 | full | D_stats.md 1.1-1.2, D4_verify.md 3, P8 text; my G1 recount and families recount agree (check_d10 C) |
| 2 thresholds at N 1038 | full | current_n() 1038 quoted; p7_2_at_N.json b_test 0.1669670873964729 (P7.2 pins 0.166967), g3 0.1746, g4 = binding 0.2028, V = 1/795 (D4 section 2, own formula to 1e-10); own moments per configuration (select36 and D4) |
| 3 BH, Holm, PBO reports | full | q = 0.10 over the 200 one-sided p (D_stats.md 1.4); never a gate in select36 (reports block) or dstats_lib; PBO 0.5286 on all 200 |
| 4 D3 like for like | full | same statistic, same 796 dates, 20 seeds as run (D_stats.md 2.1); per-seed maxima recomputed from the proofs, equal to 0.0 (check_d10 B); labelled "over 20" at D_stats.md 125, 149-150, 458 and null report 12, 192, 216-217 |
| 5 P10.5 complete | full | (a)-(g) and the closing sentence verbatim (null report 504-506); N rises by 200 (null report 470) |
| 6 D4 independence and differences | full | imports: cal36 and the program's pinned library functions only (verify_select.py 45-48, verify_sim.py 50); the four differences ruled below |
| 7 VECM (a)-(e) | (a) full on 24 seeded dates; (b)-(e) full by reading | review_vecm.json; sections 1-4, 6-13 of VECM_report.md; test_vecm36.py test list and asserts; calib_vecm36.py placebo code; test and selfcheck logs |
| 8 VECM under K1 | full | v1.1 lines 487, 494-498; E.32 P6.5 header line 663; prompt lines 41-42, 244-248 |
| 9 language and the stop | full | both drafts against D_stats.md, D_stats.json and E.32b lines 1014-1021 |
| 10 D4's unverified blocks | full | check_d10 A-E; the test_holm_K9 rows ruled below |
| 11 disclosures | full | STATE line 855, D_stats.md section 5 last lines, null report section 12 |
| 12 VecmCoder's extras | full by reading, placebo code read; R5-R9 and the coverage runs not re-run | calibration.json read for the placebo's mean |
| 13 the 81 dates | full, independent | scan_dates.json; definition feed cadence; rule 5's band on each of the 81 dates (check_d10 G) |
| 14 drafts, rule_counts, like-for-like | full | make_reports.py, rule_counts.py, null_like_for_like.py read whole; prose checked against the tables |

Not done: the VECM sensitivities (a)-(d), the bootstrap, R1-R9 and the placebo were not re-run; the VECM report's per-year tables (section 5) were not read line by line; make_md.py (StatsCoder) was not opened.

## BLOCKING

None.

## SHOULD FIX

S1. W/d/VECM_report.md line 9 ("[quote removed: 27 words]"), copied by make_reports.py line 162 into reports/stage_e36_null_report.md line 415. Two problems. (i) The third clause of the headline rests on the placebo and the calibration (R2, R5), which the brief did not ask for and which have no tests; on the required numbers alone, read at nominal size, LR rejects alpha_L = 0 on 257 of 796 dates and 15 of 40 windows, alpha_L < 0 holds on 580 dates, and the 40-window mean of s~_L is 0.32 with a t-based CI 0.12 to 0.53 that excludes 0; only the per-window bootstrap (CI excludes 0 on 5 of 40, 4 above) and the per-date range (outside [0, 1] on 336 dates) point the other way. (ii) "look the same" overstates: LR 32.3% against the placebo's 32.0% and t 41.0% against 39.3% are equal, but alpha_L < 0 is 72.9% against 82.8% and the median s~_L 0.31 against 0.20. Fix: rewrite the sentence as "[quote removed: 116 words]" Add the placebo's mean s~_L (0.302, D/vecm/calibration.json placebo.st_L.mean) to section 11's placebo paragraph (line 485), since the comparison with the 40-window CI is what carries the point.

S2. reports/stage_e36_null_report.md line 458 (make_reports.py line 87): "Coder-A and Coder-B both implement it literally and agree on all 796 dates (B3 r5)". B3's label and _excl comparison covers the 20 B3 dates (W/B3_agreement.md lines 17-18, 406: 100 (label, date) pairs; line 448: the full 796-date trees not run); run r5full compared features and day on 796 dates, not labels. Fix: "[quote removed: 81 words]"

S3. reports/stage_e36_null_report.md line 250 (make_reports.py line 67): "a gap under about a tick a trade may be cost calibration". The T30 gaps in net per trade run 0.3 to 1.3 ticks (E36-LT30G3050 -1.668 against -2.924; E36-LT30G3200 -1.636 against -2.921), so two of the nine exceed a tick. Fix: "[quote removed: 43 words]" The rest of the reading (fewer trades pull a cost-dominated SR_d toward 0; not decomposed; selects nothing) is fair, and the headline of section 1 ("the top of the distribution does not separate from the synthetic null") is fair: it speaks of the maximum (0.0516 against the null's 0.0682 and 4 of 20 per-seed maxima), which is what the grid-point gaps do not touch.

S4. W/d/D_stats.md line 60, table header "trades min | median" (StatsCoder's make_md.py; the same table reaches reports/stage_e36_selection.md line 45 and reports/stage_e36_null_report.md line 35): the minimum and median are over configurations with at least one trade (D4 difference (iv): 16 / 65.5 for F15 against 0 / 53.0 over all 40). Fix: header "trades min (with trades) | median (with trades)" or a line under the table saying so.

## NOTE

N1. Item 13 ruling. The 81 dates are removed by P3.6 rule 5 as written: HL and LL come from the ZL front's last definition record with ts_recv <= 08:30 CT, and the definition feed carries new limit fields on Sunday evenings only (for front 571589: 196 record days, 31 distinct (HL, LL) pairs, every change at a 17:03 CT Sunday stamp; same-front changes on OOF dates: 155, Mon 133, Tue 22), so Tuesday to Friday run on Friday's settlement; none of the 81 is a Monday (Tue 5, Wed 18, Thu 24, Fri 34). The rows are removed at the row rule too (row_ok 0), so "not trained on" is right. "Rule as written, no amendment" is right: V52 item 2 (user, 2026-10-28) keeps the rule for discovery as written, reading E33:L21 records the same data finding as implemented literally, protocol v1.1 P3.6 rule 5 carries E.32's rule to ZL unchanged, and P10.1 forbids changing a declared choice after outcomes. Not BLOCKING. For the return: neither v1.1 nor reports/stage_e34_data_facts.md records the stale-limit note for ZL (grep for stale, Sunday, weekly, L21: none), and E.33b's count was on ZM; the ZL count of 81 whole dates (17.1% of F15 minutes) became known only at section 10, after the search. Say so where the return lists what the protocol did not foresee, and carry V52's open question (daily limits from another source) to any later ZL stage.

N2. D4 difference (ii), reports.reference_thresholds.test_holm_K9 rows 2-3 (W/pipeline/select36.py line 326, frozen): the code writes z(1 - 0.05 / (9k)) for k = 1, 2, 3, which is the first Holm step (the Bonferroni bar) at K = 9k tests, not Holm's step j of 9 as D4 read it. The constants are E.33's, report only, used by nothing in P8. Fix: label the rows in D4_verify.md section 6 (ii) as "first-step bar at K = 9k" and note it in the return; no code change (frozen).

N3. D4 difference (i), se null on the 15 constant series: a representation; G4 is false either way and "a DSR that cannot be computed fails G3" (E.32 P8 line 754). No fix.

N4. D4 difference (iii), g5.max_month tie labels on 20 configurations: the sums and shares agree; D_stats.json's tie rule is implicit (last month). Fix: one line in D_stats.md 1.6 stating the tie rule, or write the earliest month.

N5. W/d/VECM_report.md line 312-313 and test_vecm36.py test_bootstrap_ci_covers_the_true_share_in_most_windows (line 737): after the first run failed (23 of 30 against a guessed 24), the test was widened to 100 windows with bound 85, chosen below the measured 88. It is a regression bound, not a test of nominal coverage; measured coverage at real scale is 88% (binomial 95% range about 80-94%), below the nominal 95%, so the 95% CIs in section 6 are somewhat narrow and "excludes 0 on 5 of 40" reads slightly high. The report discloses the failure (line 493); add to section 6 that the intervals are measured at 88% coverage.

N6. Item 7(b). R-V1 to R-V5 are defensible against P6.5's text ("[quote removed: 16 words]") and M2 lines 938-972, 1002-1020. The reading the fit is most sensitive to is R-V4 (constants): one constant per session (sensitivity (d)) gives hl 30 and LR 65.8%, which the calibration shows to be the demeaning bias (about 38 at true hl 189, 41 under no cointegration); lag 4 and the last-segment fit move nothing. No reading changes "which leg adjusts is not shown", because the placebo comparison holds under (a), (d) and the primary. M2's Kendall correction phi_c = (T phi + 1)/(T - 3) (line 958) uses the window's total T while the constants are per segment (median 2 a window), so hl_c understates the correction when segments > 1; M2's formula as written, worth one sentence at line 95.

N7. Item 7(c). The 51 tests prove the worked example, normalisation invariance, shares summing to 1, alpha~ against a simulated impulse response, the row rules (holes, marks, ids, sessions), the Johansen cross-checks, LR >= 0, recovery of truth on synthetic windows, the jump invariance, causality (scramble on and after D) and the 40-window construction. The LR size test (line 626) runs at M2's loadings (hl 17.6), where size is 6.2%; at the real scale the same test rejects 9.8% (R2) and 24.6% (R5), as section 11 reports. So "size about 5%" is proven only far from where the real fits sit; the report says so, and S1 makes the consequence explicit.

N8. Item 7(d): nothing is selected from the VECM report or implied to be (lines 3, 9; null report 413, 466). Item 7(e): dependence of overlapping windows stated (lines 27, 66); what a single window cannot say is shown by the numbers (line 19; bootstrap CIs such as -1.78 to 1.97 at window 0) but not said in words. Add after line 66: "[quote removed: 22 words]"

N9. Item 8: the lead's reading is right. E.32 P6.5's header (line 663) and P6.4's (641) read "after the test list is hashed; Tier A and Tier B only"; P8 (v1.1 549, 552) writes no test list when Tier A is empty; v1.1 494-498 gives the VECM its own trigger ("after P8's result is written and hashed, whether or not anything passes"), and prompt line 41 puts the protocol above D2's wording. Tier B's existence does not reopen P6.4: no test list, no P6.4.

N10. Item 9: the stop is stated in E.32b section 6's words (null report 468 quotes reports/stage_e32b_recommendations.md lines 1014-1015 and 1019-1021 verbatim; checked). No claim beyond the evidence: "It does not show that ZL has no intraday edge" (line 15) is the right scope; "A record of 4 trades supports no estimate of an edge" (11) is right. Prose numbers match the tables in both drafts (78, 6, -1.015, 1 to 90, 0.0516, 1.455, 4, 0.1158, 0.2028, 0.0682, 4 of 20, 0.0728, 0.5286, 2.77, 2.33, 15, 10, 131, 665).

N11. Item 11: the lead's disclosure (STATE 855; null report 485) and the StatsCoder's (D_stats.md 464-466; null report 500-502) are described fairly. No E.36 number or sentence traces to the E.33 lines: every figure in the drafts is asserted or pulled from D_stats.json, P8_select36.json, p7_2_at_N.json or rule_counts.json; the D_stats.md format descends from the E.33c stats code read as code, which is in the readings' scope.

N12. Item 12: the placebo is fair on the points that matter: real bars, both dates' segments in the constant groups (calib_vecm36.py line 254, `seg[a] * 1000 + seg[b]`, so ZL's own roll jumps are absorbed), marks unioned, the same row and fit code. It keeps whatever ZS and ZM share, which the code docstring says and the report's line 485 does not; add "ZS and ZM keep whatever they share". Its 400 fits overlap heavily (said at line 32). R5 to R8's assumed night scale and no intraday clustering are disclosed (line 33). The headline's first two clauses ("a crush-shaped relation", "no fast closure") stand on the required numbers alone (median beta -8.29 / 1.50 against -9.09 / 2, physical signs on 572 of 796; hl < 30 on no date, < 60 on 15); the third does not (S1).

N13. make_reports.py: the asserts (lines 31-43, 58-60, 77) pin most prose numbers, but 665 and 131 (line 84), "-1.015", "1 to 90", "t 1.455", "4 trades" (172-173) and "2.77 ... 2.33" (219) are typed. All are true now (scan_dates.json: 665 traded dates, 131 all-zero dates; D_stats.json counts.g1_passers and top10). Add asserts so a D5 fix elsewhere cannot leave them stale.

N14. reports/stage_e36_null_report.md lines 190 and 192 carry "Figure: W/d/stats/fig/D3_sharpe_hist.png" twice (make_reports.py line 193 plus D_stats.md section 2's own first line). Drop one.

N15. Section 1 headline (null report line 7) is fair (S3). One clause would make it complete: "[quote removed: 27 words]"

N16. W/d/VECM_report.md line 395 ("Why those 81 carry no trade was not looked into") is now answered by null report section 10; cross-reference it.

N17. D4's section 5 near-threshold list and section 2 thresholds hold; the selection table (W/d/selection_table_200.md) is in P8's total order for all 200 and its SR_d and DSR columns equal P8_select36.json to the printed 4 decimals (largest difference 4.9e-5 and 3.4e-5).

## What the scripts found, in numbers

VECM (item 7a, review_vecm.json): 24 OOF dates drawn with numpy default_rng(20261105) without replacement (2021-01-06 .. 2023-12-14). All 24 agree with D/vecm/per_date.parquet within 1e-6 relative on lam1, lam_star, beta_S, beta_M, alpha_S, alpha_L, alpha_M, st_S, st_L, st_M, phi, hl, phi_c, hl_c, lr, lr_p, t_alpha_L, se_alpha_L, T and n_segments; the largest relative difference is 4.6e-12 (alpha_M, 2023-09-11). My estimator: closes to (cents/bu, ZL ticks, ZM ticks); 7-stamp stacks inside the 08:30-13:19 session, one id per root, release marks [R - 2, R + 30] closed; constant groups (segment_id, three ids) partialled out with the 15 lagged differences; S_ij = R_i'R_j / T; generalised eigenproblem; beta = v / v_L; alpha = S01 beta / (beta' S11 beta); Gamma by OLS given beta; LR by residualising the S and M rows of R0 and all of R1 on R0's ZL row; CR1 with G/(G - 1) x (N - 1)/(N - K), K = 1 + 15 + groups; p = erfc(sqrt(LR/2)).

Item 10 (check_d10.json): reported-only statistics of the 10 best recomputed from the npz predictions, the label store and trades.parquet: largest absolute difference 2.1e-17 against stats.json as quoted in D_stats.json (rho over rows, rho over trades, n_rows 156458 / 146566, top-decile n and mean, mid-sign hit rate and n_used); rho over trades is None on both sides for the two one-trade configurations. Null block: the 20 per-seed maxima (among traded, and all at 0) equal to 0.0; the 400-series summary equals D_stats.md's rows (-0.1077, 0.0916, -0.2501, -0.0887, 0.0001, 0.0682; with trades -0.1197, 0.0888, -0.2524, -0.1128, 0.0030, 0.0682); 4 of 20 maxima at or above the real maximum; mean 0.0161. real_distribution summary_all equals (mean -0.0839, SD 0.0583, max 0.0516, 10 above 0). Families: configs, with trades, G1, SR_d > 0, best and never-trade equal for all four sets; S_crush's reference bootstrap with the program's functions at seed 20260923 + run-order position: max UCB95 1.3231783919598001, min power 0.999627762858387, 46 of 46 on both conditions, equal. LT11: F09c rows 0.2479, dates 0.1508, causes 31560 / 0 / 119 / 20228; F09p 0.1518 / 0.1508 (from the A and B files; violations 0 / 0). e80 formula rows: 0.97 / 1.94 / 3.74, 5.50 / 3.89 / 2.75 (test) and 1.15 / 2.31 / 4.45, 6.55 / 4.63 / 3.27 (discovery), from SR80 x sigma_h / sqrt(k); measured T30 test row min 2.33, q25 2.86, median 3.55, G1 min 2.33, G1 median 2.95, 0 at or above own e80, equal.

Item 13 (scan_dates.json, check_d10 G): 796 OOF dates; 665 traded by at least one configuration; 50 excluded by P1.4 (roll 24, after-roll 24, late open 5, holiday or early close 3; a date under each reason); 81 others with no trade (2021-01-06 .. 2023-08-18; 2021 40, 2022 32, 2023 9), each with entry_ok 0 and row_ok 0 in all five labels, r5_limit the first failing rule on all 21,303 F15 grid minutes of the 81, limits present on all (limits_none 0); no date with entry_ok rows and no trade, none traded with entry_ok 0. Rule 5's band holds every 1-minute ZL close on 80 of the 81 dates (94.96% on the other); a close lies beyond a stored limit on 74 of them.

## Verdict on the numbers

Every number entering the K1 decision (gates, funnel, thresholds at N 1038, ranking, Tier A empty, Tier B) was recomputed by D4 from the npz predictions, labels and trade lists and agrees; the items D4 left unverified are recomputed here and agree. The VECM estimator agrees with an independent implementation on 24 dates. The lead's drafts carry no number that disagrees with the tables. The fixes above are wording and labelling; none moves a gate, a rank, a tier or the decision.
