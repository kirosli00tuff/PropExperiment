# Stage E.36 B6: the ZL cost and fill model (cost36)

Worker: StatsCostCoder-OpusXHigh (Opus 5.5, xhigh), re-spawned 2026-10-29 19:01 PDT; this file was first written at 19:16 PDT
(file mtime; times from `date` and file mtimes). No market data was read and no page was fetched. The inputs are E.28's saved fee files, E.33's frozen
cost33 code (read only) and lab36 (imported, never edited).

Files:
- reports/stage_e36_briefs/work/pipeline/cost36.py (sha256 at the time of writing in the return)
- reports/stage_e36_briefs/work/pipeline/tests/test_cost36.py: 41 tests (27 functions, parametrised), all pass
- diffs: reports/stage_e36_briefs/work/reuse/cost33_to_cost36.diff (13 hunks) and
  reports/stage_e36_briefs/work/reuse/test_cost33_to_test_cost36.diff. Base: cost33.py sha256 505f5252... and
  test_cost33.py sha256 8296aa10..., both verified between 19:07:00 and 19:08 PDT (after the mtime of StatsCostCoder/StatsCostCoder_repro36.log).
- logs: reports/stage_e36_briefs/work/StatsCostCoder/ (pytest runs; eq_counts.log has the equality-check counts)

Run: `uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests/test_cost36.py`;
`uv run python reports/stage_e36_briefs/work/pipeline/cost36.py` prints the fee check.

## 1. The fee derivation chain (quoted from the files)

| step | file | quoted text or field | value |
|---|---|---|---|
| Topstep's ZL round trip | reports/stage_e28_briefs/pages/A2_topstep/ts_8284213.html.txt (sha256 5642ef8e046b9bd7...; "TopstepX - Commissions and Fees", DATEMODIFIED 2026-09-30T21:00:42Z) | table header "Product" / "Total Round-Turn Cost (RT)"; under "CME CBOT Commodity Futures": "Soybean Oil (ZL)" then "$5.28"; scope: "These fees apply when trading the Trading Combine, Express Funded Account, and Live Funded Account"; [quote removed: 21 words] | USD 5.28 per round trip, USD 2.64 per side |
| E.28's record of it | reports/stage_e28_briefs/A2_firm_topstep.json (sha256 70d5b528...) products.ZL.fee_rt | value 5.28, unit "USD per round trip", quote "$5.28", note "commission+NFA+exchange; per side = RT/2" | USD 5.28 |
| ZL tick value | reports/stage_e28_briefs/pages/A1_grains/cbot_rulebook_ch12.txt (sha256 3a45a3d4...), rule 12102.C | [quote removed: 20 words] | USD 6.00 a tick |
| conversion | cost36.load_topstep_fee | 5.28 / 6.00 | 0.88 ZL ticks per round trip (exactly 0.88 in float64), 0.44 per fill |
| cross-check 1 | reports/stage_e28_briefs/A3_firm_products.json (sha256 bc01f3f0...) pairs[topstep, ZL] | fee_rt_ticks.value 0.88, provenance "fee_rt_usd / tick_value (6)" | agrees (|diff| <= 1e-9) |
| cross-check 2 | reports/stage_e28_briefs/A3_econ.json (sha256 6140c7d6...) pairs[topstep, ZL] | F_rt_ticks 0.88; v 6.0 (v_source: the rule 12102.C quote above) | agrees |
| protocol | reports/stage_e34_zl_protocol_v1.1.md 0.3 | "[quote removed: 19 words]" | agrees |
| pipeline A | lab36.FEE_TICKS | 0.880 | agrees (test) |
| P8 G2 | protocol P8 | "[quote removed: 16 words]" | 0.50 x 6.00 = 3.00; select36.G2_MIN_NET = 0.50 (test) |

`fee_report` finds no difference (`differences` [] and `p03_difference` []).

Reported, not applied: E.28's A3_econ row for (topstep, ZL) carries the flag "fee conflict: LFA-costs page says
$3.70/lot simulated fee in the Combine" (and "S_rt default 1 (u)", "non-monotone cached points: 3"). The protocol
fixes f = 0.880 (USD 5.28), and USD 5.28 is the larger cost of the two. cost36 copies the flags into `fee_report`
and changes nothing (READING StatsCostCoder-4).

