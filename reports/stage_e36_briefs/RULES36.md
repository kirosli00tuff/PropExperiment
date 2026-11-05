# Stage E.36 rules for every worker (lead, 2026-10-29)

Binding order: protocol v1.1 (reports/stage_e34_zl_protocol_v1.1.md; P1-P8 identical to v1.0), the stage prompt
docs/prompts/STAGE_E.36.md, then this file. Where they differ, the protocol wins: report the difference.

1. Firewall (protocol P1.5 rules 1-10, P1.2; prompt S3). Never open, grep, list the contents of, or summarise:
   - E.31's stats31.md and stats31.json, X1's Table C and its appendix;
   - every E.33, E.33b and E.33c result: reports/E.33c_RETURN.md and reports/E.33b_RETURN.md (whole files),
     reports/E.33_RETURN.md except sections 3.1-3.5 (Part B build notes; no outcome), search33 stats.json,
     P8_select33.json, D_stats.md and D_stats.json, reports/stage_e33c_briefs/work/ and reports/stage_e33b_briefs/work/,
     reports/stage_e33_briefs/work/logs/search_real.log, and everything under
     /mnt/large-storage/market_data/PropExperiment/derived/e33/ except derived/e33/split/ZL (data only, P1.1);
   - the E.22 K6 ZL trip files and member rows; E.25 NM1 ZL rows; the E.12 gate0B_ZL rows; the E.20 search outputs;
     the E.17 units files; E.21 per_root/ZL.json;
   - any markout, OOF prediction, label table or result table of E.31 or E.33 for ZL, ZS or ZM.
   E.33's frozen CODE under reports/stage_e33_briefs/work/pipeline/ and implB/, its INTERFACE.md, briefs and
   reports/stage_e33_protocol_readings.md are code and pre-registration text, not outcomes: they may be read where
   your brief allows.
2. Data allowlist (P1.1-P1.2). Market data only from: the 39 ZL MBP-1 files Z3_ZL_v_0 (2020-11-30T22Z..2024-02-29T22Z),
   the ZL_FUT records of the 39 Z4 definition files, the ohlcv-1m files range=2020-12-01_2021-01-01 ..
   range=2024-02-01_2024-03-01 of ZL_v_0, ZS_v_0, ZM_v_0 (39 each), E.33's ZL split store derived/e33/split/ZL, the
   pinned release calendars of P3.6, the program calendars, and this stage's own tree derived/e36/. Every read passes
   the stage's guard (guard36 once it exists; until then guard33 for Z3/Z4 and the split store, and
   reports/stage_e34_briefs/work/DataFacts-SonnetHigh/guard34.py for the bar files). Nothing dated 2017-05-01..2020-11-30
   or on/after 2024-03-01; nothing under data/sealed/; no other root's market data (ZS or ZM books, CL, HO, RB, ...).
3. No Databento, ever (prompt S1, SCOPE). Never `import databento` (that package holds the API client), never call any
   Databento API, never read or print .env or any key. Decode local DBN files only with `databento_dbn` and
   `zstandard`, or read E.33's .npy split store with numpy.
4. No outcomes before registration. On real data (2020-12..2024-02) nobody computes, prints or saves a statistic of
   labels, forward returns, net P&L, markouts or class shares, and nobody fits a model on real labels. Allowed on real
   data: features, book states, counts of rows, records and exclusions, timings, and label VALUES only inside an
   equality comparison (B3) or a hand check, printing only agreement counts and mismatch locations. Synthetic data:
   anything.
5. Never edit anything under data/, screening/, sim/, rules/, funnel/, live/, ops/, ledger/ (harness v14 pins them),
   the protocols, REGISTRATION.md, or E.33's frozen code. Never run `uv add`/`pip install`. Never run git commands
   that change state.
6. Compute: real-data runs at `nice -n 10`, at most 2 processes per worker while coding, at most 10 minutes per run;
   full builds and proof runs are launched by the lead. Check `free -m` first; stop if available memory < 2 GB.
   OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1 for any fit. No heavy run 15:30-16:00 PDT (AiTrader).
7. Context hygiene: read files by section (grep, line ranges); scripts print summaries and counts; logs to files,
   read tails only; never load a large JSON or log whole.
8. Ambiguity: where the protocol leaves open a detail that can change a value, implement the most conservative
   reading, mark it in code with `# READING <id>`, and log it in your `<Role>_readings.md` (protocol line quoted,
   readings considered, choice, why conservative). The lead decides each before the freeze. Never change a declared
   choice.
9. Times are America/Vancouver local, taken from `date` or file mtimes, never estimated.
10. Return: the paths you wrote, a summary of at most 200 words, what is unfinished or failed, and your readings
    file. Do not spawn workers. Do not use AskUserQuestion.
