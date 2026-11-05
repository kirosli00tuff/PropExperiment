# Stage E.36 B1 reuse record (SearchCoder): E.33 frozen files -> E.36 copies

Written by reports/stage_e36_briefs/work/reuse/make36.py (rerun with --check to prove the E.36 files equal a rebuild from the E.33 inputs and the rule list). E.33 sha256 from reports/stage_e33_pipeline_freeze.sha256 (each input verified before the build).

## Reused files

| E.33 file | E.33 sha256 | E.36 file | E.36 sha256 | diff lines (-/+) | hunks |
|---|---|---|---|---|---|
| reports/stage_e33_briefs/work/pipeline/search33.py | a7d30b2a6786bd1437794b9cdbd504c8945a4887b6161c65973f9befaec6676f | reports/stage_e36_briefs/work/pipeline/search36.py | 04dba70a99b752a02dee783329b0e772a1ff1fa29651a53251c8341cea27f774 | 58/61 | 25 |
| reports/stage_e33_briefs/work/pipeline/run_search33.py | d44fb7c16e5589e99e6061c9ada3a4d9af3cdf0a2b2a2bc2d15fa909a80efbc3 | reports/stage_e36_briefs/work/pipeline/run_search36.py | f12fb11b595eec0149190193e4022c608dab9e58951322c9d2b3440c047c90e2 | 12/12 | 4 |
| reports/stage_e33_briefs/work/pipeline/select33.py | 9b9928066a352dc324c14c46b92749f1953cf753d389d57f4c086511214d576b | reports/stage_e36_briefs/work/pipeline/select36.py | 00214d5780f098b6356669c54857eab315e8c8d799477e036bc6f0cfa290e4eb | 35/41 | 15 |
| reports/stage_e33_briefs/work/pipeline/tests/synth_search33.py | 2ef59679ef1161650ecbf8d8228685a2c841eb2dd585fbaafd7f9a722702f936 | reports/stage_e36_briefs/work/pipeline/tests/synth_search36.py | e39f7bc3437aae30897fc6a8a164646b39f4ee4c04d7e4fc4f2ec96f21ac2fd2 | 9/9 | 5 |
| reports/stage_e33_briefs/work/pipeline/tests/test_search33.py | be1bf6a0fe0ed24519229f441cff411eeddae58b059b0add4d67b56bc3fec3de | reports/stage_e36_briefs/work/pipeline/tests/test_search36.py | 6dd05c7c7912351efff6e19150347a97f1d855e5d0a39766eea2792f6cf9b4da | 58/115 | 25 |
| reports/stage_e33_briefs/work/pipeline/tests/test_select33.py | acb3017c09c41300535e4ddb7093f7e71d6de35172fa10d54ff34f86c9440f40 | reports/stage_e36_briefs/work/pipeline/tests/test_select36.py | a93e1074f986bb79984163142e096222a9dd6703b3fba001e44bc8794d30d419 | 113/168 | 11 |

## Harness modules used unchanged (imported, never copied)

| file | sha256 now | sha256 in the E.33 freeze list | equal |
|---|---|---|---|
| screening/stage_e_verdict.py | 54e10a296f4988d9f3ea303823e0e41dc26a2d32316c862c0dc2a4b7b53a6955 | 54e10a296f4988d9f3ea303823e0e41dc26a2d32316c862c0dc2a4b7b53a6955 | yes |
| funnel/multiple_comparisons.py | 6666cf229b981f8c1d29e6eb7b6b042953a39b7abce8e721bda9335552dd772f | 6666cf229b981f8c1d29e6eb7b6b042953a39b7abce8e721bda9335552dd772f | yes |
| reports/stage_e32_briefs/protocol/p7_final.py | 3db06f1276bf949529cb8b0d5f3e07c3d155db13fdb819666a7c51377385e828 | 3db06f1276bf949529cb8b0d5f3e07c3d155db13fdb819666a7c51377385e828 | yes |
| reports/stage_e32_briefs/protocol/p7_thresholds.py | 5d3590197bbc19ea2c48070910509f7fe976524ec39b9ad41e65af148b22d219 | 5d3590197bbc19ea2c48070910509f7fe976524ec39b9ad41e65af148b22d219 | yes |
| screening/trial_registry.py | 1661f90732300d724dfcab0fd5a22c39ed941805ccf139a6ef731998085e045b | 1661f90732300d724dfcab0fd5a22c39ed941805ccf139a6ef731998085e045b | yes |

