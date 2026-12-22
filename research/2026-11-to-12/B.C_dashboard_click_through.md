# Stage B.C: Dashboard click-through

Dates: 2026-11-17 | Trials counted: 0 | Running total after: 1,039

## What was asked

Use the dashboard the way a person would, step by step in a real browser, and report what is broken or confusing,
without fixing anything unless it was a one-line change with a test.

## What ran

A throwaway clone of the repository, with synthetic data stores that were empty on purpose so no real bar could be
read, and a headless browser driving the five Backtest steps, the Runs page and the Venues page. The real ledger was
checked before and after.

## Result

- Screenshots were taken at each step, and 7 problems were ranked: 2 medium and 5 low.
- Medium: the free check needed a machine configuration file even for a synthetic run, and failed with a raw error
  line; the data step showed a raw error when the run catalogue had not been built.
- Low: Validate sat before the commit and always failed first, and its stale failure stayed after a good commit; a
  long strategy filename pushed table columns off screen; the uploader said "200MB per file" next to a 256 KiB cap; a
  direct link to the Runs page produced two 404s in the console though the page worked; the data step trusted the
  catalogue's "on disk" claim without checking.
- The register-and-run step was deliberately not clicked, since a real trial would read bars. The check, commit and
  results views worked, and 262 firm-plan and product pairs were ranked on the Venues page.
- Nothing was fixed in this stage.

## What was decided

The two medium bugs and three of the low ones went to a fix stage (B.D). The ledger was unchanged at 1,039.
