# FeatureCoder2 readings (Stage E.36 B2, Coder-B features; implementation B)

Worker: FeatureCoder2-OpusMax (re-spawned 2026-10-29 19:01 PDT after the first worker was cut at 17:26:41 PDT).
Code: reports/stage_e36_briefs/work/implB/{calB36,dropsB36,bookB36,barsB36,dayB36,featB36,build_featB36}.py.
Binding: protocol v1.1 (reports/stage_e34_zl_protocol_v1.1.md, "P"), E.32 text through P0.4, E.33 lead readings
(INTERFACE36 section 0; cited `E33:<id>`), RULES36, INTERFACE36. Each entry: the protocol line, the readings
considered, the choice, why it is the conservative one. IDs FeatureCoder2-1..15 were set by the first worker in
code (# READING marks); the re-spawned worker verified each against the protocol and kept or completed them.
"Conservative" here means: no imputation, no look-ahead, and invalid (G3) rather than a guessed value.

## A. Clock, axis, bars (P0.3, INTERFACE36 2)

FeatureCoder2-1 (rule B, the usable bar). P0.3: "[quote removed: 42 words]"
INTERFACE36 2: "[quote removed: 17 words]". Readings: (a) only the bar
stamped exactly t - 1 min; (b) the latest bar stamped <= t - 1 min, stale when it is older than t - 2 min. Chosen:
(b), INTERFACE36's text (the two sentences of P0.3 only make sense together under (b)). Code: barsB36.Bars._rule_b.
Why conservative: never uses a bar newer than t - 1 min; a missing t - 1 bar falls back at most one minute.

FeatureCoder2-2 (instants versus window points; E33:F31). The decision instant t, sigma's marks and the L1.3 fit
samples read the book "as of" the wall minute and rule B on the wall clock; window sample points t - j min are
positions on the open-time axis mapped to wall time by E33:F01 (the 07:45/08:30 junction maps to 07:45:00).
Code: dayB36._instant, dayB36._lattice. Same as E.33's ruling; for every grid t (08:35-12:57, day session) the two
clocks give the same bar.

FeatureCoder2-3 (rule B at window sample points; staleness at sample points). P0.3 defines rule B at "decision
time t"; P4 G3: "[quote removed: 19 words]" Readings for a
sample point u = t - j min: (a) rule B on the wall clock at wall(u); (b) rule B on the open-time axis (the latest
bar with axis position <= P(u) - 1 min, stale when older than P(u) - 2 min); and (c) staleness checked only at t,
or (d) also at every sample point. Chosen: (b) and (d). Code: barsB36.Bars.at_pos; dayB36._lattice (lat_zs_ok,
lat_zm_ok); featB36._sample_ok. Why: (b) follows E33:F31 ("windows and their sample points use the mapped
mark"; the pause is skipped time, so the bar 07:44 is one open minute before 08:30); (d) follows E33:F05 (every
sample point of a window must be defined): a stale root at u leaves S(u) or M(u) undefined rather than filled
with an older close (P0.3's own bar rule for sigma says "skipped, not filled"). Measured effect on the 20 B3
dates (5,260 rows; diagnostic recompute with staleness checked at t only, counts only, run between the progress lines of 19:37:07 and 19:39:06 PDT): reading (c)
would make valid L1.2 on 784 more rows, L1.1 21, L1.4 26, L1.6 21, L1.8 21, L1.5 1, L2.5 1, L2.6 1, L2.8 1,
L2.9 1; it would invalidate none. These are all the F09 invalid rows of the B3 run except the one date without an
L1.3 fit ([removed]). They lie in the early rows, where the 120-minute look-back reaches thin overnight ZS/ZM
trading. This is the reading most likely to differ from Coder-A; the lead decides.

FeatureCoder2-4 (sigma_ZS, sigma_ZM). P0.3: "[quote removed: 32 words]". Chosen: at mark m the usable bar is exactly the bar stamped m - 1 min (no fall-back to an older
bar, which would fill the interval with a zero change), and both ends must carry the same instrument_id (a change
across two contracts is not a 1-minute change). Code: barsB36.Bars.strict_wall, featB36.sigma_bar. Why: the
text's "skipped, not filled"; the id condition never binds on the 816 dates (0 two-id bar dates, below).

FeatureCoder2-5 (bars used). Bars stamped in closed time and bars with volume 0 are dropped and counted
(barsB36.Bars.of). Counts over the 816 dates: 0 bars with volume 0; 3 bars stamped in closed time (ZS 1, ZL 2,
ZM 0; measured 2026-10-29 19:12 PDT). Why: a bar stamped in closed time covers a minute the open-time axis skips
(P0.3 window rule); excluding it is the E33:F33 rule ("no closed-time record enters a window") applied to bars.

FeatureCoder2-6 (segments, P4 G2). "[quote removed: 47 words]". Chosen: segment key = (ZL front from the Z3 symbology,
ZS bar ids of D, ZM bar ids of D); a date with two ids for a root, no ZS or ZM bars, or no ZL front starts its own
segment and the next date starts another (E33:D18 for the unknown front); numbered from 0 at 2020-12-01 over the
816 dates. Code: calB36.segment_keys, build_featB36.segment_table. Count: 54 segments; 0 dates with two bar ids
for ZL, ZS or ZM (measured 19:12 PDT), so the two-id branch never fires.

FeatureCoder2-28 (look-ahead in "two ids on D"). Whether D's bars carry two ids is known only at the end of D, so a
date-level segment break would use bars after t. Chosen: keep the protocol's date-level rule (no change: the
protocol defines it), report that it never fires (0 dates), and under LT1 compute D's ids from the truncated bars
(build_featB36.segment_table with cutoff), so LT1 would expose any effect. Flagged for the lead.

FeatureCoder2-15 (stream days and coverage). INTERFACE36 3.1 and E33:F30 (B-LATE-1): on scheduled late opens the
window reaches the previous trade date's day session. Chosen: the previous trade date's records join D's stream
only when the 125-minute look-back from 08:35 reaches before D's ts_recv window AND both dates have the same ZL
front (else a window over the two ids is invalid anyway, P4 G2 and "An F10 window spanning two ZL instrument ids is
invalid"); any window or sample that reaches before the first loaded ts_recv window is invalid (no partial
window). Code: dayB36.stream_days, cover_pos checks. Why: never sums a window with a missing part.

FeatureCoder2-29 (record drops on the stream). P1.2's rule 3 drops records "whose instrument_id is not D's ZL
front"; for a previous date in the stream its own front is used (equal to D's by FeatureCoder2-15). dayB36 asserts
that every record of the stream carries D's front.

## B. Book and F10 (P0.3, P4 F10)

FeatureCoder2-7 [OVERRULED for F10.7 and F10.8 by R-B3-F1, lead 20:12 PDT: every F_LAST update is a state;
as-of lookups of mids are unchanged] (as-of states; after E33:R-L11). "as of u is the last good-or-bad book update with ts_recv <= u";
F10.7 "the book states with ts_recv in [t_c, t]". Chosen: the as-of function on the program clock: the last update
at each distinct ts_recv (an update followed by another at the same ts_recv is never the state as of any instant).
Code: bookB36.AsOfStates. Used for every as-of lookup and for F10.7's min and change detection. OFI and F10.9 use
every update and every record (their texts say "consecutive ... updates" and "every consecutive pair of front
records").

FeatureCoder2-14 (instrument id of a state). A book state whose record carries another instrument_id than D's front
is not D's book: the mid is undefined and QI1s is invalid. Code: AsOfStates.mid2(front), qi1s(front). Never fires
on the stream (FeatureCoder2-29 assert); kept as a guard.

FeatureCoder2-16 [OVERRULED by R-B3-F3, lead 20:12 PDT: a one-sided or bad pair is not computable, counted, and
every window holding one is invalid (E33:R-B3-FD3b inherited)] (OFI pairs; the ZL text governs over E33:R-B3-FD3b). P4 F10.1-F10.3 verbatim: "[quote removed: 18 words]"; "no term for the first
update of an open interval" (= E33:R-B3-FD3a (d)). Chosen: as written: such a pair adds 0 (counted in
f10_counts.ofi_pairs_zero) and the window stays valid; the first update of each open interval (predecessor in
closed time or another interval) has no term; updates in closed time are in no window. E.33's FD3b (window
invalid) is superseded because the ZL protocol states the rule in full (INTERFACE36 0 (a)). Code: dayB36._f10.