## 2. What changed from cost33 (each change marked `# E36 CHANGE` in the code)

1. Traded leg ZM -> ZL (0.4): `ZL_TICK_USD = 6.0`, `ZL_TICK_PX = 10_000_000`. Prices are integer ZL ticks.
2. Topstep only (P6.4 "Topstep fee only"; P8 "Firm: Topstep"): `load_topstep_fee` and `fee_report` take one firm
   and one product. Removed: the five-firm loop, Lucid's 0.920 alternative, `fee_variants`, `firm_nets`. The fee
   arguments default to 0.3's f = 0.880.
3. P6.4 (ii) as the ZL protocol states it: "[quote removed: 28 words]". `LIMIT_TIMEOUT_NS = 60 s`,
   `limit_cancel_decision(t, exit_decision) = min(t + 60 s, exit decision)`. E.32's W = min(60 s, h/5),
   `limit_window_ns(h)` and the horizon argument of `limit_entry_through` are gone. Values are equal at every
   protocol horizon (h >= 15 min gives h/5 >= 3 min > 60 s), but the code now follows the ZL text. E.33 readings
   K02 (open at t + L), K03 (side N), K04 (window at the exchange, cancel or convert with latency L) and K05
   (an exit decision before the timeout ends the window) are now the protocol's own words.
4. (ii-b) "(ii) converted to market at the timeout": unchanged logic. The conversion is decided at c and fills as
   of c + L. With c = the exit decision (K05) it is a zero-length round trip (net = -spread - f).