## reports/stage_e33_briefs/work/pipeline/search33.py -> reports/stage_e36_briefs/work/pipeline/search36.py

Diff: reports/stage_e36_briefs/work/reuse/search33_to_search36.diff

### Rules applied (in order)

| # | class | occurrences | reason |
|---|---|---|---|
| 1 | infrastructure | 1 | module docstring: stage, schema section numbers, protocol and readings files |
| 2 | P0.4 substitution | 1 | P0.4 labels F05..T30 -> F15..T30: the feature grid is G_15 (263 minutes) |
| 3 | P0.4 substitution | 1 | P0.4 families F1 -> F09c, F2 -> F09p, F3 -> F10, F4 -> none; sets S1 -> C (S_crush), S2 -> P (S_prop), S3 -> B (S_book), S5 -> L (S_pool), S4 -> none; 59 -> 43 columns |
| 4 | P0.4 substitution | 1 | P0.4 / P3.1: five labels, no F05 |
| 5 | P0.4 substitution | 1 | P0.4 / P7.1 run order |
| 6 | P0.4 substitution | 1 | P7.1: inside a set FH15, FH30, FH60, TB15, TB30 |
| 7 | infrastructure | 1 | registry test name E36 (INTERFACE36 3.4) |
| 8 | infrastructure | 1 | file names |
| 9 | infrastructure | 1 | file names |
| 10 | P0.4 substitution | 1 | P7.1: one-letter set codes C, P, B, L (E36-<set><label><grid>, 9 characters after the dash) |
| 11 | P0.4 substitution | 1 | P0.4 300 -> 200; test name E36 |
| 12 | infrastructure | 1 | schema section number |
| 13 | infrastructure | 1 | schema section numbers |
| 14 | P0.4 substitution | 1 | P0.4 59 -> 43 columns |
| 15 | P0.4 substitution | 1 | P0.4 sigma_ZM -> sigma_ZL |
| 16 | infrastructure | 1 | DERIVED e36 (INTERFACE36 1) |
| 17 | infrastructure | 1 | guard36 in place of guard33 |
| 18 | infrastructure | 1 | DERIVED e36 |
| 19 | infrastructure | 1 | guard36 in place of guard33 |
| 20 | P0.4 substitution | 1 | P0.4 sigma_ZM -> sigma_ZL |
| 21 | infrastructure | 1 | file name |
| 22 | P0.4 substitution | 1 | P0.4: 263 feature minutes |
| 23 | P0.4 substitution | 1 | P0.4 sigma_ZM -> sigma_ZL |
| 24 | P0.4 substitution | 1 | P0.4 sigma_ZM -> sigma_ZL |
| 25 | P0.4 substitution | 1 | comment: S5 -> L, 59 -> 43 columns |
| 26 | P0.4 substitution | 1 | P0.4 sigma_ZM -> sigma_ZL (INTERFACE36 3.1 _day key sigma_zl) |
| 27 | infrastructure | 1 | file name |
| 28 | P0.4 substitution | 1 | P0.4 / P8 G5: terciles of sigma_ZL(D) |
| 29 | P0.4 substitution | 1 | P0.4 M_ZM -> M_ZL |
| 30 | P0.4 substitution | 1 | P0.4 sigma_ZM -> sigma_ZL |
| 31 | infrastructure (reading citation, INTERFACE36 0) | 1 | E.33 readings S7, S8 |
| 32 | infrastructure (reading citation, INTERFACE36 0) | 12 | E.33 SearchCoder readings S<n>, adopted by E.33's lead |

### Hunks

