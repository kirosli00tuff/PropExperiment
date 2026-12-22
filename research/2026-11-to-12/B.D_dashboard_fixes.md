# Stage B.D: Dashboard fixes from the click-through

Dates: 2026-11-18 | Trials counted: 0 | Running total after: 1,039

## What was asked

Repair the problems found by the click-through, each one test first.

## What ran

Four fixes:

1. The free check now reads the machine configuration only when needed, so a fresh checkout can lint and look-ahead
   check a strategy. A synthetic run without the file refuses before it begins, with a message that says which file to
   copy.
2. A missing run catalogue shows one line that names the command that builds it.
3. Validate stays before the commit, so a power refusal is seen early. The expected "not yet committed" message is
   shown muted, and the dry run reruns once by itself when both files become committed.
4. The Runs table shows the first eight characters of an uploaded file's hash instead of all 64, and the upload limit
   was set to 1 MB so the page no longer disagrees with the real cap.

## Result

- 13 new tests were added in a new test file, plus one browser-simulation test.
- The full suite, excluding real-data tests, passed with 2,797 tests, 22 skipped, none failed.
- Two low findings were left: the deep-link 404s and the unchecked "on disk" claim. The dashboard was not clicked
  through again; the fixes rest on unit and simulated-browser tests.
- No bar was read, no trial ran, and the ledger was unchanged at 1,039.

## What was decided

The four fixes were accepted. The two remaining low items stayed open, and the dashboard was left as it stood until
a full redesign was commissioned later (Stage B.F).
