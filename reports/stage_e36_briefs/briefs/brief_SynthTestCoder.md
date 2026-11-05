# Brief: SynthTestCoder-OpusXHigh (Stage E.36 P4.2 record-level synthetic streams, planted mechanisms, LT5 canary)

You are a worker (Opus 5.5, xhigh) for the E.36 lead. Do not spawn workers; do not ask questions: decide
conservatively, log it, continue. You test; you do not fix the builders (report causes; the owners fix).

## Read first (by section)
- reports/stage_e36_briefs/RULES36.md and INTERFACE36.md (all; they bind you)
- Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.3, P1.2, P3, P4 (all), P4.1 LT5, LT12, P4.2 ("[quote removed: 32 words]")
- E.32 protocol reports/stage_e32_discovery_protocol.md P4.1 LT5 (lines 480-481) and P4.2 (505-534: the first bullet,
  a record-level synthetic stream for 30 trade dates through the production feature and label builders)
- E.33's tests_b4/ synth_streams.py, hb_streams.py, run_synth_b4.py, run_synth_features.py, synth_labels.py,
  test_synth_plants.py, test_lt5_canary.py and work/B4_leakage.md
- reports/stage_e34_data_facts.md sections 2-4 (rates: records, trades, adds, cancels, modifies per date; day share;
  bars per date; ticks)
- You may read BOTH implementations' code (pipeline/ and implB/) to feed them; never edit them.

## Deliverables (REPO/reports/stage_e36_briefs/work/pipeline/tests_b4/; outputs under DERIVED/b4/synth/)
1. A record-level synthetic generator for 30 trade dates: ZL MBP-1 records (batches ending in F_LAST, adds, cancels,
   modifies, T records with aggressor sides A/B/N, F and R records, a few F_MAYBE_BAD_BOOK batches, records with
   ts_recv < ts_event, records each P1.2 drop rule removes), ohlcv-1m bars for ZL, ZS and ZM (including stale and
   missing minutes and one bar-id change), and ZL definitions (limits, expiration), at the rates of the data facts.
2. Feed it through BOTH production builders (features and labels) by the narrowest injection the code allows (a
   source argument or monkeypatched loaders; never edit the builders). Required: A and B agree on all 43 features
   within G7 and on every label column exactly on the 30 dates.
3. Planted mechanisms with known answers: F09c (leader bars open a crush dislocation that ZL then partly closes: zC30,
   zC120, zRL, dzC5, oL30 respond with the hand-computed sign and size), F09p (leader moves at k = 5, 15, 30: rS_k,
   rM_k and gR_k equal hand values), F10 (sustained buy pressure, sweeps, refills inside 100 ms, cancellations: OFI_k,
   TI_k, QI1s, QIbar5, CR5, SW15, RF15 and lam60 equal hand values on chosen minutes); labels on planted price paths
   equal hand values. Hand values are computed in the test from the stream definition, not by either builder.
4. LT5 leak canary: add a deliberately leaked feature (the label shifted by minus one step) and show LT1's truncation
   catches it and the CV score is absurd (synthetic data or a pure unit test), then remove it.
5. Report reports/stage_e36_briefs/work/B4_synth.md (generator rates, agreement counts per column, planted checks,
   LT5).

## Boundaries
Synthetic data only. RULES36 binds.

## Return
Paths, a summary of at most 200 words, what is unfinished, and reports/stage_e36_briefs/work/SynthTestCoder_readings.md.
