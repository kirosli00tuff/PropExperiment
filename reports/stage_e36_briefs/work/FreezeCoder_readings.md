# FreezeCoder-OpusXHigh readings (Stage E.36, freeze36.py)

Carried unchanged from E.33's freeze33.py (method and rules): files found by measuring under an audit hook; a
pipeline-owned path constant naming a repo file must be opened by a probe or classified (the build stops otherwise);
harness constants naming a repo file are hashed unless classified, never-read or guard-refused (E.33 lead item 2);
outputs keyed by code hash (feature and label stores) are not inputs; check-proofs exit 2 rule (E33:R-L3).
The two CONSTANT_CLASS entries carried from E.33's reviewed list: screening.trial_registry.REGISTRY_PATH (state) and
run_proofs36.SUMMARY (output, the E.33 run_proofs33.SUMMARY entry).

### FreezeCoder-1. The P10.4 list
- Text: P10.4 "Freeze list carried into the registration ... They are listed in reports/stage_e34_zl_protocol.sha256."
- Readings: (a) leave it out (the brief does not name it); (b) hash the list file only; (c) hash it in the documents
  section and have verify re-check every line of it; (d) also hash each named file as its own documents line.
- Chosen: (c). `verify` reports `CARRIED CHANGED` / `CARRIED MISSING` for any file of the list.
- Why conservative: a change to any carried file is a verify difference; (d) only repeats hashes the list holds.

### FreezeCoder-2. Scope of the derived-inputs manifest
- Text: brief "[quote removed: 30 words]".
- Chosen: every file named by the loaders' own path functions (data36.zl_path and its DONE marker over cal36's 816
  trade dates; guard36.bar_files for ZL, ZS, ZM; the decoded bar cache derived/e36/bars/<root>/<month>.npy and .json;
  data36.DEFS_FILE, DEFS_MANIFEST, DEFS_DONE; the 39 Z4 files of guard36.source_entries; the two discovery manifest
  copies; cal36.RELEASE_FILES), plus every other file in the derived store folders (split/ZL adds
  split_manifest.json). 2030 files, 12,825,270,940 bytes.
- Not swept: the vendor folders (ohlcv-1m/<root>_v_0, the Z4 and Z3 folders). They hold months outside the allowlist
  that no loader reads; hashing them would read refused files (RULES36 rule 2). The listed files are named one by one.
- Included although derived: the decoded bar cache and decoded definitions. The loaders read them and rebuild them
  only when the source sha256 in the sidecar changes, not when the decoding code changes, so their bytes are pinned.
- The release calendars and the discovery manifests are repo-path files opened by the probes, so they are also lines
  of the pipeline section (double coverage, no conflict).

### FreezeCoder-3. Two pipeline constants left for the lead (the build stops on them)
- build_features36.B3_FILE and build_labels36.B3_DATES -> reports/stage_e36_briefs/b3_dates.json (the B3 agreement
  dates). No probe opens it, so the build stops: "unclassified path constant".
- Proposal for the lead: class "input" (hashed), which costs nothing and pins the B3 dates. The dry run used
  --allow-unclassified, so the dry list does not hash it. test_freeze36.PENDING_LEAD_CLASSES names both; empty it when
  the classes are added.

### FreezeCoder-4. Protocol, readings file and documents
- Brief: documents = the readings files, INTERFACE36.md, RULES36.md, the readings file, protocol v1.1 and its sha256
  file. E.33 had the protocol and readings file in the pipeline section; here they are documents (the readings file's
  sha256 is still a line of the list, P0.2; the pipeline sha256 is the sha256 of the whole file, P7.1).
- A pipeline constant naming a documents file (build_features36.PROTOCOL, build_labels36.PROTOCOL) is recorded as
  "constant-document" and does not stop the build: the file is hashed in the documents section.

### FreezeCoder-5. check-proofs and the pinned constants
- Text: brief "[quote removed: 17 words]".
- Chosen: manifest code_sha256 keys resolve by name in pipeline/ (and the p7 folder) and by repo path elsewhere
  (run_proofs36 keys non-pipeline files by repo path). The constants n, n_oof, ids, plant_beta, plant_feature and
  generator_constants are recomputed in a fresh interpreter from the code on disk (run_proofs36.N_PROOF and IDS,
  synth36.PLANT_BETA, PLANT_FEATURE, generator_constants(); n_oof None, because run_proofs36.main refuses --n-oof for
  production seeds), and every repo file that interpreter loads must equal its list line. "created" and "starts" are
  run facts, not pins.

### FreezeCoder-6. Hashing processes and overwrites
- MAX_HASH_JOBS = 1 at nice 10 (brief: ONE process), resumable through the .partial.tsv cache as in E.33.
- build and build-inputs refuse to overwrite an existing file unless --overwrite (the freeze list is written once).

### Notes for the lead (no choice made)
- ledger/databento_spend.jsonl is hashed as a harness constant (data.config.LEDGER_PATH) under E.33's rule. Any spend
  ledger line written after the freeze would fail verify (none is allowed in E.36). Classifying it "state" is the
  lead's call.
- Warning only: run_proofs36.py:97 `importlib.import_module(name)` loops over a literal tuple of pipeline module
  names; all of them are pipeline/*.py files and are loaded and hashed anyway.
