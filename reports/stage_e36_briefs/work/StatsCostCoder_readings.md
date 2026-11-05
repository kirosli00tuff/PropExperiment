# StatsCostCoder readings (Stage E.36, B5 (iii) and B6)

Worker: StatsCostCoder-OpusXHigh (Opus 5.5, xhigh), re-spawned 2026-10-29 19:01 PDT after the first worker was cut by
a usage limit at 17:26:41 PDT; that worker wrote no file. The lead decides each reading before the freeze (RULES36
rule 8). In code, new readings are marked `# READING StatsCostCoder-<n>` and inherited ones `# READING E33:<id>`
(reports/stage_e33_protocol_readings.md; INTERFACE36 R-0).

Binding text: protocol v1.1 (reports/stage_e34_zl_protocol_v1.1.md); E.32 protocol for "as E.32" rules; RULES36;
INTERFACE36. I found no conflict between them for this work.

## New readings

### StatsCostCoder-1: prints in a bad or unfinished batch (cost36.trades_from_mbp1)
- Text: 0.3 "[quote removed: 44 words]"; P6.4 (ii) "filled on the first A or B print strictly through
  the limit".
- Readings: (a) every A or B print of the front can fill; (b) a print whose batch is bad never fills, and neither
  does a print after the last F_LAST record (no complete batch).
- Choice: (b). A print with an undefined price is also dropped. All three are counted in the returned counts.
- Why conservative: fewer fills, the side E.33 chose for the fill rule (K03, side-N prints). It also applies 0.3's
  bad-batch rule "the same for ... fills" to the records that trigger a limit fill. The records after the last
  F_LAST follow lab36's READING LabelCoder-4 (an unfinished batch makes no update).
- Effect: only P6.4 (ii) and (ii-b), which are reports that select nothing.

### StatsCostCoder-2: the (ii-b) converted entry's fallback window (cost36.limit_entry_through)
- Text: P6.4 "(ii-b) (ii) converted to market at the timeout"; P3.2's fallback ("[quote removed: 30 words]").
- Readings: the converted market entry's planned exit is (a) the signal's exit decision (cost33's behaviour), or
  (b) for TB, the vertical t + L + h.
- Choice: (a). The converted entry must fill strictly before the exit decision, else it is not made (no (ii-b)
  trade).
- Why: under (b) a converted entry could fill after the exit decision, a trade whose exit precedes its entry. (a) is
  the only reading that keeps the exit after the entry, and it equals cost33. Tested in
  test_iib_conversion_fallback_must_fill_before_the_exit_decision.

### StatsCostCoder-3: the latency of (ii) and (ii-b)
- Text: 0.3 "[quote removed: 18 words]"; P6.4 "[quote removed: 20 words]".
- Readings: (ii) and (ii-b) at L = 1.000 s only, or at both latencies.
- Choice: the default is L = 1.000 s, the selection latency. `latency` is a parameter, so the lead can also run
  0.300 s.
- Why conservative: P6.4 names 0.300 s only for (i). The longer latency is the slower route.

### StatsCostCoder-4: E.28's Topstep fee-conflict flag
- Text: 0.3 "Fee f = 0.880 ZL ticks per round trip (Topstep USD 5.28 / USD 6.00)"; E.28 A3_econ.json pairs
  [topstep, ZL].flags: "fee conflict: LFA-costs page says $3.70/lot simulated fee in the Combine".
- Readings: use 5.28 (0.3, A2 fee table "Total Round-Turn Cost (RT)"); or use 3.70.
- Choice: 5.28 (the protocol governs). cost36's `fee_report` copies the flag and applies nothing.
- Why conservative: USD 5.28 is the higher cost. The protocol is binding.

## Inherited E.33 readings applied (INTERFACE36 R-0; no new decision)
- E33:K02 (C1, open at t + L), K03 (C2, side N never fills), K04 (C3, window at the exchange; the cancel or
  conversion takes L), K05 (C4, an exit decision before the timeout ends the window; (ii-b) converts at c, a
  zero-length round trip), K06 (C5, not placed without an own touch), K07 (C6, the selection variant's exit
  decision), K08 (C7, per-fill accounting without E.31's markout drop). The ZL text of P6.4 now states K02, K03,
  K04 and K05 itself: "(t + L, min(t + 60 s, exit decision) + L], side-N prints never fill".
- E33:L05 (ENTRY-WINDOW: FH's planned exit t + h; TB's t + L + h), L06 (ENTRY-FLAGS: bit 1 on every invocation of
  the fallback), L07 (EXIT-MARK-TIME: a marked exit at 13:20:00 CT), L08 (FILL-TIME).
- cost33 versus lab33 under L06: cost33's NOT_MADE carried flag 16 only. Under L06 it should be 1 | 16, which is
  what lab36 writes. cost36 now writes 1 | 16 (E36 CHANGE). This applies an adopted ruling and is not a new
  reading. It is reported because E.33's cost33 and lab33 differed on it.
- E33:K01 (Lucid's basis) is gone: Topstep only. E33:K09 (E.31's clock) is gone: no E.31 agreement test, because
  P6.4 drops E.31's queue variant.
- B5 (iii): E33:K10 (DSR units), K11 (Holm implied), K12 (PBO at the median: lambda <= 0, the conservative side),
  K13 (S = 16 misprint), K14 (the AFML examples come from secondary or author-restated sources, reported as such).

## Notes for the lead (not readings)
- select36's FDR report calls bh_holm twice: once at its default q = 0.05 and once as `bh_q010` at q = 0.10. Protocol
  v1.1 P6 names q = 0.10. Both are reports. test_stats_repro36 checks both on the BH paper's p-values: q = 0.05 is
  the published 4 rejections; q = 0.10 is a hand computation giving 9.
- E.36's limit window equals E.33's at every protocol horizon. The change is textual (no h/5 term), so no value
  differs.
