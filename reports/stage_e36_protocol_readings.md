# Stage E.36 protocol readings (protocol v1.1, P0.2)

Status: FINAL (lead session 12, 04:09:46 MST 2026-11-05; opened 2026-10-29 17:05 PDT). Hashed before the B7 pipeline freeze; its sha256 enters
the freeze list and every C1 registration record. No reading is added after C1 (P0.2); a reading added between the
freeze and C1 re-takes the freeze list.

Protocol: reports/stage_e34_zl_protocol_v1.1.md (FROZEN v1.1; sha256 in reports/stage_e36_zl_protocol_v1.1.sha256),
which is v1.0 (46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b) plus V58's P9.4 amendment and status
lines. Each entry: the protocol line, the readings considered, the one chosen, and why it is the conservative one.
R-* entries are the lead's; entries carried from a coder's readings file keep the coder's ID and record the lead's
decision.

## Lead readings

R-0 Inherited readings. Protocol 0.4: where the text says "as E.32 Pn.m", E.32's text applies word for word after the
substitutions. E.33 (the run stage of E.32) recorded how it read that text in reports/stage_e33_protocol_readings.md
(FINAL, sha256 da58c77f1edc4b1615d37a3e56d851205ab1efe4128e6faf4ddea063ed00fd80, in E.33's pipeline freeze list and
verified unchanged at E.36's S1). Readings considered: (a) re-read the E.32 text from scratch in each coder; (b) adopt
E.33's lead readings and rulings (lines 1-213) after 0.4's substitutions, except where the ZL protocol states a rule in
full or the item is absent here (ZM MBO book and queue, F3.4, F3.8, F4, FH05, ZS or ZM books). Chosen: (b). Why
conservative: E.33's readings were decided before E.33 read any outcome, reviewed (PipelineReview GO, B3 at 0 cells),
and resolve the same sentences; (a) would let two coders diverge on settled points and invite new, unreviewed choices.
Both implementations still implement each reading independently, so B3 keeps its power.

R-S1-1 "The stage never imports or calls the Databento client" (prompt S1). Readings: (a) no Historical or Live client
object is created; (b) the `databento` package, which contains the client, is never imported. Chosen: (b). E.36 code
decodes the local ohlcv-1m and definition files with `databento_dbn` and `zstandard` only; ZL MBP-1 comes from E.33's
.npy split store; guard36 blocks `import databento` at import time; a static scan of E.36's code at the freeze and at
the end confirms no import. E.33's data33 and E.31's measure31 DBN reader (which lazily import `databento`) are not
called. Why conservative: (b) makes a Databento call impossible from the stage's code paths, not merely absent.

R-S1-2 Saving the bar-stamp schema page (protocol 0.3: "the run stage saves and hashes the schema page that states it
before the registration") against the prompt's "no Databento call of any kind". Readings: (a) a GET of the public
documentation page is a Databento call; (b) the prompt's parenthesis (quote, metadata call, purchase, download) names
API and data actions; a documentation page is neither. Chosen: (b), as E.34 fetched Databento documentation pages.
https://databento.com/docs/schemas/ohlcv.md fetched 2026-10-29T23:52:01Z with curl (no key, no account), saved raw as
reports/stage_e36_briefs/pages/databento_schemas_ohlcv.md, sha256
c2bb1b93009e197b1670dfd68f6dbe40e71d49aac6dde5b84474cd8514012163.

R-S1-3 What the page says, against 0.3's premise. The page (line 13): "The `ts_event` timestamp marks the start of each
interval."; (line 19) [quote removed: 20 words] Protocol 0.3 says a bar "is built from trades by exchange time". The page confirms the
stamp convention ([m, m + 1 min)) and contradicts the exchange-time premise: bars are aggregated by Databento's capture
time ts_recv. Rule B is unchanged and declared: the last usable bar at t is the one stamped t - 1 min (latest bar
stamped <= t - 1 min). Under the page's convention that bar holds only trades with ts_recv < t, so rule B cannot look
ahead (stronger than 0.3's argument, which tolerated capture latency inside L). LT8's count report runs as written; it
now measures the page's claim on ZL (expected share near 0). No rule changes.

R-S2-1 Where v1.1 lives (prompt Deliverable 1). Chosen: a new file reports/stage_e34_zl_protocol_v1.1.md; v1.0 stays
unchanged at reports/stage_e34_zl_protocol.md, so E.34's sha256 list (reports/stage_e34_zl_protocol.sha256) stays
valid. The diff is reports/stage_e36_briefs/protocol_v1.1.diff (68 lines, 3 hunks: header, P9.3, P9.4).

R-B3-1 The 20 B3 dates (prompt B3: "chosen by seed 20261029"). E.33 drew default_rng(20261028).choice(796, 20), which
samples with replacement. Chosen: sorted(numpy.random.default_rng(20261029).choice(796, size=20, replace=False)) over
the sorted 796 OOF dates, fixed at 16:52 PDT before any feature or label existed (reports/stage_e36_STATE.md);
dates in reports/stage_e36_briefs/b3_dates.json. Why conservative: guarantees 20 distinct dates.

R-B4-1 LT8's and LT1's draws (P4.1 LT8: 200 decision times, seed 20261029; E.32 P4.1 LT1: 200 times, seed 20261027).
Chosen (fixed at 16:52 PDT): numpy default_rng(seed): a date index uniform over the 796 OOF dates with replacement,
then a minute uniform over that date's G_15 grid (0..262); draws on excluded dates are kept (features exist on every
date).

R-P1-1 The split-store check (P1.1, X rule 2: "on 3 dates (equal record counts per date)"). Chosen dates: 2020-12-01
(first), 2021-01-04 (largest ZL record count, DF34 section 3), 2024-02-29 (last). Result: equal on all three
(reports/stage_e36_briefs/work/DataCheck_report.md).

R-FW-1 Firewall disclosure (P1.5 rule 10, X rule 3). The prompt lists reports/E.33c_RETURN.md as read-first; protocol
P1.2 bans its sections 3.4-3.8 and the protocol wins. The E.36 lead read E.33c_RETURN.md sections 3.1-3.3 (Part B,
the 0.3 amendment, what ran) and sections 4-5 (delegation, verification). Section 5 quotes E.33 (ZM) summary results
(Tier A empty, a best mean net of -1.098 ticks, BH and Holm 0 of 300, s80 0.2309 and e80 figures for ZM). These are
ZM outcomes, already disclosed in protocol P1.5 in substance (E.33's clean negative); no E.36 choice cites them, and
the grid, labels and settings were frozen in v1.0 before E.36 began. The lead did not read sections 1, 3.4-3.8, 6 or 7.

R-FW-2 Worker firewall (RULES36 rule 1). Stricter than X rule 3: workers may not open reports/E.33c_RETURN.md or
reports/E.33b_RETURN.md at all, nor reports/E.33_RETURN.md outside sections 3.1-3.5, nor any derived/e33 path other
than split/ZL. Why conservative: those files mix build notes with results.

R-B5-1 B5 proof scale and criteria (P4.2 v1.1 = E.32 P4.2, lines 505-534, after P0.4: S5 -> S_pool, FH15/TB30 ->
F15/T30, N 838 -> 1038). Declared by the lead in reports/stage_e36_briefs/briefs/brief_ProofCoder.md (17:07 PDT
2026-10-29, before any proof code existed or any seed ran): seeds 1-20 null and 101-120 planted, each run exactly once
per pipeline hash; per seed the 20 configurations S_pool x {F15, T30} x the 10 grid points through run_search36 and
select36 at P7.2's thresholds at N 1038. The null proof FAILS if Tier A is non-empty in 2 or more of the 20 null seeds;
the planted proof PASSES if at least one S_pool F15 or T30 configuration enters Tier A in 14 or more of the 20 planted
seeds; the SD of the 400 null daily Sharpes, each centred on its configuration's mean, is reported against
1/sqrt(796) = 0.0354 (no criterion). Counting (E.33 ProofReview SF1): a seed with any failed configuration counts
against the null proof and never toward the planted pass count. Readings considered for the thresholds: (a) E.32's N
838; (b) E.36's N 1038. Chosen: (b), P0.4's own words ("the synthetic proofs (P4.2) run at the thresholds of P7.2").
Why: the proofs then test the thresholds the search will meet.

R-B5-2 The planted feature (E.32 P4.2: "one F3 feature carries a signal"; v1.1 P4.2: "[quote removed: 18 words]"). Readings considered: (a) plants in F09c, F09p and F10
inside the search proofs; (b) E.32 P4.2's two tiers kept: the record-level plants (F09c, F09p, F10) go through the
production builders with known answers (B4 synthetic streams, work/B4_synth.md), and the search proofs carry E.32's one
F3 plant moved to F10. Chosen: (b), E.32's structure word for word after the substitutions; (a) changes the declared
scale. The feature: F10_1 (OFI_5), chosen by position (brief_ProofCoder.md, 17:07 PDT 2026-10-29, before any
calibration), sized so that the oracle (P3.5's rule with the generator's true class probabilities, P3.8's costs and the
dead zone) has a mean daily Sharpe of 0.35 net in the selection variant (Topstep market, L = 1 s, f 0.880) at F15; the
same plant serves T30; calibrated on seeds outside the declared ranges (beta 0.6224; work/ProofCoder_calibration.json).
Why conservative: a feature chosen by position cannot favour one the search finds easily. Checked against the text by
the lead of session 4 (2026-11-04).

R-S3-E44a The watchdog's inputs (R-S3-E44; reports/stage_e34_briefs/P10_compute_ref.md sections 2-3). Measured search
wall time = B + F. B = the production feature build's wall time from the first to the last DONE marker, gaps included
(P10_compute_ref build term A6: "measured as E.33 measured it: first to last DONE"); the production build is the one
whose code sha enters the freeze; the lead measures B from its DONE markers and passes it as --build-seconds. F = fit
wall time from the first real-outcome fold start, net of the spans run_search36 logs as a collector-window pause with
no fit running and of dead spans with no search process alive (both listed in the watchdog's output). Threshold = 3 x
R_ZL, R_ZL by the frozen section 2-3 formula at the process counts logged at C2 (set sizes 22, 23, 26, 43), with the
reference's own central build term B_ZL: the measured B enters the measured side only. At the reference counts (8
LOGIT, 2 LGBM) R_ZL = 7,965 s and the threshold is 23,895 s. Why conservative: the threshold cannot move with the
measured build, so a slow build never raises the stop.

## Coder readings (decided by the lead before the freeze)

### DataCoder36 (reports/stage_e36_briefs/work/DataCoder36_readings.md, sha256 at ruling b5dc27fabea9f69c...; lead ruling 17:27 PDT)
All 13 accepted as written. Material ones: DataCoder36-3 (ZS and ZM ticks from protocol 0.3's stated values, since only
ZL definition records are allowed; every bar price is a whole multiple of its tick); DataCoder36-4 (a segment also
breaks on a ZL bar-id change: L1.7 uses ZL bars, so a ZL bar-id change is a front change of a root the feature uses,
P4 G2; no effect on the data, 54 segments either way); DataCoder36-7 (all of data/sealed/ refused, a superset of
guard33); DataCoder36-1 (2020-12-01's window part in the sealed 2020-11 bar file is skipped; the market is closed
16:00-19:00 CT, so no bar exists there); DataCoder36-10 (rule-B truncation keeps bars with ts_event <= cutoff - 60 s);
DataCoder36-12 (2020-12-01's roll test reads only the first allowed Z3 file's symbology header, as E33:CAL-3; no roll).

### B3 rulings (lead ruling 20:12 PDT; evidence reports/stage_e36_briefs/work/B3_agreement.md, run r2: labels 0
### disagreeing cells of 24,800 rows x 20 columns; features 42 of 43 columns equal on 5,260 rows; F10_8 89 cells)
R-B3-F1 F10.7's book states when several F_LAST updates share one ts_recv (F10.7: "[quote removed: 18 words]"; FeatureCoder-4 (i): every update is a state; FeatureCoder2-7: the
last update per ts_recv; 70 F10_8 cells). Chosen: every F_LAST update is a state (FeatureCoder-4 (i)). Reason: the
words and their source, E.34 M1 2.3 (b) (reports/stage_e34_zl_methods.md lines 238-244: "u runs over book-update
states with ts_recv in [t_c, t]"), name one state per update, and the bound qb~ >= S_b(t) holds over that set (the
tighter bound the proxy intends); E33:R-L11 (as-of values only) ruled F4.6, a rule inherited from E.32, and INTERFACE36
section 0 inherits E.33 rulings only for such rules, while F10.7 is adapted. Fix in Coder-B.
R-B3-F2 QI1s where the computation would need a state from before the open of t's interval (the 08:30:01 mark of
F10.8's 300 marks at minute i = 0: t_c = 08:30:00 and the state as of t_c is a pre-open update; FeatureCoder-4 (iv):
each side resets to a virtual undefined state at the open and a value is given; FeatureCoder2-8: the mark is invalid;
19 F10_8 cells, one per date on 19 dates). Chosen: invalid (G3), so F10.8 skips the mark (FeatureCoder2-8). Reason:
the protocol names "the state as of t_c" and defines no substitute for one taken from skipped time; FD3a keeps such
states out, a virtual state is a construct the text does not contain, and an invalid value reports nothing the text
leaves undefined (RULES36 rule 8). Fix in Coder-A; the B3 re-run must show A and B equal at every mark.
R-B3-F3 One-sided or bad pairs in OFI (F10.1-F10.3) and CR5 (F10.9): "contributes 0 and is counted" (FeatureCoder-2
(b): not computable, counted, a window holding one is invalid; FeatureCoder2-16: term 0, window valid; no case on the
20 B3 dates, real on the coders' synthetic streams). Chosen: (b), the window is invalid (FeatureCoder-2). Reason (CORRECTED 20:44; the 20:12 text said E.32
used "the same words", which is wrong, as the ReadingsDrafter found: E.32's text has no clause for one-sided or bad
pairs): E33:R-B3-FD3b ruled such a term not computable with the window invalid where E.32 was silent; the ZL clause
"contributes 0 and is counted" was written to keep that ruling (E.34 M1 2.3 (a), methods lines 229-231: "with E.33's
rulings kept: ... contributes nothing and is counted (FD3 b, feat33 598-599)"; E.34 MathReview line 55 applies "the OFI
FD3 b rule"); the words allow both readings, and the documented intent and the conservative reading (nothing computed
from a one-sided or bad state) agree. F10.9's identical words take the same reading. Fix in Coder-B (F10.1-F10.3 and
F10.9).
R-B3-F4 (lead 20:13; evidence work/B4_synth.md section 4) F10.10/F10.11 tests at a bad or one-sided state
(FeatureCoder-6 (iii)-(iv): a bad state before the set or at the batch end, or a side whose pre-trade touch is undefined,
makes the test not computable, counted in sw_bad, every SW15 window holding it invalid; FeatureCoder2-12 differs; seen on
the synthetic streams only). Chosen: FeatureCoder-6. Reason: the principle of R-B3-F3 (nothing is computed from a
one-sided or bad state; the window is invalid); F10.11's refill depends on F10.10's emptied-level rule, so RF15 follows.
Fix in Coder-B.
R-B3-F5 (lead 20:13; CORRECTED 20:34: the 20:13 text described the two codes the wrong way round, as FeatureCoder
reported at its return and work/B4_synth.md section 4.5 shows) F09 on a date whose ZS or ZM bars carry two ids
(FeatureCoder-17: every F09 level or difference on such a date is void; FeatureCoder2-20: G2 per window, windows wholly
after the switch stay valid; never occurs in the real data). Chosen: G2 per window (FeatureCoder2-20): at t, a window or
fit sample that holds bars of more than one id of a root the feature uses makes that feature invalid; a window wholly
on one id is computed; validity at t never depends on a bar after t. Reason: P4 G2: "[quote removed: 24 words]"; a whole-date void lets a bar
after t decide a value at t (a latent look-ahead, which matters if a two-id date occurs in the test window). Fix in
Coder-A (feat36: replace the whole-date void; the L1.3 rule 'invalid if any fit sample carries another id' stays, as
G2's fit-sample clause), with a hand test whose switch comes after t.
R-B3-T1 TestCoder-2 (R-B4-1's draw order): accepted. All 200 date indices are drawn first, then all 200 minutes, from
one generator (seed 20261027 for LT1, 20261029 for LT8); work/LT1_draw.json and work/LT8_draw.json are the binding
draws (written before any LT run beyond 3 timing draws; no outcome involved).
R-B3-T2 TestCoder-6 (LT8 deletes bars by swapping data36.load_bars_raw inside the builder's process, which also hides
later bars from cal36's whole-store tables): accepted as stricter than the text.
R-B3-T3 Coverage: the 20 real B3 dates hold no excluded date, no fill fallback and no bad or one-sided book inside a
label span, so those paths are proven by SynthTestCoder's record-level streams (work/B4_synth.md), not by B3.

### Ruling-sheet rulings (lead session 3, 21:03 PDT; sheet reports/stage_e36_briefs/work/readings_ruling_sheet.md
### sha256 c80a93f779af6e0c..., 89 entries; no outcome read)
Coder readings files at ruling (work/, sha256 first 16): FeatureCoder_readings.md e3bdf2fbf71988b4 (20:46:26),
FeatureCoder2_readings.md f6e519420cba4b29, LabelCoder_readings.md b0ec8425028563ff, LabelCoder2_readings.md
b6a00683ab7e3714, SearchCoder_readings.md d2aa229915042352, StatsCostCoder_readings.md d24c2ee366570626,
ProofCoder_readings.md 0e823e187df82684, TestCoder_readings.md 46016555f20b28c9, SynthTestCoder_readings.md
c3ee069b6c96b2bb, DataCounts/count36.py (R1-R5) 8dce36d6032bbbf5, DataCounts/dc3.py (R6) d63c0e8d4fc6ee9f.
Each ruling names the sheet entry (E-number) and the coder readings it decides.
R-S3-E03 (R-B3-F3 confirmed; reason restated). Flag: v1.1:431 (F10.1-F10.3) and :435 (F10.9) say "contributes 0 and
is counted", which reads like E.33's rejected reading (b). Chosen: R-B3-F3 stands (a window holding a one-sided or
bad pair is invalid). Reason: the ZL words are E.34 M1 2.3 (a)'s ("[quote removed: 20 words]", reports/stage_e34_zl_methods.md:229-230), and the
cited code, E.33's frozen reports/stage_e33_briefs/work/pipeline/feat33.py lines 598-599, is `cnt[2] += 1  # e_n not
computable (G3, READING FA-6; ruling FD3 b)`: a not-computable counter, which `_ofi_series` turns into an invalid
window ("NaN where an e_n of the window is not computable", `np.where(win(cnt[i_bad], ps, k) == 0, v, np.nan)`). So
"contributes 0" = adds nothing to the sum and "is counted" = enters the not-computable count, and a window with a
non-zero count is invalid: the text, read with its stated source, states A's rule; under reading (b) "is counted" has
no referent. F10.9 uses the same words: same rule. Outcome unchanged; no code change.
R-S3-E02 Staleness of a ZS or ZM close at F09 window sample points (FeatureCoder-1 revised / FeatureCoder2-3). Chosen:
staleness is tested at t and at every sample point (both coders), with the wall clock (A): a close stamped earlier
than s - 2 min, s the sample's wall instant, is stale and the sample undefined. Fix in Coder-B (`at_pos`). Reason:
"stamped earlier than t - 2 min" is arithmetic on a time stamp; the open-time axis maps windows, not stamps
(E33:F31); the wall clock never admits a close 47 wall minutes old across the 07:45-08:30 pause (the conservative
side); 0 changed values on the 20 B3 dates.
R-S3-E04 L1.4, L1.6, L1.8 from the clipped L1.1, then clipped (FeatureCoder-3 / FeatureCoder2-18): accepted as both
coders do; v1.1:372-373 states the rule in full (IF36:13 (a)), displacing E33:FA-3 (CHANGES-E33 recorded).
R-S3-E06 F10.7's state set when the last bid_1 change shares its ts_recv with earlier updates (FeatureCoder-4 (ii) /
Coder-B's R-B3-F1 fix). Chosen: A's: when t_c is the time of the last change of bid_1, the set starts at the change's
own state in record order; states at the old price that share that ts_recv are not in the minimum (ask symmetric).
Fix in Coder-B (bookB36 `qi1s`, the side="left" start). Reason: M1 2.3 (b)'s bound qb~ >= S_b(t), which R-B3-F1 cites,
holds only over states at the current touch price; a size at the old price is not depth at bid_1(t), and the state
as of t_c is already at the new price. LT12's hand values follow this ruling (E77; TestCoder checks its cases).
R-S3-E08 QI1s at a crossed or locked two-sided state (FeatureCoder-4 (v) / FeatureCoder2-8 validity part). Chosen: A's:
QI1s is invalid unless M_ZL is defined at the instant (both sides, bid_1 < ask_1, update not bad); an invalid QI1s
mark is skipped by F10.8. Fix in Coder-B. Reason: the principle of R-B3-F2/F3/F4 (nothing is computed from a state
0.3 calls undefined); E33:FA-9 made the same choice for E.32's seasoned depth; F10.1-F10.3's explicit "crossed or
locked states allowed" is not repeated in F10.7.
R-S3-E11 A trade set spanning two event batches (FeatureCoder-6 (i) / FeatureCoder2-10, -24). Chosen: B's: the sweep
test is made once, at the F_LAST record at or after the set's last T (the batch end that completes the set), counted
at that batch end's ts_recv; the refill window opens there. Fix in Coder-A. Reason: v1.1:436 and M:266 name one batch
end, "the set's batch end (its F_LAST record)", and before it the set is incomplete; E33:FA-10 ruled E.32's MBO test,
which the ZL wording replaced (IF36:13 (a); CHANGES-E33 recorded). Both readings are causal. DC3 re-runs on the final
A code (E67).
R-S3-E16 L1.7 and two bar ids (FeatureCoder-11 / FeatureCoder2-19). Chosen: R-B3-F5 (as corrected 20:34) covers L1.7:
a 15-minute window in which a root's bars carry two ids makes L1.7 invalid (B). Fix in Coder-A. Reason: LT11 ("no
feature window or fit sample spans two instrument ids of a root it uses") and R-B3-F5's general wording; G2's list
(which omits L1.7) sets the segment rule only. 0 two-id dates on the 816; no real value changes.
R-S3-E17 C.3, C.4 and F10.7 at a closed decision minute after an early halt (FeatureCoder-12 / FeatureCoder2-2).
Chosen: B's: instants are read as of the wall minute (E33:F31); where that state is not a valid book the value is
invalid, never a copied halt-time state. Fix in Coder-A. Reason: F31's principle (definitions name clock instants;
only windows and their sample points map to the axis). Affects only rows of dates P1.4 (ii) excludes: no search row,
no trailing reference.
R-S3-E26 Segment key (FeatureCoder2-6 / DataCoder36-4): recorded, no change. DataCoder36-4 governs pipeline A; B's
extra breaks are stricter and cannot fire on the 816 dates (54 segments either way).
R-S3-E30 E.33 R-B3-D1 with N10, D3 with L12, D4 with L14 are not applied, as no coder applies them (RD-1). Reason: 0.3
states the per-update bad mark in full ("The mark belongs to that update only", IF36 0 (a)); D3 and D4 concern the
MBO book (IF36 0 (b)). CHANGES-E33 recorded.
R-S3-E32 mid_move uses M_ZL as 0.3 defines it, as of the last good-or-bad update (NaN when that update is bad,
one-sided, crossed or locked) (LabelCoder-2 / LabelCoder2-1). ERRATUM: INTERFACE36 3.2's "mids as of the last good
update" is superseded by this. mid_move is reported only (P6.2).
R-S3-E33 entry_ok requires M_ZL(t) defined (both sides, bid_1 < ask_1, update not bad), E33:R-B3-D2, as both coders
do (RD-2). ERRATUM: INTERFACE36 3.2's "the ZL book at t has both sides and is not bad" is superseded by this.
R-S3-E44 The P10.3 stop (SearchCoder-3). Chosen: automatic. A watchdog, p10_watch36.py (adapted from E.33's lead
p10_watch.py, frozen with the pipeline), is launched detached with the search. It measures search wall time from the
first real-outcome fold start; it does not count time with no search process alive (a crash or reboot before the
restart) or the spans the runner logs as a collector-window pause with nothing running (run_search36
`in_collector_window`); both are listed. At 3 x R_ZL (R_ZL by P10_compute_ref.md section 3 at the process counts
logged before the first real-outcome fit; 23,895 s at the reference counts 8 LOGIT, 2 LGBM) it stops the runner
(SIGTERM to its process group) and writes a STOP marker. The cut unit is a whole set in P7.1's run order (P10.3, with
E.32 P10 lines 839-858 after 0.4's substitutions): the set running when the stop fires and every later set are cut
whole; nothing cut is re-run. Reason: P10.1 "stop at once" on a detached, unattended run; a stop that needs the lead
present can fire late (this stage's workers were cut by a usage limit at 17:26:41).
R-S3-E45 sigma_zl finite and positive on all 796 OOF dates (SearchCoder-4): accepted; the lead checks the production
_day files after the full A build, before the freeze; a null or non-positive value stops the freeze for a ruling.
R-S3-E51/E52 Proof generator volatility matched at h = 15 and the measured ZL touch spread with 1 s persistence
(ProofCoder-1, -2): accepted, as ProofReview agreed (CHANGES-E33 P18, P17 recorded). The planning figures that assumed a
1-tick spread (sheet section 4: c_f 2.38 -> 3.24 at the measured 1.86-tick mean) go to the return; no declared
choice uses them.
R-S3-E87 RF15 invalid when its window holds a not-computable sweep or refill test (FeatureCoder2-32): accepted (the
union; A and B apply one rule).
R-S3-E88 When a refill test is not computable (FeatureCoder2-33 / FeatureCoder-7). Chosen: B's: not computable when
(i) the test would read a bad state (its batch, or the state before it, is bad) and a computable sweep at its price on
its side, or a not-computable set, lies within the 100 ms before it; or (ii) its states are good, it makes p the touch
again, no computable sweep at p matches, and a not-computable set lies within the 100 ms before it. Fix in Coder-A (the
predecessor-state test and the not-computable-set case). Reason: R-B3-F4 forbids a test computed from a bad state;
0.3 makes the book undefined from a bad update to the next good one; a set that could not be tested may have emptied
p, so the refill count is unknown. No real-date cell (0 bad updates in open time on 319 dates).
R-S3-E89 A pair or set excluded by the skipped-interval rule never invalidates a window (FeatureCoder2-34): accepted
(E33:R-B3-FD3a (d); both codes already order the tests this way).
R-S3-FC19 Segment continuity at t needs, for each of ZS, ZM and ZL, a bar on D usable at t that carries the segment's
ids; before that a window or fit reaching into the previous date is invalid (FeatureCoder-19): accepted. Reason: no
continuity is assumed without evidence at t; no real-data value changes (every root trades on D before 08:35).
R-S3-notes R-B3-F2 (E07) and R-B3-F4 (E12) stand with the sheet's notes recorded; R-B3-F5 (E22) stands as corrected
20:34 (A's code 5be8b08cb94a implements it).
R-S3-AGREE Every entry the sheet marks AGREE and no other flag is accepted as its proposal states: E01, E05 (ruled
R-B3-F1), E07 (ruled), E09, E10, E12 (ruled), E13, E14, E15, E18-E25, E27-E29, E31, E34-E43, E46-E50, E53-E87 except
E77's check (R-S3-E06), E89. These cover StatsCostCoder-1..4 (E47-E50; the fee stays USD 5.28, E.28's $3.70 flag
reported, not applied), LabelCoder2-6 (E40), DataCounts R1-R6 (E62-E67), ProofCoder-3..11, SearchCoder-1, -2, -5,
TestCoder-1..10 and SynthTestCoder-1..9.
Fixes ordered by these rulings: Coder-A (feat36): E11, E16, E17, E88. Coder-B (implB): E02, E06, E08. Then B3 r3,
the synthetic re-run and DC3 on the new code.

### Fix-round rulings (lead session 5, 2026-11-04, written between 08:22:14 and 08:24:21 MST; no outcome read)
Coder readings files at ruling (work/, sha256 first 16, mtime MST): FeatureCoder_readings.md 82cc24676f8fde5b
(03:40:01), FeatureCoder2_readings.md 92ec6194c826bc73 (03:23:35), WatchCoder_readings.md a81f46e8df3723fa
(03:19:56), FreezeCoder_readings.md bbcbf7f6bb7e1765 (03:36:21).
R-S5-A3 When a trade set's results enter a window (FixCoderA-3; corrects R-S3-E11). LEAD ERROR: R-S3-E11's "Both
readings are causal" is wrong for a set of several event batches. Its test point (the first F_LAST record at or after
the set's last T) is known to be the set's only once no further T of the set can arrive. With a minute mark t between
a batch end e of the set and the set's next T, the full stream does not count the set at t, while the stream
truncated at ts_recv <= t counts it at e: the value at t depends on a record after t (v1.1:358-361 G1, "[quote removed: 19 words]"; LT1). Chosen: FixCoderA-3 (b), for both
implementations. R-S3-E11's test is unchanged: one sweep test per set, at the first F_LAST record at or after the
set's last T, read from that record's state; the refill window opens at that record's ts_recv and spans 100 ms. What
changes is when each result enters a window:
(i) a set S is complete when its closing record arrives: the first record after S's last T in stream order whose
    ts_event differs from S's (the record that ends the maximal run of records sharing S's ts_event, E33:FA-10), in
    S's open interval, on the stream after the L.d drops;
(ii) S's sweep results and its not-computable flags are counted at c_S = max(ts_recv of S's test point, ts_recv of
    S's closing record);
(iii) a refill, and a refill test that is not computable (R-S3-E88), is counted at max(ts_recv of its own batch end,
    c_S of every set whose 100 ms refill window or not-computable span holds the record, or whose test point lies
    within the 100 ms before it);
(iv) a window ending at t holds a count when its count time is <= t and inside the window as the open-time axis maps
    it (E33:F31). The trailing references sbar_15 and rbar_15 use the same counts;
(v) a set with no closing record in its own open interval (the interval or the date's stream ends first) is not
    counted and invalidates no window, as the skipped-interval rule treats the pairs and sets it excludes (R-S3-E89).
    Each implementation reports the number of such sets.
Reason: G1 and LT1 bind. v1.1:162 ("the set enters a window by its batch end's ts_recv (G1)") defers to G1, and a
batch end is the set's batch end only once the set is complete. (b) never counts a result before every record it
reads has arrived, and it never revises a count. (a') (a count provisional at each batch end, withdrawn when the set
grows) is also causal, but it adds revisable state that two independent implementations could get wrong in different
ways. (c) stays overruled (R-S3-E11). Effect on the 319 pass-1 dates (FixCoderA's counts): 9,216 of 5,971,792 tested
sets move to a later minute mark (sets_known_late_mark); daily totals unchanged. Fix in Coder-A and Coder-B; then
B3 r3, the synthetic re-run, DC3 and LT1 run on the new code.
R-S5-A4 C.3, C.4 and F10.7 at a closed wall minute whose as-of state is a two-sided good book (FixCoderA-4;
R-S3-E17). Chosen: (b), for both implementations: at a closed wall minute these values are invalid, whatever the
as-of state. Reason: a closed-time update is a skipped-time state, and FD3a keeps such states out (R-B3-F2's
principle). R-S3-E17 reads instants as of the wall minute and is invalid where that state is not a valid book for
features. (a) would compute C.3 and C.4 from closed-time updates that no open-time rule admits. Effect: the 208
closed decision minutes 12:06-12:57 of the 4 early-close dates (P1.4 (ii) excludes them: no search row, no trailing
reference).
R-S5-A1 A bad batch of a set before its test point (FixCoderA-1): accepted, (b), for both: a bad batch anywhere from
the state before the set's first T to its test point makes the set's test not computable. No real case.
R-S5-A2 "A not-computable set" in R-S3-E88 (FixCoderA-2): accepted, (a), for both: a set whose test is not computable
on either side opens the not-computable span, and every refill test in that span, on either side and at any price, is
not computable. The span: the records after the set's test point in stream order, in the same open interval and on
D's id, with ts_recv <= the test point's ts_recv + 100 ms. A set not evaluated because the record before its first T
lies in another interval or id is not a not-computable set (R-S3-E89). No real case.
R-S5-B1 F10.7 at the tie, last change of bid_1 at exactly q - 1 s (FixCoderB-1): accepted, (a), for both: t_c is the
change's time, so the state set starts at the change's own state and old-price states at q - 1 s are out (R-S3-E06's
words and reason). Ask symmetric. 0 instants on the 20 B3 dates.
R-S5-B2 Scope of R-S3-E08 (FixCoderB-2). Chosen: (b), the stricter reading, for both: QI1s is invalid unless M_ZL is
defined (both sides, bid_1 < ask_1, update not bad) at the instant and at every state that enters either minimum
(the bid's and the ask's state sets as R-S3-E06 and R-S5-B1 bound them). Reason: R-S3-E08's own reason (nothing is
computed from a state 0.3 calls undefined) applies to every state in the minimum, not only the last. F10.7 does not
repeat F10.1-F10.3's "crossed or locked states allowed". RULES36 rule 8. Effect on the 20 B3 dates (FixCoderB's
diag_e08_scope): 0 of 5,156 F10.7 instants and 0 of 1,546,190 F10.8 marks change.
R-S5-W WatchCoder W1-W8: accepted as implemented: W1 stop strictly above 3 x R_ZL ("exceeds"); W2; W4-W6; W7 (the lead
passes --p-l/--p-g equal to the process counts logged at C2, and the watchdog's first status line must show
process_counts_match true before the first real-outcome fit, else the run is stopped and the arguments fixed); W8.
W3 is accepted for the automatic stop with a reporting rule. After any crash or reboot of the search, the lead logs
in STATE the runner's last log line time and the last --status rewrite time (the watchdog's last check, at most 10 s
before it saw the group gone). The return reports measured time both ways: dead span from the last line (as
implemented) and from that last check. Reason: the excluded silent span is bounded by one logging interval of the
runner, and the stop stays automatic.
R-S5-F FreezeCoder-1 to -6: accepted as written. FreezeCoder-3: build_features36.B3_FILE and build_labels36.B3_DATES
are class "input" (hashed), and test_freeze36.PENDING_LEAD_CLASSES is emptied. Spend ledger: data.config.LEDGER_PATH
(ledger/databento_spend.jsonl) is class "state" (no verify line), like screening.trial_registry.REGISTRY_PATH; the
build records its line count and sha256 in the provenance file. Reason: no value reads it. E.36 writes no line (no
Databento call), which the start and end guardrails check (line count and sha256 unchanged). The test stage must
append a quote and a purchase line before its one read, and a hashed ledger would make its freeze verify fail.
Fixes ordered by these rulings: Coder-A (feat36): R-S5-A3, check R-S5-B1 and R-S5-B2 (implement B2). Coder-B (implB):
R-S5-A3, R-S5-A1, R-S5-A2, R-S5-A4, R-S5-B2, each checked against B's code. freeze36.py: R-S5-F. Then B3 r3, the
synthetic re-run (tests_b3 and tests_b4) and DC3 on the final code.

### Session 7 rulings (lead session 7, 2026-11-04, written at 14:04:35 MST; no outcome read)
Coder readings files at ruling (work/, sha256 first 16, mtime MST): FeatureCoder_readings.md c07870d8f8494425
(08:55:50), FeatureCoder2_readings.md 98f8f6a404319669 (08:55:20).
R-S7-1 A refill test that depends on a set with no closing record (FixCoderA2-1, FixCoderB2-1): accepted, (a) of both,
for both: the test (a refill or a not-computable refill test) is never counted and invalidates no window. R-S5-A3 (iii)
takes c_S of every set the test depends on, and (v) gives such a set no c_S. Counting it at its own batch end, or
dropping the set from the max, breaks G1 (FixCoderB2's RF15 truncation test: a refill counted at the cutoff on the
truncated stream and after it on the full stream). The coders word the set differently (A: the set keeps its test and
opens its windows and span, counts withheld; B: it cannot be matched and opens no span). The counts agree, because every
record in that window or span has the set's test point in the 100 ms before it, so (iii) withholds it either way. B3 r3
checks it. Counts: B 0 refills, 0 tests on the 319 day raws; A reports rf_unclosed.
R-S7-2 R-S5-B2 when a side's value is 0 by F10.7's change rule (FixCoderA2-2 (a) vs FixCoderB2-3: the implementations
DIFFER). Chosen: FixCoderB2-3, for both: a side that is 0 by the change rule (qb~ after an increase, qa~ after a
decrease) is still checked. QI1s is invalid unless M_ZL is defined at every state of that side's set: from the change's
own state (R-S3-E06, R-S5-B1) through the state as of t. The state before the change is not in the set, so F10.7's "a
change from an undefined bid_1 counts as an increase" keeps its effect. Reason: R-S5-B2's parenthetical names the state
sets as R-S3-E06 and R-S5-B1 bound them, and those sets exist whether or not a minimum is taken. R-S3-E08's reason
(nothing is computed from a state 0.3 calls undefined) reaches this case: "the most recent change" reads bid_1 at every
state after the change, to know none came later. The chosen reading can only turn values invalid, never compute one
from an undefined state. Discriminating case: bid_1 rises at t - 0.5 s, ask_1 falls to lock at t - 0.3 s and rises back
at t - 0.1 s: FixCoderA2-2 (a) gives QI1s = -1 at t, this ruling gives invalid. Effect: 0 cells on the 20 B3 dates
(FixCoderB2); Coder-A reports qi_b2_wide_extra. Fix in Coder-A; B unchanged.
R-S7-3 R-S5-A2's sentence "every refill test in that span ... is not computable" vs R-S3-E88's conditions (FixCoderA2-3,
FixCoderB2-4): both coders keep R-S3-E88; accepted, for both. LEAD ERROR: the sentence was loose. R-S5-A2 settled which
sets open a span and what it covers (either side, any price). A good-state test matched to a computable sweep at p stays
a refill, and a good-state test that does not make p the touch stays "no", because neither result depends on the
not-computable set. The other tests in the span are not computable. No real case: 0 not-computable sets on the 319 day
raws (both).
R-S7-4 The early-close instant 12:05:00, the interval's end (FixCoderB2-2; R-S5-A4): accepted, for both: that instant
counts as open, so the closed decision minutes are 12:06-12:57, 52 per date, the 208 of R-S5-A4 on the 4 early-close
dates. The stricter alternative (53 per date) contradicts that count. Excluded dates only (P1.4 (ii)). Coder-A checks
`wall_is_open` against it.
Fixes ordered by these rulings: Coder-A (feat36): R-S7-2; check R-S7-4. Coder-B: none. Then B3 r3, the synthetic re-run
(tests_b3 and tests_b4) and DC3 on the final code, as R-S5 ordered.

R-S7-5 qi_b2_wide_extra (FixCoderA2-4; added 14:22:38 MST, after FixCoderA2's return): accepted as report-only: it leaves out
instants already invalid by a 0 denominator. No value reads it.

### Session 8 rulings (lead, 14:47:44 MST 2026-11-04)
R-S8-1 F10.7 at a bad state before the last change of both sides, outside both state sets (SynthRerun r3.4 b, work/B4_synth.md
lines 341-369; FeatureCoder2-8's bad term against R-S5-B2 and R-S7-2). Chosen: A's values, for both. (i) QI1s's validity on
bad states is what R-S5-B2 and R-S7-2 state: the instant and every state of either side's set, from the change's own state (or
the state as of t - 1 s when there was no change) through the state as of t. A bad state before the change, outside both sets,
does not invalidate. FeatureCoder2-8's bad term is overruled; its closed-time, other-id and no-state-as-of-t-1s terms are not
touched by this ruling (R-B3-F2). (ii) A bad update's bid_1 and ask_1 are undefined in change detection: the first good state
after it is a change from undefined (F10.7's parenthetical), an increase for bid_1 and a decrease for ask_1, so both sides are
0 and the mark is invalid by qb~ + qa~ = 0 where no later change intervenes. Fix in Coder-B (bookB36 qi1s: the bad term of clean,
and change detection at lines 567-571). Coder-A unchanged. Reason: F10.7's formula gives a value from the sets, and neither value
reads the bad update (by hand -1 at 02-21 12:31:43.000 and +1 at 03-10 09:32:18.000, synthetic stream); FeatureCoder2-8's stated
reason ("the seasoned minimum over a bad or skipped-time state") concerns a state in the minimum; R-S5-B2 already took the
stricter reading with the sets as its scope, and RULES36 rule 8 applies to a detail left open, which F10.7's parenthetical and
R-S5-B2 close. Effect on real data expected none: B's full build counts ofi_pairs_zero 0 of 143,214,739 included pairs, so no bad
or one-sided state lies in a pair inside an open interval. FixCoderB3 verifies this cell by cell on the rebuilt tree.
R-S8-2 Synthetic plant oracle (SynthRerun r3.4 a, c). oracle_feat36.py:377-378 predates R-S5-A3 and reports 12 F10_10 cells for
that reason alone. Update it to R-S5-A3's count times, importing no builder (SynthRerun_logs/scripts/oracle_r3_cs.py shows the
recount), and move test_synth36_features.py off the stale TAG "_r2". A check that fails for a known reason stops being a check.
R-S8-3 LT12 (B3Check r3, E77). LT12 passes under both readings of R-S3-E06, so it does not test it. Promote B3Check's 5 discriminating
probes into LT12 with their hand values, add one case for R-S8-1, bring ref_qi1s in line with R-S3-E06, R-S5-B1, R-S5-B2, R-S7-2 and
R-S8-1, and make adapter_b read B's production path (AsOfStates.every_update). Hand values are written before any run.
R-S8-4 Coverage: no FD2 date has a cell-level A-vs-B comparison (B3 holds none). After B's rebuild, compare the two full feature trees
on all dates, every column and every _day key (compare_b3.py). Any difference comes to the lead.

### Session 9 rulings (lead, 15:00:23 MST 2026-11-04)
R-S9-1 F10.7 with no price change of a side at or after t - 1 s and two updates sharing ts_recv at exactly t - 1 s at one price (TestFix TF-1,
work/TestFix_readings.md). Chosen: (a), both tied updates are in the minimum. Reason: F10.7 (protocol v1.1 line 433) takes the minimum over the
book states with ts_recv in [t_c, t] and the state as of t_c; R-S3-E06 and R-S5-B1 narrow the set only at a change, and here there is none.
(a) is the smaller minimum, and A and B both give it on a scratch probe (hand -5/11). Validity is the same under both. LT12 carries the case
(no_change_shared_ts_at_t_minus_1s), which also rejects B's AsOfStates.of path (value 1/17). No code changes.
R-S9-2 FixCoderB3-1, -2, -3 (work/FeatureCoder2_readings.md, "R-S8 fix"). Accepted: no value depends on them. -3 is a consequence of R-S8-1 (ii): any good state after a bad
one is a change on both sides, so a set holds a bad state only when the state as of t is bad, and R-S5-B2's set clause then coincides with its instant clause. R-S5-B2 stays as written.
R-S9-3 (PipelineReview SF1; written 15:17:30 MST) The full label store D/labels/04a866e75225 (796 dates x 5) exists before the freeze and C1. It departs from INTERFACE36 3.2 and inherited E.33 R-L12 (full store after C1, under the frozen label sha), not from the protocol: P1.2 and RULES36 rule 4 forbid statistics and fits, not values on disk. Built in session 8 (work/lead_s7/run_labels_s8.sh) as the input of LT7 and of the R-S3-E45 sigma check. Attestation, limited to the record: no STATE line records a class share, mean net or fit from this store; session 8 read its DONE counts, byte equality with the moved tree on the 20 B3 dates, and sigma_zl; session 9 reads row_ok and entry_ok flag counts only (FD2Trace) and LT7's causality result. At C1 the store is re-hashed against its manifest under the frozen label sha if that sha is 04a866e75225, and rebuilt otherwise; the C1 record states which. No worker reads a label statistic before C1.
R-S9-4 (LTRunner, LT8 count r3; written 15:17:30 MST) 122 of 209,348 grid minutes (0.058%) have the rule-B bar's last T record, by ts_event, received after t; 0 by ts_recv. Reported as the protocol asks. Protocol v1.1 line 454: "The count changes no rule (ProtocolReview N7)." LT8's recompute runs on A, the production implementation; B holds the 3-draw smoke (3 of 3), and its F09 columns equal A's on all dates (FullCompare r3full).
FD2 rulings (FullCompare r3full, work/FD2Trace_report.md; written 15:29:41 MST). All 164 differing rows are row_ok 0 and entry_ok 0 in all five labels (report section 6), so R-S9-5, -6 and -8 change no search row; R-S9-7 does change values.
R-S9-5 K3, 2,550 cells: F09 at closed minutes i=212-262 of the 3 half days. A departs: feat36.py:1475-1479 tests staleness at the mapped mark. v1.1:94 and G3 (370-371) test at t; R-S3-E02: "the wall clock never admits a close 47 wall minutes old". Fix A: staleness at wall t (B's value: 0, flags 0). B unchanged.
R-S9-6 K2, 25 cells at i=211 (12:06). Chosen R3: O(t) is undefined at a closed wall minute, and every feature using it is invalid there. Both change (30 cells each). O(t) is an instant value like C.3, C.4 and F10.7, so R-S5-A4's reason applies in its own terms: a closed-time update is a skipped-time state, and FD3a keeps such states out. v1.1:85 and 392 define as-of and O for states the protocol admits; this one it does not. A's copy of the 12:05 mark is the "copied halt-time state" R-S3-E17 forbids. The raw record shows why: a cancel [market data removed] s after the halt, [market data removed] ticks at a [market data removed]-tick spread on [removed].
R-S9-7 R-S9-6 carries to every quantity computed from a closed-time book state, on both sides: (i) sigma_ZL: a closed wall minute has no valid mid, so an interval with an end there leaves the pool (the 68 minutes 12:06-13:13 of the 4 early-close dates; 278 intervals to 210); (ii) L1.3: a fit sample at a closed wall minute leaves the fit; (iii) any other consumer of a wall-minute book state (Dbar-type references): the fixers list them and apply this rule. Reason: E33:F31 and its review say these minutes leave sigma and Dbar ("keeps sigma and Dbar free of 68 copies of a halt state"). That held on ZM because its post-halt state was invalid; on ZL it failed by a difference in the data, not by any decision, and both sides compute it alike, so no comparison could show it. Effect: sigma_ZL +0.14% to +0.62% on 78 dates; C.6, L2.7-L2.9 and the TB barrier move there; both feature trees and the labels rebuild. Bars are not touched: a fixer reports whether any closed minute enters the sigma_ZS or sigma_ZM pools, for the lead to rule.
R-S9-8 K1, 13 cells: L1.4 at i=0 on an FD2 axis. Chosen (b), by RULES36 rule 8: L1.4 is written as a difference of L1.1 values, zC30(t - 5 min) is L1.1 at t - 5, and R-S3-FC19 at that instant finds no bar on D usable, so L1.4 is invalid (A's value, 0). Fix B (featB36.py:242-245). R-S3-FC19's stated reason, "no real-data value changes", did not hold on these 8 rows; it is corrected here.
Review rulings (MathReview, CodeRead_Feat, CodeRead_Lab, CodeRead_Rest; session 10, written 18:13:57 MST 2026-11-04).
R-S9-9 Window values at closed marks (MathReview F1; CodeRead_Rest S1, N8; CodeRead_Feat N1). Chosen: E18 (R-S3-AGREE) and E33:F30/F31 stay. A window at a closed mark is the window ending at the halt, on A and B alike. No code change. This covers the references vbar, obar5/15/30, sbar15, rbar15 and lam_med, and the window features at closed rows (F10.1-F10.6, F10.8-F10.12, C.5, L1.7), which sit on excluded dates only. Reason: R-S3-E17 and F31 draw this line ("only windows and their sample points map to the axis"). No closed-time update enters such a window, so R-S9-6 and R-S9-7, which remove closed-time book states, do not reach it. E.32:66-67 names "the minute marks 08:35-13:13 of the 20 trade dates", and skipping marks would be a new rule (E18). R-S9-7 (iii) "Dbar-type" therefore means references built from a wall-minute book state, not window sums. Correction: the words "no trailing reference" in the effect sentences of R-S3-E17 and R-S5-A4 are wrong for window references. Each of the 4 early-close dates gives the next 20 dates 68 copies of its 12:05 window (68 of 5,580 samples, 1.2%), and Vbar at the same minute of day (12:06-13:13) takes the copy as one of its 20 values. Measured size: sbar_15 on 2023-12-22 is 339.546, against 337.554 with the copies excluded (values from MathReview F1; 0.59% by arithmetic, where the report says 0.7%), on up to 80 OOF dates. Disclosed in the return.
R-S9-10 Silent feed gap (CodeRead_Lab SF-L1). No date ruling and no code change; the label text stands (a record-free stretch is not "marked bad", E.32 line 335). Counts-only scan by CodeRead_Lab, review/code_read_scratch/Lab/gaps.csv (796 dates, sha256 114a7e76cc4efa49...): on the 746 non-excluded OOF dates the longest record-free stretch of the front inside 08:35-13:13 CT is 207.248 s (2023-06-21, from 11:51:32 CT, 7,694 updates that session); 3 dates exceed 60 s, 1 exceeds 120 s, 0 exceed SF-L1's 15-minute trigger. First record at most 2.49 s after 08:35, last at most 5.99 s before 13:13. No date has 0 updates, so N-L2 (empty front on a non-excluded date) does not occur on these dates. On the 50 excluded dates, 3 exceed 300 s, all 4,079.7 s from 12:05 (the 3 OOF half days). SF-L1's optional book_stats fields are not taken.
R-S9-11 Readings recorded, no code change. (a) OFI's left edge (CodeRead_Feat N2): the first term in (t - k, t] uses update n-1 at or before t - k (standard OFI, E33:B-WIN-1/FA-1 under R-0). (b) Junction instant (MathReview N1): the instant shared by two open intervals is the earlier interval's end for an instant sample, and a bar-stamp mark at the junction is the later interval's first minute (E33:FA-1/F01). A and B differ only for a record stamped exactly at an interval bound; the full compare decides the realised data. (c) L1.4's lagged term is the value as known at t - 5 (R-S9-8), at i = 0..4 on the 8 single-interval dates (CodeRead_Feat N3). (d) R-B3-F2: a QI1s mark is invalid when the state as of t - 1 s lies before t's interval opened, even with a change inside the last second (MathReview N2). (e) INTERFACE36 3.2 "fill times" are the instants u + L, not the fill update's ts_recv (MathReview N4). (f) R-S8-1: no objection from MathReview (N3).
Other NOTEs in the four reports: no change. Checks they ask for, counts only, at the B7 close: updates_crossed_or_locked_good summed over the 796 _excl files is 0 (N-L1, E33:L03); records_zl > 0 on all dates (CodeRead_Feat N6); definition found on all dates (CodeRead_Rest N10). N-C1 is a condition on the Part E runner, not a check made here: see R-S11-7. N-L1 is closed by R-S11-4, R-S11-6 and R-S11-9, not by "no change".

### Session 11 rulings (lead, written 00:23:18 MST 2026-11-05)
R-S11-1 FixCoderA3-1, -2, -3 (work/FeatureCoder_readings.md, "R-S9 fix") and FixCoderB4-1, -3, -4, -5 (work/FeatureCoder2_readings.md, "R-S9 fix"). Accepted as written. Each states that no real-data value depends on it, or that the rebuild's full compare would show it if one did; the r4full compare is the check (target 0 cells, 0 keys), and any cell it finds reopens the reading it touches.
R-S11-2 FixCoderB4-2 ("usable" in R-S3-FC19 at t - 5). Chosen (a), the threshold: a bar stamped on D at or before u - 1 min, u the lagged instant. This is not the stricter reading, so it is logged as a choice against rule 8's default. Reason: FC19 says "before that", which names one moment on the date; G3 makes only a stale ZS or ZM invalidate and those stay tested at every sample by the sample check; (b) would add a ZL staleness test no protocol line has, on rows R-S9-11 (c) does not name. A's reading is checked against B's on the 8 FD2 dates by r4full; if the two disagree on any cell this ruling is reopened before the freeze.
R-S11-3 (B3Full, Run r5; written 00:55:00 MST 2026-11-05) r5full is the compare R-S11-1 and R-S11-2 call r4full: 796 dates, 209,348 rows, 0 cells; 816 _day dates, 0 fields. So R-S11-1 and R-S11-2 stand. L1.7 and L2.1-L2.6 at i = 211 of the half days are non-zero on A and B alike: they do not use O(t), so R-S9-6 does not reach them; their roots are fresh at 12:06 under P0.3 on the wall clock (R-S9-5). All are on excluded dates, row_ok 0.
R-S11-4 (B3Full step 6) The check "updates_crossed_or_locked_good summed over the 796 _excl files is 0" in the Review rulings was worded from CodeRead_Lab N-L1 and is wrong for that field: lab36.py:345-346 counts every good update of the loaded stream, not the session (39,885 over 796 dates). The field is report-only and stays. The check is replaced by B's session_crossed_or_locked (labB36_book.py:132), read over all 796 dates.
R-S11-5 Full labels on B, before C1. B3's 20 dates hold no half day and no FD2 date, so the two label builders have never been compared there, and only B holds a session-scoped crossed count. The lead therefore builds B's labels on all 796 OOF dates (work/lead_s7/run_chain_LT_s11.sh, B's existing label tree 2f79e9945403, sigma features:a7a3cff0a685) and compares them with A's by compare_b3.py, labels and excl families, which save agreement counts and mismatch locations only. Same standing as R-S9-3: P1.2 and RULES36 rule 4 forbid statistics and fits, not values on disk. No label statistic is read. This goes beyond B3's 20 dates; a disagreement it finds is ruled like any other.
R-S11-6 (r5labfull, written 01:03:42 MST 2026-11-05) A's and B's labels on all 796 OOF dates: 0 of 3980 (label, date) tables disagree in any cell (rows 209,348 / 197,408 / 173,528 / 209,348 / 197,408 for F15, F30, F60, T15, T30, 0 with a mismatch). This includes the half days and FD2 dates B3 never held. _excl: every count field agrees; exclusion_reasons differs on 25 pairs, 5 dates x 5 labels (2021-04-08, -09, -12, 2021-06-30, 2022-07-01): A ['after_roll_day', 'roll_day'], B ['roll_day']. Both exclude the date; report text only; no value depends on it; no change. B's session_crossed_or_locked: 21 updates on 6 dates (2021-06-30 11, 2021-09-30 3, 2021-11-24 1, 2022-08-12 4, 2023-06-16 1, 2023-11-08 1). So N-L1's "should not occur" fails on these dates and its post-hoc check is not 0. E33:L03 (locked) rules a crossed good update inside a span does not remove the row, and both codes agree on every cell. Size to be measured: MathRecheck lists each crossed state and whether any row's price lookup lands on it. The result is ruled at the B7 close.
R-S11-7 (PipelineRecheck SF1; written 01:35:25 MST 2026-11-05) N-C1. cost36 has no production caller (only pipeline/tests/test_cost36.py); search36, run_search36 and select36 contain no latency logic. The P6.4 runner does not exist: it runs after the test list is hashed (v1.1:487, prompt D2 and E1), so it is written only if Tier A is not empty. It is new code that reads frozen outputs and changes no frozen module, and it is hashed in or beside reports/stage_e36_finalists.md before its first run. It must take each trade's exit decision tau from the frozen label rows (E33:K07), never call a barrier search or an m0 rule through cost36, and assert cost36's limit_px orientation (CodeRead_Lab N-C2). Its output enters a verdict, so it gets the independent check of D5.
R-S11-8 (PipelineRecheck SF2) Two A-vs-B differences no real discovery date exercises; both codes stay as they are, because a change would rebuild the same values. (a) A bar stamped in closed time: B drops it (barsB36.py:40-41); A's sigma_bar (feat36.py:1113-1118) has no open-time test and would pool it. The protocol's side is B's: such a bar is not a bar usable under rule B at any open mark, the reading FixCoderA3-1 (b) applies to staleness. Real data: zs_wsok and zm_wsok true at 0 of 68 closed marks on the 4 early-close dates (PipelineRecheck count); sigma_ZS, sigma_ZM moved on 0 dates (B3Full). (b) FD2 bridging after a roll: A always prepends the previous date's records on an FD2 date, so a window holding two ids is invalid (G2); B bridges only when both dates share the ZL front. The protocol's side is A's, by G2 and rule 8. Real data: r5full 0 cells on all 8 FD2 dates. A is production. Condition on any later stage that runs this pipeline on other dates: before its one read, count closed-time ZS and ZM bars on its early-close dates and FD2 dates that follow a roll, and report any case. Carried to the return.
R-S11-9 (MathRecheck N3, 1.9; closes R-S11-6 and PipelineRecheck SF3) The 21 crossed states, reproduced by a raw scan, none locked: 3 are opening-millisecond transients (69-75 ms after 08:30:00, before any grid instant); 18 fall in the first 10 s after an 11:00 release on 3 dates. No point lookup lands on any (the mid at t, the entry at t + L, the FH exit at t + h + L). The TB spans holding the 18 belong to rows inside the rule-3 band of that release, so they are not rows; the TB exit at tau + L is bounded the same way (MathRecheck's argument, tau not read). Under E33:L03 a crossed good update removes no row, and P3.4 ignores undefined mids. No realised effect on any row of any label. No change. N-L1's "should not occur" is wrong as a statement about the data and is disclosed.
R-S11-10 (PipelineRecheck SF4; MathReview N7) Corrections to the effect sentences, the rulings themselves unchanged. R-S9-9 "on up to 80 OOF dates": exactly the 78 OOF sigma dates (18 + 20 + 20 + 20). R-S9-7's effect also reaches the L1.3 fit (l13 changed on 38 dates, 37 with a feature row) and P8 G5's volatility terciles (search36.py:813, select36.py:428), through the same _day value.
R-S11-11 (MathRecheck N1) At the closed wall minute i = 211 of a half day, L2.1-L2.6 read S(t) and M(t) as of the wall t (the 12:04 bar, fresh at 12:06) with the k-minute sample instants on the mapped position (12:05 - k), as R-S9-9 reads sample points. Verified by hand on 2023-11-24. These rows are on excluded dates; no value that reaches a search row depends on it.
R-S11-12 (re-check close) Hand checks: MathRecheck 300 of 300 feature cells agree with A and B, 72 moved from the old tree exactly where the rulings say; sigma_ZL on 3 changed and 4 unchanged dates; L1.3 fit on 7; 18,396 label cells on the 2 B3 sigma dates. No real case exists for R-S3-E88, R-S5-A1, R-S5-A2, R-S3-E16 (no bad update in open time on the dates loaded, no two-id date); R-S3-E11 was reached as a value only on a set that does not discriminate, so LT1's truncation test stays its evidence. Carried to the return. PipelineRecheck: GO, conditional on LT1, LT7 and LT8 meeting their targets; SF1 to SF4 are closed above, except that line 3's DRAFT status and the placeholder at line 388 close when the file is finalised.

### Session 12: B7 close (lead, written 04:09:46 MST 2026-11-05; no outcome read)
R-S12-1 Results at the freeze, by file pointer (PipelineReview SF2; PipelineRecheck condition 1). work/ is reports/stage_e36_briefs/work/. Final codes: A features bf1ff5ecb006, A labels 04a866e75225, B features a7a3cff0a685, B labels 2f79e9945403.
- LT1 A r5a: 200 of 200 pass, 0 columns outside G7, 0 draws with rows after t (work/b4_runs/LT1_r5a.log; DERIVED/b4/lt1/r5a/).
- LT1 B r5b: 200 of 200 pass, 0 columns outside G7; B writes rows after t on all 200 draws, reported only, as in the timing run (work/b4_runs/LT1_r5b.log).
- LT7 r5a: 0 failures on 3,920 decision checks, 195 decided-trade fills, 784 both-side fills, 578 fill-vs-table checks and 392 entry_ok checks; 0 missing inputs (work/b4_runs/LT7_r5a.json).
- LT8 recompute A r5a: 200 of 200 pass, no failed draw; run 2 changed 3,058 column cells, all in L1_1-8 and L2_1-9 (DERIVED/b4/lt8/r5a/summary.json; work/b4_runs/LT8_r5a.log).
- LT8 count r5: 796 dates, 122 of 209,348 grid minutes by ts_event, 0 by ts_recv, unchanged from r3, so R-S9-4 stands (work/b4_runs/LT8_count_r5.json).
- LT11 A and B r5: 796 dates, 209,348 rows, 0 violations, flag-0 row shares F09c 0.24795 and F09p 0.15178, A and B identical (work/b4_runs/LT11_A_r5.json, LT11_B_r5.json).
- LT2 r5full: 796 dates x 5 labels on both sides, 1,465,470 kept rows and entry minutes, 0 violations, 0 unexplained, 0 calendar-disagreement dates, 0 bad feature t_ns on either side (work/b4_runs/LT2_r5full.json).
- DC3 r5: byte-identical to r3 and r2, which closes E67 on the final A code (work/DataCounts/dc3_counts_r5.json).
- Agreement: r5full 0 cells and 0 keys, r5labfull 0 of 3,980 tables (work/B3_agreement.md "Run r5").
- Tests (work/b7_close/): main suite 1 failed, the known tests/test_h6_rod_run.py::test_the_lead_set_constants_and_the_cli_refuses_a_wrong_freeze_sha; 8,113 passed, 8 skipped, 3 xfailed. pipeline/tests 539, tests_b3 12, tests_b4 92, implB/tests 169, lead tools 56, all passed.
R-S12-2 Two reads of the label store before C1, with R-S9-3's standing (P1.2 and RULES36 rule 4 forbid statistics and fits, not values on disk). (a) LT2 ran on the full store before C1, not after it as work/B4_leakage.md "Pending" had planned; no protocol text sets that order, and a failure found now costs no trial. It reads only i, t_ns, entry_ok, row_ok and span_end_ns, and saves counts of rows and violations. (b) search36.load_tables ran over the final stores on all 5 labels (work/lead/dry3/dry_load.py), so every check the search makes when it loads a table was tried before registering; all 5 passed. It printed pass or fail, shapes and fingerprints only. Neither computed nor printed a class share, a mean, a net or a fit.
R-S12-3 R-S9-3's hash check, made concrete. The label manifest holds the code files' sha256s, not table hashes. So at C1 the check is: build_labels36.code_identity() equals the manifest's code_sha12 and code_files; every (label, date) DONE marker carries that sha, on TB labels with the manifest's sigma source; no table file is newer than r5labfull's compare; and a sha256 list of every label and feature table is written at C1 as the reference for later checks. The C1 record states the result.
R-S12-4 LT8's recompute ran on A, the production code; the protocol's text (v1.1:450-454) asks it of the pipeline's features. On B the recompute ran on 3 draws only at r5 (smoke_s11, 3 of 3), and LT1 r5b covers B's truncation on all 200 draws. This is logged so that R-S12-1 is not read as a B result for LT8.

End of the readings: nothing is added after C1 (P0.2).