FeatureCoder2-8 [STANDS: R-B3-F2, lead 20:12 PDT] (QI1s validity). F10.7 gives the formula and "invalid if qb~ + qa~ = 0". Chosen: also invalid
when the state as of t is not two-sided, when no state exists as of t - 1 s, or when any state from the one as of
t - 1 s to the one as of t is bad, in closed time, or of another id. Code: bookB36.qi1s. Why: the seasoned
minimum over a bad or skipped-time state is not a displayed size of the open book.

FeatureCoder2-23 (QI1s clocks). The 1.000 s seasoning runs on the wall clock at the instant; F10.8's 300 marks
t - 299 s .. t are positions on the open-time axis mapped to wall time (P4: "on the open-time axis").

FeatureCoder2-9 [OVERRULED by R-B3-F3: such a pair, like every one-sided or bad pair of F10.9, is not computable and
every CR5 window holding its batch is invalid] (F10.9, bad state before a batch). "A pair with a one-sided state, or inside a bad batch,
contributes 0". Chosen: also the pair whose earlier record is a bad update's state (the book is undefined from a
bad update to the next good one, P0.3). Code: bookB36.batch_removals.

FeatureCoder2-13 (skipped time in F10.9 and F10.10; after E33:R-B3-FD3a). F10.9's pairs run "from the state before
b"; F10.10 compares with "the ask_1 as of the record before the set's first T". For the first batch or trade set
after the 07:45-08:30 pause (or any skipped interval) that earlier state is a pre-open state. Readings: (a) use it;
(b) the pair contributes 0 / the set is not evaluated (counted). Chosen: (b) for every pair whose two records are
not in one open interval and every set whose before-record and batch end are not in one open interval. Why: the
change from a pre-open (possibly crossed) state is order flow of skipped time and the opening uncross, which
FD3a keeps out of OFI windows; (b) carries no skipped-time information into a window. Count on 2021-08-04: 36
pairs and 2 sets.

FeatureCoder2-10, -11, -12, -24 [-11 and -12 OVERRULED by R-B3-F4, lead 20:13 PDT: a test that needs a bad state
(before the set or at the batch end) or a side whose pre-trade touch is undefined is not computable, counted, and
every SW15 window holding it invalid; -10 and -24 stand] (F10.10 sweeps). Set = the T records of a maximal run of consecutive records sharing
one ts_event (E33:F10, "a maximal run"); its batch end = the F_LAST record at or after its last T (-10); a sweep
needs the touch on that side before the set (-11: "emptied" a level that existed); a set whose batch-end update
or before-state update is bad is not evaluated, counted (-12); the sweep is counted at its batch end's ts_recv
(P1.2, G1). Code: bookB36.sweeps.

