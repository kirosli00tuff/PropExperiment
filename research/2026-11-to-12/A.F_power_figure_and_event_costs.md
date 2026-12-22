# Stage A.F: Power figure and event-cost fixes

Dates: 2026-11-17 | Trials counted: 0 | Running total after: 1,039

## What was asked

Fix three small items left by the previous stage: a power figure that rose with the trial count when it should not,
a gap in which products carry event-window costs, and a missing dated note in the design record.

## What ran

1. The alpha-only power figure, the edge a test could detect if nothing were deflated for how many ideas had been
   tried, was changed so it no longer depends on the trial count. The gate's own figure was pinned to the cent to
   prove it did not move. Because the ledger stores the old figure and replays recompute it, the code keeps the old
   rule for older records.
2. Two smaller sibling contracts of crude oil and natural gas were added to the list of products charged extra cost
   around scheduled data releases. A test compares the charges with the earlier repository's own event-window rule.
3. A dated note was added to the architecture record, saying a hypothesis may switch event costs on.

## Result

- The old alpha figures had been 2.1% to 7.4% too high; one worked case went from 1,678 cents to 1,635 cents. A simulation put the
  realized power inside the 0.80 to 0.85 band in three designs; the old figure sat outside it in one.
- The crude-oil sibling is now charged on 1,173 release instants (it had 428), and the natural-gas sibling on 801
  (it had 430).
- 2,649 tests passed, 22 were skipped, none failed. The changes were not independently reviewed.

## What was decided

The figures were kept as changed. The gate itself did not move, and the trial count stayed at 1,039.
