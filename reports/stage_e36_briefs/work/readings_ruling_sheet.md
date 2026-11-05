# Stage E.36 readings ruling sheet (for the lead; decides nothing)

ReadingsDrafter-OpusMax (Opus 5.5, max), 2026-10-29, started 19:55:49 PDT (times America/Vancouver from `date`).
Brief: reports/stage_e36_briefs/briefs/brief_ReadingsDrafter.md. Status: DRAFT for the lead's rulings before the B7
freeze (RULES36 rule 8). Every quote is verbatim from the file and line given. "v1.1:" = reports/
stage_e34_zl_protocol_v1.1.md, "E.32:" = reports/stage_e32_discovery_protocol.md, "E33r:" = reports/
stage_e33_protocol_readings.md, "IF36:" = reports/stage_e36_briefs/INTERFACE36.md, "M:" = reports/
stage_e34_zl_methods.md, "LR:" = reports/stage_e36_protocol_readings.md. Code paths are under
reports/stage_e36_briefs/work/ (A = pipeline/, B = implB/).

Code line numbers. The coders were applying R-B3-F1..F5 while I wrote this. Lines in pipeline/feat36.py are cited at
sha256 281c4929bdc7... (mtime 20:27:46), implB/bookB36.py at d33f86dc51b4... (20:19:22) and implB/dayB36.py at
c810d7020f87... (20:19:31); every other code file is cited as read (unchanged since before 19:50). feat36.py changed
again at 20:41:41 (91a4582f2a02..., A's fix for the corrected R-B3-F5) after these citations were taken. If lines move
again, the function named in each citation is the anchor.

## 0. Inputs (sha256 at the time read)

Coder readings (read 19:55:56 PDT; re-hashed unchanged at 20:14:45; the two feature files changed later, see below):

| file (work/) | sha256 | mtime |
|---|---|---|
| SearchCoder_readings.md | d2aa22991504235287486b056361307b825467c39e9a3c327b466a0836a70b62 | 17:17:20 |
| FeatureCoder_readings.md | c2fad96da909af8be7dd23f16415d2d4b6204a0b3acd8da4701ca2b03ce4ef6d | 19:49:07 |
| FeatureCoder2_readings.md | 3bebfd845ef843410f88a6202be890798c1f7709e367d3acaa8a23b4dbbca4c2 | 19:42:22 |
| LabelCoder_readings.md | b0ec8425028563ffb0823d76088c766433f0167e9953262c20f6ecabfee0aa01 | 19:15:26 |
| LabelCoder2_readings.md | b6a00683ab7e371495e709328c72e0e284acbcd6a6b655d1276bb1c8b399bdee | 19:23:50 |
| ProofCoder_readings.md | 0e823e187df82684c33a2d43757da4a94314b8177e0e1316b0a30171b01acdb1 | 19:49:06 |
| StatsCostCoder_readings.md | d24c2ee3665706262eaa5cc4b8fd929075bb22892546fc5fd2118cbfd9ce60b7 | 19:17:39 |
| DataCounts/count36.py (R1-R5) | 8dce36d6032bbbf5a81782da349f18df112645822dab828952c35e30ad0e4674 | 19:19:27 |
| DataCounts/dc3.py (R6) | d63c0e8d4fc6ee9f66875014304bc7ce7f85a747ad3dd59d6fdd233838168785 | 19:55:01 |
| DataCoder36_readings.md (ruled; not re-ruled) | b5dc27fabea9f69c8975dd041bdd528e532e276e457efc878802ded3cafa9b09 | 17:24:33 |

Re-read 20:40:09 PDT, after the feature coders recorded the B3 rulings: FeatureCoder_readings.md
a4fc1c6b900fe3adb1f389d5bbf76723e1cfeec59a147f5e3545f40d09a7f0ef (mtime 20:28:36; ruling notes on -2, -4, -6, -17 and a
note on R-B3-F5's wording); FeatureCoder2_readings.md f6e519420cba4b29d4ae298a4f5c7aafe707da8b60cd3d41e21e91809d587573
(20:26:05; ruling notes and the new readings FeatureCoder2-32, -33, -34: entries E87-E89). Entries E01-E30 cite the
19:55 text of both files; the later notes do not change any choice they describe except where an entry says so.

Read 20:14:45 PDT, after the lead's update: TestCoder_readings.md 46016555f20b28c9cfdee1886bf4b4623ff353e6bea0d4b33204cda11d1bf44c
(mtime 20:04:30); SynthTestCoder_readings.md c3ee069b6c96b2bb7e75344049050f79a16231e5efcf4bd41e3e1aa43b27ce35 (20:10:55);
B3_agreement.md a0f3822239c80f0049982da867c92ae04d002415f967b739f032120149155a9d (20:06:10, run r2); B4_synth.md
4602ea835af27cb1c73bf3cb5c88c04a9c7c623a4bc75ec92b528c02d8a4b40f (20:12:21); LR (lead readings with "B3 rulings")
504cca9f2e409379374a241f43a71be6083e4480213fa01ea2bdee046ca7d4b3 (20:13:49; first read 19:55:56 as 506001ec...); re-read
20:38:39 after the lead's 20:34 correction of R-B3-F5: a42f55bdf96ce91c027cd259c6b5433edfbea3c07b98a3df4c08ba3691626ead.
Binding text: v1.1 4c37e4b793eb8228...; E.32 c4ffb9d79af4bbbf...; E33r da58c77f1edc4b16... (lines 1-213 and the
appendix entries the rulings cite); IF36 8c62e2c65e1ee62c...; RULES36 77cc5c955f7c6145...; STAGE_E.36.md 62d1855e48eed206...

Binding order used (brief): protocol v1.1, then the stage prompt, then E.33's rulings as IF36 section 0 inherits them,
then IF36's own wording. "Conservative" (brief, RULES36 rule 8): never uses information after t, never reports a value
the protocol calls undefined, closest to the binding text in that order. Where the text is silent I also apply the
principle of the lead's rulings R-B3-F2/F3/F4 ("nothing is computed from a one-sided or bad state").

Flags: AGREE (proposal = coder's choice; A and B consistent), CONFLICT (A and B differ), OVERRIDE (proposal differs
from a coder's choice), CHANGES-E33 (departs from an inherited E.33 ruling), ERRATUM (IF36 wording differs from the
binding text), RULED (the lead ruled; no proposal over it). "B3" = TestCoder's run r2 on the 20 real dates
(B3_agreement.md) and SynthTestCoder's synthetic streams (B4_synth.md).

Counts (89 entries): RULED 7 (1 flagged against the text: E03; 2 noted: E07, E12; E22's flag was resolved by the lead's
20:34 correction of R-B3-F5); CONFLICT 8; OVERRIDE 8; CHANGES-E33 5; ERRATUM 2; AGREE only 67. An entry can carry
several flags.

## 1. Summary of flagged entries (read these and the entries they point to)

| entry | readings | flag | proposal or point (one line) |
|---|---|---|---|
| E02 | FeatureCoder-1 (revised) / FeatureCoder2-3 | CONFLICT, OVERRIDE (B) | staleness at sample points on the wall clock (A); B's open-axis rule takes the 07:44 bar at 08:31 |
| E04 | FeatureCoder-3 / FeatureCoder2-18 | CHANGES-E33 (FA-3) | composites from the clipped L1.1, as G4 states in full (both coders; accept) |
| E06 | FeatureCoder-4 (ii) / B's R-B3-F1 fix | CONFLICT, OVERRIDE (B) | NEW after the fix: B's minimum now includes old-price states that share the change's ts_recv; keep A's (ii) |
| E08 | FeatureCoder-4 (v) / FeatureCoder2-8 (validity) | CONFLICT, OVERRIDE (B) | QI1s invalid where M_ZL is undefined (locked, crossed) (A) |
| E11 | FeatureCoder-6 (i) / FeatureCoder2-10 | CONFLICT, OVERRIDE (A), CHANGES-E33 (FA-10) | test a trade set once, at the F_LAST at or after its last T (B) |
| E16 | FeatureCoder-11 / FeatureCoder2-19 | CONFLICT, OVERRIDE (A) | L1.7 invalid when its window's bars carry two ids of a root (B; LT11, TestCoder-8) |
| E17 | FeatureCoder-12 / FeatureCoder2-2 | CONFLICT, OVERRIDE (A) | instants at a closed (post-halt) minute as of the wall minute (B; E33:F31); excluded dates only |
| E26 | FeatureCoder2-6 / DataCoder36-4 (ruled) | CONFLICT (latent) | record only: B's segment key differs from the ruled A rule; 54 segments either way |
| E30 | RD-1: E33 R-B3-D1/N10, D3, D4 not applied | CHANGES-E33 | not applied, as all coders did (0.3 states the per-update mark; D3, D4 are MBO items) |
| E32 | LabelCoder-2 / LabelCoder2-1 (mid_move) | ERRATUM (IF36 3.2) | protocol M_ZL (as-of update, good or bad); correct IF36's "last good update" |
| E33 | RD-2: entry_ok and E33:R-B3-D2 | ERRATUM (IF36 3.2) | keep bid_1 < ask_1 in entry_ok (both coders); correct IF36's wording |
| E44 | SearchCoder-3 | OVERRIDE | an automatic wall-time stop in run_search36 (option b), not a manual one |
| E51 | ProofCoder-1 | CHANGES-E33 (P18) | accept: synthetic volatility matched at h 15, not h 1 |
| E52 | ProofCoder-2 | CHANGES-E33 (P17) | accept: measured ZL spread distribution with 1 s persistence |
| E88 | FeatureCoder2-33 (new) / FeatureCoder-7 | CONFLICT (latent), OVERRIDE (A) | a refill test that reads a bad predecessor state, or follows a not-computable set, is not computable (B; R-B3-F4) |

Rulings I flag or note (section 2):

| entry | ruling | point |
|---|---|---|
| E03 | R-B3-F3 | possible contradiction: v1.1:431 and :435 say "contributes 0 and is counted"; E.32 had no such words |
| E22 | R-B3-F5 | resolved: corrected at 20:34 to the per-window rule (FeatureCoder2-20); A's whole-date code must change |
| E12 | R-B3-F4 | note: (iv) departs from the literal disjunct "or the ask side is empty" (F10.11's "emptied" supports it) |
| E07 | R-B3-F2 | note only: neither coder implemented the literal reading (the pause state as "the state as of t_c") |

## 2. The lead's B3 rulings: flags and notes

R-B3-F3 (E03). Possible contradiction with the binding text.
- v1.1:431 (F10.1-F10.3): "[quote removed: 18 words]". v1.1:435 (F10.9): "[quote removed: 16 words]"
- The ruling's premise (LR:107-108): "[quote removed: 17 words]". E.32's words differ: E.32:441 "[quote removed: 16 words]"; E.32:433 (F2.8) "... summed over the MBP-1 updates in the window, e_n = ..."; neither has a
  "contributes 0" clause. FD3b chose its reading (a) against reading (b) "the term is set to 0 and the window kept
  (Coder-B)" (E33r:80-82), and the ZL words describe (b). The ZL row is stated in full ("F10 ZL order flow and book
  state (12 features; M1 section 7, verbatim)", v1.1:424; "[quote removed: 23 words]", v1.1:441-442), so IF36:13 applies: "(a) the ZL protocol
  states the rule in full (its text governs)".
- For F10.9 the extension conflicts with R-B3-F1's own test (LR:96-97: "INTERFACE36 section 0 inherits E.33 rulings
  only for such rules, while F10.7 is adapted"): F10.9 is adapted too (M:109-111: "[quote removed: 21 words]").
- For the ruling: M:230-231 states the intent, "[quote removed: 20 words]", and M:107 lists OFI among the features that "carry over ... with the
  same definition". TestCoder's B3 report reads the text the other way (B3_agreement.md:95-96): "Which side the text
  supports: B (the words "contributes 0"; A's reading rests on M1 and E.33's ruling on E.32's different text)".
- If the ruling stands, the readings file could record that the protocol's words and its stated source (M1 2.3 (a))
  differ and that the ruling follows the source (0.2: the run stage "may not change any declared choice").

R-B3-F5 (E22), resolved. The 20:13 text described the two codes the wrong way round (B4_synth.md:173 "A: every F09 level
or difference on such a date is invalid."; B4_synth.md:175-176 "[quote removed: 30 words]"). I flagged it; the lead corrected
it at 20:34 (LR:118-127): "Chosen: G2 per window (FeatureCoder2-20)", "validity at t never depends on a bar after t",
fix in Coder-A, the L1.3 clause "invalid if any fit sample carries another id" kept. The corrected ruling matches the
code, the evidence and rule 8's first test. State at 20:28: A's feat36.py (281c4929bdc7) still had the whole-date rule
(:824-826 `bar_id`, :1009-1013), so A's next version must replace it. B's L1.3 fit has no id test (FeatureCoder2-31),
but every history date in D's segment carries D's bar ids (segments break on any bar-id change, DataCoder36-4), so the
clause cannot bind in B; no B change is needed for values.

R-B3-F4 (E12), note. For a side whose pre-trade touch is undefined (FeatureCoder-6 (iv)), the literal text would count a
sweep when that side is still empty at the batch end: "[quote removed: 26 words]" (v1.1:436). The ruling's "not computable" is supported by
F10.11's "a trade set that emptied touch level p on side X (F10.10 rule)" (v1.1:437), which presumes the level existed.
No flag. B's fix adds three readings, FeatureCoder2-32, -33, -34 (FeatureCoder2_readings.md:162-178; E87-E89); -33
differs from A (E88).

R-B3-F2 (E07), note. B3_agreement.md:80-81: "the literal text would use the 08:30:00 pause state as "the state as of
t_c", which both readings refuse." The ruling takes the reading that reports no value. No flag.

R-B3-F1 (E05): consistent with the words (v1.1:433). B's fix creates a new difference on FeatureCoder-4 (ii): E06.

## 3. Entries

Index of reading IDs: FeatureCoder-1 E01, E02; -2 E03; -3 E04; -4 (i) E05, (ii) E06, (iii) E09, (iv) E07, (v) E08;
-5 E10; -6 (i) E11, (ii) E10, (iii)-(iv) E12; -7 E13; -8 E12; -9 E14; -10 E15; -11 E16; -12 E17; -13 E18; -14 E19;
-15 E20; -16 E21; -17 E22; -18 E23. FeatureCoder2-1 E01; -2 E17; -3 E02; -4 E24; -5 E25; -6 E26; -7 E05; -8 E07, E08;
-9 E03; -10 E11; -11 E12; -12 E12; -13 E10; -14 E20; -15 E23; -16 E03; -17 E15; -18 E04; -19 E16; -20 E22; -21 E18;
-22 E19; -23 E09; -24 E11; -25 E13 (bad-batch part E12); -26 E28; -27 E29; -28 E27; -29 E20; -30 E21; -31 E14;
-32 E87; -33 E88; -34 E89. RD-1 E30. LabelCoder-1 E31; -2 E32; -3 E34; -4 E35; -5 unused (LabelCoder_readings.md:68); -6
E36; -7 E37; inherited E41. LabelCoder2-1 E32; -2 E31; -3 E38; -4 E36; -5 E39; -6 E40. RD-2 E33. SearchCoder-1..5
E42-E46. StatsCostCoder-1..4 E47-E50. ProofCoder-1..11 E51-E61. DataCounts R1-R6 E62-E67. TestCoder-1..10 E68-E77.
SynthTestCoder-1..9 E78-E86.

### 3.1 Features (A = FeatureCoder, B = FeatureCoder2)

E01 FeatureCoder-1 (rule-B fallback part) / FeatureCoder2-1: the usable bar at t. AGREE.
- Text: v1.1:91 "[quote removed: 21 words]"; v1.1:94 "[quote removed: 20 words]"; IF36:53 "[quote removed: 17 words]"; LR:44-45 (R-S1-3) "[quote removed: 22 words]".
- Readings: (a) only the bar stamped t - 1 min; (b) the latest bar stamped <= t - 1 min, stale when older than t - 2 min.
- A: (b), feat36.py:628 (`bar_tables`; staleness :671-674). B: (b), barsB36.py:50 (`_rule_b`), :63 (`at_wall`).
- Effect: under (a) the staleness sentence would never act; sigma_ZS/ZM keep the strict bar (E24). B3: F09 columns agree.
- Proposal: (b). Reason: gives effect to both sentences of 0.3, as IF36 2 and the lead's R-S1-3 already read them.

E02 FeatureCoder-1 (revised) / FeatureCoder2-3: a stale ZS or ZM root at a window sample point. CONFLICT, OVERRIDE (B).
- Text: v1.1:94 (above); v1.1:370-371 "[quote removed: 19 words]"; E33:F05 (E33r:345) "all required (and C(t), M(t)); otherwise invalid (G3)."
- Readings: (c) staleness only at t; (d) also at every sample point. Clock of "t - 2 min" at a sample point: the wall
  clock (A, revised by the re-spawned coder; its predecessor used the open-time axis) or the open-time axis (B).
- A: (d) + wall clock, feat36.py:671-674 (fresh iff the last bar is in slot q, or in slot q - 1 when mark q - 1 is one
  wall minute before mark q); marks also :634, :642, :887, :999. B: (d) + axis, barsB36.py:67-69 (`at_pos`),
  dayB36.py:236, featB36.py:187.
- A and B agree on (d). They differ on the clock only at a session's first open mark (08:31 after the pause; 08:31
  after the previous date's 13:20 on a late-open axis) when the bar stamped 08:30 is missing: B then uses the 07:44 bar
  (one open minute old, 47 wall minutes), A gives no price.
- Effect: (d) against (c) decides 878 cells on the 20 dates (FeatureCoder2_readings.md:35-37: L1.2 784, L1.1 21, L1.4
  26, L1.6 21, L1.8 21, ...); the clock changed no value on them (FeatureCoder_readings.md:186-187).
- B3: r2 "all 17 F09 columns agree within G7 on 5,260/5,260 rows" (B3_agreement.md:98); the synthetic F09 differences
  all trace to the two-id date (B4_synth.md 4.5).
- Proposal: (d) with the wall clock (A); B changes `at_pos` staleness. Reason: "stamped earlier than t - 2 min" is
  clock arithmetic on a stamp, so no close older than the bound enters a sample (rule 8); (d) follows E33:F05 and 0.3's
  "skipped, not filled" (v1.1:98); (c) would carry old closes into windows.

E03 FeatureCoder-2 / FeatureCoder2-16 / FeatureCoder2-9: one-sided or bad pairs in OFI (F10.1-F10.3) and CR5 (F10.9).
RULED R-B3-F3 (A: the window is invalid). Flagged: possible contradiction with the binding text (section 2).
- Text: v1.1:431 "[quote removed: 18 words]";
  v1.1:435 "[quote removed: 16 words]"
- A: not computable, counted, every window holding one invalid (features and trailing references): feat36.py:389
  (`_cr_pair`, marks :393, :401), :485-489 (OFI pair count), :733 (`_window_ok`), :786, :790 (references). B before
  the ruling: term 0, window valid (FeatureCoder2-16, -9); B's code at 20:19 applies the ruling: dayB36.py:273-274,
  :295-296; bookB36.py:161, :189.
- B3: 0 cells on the 20 dates ("F10_1-F10_3 and F10_9 agree in 5,260/5,260 cells", B3_agreement.md:89); synthetic:
  F10_1/2/3 differ in 7,855/7,875/7,885 cells (reference ratio about 0.996/0.989/0.979), F10_9 in 70 (B4_synth.md:125-142).

E04 FeatureCoder-3 / FeatureCoder2-18: L1.4, L1.6, L1.8 from the clipped L1.1. AGREE, CHANGES-E33 (FA-3).
- Text: v1.1:372-373 "L1.4, L1.6 and L1.8 are computed from the clipped L1.1 and then clipped."; E33r:314 "#### F03. FA-3
  (composites from the unclipped quantities, clipped last)".
- A: feat36.py:1122 (`_f09c`). B: featB36.py:244, :255, :262 (outer clip on L1.6 and L1.8 too; a no-op there, since
  |1 - |oL30|| <= 1 and vrelL15 lies in [0, 1]).
- B3: L1_4, L1_6, L1_8 agree within G7 (non-bit-equal from summation order, B3_agreement.md:35-36).
- Proposal: accept. Reason: the ZL text states the rule in full, so IF36:13 (a) displaces FA-3.

E05 FeatureCoder-4 (i) / FeatureCoder2-7: F10.7's book states when several updates share a ts_recv. RULED R-B3-F1 (A).
- Text: v1.1:433 "[quote removed: 28 words]".
- B3: r2 cause 1, 70 F10_8 cells (14 runs of 5 minutes; B3_agreement.md:41-62); synthetic F10_8 clusters (B4 4.4).
- B's fix (20:19): bookB36.py:413-415 (`AsOfStates.every_update`), :441-492 (`qi1s`); dayB36.py:276-283. See E06.

E06 FeatureCoder-4 (ii) / B's R-B3-F1 fix: states at the old price that share the change's ts_recv. CONFLICT, OVERRIDE
(B). New: created by the fix; B's updated file expects a residual F10_8 difference "in a detail" without naming it.
- Text: v1.1:433 (above); M:238 "[quote removed: 17 words]";
  M:242-243 "so qb_1(u) >= S_b(t) for every u in [t_c, t] and qb~(t) >= S_b(t)".
- A: the state set restarts at the change in record order, so old-price states with the same ts_recv are out
  (feat36.py:233-245, `SideQI.update`). B now starts the minimum at the first state with ts_recv >= t_c
  (bookB36.py:490, `side="left"`), which includes the old-price states that precede the change at the same ts_recv
  (before the fix B kept one state per ts_recv, so they never entered).
- Effect: B can now give a smaller qb~ (the old level's size) where A does not; it binds whenever a touch change and an
  earlier update share one ts_recv inside the seasoning second. B3: r3 pending; B reports that its fix moved 110 F10_8
  cells against the 70 the ruling counted, and that "[quote removed: 21 words]" (FeatureCoder2_readings.md:185-186); B's minimum "runs from
  min(the state as of t_c, the first state with ts_recv >= t_c)" (:149-150), which is this detail.
- Proposal: A's (ii); B starts the minimum at the change's own state when t_c is the change time. Reason: the source's
  bound qb~ >= S_b(t), which R-B3-F1 cites, holds only over states at the current touch price; a size at the old price
  is not depth at bid_1(t). TestCoder-10's hand semantics ("include all states sharing t_c") should be checked (E77).

E07 FeatureCoder-4 (iv) / FeatureCoder2-8 (closed-time part): QI1s needing a pre-open state. RULED R-B3-F2 (B: invalid).
- Text: v1.1:433 (above); v1.1:434 "[quote removed: 23 words]".
- B3: r2 cause 2, 19 F10_8 cells (i = 0 on 19 dates; B3_agreement.md:64-84). A's fix (20:27): feat36.py:212,
  :225-231 (`SideQI.reset`), :246-251 (`value` returns None), :590, :608. Note in section 2.

E08 FeatureCoder-4 (v) / FeatureCoder2-8 (validity part): QI1s at a crossed or locked two-sided state. CONFLICT,
OVERRIDE (B).
- Text: v1.1:433 "invalid if qb~ + qa~ = 0 (ProtocolReview S6)"; v1.1:85-87 the mid is "defined only when both sides
  exist, bid_1 < ask_1 and the update is not bad"; E33:FA-9 (E33r:401-402) "invalid when the ZM mid at t is undefined or
  the denominator is 0."
- A: invalid unless M_ZL is defined at the instant, feat36.py:595-610 (`_snap`, mark :608). B: valid when the state as
  of t is two-sided (bid_1 < ask_1 not required) and the last second holds no bad, closed-time or other-id state,
  bookB36.py:441 (`qi1s`, marks :447-450), `two = s.hasb[kk] & s.hasa[kk]`.
- Effect: B gives a value at a locked or crossed touch, A gives none. B3: F10_7 agrees on the 20 dates (no such state at
  the decision instants); synthetic: "F10_7 differs at the locked minute 03-16 11:45 (A 0, B a value)"
  (B4_synth.md:163), and part of F10_8's 63 cells.
- Proposal: A's (invalid where M_ZL is undefined); B changes. Reason: R-B3-F2/F3/F4's principle (nothing computed from a
  state 0.3 calls undefined); E33:FA-9 made the same choice for E.32's seasoned depth; a locked or crossed touch is the
  state at which 0.3's mid test fails.

E09 FeatureCoder-4 (iii) / FeatureCoder2-23: bad updates inside the seasoning second; QI clocks. AGREE.
- Text: v1.1:433-434 (above). A: a bad update has undefined sides of size 0, so both sides then "change from undefined"
  and QI1s is invalid for one second (qb~ + qa~ = 0); feat36.py:500 (mark). B: invalid when any state of the last second
  is bad, bookB36.py:441-473 (`clean`). FeatureCoder2-23: seasoning on the wall clock, F10.8's marks on the axis; A the
  same (feat36.py:595-610).
- Effect: the two (iii) rules gave the same validity in every case I could construct; B3 r2 traces no cell to them.
- Proposal: accept both. Reason: literal clocks; no value from a bad state either way.

E10 FeatureCoder-5 / FeatureCoder-6 (ii) / FeatureCoder2-13: F10.9 pairs and F10.10 sets that bridge a skipped interval.
AGREE.
- Text: v1.1:435 "every consecutive pair of front records from the state before b to b's F_LAST record"; v1.1:436
  "the ask_1 as of the record before the set's first T"; E33:R-B3-FD3a (E33r:74-75) "[quote removed: 17 words]"
- A: no term / set not tested, windows valid: feat36.py:394 (FeatureCoder-5 mark), :537 (`_eval_set`, `sets_bridge`
  :555). B: the pair contributes 0 / the set is not evaluated, counted, windows valid: bookB36.py:150-161
  (`batch_removals`), :230-239 (`sweeps`, FeatureCoder2-13 mark :239).
- Effect: the first batch and the opening set after 08:30 (B: 36 pairs and 2 sets on 2021-08-04). This also meets M1's
  trap 4 (M:470-474: "exclude the first batch after 08:30:00 from SW and RF").
- B3: F10_9, F10_10 agree on the 20 dates. Proposal: accept. Reason: FD3a (d) by analogy, in both. It does not depart
  from E.33: FeatureCoder2-13 applies FD3a.

E11 FeatureCoder-6 (i) / FeatureCoder2-10 / FeatureCoder2-24: a trade set spanning two event batches. CONFLICT,
OVERRIDE (A), CHANGES-E33 (FA-10).
- Text: v1.1:436 "[quote removed: 26 words]"; M:266 "at the set's batch end (its F_LAST record)"; v1.1:360-361 "[quote removed: 19 words]"; E33:FA-10 (E33r:414) "[quote removed: 20 words]".
- A: tested at each batch end that holds a T of the set, counted once per side at the first that shows it; the refill
  window opens there (feat36.py:537, mark :540). B: tested once, at the F_LAST at or after the set's last T, counted at
  that batch end's ts_recv (bookB36.py:230, mark :235; FeatureCoder2-24 is A's timing rule too).
- Effect: differs when an intermediate batch end shows a sweep that the final one does not, or the two straddle a
  minute mark. 51 sets spanned two batches on the 319 pass-1 dates (FeatureCoder_readings.md:188).
- B3: F10_10, F10_11 agree 5,260/5,260 on the 20 dates; synthetic raw window statistics equal wherever both are valid
  (B4_synth.md:104-106).
- Proposal: B's (one test at the set's completing batch end); A changes. Reason: the text and its source name one batch
  end, "its F_LAST record", and before it the set is incomplete; FA-10 ruled E.32 F3.10's MBO test ("leaves ... at 0"),
  which the ZL wording replaced (IF36:13 (a)). Both readings are causal. DC3 (E67) reruns if A changes.

E12 FeatureCoder-6 (iii)-(iv) / FeatureCoder-8 / FeatureCoder2-11 / FeatureCoder2-12 / FeatureCoder2-25 (bad batch):
sweep and refill tests at a bad or one-sided state. RULED R-B3-F4 (A: not computable; windows invalid; RF15 follows).
- Text: v1.1:436-437. A: feat36.py:537 (`_eval_set`, marks :540, :563), :510-514 (`rf_bad`), :790, :1169 (RF15
  validity, FeatureCoder-8); (iv) was revised by the re-spawned coder from the literal "an empty ask at the batch end is
  a buy sweep" (the predecessor's code). B before the ruling: "not evaluated" or "no sweep", windows valid; B's code at
  20:19 applies the ruling: bookB36.py:240, :272, :297; dayB36.py:302-309.
- B3: none on the 20 dates; synthetic F10_10 / F10_11 references differ (ratio about 1.0007 / 0.999; 27 / 25 cells
  A-invalid; B4_synth.md:144-153). Notes in section 2 (the literal disjunct). B's follow-on readings: E87-E89.

E13 FeatureCoder-7 / FeatureCoder2-25 (other parts): refill mechanics. AGREE.
- Text: v1.1:437 "[quote removed: 36 words]".
- A: feat36.py:452 (mark; the record follows the sweep's batch end in stream order, same id and interval, ts_recv <= end
  + 100 ms, its own state shows p and the previous does not, counted once, at its batch end). B: bookB36.py:292
  (`refills`: the same tests; the most recent sweep at p; 0 <= ts_recv(A) - ts_recv(end) <= 100 ms).
- Effect: equal counts; the window start follows E11 and the bad-batch case E12. B3: F10_11 agrees on the 20 dates.
- Proposal: accept. Reason: literal; causal (G1).

E14 FeatureCoder-9 / FeatureCoder2-31: the L1.3 fit (sd_e = 0, samples, rank). AGREE.
- Text: v1.1:405 "zRL = e_L(t)/sd_e" (row: "at least 3 dates or invalid"). A: feat36.py:891. B: featB36.py:104-107.
- B3: day statistics (l13) agree on 20/20 dates; l13 null on [removed] in both. Proposal: accept (G3 zero denominator).
  A's R-B3-F5 fix adds "a fit sample that would cross a front change ... makes the fit invalid" (feat36.py:891-906),
  which the corrected R-B3-F5 keeps; B's fit has no id test (FeatureCoder2-31), which cannot bind inside D's segment
  (section 2); latent (0 two-id dates).

E15 FeatureCoder-10 / FeatureCoder2-17: gR_k "invalid when L1.3 is invalid". AGREE.
- Text: v1.1:417 "b_S, b_M from L1.3's fit for D (invalid when L1.3 is invalid)". A: feat36.py:1140. B: featB36.py:277.
- Readings: invalid with the fit, or whenever L1.3 at t is invalid; both take the latter. B3: L2_7-L2_9 agree (G7).
- Proposal: accept (the literal one; it contains the other).

E16 FeatureCoder-11 / FeatureCoder2-19: L1.7 and two bar ids in its window. CONFLICT, OVERRIDE (A).
- Text: v1.1:362-363 "Every F09 level or difference (L1.1-L1.6, L1.8, L2.1-L2.9) uses only the current fronts" (L1.7
  not listed); v1.1:457 "[quote removed: 17 words]";
  E33:F34 (E33r:703) "[quote removed: 17 words]".
- A: no id rule ("bars of any id count"), feat36.py:1065. B: invalid when a root's bars inside the 15-minute window
  carry two ids, featB36.py:256-261. Both: no segment rule; invalid when ZS or ZM is stale at t or the denominator is 0.
- Effect: 0 two-id dates; a 15-minute window leaves D only on a late-open axis (an excluded date; L1.7 has no trailing
  reference), so no used value; but TestCoder-8's LT11 checks L1.7's window (TestCoder_readings.md:63-66), which A
  could fail there. B3: L1_7 agrees; not among the 18 synthetic differing columns.
- After the rulings: the corrected R-B3-F5 reads "[quote removed: 25 words]" (LR:121-123), words that cover L1.7's window; A's updated readings
  keep "L1.7 keeps FeatureCoder-11 (no id rule)" (FeatureCoder_readings.md:168). The lead may simply say whether
  R-B3-F5 covers L1.7.
- Proposal: B's; A adds the id check. Reason: LT11's words cover every window of a root a feature uses; G2's list sets
  the segment rule only; the corrected R-B3-F5 states the per-window id rule in general terms.

E17 FeatureCoder-12 / FeatureCoder2-2: C.3, C.4 and F10.7 at a closed decision minute (after an early halt). CONFLICT,
OVERRIDE (A).
- Text: v1.1:383-384 "C.3 min(s_ZL(t), 5) ticks; C.4 log(1 + qb_1 + qa_1) of ZL at t"; E33:F31 (E33r:668-669) "[quote removed: 28 words]"
- A: read at t's axis mark, so the halt state repeats (feat36.py:1098 `_context`, mark :1105). B: as of the wall minute
  (dayB36.py:204 `_instant`; QI at the wall instants, dayB36.py:278).
- Effect: only rows after a halt on dates P1.4 excludes ("(ii) early-close and scheduled late-open dates", v1.1:183): no
  row of any search; no trailing reference uses C.3, C.4 or F10.7. B3: none (no excluded B3 date, B3_agreement.md:25).
- Proposal: B's. Reason: F31's principle (definitions name clock instants; only windows map); after a halt the
  wall-minute state is not a valid book (E33r:673-674), so the values are invalid rather than a copied halt state.

E18 FeatureCoder-13 / FeatureCoder2-21: trailing references (undefined marks; halt-window copies). AGREE.
- Text: E.32:66-67 "[quote removed: 18 words]".
- A: NaN marks not pooled (E33:FA-16), closed marks read the halt window, feat36.py:780. B: the same, featB36.py:79-82.
- Effect: the 9 early-close or late-open dates (E33r:658-659) are history for later dates; a 12:05 halt repeats one
  window at 68 marks. Under R-B3-F3/F4 B's references drop the marks whose windows A voids (B4_synth.md:132-134).
- B3: F10 references agree on the 20 dates. Proposal: accept. Reason: under R-B3-FD1/FD2 the window at a closed mark is
  the window ending at the halt; skipping those marks would be a new rule.

E19 FeatureCoder-14 / FeatureCoder2-22: lam60 intervals. AGREE.
- Text: v1.1:438 "[quote removed: 29 words]".
- A: feat36.py:742 (`lam_slope`), :768. B: dayB36.py:322 (`_lam60`). Both: any T record makes an interval trade-bearing
  (E33r:441), undefined dM excluded, no variation invalid, the junction interval uses the 07:45:00 mid and the trades of
  (08:30, 08:31]. B3: F10_12 agrees within G7. Proposal: accept.

E20 FeatureCoder-15 / FeatureCoder2-14 / FeatureCoder2-29: F10 windows and ZL ids. AGREE.
- Text: v1.1:365-366 "An F10 window spanning two ZL instrument ids is invalid (M1 section 7)." A: feat36.py:1163, :733
  (`idchg`). B: dayB36.py:15-17 (a previous date joins only with the same front), bookB36.py:426, :448, and an assert that
  every stream record carries D's front. Effect: never binds (P1.2 rule 3 drops other ids). Proposal: accept.

E21 FeatureCoder-16 / FeatureCoder2-30: exact crush arithmetic. AGREE.
- A: C2 = 2e9 x C in 1e-9 units, feat36.py:25, :1019. B: 20 C = 110 mid2 + 44 M - 20 S, featB36.py:9, :193-197.
- B3: L1_1-L1_4, L1_6, L1_8, L2_7-L2_9 agree within G7 (summation order only). Proposal: accept (no value depends on it).

E22 FeatureCoder-17 / FeatureCoder2-20: F09 samples on D's fronts and on a date whose bars carry two ids. RULED
R-B3-F5 (corrected 20:34: G2 per window, FeatureCoder2-20; fix in Coder-A). My earlier flag (the 20:13 text described
the two codes the wrong way round) is resolved by the correction (section 2).
- Text: v1.1:364-365 "[quote removed: 24 words]"; v1.1:366-367 "[quote removed: 22 words]".
- A (at 20:28, before its fix for the corrected ruling): whole date invalid, feat36.py:824-826 (`bar_id`), :1001,
  :1009-1013. B: per-sample id against the bar at t, featB36.py:186-191 (the chosen rule).
- B3: none (0 two-id dates); synthetic 2023-03-02: L1_1, L1_2, L1_4-L1_6, L1_8, L2_1-L2_3 differ (B4_synth.md:169-178).
- The other parts agree: marks of the previous date count only inside D's segment; L1.3 samples need D's ids (A's fix
  now voids the fit instead, E14); sigma intervals whose two ends carry two ids are skipped (E24).

E23 FeatureCoder-18 / FeatureCoder2-15: builder details and stream coverage. AGREE.
- A: code_sha12 files, actual session, LT1 cut-off refusal, ids under truncation, build_features36.py:50, :132. B: a
  previous date's records join only when the look-back reaches before D's window and the front is the same; a window
  reaching before the loaded records is invalid, dayB36.py:15-17. Effect: none on values (B3 features agree apart from
  E05/E07's causes; B's LT1 smoke on 2022-01-28 identical). Proposal: accept.

E24 FeatureCoder2-4 (and FeatureCoder-1's sigma part): sigma_ZS and sigma_ZM use only the bar stamped m - 1 min. AGREE.
- Text: v1.1:98 "an interval with a missing bar is skipped, not filled". A: feat36.py:628-645 (`bar_tables` docstring:
  `ws*` "the bar stamped w - 1 min"). B: barsB36.py:71-80 (`strict_wall`), :104-110 (`sigma_changes`, one id at both ends).
- B3: sigma_zs and sigma_zm agree 20/20 (B3_agreement.md:22-23); synthetic 30/30. Proposal: accept (literal).

E25 FeatureCoder2-5: bars stamped in closed time and bars with volume 0 are not used. AGREE.
- A maps bars only to open-axis slots and ignores volume 0 (feat36.py:655 `on = ...`); B drops and counts them
  (barsB36.py:11, :34). Counts: 3 closed-time bars on the 816 dates (ZS 1, ZL 2), 0 bars with volume 0.
- Proposal: accept (E33:F33's "no closed-time record enters a window", applied to bars).

E26 FeatureCoder2-6 / DataCoder36-4 (ruled 17:27): the segment key. CONFLICT (latent).
- Text: v1.1:362-367 (G2). A (ruled): key (ZL front, ZS ids, ZM ids, ZL bar ids), a two-id date breaks at D and D + 1,
  cal36.py:16, :252. B: key (ZL front, ZS ids, ZM ids); a date with no ZS or ZM bars or no ZL front also starts its own
  segment, calB36.py:391.
- Effect: 54 segments either way on the 816 dates (ZL bar ids equal the ZL front on all 816; bars on every date). The
  synthetic run 1 differed on 30/30 dates until stub bars were added (SynthTestCoder-3). B3: segment agrees 20/20.
- Proposal: record only, no change. Reason: DataCoder36-4 governs pipeline A; B's extra break is stricter and cannot
  fire on the 816 dates.

E27 FeatureCoder2-28: whether D's bars carry two ids is known only at the end of D. AGREE.
- Text: v1.1:366-367 (above). Both implement the protocol's date-level rule (A through cal36, DataCoder36-4; B through
  `segment_table`, with LT1 computing D's ids from the truncated bars). Effect: 0 such dates on the 816.
- Proposal: keep the text's rule and record that it never fires. Reason: the protocol defines it; any effect would show
  in LT1. Within D, the corrected R-B3-F5 (E22) makes validity at t depend only on bars up to t.

E28 FeatureCoder2-26: C.7. AGREE.
- Text: v1.1:386-387 "[quote removed: 25 words]". A: cal36.expiry_trade_dates (E33:D12). B: calB36.py:153, featB36.py:175-177.
- B3: C_7 agrees. Proposal: accept.

E29 FeatureCoder2-27: ticks. AGREE.
- Text: v1.1:75 "Ticks: ZL 0.01 cents/lb = USD 6.00, read from the definitions". ZL from the definitions (asserted
  10,000,000); ZS and ZM from 0.3's values, as the ruled DataCoder36-3. Proposal: accept.

E30 RD-1: E.33 rulings that no coder applies (R-B3-D1 and N10, D3 with L12, D4 with L14). AGREE, CHANGES-E33.
- Text: v1.1:83 "The mark belongs to that update only"; IF36:13-14 "[quote removed: 21 words]". E.33: R-B3-D1 "Chosen: the book stays bad until the next R"
  (E33r:99); D3 "F_TOB/F_MBP on MBO records mark the book bad" (E33r:106); D4 "records before the first R emit no
  update" (E33r:107).
- Coders: FeatureCoder_readings.md:178; LabelCoder_readings.md:127-132; LabelCoder2_readings.md:137-142; B's feature
  book marks each batch on its own (bookB36 `batch_bad`).
- Effect: 0 F_TOB/F_MBP among 256,766 kept ZL records of 2023-06-07 (LabelCoder_readings.md:130-131). B3: no cell.
- Proposal: not applied, as all coders did. Reason: 0.3 states the per-update mark in full (IF36 0 (a)); D3 and D4
  concern the MBO book (IF36 0 (b)).

### 3.2 Labels (A = LabelCoder, B = LabelCoder2)

E31 LabelCoder-1 / LabelCoder2-2: P1.2 drops come before batches are formed. AGREE.
- Text: v1.1:156 "Record drops (L.d), applied on load, before any feature or label"; v1.1:78-79 "A book update is the
  state after a record carrying F_LAST, of any action".
- A: build_labels36.py:142, lab36.py:283 (batches from data36.load_zl's kept records; dropped records with F_LAST or
  F_MAYBE_BAD_BOOK counted). B: labB36_book.py:42-46 (`drop_records`), then `book_updates`.
- Effect: 20 front records dropped on the 20 dates (rule 1, one a date, each with F_LAST, none with F_MAYBE_BAD_BOOK,
  none in 08:30-13:20 CT). The features read the same kept records.
- B3: labels 0 disagreeing cells (24,800 rows x 20 columns, 0 inexact; B3_agreement.md:18); synthetic labels 0
  (B4_synth.md:67). Proposal: accept. Reason: literal; a dropped record never times or flags an update.

E32 LabelCoder-2 / LabelCoder2-1: which mids mid_move uses. AGREE, ERRATUM (IF36 3.2).
- Text: v1.1:85-87 ""As of u"[quote removed: 34 words]"; IF36:87-88 "mids as of the last
  good update with ts_recv <= each instant".
- A: lab36.py:718-731 (`mid_move`, mark :721). B: labB36.py:340-350 (mark :344); every grid minute, excluded dates
  included (E33:L19 (b)).
- Effect: differs from IF36's wording only where the as-of update at t + L or t + L + h is bad (none in 08:35-13:13:02
  on the 20 dates). Reported only (P6.2), never used by P8.
- B3: mid_move 0 disagreeing (r2); synthetic LP2 (a bad update spanning a whole second, mid_move NaN): 0 mismatches
  (B4_synth.md:79-80).
- Proposal: (a), the protocol's M_ZL; correct IF36 3.2 to "[quote removed: 17 words]". Reason: the protocol governs IF36; (a) never reports a mid 0.3 calls undefined.

E33 RD-2: entry_ok and E33:R-B3-D2 (bid_1 < ask_1 at t). AGREE, ERRATUM (IF36 3.2).
- Text: E.32:311-312 "[quote removed: 35 words]" (inherited through v1.1:326 "As E.32 P3.6 (lines 309-345) on the ZL book
  and front, with these readings:"); E33r:102-103 "Chosen: entry_ok requires M_ZM(t) defined (Coder-B; never enter on a
  state 0.3 calls invalid)."; IF36:77-78 "the ZL book at t has both sides and is not bad".
- A: lab36.py:439-457 (`entry_rule_fails`; r5_book_at_t fails unless M_ZL(t) is defined). B: labB36 `rule_masks`
  (mid_t; LabelCoder2_readings.md:115).
- Effect: only at a crossed or locked, two-sided, good book at t (book_crossed_or_locked_at_t = 0 on the 20 dates,
  LabelCoder_readings.md:96); rows are unaffected (P3.7 needs a valid M_ZL(t)); P3.8 entries are affected.
- B3: entry_ok 0 disagreeing (r2); synthetic LP5 (a locked book at 11:45:00): 0 mismatches (B4_synth.md:84).
- Proposal: keep R-B3-D2, as both coders do; correct IF36 3.2's entry_ok to "M_ZL(t) defined (both sides, bid_1 < ask_1,
  update not bad)". Reason: the binding order puts the inherited ruling above IF36's wording.

E34 LabelCoder-3 (and B's E33:F04): a side exists iff its price is defined; size 0 counts as present. AGREE.
- Text: v1.1:85-87 ("defined only when both sides exist"). A: lab36.py:255 (`px_defined`). B: labB36_book.py:73
  (`_side_present`). Effect: 0 updates with size 0 at a defined price on the 20 dates. B3: 0 cells.
- Proposal: accept (E33:F04; one rule for features and labels).

E35 LabelCoder-4 (and B): records after the last F_LAST before the replay end make no update. AGREE.
- Text: v1.1:78-79 (above). A: lab36.py:286 (counted). B: labB36_book.py:78 (`book_updates`, one update per F_LAST).
- Effect: 4 such records on the 20 dates; an unfinished batch would be timed at or after 13:20:00, where no label, fill
  or fallback looks. Proposal: accept (literal).

E36 LabelCoder-6 / LabelCoder2-4: sigma_ZL(D) for TB from the implementation's own feature _day json. AGREE.
- Text: v1.1:318 "b(t) = 1.0 x sigma_ZL(D) x sqrt(h)"; IF36:70 "The label builder and the selection read sigma_zl from
  here". A: build_labels36.py:111 (a null sigma on a non-excluded date stops TB, E33:R-B3-D5). B: build_labB36.py:118
  (never picks a folder by recency; a date without its sigma json gets no TB table).
- B3: TB labels 0 cells; A's sigma came from features/8262ba0a77e4, bit-equal to 2dd55ec363f4 on the 20 dates
  (B3_agreement.md:21-23). The production TB build reads the frozen store's sigma (E33r:671-672, PipelineReview N9).
- Proposal: accept. Reason: one sigma per implementation for labels and P8's terciles.

E37 LabelCoder-7 (and B): a TB trade whose entry used the P3.2 fallback. AGREE.
- Text: v1.1:309 "m0 of P3.4 is M_ZL as of the entry fill update"; E.32:287 "[quote removed: 18 words]".
- A: the vertical stays t + L + h; barrier candidates start after the entry fill update (lab36.py:588 `simulate_side`,
  :555 `first_barrier`). B: the same (labB36.py:429-436: "vertical barrier: tau = t + L + h"; `first_passage` from the
  update after the fill).
- Effect: no update is dropped that P3.4 admits (between t + L and the fill the needed side is missing or the book is
  bad, so the mid is undefined). B3: no fallback on the 20 dates; synthetic LP2 (entry fallback, flag 1; TB not made,
  flag 32): 0 mismatches. Proposal: accept. Reason: P3.4 states the vertical in t; the hold never passes it.

E38 LabelCoder2-3: a stop condition stops that (label, date); the run finishes the rest and exits 1. AGREE.
- A stops the whole TB build (E33:R-B3-D5); B stops the pair and records it (build_labB36.py:268). In both no table
  exists for a stopped pair, so no value differs. Proposal: accept (E.32:43-44 "Details that cannot affect an outcome
  (file layout, names, logging) are E.33's.").

E39 LabelCoder2-5: the ZL tick from data36.zl_definitions with E.31's USD check. AGREE.
- Text: v1.1:75 "Ticks: ZL 0.01 cents/lb = USD 6.00, read from the definitions". B: labB36_cal.py:284; A: cal36.tick
  (DataCoder36, ruled). measure31.read_definitions imports `databento` (RULES36 rule 3), so (b) is the allowed path.
- Proposal: accept (a disagreement stops the build).

E40 LabelCoder2-6: TB weights count h + 1 one-minute intervals when the span ends at the vertical. AGREE.
- Text: E.32:349-351 "[quote removed: 45 words]".
- B: labB36.py:353-361 (`n_intervals`). A: the same count, lab36.py:690 (`interval_set`, overlap > 1 s) and :701
  (`uniqueness_weights`) on span_end = tau + L (lab36.py:675).
- Effect: a span [t, t + h + 2 s] meets interval h by 2 s, so h + 1 intervals; weights only.
- B3: "w agrees in every joined TB row (T15 5,260, T30 4,960 rows; 0 inexact)" (B3_agreement.md:100-101).
- Proposal: accept (literal).

E41 Inherited label readings applied by both coders (E33: R-L10, L03-L10, L13, L15-L20, L23, F04, R-B3-D5, D13). AGREE.
- LabelCoder_readings.md:92-124; LabelCoder2_readings.md:110-135; the same rules in both codes (R-L10's TB row span
  [t, t + 2L + h]). B3: 0 label cells, real and synthetic (flags 1, 2, 6, 10, 17, 32 seen, B4_synth.md:86).
- Data note, not a reading: rule 5's limit band removes every grid minute of 2022-10-21 in both implementations (the
  front's last definition before 08:30 is stamped 19:00 CT on D - 1 and the book lies above its high limit all day;
  LabelCoder_readings.md:137-142), as E.33 found for ZM (user decision V52.2 kept rule 5 as written).
- Proposal: accept (IF36 section 0; not new readings).

### 3.3 Search (SearchCoder; no B)

E42 SearchCoder-1: the BH report at q = 0.10 added beside E.33's q = 0.05. AGREE.
- Text: v1.1:499 "[quote removed: 18 words]". Code: select36.py:375 (`bh_q010`). Proposal: accept. Reason: reports never enter G1-G5, the ranking or the
  walks; the protocol's report is added and nothing is removed.

E43 SearchCoder-2: one-letter set codes in registry IDs (9-character body). AGREE (a P0.4 substitution, not an open
choice; P7.1 v1.1:511-512).

E44 SearchCoder-3: the P10.3 wall-time stop. OVERRIDE.
- Text: v1.1:629-630 "a measured search wall time above the P10.3 stop"; v1.1:656-657 "The search stops when its
  measured wall time exceeds 3 x R_ZL = 23,895 s"; STAGE_E.36.md:207-209 "[quote removed: 16 words]"
- Readings: (a) the lead stops the runner from the logs (coder's choice; run_search36 has no stop, as E.33's had none);
  (b) a `--max-wall-seconds` stop in run_search36 (stop submitting, exit rc 7), with a test.
- Proposal: (b), or an equivalent watchdog launched with the search, set to 3 x R_ZL at the process counts logged before
  the first real-outcome fit and timed from the first real-outcome fold start; the lead decides whether the runner's
  logged collector-window pauses count. Reason: P10.1 says "stop at once"; the search runs detached and unattended, and
  this stage's workers were cut once by a usage limit (17:26:41), so a stop that needs the lead present can fire late.

E45 SearchCoder-4: sigma_zl must be finite and positive on all 796 OOF dates (E33:S5). AGREE (a dependency).
- Text: IF36:68 "null when undefined"; v1.1:545-546 "with the terciles of sigma_ZL(D) (ranks 1-265, 266-530, 531-796)".
  Code: search36.py:317, :341; select36.py:428-430 (ValueError on a null). Effect: 20/20 defined on the B3 dates; the
  production store's 796 dates are unchecked. Proposal: accept; the lead confirms 796 finite positive sigma_zl values in
  the production _day files before the freeze (otherwise a reading is needed).

E46 SearchCoder-5: test-only adaptations (C_15 constant in the helper, the FH15 tie-break test, N 1200). AGREE.

### 3.4 Cost and statistics (StatsCostCoder; no B; all reports under P6.4)

E47 StatsCostCoder-1: prints in a bad batch, after the last F_LAST, or with an undefined price never fill. AGREE.
- Text: v1.1:81 "Bad-book reading for MBP-1, the same for features, labels, exclusions and fills"; v1.1:488-489 "[quote removed: 28 words]". Code: cost36.py:325. Proposal: accept. Reason: 0.3 extends the bad-batch rule to fills; fewer fills is the
  E33:K03 side; each case is counted.

E48 StatsCostCoder-2: the (ii-b) converted entry must fill before the signal's exit decision. AGREE.
- Text: v1.1:490 "(ii-b) (ii) converted to market at the timeout; Topstep fee only."; E.32:267 "an entry with no such
  update before its planned exit time is not made". Code: cost36.py:420 (as cost33). Proposal: accept. Reason: the only
  reading that keeps the exit after the entry.

E49 StatsCostCoder-3: (ii) and (ii-b) at L = 1.000 s by default; the latency is a parameter. AGREE.
- Text: v1.1:488 "[quote removed: 18 words]"; v1.1:100 "[quote removed: 18 words]" Code: cost36.py:422.
- Proposal: accept. Reason: P6.4 names 0.300 s for (i) only; the slower route is the conservative one.

E50 StatsCostCoder-4: the fee is USD 5.28; E.28's "$3.70/lot" flag is copied, not applied. AGREE.
- Text: v1.1:101 "Fee f = 0.880 ZL ticks per round trip (Topstep USD 5.28 / USD 6.00". Code: cost36.py:130
  (`fee_report`). Proposal: accept (the protocol's figure, and the higher cost). Note: cost36 now writes flags 1|16 for
  an entry not made (an E36 CHANGE applying E33:L06, as lab36 does); not a reading.

### 3.5 Synthetic proofs (ProofCoder; no B)

E51 ProofCoder-1: ZL volatility as a martingale matched at h = 15. AGREE, CHANGES-E33 (P18).
- Text: v1.1:122 "[quote removed: 24 words]";
  E.32:513-514 "[quote removed: 17 words]";
  E33:P18 (E33r:1393) "mean set so E[sigma_D^2] + 1/6 = 3.15^2" (ZM's single number, matched at h = 1).
- Code: synth36.py:16, :72, :250. Implied 5.27 / 11.78 / 20.37 / 28.80 / 40.74 (-4.5%, -2.3%, 0, +2.5%, +6.6%); no
  martingale matches all five (variance ratio 0.80 at 60 min; ProofCoder_readings.md:30-31).
- Effect: against matching at h = 1 (sigma_15 = 5.52 x sqrt(15) = 21.38), sigma_15 is 4.7% lower, so at a fixed oracle
  Sharpe the net per trade is smaller and G2 (0.50 tick) is harder for the planted proof; under the null G3/G4 are
  scale-free and smaller per-trade noise makes a chance G2 pass slightly rarer (the null proof marginally easier). T30's
  barrier: b/sigma_30 is 1.00 here against about 1.08 on the standard numbers.
- Proposal: accept. Reason: the plant is calibrated at F15 (brief), so the calibration horizon is the anchor; matching
  all five would need mean reversion, which plants signal in path features under the null (P4.2: "Null: no feature
  carries signal", E.32:520).

E52 ProofCoder-2: the ZL touch spread from the B3 book states, with 1 s persistence. AGREE, CHANGES-E33 (P17).
- Text: brief_ProofCoder.md:25-27 ("[quote removed: 26 words]"); E33:P17 (E33r:1384) "Code: 2-tick touches with
  probability 0.10, i.i.d. per sample point."
- Code: synth36.py:22, :76, :133, :653; work/ProofCoder/measure_spread36.py -> zl_spread_b3.json (19:12 PDT): 11,120
  states at t and t + 1 s at the 278 marks of the 20 dates; 1/2/3/4/5+ ticks 0.308/0.542/0.129/0.017/0.004, mean 1.86;
  keep probabilities 0.4648 (A -> B) and 0.4936 (B -> C); 5+ folded to 5 (mean understated by about 0.008 tick).
- Effect: mean round trip 2.74 ticks with f (1.86 + 0.88); omitting the minute-to-minute persistence makes the planted
  proof harder; a spread has no direction, so the null is unaffected. Section 4 lists the figures that assumed 1.0.
- Proposal: accept. Reason: the brief allowed the measurement; book states only (rule 4); the marginal as measured.

E53 ProofCoder-3: three sample points per minute; barrier checks at the B points (E33:P15-P16). AGREE.
- Code: synth36.py:15; the grid G_h(D) has 278 - h rows on cal36.grid_ns (tested). Proposal: accept (inherited design).

E54 ProofCoder-4: the plant on F10_1, a Gaussian AR(1) with phi = exp(-1/5). AGREE.
- Text: v1.1:476 "As E.32 P4.2 (lines 505-534), with each planted mechanism moved to its mirror family"; E.32:526
  "[quote removed: 16 words]"; E33:P19 (E33r:1404) "F3_4
  (IOFI5) Gaussian AR(1), phi = exp(-1/5)".
- Code: synth36.py:18, :83; F10_1 = clip(z / sqrt(2/pi), -5, 5); the drift of minute j is beta z_j; F10_2 and F10_3 come
  from an independent flow; beta = 0.6224 (ProofCoder_calibration.json).
- Effect (plant memory): the expected drift over h minutes is beta z (1 - phi^h)/(1 - phi), which is (1 - e^-3)/(1 -
  e^-0.2) = 0.9502/0.1813 = 5.24 at h 15 and (1 - e^-6)/0.1813 = 5.50 at h 30, so T30 carries about 5% more drift than
  F15 against twice the diffusion variance (timing seed 9003 passed G1-G5 at F15 only). The prompt's "planted signals in
  F09c, F09p and F10" (STAGE_E.36.md:168-170) are SynthTestCoder's record-level plants (B4_synth.md section 3, 0
  mismatches), not search plants.
- Proposal: accept. Reason: the inherited P19 design with the ZL substitution; one planted column, as the lead declared.

E55 ProofCoder-5: the other 42 columns. AGREE.
- Code: synth36.py:33, :92, :316: functions of the synthetic ZL path where the protocol uses ZL's book; ZS and ZM as
  independent bar walks; volumes log-normal AR(1); calendar columns real; noise elsewhere; C.11-C.13 = 1 (E33 P-FLAGS:
  every family valid, while real data has many invalid F09 rows, e.g. L1.2 on 784 of 5,260 B3 rows). Null test: |corr|
  < 0.02 with the 15-minute move for all 43 columns. Proposal: accept. Reason: no column carries signal under the null.

E56 ProofCoder-6: the oracle uses the time-t spread state in the true class probabilities. AGREE.
- Text: E.32:526-528 (the oracle "with the P3.8 costs and the dead zone"). Code: synth36.py:85, :859 (closed form,
  checked against a 1.5 million draw Monte Carlo). Effect: a higher oracle at a given beta, so a smaller calibrated beta
  and a harder planted proof. Proposal: accept.

E57 ProofCoder-7: thresholds at N 1038; no rerun if the registered N differs. AGREE.
- Text: v1.1:119 "The synthetic proofs (P4.2) run at the thresholds of P7.2."; E.32:515-516 "if the registered N
  differs, the proofs are not rerun". Code: run_proofs36.py:54. Proposal: accept.

E58 ProofCoder-8: the run-once pin hashes every executed module, the library versions, beta and the constants. AGREE.
- Text: E33:R-L3 (E33r:33-41). Code: run_proofs36.py:94. Proposal: accept (stricter than E.33).

E59 ProofCoder-9: test seeds never touch the production folder; the 40 production seeds run together. AGREE.
- Code: run_proofs36.py:49, :446-456. Proposal: accept.

E60 ProofCoder-10: sigma_ZL(D) on the synthetic series from every interval of the 20 previous dates. AGREE.
- Text: E.32:60-62 (sigma_X(D) "[quote removed: 20 words]"). Proposal: accept (the synthetic book has a valid mid at every mark).

E61 ProofCoder-11: seed order 1, 101, 2, 102, ... AGREE.
- Text: E.32:517 "[quote removed: 17 words]". Code: run_proofs36.py:50. Proposal: accept (no result depends on the order).

### 3.6 DataCounts R1-R6 (count reports: "They are reported and change no declared choice.", v1.1:473)

E62 R1: a batch = the post-drop records after the previous F_LAST up to and including the next; records after the day's
last F_LAST form none; the day's first batch is left out of DC2. AGREE (the batch rule of E31 and E35). count36.py:8-11.

E63 R2: DC2's "at the touch" = a T with side A at the pre-batch bid, or side B at the pre-batch ask; side N is never at
the touch. AGREE. Text: v1.1:468-469 "[quote removed: 16 words]". Note: F10.9 attributes side-N prints to both sides ("side A or N", v1.1:435), so DC2 checks F10.9's
attribution for A and B prints only. count36.py:12-13.

E64 R3: the first event is searched from the T record; an event earlier in the same batch is category e (pre_T). AGREE.
count36.py:14-16.

E65 R4: category (b) = action C or M; (c) = every other later record of the batch; "leaves that price" read literally
(up or down). AGREE. count36.py:17-19.

E66 R5: DC5 compares each record's touch with the previous record's, which may lie before 08:30; pairs with an undefined
price are skipped and counted. AGREE. Text: v1.1:472-473 "DC5 the share of seconds in which the touch price fell".
Note: FD3a's principle would skip the first pair after 08:30 (a pre-open predecessor); at most one pair a date; count
only. count36.py:20-22.

E67 R6: DC3's 15-minute buckets from cumulative counters at axis marks. AGREE. Text: v1.1:471-472 "DC3 sweeps and refills
per 15 minutes on 5 dates". Code: dc3.py:5-8, :22. Notes: dc3.py says "Bucket [t0, t1)" but counts an event at exactly
t1 in the earlier bucket, so the buckets are (t0, t1]; the last bucket (13:15-13:20) is 5 minutes. DC3 runs pipeline A's
feat36.stream_zl, so its counts follow A's sweep code: dc3_counts.json (19:55) predates feat36.py's 20:27 edits and any
change from E11; rerun before it is cited.

### 3.7 TestCoder (B3 and B4 test readings; none changes a feature, a label or a selection)

E68 TestCoder-1: the B3 label tolerance. AGREE.
- Text: E.32:393-394 "labels and classes exactly equal (prices are integer ticks)". Chosen (c): nets, weights and
  mid_move within G7's numeric rule, every non-bit-equal agreement counted as "inexact" (tests_b3/compare_b3.py
  `LABEL_TOL_COLS`). B3: 0 inexact label cells in r1 and r2, so G7's literal reading (a) is met as well.
- Proposal: accept, and state the B3 label verdict under (a), which the 0-inexact count satisfies.

E69 TestCoder-2: the LT1 and LT8 draw order. RULED R-B3-T1 (accepted; work/LT1_draw.json and LT8_draw.json bind).

E70 TestCoder-3: LT8's count report. AGREE.
- Text: v1.1:453-454 "[quote removed: 20 words]". Choices: every G_15 minute of the 796 OOF dates; membership by ts_event in [t - 1 min, t); among T
  records sharing the largest ts_event the largest ts_recv (the larger count); also the share by ts_recv membership (0 by
  construction). Code: tests_b4/lt8_bars36.py (`count_minutes`). Note: under R-S1-3 (bars aggregated by ts_recv) the
  ts_event share measures 0.3's premise, not a look-ahead. Proposal: accept.

E71 TestCoder-4: LT2's scope. AGREE.
- Text: v1.1:448 "LT1-LT7: as E.32 P4.1 (lines 466-504) with 0.4's substitutions." Every kept row against every row rule
  over its whole possible span (R-L10), D's window, releases, P1.4, the book, M_ZL(t), the limit band, one front and TB
  m0; each implementation against the other's book and calendar; unexplained removals counted. Code:
  tests_b4/lt2_span36.py. Proposal: accept (stricter than the text).

E72 TestCoder-5: LT8 run 2's allowed differences. AGREE.
- Text: v1.1:451-452 "[quote removed: 27 words]". Columns that read no bar must equal production; the 17 F09
  columns and C_11, C_12 may differ (G3 ties the flags to F09 validity). Code: tests_b4/lt8_bars36.py (`judge`).
- Proposal: accept.

E73 TestCoder-6: LT8 deletes bars by replacing data36.load_bars_raw in the builder's process. RULED R-B3-T2 (accepted
as stricter than the text).

E74 TestCoder-7: LT1 compares each implementation's rebuilt row with its own production row. AGREE.
- Text: v1.1:448-449 "LT1 truncates the book at ts_recv <= t and the bars at rule B." A rebuilds D and its 20 history
  dates from the truncated inputs (E33:R-L9 (b), `--prior recompute`); B rebuilds D and reuses its production day raws
  for the history dates (build_featB36.py:20, R-L9's (a) form). Code: tests_b4/lt1_truncation36.py.
- Proposal: accept; record that B's LT1 is R-L9's weaker (a) form, which E33r:139-145 reports beside (b).

E75 TestCoder-8: LT11 window ids and fit samples. AGREE.
- Text: v1.1:457-458 "[quote removed: 30 words]" Includes L1.7's 15 bars (the feature 0 and its flag 0 if they carry
  two ids), the L1.3 fit's date count, segment starts at front changes and roll exclusions. Code:
  tests_b4/lt11_fronts36.py. Note: this sides with B in E16. Proposal: accept.

E76 TestCoder-9: label mismatches saved as locations only. AGREE (stricter than E.33; RULES36 rule 4).

E77 TestCoder-10: LT12 hand semantics read literally. AGREE, with a check.
- Text: v1.1:461-465 (LT12), v1.1:433, :435. Every F_LAST record is a state; "the states "with ts_recv in [t_c, t]"
  include all states sharing t_c"; D_b(p) over consecutive pairs from the state before the batch; side-N prints on both
  sides. Code: tests_b4/lt12_cases36.py.
- Check: if "all states sharing t_c" includes states before a change at the change's own ts_recv, LT12 encodes B's
  post-fix rule in E06 rather than A's (ii); TestCoder should say which, and the hand values follow E06's ruling.

### 3.8 SynthTestCoder (record-level synthetic streams; test code only)

E78 SynthTestCoder-1: the synthetic source also replaces data36._bar_month. AGREE. Reason: otherwise cal36.tick's
off-tick check reads real bar months; (b) keeps real market data out of the synthetic run.

E79 SynthTestCoder-2: 30 targets 2023-02-10..03-24 and 22 history dates, with their real ZL fronts, the 02-16 roll,
releases and the 03-13 DST change. AGREE (E.33's practice; both calendars checked against hard-coded lists).

E80 SynthTestCoder-3: stub bars on dates outside the generated set. AGREE. Note: run 1 exposed E26's latent segment
difference (B breaks on a date with no ZS or ZM bars, A does not); real data has bars on every date.

E81 SynthTestCoder-4: TB sigma fixed at 5.5 ticks in phase 1, then each implementation's own sigma. AGREE (T15 and T30 0
cells with own sigma, B4_synth.md:69-70).

E82 SynthTestCoder-5: label hand values from P3.2-P3.7 with the inherited rulings; w not hand-computed. AGREE.

E83 SynthTestCoder-6: F10 plant checks against each builder's own reference. AGREE. Reason: it keeps the plant check on
the window mechanics while R-B3-F3/F4 settle the references.

E84 SynthTestCoder-7: F09 hand values (the bar stamped u - 1 min; one-id sigma intervals; L1.3 samples). AGREE.

E85 SynthTestCoder-8: the LT5 canary LEAK(t) = y(t - 1 min) (E33:T-LT5, inherited). AGREE. Text: STAGE_E.36.md:165-166
"a deliberately leaked feature must be caught and give an absurd CV score". It replaces F10_1 in pytest tmp folders only.

E86 SynthTestCoder-9: generator semantics (per-order events; one ts_recv and one ts_event per batch except the planted
rule-2 record; post-fill reductions on the T record 35%, a later C or M record 57%, a later batch 8%; side N 13.7%).
AGREE. Note: with one ts_event per batch a trade set spans two batches only when consecutive batches share a ts_event,
so E11's case is thin on these streams; B3 r3 on the real dates is its test.

### 3.9 Readings added after the B3 rulings (FeatureCoder2_readings.md re-read 20:40:09)

E87 FeatureCoder2-32: RF15 validity under R-B3-F4 (the union). AGREE.
- Text: LR:116 "F10.11's refill depends on F10.10's emptied-level rule, so RF15 follows."; v1.1:437 (F10.11).
- B: an RF15 window is invalid when it holds a not-computable sweep test or a not-computable refill test (dayB36.py:308-309).
  A: the same union under FeatureCoder-8 (feat36.py:790 for rbar_15; :1169 `d.wok(p, 15, ("rf_bad", "sw_bad"))`).
- B3: no real-date cell (FeatureCoder2_readings.md:257-258); r3 pending. Proposal: accept. Reason: the union reports
  nothing either reading leaves undecided; A and B now apply one rule.

E88 FeatureCoder2-33: when a refill test is not computable. CONFLICT (latent), OVERRIDE (A).
- Text: v1.1:437 "[quote removed: 36 words]"; LR:115-116 "[quote removed: 17 words]".
- B: not computable when (i) the test would read a bad state (its batch, or the state before it, is bad) and a
  computable sweep at its price on its side, or a not-computable set, lies within the 100 ms before it; or (ii) its states
  are good, it makes p the touch again, no computable sweep at p matches, and a not-computable set lies within the 100 ms
  before it (FeatureCoder2_readings.md:169-174; bookB36.py:292-297 `refills(with_nc=True)`). A: a candidate (an A record
  inside the refill window of a computable sweep) is not computable only when its own batch is bad (feat36.py:509-514);
  its "makes p the touch again" test compares with the previous record's raw state (feat36.py:462-465, `apx[j - 1]`),
  even when that state belongs to a bad update.
- Effect: differs (1) when the A record's predecessor state is a bad update and its own batch is good, and (2) when a
  not-computable set lies within 100 ms before an A record that A's union does not catch (the set just before the
  window start, the A record inside). No real-date cell (0 bad updates in open time on the 319 pass-1 dates).
- Proposal: B's -33; A adds the predecessor-state test and the not-computable-set case. Reason: R-B3-F4 forbids a test
  computed from a bad state, and 0.3 makes the book undefined from a bad update to the next good one; a set that could
  not be tested may have emptied p, so the refill count is unknown.

E89 FeatureCoder2-34: precedence of the skipped-interval rule over R-B3-F3/F4. AGREE.
- B: a pair or set excluded by FeatureCoder2-13 (its two records not in one open interval) is in no window, so it never
  invalidates one, even when the pre-open state is one-sided or bad (FeatureCoder2_readings.md:176-178). A: the same
  order in code: a bridging pair never reaches the one-sided test (feat36.py:389-394, FeatureCoder-5), a bridging set
  returns before the bad test (feat36.py:553-556), an OFI pair is tested only inside one interval and id (:485-489).
- Proposal: accept. Reason: E33:R-B3-FD3a (d) keeps such a term out of every window; it cannot then void one.

## 4. Spread assumption

The measurement (ProofCoder_readings.md:47-53; E52): ZL touch spreads as book states at t and t + 1 s at the 278 minute
marks of the 20 B3 dates, 11,120 states, all with a defined mid: 1 / 2 / 3 / 4 / 5+ ticks 0.308 / 0.542 / 0.129 / 0.017
/ 0.004, mean 1.86 ticks. The labels read the spread at t + L and t + h + L (P3.3), the same instants. Below, every
place in the four documents where a spread of 1 tick (or a half-spread of 0.5) enters a number. Arithmetic substitutes
1.86 for the stated 1.0 in each document's own formula; no outcome enters (RULES36 rule 4). Two derived values recur:
the planning round trip c_f = 1.86 + 0.5 + 0.88 = 3.24 ticks (was 2.38, +36%), and the label round trip at the mean
spread, (s_entry + s_exit)/2 + f = 1.86 + 0.88 = 2.74 ticks (was 1.88).

| # | where | quote (verbatim) | enters | at a 1.86-tick mean |
|---|---|---|---|---|
| 1 | v1.1:122-124 (0.5) | "[quote removed: 18 words]" | planning cost; 0.5: "for thresholds and power only" | up: 3.24 |
| 2 | v1.1:244-245 (F09c) | "[quote removed: 19 words]" ... "cost per sigma 0.085 against ZM's 0.092" | F09c break-even | up: 3.24 x 0.11 / 0.5 = 0.713 (71%; ZM's 70%); / 0.75 = 0.475 (48%); cost per sigma 3.24 / 28.10 = 0.115, above ZM's stated 0.092 |
| 3 | v1.1:264-265 (F09p); M:827 | "[quote removed: 22 words]"; "[quote removed: 18 words]" | noise behind dropping k = 1 | ZL's half-spread enters only if ZL is read from bar closes: sqrt(2) x sqrt(1.136^2 + 1.000^2 + 0.93^2) = 2.51; the protocol reads O = M_ZL, for which M:45 gives "2.14 ticks with ZL's price from its BBO mid" (no ZL term): unchanged; the ZS and ZM half-ticks are not measured here; k = 1 stays dropped |
| 4 | v1.1:527, :639 (P7.2, K2) | "[quote removed: 22 words]"; "e80_test(c) = SR80_test(N_reg, T_test) x SD(X_D,c) / nbar_c" | power, e80, K2 | unchanged: e80 = SR80_test sigma_h / sqrt(n) (M:1529) and K2 hold no spread term; what rises is the gross edge needed to reach them (row 6) |
| 5 | v1.1:541 (P8 G2) | "G2 Edge: mean net per trade >= 0.50 ZL tick" | gate on measured net | threshold unchanged; labels and the simulation use measured spreads, so the gross needed rises by about 0.86 tick a round trip against the 1-tick plan |
| 6 | M:143, :149-151 | "(A3) the round trip is c_f = 2.38 ticks (USD 14.28) at Topstep (shared facts)"; "[quote removed: 17 words]" (and the 30, 60 rows) | R-squared hurdle | up: R2 = (g/(sigma_h k))^2 scales with g^2, (3.24/2.38)^2 = 1.85; h 30 top decile (3.24/57.96)^2 = 0.00312 (was 0.00169); g = c_f + e80: 4.14 / 5.05 / 6.94 at h 15 / 30 / 60 (was 3.28 / 4.19 / 6.08) |
| 7 | M:289 | "with rho = 0.1, about 0.2 tick, against c_f = 2.38 ticks." | illustration | the gap widens (0.2 against 3.24) |
| 8 | M:588-589 | "[quote removed: 21 words]" | warning | borne out: 0.542 of the states are 2 ticks |
| 9 | M:631-632 | "Break-even share s_L* = 2.38 x 0.11 / (D (1 - 2^-m)): 0.52 at" ... "0.35 at m = 2; 0.26 even with full reversion." | F09c break-even | up: 0.713 / 0.475 / 0.356 (3.24 x 0.11 = 0.356) |
| 10 | M:713-714 | "a configuration needs G >= 2.38 + 1.81 = 4.19 ticks at h 30"; "i.e. s_L x D x (1 - 2^-m) >= 4.19 x 0.11 = 0.461 c/bu." | F09c hurdle with e80 | up: 3.24 + 1.81 = 5.05; 5.05 x 0.11 = 0.556 c/bu |
| 11 | M:734-735 | "[quote removed: 26 words]" | ZL against ZM | reverses: 3.24/9.09 = 0.356 c against ZM's stated 0.350 c (ZL about 2% dearer) |
| 12 | M:742, :971 | "dislocation is 1.29 ticks, below 2.38 even with full reversion."; "1.29 < 2.38 even at full reversion" | F09c kill-line reading | strengthens (1.29 against 3.24) |
| 13 | M:744-746 | "Spread sensitivity: c_f assumes a 1.0-tick ZL spread [u]." ... "[quote removed: 26 words]" | sensitivity | the measured mean lies between: c_f 3.24, s_L* 0.713 |
| 14 | M:819 | "break-even f = 2.38/9.09" | F09p break-even share | up: 3.24/9.09 = 0.356 (was 0.262) |
| 15 | M:1048 | "(2.38/28.10 = 0.085" | cost per sigma | up: 0.115 |
| 16 | M:1169, :1266 | "c_f 2.38 (spread assumed 1.0 tick [u]; sensitivity at the measured spread, (a)3)."; "[quote removed: 18 words]" | definition | 3.24 |
| 17 | M:1305-1306 | "cost s + f = 1.88 at a 1-tick spread"; "p* = 0.5 + 1.88 / (2b) = 0.544 / 0.531 / 0.522." | TB break-even hit rate | up: 0.5 + 2.74/(2 x 5.52 sqrt h) = 0.564 / 0.545 / 0.532 |
| 18 | M:1358, :1367-1368 | "at 1-tick spreads d = 1.880 ticks."; "[quote removed: 20 words]" | label dead zone (planning view; the label measures it row by row) | up: d = 2.74 on average; P(dead zone) 0.107 / 0.078 / 0.057 (was 0.0735 / 0.0533 / 0.0392); q* = 0.5 + d/(1.596 sigma_h) 0.584 / 0.561 / 0.545 (was 0.5578 / 0.5419 / 0.5308) |
| 19 | M:1379-1381 | "\| c_f (E.32b planning) \| 15 \| 2.380 \| 0.1168 \| 0.0930 \| 0.5732 \|" (and the 30, 60 rows) | break-even probability | up: q* = 0.5 + 3.24/(1.596 sigma_h) = 0.600 / 0.572 / 0.553 (was 0.5732 / 0.5531 / 0.5390) |
| 20 | M:1392 | "[quote removed: 23 words]" | illustration | 2.74 x 6 = USD 16.44 |
| 21 | M:1457-1460 | "(0.79 at a 1-tick spread, 0.65 at 2 ticks)"; "Market entry beats the trade-through limit at every positive-edge row, by 0.45-1.30" | execution choice (market selects) | the measured book is mostly 2-tick; the table's s = 2 rows (V_M - V_L 0.48 / 0.75 / 1.30) keep the market ahead: the choice stands |
| 22 | E.34_RETURN.md:128-129 | "ZL must close 52% of a dislocation within one half-life (ZM 0.70)" | summary of row 2 | up: 71%, about ZM's 0.70 |
| 23 | E.34_RETURN.md:24-25, :237 | "[quote removed: 23 words]"; "Sharpe of about 0.20 (0.97-3.74 ticks a trade)" | power | unchanged (row 4) |
| 24 | P10_compute_ref.md | (none) | - | no spread enters (grep: only compute "fixed cost" terms, lines 47 and 121) |
| 25 | the planted signal: v1.1:476 with E.32:526 | "[quote removed: 16 words]" ... "has a daily Sharpe of 0.35 net" (E.32:526-528) | proof plant size | no protocol figure assumes a spread; beta is set net of the generator's costs, so a wider spread needs a larger beta; ProofCoder's beta 0.6224 already uses the measured spreads (E.33's generator used 1-tick touches with 2 ticks at 0.10, E33:P17) |

In words: the 1.0-tick figure enters only planning numbers (c_f and what is derived from it). No declared choice of
P1-P8 uses c_f: the labels, G2, K2 and the proofs use measured spreads (0.5: "the run stage never uses them in place of
a measurement"), so nothing in the pipeline changes. The planning conclusions move against the program: F09c needs ZL
to close about 71% of a 1-cent dislocation in one half-life (not 52%), ZL's stated cost advantage over ZM per crush cent
disappears, and the R-squared hurdle rises by about 85%. Not spread-dependent: sigma_h, the SR thresholds of P7.2, the
trade caps 17 / 8 / 4 and the e80 formula.

## 5. Readings each later reviewer should look at first (at most 10; P = PipelineReviewer, M = MathReviewer)

1. E03, R-B3-F3 (P, M): the ruling against v1.1:431/435's "contributes 0 and is counted"; it decides F10.1-F10.3, F10.9
   and their references wherever a one-sided or bad state falls in an open-time window.
2. E22, R-B3-F5 (P): A's fix for the corrected ruling (per-window G2 rule; a hand test whose switch comes after t).
3. E06 (M): the new A/B difference in F10.7's state set after B's R-B3-F1 fix; with TestCoder-10's LT12 semantics (E77).
4. E02 (M): staleness at window sample points ((d) decides 878 cells on the 20 B3 dates; both implement it) and the
   clock at 08:31.
5. E11 (M): one sweep test per trade set at its completing batch end; 51 two-batch sets on 319 dates.
6. E08 (M): QI1s at a locked or crossed touch (synthetic 03-16 11:45).
7. E16 with E75 (P): L1.7 and LT11's two-id rule.
8. E44 (P): how the P10.3 stop is enforced on a detached, unattended run.
9. E32 and E33 (P): IF36 3.2's mid_move and entry_ok wording against the protocol and R-B3-D2.
10. E51, E52 and section 4 (M): the proof generator's volatility horizon and spread, and the planning figures that
    assumed a 1-tick spread (c_f 2.38 to 3.24 at the measured mean).
