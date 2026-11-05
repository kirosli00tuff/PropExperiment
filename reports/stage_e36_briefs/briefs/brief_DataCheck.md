# Brief: DataCheck-SonnetMed (Stage E.36 S1 / protocol P1.1: data-file and split-store checks; counts and hashes only)

You are a worker for the E.36 lead. Rules: reports/stage_e36_briefs/RULES36.md (all of it binds you). Counts and
hashes only: never print or save a price, size, return or any record field other than ts_recv used for counting.

## Objective
Verify the discovery data files against their manifests and create the bar-file reference hash list, before any
other worker reads a record. Write one report with every command's output quoted verbatim.

## Steps
1. `sha256sum reports/stage_e32_briefs/work/lead/verify_discovery_hashes.py` (must start c329f443), then run it
   (`nice -n 10 uv run python reports/stage_e32_briefs/work/lead/verify_discovery_hashes.py`; it hashes bytes and
   decodes nothing). Required: files 156, ok 156, mismatch 0, missing 0.
2. Bar files: the 117 ohlcv-1m files range=2020-12-01_2021-01-01 .. range=2024-02-01_2024-03-01 of ZL_v_0, ZS_v_0 and
   ZM_v_0 (directories: `OHLCV` in reports/stage_e34_briefs/work/DataFacts-SonnetHigh/guard34.py). For each file call
   `guard34.check(path)` first (import guard34 from that folder), then sha256 its bytes. Write
   reports/stage_e36_briefs/bar_files_e36.sha256 in `sha256sum` format (absolute paths, sorted by root then month).
   Required: exactly 117 lines, 39 per root, consecutive months, none missing. Report bytes per root against
   reports/stage_e34_data_facts.md section 6 (10,229,471 / 10,314,516 / 8,701,901). This first hashing is the
   reference (protocol P1.1); then run `sha256sum -c` on your list and quote the summary.
3. E.33's ZL split store /mnt/large-storage/market_data/PropExperiment/derived/e33/split/ZL (names and counts only;
   call guard33.check_path on each file you open; guard33 is reports/stage_e33_briefs/work/pipeline/guard33.py):
   counts of *.npy and *.DONE files (816 each expected); the set of date names equals the 816 trade dates of
   reports/stage_e34_briefs/work/DataFacts-SonnetHigh/trade_dates_e33rule.json; split_manifest.json: its top-level
   keys and total record count (expected 158,044,028), plus per-date counts for the three dates below if it has them.
4. Equal record counts on 3 dates (protocol P1.1, X rule 2): 2020-12-01, 2021-01-04, 2024-02-29. N_split = rows of
   the date's .npy (np.load with mmap_mode="r"). N_raw = records of the raw Z3 ZL MBP-1 file(s) (the 39 files in
   data/vendor/databento/GLBX.MDP3/mbp-1/Z3_ZL_v_0/, paths in its manifest.json) whose ts_recv lies in
   [D-1 16:00, D 16:00) America/Chicago (zoneinfo, DST-aware). Decode with zstandard plus databento_dbn or plain
   numpy over the DBN v3 layout (metadata header, then fixed 80-byte MBP-1 records, ts_recv = uint64 at byte offset 32
   of each record); NEVER `import databento`. Stream in chunks (one month at a time, nice 10). Sanity check: each
   decoded file's total record count equals the per-file count in
   reports/stage_e34_briefs/work/DataFacts-SonnetHigh/file_table_zl_mbp1.tsv. Required: N_split == N_raw on all 3.
5. Time each step (`date`).

## Output
reports/stage_e36_briefs/work/DataCheck_report.md (verbatim outputs, PASS/FAIL per step), reports/stage_e36_briefs/
bar_files_e36.sha256, your scripts under reports/stage_e36_briefs/work/DataCheck/. Stop and report at the first
failure; do not work around it.

## Boundaries
No other data, no outcome file, no edits outside your output paths. Return: paths, a summary of at most 150 words
(PASS/FAIL per step with the key counts), anything unfinished.
