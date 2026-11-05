# Stage E.36 Part D: rules common to the Part D workers (lead, session 13, 2026-11-05)

Paths: D = /mnt/large-storage/market_data/PropExperiment/derived/e36. W = reports/stage_e36_briefs/work.
Binding protocol: reports/stage_e34_zl_protocol_v1.1.md, sha256 in reports/stage_e36_zl_protocol_v1.1.sha256 (check it;
refuse if it differs). It reads E.32's protocol reports/stage_e32_discovery_protocol.md through its section 0.4 mirror rule
(lines 103-119). Rulings: reports/stage_e36_protocol_readings.md (FINAL, sha256 3f80092a...). Schemas:
reports/stage_e36_briefs/INTERFACE36.md 3.1-3.3, API section 4.
N = 1038 (screening.trial_registry.current_n(), registration r010-E36, 838 -> 1038). T_disc 796. Search finished: 200 of 200
DONE, 0 failed, run under freeze reports/stage_e36_pipeline_freeze.sha256 (add54515...). The outcome seal is lifted for Part D.
Feature store D/features/bf1ff5ecb006 (sigma_zl in _day/); label store D/labels/04a866e75225; search D/search/<cid>/.
Selection (the lead ran the frozen select36.py on all 200): W/select/P8_select36.json, stdout P8_select36.out beside it,
Tier B reading "continue". Thresholds at N: W/c1/p7_2_at_N.json. Branch: N (Tier A empty, K1).

Firewall (prompt S3, reports/stage_e34_exposure.md section 3 rule 3). You open no E.31, E.33, E.33b or E.33c outcome file, markout,
OOF prediction or result table. Named: E.31's stats31.md and .json and X1's Table C and its appendix; reports/E.33_RETURN.md and
reports/E.33c_RETURN.md result sections; reports/stage_e33c_briefs/work/D_stats.md, D_stats.json, D4_verify.md,
reports/stage_e33c_briefs/select/, anything under derived/e33/ or derived/e31/; the E.22 K6 ZL trip files and member rows; E.25 NM1 ZL rows;
the E.12 gate0B_ZL rows; the E.20 search outputs; the E.17 units files; E.21 per_root/ZL.json.
No test-window data (2017-05-01 to 2020-11-30) and nothing dated 2024-03-01 or later. No Databento call of any kind; no live/, ops/,
TopstepX or ProjectX; no key or credential read or printed. No commit. Never re-run, add, drop or re-select a configuration.

Frozen, never edited: W/pipeline, W/implB, W/lead, W/c1, W/c3, W/select, the readings file, everything in the freeze list, the search root and
the stores. If you find a bug in frozen code, report it; do not fix it.

Compute: nice 10; at most 4 processes (VECM worker 2); check `free -m` before anything longer than a few minutes; stop a job if free memory falls
below 2 GB. Run Python with `uv run python` from the repo root and PYTHONPYCACHEPREFIX set to a folder under your own scratch path, so no __pycache__
lands in a frozen folder. Large outputs go under D/, with a manifest, never into git. Read files by section; scripts print counts and summaries, not rows.
Do not load a large JSON into context. Every time from `date`; the local zone is America/Vancouver. Do not end your turn while a job of your own runs.
Do not spawn further workers. Failures and non-survivors go in the report as well as anything that passes.
Return: the paths; a summary of at most 200 words; anything not finished.
