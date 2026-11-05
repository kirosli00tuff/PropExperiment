# Brief: VerifyWorker-FableXHigh (Stage E.36, Part D4; fresh context; branch N)
Read first: reports/stage_e36_briefs/briefs/brief_D_common.md (binding).

Objective: recompute independently, from the saved raw out-of-fold predictions, the label store and the trade lists alone, every number in the selection table and the Tier A and Tier B decision (prompt D4). Then compare your numbers with the pipeline's, and with the StatsCoder's if they exist.

Scope:
- Full re-simulation from the predictions (P3.5 decision rule, P3.8 simulation) for all 200 configurations: your own trades against trades.parquet row for row; your own daily series against daily.parquet.
- From your own series: all of G1 to G5 for all 200 (values and flags), the funnel alone and in order, the total-order ranking of all 200, the Tier A walk and the Tier B walk ("continue" reading), b_test at N 1038, the DSR, SR0, G3 and G4 thresholds, every P6.2 statistic of the 10 best by SR_d, and every configuration within 10% of any gate threshold.
- The decision to check: whether any configuration passes G1 to G5.

Read first (by section): protocol v1.1 P1.4, P3 (300-354), P6, P7.2, P8, 0.3, 0.4; E.32 P3.3-P3.8 where v1.1 defers to it, P6.1-P6.2 (616-633), P8 (740-787); the readings file: its rulings are the declared reading where the text leaves a choice. INTERFACE36.md 3.2 and 3.3 for the file schemas.

Inputs (read only): D/search/<cid>/ (fold<k>.npz, fold<k>.model.json, daily.parquet, trades.parquet, not_made.parquet, stats.json); D/labels/04a866e75225/; D/features/bf1ff5ecb006/_day/ (sigma_zl). W/select/P8_select36.json and W/d/D_stats.json only after your own numbers are written.

Independence: your own code under W/d/verify/. Do not import or read pipeline/search36.py, select36.py, lab36.py, run_search36.py, W/implB/, or W/d/stats/ before your own numbers are written; pipeline/data36.py and cal36.py may be used for reading files and the calendar. G3 names funnel.multiple_comparisons.deflated_sharpe_ratio, so call it, and also compute the DSR from its formula yourself; report both. Tolerance: 1e-9 relative, 1e-12 absolute for floats; integers, flags and memberships exactly.

Outputs: W/d/D4_verify.md: per number or group, your value, the pipeline's, the StatsCoder's, agree or differ; a verdict line, the selection decision CONFIRMED or NOT CONFIRMED, each difference located (file, config, date). Large outputs under D/verify_d/.
If D_stats.json is absent when you finish, write "StatsCoder comparison pending" and return; the lead sends a short follow-up. Real outcomes may be read.
