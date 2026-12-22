# Stage A.G: Review before the first registration

Dates: 2026-11-19 | Trials counted: 0 | Running total after: 1,039

## What was asked

Before the first real research hypothesis was registered, have an independent reviewer, working in a fresh context,
look over everything built since the last review: the registry, the dashboard, the data-pull code and the checks that
date forecast bulletins.

## What ran

One review of a fixed range of commits, one round of repairs written test first, and one full test run. The ledger
file was checked byte for byte before and after.

## Result

- 0 blocking findings, 8 should-fix findings (all repaired), 20 notes (not repaired in this stage).
- Among the repairs:
  - a code edit between begin and rerun would silently create a new configuration and raise the trial count; it now
    needs an explicit override;
  - a hard kill of a running trial could tear a ledger line; a stop now sends a polite signal first, with a grace
    period, and a ledger line is written in one piece;
  - a storage root was not checked against the read-only trees, and a probe could overwrite a manifest;
  - one torn line stopped every restart of a weather-data pull;
  - a bulletin header could date a forecast earlier than the archive held it, a latent look-ahead; no stored number
    moved when this was checked.
- The dashboard's free cost-quote call was recorded as a decision and made to follow no redirects.
- 2,994 tests passed, none failed.

## What was decided

The remaining notes were recorded for later stages. The ledger and trial count were unchanged at 1,039.