FeatureCoder2-25 [the bad-batch clause OVERRULED by R-B3-F4: refills follow F10.10's rule; see -32, -33] (F10.11 refills). "[quote removed: 36 words]". Chosen: the A record
comes after the set's batch-end record in the stream; 0 <= ts_recv(A) - ts_recv(batch end) <= 100 ms (closed);
the most recent such sweep at p on side X; "makes p the touch again" = p is the touch after the record and was
not just before it; counted at the ts_recv of the A record's own batch end (G1); an A record in a bad batch is
not counted (-12). Code: bookB36.refills.

FeatureCoder2-22 (F10.12). Intervals (L_{n-1}, L_n] on the one-minute lattice of the open-time axis; dM from the
mids as of the mapped interval ends, in ticks; trade-bearing = at least one T record of any side (E33:F12); an
interval with an undefined dM is excluded and not counted (E33:F13); exact integer sums, slope = (N Sxy - Sx Sy) /
(N Sxx - Sx^2); invalid with N < 30 or no variation in sv; the reference median over the valid slopes at the 279
marks of the 20 previous dates. Code: dayB36._lam60, featB36.references.

FeatureCoder2-21 (trailing references; E33:F16, F31). Mean (median for lam60) over the minute marks 08:35-13:13
(279 marks) of the 20 previous dates, pooled over the marks where the windowed statistic is defined; a mark in
closed time (after an early halt) reads its mapped window (copies included, as E33:F31 rules for windows); C.5's
Vbar is per mark, the mean over the dates where V(15) is defined. All 20 dates or the reference is undefined.

### B3 rulings applied (lead 20:12-20:13 PDT, reports/stage_e36_protocol_readings.md "B3 rulings"; code 055a6b743dcc)

R-B3-F1 (F10.7, F10.8). Code: bookB36.AsOfStates.every_update; qi1s's minimum runs from min(the state as of
t_c, the first state with ts_recv >= t_c) to the state as of t; change detection and the FeatureCoder2-8 checks run
over the same states (every update). dayB36._f10 passes every update to qi1s for F10.7 and F10.8.

R-B3-F3 (F10.1-F10.3, F10.9). Code: dayB36._f10 sets ofi_ok_k false when the window holds an included term whose
pair is one-sided or bad (ofi_zero_k > 0); bookB36.batch_removals(with_nc=True) flags a batch holding a one-sided or
bad pair (inside a bad batch, or starting from a bad update's state) and cr_ok is false when the 5-minute window holds
a flagged batch.

R-B3-F4 (F10.10, F10.11). Code: bookB36.sweeps keeps a not-computable set (bad before-state, bad batch end, or an
undefined pre-trade bid or ask) with nc = True and buy = sell = False; sw_ok is false when the 15-minute window holds
one (sw_nc15 > 0).

FeatureCoder2-32 (new; RF15 under R-B3-F4). "F10.11's refill depends on F10.10's emptied-level rule, so RF15
follows." Readings: (a) every RF15 window holding a not-computable sweep test is invalid (as SW15); (b) every RF15
window holding a not-computable refill test (-33) is invalid. Chosen: both (the union): rf_ok is false when the
window holds either. Why: (a) alone misses a refill test near the window start whose set lies just before it; (b)
alone keeps a window that holds the not-computable set itself; the union reports nothing either reading leaves
undecided.

FeatureCoder2-33 (new; the refill test). An A record's refill test is not computable when (i) it would read a bad
state (its batch, or the state before it, is bad) and a computable sweep emptying its price on its side, or a
not-computable set, lies within the 100 ms before it; or (ii) its states are good, it makes p the touch again,
no computable sweep at p matches, and a not-computable set lies within the 100 ms before it (that set may have
emptied p). Every other A record is decided: a refill (good states, makes p the touch, a computable sweep at p) or
not. Code: bookB36.refills(with_nc=True).

FeatureCoder2-34 (new; precedence). A pair or set excluded by FeatureCoder2-13 (its two records not in one open
interval) is not part of any window (as FD3a's first term), so it never makes a window invalid under R-B3-F3 or
R-B3-F4, even when the pre-open state is one-sided or bad.

Changed cells against ff998a905347 on the 20 B3 dates (5,260 rows x 43 columns): F10_8 110, every other column 0;
sigma_zl, sigma_zs, sigma_zm, l13, segment and fronts identical on 20 of 20. All 110 come from R-B3-F1's minimum: a
diagnostic recompute (counts only) gives 110 with every update in the minimum alone, and 110 with change detection
and validity over every update as well; each of the 112 differing QI1s marks has an earlier same-ts_recv update inside
[q - 1 s, q] (0 validity flips). R-B3-F3 and R-B3-F4 change no cell on these dates (no one-sided or bad pair or set
in open time). The ruling counted 70 A/B F10_8 cells for R-B3-F1; B now moves 110, so up to about 40 F10_8 cells may
still differ in the B3 re-run if Coder-A's every-update minimum differs in a detail (for the lead).

## C. F09 (P4 F09c, F09p)

FeatureCoder2-17 (gR_k validity). L2.7-L2.9: "b_S, b_M from L1.3's fit for D (invalid when L1.3 is invalid)".
Readings: (a) invalid when the fit is invalid for D; (b) invalid whenever L1.3 is invalid at the row. Chosen: (b)
(includes (a), sd_e = 0, and an undefined O(t), S(t) or M(t), which (a) would also need through dX_k).

FeatureCoder2-18 (composites from the clipped L1.1; the ZL text governs over E33:F03). G4 verbatim: "L1.4, L1.6
and L1.8 are computed from the clipped L1.1 and then clipped." Chosen: L1.4 = clip(clip(zC30(t)) -
clip(zC30(t - 5 min))), L1.6 = clip(clip(zC30) (1 - |oL30|)), L1.8 = clip(clip(zC30) vrelL15). zC30(t - 5 min)
is the z of the lattice sample t - 5 against its own 30 samples t - 6 .. t - 35.

FeatureCoder2-19 (L1.7). G2 lists "L1.1-L1.6, L1.8, L2.1-L2.9" for the segment rule, not L1.7 (E33:F34 for F1.5).
Chosen: no segment rule; invalid when the denominator is 0, when ZS or ZM is stale at t (G3), or when a root's
bars inside the 15-minute window carry two instrument_ids (LT11); ZL's own bar staleness is not a condition (G3
names ZS and ZM). A missing bar contributes 0 (P4 verbatim).

