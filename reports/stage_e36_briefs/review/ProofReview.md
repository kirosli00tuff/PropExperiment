# ProofReview (Stage E.36, pre-proof review of P8, the P4.2 generator and the proof runner)

Reviewer: ProofReviewer-FableXHigh (Fable 5.1, xhigh), fresh context, wrote none of the code. Brief:
reports/stage_e36_briefs/briefs/brief_ProofReviewer.md plus the lead's notes of 19:49 PDT. Review window 2026-10-29
19:50:18-20:05:18 PDT (times from `date`, America/Vancouver). RULES36 rule 1 kept: no E.31/E.33 outcome file, no implB/.
Production folder /mnt/large-storage/market_data/PropExperiment/derived/e36/proofs/ does not exist (checked 19:58 PDT);
no production seed was run. Throwaway work: seeds 9201-9203 at n_oof 150, one process, nice 10, under
/tmp/claude-1000/-home-kiros-li-Documents-GitHub-PropExperiment/75d1576b-ef65-416a-9a3f-7c9d779bf662/scratchpad/proofreview/
(pytest_proofs.log, null_probe.py, null_probe2.py).

Objects reviewed at these hashes (sha256sum 19:58 PDT; equal to the "final" hashes in work/ProofCoder_readings.md):
synth36.py 1eb9d7c0a144d579..., run_proofs36.py 2ac005a950fcb68d..., select36.py 00214d5780f098b6...,
ProofCoder_calibration.json 3abbacd787b0e6dc.... Tests: `uv run pytest -q -p no:cacheprovider tests/test_synth36.py
tests/test_run_proofs36.py` -> 42 passed in 12.1 s (19:56:20 PDT).

Counts: BLOCKING 0, SHOULD FIX 1, NOTE 9.

## Findings

### BLOCKING
None found.

### SHOULD FIX

SF1. The thread cap is enforced by code inside the search pool but not in the run_proofs36 parent process.
- Where: run_proofs36.py:42-43 (`import select36`, `import synth36` -> numpy is loaded) against run_proofs36.py:477-478
  (OMP/OPENBLAS/MKL_NUM_THREADS set to 1 inside main(), after the import). OpenBLAS reads the variable at load time, so
  the parent's own numpy keeps the default thread count; the variables do reach the run_search36 children (inherited
  environment), and run_search36.py:16-17 sets them before its own numpy import.
- Protocol: E.32 P5 (lines 547-549: "processes x threads <= 8 at any time"); brief check 3 "thread counts (at most 8 in
  all)"; CLAUDE.md compute limits.
- Failure scenario: between searches the parent generates a seed (synth36.write_seed, about 3 s: l13_fits' lstsq on
  about 2,800 x 2 matrices, cumsums, medians) and runs select36 (corrcoef on 796-point series). These calls are small
  and in practice single-threaded, so I expect no measurable effect; but the "at most 8 threads in all" statement
  rests on the shell environment, not on the code, and a future BLAS build that threads small lstsq calls would break
  it unnoticed. No effect on any proof value (numpy results do not depend on the BLAS thread count here).