5. `NOT_MADE` flags 16 -> 1 | 16. This applies inherited reading E33:L06 ("bit 1 marks every invocation of the
   fallback rule"): an entry is not made only after the fallback ran, and lab36 writes 1 | 16. cost33 wrote 16, a
   flag difference from lab33 that E.33 never tested. Found while coding the equality check, which now pins it.
6. `limit_entry_through(..., entry_deadline=None)`: the market comparison (`market`, P6.4 (i)'s N_mkt) takes the
   TB entry window t + L + h (READING E33:L05), so it equals the selection variant's trade. Without it a TB entry
   whose fallback update shares its ts_recv with the barrier update tau would wrongly be "not made" (tested).
7. `Touch.from_history(hist)`: the touch is built from lab36's BookHistory. P3.2: "Labels and fills read the ZL
   MBP-1 book in both windows, with the same code".
8. `trades_from_mbp1(records, front_iid)`: the front's prints from MBP-1 action-T records (0.3: "plus action-T
   trade records with aggressor side"), in ts_recv order, batch-checked (READING StatsCostCoder-1), with counts.
9. `G2_MIN_NET_TICKS = 0.50`, `G2_MIN_NET_USD = 3.00`, `g2_usd_check()` (P8 G2).
10. Kept unchanged: `market_fill`, `_exit` (P3.2 fallback strictly before 13:20:00 CT, the limit mark on the
    blocking side, the last-valid-touch mark, the mark time = session end per E33:L07), `market_round_trip`,
    `through_fill`, `limit_summary`, `entry_leg_net` and `exit_leg_net`.
11. Tests dropped from test_cost33: the E.31 agreement tests (`test_fill_decisions_and_per_fill_net_agree_with_e31`,
    `test_e31_window_differs_only_by_its_cancel_latency`, `test_per_fill_fee_equals_e31_fee_per_fill`). They drive
    E.31's ZM MBO queue engine (mbo_book31, kalgo31.ZM_K) and E.31's five-firm ZM fees. P6.4 does not run E.31's
    queue variant ("MBP-1 has no order queue"), and the E.36 brief asks for the lab36 equality check instead.

## 3. Tests (41, all pass; run 4, log StatsCostCoder/both_run4.log, mtime 19:15:57 PDT)

Hand-built books with worked answers (comments in the test file):
- fees: E.28 chain and quotes in the saved pages; `fee_report` flags each kind of difference; E.28 flags reported;
  G2 in ticks and USD.
- (i) market at L = 1 s: N_long = 5010 - 5002 - 0.880 = 7.12, N_short = 5001 - 5011 - 0.880 = -10.88, and
  N_long + N_short = -s(t + L) - s(t + h + L) - 2f. At L = 0.300 s: 5007 - 5001 - 0.880, short 5000 - 5008 - 0.880
  (the updates at t + 0.5 s and t + h + 0.5 s are not yet known).
- P3.2 fallbacks: entry fallback (flag 1); entry not made, flags 1 | 16; exit fallback (flag 2); limit mark (2 | 4,
  low limit for a long, high limit for a short); last-touch mark (2 | 8). Exits at the session end: an update
  exactly at 13:20:00 is not "before" it (marked, time = session end), and one 1 ns earlier fills.
- TB entry deadline: a fallback entry and the barrier update share a ts_recv. With deadline tau the trade is not
  made; with deadline t + L + h it is made (net 16 - 0.880).
- (ii) limit: the long fills only at the first A/B print strictly through after t + L. Not counted: a print before
  placement, a print exactly at t + L, an at-price print, a side-N print. A short stays unfilled when its only
  through-print falls after t + L + 60 s; (ii-b) then sells as of t + 61 s. The window is closed at t + L + 60 s
  and the same at h = 15, 30, 60. An exit decision at t + 30 s cuts the window to (t + L, t + 31 s]; a print at
  exactly t + 31 s fills; (ii-b) is a zero-length round trip, -1 - 0.880. Not placed with no own touch or a bad
  update at t + L. The (ii-b) conversion is not made when no valid update comes before the exit decision
  (StatsCostCoder-2). Also tested: `limit_summary` fields, the market comparison's TB deadline, and the
  entry-leg plus exit-leg decomposition.
- MBP-1 prints: `trades_from_mbp1` keeps the front's A/B/N prints of complete good batches. It counts and drops
  the other instrument (1), the bad batch (1), the unfinished batch (1) and the undefined price (1).
  `Touch.from_history(lab36.replay_mbp1(...))` gives the same updates and bad marks. On that tape the long
  stays unfilled.

Equality with lab36's per-minute outcome fields (INTERFACE36 3.2 `s_made`, `s_net`, `s_entry_ns`, `s_exit_ns`,
`s_flags`), market round trip at L = 1 s with f = 0.880:
- 10 hand-built cases (5 books x limits on or off) against `lab36.simulate_side` (FH15): normal, entry fallback,
  entry not made, exit fallback, bad book to 13:20 (limit or last-touch mark at 13:20:00 CT). All fields equal;
  nets bit-equal.
- 6 synthetic days (08:30-13:20 CT; an update every ~2 s with 10% ts_recv ties; empty sides 2% each, bad updates
  1%, locked books 0.5%; tails with an empty bid, an empty ask or bad updates from 13:05; one day with a 10:00
  release; one with a bad block 10:59:00.5-11:20). `lab36.compute_label` for F15, F30, F60, T15 and T30 against
  cost36 on every entry minute, both sides: 6,698 entry minutes, 13,344 made sides, 4 not made, 591 with a
  fallback, 85 with a mark, all equal (nets bit-equal: both compute float(integer ticks) - 0.880). For TB, cost36
  takes the exit decision tau from lab36's barrier test and the entry deadline t + L + h: the market legs given
  tau are the overlap. 48 TB sides where lab36's m0 rule (flag 32, P3.2's TB rule) removes the entry are outside
  the overlap; they are counted and skipped.
- Mutation check (scratch script, not kept): restoring cost33's NOT_MADE flags (16), moving the exit-fallback
  deadline past 13:20, and using ZM's fee 0.528 each make the equality test fail. Restored, it passes.

## 4. For the P6.4 runner (after the test list is hashed; not run here)
- Book: `Touch.from_history(lab36.replay_mbp1(records, front, tick, end_ns=13:20:00 CT - 1 ns))`. Prints:
  `trades_from_mbp1(records, front, tick, end_ns=...)` on the same kept records (data36.load_zl).
- (i): `market_round_trip(touch, t, exit_decision, side, session_end=13:20:00 CT, limit_px={LONG: LL, SHORT: HL}
  or None, entry_deadline=t + L + h for TB)`, at `latency=L_NS` and `latency=L_FAST_NS`. For TB, exit_decision =
  the selection simulation's tau (E33:K07).
- (ii)/(ii-b): `limit_entry_through(touch, trades, t, exit_decision, side, session_end=..., limit_px=...,
  entry_deadline=...)`, then `limit_summary` over the signal set.

Readings: reports/stage_e36_briefs/work/StatsCostCoder_readings.md (StatsCostCoder-1 to -4, plus the inherited
E.33 readings applied).