FeatureCoder2-20 [STANDS: R-B3-F5, lead 20:13 PDT] (segment rule scope). G2: "[quote removed: 24 words]". Chosen: every listed feature (L2.1-L2.6 included) is invalid
when a sample's trade date is outside D's segment, even if the boundary was caused by another root's front change
(literal "a segment boundary"), and also when a sample's bar carries another id than the bar at t (LT11).

FeatureCoder2-30 (crush and fit units). 20 C = 110 mid2_ZL + 44 M - 20 S in 1e-9 units (C = 11 O + 2.2 M - S,
O = mid2/2); z-scores from the exact integer differences C(t - j) - C(t); oL30 from exact integers x 20; the L1.3
fit in natural units (O cents/lb, S cents/bu, M USD/ton), centred lstsq with intercept, a = mean O - b_S mean S
- b_M mean M, sd_e = sqrt(SSR/n)/0.01 ticks; e_L(t)/sd_e computed in the centred form (O - mean O) - b_S (S -
mean S) - b_M (M - mean M) (algebraically identical to O - a - b_S S - b_M M, fewer rounding steps).

FeatureCoder2-31 (L1.3 samples). A sample is a wall mark 08:35-13:13 of a fit date with O valid, S and M usable and
not stale (rule B on the wall clock) and release-clear (closed window [R - 2, R + 30] min, E33:F18); dates = the
ones among the 10 previous trade dates inside D's segment that give at least one sample, at least 3 (E33:F17);
rank < 3 or residual SD 0 invalid (E33:F19).

## D. Context (P4 C)

FeatureCoder2-26 (C.7). Count of grains trade dates x with D < x <= E (E33:D12), E = the trade date (16:00 CT
rule) of the expiration of the front's last definition with ts_recv <= 08:30:00 CT on D (and <= the cutoff);
invalid without such a record or with an undefined expiration; the count stops at 60 (C.7 takes the min; this
only avoids walking the calendar to far expirations).

FeatureCoder2-27 (ticks). ZL's tick is read from the definitions and asserted equal to P0.3's 0.01 cents/lb
(10,000,000); data36.zl_definitions holds ZL records only, so ZS 0.25 cents/bu and ZM 0.10 USD/short ton are the
protocol's values (INTERFACE36 2: "never hard-code a different value").

C.3/C.4 invalid unless M_ZL(t) is defined (E33:F24); C.8 from the P3.6 rule-3 calendar parsed by calB36 (asserted
counts and the 2 NOPA rule dates); C.10 E33:D17 (Monday, or a weekday full closure strictly between the previous
grains trade date and D); C.1 = i/278 on every date (E33:F32).

## E. Run facts (20 B3 dates, code_sha12 ff998a905347 = 538af54ecda7 outputs; counts only)

- 20 targets, 319 day raws (20 + 299 history dates), 0 of the 20 excluded by P1.4; sigma_zl, sigma_zs, sigma_zm
  defined on 20 of 20; L1.3 fit on 19 of 20 ([removed]: fewer than 3 segment dates with samples); 54 segments.
- Invalid rows of 5,260: F10.7 104, L1.1 21, L1.2 784, L1.3 263, L1.4 26, L1.5 2, L1.6 22, L1.8 21, L2.5 1,
  L2.6 1, L2.7 263, L2.8 264, L2.9 264; every other feature 0.
- LT1 smoke: 2022-01-28 rebuilt with every input truncated at 10:15 CT (row 100): rows 0..100 identical to
  production (0 of 43 features differ). Unit test G1 (random synthetic stream, 6 instants) passes.

Since the B3 rulings (code 055a6b743dcc, run 3, 20:20:55-20:23:08 PDT): the same 20 dates and 319 day raws; only
F10_8 changed (110 cells); the invalid-row counts above are unchanged (no window was invalidated by R-B3-F3/F4).

## F. Items for the lead

1. FeatureCoder2-13 and -16 depart from E.33 readings because the ZL protocol states F10.1-F10.3 in full; -13 is
   new (no E.33 analogue for F10.9/F10.10 on MBP-1). Both likely differ from Coder-A only on the first minutes
   after 08:30 and around halts.