- Fix (launch command only; no pipeline edit, so no hash change and no rerun implication): prefix the command with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`, i.e.
  `... bash -c 'OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 nice -n 10 uv run python ... '`.
  The code fix (move lines 477-478 above line 42) belongs to a later edit, if ever, because it changes a hashed file.

### NOTE

N1. The null-signal test is a marginal test. test_synth36.py:350-363 (`test_null_features_carry_no_signal`) checks
|corr(feature, 15-minute mid move)| < 0.035 per column on one full null draw. It would catch a one-minute look-ahead in
any path feature (corr about 0.26) or a second column wired to the plant (corr about 0.19 at the calibrated beta), but
not a joint or small leak. The null's safety rests on the construction (independent PCG64 streams, synth36.py:220-227;
a martingale latent price, build_path 300-313; every non-path feature from its own stream, make_features 395-491), which
I verified line by line (section "Checked and found correct"), and on my probe: on seeds 9201 and 9203 (null, 150 OOF
dates) the in-sample R^2 of N_long - N_short on the 43 features equals the date-block permutation baseline (0.0085 vs
0.0108 +- 0.0018, z = -1.3; 0.0104 vs 0.0126 +- 0.0030, z = -0.7) and the out-of-sample correlation (fit on even dates,
evaluate on odd) is -0.033 and +0.0006 with negative OOS R^2. Record for honesty: my first probe used an i.i.d.
permutation baseline and reported z = 23; that baseline is wrong for overlapping 15-minute labels and window-sum
features, and the date-block version above is the valid one. Suggested later addition (a test file, not hashed by the
run, so no rerun): a date-block permutation or OOS check of the kind above.

N2. Calibration provenance. ProofCoder_calibration.json's `generator_sha256_at_calibration` (eaf77385...) names an
intermediate file: the calibration process loaded 0a46b24e... (its note says so) and the final file is 1eb9d7c0...
(`generator_sha256_final`, equal to synth36.py on disk now). Does the recheck cover it? Yes. The calibration's
objective is synth36.oracle_sharpe(seed, beta) = make_path + make_labels("F15") + oracle_fh (synth36.py:864-869), and the
recheck re-ran exactly that function for all 60 check seeds under the final code with max |difference| = 0.0 against
the values the calibration process stored. Sixty bit-identical 796-day Sharpes rule out any arithmetic change on that
path; the pinned beta is what the production run uses, and its validation (check mean 0.3530, se 0.0046, target 0.35)
holds under the final code directly. The 60 calibration seeds were not re-run, but they exercise the same function
with other seeds, so nothing is left open. Fix: none in code; the lead's readings file should name 1eb9d7c0... as the
binding generator hash and mark the `_at_calibration` field superseded (the JSON's own note already says so).

N3. Counting rule and the double-interruption hazard. A fold started twice without finishing is marked failed at plan
time (run_search36.py:134-138, `read_attempts >= 2`; E.32 P5 lines 568-573) and the configuration is finalized as
failed (search36.py:957, stats.json `failed: true`, `errors` by fold). select36.load_root turns that into x = None
(select36.py:405-406), evaluate() fails every gate (132-140), and the summary shows it in the seed row ("failed fits:
n"), in the "Seeds with at least one failed configuration" line with configuration and folds, and in the counts: a
null seed with a failed configuration counts against the null proof, a planted one never counts toward the pass count
(run_proofs36.py:374-380, 400-410; test_summary_reports_failed_fits_and_counts_them). This is E.33's compiled P12,
stricter than P4.2's literal event "Tier A non-empty" in both directions (conservative), and visible. The hazard the
author names is real: the operator killing the run twice inside one fold fails that configuration and so counts a
null seed against the proof. Two launch-procedure additions: (a) before any resume, confirm no instance is alive
(`ps -eo args | grep -E "run_proofs36|run_search36" | grep -vc grep` must print 0; a second live instance would start
the same pending folds again); (b) a worker killed by the OOM killer is one interruption (run_search36.py:251-257,
rc 4) and a second one fails the configuration, which P5 says counts toward P10's two-failure stop.

N4. TB30 barriers are checked once a minute at the B points (synth36.py:558-566; E.33 ProofReview N4 carried over as
E33 P16), so the synthetic barrier fires less often than a tick-level path would; ProofCoder-1's b / sigma_30 = 1.00
(against 1.08 on the standard numbers) works the other way. T30 is not the proof's carrier (on the author's seed 9003
no T30 configuration passed G2; all 10 F15 did), and the pass rule is "F15 or T30". No action.

N5. The oracle's class means mu_k are the P3.7-weighted means over all rows of the seed (synth36.py:710), in-sample for
the oracle; it is an anchor, not a ceiling (E.33 N3; the author's seed 9003 shows a fitted 0.3448 against the seed's
oracle 0.3302). The oracle's spread across seeds is SD 0.037 (calibration JSON), so individual planted seeds carry
oracle Sharpes of roughly 0.28-0.42; the per-seed binomial of P4.2 already allows for that.

N6. Spread support folded at 5 ("5 or more": 44 of 11,120 states up to 18 ticks) understates the mean round-trip cost
by about 0.008 tick (author's figure, consistent with the JSON's pooled shares); C.3 = min(s, 5) is unchanged.
Negligible; no action.

N7. The summary's failed-fit detail prints fold numbers only (run_proofs36.py:234-242, 319-325); the error text (for
example "interrupted twice ...") stays in the configuration's stats.json. Enough for the proof record; no action.

N8. run_proofs36 hashes itself (HASHED, run_proofs36.py:57-58; code_hashes 115-123), so any edit after launch, the
summary text included, refuses the resume and forces a new --proofs-dir with all 40 seeds (compiled P14). The author
says so; the lead should treat B5_proofs.md wording as frozen at launch.

N9. The 400-null-Sharpe SD (run_proofs36.py:287-316) centres each configuration on its mean over the 20 seeds and
prints both the population SD (reference 0.0345 = sqrt(19/20) x 0.0354) and the df-corrected SD (reference 0.0354),
over all series and over non-constant series; constant no-trade series enter as Sharpe 0 and are counted. This is
E.33 N2's refinement and matches P4.2 (E.32 lines 523-525). No action.

## The lead's three generator readings (my view; the lead decides)

(1) Touch spread from the B3 book states (ProofCoder-2). Agree. Protocol 0.5 (lines 121-126) says the standard numbers
are "[quote removed: 16 words]", and the brief allowed a
book-state measurement on the 20 B3 dates. measure_spread36.py computes spreads and counts only (its docstring, line 7;
zl_spread_b3.json holds counts, shares and equal-shares, nothing dated forward), within RULES36 rule 4. The marginal
(0.308 / 0.542 / 0.129 / 0.017 / 0.004, mean 1.866, pmf recomputed from SPREAD_COUNTS) and the keep probabilities
(0.4648, 0.4936; keep_prob solves p + (1 - p) sum pi^2 = measured equal share, so the marginal is preserved at every
point) are what the code uses (synth36.py:134-163). Keeping the 1-second persistence matters: C.3 at t informs the entry
spread at t + L in the data as well. Dropping the minute-scale persistence (0.496 vs 0.406 independent) can only hurt the
planted proof and cannot create a null false positive: spread information is sign-symmetric, and with p_+ = p_- the
P3.5 EVs satisfy EV_long = EV_short < 0 because N_long + N_short = -(s_entry + s_exit) - 2f < 0 on every row. My probe
agrees: corr(C_3, sign(N_long - N_short)) = 0.0004 on the null seed. A wider measured spread than the planning 1.0 tick
raises costs (2.74 ticks a round trip with f), which the calibration absorbs through a larger beta; the proof's G2 and
Sharpe targets stay as the protocol states them.

(2) Volatility: a martingale matched at h = 15 (ProofCoder-1). Agree, and the reasoning is the right one: the five
standard numbers imply a variance ratio of 0.80 at 60 minutes, so matching all five needs mean reversion, and a
sub-diffusive mid is predictable from its own past, which makes every path feature (L1, L2.7-L2.9, F10.4-F10.6,
F10.12) carry reversal signal under the null, contradicting P4.2's "no feature carries signal". Among martingales the
anchor horizon is a free choice; h = 15 is the calibration label's horizon and gives (my recomputation) 5.27 / 11.77 /
20.37 / 28.80 / 40.73 ticks at h 1 / 5 / 15 / 30 / 60, i.e. +6.6% at 60 minutes, which no proof label uses. The
alternative (a), h = 1 (E.33's choice), would give sigma_15 = 21.4 (+5%) and a slightly larger edge per trade at a
fixed oracle Sharpe; (b) is the more conservative for G2, as the author says. The log-volatility constants (LOGVOL_SD
0.20, PHI 0.90) make E[sigma_D^2] x 15 + 1/6 = 20.37^2 exactly (recomputed: 414.9369 both sides).

(3) The plant on F10_1 as a 5-minute-memory AR(1) state, with OFI_15 and OFI_30 independent noise (ProofCoder-4).
Agree that it honours the declaration: F10_1 is the only column that carries z (synth36.py:459; F10_2 and F10_3 from the
`ofi` stream at 460-462), and the planted drift over minute j is beta z_j with z_j known at t_j (build_path 300-313;
test_plant_drift_uses_only_the_current_z). Nested windows would spread the plant over three declared columns and change
what the proof tests. The derived information in path features under the plant (past mid changes correlate with the
persistent z) is disclosed in the summary header, as E.33 N1 accepted. Two remarks: the real F10.1 is a window sum over
5 minutes normalised by a trailing mean of |OFI_5|, whereas the plant is an AR(1) state divided by E|z|; the author's
reason (the true class probabilities are then a function of z_i alone, so the oracle is exact) is sound. The clip at
+-5 touches |z| > 3.99, about 6e-5 of rows.

Other readings: ProofCoder-6 (conditioning the oracle on s(A_i)): agree; it raises the oracle at a given beta, so beta
is smaller and the planted proof harder. ProofCoder-7 (N 1038, printed figures explanatory): agree; b_test_at(1038) =
0.1669670873964729, rounding to the pinned 0.166967. ProofCoder-8 (manifest hashes every executed repository module):
agree, stricter than E.33. ProofCoder-9, -10, -11: agree.

## The launch command (the lead's questions)

Command (ProofCoder_readings.md, "Launch"): `setsid nohup bash -c 'nice -n 10 uv run python .../run_proofs36.py
--max-procs 8 --lgbm-threads 4 >> .../proofs36.log 2>&1; echo "rc=$? ..." >> ...' > /dev/null 2>&1 < /dev/null &`.
- Threads. run_search36.run_search (run_search36.py:222-231) submits a task only while `used + thr <= THREAD_CAP` (= 8,
  line 38), with thr = 1 per LOGIT fold and 4 per LGBM fold (threads_for, 97-98; LightGBM gets `num_threads: threads`,
  search36.py:471, and the workers inherit OMP/OPENBLAS/MKL = 1). So the pool holds at most 8 compute threads at any
  time (8 LOGIT, or 2 LGBM, or 4 LOGIT + 1 LGBM; tasks are taken strictly in order, so an LGBM task at the head waits
  for 4 free units). What it really uses beyond that: the run_search36 coordinator (waiting; finalize() is
  single-threaded numpy with the variables set before its numpy import) and the run_proofs36 parent (idle during the
  search; see SF1 for its own numpy between searches). Memory: MIN_AVAILABLE_MB 2048 stops submissions (rc 3) and lets
  running folds finish; the author's measured 0.56 GB per worker projects to about 5.5 GB at 8 workers against 12.1 GB
  available at 19:56 PDT.
