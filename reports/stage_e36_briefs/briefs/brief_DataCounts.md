# Brief: DataCounts-SonnetHigh (Stage E.36 P4.1 DC1-DC5: data checks before any label, counts only)

You are a worker for the E.36 lead. Rules: reports/stage_e36_briefs/RULES36.md (binding). COUNTS ONLY: never compute,
print or save a price change, return, label or P&L; never print a record. If a step needs a judgment the definitions
below do not settle, stop and report it; do not decide it.

## Inputs
ZL MBP-1 records via pipeline A's loader (reports/stage_e36_briefs/work/pipeline/data36.py: load_zl(D) returns the
records after the P1.2 drops, in ts_recv order; cal36.py for trade dates, day_bounds, ct_ns). Definitions (protocol
v1.1 0.3): a batch = the records after the previous F_LAST record up to and including the next F_LAST record; the
touch after a record = that record's bid_px_00, bid_sz_00, ask_px_00, ask_sz_00; day session = ts_recv CT time in
[08:30:00, 13:20:00).

## Counts (all 816 trade dates unless stated; per-date median and 5th/95th percentile plus the pooled share)
- DC1: the day-session share of ZL records and of T records.
- DC2: batches containing a T record "at the touch" (side A at price == the bid touch of the record just before the
  batch, or side B at price == the ask touch of that record). For each such T record, where the touch size at that
  price first falls below its pre-batch size (or the touch price leaves that price): (a) on the T record itself, (b) on
  a later C or M record of the same batch, (c) on another later record of the same batch, (d) only in a later batch.
  Report the four counts and shares.
- DC3: on the first 5 B3 dates of reports/stage_e36_briefs/b3_dates.json, sweeps and refills per 15-minute bucket of
  the day session, using pipeline A's F10.10 and F10.11 detection functions from feat36.py (FeatureCoder's; call them,
  do not re-implement; if they are not importable, stop and report).
- DC4: among T records with ts_recv CT time in [08:30:00, 08:30:05), the share with side N.
- DC5: day-session seconds [s, s + 1 s) in which the bid touch price fell at least once (a record's bid_px_00 below
  the previous record's), as a share of day-session seconds; the same for the ask touch price rising.

## Output
reports/stage_e36_briefs/work/DC_counts.md (one table per DC, times from `date`), scripts under
reports/stage_e36_briefs/work/DataCounts/. nice 10, one process, `free -m` first (stop below 2 GB). Return: paths, a
summary of at most 150 words, anything unfinished.
