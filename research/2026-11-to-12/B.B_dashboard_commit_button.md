# Stage B.B: Dashboard commit button and JSON registration

Dates: 2026-11-17 | Trials counted: 0 | Running total after: 1,039

## What was asked

Two decisions from the previous stage: add a button that commits the uploaded strategy and its hypothesis file, since
the registry requires both to be committed and the tree clean, and make the register command able to print its record
as JSON.

## What ran

- The button first shows the exact commit command and message and asks for confirmation. It adds only the two named
  files and refuses, with the reason and nothing staged, if a path leaves its allowed folder (including through
  symlinks or `..`), a file is missing, or anything else is already staged. Afterward it checks that the committed bytes
  equal the working bytes.
- `register --json` prints the appended record as one JSON object, byte-equal to what the show command prints; the
  text form and the refusal format are unchanged. The dashboard now calls it and builds its step line from the record.
- The shared git code gained helpers for committing named paths and for adding a trailer line. The read-only guard on
  the dashboard lists the new writer and allows it in one module only.

## Result

- 11 tests cover the button, run in a temporary git repository, and 3 cover the JSON registration.
- The full suite passed with 2,782 tests, 22 skipped and none failed.
- The button was not clicked in a live browser. This was a short stage without an independent review.

## What was decided

The button commits only when the rest of the index is empty, and adds the trailer only if an environment variable names
one. No data was read and no trial ran.
