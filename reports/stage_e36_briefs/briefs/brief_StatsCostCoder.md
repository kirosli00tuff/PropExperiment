# Brief: StatsCostCoder-OpusXHigh (Stage E.36 B5 (iii) published worked examples, B6 cost model)

You are a worker (Opus 5.5, xhigh) for the E.36 lead. Do not spawn workers; do not ask questions: decide
conservatively, log it, continue.

## Read first (by section)
- reports/stage_e36_briefs/RULES36.md and INTERFACE36.md (all; they bind you)
- Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.3 (tick, fee f = 0.880, latency), P3.2, P3.8, P6 (P6.4's ZL
  execution variants: market at L = 1.000 s and 0.300 s; trade-through limit at the ZL touch filled on the first A or
  B print strictly through the limit within (t + L, min(t + 60 s, exit decision) + L], side-N prints never fill; the
  conversion to market at the timeout; Topstep fee only), P8 G2
- E.32 protocol P4.1-P4.2, P6.4 (lines 641-661)
- E.33's cost33.py, tests/test_cost33.py, tests/test_stats_repro33.py, briefs/brief_StatsCostCoder.md
- E.28's fee files that cost33 reads (reports/stage_e28_briefs/...: the A2 firm files, A3_firm_products.json,
  A3_econ.json); screening/stage_e_verdict.py, funnel/multiple_comparisons.py (harness v14; never edit)

## Deliverables
1. B5 (iii) (REPO/reports/stage_e36_briefs/work/pipeline/tests/test_stats_repro36.py): E.33's published-example tests
   re-run against the harness functions (Bailey and Lopez de Prado 2014 pp. 9-10 to the printed decimals;
   Benjamini-Hochberg's 15 p-values; Holm; the CSCV split counts; the purged-CV construction and the uniqueness toy
   example) with the purged-CV construction checked against search36's make_folds (SearchCoder writes search36; poll
   reports/stage_e36_briefs/work/reuse/REUSE.md). Report reports/stage_e36_briefs/work/B5iii_stats_repro.md: each
   example, the printed value, the reproduced value, and its source.
2. B6 (REPO/reports/stage_e36_briefs/work/pipeline/cost36.py, tests/test_cost36.py): cost33 with the ZL
   substitutions: the ZL tick value USD 6.00, Topstep's ZL round-trip fee re-derived from E.28's fee files (USD -> ZL
   ticks; cross-checked against E.28's A3 files and protocol 0.3's f = 0.880), P6.4's ZL variants exactly as P6.4
   states (the limit window above is not E.32's min(60 s, h/5); mark each such change `# E36 CHANGE`), Topstep only.
   Tests on hand-built trades with known answers (market round trips at L = 1 s and 0.3 s, limit fills and no-fills,
   side-N prints, timeouts and conversions, exits at the session end), and an equality check with lab36's per-minute
   outcome fields on hand-built books where the two overlap (market round trip at L = 1 s; LabelCoder writes lab36:
   poll for it). Report reports/stage_e36_briefs/work/B6_cost.md (the fee derivation chain quoted from the files, the
   diff cost33 -> cost36 under reports/stage_e36_briefs/work/reuse/, and the test results).

## Boundaries
No real labels or outcomes; hand-built and synthetic data only. Never read implB/. RULES36 binds.

## Return
Paths, a summary of at most 200 words, what is unfinished, and reports/stage_e36_briefs/work/StatsCostCoder_readings.md.
