# Stage A.D: Fixes before the first hypothesis

Dates: 2026-11-16 | Trials counted: 0 | Running total after: 1,039

## What was asked

Before any research idea was registered, repair the weak points the previous stage's own return listed, so that the
trial rules would be sound from the first real hypothesis.

## What ran

Seven fixes, each written test first:

- the test purpose gets a budget of exactly one trial;
- a failure inside one part of the analysis suite no longer fails a counted trial, while integrity checks still do;
- the prop-firm analysis of a trial is pinned to the trial's begin record;
- a test now runs the real engine under the trial rules;
- two data windows that share a day are refused;
- the seed used by the look-ahead check is pinned inside the hypothesis file;
- a formatting check, which needed no change.

An independent review followed, with one round of repairs.

## Result

- The review found 0 blocking issues, 4 should-fix items and 5 notes. All 4 should-fix items and 2 notes were fixed.
- It found no way to run a counted configuration without adding to the count, and no trial-rule refusal that could be
  skipped through any entry point.
- 2,102 tests passed. No hypothesis was registered or run.

## What was decided

The trial rules were ready for use. The trial count stayed at 1,039.
