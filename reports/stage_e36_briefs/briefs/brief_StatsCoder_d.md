# Brief: StatsCoder-OpusXHigh (Stage E.36, Parts D1 and D3, and the null report's statistics; branch N)
Read first: reports/stage_e36_briefs/briefs/brief_D_common.md (binding).

Objective: turn the finished ZL search into the Part D statistics and P10.5's numeric items.

Read (by section): docs/prompts/STAGE_E.36.md lines 240-250; docs/prompts/STAGE_E.33.md lines 170-186 (with the mirror rule); protocol v1.1 P6 (484-500), P7.2 (519-535),
P8 (537-553), P10.2 (634-650), P10.5 (672-678), 0.5 (121-125), LT11 (457-459); E.32 P6.2 and P6.3 (lines 628-640), P8 (740-787); the readings file where it rules on these (grep P6, P8, PBO, BH);
docs/NULL_CRITERIA_E.md.

Code to adapt (code only, into W/d/stats/, recording each source file's sha256): reports/stage_e33c_briefs/work/stats/{dstats_lib,dstats_io,run_dstats,make_md,plot_dstats,test_dstats_lib}.py.
Those scripts carry E.33's constants and prose: no E.33 number or sentence may survive into your output; every number comes from E.36's files. Do not run them against E.33 paths.

Inputs: D/search/<cid>/ for the 200 E36 ids (stats.json, daily.parquet, trades.parquet); W/select/P8_select36.json (it is the selection; you report it, you do not re-select);
W/c1/p7_2_at_N.json; null series D/proofs/seed1..seed20/search/<cid>/daily.parquet with W/B5_proofs.md; W/b4_runs/LT11_A_r5.json and LT11_B_r5.json;
reports/stage_e22_k6_confirmation_list.json (window, eps and member names only).

Report (reports, never gates):
D1
- All 200 on G1 to G5 as select36 wrote them; the funnel alone and in order. Your own gate code recomputes them from daily.parquet: state the agreement (flags, order of all 200, max difference). If you disagree with select36, report both values and where.
- Mean net per trade at Topstep (market, L = 1 s, f 0.880 ticks). The protocol names Topstep only (P8, E.32b recs 4.5), so no per-firm table: say so in one line.
- Trade counts and trades per date. The DSR at N 1038. BH at q = 0.10 over the 200 one-sided p-values of the OOF daily t (P6); Holm for reference; E.33's q = 0.05 line beside it.
- The discovery PBO (P6.3; screening.stage_e_verdict.pbo, 8 blocks of n_days // 8), with the IS winner's OOS figures and the null band the protocol quotes.
- The G5 parts and the largest month's share of total net. Tier A and Tier B as select36 wrote them (Tier B is moot).
- W/d/selection_table_200.md: one row per configuration in P8's total order: id, set, label, model, SR_d, se, SR_d - se, t, DSR, trades, trades/date, share of dates with a trade, mean net, G1..G5.
D3
- The 200 real SR_d beside B5's null: the 400 null per-configuration SR_d (20 seeds x 20 configurations, S_pool x {F15, T30} x 10 grid points; same statistic, 796 dates; verify from B5_proofs.md and the files), and separately the 20 per-seed maxima, labelled as maxima over 20 configurations, not the null of the maximum over 200.
  Lines at SR0 0.1158, G3 0.1746, binding 0.2028, read from W/c1/p7_2_at_N.json. Figure W/d/stats/fig/D3_sharpe_hist.png (read the dataviz skill first if you can; a clear labelled figure is what matters) and a table (n, mean, SD, q05, median, q95, max; with trades and all).
  If you give an expected null maximum over 200 or 1038, derive it from the null's per-configuration spread (P4.2's statistic), state the method and its check against the observed per-seed maxima at n = 20, and label it a report.
P10.5
- (a) the funnel; (b) the 10 best by SR_d with every P6.2 statistic (E.32 628-633, the reported-only ones quoted from stats.json); (c) = D3; (d) the discovery PBO.
- (e) Minimum detectable net edge per trade at 80% power per horizon, by the formula and measured: formula e80 = SR80_test x sigma_h / sqrt(n), SR80_test from p7_2_at_N.json, sigma_h from 0.5 (20.37 / 28.10 / 38.21 at h 15 / 30 / 60). A test must reproduce P7.2's 0.97 / 1.94 / 3.74 (FH grid caps 17 / 8 / 4) and 5.50 / 3.89 / 2.75 (h 30 at 1 / 2 / 4 trades a date) to the printed digits. The formula does not apply to TB labels (P7.2). Measured per configuration: SR80_test x SD(X_D) / mean trades a date, by label: configurations with trades, min, q25, median; G1 passers: count, min, median. Also the discovery SR80 version (p7_2_at_N.json) beside it, labelled.
- (f) Per F09 family, the share of OOF dates and of rows on which the family flag is 0 by construction (LT11; both A and B files; state whether they agree), beside the F09 sets' results.
- (g) Per family (set S_crush, S_prop, S_book, S_pool with its P2 idea family): configs, with trades, G1, SR_d > 0, best with trades; and whether a null statement under docs/NULL_CRITERIA_E.md is supportable, or "no statement", with each criterion quoted verbatim from the file and checked by script. ZL's window, eps and members come from the K6 list; say whether any E.36 configuration is a member. Do not write the closing sentence of P10.5 (the lead's).
Also: mean pairwise correlation of the non-constant daily series and the share of pairs above 0.70; counts of configurations that never trade, of SR_d > 0, of best per set; the per-label trade counts. And a "Not done, and limits" section.

Outputs: W/d/D_stats.md (tables, each number with its source file), W/d/D_stats.json (every number), W/d/selection_table_200.md, code with passing tests under W/d/stats/, figures under W/d/stats/fig/, large outputs under D/stats_d/.
Independence: the VerifyWorker recomputes in parallel. Do not read W/d/verify/ or share code.
Not yours: the selection decision, the VECM report (another worker), the null report's prose, the return.