2. FeatureCoder2-28: the date-level two-id segment rule is not causal inside D; it never fires on the 816 dates.
3. FeatureCoder2-3 (d) (staleness at sample points) is stricter than G3's "at t"; 878 cells on the 20 B3 dates
   (section E, entry -3) hinge on it.
4. R-B3-F1 moves 110 F10_8 cells of B (all from the minimum; section B, "B3 rulings applied"); the ruling counted 70
   A/B cells, so some F10_8 cells may still differ in the B3 re-run.
5. FeatureCoder2-32/-33 (RF15 and the refill test under R-B3-F4) are B's reading of "RF15 follows"; no real-date
   cell depends on them.

## R-S3 fixes (FixCoderB, lead session 4, 2026-11-04; code 055a6b743dcc -> bce18c22a887)

Rulings applied (reports/stage_e36_protocol_readings.md "Ruling-sheet rulings"); every change is marked
`# READING R-S3-Exx` in code.

R-S3-E02 (overrules FeatureCoder2-3's axis clock for staleness; (d), staleness at t and at every sample point,
stands). Code: barsB36.Bars.at_pos(p, wall): the bar is still the latest at open-axis position <= p - 1 min (closed-
time bars are never kept, so this is the same bar the wall clock would choose at every lattice mark); it is stale
when stamped earlier than wall - 2 min, wall the sample's wall instant (calB36 Axis.wall, E33:F01). dayB36._lattice
passes the wall instants. Staleness at t (at_wall) is unchanged. Note (no new reading): by E33:F01 the junction
sample P(08:30) = P(07:45) has wall instant 07:45:00, so its 07:44 bar stays usable; the samples that change are
the first marks after a pause or the previous date's close (08:31 when the 08:30 bar is missing; 19:01 when the
19:00 bar is missing and the last bar is 13:19), where the axis test admitted a close 47 or 342 wall minutes old.

R-S3-E06. Code: bookB36.qi1s: when a side's last change c has ts_recv >= q - 1 s (so t_c is its time), the minimum
runs from c, in record order, to the state as of q; states before c that share its ts_recv are out. Otherwise the
set is unchanged (from min(the state as of q - 1 s, the first state with ts_recv >= q - 1 s); all at the current
price, since they follow c). Ask symmetric (same loop).