| hunk | -/+ lines | classes |
|---|---|---|
| `@@ -1,12 +1,14 @@` | 6/8 | infrastructure; infrastructure (reading citation, INTERFACE36 0) |
| `@@ -38,7 +40,7 @@` | 1/1 | P0.4 substitution |
| `@@ -46,27 +48,28 @@` | 11/12 | P0.4 substitution; infrastructure; infrastructure (reading citation, INTERFACE36 0) |
| `@@ -81,10 +84,10 @@` | 2/2 | infrastructure |
| `@@ -125,22 +128,22 @@` | 5/5 | P0.4 substitution; infrastructure |
| `@@ -179,7 +182,7 @@` | 1/1 | infrastructure |
| `@@ -190,9 +193,9 @@` | 2/2 | P0.4 substitution |
| `@@ -208,24 +211,24 @@` | 7/7 | infrastructure; infrastructure (reading citation, INTERFACE36 0) |
| `@@ -260,7 +263,7 @@` | 1/1 | P0.4 substitution |
| `@@ -275,7 +278,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -283,7 +286,7 @@` | 1/1 | infrastructure |
| `@@ -291,7 +294,7 @@` | 1/1 | P0.4 substitution |
| `@@ -311,7 +314,7 @@` | 1/1 | P0.4 substitution |
| `@@ -327,19 +330,19 @@` | 6/6 | P0.4 substitution; infrastructure (reading citation, INTERFACE36 0) |
| `@@ -379,7 +382,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -391,7 +394,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -425,7 +428,7 @@` | 1/1 | infrastructure |
| `@@ -473,7 +476,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -537,7 +540,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -639,7 +642,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -717,7 +720,7 @@` | 1/1 | P0.4 substitution |
| `@@ -727,7 +730,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -739,13 +742,13 @@` | 2/2 | P0.4 substitution; infrastructure (reading citation, INTERFACE36 0) |
| `@@ -807,7 +810,7 @@` | 1/1 | P0.4 substitution |
| `@@ -900,7 +903,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |

## reports/stage_e33_briefs/work/pipeline/run_search33.py -> reports/stage_e36_briefs/work/pipeline/run_search36.py

Diff: reports/stage_e36_briefs/work/reuse/run_search33_to_run_search36.diff

### Rules applied (in order)

| # | class | occurrences | reason |
|---|---|---|---|
| 1 | infrastructure | 1 | stage and file names |
| 2 | infrastructure | 1 | usage: path, ids, 300 -> 200 |
| 3 | infrastructure | 1 | rule reference |
| 4 | infrastructure | 1 | file name |
| 5 | infrastructure | 1 | DERIVED e36 |
| 6 | infrastructure | 1 | file name |
| 7 | infrastructure | 1 | rule reference |
| 8 | P0.4 substitution | 1 | P0.4 300 -> 200; test name E36 |
| 9 | infrastructure (reading citation, INTERFACE36 0) | 1 | E.33 SearchCoder readings S<n>, adopted by E.33's lead |

### Hunks

| hunk | -/+ lines | classes |
|---|---|---|
| `@@ -1,20 +1,20 @@` | 5/5 | infrastructure |
| `@@ -32,13 +32,13 @@` | 4/4 | infrastructure |
| `@@ -67,10 +67,10 @@` | 2/2 | infrastructure; infrastructure (reading citation, INTERFACE36 0) |
| `@@ -323,7 +323,7 @@` | 1/1 | P0.4 substitution |

## reports/stage_e33_briefs/work/pipeline/select33.py -> reports/stage_e36_briefs/work/pipeline/select36.py

Diff: reports/stage_e36_briefs/work/reuse/select33_to_select36.diff

### Rules applied (in order)

| # | class | occurrences | reason |
|---|---|---|---|
| 1 | infrastructure | 1 | stage, owner and provenance |
| 2 | P0.4 substitution | 1 | P0.4 300 -> 200 (docstring) |
| 3 | infrastructure | 1 | protocol file |
| 4 | infrastructure | 1 | readings files, usage, N 838 -> 1038 |
| 5 | P7.2/P8 value | 1 | P0.4 N 838 -> N_reg 1038; P7.2 b_test 0.166967 |
| 6 | P7.2/P8 value | 1 | P8 G2: 0.50 ZL tick (value unchanged) |
| 7 | P7.2/P8 value | 1 | P8: set index S_crush 1, S_prop 2, S_book 3, S_pool 4 |
| 8 | P0.4 substitution | 1 | P0.4 / P3.1: five labels, no F05 |
| 9 | infrastructure | 1 | registry test name E36 |
| 10 | P0.4 substitution | 1 | P7.1: one-letter set codes (as search36.parse_config_id) |
| 11 | P7.2/P8 value | 1 | P7.2 pinned b_test at N 1038 |
| 12 | P0.4 substitution | 1 | P8 G5: terciles of sigma_ZL(D) |
| 13 | E36 CHANGE | 1 | protocol v1.1 P6 FDR report and stage prompt D1: BH at q = 0.10 (a report, never a gate) |
| 14 | infrastructure | 1 | schema section number |
| 15 | P0.4 substitution | 1 | P0.4 sigma_ZM -> sigma_ZL |
| 16 | P0.4 substitution | 1 | P0.4 sigma_ZM -> sigma_ZL (INTERFACE36 3.1) |
| 17 | P0.4 substitution | 1 | P0.4 300 -> 200 |
| 18 | P0.4 substitution | 1 | P7.1 ids and run order |
| 19 | infrastructure (reading citation, INTERFACE36 0) | 8 | E.33 ProofCoder readings Q<n>, adopted by E.33's lead |

### Hunks

| hunk | -/+ lines | classes |
|---|---|---|
| `@@ -1,17 +1,20 @@` | 8/11 | P0.4 substitution; infrastructure; infrastructure (reading citation, INTERFACE36 0) |
| `@@ -38,11 +41,11 @@` | 3/3 | P7.2/P8 value |
| `@@ -52,18 +55,18 @@` | 6/6 | P0.4 substitution; P7.2/P8 value; infrastructure |
| `@@ -83,15 +86,15 @@` | 3/3 | P7.2/P8 value; infrastructure (reading citation, INTERFACE36 0) |
| `@@ -115,7 +118,7 @@` | 1/1 | P0.4 substitution |
| `@@ -147,7 +150,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -193,7 +196,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -237,7 +240,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -290,7 +293,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -324,7 +327,7 @@` | 1/1 | infrastructure (reading citation, INTERFACE36 0) |
| `@@ -358,21 +361,24 @@` | 3/6 | E36 CHANGE; infrastructure; infrastructure (reading citation, INTERFACE36 0) |
| `@@ -384,7 +390,7 @@` | 1/1 | P0.4 substitution |
| `@@ -419,9 +425,9 @@` | 2/2 | P0.4 substitution |
| `@@ -440,7 +446,7 @@` | 1/1 | P0.4 substitution |
| `@@ -448,8 +454,8 @@` | 2/2 | P0.4 substitution |

## reports/stage_e33_briefs/work/pipeline/tests/synth_search33.py -> reports/stage_e36_briefs/work/pipeline/tests/synth_search36.py

Diff: reports/stage_e36_briefs/work/reuse/synth_search33_to_synth_search36.diff

### Rules applied (in order)

| # | class | occurrences | reason |
|---|---|---|---|
| 1 | infrastructure | 1 | schema section numbers, file name |
| 2 | P0.4 substitution | 1 | P0.4 f 0.528 -> 0.880 |
| 3 | P0.4 substitution | 1 | P0.4: 263 feature minutes |
| 4 | P0.4 substitution | 1 | C.14 does not exist (INTERFACE36 2): the constant test column is C_15 |
| 5 | P0.4 substitution | 1 | P0.4 F3 -> F10 |
| 6 | infrastructure | 1 | file name |
| 7 | P0.4 substitution | 1 | P0.4 sigma_ZM -> sigma_ZL (the traded leg's sigma drives terciles and the TB barrier) |
| 8 | P0.4 substitution | 1 | P0.4 F3 -> F10 |
| 9 | P0.4 substitution | 1 | P0.4 M_ZM -> M_ZL |

### Hunks

| hunk | -/+ lines | classes |
|---|---|---|
| `@@ -1,4 +1,4 @@` | 1/1 | infrastructure |
| `@@ -11,10 +11,10 @@` | 2/2 | P0.4 substitution |
| `@@ -47,14 +47,14 @@` | 3/3 | P0.4 substitution; infrastructure |
| `@@ -79,9 +79,9 @@` | 2/2 | P0.4 substitution |
| `@@ -126,7 +126,7 @@` | 1/1 | P0.4 substitution |

## reports/stage_e33_briefs/work/pipeline/tests/test_search33.py -> reports/stage_e36_briefs/work/pipeline/tests/test_search36.py

Diff: reports/stage_e36_briefs/work/reuse/test_search33_to_test_search36.diff

### Rules applied (in order)

| # | class | occurrences | reason |
|---|---|---|---|
| 1 | infrastructure | 1 | stage, file names |
| 2 | infrastructure | 1 | file names |
| 3 | infrastructure | 1 | file name |
| 4 | infrastructure | 1 | file name |
| 5 | P0.4 substitution | 1 | P7.1 200 ids, sets C/P/B/L, 43 columns; new test of the 200 ids |
| 6 | infrastructure | 2 | file name inside subprocess code |
| 7 | infrastructure | 1 | guard36, DERIVED e36 |
| 8 | infrastructure | 2 | file name |
| 9 | infrastructure | 1 | file names |
| 10 | P0.4 substitution | 10 | P0.4 S5 -> S_pool (L) |
| 11 | P0.4 substitution | 29 | P0.4 S1 -> S_crush (C) |
| 12 | P0.4 substitution | 2 | P0.4 S3 -> S_book (B) |
| 13 | test addition (brief deliverable 3) | 1 | brief deliverable 3: one end-to-end run of one configuration on a tiny synthetic tree |

### Hunks

| hunk | -/+ lines | classes |
|---|---|---|
| `@@ -1,6 +1,7 @@` | 3/4 | infrastructure |
| `@@ -25,19 +26,19 @@` | 4/4 | infrastructure |
| `@@ -87,17 +88,41 @@` | 8/32 | P0.4 substitution |
| `@@ -214,7 +239,7 @@` | 1/1 | P0.4 substitution |
| `@@ -230,7 +255,7 @@` | 1/1 | P0.4 substitution |
| `@@ -257,7 +282,7 @@` | 1/1 | P0.4 substitution |
| `@@ -282,7 +307,7 @@` | 1/1 | P0.4 substitution |
| `@@ -298,7 +323,7 @@` | 1/1 | P0.4 substitution |
| `@@ -334,7 +359,7 @@` | 1/1 | P0.4 substitution |
| `@@ -345,7 +370,7 @@` | 1/1 | P0.4 substitution |
| `@@ -363,7 +388,7 @@` | 1/1 | infrastructure |
| `@@ -442,14 +467,14 @@` | 3/3 | P0.4 substitution |
| `@@ -500,7 +525,7 @@` | 1/1 | P0.4 substitution; test addition (brief deliverable 3) |
| `@@ -537,7 +562,7 @@` | 1/1 | P0.4 substitution |
| `@@ -559,7 +584,7 @@` | 1/1 | P0.4 substitution |
| `@@ -584,7 +609,7 @@` | 1/1 | P0.4 substitution |
| `@@ -604,7 +629,7 @@` | 1/1 | infrastructure |
| `@@ -636,17 +661,17 @@` | 3/3 | P0.4 substitution; infrastructure |
| `@@ -673,16 +698,16 @@` | 3/3 | P0.4 substitution; infrastructure |
| `@@ -702,7 +727,7 @@` | 1/1 | P0.4 substitution |
| `@@ -713,7 +738,7 @@` | 1/1 | P0.4 substitution |
| `@@ -746,18 +771,18 @@` | 6/6 | P0.4 substitution |
| `@@ -765,33 +790,33 @@` | 11/11 | P0.4 substitution |
| `@@ -810,12 +835,12 @@` | 2/2 | P0.4 substitution; infrastructure |
| `@@ -832,3 +857,35 @@` | 0/32 | P0.4 substitution; test addition (brief deliverable 3) |

## reports/stage_e33_briefs/work/pipeline/tests/test_select33.py -> reports/stage_e36_briefs/work/pipeline/tests/test_select36.py

Diff: reports/stage_e36_briefs/work/reuse/test_select33_to_test_select36.diff

### Rules applied (in order)

| # | class | occurrences | reason |
|---|---|---|---|
| 1 | infrastructure | 1 | stage, file names |
| 2 | infrastructure | 1 | file name |
| 3 | P7.2/P8 value | 1 | P0.4 N 838 -> N_reg 1038 |
| 4 | infrastructure | 1 | pipeline A calendar cal36 (DataCoder36) |
| 5 | P7.2/P8 value | 1 | P7.2 b_test 0.166967 at N 1038 |
| 6 | P7.2/P8 value | 1 | another N above N_reg (900 < 1038 no longer is) |
| 7 | P7.2/P8 value | 1 | P7.2 G4 0.2028 at N 1038; new tests of every P7.2 value |
| 8 | P7.2/P8 value | 12 | P0.4 N 838 -> N_reg 1038 |
| 9 | infrastructure | 1 | file name |
| 10 | P0.4 substitution | 1 | an invalid set code |
| 11 | P0.4 substitution | 1 | P8 set index C 1, P 2, B 3, L 4; no F05: the horizon tie-break shown with FH30 |
| 12 | P0.4 substitution | 1 | the same rule's expected order |
| 13 | P7.2/P8 value | 1 | P0.4: reference thresholds at m 200, N 1038 |
| 14 | test addition (brief deliverable 3) | 1 | the BH report at q = 0.10 (E36 CHANGE in select36) |
| 15 | test addition (brief deliverable 3) | 1 | the q = 0.10 report is in select()'s output |
| 16 | P0.4 substitution | 1 | P0.4 sigma_ZM -> sigma_ZL |
| 17 | P7.2/P8 value | 1 | N_reg 1038 |
| 18 | P7.2/P8 value | 1 | N_reg 1038 |
| 19 | P0.4 substitution | 81 | P0.4 S5 -> S_pool (L) |
| 20 | P0.4 substitution | 3 | P0.4 S1 -> S_crush (C) |

### Hunks

| hunk | -/+ lines | classes |
|---|---|---|
| `@@ -1,7 +1,8 @@` | 4/5 | infrastructure |
| `@@ -20,18 +21,18 @@` | 4/4 | P7.2/P8 value; infrastructure |
| `@@ -67,32 +68,69 @@` | 14/51 | P0.4 substitution; P7.2/P8 value; infrastructure; test addition (brief deliverable 3) |
| `@@ -126,7 +164,7 @@` | 1/1 | P7.2/P8 value |
| `@@ -134,14 +172,14 @@` | 2/2 | P0.4 substitution; P7.2/P8 value |
| `@@ -252,41 +290,41 @@` | 23/23 | P0.4 substitution; P7.2/P8 value |
| `@@ -304,34 +342,34 @@` | 17/17 | P0.4 substitution; P7.2/P8 value; infrastructure |
| `@@ -349,23 +387,23 @@` | 13/13 | P0.4 substitution; P7.2/P8 value |
| `@@ -375,56 +413,73 @@` | 26/43 | P0.4 substitution; P7.2/P8 value; test addition (brief deliverable 3) |
| `@@ -434,9 +489,9 @@` | 2/2 | P0.4 substitution |
| `@@ -446,16 +501,16 @@` | 7/7 | P0.4 substitution; P7.2/P8 value |

Unmatched changed lines over all files: 0 (every changed line is traced to a declared rule when 0).

Classes: P0.4 substitution = protocol v1.1 0.4's mirror rule (sets, labels, columns, ids, sigma_ZL, M_ZL, f, counts); P7.2/P8 value = the values P7.2 and P8 state (N 1038, b_test 0.166967, set index, G2 in ZL ticks); infrastructure = paths, file names, guard36, DERIVED e36, ID prefix, doc references; reading citation = `# READING S<n>/Q<n>` -> `# READING E33:S<n>/Q<n>` (INTERFACE36 0, comments only); E36 CHANGE = a change beyond the substitutions, marked `# E36 CHANGE` in the code; test addition = tests the brief adds (200 ids, P7.2 values at N 1038, one runner end-to-end run, the q = 0.10 report).
