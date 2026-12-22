# Stage B.H: Native Linux app

Dates: 2026-11-25 | Trials counted: 0 | Running total after: 1,049

## What was asked

Wrap the web app in a native Linux window that can be installed or run on its own, without changing the engine, the
ledger or any trial rule.

## What ran

- A small Tauri shell that starts the repository's own API server as a child process, hands it a random token on
  standard input, and loads the app from the loopback address. It shows a setup page on first run and an error page if
  the backend dies.
- A careful life cycle: one polite stop signal to the child with a 60-second grace, then a forced kill of the group;
  closing the window asks first if a run is in progress; a second launch focuses the first window; if the shell is
  killed, no orphan is left.
- The web view is incognito, may navigate only to the local pages, and opens external links only for the chart library's
  attribution.
- Two packages: a .deb of 3.1 MiB and an AppImage of 85 MiB, each with its icon and third-party notices.
- A smoke test of the built AppImage under a virtual display, with a synthetic data world. An independent review
  followed, with one round of repairs.

## Result

- 66 Rust tests passed, three runs in a row, with the linter clean.
- The Python suite passed with 3,458 tests, 23 skipped, none failed.
- The smoke test passed on first-run setup, a startup of 0.8 seconds, a second launch, a polite stop in 0.2 seconds and
  no orphan after a forced kill. The settings-file permissions were tested in unit tests only.
- The review found 1 blocking and 2 should-fix items, all repaired; 9 later items were noted.

## What was decided

Nothing under the engine, ledger or trial rules changed. Installing the package needs administrator rights, so that
step was left as a manual one.