- Run once per code hash. check_manifest (run_proofs36.py:140-162) runs before the first seed and writes
  run_manifest.json with the sha256 of the pipeline closure of the entry modules (synth36, select36, run_proofs36,
  search36, run_search36, cal36, data36, guard36), p7_final.py and p7_thresholds.py, every repository module outside
  pipeline/ the run imports (screening/stage_e_verdict.py, funnel/multiple_comparisons.py, the E.31 library), the
  engine's PIPELINE_SHA, library versions and uv.lock, N, n_oof, the 20 ids, beta, the plant feature and the generator
  constants; any difference on resume is a SystemExit. test_manifest_pins_code_and_settings mutates each class and
  asserts the refusal.
- Resume. The same command: run_seed skips seeds with selection.DONE (186-188); write_seed returns at synth/DONE;
  run_search36 re-plans from the fold and configuration DONE markers; selection is recomputed only for a seed whose
  search finished but whose selection.DONE is missing. The manifest appends a `starts` record per start.
- Interrupted twice. See N3: the configuration fails, fails G1, is visible, counts against the null and never toward
  the planted pass. Before resuming, confirm no instance is alive.
- Default seeds: the 40 interleaved 1, 101, 2, 102, ... (DEFAULT_SEED_ORDER); production refusals (449-461) block any
  other size, kind, N or subset without --allow-partial. --expected-n is 796 for production (198).

