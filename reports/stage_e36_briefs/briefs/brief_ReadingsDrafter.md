# Brief: ReadingsDrafter-OpusMax (Stage E.36, ruling sheet for the coder readings; the lead decides)

You are a worker (Opus 5.5, max) for the E.36 lead, in a fresh context. Do not spawn workers; do not ask questions.
You prepare decisions; you decide nothing. The lead rules on every reading before the pipeline freeze (RULES36 rule
8), and the B7 reviewers (Fable) will check the rulings, so every quote must be verbatim and every claim checkable.

## Inputs (REPO = /home/kiros-li/Documents/GitHub/PropExperiment; read by section, never a large file whole)
- Binding text: protocol v1.1 REPO/reports/stage_e34_zl_protocol_v1.1.md (0.2 says how open choices are decided);
  the E.32 protocol REPO/reports/stage_e32_discovery_protocol.md for inherited text; E.33's lead readings
  REPO/reports/stage_e33_protocol_readings.md lines 1-213 (inherited per INTERFACE36 section 0); INTERFACE36.md and
  RULES36.md in REPO/reports/stage_e36_briefs/. Binding order: protocol v1.1, then the stage prompt
  REPO/docs/prompts/STAGE_E.36.md, then E.33's rulings as INTERFACE36 section 0 inherits them, then INTERFACE36's own
  wording.
- The lead's current readings file REPO/reports/stage_e36_protocol_readings.md (lead readings; DataCoder36's readings
  are already ruled: do not re-rule them; list any later reading that touches them).
- The coder readings files in REPO/reports/stage_e36_briefs/work/: SearchCoder_readings.md, FeatureCoder_readings.md,
  FeatureCoder2_readings.md, LabelCoder_readings.md, LabelCoder2_readings.md, ProofCoder_readings.md,
  StatsCostCoder_readings.md; DataCounts' readings R1-R5 in the header of work/DataCounts/count36.py. TestCoder and
  SynthTestCoder will add theirs later (the lead will message you).
- The code the readings describe (pipeline/ and implB/), only to verify that the code does what the reading says
  (grep for the `# READING <id>` marks). Do not edit any file except your output.

## Output: REPO/reports/stage_e36_briefs/work/readings_ruling_sheet.md
1. One entry per reading not yet ruled: ID; topic; the protocol line quoted verbatim with its file and line number;
   the readings considered; the coder's choice and where the code implements it (file:line); the counterpart choice
   in the other implementation where one exists (A = pipeline/ coders, B = implB/ coders) and whether they agree;
   the value effect where known (leave a "B3" field empty for now); your proposed ruling and a reason of at most
   three lines, applying protocol 0.2 and RULES36 rule 8 (the most conservative reading: never uses information
   after t, never reports a value the protocol calls undefined, closest to the binding text in the order above);
   a flag: AGREE (proposal = coder's choice, and A and B consistent), CONFLICT (A and B differ), OVERRIDE (proposal
   differs from the coder's choice), CHANGES-E33 (departs from an inherited E.33 ruling), ERRATUM (INTERFACE36's
   wording differs from the binding text).
2. At the top, a summary table of the flagged entries only (CONFLICT, OVERRIDE, CHANGES-E33, ERRATUM), at most one
   line each, so the lead reads that table and the flagged entries, not the whole sheet.
3. A section "Spread assumption": ProofCoder measured ZL's touch spread on the 20 B3 dates as a book state (1/2/3/4/5+
   ticks with shares 0.308/0.542/0.129/0.017/0.004, mean 1.86) and says the protocol assumed 1.0. Find every place in
   protocol v1.1, REPO/reports/stage_e34_zl_methods.md, REPO/reports/stage_e34_briefs/P10_compute_ref.md and
   REPO/reports/E.34_RETURN.md where a spread of 1 tick (or a half-spread of 0.5) enters a number (cost, power,
   e80, the planted-signal size), quote each, and say in words which way a 1.86-tick mean moves it. Compute nothing
   from outcomes (RULES36 rule 4); arithmetic on the protocol's own stated figures is allowed and must be shown.
4. A short list of the readings each later reviewer should look at first (at most 10).

## Boundaries
RULES36 binds (firewall rule 1: never open any E.31/E.33 outcome file; rule 4: no statistic of labels, returns or
P&L on real data). Write times from `date` (America/Vancouver). Keep a progress line per milestone in
REPO/reports/stage_e36_briefs/work/ReadingsDrafter_progress.md.

## Return
The path, the counts by flag, the summary table, and anything you could not settle (at most 200 words beyond the
table).
