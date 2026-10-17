# Stage E.22 Part A facts: clusters K5 and K3 (read-only extraction)

Sources read: reports/E.4b_RETURN.md (E4b), reports/E.4c_RETURN.md (E4c), reports/E.5_RETURN.md (E5), reports/stage_e5_k5_start_power.md,
reports/stage_e_k5_member_freeze.json, reports/stage_e_k3_member_freeze.json, the runner output folders (JSON records), reports/stage_e2a_epsilon.json,
reports/stage_e2a_vehicle_sizes.json, reports/stage_e2a_source_window_amendment.md, the E.4b/E.4c specs, E.4c audit, E.5 harness rulings.
No bar/parquet/dbn file was read; no tracked file edited. Times in the sources are PDT.

## 0. Cluster freezes (verified by sha256sum of the files, this session)

| Cluster | Freeze file | sha256 (computed now) | Members | created_utc | members_dir | Commit |
|---|---|---|---|---|---|---|
| K5 | reports/stage_e_k5_member_freeze.json | 1d0c974f18e884e1ad073d8f6f94d7bb70ee6f43971c7f23ccacab54103b3655 | 11 | 2026-09-27T12:45:53+00:00 | strategy/members/k5 | 09f1999 (E4b:8-9, 29) |
| K3 | reports/stage_e_k3_member_freeze.json | c4fb5da41d69a6be54ea07d1ab35bd2b238d1fbeafaeb3008b886f8fc6888d95 | 30 | 2026-09-27T16:35:11+00:00 | strategy/members/k3 | c5dfd5c (E4c:9-10, 30) |

Both match the values quoted in E4b:9 / E4b:46 and E4c:48 ("K3 cluster freeze OK c4fb5da4... 30 members"). Harness at screening: v4 82ae8536738ca43395f43356840c0b799a7925b7b75ddb4fc1353d3ab7491009 (E4b:3). At E.5 the harness became v5 ba925a97... then v6 9a8ebe7364beb7980eaea923888e06c2da253b7ff8ce2ce771b55045caf22f87 (E5:8-11); "Cluster freezes K2, K5 and K3 unchanged" (E5:185). Freeze schema: stage_e_member_freeze/1. Each freeze member entry holds: factory, label, legs (all `traded: true`, one leg each), module, ordinal.

### Member code files listed by the freezes (path : sha256)
K5 (reports/stage_e_k5_member_freeze.json, "files"):
- strategy/members/__init__.py : e3b0c442...b855 (0 bytes)
- strategy/members/k5/__init__.py : e3b0c442...b855 (0 bytes)
- strategy/members/k5/_calendar.py : 8c23f8f17d56136ff69adb72e8f81a5fa60f2707a7f62fd67576b9219a3b71d1
- strategy/members/k5/_event_common.py : 3c1053d9284dfcb5f49b28ed32a89848ab04197724cf462299ee7ac3e86ec05c
- strategy/members/k5/_port_common.py : 832cd2efa5db1c5c98a95c32e1518b835839faebca2440e67475ba7c137bf4b1
- strategy/members/k5/_releases.py : 9b183f14a6eaf61c48fa84686ba239d3139c208377a9c4f88c7e01058cd7d1e6
- strategy/members/k5/cp1.py : 7681195b250ef7f0da5f1f7e4e1d241384750117e491aeff79f79ed6f45730b7
- strategy/members/k5/cp2.py : aa123ffe1d5b62827c29db98306154484d97bf4cc4b1827f94b607c03d525184
- strategy/members/k5/cp3.py : 24f319618b0d54817e6204c4d335e4479b4bdde20447f000c67c8d35cbf924ef
- strategy/members/k5/fomc.py : 0fb73eb152fbba173d4a5d34bfae60dc6dfba18312690201d7db0a7148a68122
- strategy/members/k5/ovr.py : d079967be413cc54ea7c59603c1625410b3c9c0907d4c32239daff482d726270
- strategy/members/k5/pmfix.py : 4167234fcb30b81235a1ddd1c38838cc18e352b75a547c45115ee074381a47a4
- strategy/members/k5/preauc.py : 0dcaeda8e715267857e95aef1b04571d508e3b58249a8ead407e0bd6429adede

K3 (reports/stage_e_k3_member_freeze.json, "files", 16 paths; hashes in the JSON): strategy/members/__init__.py, strategy/members/k3/{__init__, _calendar, _clocks, _event_common, _mehedge_signal, _port_common, cp1, cp2, cp3, ecbfix, ldnmom, ldnrev, mehedge, tkypost, tkypre}.py (E4c:180 "the freeze's 16 files").

