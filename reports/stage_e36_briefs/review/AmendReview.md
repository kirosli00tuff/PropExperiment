# AmendReview: protocol v1.0 -> v1.1 (Stage E.36 S2)

Reviewer: AmendReviewer-FableXHigh (claude-fable-5-1, effort xhigh), independent of the lead that wrote v1.1.
Review window: 2026-10-29 16:55-17:03 PDT (from `date`). Read-only; the only file written is this one.
Scratch: /tmp/claude-1000/-home-kiros-li-Documents-GitHub-PropExperiment/f7d6621d-9f46-492a-af53-fda3f20c9c48/scratchpad/amendreview/
(my.diff, sections.py/.out, numtok.py/.out, dsr_demo.py/.out).

## Verdict: GO

The diff touches only the three allowed changes (a), (b), (c); P7, P7.1, the P7.2 table, P8, P9.1, P9.2, P9.5,
P10 and P10.1-P10.5 are byte-identical; the amended check (1) DSR is the same function on the same arguments as
check (2); and nothing in the new text can have come from an outcome. No BLOCKING item. One SHOULD FIX that lies
outside v1.1's text (the registration's hash list), and five NOTES. v1.1 needs no further edit; any edit now would
change its hash and void this review.

Hashes at review time (sha256):
- v1.0 reports/stage_e34_zl_protocol.md: 46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b
- v1.1 reports/stage_e34_zl_protocol_v1.1.md: 4c37e4b793eb822830b884fb7bf386e3837a02a6205502332aa972c80b45012c
- reports/stage_e36_briefs/protocol_v1.1.diff: 4a10d61c03fb6161e3b536a290b0325d8b202ae7d3be223ee437ca7f1c632959
- reports/stage_e36_briefs/make_protocol_v1.1.py: 9a4189eb6857600a4f662468ad1a07a086751074ba05412201fdd3c8bca33f48

## Checks (brief items 1-8)

### 1. v1.0 sha256: PASS
`sha256sum reports/stage_e34_zl_protocol.md` = 46556059b09b8317... = the brief's expected value = the value in
reports/stage_e34_zl_protocol.sha256 line 1 = `git show HEAD:reports/stage_e34_zl_protocol.md | sha256sum`.
`git diff HEAD -- reports/stage_e34_zl_protocol.md` is empty; last commit 9a8916a (2026-10-29 15:52:44 PDT). The
file's mtime (15:47:35 today) is the E.34 freeze, not an E.36 edit. v1.1, the diff and the script are untracked
(`??`), as expected before the stage commit.

### 2. Diff reproduction: PASS
`diff -u reports/stage_e34_zl_protocol.md reports/stage_e34_zl_protocol_v1.1.md > scratch/my.diff` (rc 1 = differs),
then `cmp reports/stage_e36_briefs/protocol_v1.1.diff scratch/my.diff` -> rc 0, byte-identical including the two
timestamp header lines (mtimes v1.0 15:47:35.386, v1.1 16:51:19.693). 68 lines, 3 hunks, 12 removed and 24 added
lines; 684 -> 696 lines.

### 3. Classification of every changed line: PASS (nothing outside (a)-(c))
Line numbers are the stored diff's (D) and v1.1's (L).

| Hunk | Removed (D / v1.0) | Added (D / v1.1) | Class | Content |
|---|---|---|---|---|
| 1 `@@ -1,18 +1,25 @@` | D6 / v1.0 L3 | D7-9 / L3-5 | (c) | "Status: FROZEN v1.1 (2026-10-29, Stage E.36 lead ...)" plus the one-line description of what v1.1 adds and the diff path; "v1.0's review rounds: ..." |
| 1 | D13-14 / v1.0 L10-11 | D18-21 / L9-12 | (c)+(b) | hash pointer for v1.1 and v1.0; "[quote removed: 18 words]" |
| 1 | D15 / v1.0 L12 | D22 / L13 | (b) | E.32b-D2 "Decided: yes (V58 item 1)" |
| 1 | D16 / v1.0 L13 | D23-24 / L14-15 | (b) | E.32b-D3 "Decided: yes, for this program only; K0 does not fire (V58 item 2)" |
| 1 | D17 / v1.0 L14 | D25-26 / L16-17 | (b) | E.32-D2 "[quote removed: 19 words]" |
| 1 | D30 / v1.0 L24 | D31-32 / L21-22 | (b) | OC-5 "[quote removed: 16 words]" |
| 2 `@@ -581,14 +588,18 @@` | D40-42 / v1.0 L584-586 | D43-47 / L591-595 | (a) | P9.3 check (1): V = 1/(T_test - 1) "amended from V14 c's variance by E.32-D2, P9.4"; "[quote removed: 17 words]" |
| 2 | D52 / v1.0 L592 | D53-55 / L600-602 | (a) | P9.4 heading "(decided 2026-10-29: amended; V58 item 3)"; "[quote removed: 45 words]" |
| 3 `@@ -602,7 +613,8 @@` | D63 / v1.0 L605 | D64-65 / L616-617 | (a) | P9.4 close: "they would have been upper bounds" (tense); "adopted by the user (V58 item 3)" |

