# Brief: FreezeFix-SonnetHigh (Stage E.36, lead session 5, written 08:25:54 MST 2026-11-04)

Objective (one): apply the lead's ruling R-S5-F to work/lead/freeze36.py and its tests, then confirm a strict dry
`build` exits 0. A fully specified edit: make no design choice; if one is needed, stop and report it.

Read first: reports/stage_e36_protocol_readings.md, ruling "R-S5-F" (section "Fix-round rulings (lead session 5
...)"); reports/stage_e36_briefs/work/FreezeCoder_readings.md (all, 64 lines); work/FreezeCoder_progress.md (the
dry-run commands used 03:31-03:39 MST). Code: reports/stage_e36_briefs/work/lead/freeze36.py, test_freeze36.py
(find CONSTANT_CLASS and PENDING_LEAD_CLASSES by grep; read only the parts you change).

Do:
1. In freeze36.py's constant classification: build_features36.B3_FILE and build_labels36.B3_DATES -> class "input"
   (hashed); data.config.LEDGER_PATH -> class "state" (no verify line, as screening.trial_registry.REGISTRY_PATH).
   The build writes the ledger's line count and sha256 into its provenance file, labelled state, not verified.
2. Empty test_freeze36.PENDING_LEAD_CLASSES. Add tests: the two B3 constants are hashed input lines; the ledger is
   not a verify line; the provenance file holds the ledger's line count and sha256. Run
   `uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/lead/test_freeze36.py`; all pass (32 before).
3. Strict dry `build` (no --allow-unclassified) into a NEW folder work/lead/dry2/ (never overwrite work/lead/dry/),
   nice 10, one process. Expect rc 0. Do not re-run build-inputs (the derived inputs did not change). Run
   `check-proofs` once; expect rc 0 and 64 items. Code files may change while you run (two fix coders are editing
   feat36 and implB): the dry list is a check of the classification only.
4. Keep work/FreezeFix_progress.md (one line per step, `date` times as printed).

Boundaries: edit only freeze36.py and test_freeze36.py. Never run the real freeze, never write
reports/stage_e36_pipeline_freeze.sha256, never touch the spend ledger, the trial registry, derived/e36/proofs/, the
pipeline or implB code. No outcome read. Backups under work/FreezeFix_scratch/, never /tmp.
Return (rule 10): paths, summary <= 200 words (tests, dry build rc and line counts by section, check-proofs rc),
anything unfinished.
