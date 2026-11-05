# CodeRead_Rest: line-by-line read of synth36.py and implementation B (Stage E.36 B7, second pass)

Reader: Fable 5.1, xhigh, fresh context; wrote none of this code. Brief: review/../briefs/brief_CodeRead.md.
Written 2026-11-04 (Vancouver local; times from `date`). Code as on disk at the mtimes below.

Scope read in full, every function (chunks of about 300 lines; the coverage table at the end lists each):
pipeline/synth36.py (941 lines); implB/bookB36.py (601, mtime 14:55), dayB36.py (400, 08:50), labB36.py (596,
Oct 29 19:22), calB36.py (412), featB36.py (338, 08:50), labB36_cal.py (329), build_labB36.py (314),
build_featB36.py (295), report_labB36.py (147), labB36_book.py (136), barsB36.py (125), lt2_labB36.py (93),
dropsB36.py (47). Standards read: protocol v1.1 0.3, P1.2-P1.4, P3, P4 (general rules, C, F09, F10), P4.1,
P4.2; E.32 0.3, P3.2-P3.8, P4.2; INTERFACE36; stage_e36_protocol_readings.md R-B5-1, R-B5-2, R-S5-A4, R-S9-1..8;
E.33 readings F31 (cited by R-S9-7); ProofCoder-1..6, -10. The first pass (PipelineReview.md 11-30 and "Checked
and found correct") was read and not repeated.

Runs (RULES36 rules 4 and 6; nice 10; one process): `uv run pytest -q -p no:cacheprovider implB/tests
pipeline/tests/test_synth36.py` -> 181 passed in 9.56 s (log: review/code_read_scratch/Rest/pytest_implB_synth36.log).
One counts-only check on real day raws (script review/code_read_scratch/Rest/closed_marks_counts.py; flags and
counts only, no value): see B1.

## Verdict per module

| Module | Verdict | Why |
|---|---|---|
| synth36.py | GO | Planted mechanism and oracle test what P4.2 claims; no look-ahead; labels/weights/simulation match E.32 P3.3-P3.8 |
| bookB36.py | GO | F10.7-F10.11 follow the protocol rows and the R-S3/R-S5/R-S8/R-B3 rulings; no shared-error candidate found |
| dayB36.py | NO GO as on disk (GO once B1 is applied) | R-S9-6/R-S9-7 (ruled today) are not in the file: closed wall marks still carry a valid as-of book into sigma_ZL, O(t) and the L1.3 fit |
| featB36.py | NO GO as on disk (GO once B1, S1, S2 are applied) | same ruling; plus R-S9-8's "Fix B (featB36.py:242-245)" not applied |
| calB36.py | GO | |
| barsB36.py | GO | no closed minute enters sigma_ZS / sigma_ZM (the report R-S9-7 asks for) |
| dropsB36.py | GO | |
| labB36.py | GO | |
| labB36_cal.py | GO | |
| labB36_book.py | GO | |
| build_labB36.py | GO | |
| build_featB36.py | GO | |
| report_labB36.py | GO | counts only |
| lt2_labB36.py | GO | |

Counts by grade: BLOCKING 1 (B1), SHOULD FIX 2 (S1, S2), NOTE 15 (N1-N15).

Note on independence: the brief says a sibling worker is tracing one disagreement I am not told of. B1 was found
by reading dayB36._instant and featB36.sigma_zl before I grepped the readings file; the R-S9-6/7 rulings (written
15:17-15:29 MST today, after the 08:50 mtimes of dayB36/featB36) say the same thing from the A-vs-B comparison. My
read adds the list R-S9-7 (iii) asks the fixers for (S1), the bars answer (N15) and the F10.8 item (N8).

## BLOCKING

### B1. Closed wall marks carry a valid as-of book into sigma_ZL, O(t) and the L1.3 fit (R-S9-6, R-S9-7 not on disk)
- Where: dayB36.py:216-224 `_instant`: `m2, ok = s.mid2(g, front)` at every one of the 279 wall marks, closed marks
  included; `m_open` (line 221) is computed but applied only to C.3/C.4 (featB36.py:164-165) and F10.7
  (dayB36.py:295). Consumers of `m_ok` that are not masked: featB36.py:49-60 `sigma_zl` (`ok[1:] & ok[:-1]` over all
  278 intervals), featB36.py:187-198 `_f09_inputs` (`o_ok_t`, `c_ok_t` -> L1.1, L1.2, L1.3, L1.5, L1.6, L1.8,
  L2.7-L2.9 at closed rows i = 211..262), featB36.py:102-131 `fit_l13` (`use = m_ok & m_zs_ok & m_zm_ok &
  release_clear`).
- Protocol: v1.1:85 (M_ZL "as of u", defined for states the protocol admits), E.32 0.3 sigma_X "with valid mids at
  both ends"; R-S5-A4's principle ("a closed-time update is a skipped-time state"); R-S9-6, R-S9-7 (readings
  426-427).