The script reports/stage_e36_briefs/make_protocol_v1.1.py makes exactly these six exact-once replacements after
asserting the source hash (lines 13-16, 68-71); its EDITS list is the diff. I did not run it.

### 4. P7, P8, P10 and every threshold byte-identical: PASS
scratch/sections.py splits both files at every `#` heading (57 sections each) and compares bytes per section. Only
three differ: the preamble (v1.0 L1-38 -> v1.1 L1-45), "### P9.3 One read and the pass bar" (L582-590 -> L589-599),
and P9.4 (whose heading changed, so it appears as removed/added). Identical (sha256 prefix equal, `True`):
"## P7. The search budget and the thresholds" 7f27d7d5, "### P7.1 Budget" d8f073b6, "### P7.2 Thresholds at
N = 1038 (... T_disc 796, T_test 870)" 0f7756a4, "## P8. Selection rule (mechanical)" 816d0f84, "## P9." fa2eecea,
P9.1 a90b561a, P9.2 e7524299, P9.5 aa940b0d, "## P10." 39234609, P10.1 311afd33, P10.2 f463a47a, P10.3 c5e9231c,
P10.4 7ca0a618, P10.5 0047d72e. The 51 other sections are identical too (sections.out).
Token line-counts v1.0 | v1.1: `K = 9` 2|3, `t > 3.0` 1|2, `PBO < 0.5` 1|2, `DSR > 0.95` 3|3, `1/(T_test - 1)` 2|5,
`0.845` 1|1, `1038` 5|5, ` 838` 2|2, `200 configurations` 4|5, `N_before + 62` 1|1, `power rule` 1|1, `K0` 3|4,
`K1` 4|4, `K2` 4|4. Every increase is in the new P9.3/P9.4/header lines restating the same values (table above).

### 5. (a) says what V58 item 3 and v1.0's P9.4 say, no more: PASS
- V58 item 3 (docs/DECISIONS.md L1181-1184): "[quote removed: 37 words]" v1.1 L601-602 and L592-593 say exactly this; L594-595 adds the prompt's own sentence (STAGE_E.36.md
  S2 last bullet: "the test stage implements and tests it before the read"). v1.0's P9.4 recommendation (v1.0 L605,
  E.34_RETURN L243-245): "amend for this test" -> v1.1 L616-617 "adopted by the user (V58 item 3)". No new number,
  rule or scope.
- Equality of the amended check (1) DSR and check (2): both are `funnel.multiple_comparisons.deflated_sharpe_ratio(
  observed_sharpe, n_observations, n_trials, sharpe_variance, skewness, kurtosis)` (funnel/multiple_comparisons.py
  L81-88), a pure function: SR0 = expected_max_sharpe(N, V), z = (SR - SR0) sqrt(T - 1) / sqrt(1 - skew SR +
  (kurt - 1) SR^2 / 4), DSR = Phi(z). With the same N, SR, T, skew and kurtosis and the same V = 1/(T_test - 1), the
  two calls are the same arguments, so DSR_(1) == DSR_(2) exactly. Demonstrated on synthetic inputs only
  (scratch/dsr_demo.py, N = 1038, T in {600, 800}, SR in {0.10, 0.20, 0.25}, three skew/kurtosis pairs): all 18
  pairs `equal=True`. DSR is monotone decreasing in V (same script: V x 0.25 .. x 8 at SR 0.20, T 800 gives DSR
  0.99997 -> 0.00019, SR0 0.058 -> 0.327). Hence: before the amendment the conjunction "(1) and (2)" could never
  fall below (2) because (2) was there; after it, (1)'s DSR term IS (2), and (1) still carries Holm, t and PBO, so
  the pass set of "(1) and (2)" equals the pass set of (1), a subset of (2)'s. The bar cannot fall below check (2).
  (No market data or outcome touched: the inputs are literals in the script.)