## Checked and found correct

P8 in select36.py against protocol v1.1 P8 (lines 537-554) and E.32 P8 (740-787):
- G1 (157): trade count >= 1.0 x 796 and dates with a trade >= 0.5 x 796, integer comparisons. G2 (158): total net /
  trade count >= 0.50 ZL tick (E33:Q2). G3 (161-168): deflated_sharpe_ratio(sharpe, 796, 1038, 1/795, skew, raw
  kurtosis) with the harness's positional order (observed_sharpe, n_observations, n_trials, sharpe_variance, skewness,
  kurtosis; funnel/multiple_comparisons.py:81-88, raw kurtosis per its docstring); moments() returns the population SD,
  skew and raw kurtosis (screening/stage_e_verdict.py:178-188); DSR > 0.95 strict; an undefined DSR fails. G4
  (94-99, 170-173): se = sqrt((1 - g3 SR + (g4 - 1)/4 SR^2)/(T - 1)); SR - se >= b_test with b_test unrounded from
  p7_final (77-91): max(3.0/sqrt(870), required_sharpe(N, 870, 1/869, 0, 3.0)), asserted to round to 0.166967 at N 1038.
- G5 (181-209): (a) quarters Dec-Feb, Mar-May, Jun-Aug, Sep-Nov named by first month, 9 of 13; (b) total > 0 and the
  largest month <= 25% of the total; (c) leave-one-month-out t = mean/SD x sqrt(n) with the population SD
  (t_stat -> harvey_liu_zhu_verdict, funnel/multiple_comparisons.py:124) >= 2.5 for all 39 months, undefined fails
  (E33:Q5); (d) terciles of sigma_ZL(D) ascending with ties by date, ranks 1-265, 266-530, 531-796 (120-124). strict
  asserts 796 dates, 13 quarters, 39 months.
