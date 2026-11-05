# SearchCoder (Stage E.36 B1) readings

Worker: SearchCoder-OpusXHigh. Files: reports/stage_e36_briefs/work/pipeline/search36.py, run_search36.py,
select36.py, tests/test_search36.py, tests/test_select36.py, tests/synth_search36.py (test helper), built by
reports/stage_e36_briefs/work/reuse/make36.py from E.33's frozen files (REUSE.md lists every rule and hunk).

Inherited readings: every `# READING S<n>` (E.33 SearchCoder) and `# READING Q<n>` (E.33 ProofCoder) in the copied
code is now cited `# READING E33:S<n>` / `# READING E33:Q<n>` as INTERFACE36 0 asks. They are E.33's coder readings,
adopted by E.33's lead (reports/stage_e33_protocol_readings.md lines 147-187, "Every other compiled entry ... adopted";
R-L7 for S11, R-L8 for Q3 and Q9; appendix sections S at lines 990-1210 and P at 1212-1330). None concerns an item
P0.4 removes (ZM MBO book, F3.4, F3.8, F4, FH05), so all apply after the substitutions. The code under them is
unchanged.

Each entry below: the text, the readings considered, the choice, why it is the conservative one. The lead decides
each before the freeze.

## SearchCoder-1. The BH report at q = 0.10 (E36 CHANGE in select36.py)
- Text: protocol v1.1 P6, "[quote removed: 38 words]" Prompt D1: "The BH report at q = 0.10 (never a gate)." E.33's select33 reports bh_holm at q = 0.05
  (E33:Q7: BH q = 0.05, Holm step-down at 0.05).
- Readings: (a) change E.33's call to q = 0.10 (its "bh_holm" key would then hold q = 0.10 BH and Holm); (b) keep
  E.33's q = 0.05 report unchanged and add a second report "bh_q010" = bh_holm(results, q = 0.10), same p-values
  (E33:Q7: p = 1 - Phi(t), no t -> p = 1, counted in m).
- Chosen: (b). The one added line is marked `# E36 CHANGE` in select36.select(); the bh_holm function is unchanged.
  The q = 0.10 output also carries Holm at 0.10 (the function returns both); only its BH list is the P6 report.
- Why conservative: reports never enter G1-G5, the ranking or the walks, so neither reading changes a selection;
  (b) leaves every E.33 output byte-identical in meaning and adds the protocol's report beside it.
- Tests: test_select36.test_bh_q010_report (hand-computed BH and Holm sets at q = 0.10 and 0.05) and the
  bh_q010 assertions in test_pbo_report.

## SearchCoder-2. Registry ids with one-letter set codes (parse_config_id, select36.parse_id)
- Text: P7.1 "[quote removed: 24 words]"; INTERFACE36 3.4 "Example E36-LF15L001A".
- E.33 parsed a 10-character body (set "S1".."S5"). The E.36 body is 9 characters: set body[:1], label body[1:4],
  grid body[4:]. Anything else (E.33 ids, "S5" set codes, F05, a bad grid, a short id, prefix other than E36/E36A)
  raises ValueError. The id pattern still matches the trial registry's [A-Z][A-Za-z0-9]{0,15}-[A-Za-z0-9]{1,16}.
- Not a choice the protocol leaves open; listed because it is the one P0.4 substitution that changes parsing code.

## SearchCoder-3. The P10.3 wall-time stop is not in the runner (as in E.33)
- Text: P10.1 "stop at once on ... a measured search wall time above the P10.3 stop"; P10.3 "The search stops when
  its measured wall time exceeds 3 x R_ZL = 23,895 s".
- E.33's run_search33.py has no wall-time stop (its stop limits are the thread cap of 8, MemAvailable >= 2048 MB,
  the collector-window pause, worker death, an out-of-memory error or a code error). The brief keeps process pools
  and stop limits byte-identical, so run_search36 has none either.
- Readings: (a) the lead (or its run wrapper) measures wall time from the first real-outcome fold start in the run
  logs (`start ... fold` lines under <root>/search/_logs/) and stops the runner at 23,895 s; (b) add a
  `--max-wall-seconds` option to run_search36 (an E36 CHANGE).
- Chosen: (a), no code change. Flagged for the lead's decision before the freeze: if (b) is wanted it is a small
  E36 CHANGE in run_search() (stop submitting, finish nothing new, exit rc 7) with a test.

## SearchCoder-4. sigma_ZL(D) on every OOF date (E33:S5 inherited)
- Text: P8 G5 (d) terciles of sigma_ZL(D) over the 796 OOF dates; INTERFACE36 3.1 `_day/<date>.json` carries
  `sigma_zl` "(ticks ...; null when undefined)".
- E33:S5 (inherited unchanged): an OOF date without a finite positive sigma_zl stops load_tables (search36) and
  load_root (select36) with ValueError: G5 (d) is undefined otherwise. Under INTERFACE36's "null when undefined" a
  null sigma_zl on any of the 796 OOF dates (excluded dates included) stops the search. Not a new reading; a
  dependency for FeatureCoder and the lead: the feature store must give a finite positive sigma_zl on all 796 OOF
  dates, or the lead rules on a reading before the freeze.

## SearchCoder-5. Test-only adaptations (no production effect)
- synth_search36.write_tables makes C_15 constant by default (E.33 used C_14, which does not exist here), so the
  SD-0 path (E33:S2) stays covered in every set.
- The ranking tie-break test shows "shorter horizon first" with FH15 before FH30 (E.33 used FH05, which does not
  exist here); test_b_test_other_n uses N 1200 (E.33's 900 lies below N_reg 1038).
- Reference thresholds (reports only) are tested at m 200 and N 1038: z 3.481 (Bonferroni/Holm step 1), BY rank 1
  3.930 with c(200) = 5.878, Bonferroni at N 3.900, the test's Holm 2.539 / 2.773 / 2.902 (unchanged).
