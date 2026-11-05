# DataCheck report (Stage E.36 S1 / P1.1), DataCheck-SonnetMed
Times are America/Vancouver from `date`. Scripts: reports/stage_e36_briefs/work/DataCheck/.

## Step 1: discovery hashes. PASS (16:54:46 to 16:55:13 PDT)
```
c329f443d83487c5239855459f1adebe124c63235711d281507f365e579713ab  reports/stage_e32_briefs/work/lead/verify_discovery_hashes.py
{"files": 156, "ok": 156, "mismatch": 0, "missing": 0, "problems": []}
```

## Step 2: bar files. PASS (16:55:19 PDT)
Script step2_bars.py (guard34.check, then sha256 of bytes). List order: ZL, ZS, ZM (brief order), months ascending.
```
ZL files 39 bytes 10229471 consecutive True 2020-12 2024-02
ZS files 39 bytes 10314516 consecutive True 2020-12 2024-02
ZM files 39 bytes 8701901 consecutive True 2020-12 2024-02
lines 117
```
Bytes equal reports/stage_e34_data_facts.md section 6 (10,229,471 / 10,314,516 / 8,701,901). `sha256sum -c` on reports/stage_e36_briefs/bar_files_e36.sha256: 117 OK, 0 failed (`wc -l` 117).

## Step 3: split store. PASS
Script step3_split.py (guard33.check_path on split_manifest.json).
```
npy 816 DONE 816 dates 816
npy==dates True DONE==dates True
keys ['root','series','trade_dates','dates_done','missing','total_records','zero_record_dates','dtype','window','sources','discovery_manifest_sha256','per_date_records','last_run','written']
total_records = 158044028 ; trade_dates = 816 ; dates_done = 816 ; missing 0 ; zero_record_dates 0
```
Store dir also holds one json (split_manifest.json). Manifest has per_date_records (816 entries), all three dates present.

## Step 4: equal counts. PASS (16:56:06 to 16:56:20 PDT)
Script step4_counts.py; full output in step4.out. Decoded with zstandard plus numpy (DBN v3, 80-byte records, ts_recv uint64 at offset 32); no `import databento`. Window [D-1 16:00, D 16:00) America/Chicago.
Per-file totals: 39 of 39 equal the records column of file_table_zl_mbp1.tsv.
```
2020-12-01 N_split 209626 N_raw 209626 manifest_per_date 209626 EQUAL
2021-01-04 N_split 486639 N_raw 486639 manifest_per_date 486639 EQUAL
2024-02-29 N_split 202300 N_raw 202300 manifest_per_date 202300 EQUAL
```
Note: the first run of step4 (16:55:46) reported FAIL on 24 files because of a bug in my own tsv month-key (DST files start 21Z, so +2h gave the previous month). Date counts were already EQUAL. I changed the key to the tsv `file` column and reran: 39 match, 0 mismatch. Not a data failure.