Factory/module per member: K5 `make_mgc` / `make_mhg` in strategy.members.k5.<cp1|cp2|cp3|preauc|pmfix|fomc|ovr>; K3 `make_6e|6a|6b|6c|6j|6s|6n` in strategy.members.k3.<cp1|cp2|cp3|ldnrev|ldnmom|mehedge|ecbfix|tkypre|tkypost> (the freeze's members list, ordinals 1-11 and 1-30; ordinals match the screening ordinals below).

## 1. Tier A as each return states it (quoted)

- E4b:13 : "| A | K5-fomc-01 MGC | 8 | +2.3498 | 1.846 |" (E4b:12-16 summary table; Tier B line 15: "cp1 MGC, cp2 MGC, cp3 MGC, cp3 MHG, preauc MGC, ovr MGC, ovr MHG").
- E4b:118 : "[quote removed: 40 words]"inconclusive by design" under D4's power check."
- E4b:131-133 : "[quote removed: 37 words]"
- E4c:14 : "| A | K3-ldnrev-01 6E | 12 | +0.2842 | 1.422 |" (E4c:13-17; "[quote removed: 18 words]"; "excluded (coverage, not screened) | K3-cp1-01 6S (0.9373), K3-cp1-01 6N (0.9209), K3-cp2-01 6N (0.9461)").
- E4c:151-153 : "[quote removed: 31 words]"inconclusive by design" under D4's power check."
- E4c:158-160 : "[quote removed: 53 words]"
- E5:24 : "[quote removed: 30 words]".
- docs/STAGES.md:94 and :98 repeat: Tier A K5-fomc-01 MGC; Tier A K3-ldnrev-01 6E.
- Each cluster has exactly one Tier A trial; the K5 freeze therefore adds no "other K5 Tier A trial" for E.22 A1 (STAGE_E.22.md:53-55). Cluster records: reports/stage_e4b_k5_screen/K5_research_cluster.json and reports/stage_e4c_k3_screen/K3_research_cluster.json have `not_tiered {}`, `refused_members {}`.

## 2. K5: all 11 frozen trials

Screening dir: reports/stage_e4b_k5_screen/ (23 files: 11 records `K5_<member>_research.json`, 11 `_research_trips.json`, `K5_research_cluster.json`). Frozen command (E4b:96-98): `python -m screening.stage_e_runner --harness-sha256 82ae8536... --cluster K5 --all --window research ... --out-dir reports/stage_e4b_k5_screen`, 05:56:28-05:57:40, exit 0, "K5 research: 11 members, 0 refused". Window: 295 trade dates on both roots, 2025-04-01..2026-06-17 (record window_dates first/last). Bars used (record, MGC): ohlcv-1m_MGC_v_0_2025-04-01_2026-06-19_research.parquet. Power `not_run` for every trial in E.4b (reason: StartRuleMissing). All 11 trials have a single traded leg; no signal-only leg. Freeze/spec wording: 7 members, 11 trials (silver has no vehicle, platinum out; E4b:68-70). q_c: MGC 1, MHG 2 (E4b:69; vehicle_sizes.json). Entry/exit clocks: MGC O/C 07:20/12:30, MHG 07:10/12:00 (E4b:69).

eps_X note: the returns quote the TRANSLATED value ("eps MGC 85, MHG 34 ticks", E4b:101). reports/stage_e2a_epsilon.json holds eps_translated, eps_funnel and eps_operative = min of the two (docs/STAGE_E_DESIGN.md:219 "Operative eps_X = min(translated, funnel-derived)"). The OPERATIVE values are MGC 71 and MHG 27, and those are what E.5's power check used ("eps | 71 ... 27", reports/stage_e5_k5_start_power.md:20-29). $/day = ticks x q_c x tick value (MGC $1.00/tick, MHG $1.25/tick).

| Ord | Trial (member + root) | Vehicle | Legs (root, role) | q_c | eps_X ticks: translated / operative | eps_X $/day: operative / translated | Research-window screen | Tier | Coverage | Source label | n_b (E.5 power file) | Record file (in dir above; plus _trips.json) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | K5-cp1-01 MGC | MGC | MGC(traded) | 1 | 85 / 71 | $71.00 / $85.00 | 295 d, 284 trips, mean -0.6037, t -0.131, fail | B | 0.9969 | source-overlap | 9 | K5_K5-cp1-01_MGC_research.json |
| 2 | K5-cp1-01 MHG | MHG | MHG(traded) | 2 | 34 / 27 | $67.50 / $85.00 | not screened | excluded: coverage_below_0.95 | 0.9196 | source-overlap | - | K5_K5-cp1-01_MHG_research.json |
| 3 | K5-cp2-01 MGC | MGC | MGC(traded) | 1 | 85 / 71 | $71.00 / $85.00 | 295 d, 295 trips, mean +10.5570, t 0.906, fail | B | 0.9992 | source-overlap | 44 | K5_K5-cp2-01_MGC_research.json |
| 4 | K5-cp2-01 MHG | MHG | MHG(traded) | 2 | 34 / 27 | $67.50 / $85.00 | not screened | excluded: coverage_below_0.95 | 0.8966 | source-overlap | - | K5_K5-cp2-01_MHG_research.json |
| 5 | K5-cp3-01 MGC | MGC | MGC(traded) | 1 | 85 / 71 | $71.00 / $85.00 | 295 d, 101 trips, mean +8.4945, t 0.793, fail | B | 0.9996 | source-overlap | 62 | K5_K5-cp3-01_MGC_research.json |
| 6 | K5-cp3-01 MHG | MHG | MHG(traded) | 2 | 34 / 27 | $67.50 / $85.00 | 295 d, 126 trips, mean +3.2468, t 0.695, fail | B | 0.9576 | source-overlap | 52 | K5_K5-cp3-01_MHG_research.json |
| 7 | K5-preauc-01 MGC | MGC | MGC(traded) | 1 | 85 / 71 | $71.00 / $85.00 | 295 d, 280 trips, mean +1.3052, t 0.358, fail | B | 0.9966 | source-overlap | 6 | K5_K5-preauc-01_MGC_research.json |
| 8 | K5-pmfix-01 MGC | MGC | MGC(traded) | 1 | 85 / 71 | $71.00 / $85.00 | 295 d, 278 trips, mean -9.9896, t -2.194, fail | excluded: mean_holding_below_10min | 1.0000 | source-overlap | 11 | K5_K5-pmfix-01_MGC_research.json |
| 9 | K5-fomc-01 MGC | MGC | MGC(traded) | 1 | 85 / 71 | $71.00 / $85.00 | 295 d, 8 trips, mean +2.3498, t 1.846, pass | A | 0.9966 | source-overlap (kept by R-04) | 1 | K5_K5-fomc-01_MGC_research.json |
| 10 | K5-ovr-01 MGC | MGC | MGC(traded) | 1 | 85 / 71 | $71.00 / $85.00 | 295 d, 289 trips, mean -3.5608, t -0.330, fail | B | 0.9992 | source-overlap (kept by R-04) | 29 | K5_K5-ovr-01_MGC_research.json |
| 11 | K5-ovr-01 MHG | MHG | MHG(traded) | 2 | 34 / 27 | $67.50 / $85.00 | 295 d, 190 trips, mean -3.3977, t -1.201, fail | B | 0.9559 | source-overlap (kept by R-04) | 18 | K5_K5-ovr-01_MHG_research.json |

Per-trial extras from the returns (E4b:101-115 table, E4b:121-127 text): MLL liquidations in research window: cp1 MGC 0, cp2 MGC 1, cp3 MGC 2, cp3 MHG 0, preauc 0, pmfix 1, fomc 0, ovr MGC 2, ovr MHG 1. Mean holds: fomc 10.0 min (8 trips, min hold 10.0); pmfix mean hold 9.964 min (E4b:123). Labels in the runner records: all `[]` except cp1 MHG and cp2 MHG `["coverage_below_0.95"]` and pmfix `["mean_holding_below_10min"]`. NOTE: the source-overlap label is NOT stored in the runner records (labels list empty for fomc); it lives in the spec ("every K5 member keeps source-overlap (K5-fomc-01 and K5-ovr-01 by R-04, C lines 642 and 715)", reports/stage_e4b_member_specs.md:24-25) and in reports/stage_e2a_source_window_amendment.md rows 62-66 (cp1, cp2, cp3, pmfix, preauc; the fomc and ovr rows are absent from that table, R-04 governs).
Supporting-only reading (information only, not adopted; stage_e2a_source_window_amendment.md:38): K5-pmfix-01 would lose the label; nothing for fomc.
Trial counts: Program N after E.4b = 114 + 9 = 123 (E4b:18-19, 128-130): 9 screened = records with status "run"; the two coverage exclusions were never screened; pmfix was screened then excluded, so counts.

K5 research-window n_b (D4 power check, run in E.5 under v6; reports/stage_e5_k5_start_power.md:18-29, eps operative): cp1 MGC 9 (22 n_a), cp2 MGC 44, cp3 MGC 62, cp3 MHG 52, preauc MGC 6, pmfix MGC 11, fomc MGC 1 (sim 2.0, n_a 2, sd/day 21.90, flags zero_variance_draws, sim_censored_below_grid_a, sim_censored_below_grid_b), ovr MGC 29, ovr MHG 18. E4b/E4c returns record no n_b. Supply days: MGC 0 (all six MGC tiered trials) -> "inconclusive by design"; MHG 425 -> cp3 MHG and ovr MHG "power sufficient".
Start rule (reports/stage_e5_k5_start_power.md:7-10; file reports/stage_e_start_rule_K5.json, sha256 d5965f1718c20c824d45e2da8d72ec03ec16bfb71b9018362b278c239644b70e): MGC S_X(0.25) None, 0.15 -> 2023-10-02, 0.40 None, V_ref 299.0, day session CT 07:20-12:30; MHG S_X 2022-06-01, 0.15 -> 2022-05-04, 0.40 None, V_ref 11.0, day session 07:10-12:00. Power file JSON: reports/stage_e5_k5_start_power.json (sha256 3f8febf7...).
K5 data bought in E.5 (E5:13, 232-235): MGC and MHG step 2, $9.741104, 107 chunks, holdout-2 chunks sealed 13/13 each, 0 unlocks; bars built: MGC 1,624,946 bars (1,246 dates), MHG 361,936 (472 dates from 2022-05-04). No K5 list was hashed; "K5's confirmation window was never read" (E5:320-321).

### K5 open issues flagged for the confirmation (quoted)
1. R-D-1 (E5:396-399): "[quote removed: 92 words]"
2. U8 question (E5:418-422): "[quote removed: 117 words]" Also E5:26-27. Later resolution: docs/DECISIONS.md:714-718 (V39, "the U8 condition met by this delegation") and STAGE_E.22.md:A2 (planner ruling: substitution allowed where D4's power check fails, declared per member in the list before any read). acct-2 left $[balance] (E5:415).
3. MHG coverage exclusions (E4b:126-127): "[quote removed: 26 words]" Records: cp1 MHG coverage 0.9196, cp2 MHG 0.8966 (< 0.95) -> excluded before screening (OC-H), "not run" in E5:284,286 (L-E5-4/5: "L-E5-5 (OC-H-excluded trials). Listed, not run, not covered; they do not block the statement", E5:373). Note cp3 MHG 0.9576 and ovr MHG 0.9559 pass narrowly.
4. pmfix floor (E4b:121-125, 112): "[quote removed: 45 words]" Open choice E4b:164-166: "pmfix's and fomc's 10-minute hold coded as written (the floor label may apply)". Question for the user E4b:187: "the two liquidation-dependent tiers (cp3 MGC, pmfix MGC; section 3)". In the E5 table K5-pmfix-01 is "excluded", supply 0, n_b 11 (E5:290).
5. cp3 MGC liquidation dependence (E4b:121-122): "[quote removed: 19 words]"
6. Fomc and event dates (E4b:185-186): "[quote removed: 26 words]" Confirmation-window evidence for LBMA partly rests on PDF metadata (E4b:79).
7. K4 twin test gap (E4b:168-169): not a K5 item, listed for completeness.
8. Session-rules and calendar facts affecting K5's confirmation window: 2024-07-03 is kept in K4's and K5's frozen tables though current rules/sessions.py gives an early flatten (E9:392-396 item (d): "[quote removed: 51 words]"). E5:377-378 states "[quote removed: 18 words]" These two statements are not reconciled in the sources; UNKNOWN which governs for 2024-07-03 (outside the S_X..2024-02-29 window in any case, so likely moot for the confirmation window; not verified).
9. Start rules for other legs (E9:389-391 item (c)): E.9 covered K8; for K5 the start rule exists (above).

## 3. K3: all 30 frozen trials

Screening dir: reports/stage_e4c_k3_screen/ (61 files: 30 records `K3_<member>_research.json`, 30 `_research_trips.json`, `K3_research_cluster.json`). Frozen command (E4c:108-110): `python -m screening.stage_e_runner --harness-sha256 82ae8536... --cluster K3 --all --window research ... --out-dir reports/stage_e4c_k3_screen`, 09:45:57-09:49:18, exit 0, "K3 research: 30 members, 0 refused". Window 299 trade dates ("316 less 15 roll-blackout and 2 UR-1", E4c:109-110). Power `not_run` for every screened trial (confirmed in all 27 run records). All 30 trials single traded leg (freeze legs). The Nikkei 225 index is not a leg: "mehedge's index not a leg" (E4c:193). q_c = 1 for all seven vehicles (E4c:82 "All q_c 1"; 6C and 6N "undersized, screened as E.3-L-20"); entry/exit clocks O/C 07:20/14:00 (E4c:82). Members: cp1, cp2, cp3 on 6E 6A 6B 6C 6J 6S 6N; ldnrev on 6E 6J 6S; ldnmom 6E 6J; mehedge 6J; ecbfix 6E; tkypre 6J; tkypost 6J. eps_X in the E4c return is the translated value ("eps 6E, 6B, 6J, 6S 13 ticks; 6A, 6C, 6N 17", E4c:113); operative values (epsilon.json) are 6E 12, 6A 11, 6B 8, 6C 9, 6J 10, 6S 13, 6N 10 (table below).

| Ord | Trial (member + root) | Vehicle | Legs (root, role) | q_c | eps_X ticks: translated / operative | eps_X $/day: operative / translated | Research-window screen | Tier | Coverage | Source label | n_b (E.5 power file) | Record file (in dir above; plus _trips.json) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | K3-cp1-01 6E | 6E | 6E(traded) | 1 | 13 / 12 | $75.00 / $81.25 | 299 d, 284 trips, mean +0.3293, t 0.323, fail | B | 0.9908 | source-overlap | not recorded | K3_K3-cp1-01_6E_research.json |
| 2 | K3-cp1-01 6A | 6A | 6A(traded) | 1 | 17 / 11 | $55.00 / $85.00 | 299 d, 282 trips, mean -2.0719, t -3.049, fail | B | 0.9787 | source-overlap | not recorded | K3_K3-cp1-01_6A_research.json |
| 3 | K3-cp1-01 6B | 6B | 6B(traded) | 1 | 13 / 8 | $50.00 / $81.25 | 299 d, 264 trips, mean -1.1619, t -2.161, fail | B | 0.9571 | source-overlap | not recorded | K3_K3-cp1-01_6B_research.json |
| 4 | K3-cp1-01 6C | 6C | 6C(traded) | 1 | 17 / 9 | $45.00 / $85.00 | 299 d, 276 trips, mean -2.1081, t -5.532, fail | B | 0.9629 | source-overlap | not recorded | K3_K3-cp1-01_6C_research.json |
| 5 | K3-cp1-01 6J | 6J | 6J(traded) | 1 | 13 / 10 | $62.50 / $81.25 | 299 d, 275 trips, mean -0.8693, t -1.446, fail | B | 0.9743 | source-overlap | not recorded | K3_K3-cp1-01_6J_research.json |
| 6 | K3-cp1-01 6S | 6S | 6S(traded) | 1 | 13 / 13 | $81.25 / $81.25 | not screened | excluded: coverage_below_0.95 | 0.9373 | source-overlap | not recorded | K3_K3-cp1-01_6S_research.json |
| 7 | K3-cp1-01 6N | 6N | 6N(traded) | 1 | 17 / 10 | $50.00 / $85.00 | not screened | excluded: coverage_below_0.95 | 0.9209 | source-overlap | not recorded | K3_K3-cp1-01_6N_research.json |
| 8 | K3-cp2-01 6E | 6E | 6E(traded) | 1 | 13 / 12 | $75.00 / $81.25 | 299 d, 294 trips, mean -3.1634, t -1.785, fail | B | 0.9956 | source-overlap | not recorded | K3_K3-cp2-01_6E_research.json |
| 9 | K3-cp2-01 6A | 6A | 6A(traded) | 1 | 17 / 11 | $55.00 / $85.00 | 299 d, 295 trips, mean -3.5044, t -2.494, fail | B | 0.9885 | source-overlap | not recorded | K3_K3-cp2-01_6A_research.json |
| 10 | K3-cp2-01 6B | 6B | 6B(traded) | 1 | 13 / 8 | $50.00 / $81.25 | 299 d, 296 trips, mean -2.2412, t -2.163, fail | B | 0.9780 | source-overlap | not recorded | K3_K3-cp2-01_6B_research.json |
| 11 | K3-cp2-01 6C | 6C | 6C(traded) | 1 | 17 / 9 | $45.00 / $85.00 | 299 d, 293 trips, mean -1.7082, t -1.831, fail | B | 0.9741 | source-overlap | not recorded | K3_K3-cp2-01_6C_research.json |
| 12 | K3-cp2-01 6J | 6J | 6J(traded) | 1 | 13 / 10 | $62.50 / $81.25 | 299 d, 291 trips, mean -2.4092, t -1.821, fail | B | 0.9848 | source-overlap | not recorded | K3_K3-cp2-01_6J_research.json |
| 13 | K3-cp2-01 6S | 6S | 6S(traded) | 1 | 13 / 13 | $81.25 / $81.25 | 299 d, 293 trips, mean -4.3509, t -1.873, fail | B | 0.9631 | source-overlap | not recorded | K3_K3-cp2-01_6S_research.json |
| 14 | K3-cp2-01 6N | 6N | 6N(traded) | 1 | 17 / 10 | $50.00 / $85.00 | not screened | excluded: coverage_below_0.95 | 0.9461 | source-overlap | not recorded | K3_K3-cp2-01_6N_research.json |
| 15 | K3-cp3-01 6E | 6E | 6E(traded) | 1 | 13 / 12 | $75.00 / $81.25 | 299 d, 112 trips, mean -1.8603, t -0.769, fail | B | 0.9970 | source-overlap | not recorded | K3_K3-cp3-01_6E_research.json |
| 16 | K3-cp3-01 6A | 6A | 6A(traded) | 1 | 17 / 11 | $55.00 / $85.00 | 299 d, 130 trips, mean -2.0385, t -0.900, fail | B | 0.9924 | source-overlap | not recorded | K3_K3-cp3-01_6A_research.json |
| 17 | K3-cp3-01 6B | 6B | 6B(traded) | 1 | 13 / 8 | $50.00 / $81.25 | 299 d, 123 trips, mean -0.9169, t -0.597, fail | B | 0.9841 | source-overlap | not recorded | K3_K3-cp3-01_6B_research.json |
| 18 | K3-cp3-01 6C | 6C | 6C(traded) | 1 | 17 / 9 | $45.00 / $85.00 | 299 d, 118 trips, mean -2.6732, t -2.244, fail | B | 0.9821 | source-overlap | not recorded | K3_K3-cp3-01_6C_research.json |
| 19 | K3-cp3-01 6J | 6J | 6J(traded) | 1 | 13 / 10 | $62.50 / $81.25 | 299 d, 140 trips, mean -3.4127, t -1.580, fail | B | 0.9881 | source-overlap | not recorded | K3_K3-cp3-01_6J_research.json |
| 20 | K3-cp3-01 6S | 6S | 6S(traded) | 1 | 13 / 13 | $81.25 / $81.25 | 299 d, 138 trips, mean -2.4593, t -0.650, fail | B | 0.9735 | source-overlap | not recorded | K3_K3-cp3-01_6S_research.json |
| 21 | K3-cp3-01 6N | 6N | 6N(traded) | 1 | 17 / 10 | $50.00 / $85.00 | 299 d, 138 trips, mean -1.6073, t -0.928, fail | B | 0.9593 | source-overlap | not recorded | K3_K3-cp3-01_6N_research.json |
| 22 | K3-ldnrev-01 6E | 6E | 6E(traded) | 1 | 13 / 12 | $75.00 / $81.25 | 299 d, 12 trips, mean +0.2842, t 1.422, pass | A | 0.9996 | source-overlap | not recorded | K3_K3-ldnrev-01_6E_research.json |
| 23 | K3-ldnrev-01 6J | 6J | 6J(traded) | 1 | 13 / 10 | $62.50 / $81.25 | 299 d, 13 trips, mean +0.0823, t 0.770, fail | B | 0.9948 | source-overlap | not recorded | K3_K3-ldnrev-01_6J_research.json |
| 24 | K3-ldnrev-01 6S | 6S | 6S(traded) | 1 | 13 / 13 | $81.25 / $81.25 | 299 d, 13 trips, mean +0.0541, t 0.190, fail | B | 0.9877 | source-overlap | not recorded | K3_K3-ldnrev-01_6S_research.json |
| 25 | K3-ldnmom-01 6E | 6E | 6E(traded) | 1 | 13 / 12 | $75.00 / $81.25 | 299 d, 254 trips, mean -0.7346, t -0.793, fail | B | 0.9996 | NOT source-overlap (label removed) | not recorded | K3_K3-ldnmom-01_6E_research.json |
| 26 | K3-ldnmom-01 6J | 6J | 6J(traded) | 1 | 13 / 10 | $62.50 / $81.25 | 299 d, 237 trips, mean -1.8592, t -3.096, fail | B | 0.9952 | NOT source-overlap (label removed) | not recorded | K3_K3-ldnmom-01_6J_research.json |
| 27 | K3-mehedge-01 6J | 6J | 6J(traded) | 1 | 13 / 10 | $62.50 / $81.25 | 299 d, 13 trips, mean -0.3457, t -1.574, fail | B | 0.9968 | NOT source-overlap (label removed) | not recorded | K3_K3-mehedge-01_6J_research.json |
| 28 | K3-ecbfix-01 6E | 6E | 6E(traded) | 1 | 13 / 12 | $75.00 / $81.25 | 299 d, 561 trips, mean -2.8103, t -0.553, fail | B | 0.9957 | source-overlap | not recorded | K3_K3-ecbfix-01_6E_research.json |
| 29 | K3-tkypre-01 6J | 6J | 6J(traded) | 1 | 13 / 10 | $62.50 / $81.25 | 299 d, 52 trips, mean -0.4358, t -0.832, fail | B | 0.9631 | source-overlap | not recorded | K3_K3-tkypre-01_6J_research.json |
| 30 | K3-tkypost-01 6J | 6J | 6J(traded) | 1 | 13 / 10 | $62.50 / $81.25 | 299 d, 269 trips, mean -1.8946, t -1.176, fail | B | 0.9766 | source-overlap | not recorded | K3_K3-tkypost-01_6J_research.json |

MLL liquidations (E4c:142-148, per ordinal): cp1: 6E 0, 6A 1, 6B 1, 6C 1, 6J 0; cp2: 6E 4, 6A 3, 6B 2, 6C 1, 6J 3, 6S 7; cp3: 6E 4, 6A 4, 6B 2, 6C 2, 6J 6, 6S 6, 6N 3; ldnrev 6E 0, 6J 0, 6S 0; ldnmom 6E 1, 6J 1; mehedge 0; ecbfix 7; tkypre 0; tkypost 3. "MLL liquidations: 62 on 20 Tier B trials, none on Tier A." "No floor label on any trial" (E4c:148). Labels in all 30 runner records: `[]` except the three coverage exclusions `["coverage_below_0.95"]`. Source labels are not stored in the records; from reports/stage_e2a_source_window_amendment.md:49-57 and E4c specs :25-26: K3-ldnmom-01 and K3-mehedge-01 lost "source-overlap"; all other K3 members keep it, including K3-ldnrev-01 (governing "source-overlap"; the supporting-only reading, information only and not adopted, would remove it: amendment line 38 "K2-predrift-01, K3-ldnmom-01, K3-ldnrev-01, K3-mehedge-01, K4-ngpre-01, K5-pmfix-01, K8-flight-01, K8-oilcad-01"). K3-ldnrev-01 window was fixed by review R-05: "K3-ldnrev-01 now uses the source's 10-minute pre-fix window" (progress.md:2553).
Trial counts: Program N after Part 3 = 123 + 27 = 150 (E4c:156-157); the 3 coverage-excluded trials and the dropped EUR mehedge were never screened. E4c:374 region (audit N-10): "[quote removed: 17 words]" (reports/stage_e4c_member_audit.md:374).
K3 research-window n_b: NOT RECORDED. Checked: every K3 record has power.status not_run; no reports/stage_e_start_rule_K3.json exists (ls reports | grep start_rule shows only K4, K5 and the D.1f file); no stage_e5 K3 power file. UNKNOWN. E4c:153-154 only says C10 called month-end members "likely inconclusive by design". Start rule and power check for K3 are still to be built ("the start rule and D4's power check", E4c:160). K3 step 2 purchase ($49.34, 7 FX vehicles) was deferred (docs/DECISIONS.md:258-260: "K3's confirmation ($49.34, needs a top-up) is deferred"); whether any K3 vehicle data is owned in data/processed_step2/ was NOT checked here (UNKNOWN; stage prompt A2 says owned stores only; 6E is named among owned step-2 stores in STAGE_E.22.md A2 but not verified).

### K3 open issues flagged for the confirmation (quoted)
1. R-A2-1 / SF-2 and the 14 FX_FULL_SESSIONS dates (E5:376-378): "[quote removed: 49 words]" The 14 dates (reports/stage_e5_harness_rulings.md:16-19): 2022-01-17, 2022-02-21, 2022-05-30, 2022-06-20, 2022-07-04, 2022-09-05, 2022-11-24, 2023-01-16, 2023-02-20, 2023-05-29, 2023-06-19, 2023-07-04, 2023-09-04, 2023-11-23. Rulings text: "[quote removed: 56 words]" (E5 harness rulings; SF-2 then replaced the blanket strict xfails by exact assertions, E5:340). Mechanics (stage_e5_harness_change.md:10-20): strategy/members/k3/_calendar.py carries SOURCE_SHA256 pinning rules/sessions.py at its v4 sha256 (d9a7fcfe...) and a literal FX_FULL_SESSIONS table (reports/stage_e4_briefs/gen_k3_tables.py); "[quote removed: 30 words]" E5:423-424 question: "[quote removed: 23 words]" E9:392-395 repeats it. Relevance to ldnrev (month-end, London-fix clock): which of the 14 dates are ME(m) dates or fall in 6E's window is UNKNOWN (not checked; would need the _calendar tables, which are code, not data; not opened here).
   Related: audit N-1 (reports/stage_e4c_member_audit.md:341-346; E4c:176-178): K3-L-11 binds "[quote removed: 31 words]". E5 added Rule H-1 (48 derived rows 2019-05-01..2023-12-31, lead 30 min; every July 3 unsettled, E5:206-210) so v5/v6 now flatten 13 of the audit's 15 FX dates at 11:30 (E5:210), the remaining July 3 dates (2019-07-03, 2023-07-03) keep the regular 15:08 flatten (E5:342, 425).
2. K3-mehedge-01 not traded on EUR (E4c:19-21): "[quote removed: 37 words]" E4c:199: "[quote removed: 19 words]" Question for the user (E4c:216): "the EUR mehedge drop". The JPY mehedge trial (K3-mehedge-01 6J, ordinal 27) IS frozen and screened (Tier B, 13 trips, t -1.574). Index detail (E4c:89-90): "[quote removed: 26 words]"
3. The 3 excluded trials (E4c:15-17, 154-155): K3-cp1-01 6S (coverage 0.9373), K3-cp1-01 6N (0.9209), K3-cp2-01 6N (0.9461): "excluded (coverage, not screened)"; "[quote removed: 32 words]" Ordinals 6, 7, 14.
4. N-4 confirmation-window tick history (E4c:177-178, 214-215; audit :356-359): "N-4: the tick history is confirmed for the research-window bars only." and "K3's confirmation-window tick history (N-4)". Audit text: "reports/stage_e2a_bars.md records "raw off-tick prices 0"[quote removed: 52 words]" (matters for CP2's tick buffer; ldnrev itself does not use CP2.)
5. Pre-2024 Topstep holiday schedule (E4c:214): "[quote removed: 21 words]". Partly addressed in E.5 by Rule H-1 (above); E5:425 leaves the July 3 dates as a user question (N-2).
6. Funding (E4c:212-213; E5:415): K3's $49.34 needs a top-up of about $49.02 (more with D13's +10%); acct-2 now has $[balance] left (E5:415). Owned-data requirement per STAGE_E.22.md A2: a member whose required leg is not owned is "untestable on owned data" (UNKNOWN whether 6E step 2 is owned; not checked).
7. Fable recomputation (E4c:180-186): no DISCREPANCY; tier A 1 / B 26 / excluded 3; "13:30 FOMC-day fill is outside the half-open D8 window"; untraded events (zero signal vs missing bar not separable without bars), tkypre's nine untraded dates "inferred as missing 17:29 bars". Not specific to ldnrev except: ldnrev 12 trades in 299 dates, month-end only (E4c:152).
8. Audit SHOULD FIX S-1/S-2 (E4c:173-175): ldnrev and ldnmom signal tests did not separate closes from opens; fixed by R-K3-1 (fixtures only; "no member module changed").

## 4. Other facts and discrepancies worth knowing

- eps: E4b/E4c quote translated eps (MGC 85 / MHG 34; 6E 13), E.5 used operative (MGC 71, MHG 27). For K3 the operative 6E value is 12 ticks = $75.00/day at q_c 1 (6E tick $6.25), vs translated 13 = $81.25 (epsilon.json exposures, row 6E; stage_e2a_epsilon.md table row 11: "[quote removed: 17 words]"). K5 fomc MGC: operative 71 ticks = $71/day vs translated 85.
- Which eps_X the confirmation will use is for the lead: E5 K5 power file and E5:296,302 (K4: "MCL 21 ticks ... NG 8 ticks") use operative.
- K5 fomc dates untraded: "fomc's 2 untraded dates are roll blackouts; 1 D9.5a deferral" (E4b:153-154); the 8 trips cover 10 FOMC dates in the research window (E4b:78 "10 in the window"), so 8 traded + 2 untraded.
- K5 late fills "consistent with missing bars, for example a 77-minute MGC gap on [removed]" (E4b:154-155).
- K5 hashes: release calendar sha256 839f2437bedbeb7b3423d7058a9955a0d4ccd1aebc4b01c62be624ab11d7bcb8 (record field release_calendar_sha256); frozen tables: costs f4360bb77272d0335485a9e01c0f6fc6ab99c47d52e640d95f9cd0397296df14, epsilon 4e2c773182a23e7d073305ca4eb0134d3b3ac554ccc8215730bc1e194eaff496, sizes 280d7e9df1953069448ca1762588477146a5d3c35bc53d3e9e2df50272c47325, vehicles 1f1cafee4330961799f33d5493e640897cfa79827be98597dbaba23292e29913 (from the fomc record).
- Source-window labels are not in the runner records; the confirmation session "reads the labels" (E4c specs :26). 
- No K3 confirmation work exists anywhere in reports/: grep of reports/ (md/json) for "K3 confirm", "K3's confirm" and "ldnrev" outside E.4c/E.2a/E.4/E.5/specs/audit hits only design and later-stage mentions (E.10 lines 105-111: a guardrail note that K3-ldnrev-01's 6E mean was printed by an incidental grep; stage_e16_overlap.md:59,140 ("Tier A on 6E never confirmed"), stage_e20_product_summary.md:56,130 mention it as a feature or table entry, not as a confirmation; the e14/e18 result JSONs were not opened). No K3 list, power file or start rule file exists. E.9:389-396 is the last pre-E.22 statement of K3's pending items.
- E.11:221 and E.20:481 list K5-fomc-01 as excluded from v2 ML families ("known after the last decision time"); not a confirmation item.
- Guardrail context for E.22: holdout status at E.5 end: unlocks_logged 0 for both holdouts (E5:134-136); K5's MGC/MHG holdout-2 chunks sealed 13/13 (March 2024 on).
