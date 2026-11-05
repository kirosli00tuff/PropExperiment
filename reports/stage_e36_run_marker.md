# Stage E.36 run marker (run-once; C1)

The E.36 ZL discovery search is registered and runs once on the discovery data. A second search run under E36 is not
allowed: the registry refuses a second registration under E36, and every restart resumes from the DONE markers and
re-checks the one registration with trial_registry.require_registered (protocol v1.1 P7.1).

- Registration: ledger/trial_registrations.jsonl entry r010-E36, test E36, 200 ids, N 838 -> 1038, at
  2026-11-05T04:13:12-07:00 (Stage E.36 lead, session 12). Its note: "protocol v1.1 4c37e4b7
  (reports/stage_e36_zl_protocol_v1.1.sha256); v1.0 46556059 and the P10.4 list in reports/stage_e34_zl_protocol.sha256"
  (AmendReview SHOULD FIX 1).
- Configuration freeze: reports/stage_e36_c1_freeze.json, sha256
  06ac02ed13857ca8251d2546a216c1ccb6770c196d0ff43dc2d436968f077402 (200 configurations: 50 per set, 40 per label,
  120 LOGIT and 80 LGBM; ids equal search36.all_config_ids in the P7.1 run order).
- Pipeline freeze: reports/stage_e36_pipeline_freeze.sha256, sha256
  add5451530204741d35fac313d6a2d53ddc17d3a7001549514255ea53edc25c2 (280 files; verify --remeasure 0 differences;
  check-proofs 0 differences), with reports/stage_e36_pipeline_inputs.sha256 (2,030 derived inputs, 11.9 GiB), sha256
  d0d06d9d09b74e197163331d79807208f9461af51b6fad36d39ebf16d73e9f14.
- Protocol: reports/stage_e34_zl_protocol_v1.1.md, sha256
  4c37e4b793eb822830b884fb7bf386e3837a02a6205502332aa972c80b45012c; v1.0 sha256
  46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b.
- Readings: reports/stage_e36_protocol_readings.md (FINAL), sha256
  3f80092ab1343ddd3fd349aeda306db13c9931e0ce386a9a8c5fced0f05b80da.
- Harness: v14, sha256 2e908c81e01d0aad835b30ab7b95f628182666dd8d76301cdd4ea465bb41edd1 (preflight confirmed by the
  register call).
- P7.2 at the registry's N 1038 (reports/stage_e36_briefs/work/c1/p7_2_at_N.json), by the functions P7.1 names, each
  equal to the protocol's table at its printed digits: b_test = 0.1669670873964729 (pinned unrounded); G3 =
  0.17460277196285492; G4 = binding = 0.20279622691690619; SR80_test = 0.19571542329743702; SR80 for discovery =
  0.2329507915179493; SR0 at T_disc = 0.11582289021555615.
- Stores: features derived/e36/features/bf1ff5ecb006 (796 tables, 816 _day files; manifest code_sha12 equals the
  frozen code). Labels derived/e36/labels/04a866e75225 (796 dates x 5 labels). The frozen label sha IS 04a866e75225,
  so the store was re-hashed, not rebuilt (readings R-S9-3, R-S12-3): code_identity equals the manifest on 8 files,
  3,980 DONE markers carry the sha and, on TB labels, the sigma source; no table is newer than the A-vs-B compare of
  01:02:55 MST; hash lists reports/stage_e36_briefs/work/c1/labels_04a866e75225.sha256 (2cb916ce) and
  features_bf1ff5ecb006.sha256 (fd8ff9e1). The store existed before registration; no statistic or fit was taken from
  it (attestation limited to the record: R-S9-3, R-S11-5, R-S12-2).
- Compute reference (P10.3, frozen formula of reports/stage_e34_briefs/P10_compute_ref.md sections 2-3): at 8 LOGIT
  processes and 2 LGBM fits at a time, R_ZL = 7,965 s, stop above 3 x R_ZL = 23,895 s of measured search wall time,
  build B = 1,041.6 s counted on the measured side. The reference does not move.