- Holm K = 9, daily t > 3.0, CSCV PBO < 0.5 unchanged: v1.1 L591-593 and L601-602 restate them verbatim; code
  constants HOLM_K = 9, DSR_MIN = 0.95, T_MIN = HLZ_HURDLE (3.0), PBO_MAX = 0.5 (screening/stage_e_verdict.py L84-91)
  untouched (prompt S2 forbids changing that file in E.36; nothing under screening/ is modified: `git status`).

### 6. (b) each decision line matches V58 items 1-4 and adds nothing: PASS
| v1.1 line | v1.1 text | V58 (DECISIONS.md L1176-1186) | Match |
|---|---|---|---|
| L13 | "Decided: yes (V58 item 1)" | item 1 "[quote removed: 16 words]" | yes; omits the coupling, which item 3 (also decided) makes moot |
| L14-15 | "Decided: yes, for this program only; K0 does not fire (V58 item 2)" | item 2 "[quote removed: 20 words]" | yes |
| L16-17 | "[quote removed: 19 words]" | item 3 as quoted in check 5 | yes |
| L21-22 | "[quote removed: 16 words]" | item 4 "[quote removed: 19 words]" | yes; "as written" is the prompt's (b) wording; the N rise is already v1.0's P7.2 |
| L11 | "NOT REGISTERED at this writing; Stage E.36 registers it." | item 6 "D5 is met by Stage E.36 ...: amendment, registration and discovery search" | yes |
No new rule, number or scope in any of them.

### 7. No outcome was read to make it: PASS (as far as text and state can show)
- scratch/numtok.py: every numeric token in the 24 added lines (0, 1, 2, 3, 4, 7, 9, 10, 14, 29, 31, 32, 34, 36,
  43, 58, 62, 0.5, 1.0, 1.1, 200, 256, 3.0, 5.5, 9.3, 9.4, 0.95, 2026) occurs in v1.0; "tokens absent from BOTH
  v1.0 and V58: []". The only identifiers new to v1.1 are administrative: E.36, V58, the v1.0 path, the diff path and
  the v1.1 hash-file path. No statistic, P&L, count or label value appears.
- ledger/trial_registrations.jsonl: 10 lines; last entry r009-E33, n_before 538, n_after 838; `grep -ci 'e36\|E\.36'`
  = 0. N = 838, no E36 registration.
- /mnt/large-storage/market_data/PropExperiment/derived/e36/ does not exist; derived/ holds only `e31` and `e33`
  (names only; nothing opened).
- reports/stage_e36_STATE.md L21: "S2 v1.1 + diff | lead | done (unhashed) | 16:51"; the script, v1.1 and the diff
  carry mtimes 16:51:19.672/.693/.696, one deterministic run. The script is pure string replacement on v1.0 with
  a hash assertion; nothing it writes depends on any input but v1.0.
- Scope of this check: I can show the text contains nothing an outcome could supply and that no outcome tree or
  registration exists; I cannot observe what the lead's session read. The firewall files of RULES36 item 1 were not
  opened by me.

### 8. Wording a later test stage could misread: see SHOULD FIX 1 and NOTES 1-3

## BLOCKING
None.

