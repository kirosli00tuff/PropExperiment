# Stages P.1 and P.1b: A cleaned public copy of the research repository

Dates: 2026-11-10 to 2026-11-15 | Trials counted: 0 | Running total after: 1,038

## What was asked

Make a public version of the research repository, with its code, its method and its negative results, but without the
data, the keys, the vendor files or anything personal. P.1 built the first cleaned copy; P.1b confirmed the wording of
the points P.1 had left open and rebuilt it.

## What ran

- P.1 (2026-11-10 to 2026-11-12): the history was rebuilt from an allowlist of paths, so that nothing outside the list
  could travel with it, and every commit was given one neutral identity. Reports were kept in redacted form where
  needed. Six builds followed rounds of leak checks, fact checks, quote checks and count checks.
- P.1b (2026-11-13 to 2026-11-15): the open wording was settled, the masking rules were extended over ten rounds, and
  the remaining text was checked block by block. Six more builds ended in a repeatable one, and a final review found
  nothing blocking.
- The first copy was also checked on a fresh clone, including a run of its own tests.

## Result

- The final copy has 193 commits and one identity. Of 13,051 paths in the private repository, 9,510 were kept (some in
  redacted form) in the first copy.
- Every automated check passed or showed only hits that had been examined and ruled harmless. The final review found
  the copy ready.
- No research was run in these stages: the trial count stayed at 1,038 throughout.

## What was decided

The copy passed its checks and was published on 2026-11-15. The research repository it came from stayed private.