- Ranking (223-231): round(SR, 4) half-to-even descending, fewer trades (same T so trades per date), LOGIT before LGBM,
  set index C 1, P 2, B 3, L 4, shorter h, FH before TB, P7.1 grid order, then id. Tier A (248-260): rho <= 0.70 with
  every taken, stop at 3, undefined rho never qualifies (E33:Q6). Tier B (263-291): continues from the last examined
  position (E33:Q3, R-L8), gates ignored, skips failed and constant, fills with the highest-ranked defined series and
  reports their correlations. Failed configurations fail every gate (132-140) and sort last. BH at q = 0.10 (376) and
  q = 0.05, Holm, PBO and reference thresholds are under "reports" with the note "never gates".
- REUSE.md: one `# E36 CHANGE` (the q = 0.10 report); every other hunk is a P0.4 substitution, a P7.2/P8 value or
  infrastructure; make36 --check equality recorded.

The generator (synth36.py) against P3.3, P3.4, P3.6-P3.8, P4 G4 and E.32 P4.2:
- Calendar from cal36 (191-216): 816 trade dates, 20 burn-in as history, P1.4 exclusions, rule-3 release instants,
  C.7 from expiry_trade_dates, C.10, C.15; t0 = 08:35:00 CT; grid i = 0..277-h (test_schema_and_engine_load compares
  t_ns with cal36.grid_ns). 43 columns in INTERFACE36 order (101-111); G4 clipping set matches P4 G4 (109-110),
  L1.4/L1.6/L1.8 from the clipped L1.1.
- FH15 (544-552): N_long = bid(B_{i+15}) - ask(B_i) - 0.880, N_short = bid(B_i) - ask(B_{i+15}) - 0.880, y by sign,
  "both positive" asserted. TB30 (553-574): m0 = M(B_i), b = 1.0 sigma_ZL(D) sqrt(30), first B_{i+k} with |M - m0| >= b
  else the vertical, exit fill at C_{i+k} = tau + L, both-barriers asserted. entry_ok (575-580): date not excluded and
  the closed span [t, t + L + h] misses every [R - 2 min, R + 30 min]; row_ok = entry_ok (both sides always quoted, no
  limits, flags 0); weights by the P3.7 interval-overlap rule (503-528, cross-checked against lab36 in the tests);
  span_end = exit time; mid_move reported only.
- sigma_ZL(D) (255-262): population SD of the 1-minute mid changes at the 279 A marks of the 20 previous dates, NaN on
  the burn-in; written to _day/<date>.json and read by the TB barrier and G5 (d) as on real data.
