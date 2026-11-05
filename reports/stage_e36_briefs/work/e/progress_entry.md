## 2026-11-05 — Stage E.36: ZL discovery search: 200 of 200 configurations, no candidate; Tier A empty (K1), no test purchase, the directional program stops; N = 1038

Prompt docs/prompts/STAGE_E.36.md (V58, V59, V60; binding protocol v1.1). Return: reports/E.36_RETURN.md. STATE reports/stage_e36_STATE.md (14 lead sessions). Outputs: reports/stage_e36_selection.md, reports/stage_e36_null_report.md, reports/stage_e34_zl_protocol_v1.1.md (4c37e4b7), reports/stage_e36_protocol_readings.md (3f80092a), reports/stage_e36_pipeline_freeze.sha256 (add54515). Holdout unlocks_logged 0 at start and end; REGISTRATION.md 0 bytes; spend ledger unchanged (37,290 lines, 42589d7b); harness 2e908c81 preflight OK at start and end; test seal 114 of 114; no Databento, TopstepX or broker call; nothing pushed.

**Result.** All 200 registered configurations ran on the 796 OOF dates, 2020-12-30 to 2024-02-29, none cut and none failed (r010-E36, N 838 -> 1038). 78 pass G1 and 6 pass G2, none passes both, and none passes G3, G4 or G5. Tier A is empty, so K1 applies: no test list, no purchase request, and K2 not run. The best series is E36-CT15G2200: SR_d 0.0516, t 1.455, on 4 trades, against SR0 0.1158 and binding 0.2028. Every G1 passer has a negative mean net, the best -1.015 ticks a trade. Per E.32b section 6 the directional program stops; a restart needs a new information source the program has not used.

**Null comparison.** The top of the distribution does not separate from the synthetic null: real maximum 0.0516, the null's largest of 400 is 0.0682, and the best of 20 reached it in 4 of 20 seeds. BH at q 0.10 rejects 0 of 200 and Holm rejects 0; PBO is 0.5286. Below the top, real T30 series lose less than their null at 9 of 10 grid points and real F15 series lose more at 8 of 10. The gap was not decomposed and is no evidence of a net edge. No null statement is supportable for any family.

**What this does not show.** It does not show that ZL has no intraday edge. Among G1 passers the smallest measured e80 is 2.33 to 2.77 ticks a trade, so a smaller true edge would not reliably reach the threshold.

**Finding.** Rule 5 reads limit fields that update weekly. It removes 35,900 of 209,348 F15 minutes (17.1%) and every minute of 81 whole dates, none of them a Monday; a ZL close lies beyond a stored limit on 74 of the 81. With the 50 P1.4 dates, all four sets trade inside the same 665 of 796 dates. This is the rule as written (E33:L21, V52 item 2), so no amendment was made, but the search says nothing about those dates. The protocol did not foresee it for ZL; the 796-date count was first computed after the search.

**VECM report (P6.5, ran under K1 because the protocol wins over prompt D2).** A crush-shaped relation and no fast closure of it. It does not show which leg closes it: the required numbers read alone would suggest ZL adjusts, but a placebo with no link between ZL and the other legs gives the same rejection shares and a mean share inside the real CI. That comparison rests on runs beyond the brief that have no tests of their own. It selects nothing.

**Verification.** Fable confirmed from the transcripts on all 12 Fable-routed spawns. D4: AGREE, 200 of 200 re-simulated, 190,658 trades. D5: 0 BLOCKING, 4 SHOULD FIX, 17 NOTE; three SHOULD FIX applied and one (S2) ruled against its premise, because r5labfull does compare all 796 dates. Main suite at the end: 1 failed (the known test_h6_rod_run test), 8,113 passed, 8 skipped, 3 xfailed. Part D tests: 121 passed.

**Not run.** D2, P6.4's execution variants, the Topstep 50K simulation and P6.5's other diagnostics: they apply to Tier A or follow a test list. D5 did not re-run the VECM sensitivities, bootstrap, R1 to R9 or the placebo.

**Decisions for the user** (reports/E.36_RETURN.md section 7): D1 accept the stop (recommended); D2 re-run with daily limits or leave rule 5 (leave it, recommended); D3 what follows (start nothing now, recommended).

### Session cost

{{COST}}