- Scenario (confirmed by counts, no value read): on each of the 4 early-close dates (2020-12-24, 2021-11-26,
  2022-11-25, 2023-11-24; close 12:05) the day raws under both current shas (d9190daf0083, eee7b1119e28) show
  m_ok = 68 of 68 at marks 211..278, m_open = 0, m_ok_total = 279. So (i) 68 zero mid changes enter the sigma_ZL
  pool of the next 20 dates (278 intervals instead of 210 on those dates; R-S9-7 puts the effect at +0.14% to
  +0.62% on 78 dates, moving C.6, L2.7-L2.9 and the TB barrier); (ii) at mark 211 (12:06) m_zs_ok = m_zm_ok = 1
  (the 12:04 bar is still fresh at 12:06 under rule B), so O(12:06) is a defined mid of a halted book, F09 is
  computed at a closed minute (R-S9-6's 25 cells at i = 211) and that minute is an L1.3 fit sample for the next 10
  dates (R-S9-7 (ii)); at marks >= 212 ZS/ZM are stale, which hides the O(t) problem by accident, not by rule.
- Fix: one line in dayB36._instant, `ok &= out["m_open"]` after line 221 (or `m2, ok = ...; ok = ok & m_open`),
  so sigma_zl, _f09_inputs and fit_l13 inherit it; keep R-S5-A4's masks. Lattice samples (`_lattice`, 237-257)
  need no change: `axis.wall(lpos)` only yields open instants or an interval end, and FixCoderB2-2 counts the end
  as open.
- Tests: none fails on the current code. test_featB36_sigma::test_sigma_zl_pools_valid_changes_of_20_dates_by_hand
  and ::test_sigma_zl_needs_all_20_previous_dates build histories without a closed mark; test_rulings_s5
  ::test_a4_c3_c4_and_f10_7_invalid_at_a_closed_wall_minute checks only C.3, C.4, F10.7. A test with an early-close
  axis in the history asserting 210 intervals per such date would fail on the current code.

## SHOULD FIX

### S1. The six trailing references read 68 copies of the 12:05 window on every early-close date (R-S9-7 (iii) list)
- Where: at a closed mark g, `pg = axis.pos(g)` is the position of the close (dayB36.py:176; counts:
  distinct_pg_211_278 = 1, distinct_m_idx_211_278 = 1), so every open-axis window "ending at g" is the window ending
  at 12:05 and its validity flag stays True: v15 / v15_ok (dayB36.py:271-272) -> featB36.references `vbar`
  (86-89, used by C.5 at the same minute of day); ofi{k} / ofi_ok{k} (286-290) -> `obar5/15/30` (90-92); swb15,
  sws15 / sw_ok (320-322) -> `sbar15` (93-94); rfb15, rfa15 / rf_ok (325-330) -> `rbar15` (95-96); lam_slope /
  lam_ok (`_lam60`, 341-366: all closed marks map to one lattice index j) -> `lam_med` (97-98). Counts: v15_ok,
  ofi_ok15, sw_ok, rf_ok, lam_ok = 68 of 68 at marks 211..278 on all 4 dates, both shas.
- Protocol: E.32 0.3 "Trailing 20-date reference ... over the minute marks 08:35-13:13 of the 20 trade dates";
  E33:F31 ("windows ... use the mapped mark", a declared reading the lead inherits under R-0) against R-S9-7 (iii)
  ("[quote removed: 18 words]"). These are window sums, not book states, so (i)-(ii) do not literally cover them; the lead has to rule.
- Scenario: for the 20 dates after each early-close date, 68 of the 5,580 reference samples (1.2%) are copies of
  one value; obar_k, sbar15, rbar15 and |lam_med| move by a fraction of that, and vbar at minutes 211..278 of
  those dates is a copy of the 12:05 window (it is also the only reference whose closed-mark copies land on
  closed-row minutes of later ordinary dates, i = 211..262, which are search rows there).
- Fix if ruled: in dayB36.compute_day mask `v15_ok`, `ofi_ok{k}`, `ti_ok{k}`, `cr_ok`, `sw_ok`, `rf_ok`, `lam_ok`
  (and `qibar_ok`, N8) with `m_open`; or restrict `references()` to marks where `m_open`. Either way the _day
  json's `refs` change and both feature trees rebuild. Tests: none would fail (no test has a closed mark in a
  reference history; test_featB36_more::test_f10_normalisation_by_the_history_reference uses open marks only).

