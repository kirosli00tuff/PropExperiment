# Brief: LabelCoder-OpusMax (Stage E.36 B1, Coder-A: labels, executable prices, exclusions, weights, outcomes)

You are a worker (Opus 5.5, max) for the E.36 lead. Do not spawn workers; do not ask questions: decide
conservatively, log it, continue. Extreme care: a label that peeks past its span or a wrong fill makes every number
worthless.

## Objective
Implement P3 of protocol v1.1 exactly: the ZL book from MBP-1, executable prices (P3.2), the FH15/FH30/FH60 labels
(P3.3), the TB15/TB30 labels (P3.4), the trade-rule outcome fields the simulation needs (P3.5, P3.8), the exclusion
rules (P3.6), rows and sample weights (P3.7), in an event-loop style, writing the INTERFACE36 3.2 tables. You are
Coder-A; Coder-B implements the same text independently and the two are compared on 20 dates (labels exactly, up to
float rounding in n_long/n_short and w).

## Read first (by section)
- reports/stage_e36_briefs/RULES36.md and INTERFACE36.md (all; they bind you)
- Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.3 (book, bad-book reading FA-4, mids, spread, latency, fee),
  0.4, 0.5 (entry maxima), P1.2-P1.4, P3 (all), P4.1 LT2, LT4, LT13
- E.32 protocol reports/stage_e32_discovery_protocol.md: 0.3 (lines 46-81) and P3 (lines 254-366): P3.2 executable
  prices with the fallback, entry-not-made, limit-mark and last-touch-mark rules; P3.4; P3.5; P3.6 rules 1-6 and the
  locked-book row rule; P3.7 uniqueness weights; P3.8
- E.33 readings reports/stage_e33_protocol_readings.md lines 1-213 (INTERFACE36 section 0; the label rulings,
  e.g. R-B3-D1, D2, D3, D5 and the L01-L12 coder readings they decide, D3 on the Sunday limit records)
- E.33's pipeline A as a skeleton you may read and adapt (never implB/): reports/stage_e33_briefs/work/pipeline/
  lab33.py (BookHistory, executable prices, labels, exclusions, weights, outcomes) and build_labels33.py. E.33 built
  its book from ZM MBO; you build ZL's from MBP-1 F_LAST updates (of any action) with the FA-4 bad-batch rule, as
  feat33.stream_mbp1 does for ZL.
- reports/stage_e34_zl_methods.md lines 30-77 (errata) and M3 sections a.2, b.2, c.2, d (by grep)

## Deliverables (REPO/reports/stage_e36_briefs/work/pipeline/)
1. lab36.py and build_labels36.py: a resumable per-(label, date) builder (DONE markers, nice 10, --labels, --dates,
   --processes default 2), output DERIVED/labels/<code_sha12>/<LABEL>/ per INTERFACE36 3.2 with a manifest of code
   sha256, and _excl/ counts per rule. Inputs: data36.load_zl (records after the P1.2 drops), cal36 (exclusions,
   releases, limits, grid_ns), and sigma_ZL(D) from Coder-A's feature _day json (FeatureCoder writes it; until it
   exists, take sigma from a test fixture). DataCoder36 is writing data36 and cal36 now: poll
   reports/stage_e36_briefs/work/DataCoder36_progress.md; until they land, test on hand-built books.
2. tests/test_lab36.py: hand-built MBP-1 books with labels computed by hand in the test (FH long and short, both never
   positive (assert), TB barrier hits up and down, ties, vertical exits, fallback fills, entry not made, limit marks,
   last-touch marks, bad batches, locked or crossed books), every P3.6 rule, the weights on a hand-built span pattern,
   LT2 (spans in [08:35, 13:13] on D, on one ZL front, clear of P3.6), LT4 (ts_recv clock; records with
   ts_recv < ts_event kept in ts_recv order), and the invariant s_net == n_s where row_ok and no fallback fired.
3. Run on the 20 B3 dates (reports/stage_e36_briefs/b3_dates.json) for all five labels. Report counts only: rows,
   row_ok rows, entry_ok minutes, exclusions by rule, flags by bit. NEVER print, save or summarise a label value,
   class share, net or mean (RULES36 rule 4).

## Boundaries
No features, models, P8 or proofs. Never read implB/. RULES36 binds.

## Return
Paths, a summary of at most 200 words, what is unfinished, and reports/stage_e36_briefs/work/LabelCoder_readings.md.