R-S3-E08. Code: bookB36.qi1s: valid only if M_ZL is defined as of q (both sides, bid_1 < ask_1, update not bad,
D's front); this replaces the two-sided test. FeatureCoder2-8's other checks (R-B3-F2) stay. F10.8 skips an invalid
mark (dayB36._f10 counts and averages valid marks only; unchanged code).

Tests: tests/test_rulings_s3.py, 9 hand cases (E02: the 08:31 mark after the pause with a missing 08:30 bar, the
19:01 mark after the previous date's 13:20 close, the day lattice flags; E06: old-price bid state, old-price ask
state, a change exactly at q - 1 s, rise and fall inside one ts_recv; E08: locked and crossed instants, F10.8
skipping 10 locked marks). All 9 fail on 055a6b743dcc (the two bars-level E02 cases by at_pos's new signature, and
the old at_pos gives usable = True at 08:31 and 19:01 in a scratch check; the other 7 by assertion, old values
stated in the comments). Updated: test_rulings_b3::test_f1_change_inside_one_ts_recv_sets_t_c (expected -0.5 ->
1/3; the case is E06's), test_calB36_bars::test_rule_b_wall_and_axis_and_strict_sigma_bar (at_pos call passes the
wall instants; values unchanged). implB tests: 134 passed (125 before + 9).

B3 build run 4 (2026-11-04 03:20-03:21:19 MST; `--dates b3`, one process, nice 10; 319 day raws + 20 targets,
rc 0, 66.05 s). Tree: /mnt/large-storage/market_data/PropExperiment/derived/e36/implB/features/bce18c22a887/.
Changed cells against 055a6b743dcc (5,260 rows x 46 columns): F10_8 40, every other column 0. Locations (date:
rows i): 2021-08-04: 11-15, 68-72, 82-89 (18); 2021-08-16: 22-26, 72-76, 248-252, 262 (16); 2022-03-25: 0 (1);
2022-05-12: 144-148 (5). All 40 come from E06: in the day raws qibar_n (valid marks) is equal on every row and only
qibar_sum moves. E08 flips no F10.7 instant and no F10.8 mark on these dates; E02 flips no lattice flag (lat_zs_ok,
lat_zm_ok equal over the whole lattice of the 20 dates), as the ruling expected. sigma_zl, sigma_zs, sigma_zm, l13,
segment and fronts equal on 20 of 20. The count equals the "up to about 40 F10_8 cells" left open after R-B3-F1;
whether A and B now agree is for B3 r3. Scratch (not inputs to anything): work/FixCoderB_scratch/
(compare_trees.py, attr_dayraw.py, diag_e08_scope.py, diag_e06_tie.py and their outputs).

FixCoderB-1 (new; E06 at the tie). R-S3-E06: "[quote removed: 22 words]"; F10.7: "t_c = max(t - 1.000 s, last change of bid_1)". When the last
change has ts_recv exactly q - 1 s, both arguments of the max are equal. Readings: (a) t_c is the change's time,
so the set starts at the change (old-price states at q - 1 s are out); (b) take the q - 1 s branch: every state
with ts_recv in [q - 1 s, q], old-price states included (R-B3-F1's set). Chosen: (a). Why: the ruling's condition
holds literally, and its reason (a size at the old price is not depth at bid_1(t)) applies the same way at the tie.
Code: bookB36.qi1s, `s.ts[c] >= q - SEASON_NS`. Effect on the 20 B3 dates: 0 F10.7 instants, 0 F10.8 marks
(diag_e06_tie). For the lead.

FixCoderB-2 (new; E08 scope). R-S3-E08: "QI1s is invalid unless M_ZL is defined at the instant". Readings: (a) the
instant only: a locked or crossed two-sided state earlier in the seasoning second (not bad, open time, D's id)
still enters the minimum; (b) also invalid when any state from the one as of q - 1 s to the one as of q is locked
or crossed. Chosen: (a), the ruling's words (the sheet's E08 describes A's test as made at the instant). (b) is the
stricter reading (RULES36 rule 8); the lead rules. Effect on the 20 B3 dates: (b) would change 0 of 5,156 valid
F10.7 instants and 0 of 1,546,190 valid F10.8 marks (diag_e08_scope). For the lead.

## R-S5 fixes (FixCoderB2) (lead session 5, 2026-11-04; code bce18c22a887 -> eee7b1119e28; completed by the lead, session 7)

Rulings applied (reports/stage_e36_protocol_readings.md "Fix-round rulings"); changes marked `# READING R-S5-xx`.

R-S5-A3 (changed). bookB36.sweeps: closing record = the record after the maximal run of the set's ts_event, in the
set's open interval; c_S = max(ts_recv of test point, ts_recv of closing record) (Sweeps.count_ts); a set with no
closing record is not counted (counts sets_no_closing) and invalidates nothing. dayB36._f10 puts sweep results
and not-computable flags in windows at c_S. bookB36.refills: a refill and a not-computable refill test are
counted at max(own batch end, c_S of every set, any side, price or result, whose test point lies within the 100 ms
before the A record).
R-S5-A1 (changed). sweeps: any bad batch from the batch holding the record before the first T to the test
point's batch makes the set not computable.
R-S5-A2 (met; pin test). Not-computable sets of either side, any price, already open the span; same open interval
and D's id hold by construction.
R-S5-A4 (changed). dayB36.open_wall_minute -> raw m_open; C.3, C.4 (featB36) and F10.7 (qi1s_ok) invalid where
m_open is false.
R-S5-B1 (met; pin test, ask side at the tie).
R-S5-B2 (changed). bookB36.qi1s: M_ZL defined at every state of the bid's and the ask's sets.

New sub-choices, for the lead (rule 8):
FixCoderB2-1 (A3 (iii) with (v)). A refill test that depends on a set with no closing record has no c_S to take.
Readings: (a) never counted; (b) drop that set from the max. Chosen (a). Why: (b) breaks G1 on a truncated stream
(a refill matching a closed sweep inside an open set's run is counted at the cutoff on the truncated stream and
after it on the full stream; tests/test_rulings_s5 RF15 truncation case). Such a set cannot be matched and opens
no span. Effect, 319 B3 day raws: 0 refills, 0 tests.
FixCoderB2-2 (A4). The early-close instant 12:05:00 (= the interval's end) counts as open, so the closed minutes
are 12:06-12:57 (52 per date, the ruling's 208). Stricter alternative: every instant outside [lo, hi), 53 per
date. Excluded dates only.
FixCoderB2-3 (B2). A side that is 0 by the increase/decrease rule is still checked over its set (from its last
change to the state as of t). Alternative: only the sides whose value is a minimum. Stricter one chosen. Effect on
20 B3 dates: 0 cells.
FixCoderB2-4 (A2 wording). "every refill test in that span ... is not computable": B keeps R-S3-E88's conditions
(a matched good-state refill stays a refill; a good-state test that does not make p the touch is "no").
Literal stricter reading: every A record in the span. 0 not-computable sets on the 319 day raws, so 0 effect.

Tests: tests/test_rulings_s5.py, 11 cases (9 fail on bce18c22a887 by assertion, 2 pins pass; includes the SW15
truncation test). Six existing tests updated (closing records added to 3 sweep cases; R-S5-B2 in
test_bookB36_f10 q = t + 1.6 s, test_rulings_s3 E08 q + 1.5 s and F10.8 290 -> 289; m_open in test_featB36_more).
implB tests: 145 passed. Scratch G1 property (8 random days, 3,648 checks): new 0 mismatches, old 2.
B3 run 5 (08:52:46-08:54:18 MST, rc 0): F10_10 5,207 of 5,260 cells (sbar15 moves by <= 1e-5 relative on all 20
dates; swb15 at 105 marks, sws15 at 90), every other column 0. Sets moved to a later mark 9,279 of 5,996,582
tested (FixCoderA: 9,216 of 5,971,792); 50 sets with no closing record.
Completed by the lead (session 7, 14:04:35 MST) from work/FixCoderB2_scratch/compare_bce1_vs_eee7.json and refs_diff.out: _day keys equal on the 20 dates: {'sigma_zl': 20, 'sigma_zs': 20, 'sigma_zm': 20, 'l13': 20, 'segment': 20, 'fronts': 20, 'refs': 0}; refs differ on 20 dates, keys ['sbar15'], largest relative change 7.54e-06; day files byte-equal 0 of 20 (differing keys ['code_sha12', 'f10_counts', 'refs']). Stream: tested 5,996,582, later mark 9,279, no closing record 50, not computable 0, multi-batch 51. Rulings on FixCoderB2-1 to -4: R-S7-1, R-S7-2, R-S7-4, R-S7-3 in reports/stage_e36_protocol_readings.md; no code change in B. Features code_sha eee7b1119e28 = the tree manifest; implB tests 145 passed (lead re-run, session 7).

## R-S8 fix (FixCoderB3) (lead session 8, 2026-11-04; code eee7b1119e28 -> d9190daf0083)

Ruling applied: R-S8-1 (i) and (ii), reports/stage_e36_protocol_readings.md "Session 8 rulings". bookB36.qi1s only: the bad term
of `clean` is gone, and change detection reads `hasd = has & ~s.bad` in place of `has`. Marked `# READING R-S8-1`. The
closed-time, other-id and no-state-as-of-q-1s terms are unchanged (pinned in tests/test_rulings_s8.py).

FixCoderB3-1 (a change into a bad update). Protocol F10.7, parenthetical as R-S7-2 quotes it: "a change from an undefined bid_1
counts as an increase". R-S8-1 (ii): "A bad update's bid_1 and ask_1 are undefined in change detection"; it names the first good
state after a bad update and is silent on the step from a good state into the bad update. Readings: (a) that step is itself a
change, from defined to undefined, neither an increase nor a decrease, as B already treats a side going empty; (b) it is skipped.
Chosen (a), the plain consequence of "undefined", with no separate code path. It cannot change a value: when that step is a side's
last change, the side is undefined at every state through the one as of q, so M_ZL is undefined at the instant and the mark is
invalid under either reading. Conservative: no value depends on the choice.

FixCoderB3-2 (sizes at a bad state). `rm = RangeMin(np.where(has, sz, 0))` still reads the raw qb_1 and qa_1 of a bad update, and
is not changed (the brief allows only (i) and (ii)). A set holding a bad state is invalid, so these sizes never reach a valid value.

FixCoderB3-3 (for the lead; a consequence, not a choice). After (ii) a bad state is a change on both sides, so each side's set
starts after it, unless that side stays undefined through the state as of q. So a bad state never lies in a set while the state as
of q is good. R-S5-B2's test still runs over the sets, but on bad states the instant test alone decides. The pin of brief item (d)
therefore has only instant-bad streams to test. Checked in FixCoderB3_scratch/run_s8_variants.py brute: 3,000 random streams with
bad, one-sided and locked states, 180,000 marks, 62,642 valid; removing the bad flag from the set-range test changes 0 marks. No
code was changed for this. One-sided and locked states in a set still invalidate through the set test as before (test_rulings_s5).

## R-S9 fix (FixCoderB4) (lead session 10, 2026-11-04; code d9190daf0083 -> a7a3cff0a685)

Rulings applied: R-S9-6, R-S9-7 (i), (ii), R-S9-8 with R-S9-11 (c), reports/stage_e36_protocol_readings.md 426-428, 432. R-S9-5 and
R-S9-9 change nothing in B (pinned). Edits, marked `# READING R-S9-x`: dayB36.py:223-226 (`_instant`), :265-283 (`_lag5_fc19`, new raw key
`lag5_fc19`), :194 (its call), :46 (constants); featB36.py:243-244 (L1.4). Tests: tests/test_rulings_s9.py.

FixCoderB4-1 (where R-S9-6's mask sits). R-S9-6: "[quote removed: 16 words]";
R-S9-7 (i): "a closed wall minute has no valid mid". Readings: (a) one mask in `_instant`, so sigma_zl, fit_l13, family_c and _f09_inputs
inherit it through m_ok (CodeRead_Rest B1's line); (b) a mask at each consumer (FD2Trace's K2 R3 row names only featB36.py:196). Chosen (a):
the ruling is about the mid itself, the four readers cannot drift apart, and (b) alone would leave sigma and the fit to R-S9-7's own edits.
One addition to B1's line: m_mid2 is also 0 where ok is false, the contract of AsOfStates.mid2, so no closed-time price is stored. m_spread
and m_depth read ok and become 0 at closed marks; C.3 and C.4 were already invalid with value 0 there, so no table value moves. R-S5-A4's
masks stay (featB36.py:165, dayB36.py:321). Conservative: nothing is computed from a closed-time state at a closed minute.

FixCoderB4-2 ("usable" in R-S3-FC19 at t - 5). FC19: "[quote removed: 25 words]". Readings: (a) a threshold: a bar stamped on D at or before u - 1 min, u the lagged instant; (b)
also not stale at u. Chosen (a), and (b) is the stricter one, so this departs from rule 8's default: the lead decides. Why: "before that"
names one moment on the date; G3 makes only a stale ZS or ZM invalidate, and those stay tested at every sample by _sample_ok, so (b) adds
only a ZL staleness test no line has; (b) could move rows i = 5..30 where ZL is quiet for over 2 minutes, outside R-S9-11 (c)'s "i = 0..4"
and FD2Trace's 13 cells.

FixCoderB4-3 ("carries the segment's ids"). ZL: the bar's id equals D's front, the segment's ZL id (P4 G2, calB36.segment_keys). ZS, ZM: no
explicit test, because it could never decide: a date whose root carries two ids starts its own segment, so the previous date's samples
already fail seg_ok; otherwise every bar on D carries the segment's id. Not checked on real data (the brief allows no real-date computation):
that the ZL.v.0 bars carry the P0.3 front on the 8 dates. If one does not, the rebuild's compare shows more than B's 13 + 30 cells.

FixCoderB4-4 (rows the test covers). Any row whose lagged window (the mark t - 5 and its 30 samples) holds a sample of another trade date:
i = 0..30 on the 8 single-interval dates, no row elsewhere. R-S9-11 (c) names i = 0..4; rows 5..30 can bite only if a root has no bar on D by
then, which FD2Trace s5_out reports does not occur. No row constant in the code. The junction sample counts as the previous date
(Axis.day_of_pos, R-S9-11 (b)). No value depends on this on the rows FD2Trace reports.

FixCoderB4-5 (the instant t - 5 at i = 0). The lattice's wall time there is the previous date's 13:20 (the junction), not D's 08:30. Both find
no bar on D. No value depends on the choice.

R-S9-7 (iii), consumers of a wall-minute book state in B (line numbers of a7a3cff0a685):
| file:line | uses | excludes closed minutes now? |
|---|---|---|
| dayB36.py:220-226 `_instant` | m_mid2, m_ok at the 279 wall marks | yes, the mask itself |
| dayB36.py:229-230 | m_spread, m_depth (C.3, C.4) | yes, through ok |
| featB36.py:57-58 `sigma_zl` | mid changes, intervals with both ends valid | yes: 278 -> 210 on an early-close date |
| featB36.py:110-114 `fit_l13` | O samples | yes: the closed sample leaves |
| featB36.py:164-167 `family_c` | C.3, C.4 | yes, m_ok and R-S5-A4's m_open |
| featB36.py:195-198 `_f09_inputs` | O(t), C(t) -> L1.1-L1.6, L1.8 (:234-257), L2.7-L2.9 (:280-283) | yes, through o_ok_t, c_ok_t and l13_ok |
| dayB36.py:320-321 F10.7 | QI1s at the wall marks | yes, m_open (R-S5-A4) |
| dayB36.py:250 `_lattice`, then _sample_ok, _lam60 | as-of at sample instants | no closed wall instant arises: Axis.wall yields open instants or an interval end. F10.12's lam_med is R-S9-9 |
| dayB36.py:325 F10.8 | QI1s at the 300 one-second marks | same, plus qi1s's closed-record term |
| labB36.py:231-233, 253, 282-283, 322-334, 345-346, 409-444; lt2_labB36.py:26-34 | row and label as-of states | not masked here; every row at a closed minute is on one of the 3 OOF half days, all P1.4 excluded (`p14_excluded`, :257; cal.excluded true on the 4 dates, 2020-12-24 is burn-in). No value reaches a search row. Labels do move through sigma_ZL (build_labB36.py:137) |
No Dbar exists in B (grep of implB and these readings). featB36.py `references` holds only window references: R-S9-9. Window sums: no closed-time
update found inside one (OpenSums keeps open-time items, dayB36.py:75; OFI pairs need one open interval, the `inc` mask in `_f10`, the same
test as before; a set whose closing record falls in closed time is not counted, bookB36.py:255-259; pinned with a closed-time trade and
cancel in test_e_pin_window_references_at_a_closed_mark_equal_the_1205_window).

N15 (CodeRead_Rest). Confirmed, by code and a synthetic plant, not re-counted on real raws: barsB36.py:40-41 drops every bar stamped in closed
time; strict_wall (:86-95) needs the bar stamped exactly m - 1 min; sigma_bar (featB36.py:73-75) needs both ends. A planted bar stamped 12:05..13:12
with volume > 0 enters neither pool; the last interval is (12:04, 12:05]. test_n15_pin_no_closed_minute_enters_the_sigma_zs_or_zm_pool.

For the lead (nothing changed for these):
- FixCoderB4-L1. B has no R-S3-FC19 test at t. ZS and ZM are implied (not stale at t >= 08:35 means a bar on D), the ZL clause is not: with no ZL bar on
  D, L1.1, L1.3 and the rest stay valid at i = 0..30 while L1.4's lagged term is now invalid there (FixCoderB4_scratch/fc19_at_t.py). FC19's reason says
  no real-data value changes. A has a three-root test per FD2Trace K1, so the sides can differ on synthetic data only.
- FixCoderB4-L2. An open wall instant can still read a state set in closed time, when no record has arrived since the reopen: F09 samples at 08:31-08:34,
  marks from 08:35 only after a record-free 5 minutes. R-S9-6 and R-S9-7 speak of closed wall minutes, so it stays. qi1s's closed-record term already
  covers F10.7 and F10.8. Not counted on real data (not allowed here).
- FixCoderB4-L3. A record stamped exactly 12:05:00.000 enters the state at mark 210 (as-of is ts_recv <= u; READING FixCoderB2-2, R-S9-11 (b)). The full
  compare decides whether one exists.
- FixCoderB4-L4. build_labB36 `--sigma auto` raises when two feature trees hold a date: the label rebuild needs `--sigma features:a7a3cff0a685`.

Synthetic check, old against new (FixCoderB4_scratch/compare_tables.out, bit patterns, 11,309 cells each): regular date 0 differ; single-interval date 2
(L1_4, C_11, i = 0); early-close date with a regular history 12 (L1_1-L1_6, L1_8, L2_7-L2_9, C_11, C_12, i = 211 only); regular date with an early-close
date in its history 1,315 (C_6, L1_3, L2_7-L2_9, all rows; validity 0 differ; sigma_ZS and sigma_ZM unchanged).