- Null: build_path (300-313) is a martingale at beta = 0 (the three sub-steps carry sigma_D sqrt(1/60), sqrt(1/60),
  sqrt(58/60) and independent N(0,1) draws); every feature at minute j uses columns <= j of its own date and whole
  earlier dates (rolling_z windows t-k..t-1, l13_fits on dates d-10..d-1, C.5 and F10.12 references on dates
  d-20..d-1, dm[j] = M(A_j) - M(A_{j-1})); z, ofi, sv noise, book, ctx, leaders, volume and level come from separate
  SeedSequence children (220-227), so no feature shares a draw with a future increment; no label field enters a
  feature. The mid rounding cannot leak: features see M(A_i), which fixes floor(X) but leaves the fractional part
  uniform, and the 1 s step to the entry at B_i has SD 0.68 tick, whose wrapped-normal first Fourier coefficient is
  exp(-2 pi^2 0.46), about 1e-4. Probe results in N1.
- Plant: only F10_1 carries z (459); the drift over minute j is beta z_j (306-308) with z_j the time-t_j state; my
  planted probe (seed 9202, 150 dates) gives corr(F10_1, N_long - N_short) = 0.187 and no other column above 0.044 (the
  largest are date-level flags with about 150 effective observations).
- Oracle (604-730): drift_moments reproduces the window weights 59/60, 1, ..., 1, 1/60 and the AR(1) conditional
  variance; fh_class_probs integrates the uniform fractional part exactly and sums over the exit spread and the
  keep-or-redraw entry spread; EV = sum_k p_k mu_k with the P3.7-weighted class means; simulate_day applies P3.5's
  strict inequalities (an exact tie is no trade), one position, the 20-entry cap and the next decision at the first
  grid minute at or after the exit fill (searchsorted left). Calibration (877-903): bisection on seeds 70001-70060 to
  0.35 (0.3496, se 0.0048), fresh check 80001-80060 (0.3530, se 0.0046); neither set meets 1-20 or 101-120
  (test_calibration_seeds_are_never_proof_seeds). Determinism: streams keyed by (SEED_TAG, seed), fixed 816-date draws
  so a reduced calendar is a prefix (test_deterministic_per_seed, test_reduced_calendar_is_a_prefix).

The runner (run_proofs36.py): seeds and kinds (49-56, 114-120), the 20 ids in P7.1 order (52-53), N 1038 and the
P4.2 pass and fail counts (54-56), nice 10 and the children's thread variables (475-478), the manifest, the production
refusals, run_seed's DONE marker with the select36 hash, the summary's two tables, the per-configuration Tier A counts
of E33:R-L4 (b), the best SR_d beside the oracle, the failed-fit lines and the centred SD (above). write_summary is
re-run after every seed and lists unrun seeds as "not run".

Tests (would they fail on wrong code): test_select36 holds a boundary test per gate, se undefined, G5 (a)-(d)
including exact-share and tie cases, strict calendar, failed and constant series, funnel counts, every ranking
tie-break and Python's round, Tier A cap and correlation, both Tier B readings, empty Tier A, the q = 0.10 report and
load_root/CLI (names at tests/test_select36.py:71-486; bodies not re-read here, E.33's test_select33 plus the four
additions REUSE.md records). test_synth36 checks the spread counts against the B3 JSON and the chain's marginal and
persistence, the unbiased touch, the h = 15 volatility on 6 full draws, the trailing sigma, the FH and TB labels
against independent arithmetic, the weights against lab36, look-ahead within a date (perturb the path after minute
i0), across dates and in the plant's drift, the closed form against a 1.5-million-draw Monte Carlo, the drift moments
by simulation and the oracle's simulation against search36.simulate_date. test_run_proofs36 covers the refusals, the
manifest pin per class, the closure, the run-once skip, the stop on a search failure and the summary counts. These are
behavioural tests with computed expectations; a wrong gate direction, a wrong b_test, a wrong window end or a second
planted column would fail them. The one weak test is the marginal null test (N1).

## Not checked
- search36.py and run_search36.py beyond the lines cited (fold markers, attempts, pool, finalize, LightGBM threads):
  they are E.33's frozen engine rebuilt by make36 --check and reviewed in E.33; I read only what the proofs depend on.
- The bodies of tests/test_select36.py and the inner loop of measure_spread36.py (docstring, outputs and the JSON
  keys read; no forward quantity found).
- The E.31 library that cal36 calls; the memory and wall-time projections (the author's measurements are quoted, not
  re-run); any production seed.