## SHOULD FIX
1. (Outside v1.1; for the hash file and the registration note, not a change to the protocol text.) v1.1 L664-670
   (P10.4, unchanged from v1.0 by design) reads "The sha256 of: this protocol; ... They are listed in
   reports/stage_e34_zl_protocol.sha256." That file's first line is v1.0's hash (46556059...). With v1.1 binding
   (prompt S2 "From here on v1.1 binds"; header L9), a registration that copies P10.4 literally would carry v1.0's
   hash as "this protocol". P10 is outside (a)-(c), so P10.4 must stay as it is; the resolution belongs to the two
   artefacts the prompt creates. Exact fix: write reports/stage_e36_zl_protocol_v1.1.sha256 in sha256sum format with
   v1.1 first and v1.0 second, no other lines:
   `4c37e4b793eb822830b884fb7bf386e3837a02a6205502332aa972c80b45012c  reports/stage_e34_zl_protocol_v1.1.md`
   `46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b  reports/stage_e34_zl_protocol.md`
   and in the ledger entry's `note` field cite "protocol v1.1 4c37e4b7 (reports/stage_e36_zl_protocol_v1.1.sha256);
   v1.0 46556059 and the P10.4 list in reports/stage_e34_zl_protocol.sha256". The lead decides the registration
   content; this is the reviewer's exact text.

## NOTE
1. v1.1 L594-595 "[quote removed: 17 words]"
   The wording matches prompt S2 and needs no change, but a test-stage implementer must not read "in its verdict
   call" as "a call argument suffices": `edge_chain` (screening/stage_e_verdict.py L537-553) takes no variance
   argument; `dsr_table` (L216-219) computes `statistics.pvariance` of the member Sharpes internally; and SF-1
   (L552-553, `DSR_VARIANCE_UNDEFINED`) returns "no DSR" for a single series. Implementing (a) means a harness change
   (screening/ is pinned by harness v14, so a new harness hash) or a registered equivalent call path, and SF-1's
   undefined branch must not fire for a lone Tier A finalist, which is the case the amendment exists for (P9.4
   table row 1). Record this in the test stage's brief; nothing to change in v1.1.
2. v1.1 L592-593 and L593 now state the same DSR twice (check (1)'s DSR term and check (2) both at the registered N
   with V = 1/(T_test - 1)). Retained on purpose (prompt (a): "check (2) unchanged"). For the P9.4 sentence "Amending
   makes the program DSR equal check (2)" to hold numerically, the test stage must compute check (2) with the same
   moment conventions as `moments()` (L178-188: population sd, raw kurtosis, n = T_test) and the same N. If it uses
   another convention the two numbers differ slightly and "both pass" still protects the bar; no change to v1.1.
3. Three unchanged v1.0 sentences keep forward-looking wording that the header now resolves: L60-61 "[quote removed: 20 words]"; L294-295 "[quote removed: 17 words]"; L694-695 "[quote removed: 16 words]". Each reads correctly through its pointer to the header's "Decided:" lines (L13-22) and P9.4;
   all lie outside (a)-(c) and were rightly left alone. A later reader takes the header as the authority.
4. The hash file named in L9 (reports/stage_e36_zl_protocol_v1.1.sha256) does not exist at review time; the prompt
   writes it after this review, so this is expected, not a defect. The protocol file keeps the e34 name
   (reports/stage_e34_zl_protocol_v1.1.md) while the hash file carries e36; both names are the prompt's. Any edit to
   v1.1 after this review, including for a NOTE, changes 4c37e4b7... and requires a new diff and review.
5. Header L3-5 attributes v1.1 to "Stage E.36 lead Opus 5.5 max" and keeps the v1.0 review history verbatim. The
   "v1.1 carries its sha256 ... any later edit voids the freeze" sentence (L9-11) is self-consistent because the hash
   lives outside the document.

## Inputs read (all read-only)
reports/stage_e34_zl_protocol.md (by sections and line ranges), reports/stage_e34_zl_protocol_v1.1.md (same),
reports/stage_e36_briefs/protocol_v1.1.diff (whole, 68 lines), reports/stage_e36_briefs/make_protocol_v1.1.py
(whole, 73 lines), docs/prompts/STAGE_E.36.md L105-132, docs/DECISIONS.md L244-266 (V14), L1088-1098 (E.32 D2
open item), L1173-1199 (V58), reports/E.34_RETURN.md L235-252, reports/stage_e32_discovery_protocol.md L805-816
(check (2) origin), screening/stage_e_verdict.py (grep and L197-207, L537-556), funnel/multiple_comparisons.py
L81-115, ledger/trial_registrations.jsonl (last line, cut to 600 chars), reports/stage_e36_STATE.md (grep),
reports/stage_e36_briefs/checks_start.txt (head), reports/stage_e34_zl_protocol.sha256 (whole). No market data, no
derived/ file, no RULES36 firewall file.