### S2. R-S9-8's "Fix B (featB36.py:242-245)" is not on disk
- Where: featB36.py:241-245 computes zC30(t - 5) from the lattice sample a - 5 with `_sample_ok(..., "osm")`
  (rule B on the open axis, staleness on the wall clock, R-S3-E02). R-S9-8 (readings 428) rules L1.4 invalid at
  i = 0 on an FD2 axis where R-S3-FC19 finds no bar on D usable at t - 5, and names the fix for B at these lines.
  The file's mtime (08:50) predates the ruling (written after 15:17 MST). I did not re-derive FC19 (not my call);
  I record that the on-disk code is the pre-ruling version. Tests: test_featB36_lateopen (2 tests) do not cover
  i = 0 on an FD2 axis.

## NOTES

### synth36.py
- N1 synth36.py:668-676 `class_means`: `np.sum(...) / sw` with sw = 0 when a class has no row (only on a tiny
  `--n-oof`): numpy returns nan with a warning, not an error; EVs become nan and `simulate_day` (688) trades
  nothing, silently. Never reached at 796 dates. Fix: raise when `sw == 0`. Test: none.
- N2 synth36.py:807-810: the `_day` json writes `fronts: {"ZL": ...}` only and `segment: None`; INTERFACE36 3.1
  asks for ZS/ZM bar-id lists and a segment. The engine reads only `sigma_zl` from it (and ran), so no effect.
- N3 synth36.py:459 `F10_1 = z / sqrt(2/pi)`: the planted feature observes the latent z without measurement
  noise (ProofCoder-4, declared; E.33 did the same). The model can therefore reach the oracle, so the planted
  proof's power is an upper bound for a real OFI signal of the same oracle Sharpe. Design, not a bug.
- N4 synth36.py:592-593 sets `mid_move` NaN on excluded dates; labB36.mid_move (340-349) fills every grid minute
  (test_rule4_excluded_date_every_flag_false_mid_move_kept). Reported-only column (P6.2); the engine ignores it.

### bookB36.py
- N5 bookB36.py:309 `nc = bad | ~hasa0 | ~hasb0`: a set is not computable for BOTH sweep tests when EITHER side's
  pre-trade touch is undefined (R-B3-F4 says "a side whose pre-trade touch is undefined"). Set-level reading; A
  agrees (B3 r3, B4 r4 at 0), so both read it this way. Conservative (more invalid windows); no fix proposed.
- N6 bookB36.py:326, 346, 403: "within 100 ms" read as <= 100 ms (closed) in `_latest_before`, `_dependency_times`
  and the refill match. Consistent in all three places and with A.
- N7 bookB36.py:150-215 `batch_removals` pairs consecutive records without checking instrument_id ("front
  records", F10.9). Safe only because dropsB36 rule 3 is applied per stream day and dayB36.py:184-185 raises if
  any record of another id reaches the stream. Keep that raise.

### dayB36.py / featB36.py
- N8 F10.8 at closed rows: qibar_ok = 68 of 68 at marks 211..278 (the 300 one-second marks on the open axis end
  at the close), so F10.8 (and every window feature: F10.1-F10.6, F10.9-F10.12, C.5, L1.7) at rows 211..262 of
  an early-close date is a copy of the 12:05 value. These rows are on excluded dates (no search row), so no
  effect on P8; FD2 lists such cells. R-S5-A4 named only C.3, C.4, F10.7; the lead may want F10.8 with them.
- N9 featB36.py:140-144 `Table.put` masks a non-finite value as invalid (value 0, flag 0) silently. No current
  path produces one (`_div` guards zero denominators, `log(sig)` needs sig > 0), but a future NaN would vanish
  into "invalid" without a count. Fix: count non-finite values per column into `stats`.
- N10 featB36.py:175-178: C.7 without a definition record (`expiration < 0`) is left at 0 with `ok` False, but
  the C family has no flag, so a 0 reads as "expires today". `definition_found` is counted per date
  (dayB36.py:165). No real date lacks one (B3 0 diffs); a run-time count of `definition_found == False` dates
  belongs in the build report.
- N11 barsB36.py:40-41 drops zero-volume bars as unusable (FeatureCoder2-5). Under rule B's literal text the
  latest bar stamped <= t - 1 min is usable whatever its volume and only the stale test reads volume > 0. The
  two readings differ only when a zero-volume bar is stamped t - 1 and a positive one t - 2 (B uses the t - 2
  close; the t - 1 zero-volume bar's close would normally equal it). Counted (`bars_zero_volume`).
- N12 calB36.py:165-178 `monday_or_after_closure` walks back at most 10 calendar days and returns False beyond
  that; no closure in the universe is that long. Test: test_release_flags_and_monday_closure_flags.
- N13 build_featB36.py:290-291: on a deadline or memory stop the run prints UNFINISHED and exits 0 (no DONE
  marker exists; the manifest records `missing_dayraws`). A caller that checks the exit code would miss it.
- N14 labB36_book.py:88-92: out-of-order ts_recv is stably sorted and counted (`ts_recv_decreases_sorted`)
  rather than refused; data36.load_zl_raw delivers ts_recv order and build_labB36 raises on none of it. Prefer a
  raise, or a stop when the count is non-zero (LT4: ts_recv order is the clock).
- N15 (positive; the report R-S9-7's last sentence asks for) barsB36.py:40-41 keeps only bars stamped in open
  time, and `strict_wall` (86-95) needs the bar stamped exactly m - 1 min, so no closed minute enters the
  sigma_ZS or sigma_ZM pools: counts sg_zs_ok = sg_zm_ok = 0 at marks 211..278 on all 4 early-close dates. The
  12:05 bar itself is dropped (`interval_of` is lo <= u < hi), so the last interval entering those pools on an
  early-close date is (12:04, 12:05].

## Checked and found correct (beyond the first pass)

synth36.py
- Latent path (300-313): per-minute variance 1/60 + 1/60 + 58/60 = 1 and drift beta z_j over (A_j, A_{j+1}];
  `xa` uses `cumsum(total[:, :-1])`, so X(A_j) depends on z only up to j - 1 and the features at A_j on z_j
  (459): no look-ahead; tests test_plant_drift_uses_only_the_current_z, test_no_look_ahead_within_a_date.
- Oracle (604-665): `drift_moments` c = (59/60, 1, ..., 1, 1/60) is exactly the share of each minute's drift
  inside the window B_i -> B_{i+h}; `vz` = (1 - phi^2) sum_k a_k^2 is the AR(1) innovation variance of that sum;
  v = sigma_D^2 h + vz (706) matches the diffusion over h minutes. `fh_class_probs_by_entry`: I re-derived the
  thresholds from `touch` (168-170): odd s_e gives ask_e - n = m_e + 1, bid_e - n = -m_e; even gives m_e + U,
  U - m_e with U = 1{u >= 1/2}; y = +1 iff bid_x >= ask_e + 1 (0 < f < 1, integer prices) iff Delta >= k_up - u
  with k_up = (ask_e - n) + 1 + m_x - 0.5 [s_x even]; the -1 case symmetric; the code's `a_e + 1 + mx - even` and
  `b_e - 1 - mx + even` are these. The Monte-Carlo test (test_synth36.py:365-385) draws X uniform on [0, 1000),
  Delta ~ N(m, v), spreads through the keep chain and evaluates the label through `touch` itself, so it is not
  circular. Exit spread independent of entry spread: A-spreads are i.i.d. across minutes (157-163).
- Null carries no signal: under beta = 0 X is a martingale, every non-path column is independent noise, and
  the only label-relevant state the features see is the spread, which is sign-symmetric; E[N_long | state] =
  -(s_e + E s_x)/2 - f < 0, so no state has positive EV under either side (test_oracle_is_flat_under_the_null).
- P3.5 tie (688): `el > max(es, 0)` / `es > max(el, 0)`, exact tie -> no trade, as E.32 P3.5. P3.8 (695): next
  decision at the first grid minute >= exit fill; X_D = 0 on excluded dates (721-725, E.32 P3.8 last line).
- P3.7 (503-528): FH span covers h intervals (rem = L = 1 s, not > 1 s); TB span [t, t + k + 2L] covers k + 1;
  labB36.n_intervals (353-361) gives the same (ceil((end - t - 1 s)/60 s)); test_weights_match_lab36.
- TB (553-574): barrier checked at B_{i+1..i+h} = (t + L, t + L + h] on 2 x mid integers, exit fill at C_{i+k}
  = tau + L, m0 = M(B_i) = M as of the entry fill; y as E.32 P3.4; rule 3 on the possible span t + L + h for
  both label types (579), as E.32 P3.6 first paragraph.
- Prefix property (159, 287-296, 330-334, 413, 460, 465, 469-475): every stream is drawn at 816 dates and sliced,
  so `--n-oof` runs are prefixes (test_reduced_calendar_is_a_prefix). Trailing quantities (255-262, 416-417,
  478-480, 371-372) use dates d - 20..d - 1 or d - 10..d - 1 only.
- Calibration (864-903): common random numbers across beta (same seed, same `streams`), bisection to 5e-4,
  independent check seeds 80001-80060; neither range meets 1-20 or 101-120 (test_calibration_seeds_are_never_
  proof_seeds).

bookB36.py
- `build_stream` (93-123): batch index = number of F_LAST records strictly before the record, so an F_LAST
  record closes its own batch; `bad_count` per complete batch; `next_last` by searchsorted.
- `ofi_terms` (127-146): e_n exactly the F10.1 formula over consecutive updates; a pair with a one-sided or bad
  state is 0 and counted; the first update of an open interval is excluded by dayB36.py:282-285 (u_int equal and
  >= 0), as E33:R-B3-FD3a (d).
- `batch_removals` (150-215): D_b(p) as the protocol (same price lower size; price fell -> whole previous size);
  T_b(p) with side A or N on the bid, B or N on the ask; fills attributed first per (batch, price) group with no
  carry; the state before b is the previous batch's F_LAST record; R-B3-F3 flags the batch; pairs across open
  intervals skipped and counted (FeatureCoder2-13). Tests: test_bookB36_f10 (3 removal tests), test_rulings_b3.
- `sweeps` (241-315): maximal runs of equal ts_event over all records, the set's T records inside one run; test
  point = F_LAST at or after the last T; before-state = the record before the first T; bad anywhere in
  [batch(prev), batch(end)] -> nc (R-S5-A1); closing record = first record after the run, in the same open
  interval, else not counted (R-S5-A3 (v)); count time max(ts(end), ts(close)) (R-S5-A3 (ii)).
- `refills` (354-433): match = latest computable sweep at p on side X with end < i within 100 ms (composite key
  rank*big + index; the latest has the largest ts, so if it fails the window none passes); `makes` on the raw
  record's book; nc exactly R-B3-F4's two clauses; count time = max(own batch end, c_S of every set within 100 ms
  before) via a range maximum (R-S5-A3 (iii)); NEVER -> never counted (FixCoderB2-1).
- `qi1s` (519-601): most recent change at or before the as-of state (`lastc[kk]`), zero iff within (q - 1 s, q]
  and an improvement; t_c = max(q - 1 s, ts(c)); the set starts at c itself when ts(c) >= q - 1 s (R-S3-E06,
  including the equality case); undefined-after-bad counts as a change from undefined (R-S8-1 (ii)); no closed-
  time or other-id state from the state as of q - 1 s to q (FeatureCoder2-8/-14); M_ZL defined at q and at
  every state of both sets (R-S3-E08, R-S5-B2, FixCoderB2-3); den > 0. `RangeMin.query` level arithmetic exact.
- `AsOfStates.mid2` (502-511): both sides, bid < ask, not bad, D's front.

dayB36.py / barsB36.py / calB36.py / dropsB36.py
- Windows half-open on the left (OpenSums.at, 81-86); open-axis positions with the pause and close skipped and
  the junction mapped to the earlier interval's end (calB36.Axis, 188-256; test_axis_junction_maps_to_07_45...).
- Rule B (barsB36 51-62): latest bar stamped <= t - 1 min; stale iff stamped < t - 2 min; `at_pos` chooses on
  the axis and tests staleness on the wall (R-S3-E02); `strict_wall` for sigma needs the bar stamped m - 1 min.
- `_lam60` (341-366): trade-bearing intervals with a defined mid change among the 60 ending at t (array
  positions j - 59..j), >= 30, den != 0, coverage at L_{j-60}; slope / (2 ZL_TICK) converts 2 x mid 1e-9 units
  to ticks; int64 sums cannot overflow at ZL's sizes.
- `stream_days` (117-128): the previous date joins only when the 125-minute look-back reaches before D's window
  start and both fronts agree (G2, LT11); `cover_pos` invalidates windows reaching before the loaded records
  (test_featB36_lateopen, 2 tests). 2020-12-01: no previous date, cover_pos = -1, the overnight session of D
  covers every look-back (LT10).
- Drops (dropsB36 23-47; labB36_book 42-70): the three P1.2 rules, "above 86,400 s" strict, uint64 undefined
  ts_event read as -1 and dropped, counts per rule and overlaps; two independent parsers of the release files
  (calB36 DictReader by name, labB36_cal csv.reader by position) both assert the P3.6 rule-3 counts.

featB36.py
- 20 C = 110 mid2 + 44 M - 20 S is 20 x (11 O + 2.2 M - S) with O = mid2/2; `_zc` is (C(t) - mean)/sd over
  j = 1..w population statistics on exact integer differences (test_zc30_zc120_at_10_00_by_hand); L1.4, L1.6,
  L1.8 from the clipped L1.1 then clipped (G4; test_g4_clipping_of_l11_and_l14); L1.5's 20x scaling cancels;
  L1.3 centred lstsq with intercept, >= 3 dates in D's segment among the 10 before D, rank 3, sd_e > 0, e_L / sd_e
  unit-free; L2.7-L2.9 invalid when L1.3 is; family flags = all features of the family valid (G3).

labB36.py
- E.32 P3.2 fallbacks (385-474): entry at the first later valid update strictly before the planned exit (FH
  t + h, TB t + L + h), timed at that update; exit fallback before 13:20:00 strict, else the limit mark (LL for a
  long, HL for a short) or the last valid touch, timed 13:20:00 (E33:L07); TB m0 at the fill update, entry not
  made if M undefined there (both flags kept, test_tb_fallback_then_mid_undefined_carries_both_flags).
- Rules (225-267): r5 limit band in exact integers (50 s2 >= 99 HL - LL or 50 s2 <= 101 LL + HL); rule 5 row
  part over the closed span [t, possible end] with the TB possible end t + 2L + h (E33:R-L10 (d)); release
  windows closed at both ends; rule 2 `end > 13:13:00`.
- TB first passage over update indices (k1, kend], undefined mids never trigger, both barriers at one update
  stops the build, same-ts opposite touches counted (E33:L09).
- `check_invariants` (537-555) enforces INTERFACE36 3.2's invariant on every table; lt2_labB36 rechecks rows
  and entries by a different method (bisect, Fraction) on every real date (test_lt2_catches_an_injected_violation).

## Edge cases (brief item 3), by function

| Case | What the code does |
|---|---|
| Early close (12:05) | dayB36: marks 211..278 map to pos(12:05); as-of book valid there (B1, S1, N8); C.3/C.4/F10.7 invalid (R-S5-A4); bars dropped after 12:04 (N15); the date is P1.4-excluded so labB36 writes every flag false and build_labB36 skips no file. synth36: cal36.excluded -> entry_ok false, X_D = 0 |
| Late open / closed minutes before 08:35 | dayB36.stream_days joins the previous date inside the segment; windows before cover_pos invalid (FeatureCoder2-15); qi1s invalid in the first second after an open (FeatureCoder2-8); OFI has no term for the first update of an interval |
| First dates of the store | calB36.previous_trade_dates from the 816 list only (LT10); featB36 sigma/references empty unless 20 history dates (C.5, C.6, L2, F10.1-3, F10.10-12 invalid; flags 0); fit_l13 None with < 3 dates; build_featB36 hist20 = [] when fewer than 20; synth36 trailing_sigma NaN on burn-in, TB asserts sigma > 0 (OOF only) |
| Look-backs across dates / segments | featB36._sample_ok: lattice sample's trade date must be in D's segment and the ZS/ZM bar id must equal t's (LT11); labels never cross dates; synth36 has no cross-date window (PRE = 120 minutes inside each date) |
| Empty batches / no records | bookB36.build_stream handles n = 0 (counts 0); sweeps/refills/qi1s return empty/invalid; labB36: no updates -> every minute removed by book_t, simulate_side returns before its bv.n == 0 raise; synth36.uniqueness returns an empty array |
| Ties at one ts_recv | labB36.asof takes the last update (E33:L13); first_passage first in record order, opposite touch counted; bookB36.AsOfStates.every_update keeps all for F10.7 (R-B3-F1); synth36 has no ties |
| NaN / zero denominators | featB36._div -> invalid; sd = 0 -> invalid (G3); F10.4-6 B + S = 0 invalid; references 0 or None -> family invalid; synth36: finite check raises (488-490), rolling_z sd <= 1e-12 -> 0, window_sum of positive vol never 0; N1 is the one silent case |
| A side going empty | labB36: rule 5 row part removes the row; simulation uses the P3.2 fallback chain; bookB36: one-sided pairs 0 and counted / batches nc; qi1s invalid; AsOfStates.mid2 undefined; synth36 never (both sides always exist) |
| Contract roll | dropsB36 rule 3 drops non-front records per stream day; dayB36 refuses a two-front stream (184-185) and never joins a previous date with another front; calB36.exclusions excludes the roll date and the next (P1.4 i); segment_keys breaks on any id change (G2); labB36_cal.limits reads the front's last definition <= 08:30 |

## Coverage: every function or class of the modules, read or not read

All read. Line numbers from `grep -nE '^\s*(def|class) '` on the files as on disk.

synth36.py (55): kind_of_seed 114, beta_of 123, spread_pmf 134, keep_prob 139, _categorical 151, draw_spreads 157,
touch 166, Calendar 175 (n_oof 187), load_calendar 192, streams 223, ar1 230, window_sum 241, log_sigma_mean 249,
trailing_sigma 255, Path_ 267, mid_a 276, with_sigma 280, make_path 285, build_path 300, Leaders 318, make_leaders
326, _clip 341, rolling_z 345, l13_fits 359, rolling_slope 384 (ws 386), make_features 395, release_hit 495,
interval_bounds 503, uniqueness 515, make_labels 531, drift_moments 604, _gint 615, _avg_cdf 621,
fh_class_probs_by_entry 627, entry_spread_weights 652, fh_class_probs 658, class_means 668, simulate_day 679,
oracle_ev 699, oracle_fh 716, SeedData 735, generate 746, generator_sha256 760, _sha12 764, _write_parquet 768,
_write_json 776, _f 782, write_seed 786, generator_constants 849, oracle_sharpe 864, mean_oracle 872, calibrate 877,
main 907: all read.

bookB36.py (27): ZLStream 33 (u_ts 58, u_iid 62, u_two_sided 66, u_good 70, u_valid 74, u_mid2 80), _has 89,
build_stream 93, ofi_terms 127, batch_removals 150, Sweeps 220, _ceil_min 235, sweeps 241, _latest_before 319,
_dependency_times 332, refills 354, RangeMin 437 (__init__ 440, query 449), AsOfStates 467 (of 482, every_update
491, index 498, mid2 502), _last_true_index 514, qi1s 519: all read.

dayB36.py (18): DayInputs 54, OpenSums 70 (__init__ 73, at 81), Defs 90 (__init__ 93, last_before 105),
stream_days 117, load_inputs 131, compute_day 171, open_wall_minute 204, _instant 216, _lattice 237, _f10 260,
_lam60 341, _volumes 369, save_raw 383, load_raw 394: all read.

labB36.py (29): LabelStop 67, ct_ns 71, Updates 79 (__post_init__ 92), DayContext 102, BookView 117, _next_true
136, _prev_true 145, view 151, asof 168, _take 175, grid 184, tb_two_b 191, possible_end 200, release_hit 207,
near_limit 216, rule_masks 225, combine 270, fh_labels 278, first_passage 292, tb_labels 317, mid_move 340,
n_intervals 353, uniqueness 364, simulate_side 385, label_table 478, check_invariants 537, exclusion_counts 558
(first_fail 565): all read.

calB36.py (38): ct_ns 73, day_bounds 79, trade_date_of_ns 84, trade_dates_of_ns 90, grid_ns 103, grains 110,
trade_dates 115, burn_in 127, oof_dates 131, date_index 136, previous_trade_dates 140, previous_trade_date 147,
calendar_trade_dates_between 152, monday_or_after_closure 165, jja 181, Axis 188 (of 201, for_dates 211, total 216,
interval_of 219, is_open 227, pos 230, wall 238, day_of_pos 247), _guard 260, _sha256 265, zl_mappings 274,
zl_front 289, exclusions 295, excluded 311, _valid_day 316, parse_release_rows 325, releases_table 358, releases
371, release_clear 376, segment_keys 386, dump_json 405, utc_iso 411: all read.

featB36.py (19): _pstd 45, sigma_zl 49, sigma_bar 63, references 79, fit_l13 102, Table 135 (__init__ 136, put
140), _clip 147, _div 151, family_c 159, _f09_inputs 187, _sample_ok 205, _zc 218, family_f09c 231, family_f09p
266, family_f10 286, day_stats 309, features 314: all read.

labB36_cal.py (19): pipeline_module 76, guard 86, guard_name 99, data36 104, calendar 116, trade_dates 121,
burn_in_dates 129, oof_dates 133, b3_dates 140, zl_mappings 154, zl_front 167, exclusions 172, _release_text 191,
releases 201, _text 253, definitions 262, _outright_rows 271, zl_tick 280, limits 308: all read.

build_labB36.py (13): available_mb 55, memory_guard 62, _nice 68, code_manifest 77, write_parquet 86, write_json
96, _feature_day_dirs 104, sigma_for 115, _done 144, date_task 154, parse_dates 221, _aitrader_window 229, main
234: all read.

build_featB36.py (14): code_sha 57, available_mb 66, parse_dates 73, segment_table 85, _defs 109, _init_worker
118, build_one 125, cut_applies 135, raw_path 140, ensure_raws 146, load_raw 187, write_parquet 193, build_target
208, main 240: all read.

report_labB36.py (4): load 31, summarise 35, timing_md 103, main 115: all read.
labB36_book.py (5): _require_fields 36, drop_records 42 (c 59), _side_present 73, book_updates 78: all read.
barsB36.py (9): Bars 26 (of 35, _rule_b 51, at_wall 64, at_pos 68, strict_wall 86, ids_uniform 97, volume_before
110), sigma_changes 119: all read.
lt2_labB36.py (4): _mid_defined 26, _near_limit 31, _release 38, lt2_violations 42: all read.
dropsB36.py (2): drop_masks 23, drop_records 37: all read.

Branches no test runs (from the test names and the code): dayB36.load_inputs and its three raises (tick, foreign
id, off-lattice marks) and save_raw/load_raw (real-data path only); bookB36.RangeMin.query's empty-range
ValueError; bookB36.batch_removals with rec_interval None (never called so by dayB36); synth36.class_means with an
empty class (N1), synth36.calibrate (reproduced by test_calibration_reproduces_with_this_code at reduced draws
only), synth36.main; build_featB36.ensure_raws' pool branch and deadline/memory stops; build_labB36's
ProcessPoolExecutor error path; labB36_cal.guard's guard33 fallback (guard36 exists); featB36.Table.put's
non-finite mask (N9); featB36.family_c's missing-definition branch (N10); calB36.monday_or_after_closure's
10-day limit (N12); labB36_book's out-of-order sort (test_out_of_order_ts_recv_sorted_stably_and_counted covers
it); the early-close history case of B1/S1 (no test).
