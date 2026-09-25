# Stage E.2a Task 2: sample windows of the sources behind the 37 source-overlap-fallback members

Worker: SourceWindowReader-OpusHigh. Written 2026-09-25 06:13 PDT. Machine-readable twin: reports/stage_e2a_source_windows.json (members[].sources, sources{}, rows[], fetch_log).

This file records windows only. It applies no rule, judges no overlap and changes no label; that is the lead's Task 11, checked by an independent auditor against the passages below.

## Summary counts

- Members: 37. Unique sources: 75. (member, source) rows: 145.
- Rows by retrieval status: {'fetched_full_text': 108, 'abstract_only': 29, 'not_found': 8}. Sources by status: {'fetched_full_text': 54, 'abstract_only': 19, 'not_found': 2}.
- Rows with window 'unknown': 26 (of which role 'supporting': 17).
- Passages checked by script: 71; verbatim substring of a fetched text: 71.
- Normalization for the check: Unicode NFKC normalization, then every run of whitespace (spaces, line breaks, page breaks) collapsed to one space, applied to both passage and fetched text; substring test (verify.py).
- Role convention: role 'supporting' = cited by the entry as the mechanism, its evidence, corroboration, or (ports) the D6 source chain; 'other' = counter-evidence, context, parameters, calendar/documentation, items recorded as covered by or excluded from a port. role_detail and entry_words give the entry's words; covered_by_port items are 'other' and flagged for the lead.

## Method notes and caveats for the lead

- The member-to-source map was built from the 37 catalog entries (reports/stage_e0_catalog_K1..K8.md) before any fetching, kept in the scratch file memmap.py, and written into the JSON (members[].sources) at the end rather than first; the map was not changed by what the fetches found.
- Port chains. The port entries (cp1, cp2, cp3) cite D6. CP1: D6 names D.1 log A10 and A28 directly. CP2: D6 names the MES B-H1 module only; its sources were followed through the module's pre-registration docstring and the D.1 family B hypothesis sourceCitation (Mesfin arXiv 2605.04004 = D.1 B5; Fett and McPhail 2017 = D.1 B2; Kirilenko et al. = D.1 B3). CP3: D6 names MES H6; reports/stage_d1f_confirmation_list.md 2.1 A3 says only "[quote removed: 18 words]". Those carriers are D.1 B4 (Holmberg et al., which credits Crabel 1990) and D.1 D11 (Bookmap blog, the family D narrow-range note). None of the three describes the CLV follow-through rule itself; they are recorded as role 'supporting' with role_detail port_chain_indirect so the lead can decide what counts.
- Items the entries record as "covered by" a port (for example K3-010, K4-037, K7-011, K7-022, R-K1-067/068/069) are role 'other' with role_detail covered_by_port; their windows are recorded anyway.
- Program-internal records (the MES D.1f result, ca8befb) and EC-* calendar inputs are not treated as sources. The ECB page (K3 header) is recorded once as 'other', window not applicable.
- Aliases: D1-A10 = R-K1-069; D1-B2 = K4-043; D1-B4 = K4-013; K4-050 = R-K7-053; R-Rosa2022 = R-K1-068 = R-K5-018 = R-K6-006. Each is fetched once and reused.
- K3-025's window (1977 to 1991) is quoted from K3-023's fetched full text describing the paper (secondary_passage = true); the source's own abstract states no period. The lead decides whether a secondary description counts.
- Text discrepancies inside a source, recorded as found: K6-001 abstract says July 30, 1991, data section July 31, 1991 (data section recorded); K5-028 introduction says 01.01.2009-01.09.2019, methodology and abstract 01.01.2009-31.03.2020 (methodology recorded); K3-005's text gives only "2018 to 2020" (the E.0 log's day dates are not in the fetched text).
- Web budget: no WebSearch was used. Searches for open versions used the OpenAlex and Semantic Scholar APIs (curl) and firecrawl_search (5 queries). Firecrawl had credits throughout. No budget notice was seen.
- Not fetched on purpose: Crabel (1990), a book whose only copies found are on third-party hosts that do not look authorised.

## Per-member table

| Member | Source | Role (detail) | Window | Status | Verbatim |
|---|---|---|---|---|---|
| K1-cp1-01 | D1-A10 | supporting (port_chain: D6 row CP1 names D.1 A10) | 1974-12 to 2020-05 (month) | fetched_full_text | True |
| K1-cp1-01 | D1-A28 | supporting (port_chain: D6 row CP1 names D.1 A28) | 1993 to 2013 (year) | abstract_only | True |
| K1-cp1-01 | D1-A10 | other (covered_by_port (R-K1-069 is the same paper as D.1 A10; lead decides whether covered items) | 1974-12 to 2020-05 (month) | fetched_full_text | True |
| K1-cp1-01 | R-K1-067 | other (covered_by_port) | 2006 to 2011 (year) | abstract_only | True |
| K1-cp1-01 | R-Rosa2022 | other (covered_by_port (as R-K1-068)) | unknown | abstract_only | n/a (no passage) |
| K1-cp1-01 | K3-040 | other (conflicting_evidence) | unknown | not_found | n/a (no passage) |
| K1-cp3-01 | D1f-Crabel1990 | supporting (port_chain_indirect: D6 CP3 -> MES H6 -> confirmation list 2.1 A3 'Sources: Crabel ... as ) | unknown | not_found | n/a (no passage) |
| K1-cp3-01 | D1-B4 | supporting (port_chain_indirect: the D.1 family B note carrying Crabel (Holmberg et al. credit Crabel ) | 1983-03-30 to 2011-01-26 (day) | fetched_full_text | True |
| K1-cp3-01 | D1-D11 | supporting (port_chain_indirect: the D.1 family D note on narrow-range compression (hypothesis H3 sour) | unknown | fetched_full_text | n/a (no passage) |
| K1-cp3-01 | K1-002 | other (not_covered) | 2011-01-03 to 2021-12-31 (day) | fetched_full_text | True |
| K2-cp1-01 | D1-A10 | supporting (port_chain: D6 row CP1 names D.1 A10) | 1974-12 to 2020-05 (month) | fetched_full_text | True |
| K2-cp1-01 | D1-A28 | supporting (port_chain: D6 row CP1 names D.1 A28) | 1993 to 2013 (year) | abstract_only | True |
| K2-cp2-01 | D1-B5 | supporting (port_chain_indirect: D6 CP2 -> MES B-H1 module (hold 75 from 'Mesfin 2026, Table 4') and D) | 2021-12 to 2025-08 (month) | fetched_full_text | True |
| K2-cp2-01 | D1-B2 | supporting (port_chain_indirect: B-H1 module rationale 'Fett & McPhail 2017' and D.1 hypothesis source) | 2014 to 2016 (year) | fetched_full_text | True |
| K2-cp2-01 | D1-B3 | supporting (port_chain_indirect: B-H1 module rationale 'Kirilenko et al. 2014/2017' and D.1 hypothesis) | 2010-05-03 to 2010-05-06 (day) | fetched_full_text | True |
| K2-cp3-01 | D1f-Crabel1990 | supporting (port_chain_indirect: D6 CP3 -> MES H6 -> confirmation list 2.1 A3 'Sources: Crabel ... as ) | unknown | not_found | n/a (no passage) |
| K2-cp3-01 | D1-B4 | supporting (port_chain_indirect: the D.1 family B note carrying Crabel (Holmberg et al. credit Crabel ) | 1983-03-30 to 2011-01-26 (day) | fetched_full_text | True |
| K2-cp3-01 | D1-D11 | supporting (port_chain_indirect: the D.1 family D note on narrow-range compression (hypothesis H3 sour) | unknown | fetched_full_text | n/a (no passage) |
| K2-predrift-01 | K2-007 | supporting (mechanism) | 2008-01-01 to 2014-03-31 (day) | fetched_full_text | True |
| K2-monthend-01 | K2-021 | supporting (mechanism (returns side)) | 1990-01 to 2018 (month) | fetched_full_text | True |
| K2-monthend-01 | K2-003 | supporting (mechanism (flow side)) | 2016-01 to 2025-12 (month) | fetched_full_text | True |
| K2-monthend-01 | K2-005 | other (roll_interaction) | 2009-03 to 2011-06 (month) | fetched_full_text | True |
| K3-cp1-01 | D1-A10 | supporting (port_chain: D6 row CP1 names D.1 A10) | 1974-12 to 2020-05 (month) | fetched_full_text | True |
| K3-cp1-01 | D1-A28 | supporting (port_chain: D6 row CP1 names D.1 A28) | 1993 to 2013 (year) | abstract_only | True |
| K3-cp1-01 | K3-010 | other (covered_by_port) | 2012 to 2024 (year) | abstract_only | True |
| K3-cp2-01 | D1-B5 | supporting (port_chain_indirect: D6 CP2 -> MES B-H1 module (hold 75 from 'Mesfin 2026, Table 4') and D) | 2021-12 to 2025-08 (month) | fetched_full_text | True |
| K3-cp2-01 | D1-B2 | supporting (port_chain_indirect: B-H1 module rationale 'Fett & McPhail 2017' and D.1 hypothesis source) | 2014 to 2016 (year) | fetched_full_text | True |
| K3-cp2-01 | D1-B3 | supporting (port_chain_indirect: B-H1 module rationale 'Kirilenko et al. 2014/2017' and D.1 hypothesis) | 2010-05-03 to 2010-05-06 (day) | fetched_full_text | True |
| K3-cp3-01 | D1f-Crabel1990 | supporting (port_chain_indirect: D6 CP3 -> MES H6 -> confirmation list 2.1 A3 'Sources: Crabel ... as ) | unknown | not_found | n/a (no passage) |
| K3-cp3-01 | D1-B4 | supporting (port_chain_indirect: the D.1 family B note carrying Crabel (Holmberg et al. credit Crabel ) | 1983-03-30 to 2011-01-26 (day) | fetched_full_text | True |
| K3-cp3-01 | D1-D11 | supporting (port_chain_indirect: the D.1 family D note on narrow-range compression (hypothesis H3 sour) | unknown | fetched_full_text | n/a (no passage) |
| K3-ldnrev-01 | K3-002 | supporting (mechanism) | 2006-01-02 to 2016-06-30 (day) | fetched_full_text | True |
| K3-ldnrev-01 | K3-003 | supporting (mechanism (also evidence against for JPY, P-K3-003-e)) | 2004 to 2013 (year) | fetched_full_text | True |
| K3-ldnrev-01 | K3-018 | supporting (futures support) | 2010-01-01 to 2013-12-31 (day) | fetched_full_text | True |
| K3-ldnrev-01 | K3-001 | supporting (futures support / month-end magnitude) | 2004-04-28 to 2012-12-31 (day) | fetched_full_text | True |
| K3-ldnrev-01 | K3-019 | other (evidence_against) | 2010-10-28 to 2017-06-14 (day) | fetched_full_text | True |
| K3-ldnrev-01 | K3-020 | other (evidence_against / unverified re-test) | 2015-02-15 to 2023-12-31 (day) | fetched_full_text | True |
| K3-ldnrev-01 | K3-016 | other (exposure_choice) | 1999-01 to 2018-12 (month) | fetched_full_text | True |
| K3-ldnrev-01 | K3-017 | other (parameter (pre-fix window)) | 1996-02 to 2013-12 (month) | fetched_full_text | True |
| K3-ldnmom-01 | K3-017 | supporting (mechanism) | 1996-02 to 2013-12 (month) | fetched_full_text | True |
| K3-ldnmom-01 | K3-002 | supporting (supporting descriptive evidence; also parameter P-K3-002-d) | 2006-01-02 to 2016-06-30 (day) | fetched_full_text | True |
| K3-ldnmom-01 | K3-021 | supporting (supporting descriptive evidence) | 2008-01 to 2014-03 (month) | fetched_full_text | True |
| K3-ldnmom-01 | K3-019 | other (evidence_against) | 2010-10-28 to 2017-06-14 (day) | fetched_full_text | True |
| K3-ldnmom-01 | K3-004 | other (evidence_against) | 2002 to 2013 (year) | fetched_full_text | True |
| K3-ldnmom-01 | K3-018 | other (evidence_against) | 2010-01-01 to 2013-12-31 (day) | fetched_full_text | True |
| K3-mehedge-01 | K3-001 | supporting (mechanism) | 2004-04-28 to 2012-12-31 (day) | fetched_full_text | True |
| K3-mehedge-01 | R-K3-014 | other (context (FX BTIC routing)) | unknown (no data sample: documentation) | fetched_full_text | n/a (no passage) |
| K3-mehedge-01 | K3-002 | other (parameter (fixing window)) | 2006-01-02 to 2016-06-30 (day) | fetched_full_text | True |
| K3-ecbfix-01 | K3-016 | supporting (mechanism) | 1999-01 to 2018-12 (month) | fetched_full_text | True |
| K3-ecbfix-01 | K3-023 | supporting (corroboration) | 1997-01 to 2007-06 (month) | fetched_full_text | True |
| K3-ecbfix-01 | K3-024 | supporting (corroboration) | 1993-01 to 2005-08 (month) | fetched_full_text | True |
| K3-ecbfix-01 | K3-025 | supporting (corroboration) | 1977 to 1991 (year) | abstract_only | True |
| K3-ecbfix-01 | K3-004 | supporting (corroboration) | 2002 to 2013 (year) | fetched_full_text | True |
| K3-ecbfix-01 | K3-hdr-ECB | other (event_set (calendar)) | unknown (no data sample: documentation) | fetched_full_text | n/a (no passage) |
| K3-tkypre-01 | K3-022 | supporting (mechanism) | 1999-01 to 2013-12 (month) | fetched_full_text | True |
| K3-tkypre-01 | K3-005 | supporting (mechanism / parameter) | 2018 to 2020 (year) | fetched_full_text | True |
| K3-tkypre-01 | K3-016 | other (evidence_against) | 1999-01 to 2018-12 (month) | fetched_full_text | True |
| K3-tkypost-01 | K3-016 | supporting (mechanism) | 1999-01 to 2018-12 (month) | fetched_full_text | True |
| K3-tkypost-01 | K3-005 | supporting (corroboration) | 2018 to 2020 (year) | fetched_full_text | True |
| K3-tkypost-01 | K3-022 | other (evidence_against) | 1999-01 to 2013-12 (month) | fetched_full_text | True |
| K4-cp1-01 | D1-A10 | supporting (port_chain: D6 row CP1 names D.1 A10) | 1974-12 to 2020-05 (month) | fetched_full_text | True |
| K4-cp1-01 | D1-A28 | supporting (port_chain: D6 row CP1 names D.1 A28) | 1993 to 2013 (year) | abstract_only | True |
| K4-cp1-01 | K4-037 | other (covered_by_port) | 2006 to 2018 (year) | abstract_only | True |
| K4-cp1-01 | K5-028 | other (same_family) | 2009-01-01 to 2020-03-31 (day) | fetched_full_text | True |
| K4-cp2-01 | D1-B5 | supporting (port_chain_indirect: D6 CP2 -> MES B-H1 module (hold 75 from 'Mesfin 2026, Table 4') and D) | 2021-12 to 2025-08 (month) | fetched_full_text | True |
| K4-cp2-01 | D1-B2 | supporting (port_chain_indirect: B-H1 module rationale 'Fett & McPhail 2017' and D.1 hypothesis source) | 2014 to 2016 (year) | fetched_full_text | True |
| K4-cp2-01 | D1-B3 | supporting (port_chain_indirect: B-H1 module rationale 'Kirilenko et al. 2014/2017' and D.1 hypothesis) | 2010-05-03 to 2010-05-06 (day) | fetched_full_text | True |
| K4-cp2-01 | D1-B4 | other (covered_by_port (as K4-013)) | 1983-03-30 to 2011-01-26 (day) | fetched_full_text | True |
| K4-cp2-01 | D1-B2 | other (background (as K4-043)) | 2014 to 2016 (year) | fetched_full_text | True |
| K4-cp2-01 | K4-050 | other (blocked, title only) | 2010 to 2026 (year) | abstract_only | True |
| K4-cp3-01 | D1f-Crabel1990 | supporting (port_chain_indirect: D6 CP3 -> MES H6 -> confirmation list 2.1 A3 'Sources: Crabel ... as ) | unknown | not_found | n/a (no passage) |
| K4-cp3-01 | D1-B4 | supporting (port_chain_indirect: the D.1 family B note carrying Crabel (Holmberg et al. credit Crabel ) | 1983-03-30 to 2011-01-26 (day) | fetched_full_text | True |
| K4-cp3-01 | D1-D11 | supporting (port_chain_indirect: the D.1 family D note on narrow-range compression (hypothesis H3 sour) | unknown | fetched_full_text | n/a (no passage) |
| K4-cp3-01 | K5-028 | other (same_family) | 2009-01-01 to 2020-03-31 (day) | fetched_full_text | True |
| K4-ngpre-01 | K4-001 | supporting (mechanism (also evidence against after 2011, same source)) | 2003-03 to 2018-12 (month) | fetched_full_text | True |
| K5-cp1-01 | D1-A10 | supporting (port_chain: D6 row CP1 names D.1 A10) | 1974-12 to 2020-05 (month) | fetched_full_text | True |
| K5-cp1-01 | D1-A28 | supporting (port_chain: D6 row CP1 names D.1 A28) | 1993 to 2013 (year) | abstract_only | True |
| K5-cp1-01 | K5-028 | other (covered_by_port) | 2009-01-01 to 2020-03-31 (day) | fetched_full_text | True |
| K5-cp1-01 | R-Rosa2022 | other (same_family (as R-K5-018)) | unknown | abstract_only | n/a (no passage) |
| K5-cp2-01 | D1-B5 | supporting (port_chain_indirect: D6 CP2 -> MES B-H1 module (hold 75 from 'Mesfin 2026, Table 4') and D) | 2021-12 to 2025-08 (month) | fetched_full_text | True |
| K5-cp2-01 | D1-B2 | supporting (port_chain_indirect: B-H1 module rationale 'Fett & McPhail 2017' and D.1 hypothesis source) | 2014 to 2016 (year) | fetched_full_text | True |
| K5-cp2-01 | D1-B3 | supporting (port_chain_indirect: B-H1 module rationale 'Kirilenko et al. 2014/2017' and D.1 hypothesis) | 2010-05-03 to 2010-05-06 (day) | fetched_full_text | True |
| K5-cp2-01 | K5-008 | other (not_this_port) | 2020-01 to 2021-09 (month) | abstract_only | True |
| K5-cp3-01 | D1f-Crabel1990 | supporting (port_chain_indirect: D6 CP3 -> MES H6 -> confirmation list 2.1 A3 'Sources: Crabel ... as ) | unknown | not_found | n/a (no passage) |
| K5-cp3-01 | D1-B4 | supporting (port_chain_indirect: the D.1 family B note carrying Crabel (Holmberg et al. credit Crabel ) | 1983-03-30 to 2011-01-26 (day) | fetched_full_text | True |
| K5-cp3-01 | D1-D11 | supporting (port_chain_indirect: the D.1 family D note on narrow-range compression (hypothesis H3 sour) | unknown | fetched_full_text | n/a (no passage) |
| K5-cp3-01 | K5-028 | other (not_evidence) | 2009-01-01 to 2020-03-31 (day) | fetched_full_text | True |
| K5-preauc-01 | K5-002 | supporting (mechanism) | unknown | abstract_only | n/a (no passage) |
| K5-preauc-01 | K5-019 | other (context (COMEX open time)) | 2006-11-24 to 2012-12-31 (day) | fetched_full_text | True |
| K5-preauc-01 | K5-020 | other (context (COMEX open time)) | 2008-01 to 2016-04 (month) | fetched_full_text | True |
| K5-preauc-01 | K5-012 | other (microstructure context / parameter (not evidence for or against)) | 2012-02-14 to 2015-04-30 (day) | fetched_full_text | True |
| K5-pmfix-01 | K5-001 | supporting (mechanism (seed)) | 2007-01-01 to 2012-12-31 (day) | fetched_full_text | True |
| K5-pmfix-01 | K5-012 | supporting (for (former fix period) and against (post-reform)) | 2012-02-14 to 2015-04-30 (day) | fetched_full_text | True |
| K5-pmfix-01 | K5-006 | supporting (for (volatility after the change) and against (raw)) | 2008-01-01 to 2018-06-27 (day) | fetched_full_text | True |
| K5-pmfix-01 | K5-013 | other (evidence_against) | unknown | abstract_only | n/a (no passage) |
| K6-cp1-01 | D1-A10 | supporting (port_chain: D6 row CP1 names D.1 A10) | 1974-12 to 2020-05 (month) | fetched_full_text | True |
| K6-cp1-01 | D1-A28 | supporting (port_chain: D6 row CP1 names D.1 A28) | 1993 to 2013 (year) | abstract_only | True |
| K6-cp1-01 | R-Rosa2022 | other (not_a_K6_product (as R-K6-006)) | unknown | abstract_only | n/a (no passage) |
| K6-cp1-01 | R-K6-032 | other (not_a_K6_product) | 2010-01 to 2021-11 (month) | abstract_only | True |
| K6-cp2-01 | D1-B5 | supporting (port_chain_indirect: D6 CP2 -> MES B-H1 module (hold 75 from 'Mesfin 2026, Table 4') and D) | 2021-12 to 2025-08 (month) | fetched_full_text | True |
| K6-cp2-01 | D1-B2 | supporting (port_chain_indirect: B-H1 module rationale 'Fett & McPhail 2017' and D.1 hypothesis source) | 2014 to 2016 (year) | fetched_full_text | True |
| K6-cp2-01 | D1-B3 | supporting (port_chain_indirect: B-H1 module rationale 'Kirilenko et al. 2014/2017' and D.1 hypothesis) | 2010-05-03 to 2010-05-06 (day) | fetched_full_text | True |
| K6-cp3-01 | D1f-Crabel1990 | supporting (port_chain_indirect: D6 CP3 -> MES H6 -> confirmation list 2.1 A3 'Sources: Crabel ... as ) | unknown | not_found | n/a (no passage) |
| K6-cp3-01 | D1-B4 | supporting (port_chain_indirect: the D.1 family B note carrying Crabel (Holmberg et al. credit Crabel ) | 1983-03-30 to 2011-01-26 (day) | fetched_full_text | True |
| K6-cp3-01 | D1-D11 | supporting (port_chain_indirect: the D.1 family D note on narrow-range compression (hypothesis H3 sour) | unknown | fetched_full_text | n/a (no passage) |
| K6-crushgap-01 | K6-001 | supporting (mechanism) | 1978-02-01 to 1991-07-31 (day) | fetched_full_text | True |
| K6-crushgap-01 | K6-026 | supporting (why it should survive (also evidence against, P-K6-026-e)) | 2015 to 2015 (year) | fetched_full_text | True |
| K6-crushgap-01 | K6-008 | supporting (general support (listed under evidence limits)) | 1985-01 to 1995-02 (month) | abstract_only | True |
| K6-crushgap-01 | K6-044 | supporting (general support (listed under evidence limits)) | unknown | abstract_only | n/a (no passage) |
| K6-crushgap-01 | K6-050 | other (parameter (crush weights)) | unknown (no data sample: documentation) | fetched_full_text | n/a (no passage) |
| K6-limitcont-01 | K6-002 | supporting (mechanism) | 1991-01-07 to 2016-05-23 (day) | fetched_full_text | True |
| K6-limitcont-01 | K6-003 | supporting (mechanism (abstract only)) | unknown | abstract_only | n/a (no passage) |
| K6-limitcont-01 | K6-035 | other (evidence_against) | 2014 to 2019 (year) | abstract_only | True |
| K6-limitcont-01 | K6-048 | other (context (limit resets)) | unknown (no data sample: documentation) | fetched_full_text | n/a (no passage) |
| K6-limitcont-01 | K6-018 | other (frequency guide) | 1985 to 2018 (year) | fetched_full_text | True |
| K6-limitcont-01 | K6-023 | other (parameter (entry time)) | 2011 to 2015 (year) | fetched_full_text | True |
| K6-wasdepost-01 | K6-037 | supporting (mechanism) | 1999 to 2017 (year) | fetched_full_text | True |
| K6-wasdepost-01 | K6-028 | supporting (mechanism (abstract)) | 2013 to 2020 (year) | abstract_only | True |
| K6-wasdepost-01 | K6-011 | other (evidence_against) | 2009 to 2019 (year) | fetched_full_text | True |
| K6-wasdepost-01 | K6-015 | other (evidence_against (also parameter P-K6-015-b)) | 2009-07 to 2012-05 (month) | abstract_only | True |
| K6-wasdepost-01 | K6-014 | other (evidence_against (also parameter P-K6-014-a)) | 2010-06 to 2014-05 (month) | fetched_full_text | True |
| K7-cp1-01 | D1-A10 | supporting (port_chain: D6 row CP1 names D.1 A10) | 1974-12 to 2020-05 (month) | fetched_full_text | True |
| K7-cp1-01 | D1-A28 | supporting (port_chain: D6 row CP1 names D.1 A28) | 1993 to 2013 (year) | abstract_only | True |
| K7-cp1-01 | K7-011 | other (covered_by_port) | 2013-01-01 to 2020-12-31 (day) | fetched_full_text | True |
| K7-cp1-01 | K7-018 | other (same_family) | 2013-03-03 to 2020-05-31 (day) | abstract_only | True |
| K7-cp2-01 | D1-B5 | supporting (port_chain_indirect: D6 CP2 -> MES B-H1 module (hold 75 from 'Mesfin 2026, Table 4') and D) | 2021-12 to 2025-08 (month) | fetched_full_text | True |
| K7-cp2-01 | D1-B2 | supporting (port_chain_indirect: B-H1 module rationale 'Fett & McPhail 2017' and D.1 hypothesis source) | 2014 to 2016 (year) | fetched_full_text | True |
| K7-cp2-01 | D1-B3 | supporting (port_chain_indirect: B-H1 module rationale 'Kirilenko et al. 2014/2017' and D.1 hypothesis) | 2010-05-03 to 2010-05-06 (day) | fetched_full_text | True |
| K7-cp2-01 | K7-022 | other (covered_by_port (negative prior)) | 2012 to 2022 (year) | fetched_full_text | True |
| K7-cp2-01 | K4-050 | other (not_crypto (as R-K7-053)) | 2010 to 2026 (year) | abstract_only | True |
| K7-cp3-01 | D1f-Crabel1990 | supporting (port_chain_indirect: D6 CP3 -> MES H6 -> confirmation list 2.1 A3 'Sources: Crabel ... as ) | unknown | not_found | n/a (no passage) |
| K7-cp3-01 | D1-B4 | supporting (port_chain_indirect: the D.1 family B note carrying Crabel (Holmberg et al. credit Crabel ) | 1983-03-30 to 2011-01-26 (day) | fetched_full_text | True |
| K7-cp3-01 | D1-D11 | supporting (port_chain_indirect: the D.1 family D note on narrow-range compression (hypothesis H3 sour) | unknown | fetched_full_text | n/a (no passage) |
| K7-cp3-01 | K7-040 | other (not_covered) | 2015-10-08 to 2024-10-15 (day) | fetched_full_text | True |
| K7-cp3-01 | K7-041 | other (not_covered) | 2018-01 to 2025-06 (month) | fetched_full_text | True |
| K7-rev2h-01 | K7-012 | supporting (mechanism) | 2015-03-01 to 2018-06-27 (day) | fetched_full_text | True |
| K7-rev2h-01 | K7-002 | supporting (transfer to MBT (reasoned)) | 2019-04-01 to 2020-01-31 (day) | fetched_full_text | True |
| K7-rev2h-01 | K7-025 | supporting (transfer to MBT (reasoned)) | 2024-03-05 to 2024-09-06 (day) | fetched_full_text | True |
| K7-rev2h-01 | K7-042 | other (conflicting_evidence) | 2018 to 2025 (year) | fetched_full_text | True |
| K7-rev2h-01 | K7-018 | other (conflicting_evidence) | 2013-03-03 to 2020-05-31 (day) | abstract_only | True |
| K7-rev2h-01 | K7-011 | other (conflicting_evidence) | 2013-01-01 to 2020-12-31 (day) | fetched_full_text | True |
| K7-rev2h-01 | K7-022 | other (conflicting_evidence) | 2012 to 2022 (year) | fetched_full_text | True |
| K8-flight-01 | K8-003 | supporting (mechanism) | 2007 to 2018 (year) | abstract_only | True |
| K8-oilcad-01 | K8-006 | supporting (mechanism) | 2005-01-03 to 2009-12-31 (day) | fetched_full_text | True |
| K8-oilcad-01 | K8-001 | supporting (direction) | 2003-10 to 2017-10 (month) | fetched_full_text | True |

## Per-source table (deduplicated)

| Source | Title (authors, year) | Window | Data | Passage (verbatim) | Location | Status | Fetched via (PDT) | Check |
|---|---|---|---|---|---|---|---|---|
| D1-A10 | Hedging Demand and Market Intraday Momentum (Baltussen, Da, Lammers, Martens, 2021) | 1974-12 to 2020-05 (month) | one-minute intraday returns (open, close, volume) on over 60 futures: equity index (incl. S&P 500 E-mini, Nasdaq 100, Dow, Russell 2000), government bond, commodity and currency futures | "Our sample period covers almost 45 years from December 1974 to May 2020." | Introduction (pdftotext page 2) | fetched_full_text | https://academicweb.nd.edu/~zda/intramom.pdf (2026-09-25 02:42:09 PDT) | True |
| D1-A28 | Market Intraday Momentum (Gao, Han, Li, Zhou, 2018) | 1993 to 2013 (year) | high-frequency S&P 500 ETF (SPY) data; also ten other actively traded ETFs | "[quote removed: 20 words]" | Abstract (JFE 2018, via IDEAS/RePEc) | abstract_only | https://ideas.repec.org/a/eee/jfinec/v129y2018i2p394-414.html (2026-09-25 02:53:03 PDT) | True |
| D1-B2 | Stop Orders in Select Futures Markets (CFTC OCE Staff Paper 2017-009) (Fett, McPhail, 2017) | 2014 to 2016 (year) | CME trade and order audit trail for select futures (E-mini S&P 500, WTI crude oil, 10-year T-note), transaction level; order-book metrics on sampled dates | "[quote removed: 49 words]" | Section 3, Data Overview (pdftotext page 4) | fetched_full_text | https://www.cftc.gov/sites/default/files/Stoploss_final_ada.pdf (2026-09-25 02:42:11 PDT) | True |
| D1-B3 | The Flash Crash: The Impact of High Frequency Trading on an Electronic Market (Kirilenko, Kyle, Samadi, Tuzun, 2017) | 2010-05-03 to 2010-05-06 (day) | CME audit trail data, E-mini S&P 500 futures, trade level, four days | "[quote removed: 24 words]" | Introduction (pdftotext page 3) | fetched_full_text | https://www.cftc.gov/sites/default/files/idc/groups/public/@economicanalysis/documents/file/oce_flashcrash0314.pdf (2026-09-25 02:42:11 PDT) | True |
| D1-B4 | Assessing the profitability of intraday opening range breakout strategies (Holmberg, Lönnbark, Lundström, 2013) | 1983-03-30 to 2011-01-26 (day) | daily open, high, low, close of U.S. (WTI) crude oil futures, Commodity Systems Inc., rolled near-by series | [quote removed: 32 words] | Section 3, Application (pdftotext page 6) | fetched_full_text | http://www.econ.umu.se/ueslpnr/ues845.pdf (2026-09-25 02:42:12 PDT) | True |
| D1-B5 | Structural Limits of OHLCV-Based Intraday Momentum Signals in MNQ Futures: A Systematic Falsification Study (Mesfin, 2026) | 2021-12 to 2025-08 (month) | five-minute OHLCV bars, MNQ continuous front-month futures, RTH only (secondary: MGC) | [quote removed: 25 words] | Section 2.1, Data (pdftotext page 2) | fetched_full_text | https://arxiv.org/pdf/2605.04004 (2026-09-25 02:42:13 PDT) | True |
| D1-D11 | Narrow Range Breakouts: Why Volatility Compression Leads to Expansion (Bookmap blog) (Bookmap, 2026) | unknown | practitioner blog post (dated March 18, 2026), narrative on narrow-range breakouts | "" | whole page | fetched_full_text | https://bookmap.com/blog/narrow-range-breakouts-why-volatility-compression-leads-to-expansion (2026-09-25 02:42:13 PDT) | None |
| D1f-Crabel1990 | Day Trading with Short Term Price Patterns and Opening Range Breakout (Crabel, 1990) | unknown | book: Crabel, T. (1990), Day Trading with Short Term Price Patterns and Opening Range Breakout, Traders Press | "" | none | not_found | None (None) | None |
| K1-002 | Optimal and Non-Optimal MACD Parameter Values and Their Ranges for Stock-Index Futures: A Comparative Study of Nikkei, Dow Jones, and Nasdaq (Kang, 2023) | 2011-01-03 to 2021-12-31 (day) | daily closing values of Nikkei 225 futures (JPX), Dow Jones and Nasdaq futures (Investing.com) | "[quote removed: 27 words]" | Data section | fetched_full_text | https://web.archive.org/web/2024/https://www.mdpi.com/1911-8074/16/12/508 (2026-09-25 02:42:45 PDT) | True |
| K2-003 | Treasury Trading at the Close (Liberty Street Economics (NY Fed), 2026) | 2016-01 to 2025-12 (month) | BrokerTec interdealer trading volume in on-the-run Treasury notes and bonds, 10-minute windows around 3 and 4 p.m., monthly averages | "for each month from January 2016 to December 2025" | chart note, first chart | fetched_full_text | https://libertystreeteconomics.newyorkfed.org/2026/09/treasury-trading-at-the-close/ (2026-09-25 02:42:15 PDT) | True |
| K2-005 | Basics of US Treasury Futures Roll Microstructure (Quantitative Brokers, 2026) | 2009-03 to 2011-06 (month) | CME Treasury futures calendar-spread posted size, volume and trades around roll periods (company blog) | "[quote removed: 31 words] | Figure 1 text; volume-forecast paragraph | fetched_full_text | https://www.quantitativebrokers.com/blog/basics-of-us-treasury-futures-roll-microstructure (2026-09-25 02:42:16 PDT) | True |
| K2-007 | Price Drift before U.S. Macroeconomic News: Private Information about Public Announcements? (Kurov, Sancetta, Strasser, Wolfe, 2019) | 2008-01-01 to 2014-03-31 (day) | second-by-second transaction data, nearby E-mini S&P 500 and 10-year T-note futures (Genesis Financial Technologies); robustness: E-mini Dow, 30-year bond | "[quote removed: 19 words] | Section 2.2 (markets data) (pdftotext page 9) | fetched_full_text | https://www.skidmore.edu/economics/documents/KurovSancettaStrasserWolfe-2017PriceDriftBeforeUSMacro.pdf (2026-09-25 02:42:14 PDT) | True |
| K2-021 | Predictable End-of-Month Treasury Returns (Hartley, Schwarz, 2019) | 1990-01 to 2018 (month) | monthly end-of-month excess returns on Treasury coupon securities (zero-coupon curve); Treasury futures and swaps in Table 8 | "[quote removed: 24 words]" | Section 3 (data) and Introduction (pdftotext page 7, 3) | fetched_full_text | https://www.kristaschwarz.com/EOM.pdf (2026-09-25 02:42:15 PDT) | True |
| K3-001 | Equity hedging and exchange rates at the London 4pm fix (Melvin, M., Prins, J., 2015) | 2004-04-28 to 2012-12-31 (day) | 5-minute TWAPs from electronic FX brokerages (intraday returns); daily Datastream Total Market equity indices; NBFI flows | [quote removed: 23 words] | Data section (pdftotext page 8) | fetched_full_text | https://www.ecb.europa.eu/events/pdf/conferences/131216/Third_FX_Workshop_MELVIN_PRINS_Equity%20hedging%20and%20exchange%20rates%20Nov%202013.pdf (2026-09-25 02:42:26 PDT) | True |
| K3-002 | Did the Reform Fix the London Fix Problem? (Ito, T., Yamada, K., 2017) | 2006-01-02 to 2016-06-30 (day) | ICAP EBS Level 5 / Level 2 deals and quotes, eight currency pairs, around the London 4 p.m. fix | "[quote removed: 23 words]" | Section 2, data (pdftotext page 7) | fetched_full_text | https://www.nber.org/system/files/working_papers/w23327/w23327.pdf (2026-09-25 02:42:27 PDT) | True |
| K3-003 | Forex Trading and the WMR Fix (Evans, M.D.D., 2018) | 2004 to 2013 (year) | spot FX rates around the WMR 4 p.m. Fix, 21 currency pairs (retail-platform indicative quotes, daily Fixes) | [quote removed: 16 words] | Introduction (pdftotext page 8) | fetched_full_text | https://mpra.ub.uni-muenchen.de/81583/1/MPRA_paper_81583.pdf (2026-09-25 02:42:29 PDT) | True |
| K3-004 | The use of reference rates and their impact on the currency market (Economic Commentaries 8/2014) (Xu, H., Owre-Johnsen, M. (Norges Bank), 2014) | 2002 to 2013 (year) | Thomson Reuters Spot Matching intraday trades in 15-minute intervals, NOK and other currency crosses | "[quote removed: 28 words]" | Section 3/4 (data) (pdftotext page 4) | fetched_full_text | https://core.ac.uk/download/250072485.pdf (2026-09-25 02:42:31 PDT) | True |
| K3-005 | Forex Trading Strategy That Might Be Executed Due to the Popularity of the Gotobi Anomaly (unspecified (arXiv 2301.13204), 2023) | 2018 to 2020 (year) | USD/JPY rate (FX broker data), Gotobi vs non-Gotobi days, Tuesday-Friday business days | "by analyzing the recent historical data of the USD/JPY rate during 2018 to 2020" | Introduction and Section 2 (pdftotext page 1) | fetched_full_text | https://arxiv.org/pdf/2301.13204 (2026-09-25 02:42:33 PDT) | True |
| K3-010 | Intraday Momentum in Spot FX and Currency Futures: Signal Persistence, the JPY Amplification Mechanism, and the Cost Barrier to Retail Exploitability (Seeck, L., 2026) | 2012 to 2024 (year) | M5 Dukascopy spot FX CFD data (2012-2024) and M1 Databento 6J CME futures (2019-2024) | "[quote removed: 26 words]" | Abstract (Crossref record of SSRN 7008318) | abstract_only | https://api.crossref.org/works/10.2139/ssrn.7008318 (2026-09-25 02:55:27 PDT) | True |
| K3-016 | Foreign Exchange Fixings and Returns around the Clock (Krohn, I., Mueller, P., Whelan, P., 2024) | 1999-01 to 2018-12 (month) | TRTH indicative FX quotes and Reuters D5 matching data, G9 currencies, 5-minute returns around the clock; CME currency futures daily 2009-2018 | "[quote removed: 35 words]" | Section II (data); Table 8 note (pdftotext page 9, 37) | fetched_full_text | https://sites.insead.edu/facultyresearch/research/file.cfm?fid=66802 (2026-09-25 02:42:34 PDT) | True |
| K3-017 | Dealer Trading at the Fix (Osler, C.L., Turnbull, A., 2017) | 1996-02 to 2013-12 (month) | tick-by-tick Reuters Dealing interbank quotes, seven currencies vs USD, around the London 4 p.m. fix | [quote removed: 37 words] | Section A, Measuring Convexity (pdftotext page 30) | fetched_full_text | https://www.brandeis.edu/economics/RePEc/brd/doc/Brandeis_WP101R.pdf (2026-09-25 02:42:36 PDT) | True |
| K3-018 | The WMR Fix and its Impact on Currency Markets (Panagiotou, K., 2017) | 2010-01-01 to 2013-12-31 (day) | Reuters Dealing spot transactions GBP/USD, AUD/USD, NZD/USD; CME GBP, AUD, NZD futures (nearest maturity) from TRTH | [quote removed: 26 words] | Section 3, Data (pdftotext page 11) | fetched_full_text | https://www.norges-bank.no/contentassets/619c8b75e1ed4ba691e8ad6a006855e6/39-panagiotou---the-wmr-fix-and-its-impact-on-currency-markets-.pdf (2026-09-25 02:42:36 PDT) | True |
| K3-019 | Fixing the Fix? Assessing the Effectiveness of the 4pm Fix (FCA Occasional Paper 46) (Evans, M.D.D., O'Neill, P., Rime, D., Saakvitne, J., 2018) | 2010-10-28 to 2017-06-14 (day) | FCA transaction-reporting data with trader identities, AUDUSD, EURHUF, EURSEK, EURUSD, GBPUSD, around the 4 p.m. fix | [quote removed: 34 words] | Data section (pdftotext page 9) | fetched_full_text | https://www.fca.org.uk/publication/occasional-papers/occasional-paper-46.pdf (2026-09-25 02:42:37 PDT) | True |
| K3-020 | [quote removed: 21 words] (and its companion: [quote removed: 16 words] (unspecified (Pacific-Basin Finance Journal), 2024) | 2015-02-15 to 2023-12-31 (day) | Refinitiv high-frequency FX order-book data around the WM/R 4 p.m. benchmark window (pre-registered report, Stage 1 and Stage 2) | "[quote removed: 42 words]" | Stage 1 report, data section (pdftotext page 5) | fetched_full_text | https://iris.unitn.it/bitstream/11572/404030/2/1-s2.0-S0927538X24000623-main.pdf (2026-09-25 02:42:37 PDT) | True |
| K3-021 | Foreign Exchange Market Microstructure and the WM/Reuters 4pm Fix (Michelberger, P.S., Witte, J.H., 2016) | 2008-01 to 2014-03 (month) | Bloomberg spot rates, 12 currency pairs, minute data around the WM/Reuters 4 p.m. fix | "01/2010-03/2014: EURUSD, EURJPY, EURGBP, EURCHF, GBPCHF, USDJPY, USDGBP, USDCHF 01/2008-03/2014: EURSEK, AUDUSD, USDMXN, USDSGD" | Section 3, Data (pdftotext page 6) | fetched_full_text | https://arxiv.org/pdf/1501.07778 (2026-09-25 02:42:40 PDT) | True |
| K3-022 | Puzzles in the Forex Tokyo Fixing: Order Imbalances and Biased Pricing by Banks (Ito, T., Yamada, M., 2016) | 1999-01 to 2013-12 (month) | EBS Level 5 (2006-2013, eight pairs) and Level 2 (1999-2005, USD-JPY) data; WM/R and Japanese bank fixing rates | "[quote removed: 20 words]" | Section 2, data list (pdftotext page 13, 13) | fetched_full_text | https://www.nber.org/system/files/working_papers/w22820/w22820.pdf (2026-09-25 02:42:40 PDT) | True |
| K3-023 | Intraday Patterns in FX Returns and Order Flow (Breedon, F., Ranaldo, A., 2013) | 1997-01 to 2007-06 (month) | EBS transactions and order flow, major currency pairs, intraday | [quote removed: 27 words]" | Section 2.1, Data (pdftotext page 6) | fetched_full_text | https://www.snb.ch/public/asset/en/www-snb-ch/publications/research/working-papers/2011/working_paper_2011_04/publications0_en/working_paper_2011_04.n.pdf (2026-09-25 02:42:42 PDT) | True |
| K3-024 | Segmentation and Time-of-Day Patterns in Foreign Exchange Markets (Ranaldo, A., 2009) | 1993-01 to 2005-08 (month) | spot exchange rates (hourly) CHF/USD, DEM/USD, EUR/USD, JPY/EUR, [quote removed: 38 words] | Section 2.1, Data (pdftotext page 7) | fetched_full_text | https://www.snb.ch/public/asset/en/www-snb-ch/publications/research/working-papers/2007/working_paper_2007_03/publications0_en/working_paper_2007_03.n.pdf (2026-09-25 02:42:44 PDT) | True |
| K3-025 | Seasonalities and intraday return patterns in the foreign currency futures market (Cornett, M.M., Schwarz, T.V., Szakmary, A.C., 1995) | 1977 to 1991 (year) | hourly IMM currency futures (DM, GBP, CHF, JPY, CAD) during US trading hours | [quote removed: 24 words] | K3-023 (Breedon and Ranaldo, SNB WP 2011-04), Introduction: a secondary description, not the source's own text (pdftotext page 5) | abstract_only (secondary) | https://www.snb.ch/public/asset/en/www-snb-ch/publications/research/working-papers/2011/working_paper_2011_04/publications0_en/working_paper_2011_04.n.pdf (2026-09-25 02:42:42 PDT) | True |
| K3-040 | Overnight-Intraday Reversal Everywhere (Kosowski, R., Liu, ?, Liu, ?, Wang, ?, 2023) | unknown | overnight-intraday reversal across asset classes (title only) | "" | none | not_found | https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2730304 (2026-09-25 03:00:51 PDT) | None |
| K3-hdr-ECB | Euro foreign exchange reference rates (ECB web page) (European Central Bank, None) | unknown (no data sample: documentation) | ECB euro reference rates page (calendar and procedure metadata); no empirical sample | "" | whole page | fetched_full_text | https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html (2026-09-25 02:58:39 PDT) | None |
| K4-001 | The Natural Gas Announcement Day Puzzle (Prokopczuk, Wese Simen, Wichmann, 2021) | 2003-03 to 2018-12 (month) | daily Bloomberg price, volume and open interest of 499 NYMEX Henry Hub natural gas futures (NG), rolled; 5-minute TRTH data for the intraday decomposition | [quote removed: 29 words]" | Section II, Data & Variables (pdftotext page 6) | fetched_full_text | https://centaur.reading.ac.uk/90003/1/NG_paper_final_round.pdf (2026-09-25 02:42:57 PDT) | True |
| K4-037 | Intraday momentum and return predictability: Evidence from the crude oil market (Wen, Gong, Ma, Xu, 2020) | 2006 to 2018 (year) | high-frequency United States Oil Fund (USO) ETF data | [quote removed: 21 words] | Abstract (SSRN, Wayback copy) | abstract_only | http://web.archive.org/web/20250507014439/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3553682 (2026-09-25 02:53:44 PDT) | True |
| K4-050 | Opening-Range Breakout Does Not Survive Trading Costs: A Pre-Registered 225-Cell Study on Sixteen Years of Futures Data (blocked: title only) (Fetna, M., 2026) | 2010 to 2026 (year) | one-minute data, nine liquid U.S. futures (equity indices, metals, energy) | "[quote removed: 17 words]" | Abstract (Crossref record of SSRN 7428398) | abstract_only | https://api.crossref.org/works/10.2139/ssrn.7428398 (2026-09-25 02:55:28 PDT) | True |
| K5-001 | Fixing a Leaky Fixing: Short-Term Market Reactions to the London PM Gold Price Fixing (Caminschi, Heaney, 2014) | 2007-01-01 to 2012-12-31 (day) | TRTH COMEX gold futures (GC) and GLD trades around the London PM gold fixing | "The full period (Sf) covers 1 January 2007 to 31 December 2012." | Section 3 (data), sample periods (pdftotext page 9) | fetched_full_text | https://web.archive.org/web/2024id_/https://research-repository.uwa.edu.au/files/4725264/A0205_use_this.pdf (2026-09-25 02:53:40 PDT) | True |
| K5-002 | Did the New Fix, Fix the Fix? An Intraday Exploration of the Precious Metal Fixing (Nilsson, L., 2015) | unknown | intraday precious metals futures around the London fixings (gold, silver, palladium, platinum) | "" | Abstract (SSRN, Wayback copy) | abstract_only | https://web.archive.org/web/2026/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2657767 (2026-09-25 02:54:10 PDT) | None |
| K5-006 | Fixing the Fix for Silver and Gold (Crain, Hoelscher, Jones, 2020) | 2008-01-01 to 2018-06-27 (day) | daily prices, open interest and volume of CME Globex silver and gold futures (Commodity Systems Inc.), nearby rolled | [quote removed: 41 words] | Data section (pdftotext page 7) | fetched_full_text | http://www.acrn-journals.eu/resources/jofrp09m.pdf (2026-09-25 02:43:03 PDT) | True |
| K5-008 | Intraday Trading of Precious Metals Futures Using Algorithmic Systems (Cohen, G., 2022) | 2020-01 to 2021-09 (month) | minute-by-minute price data, five precious metals futures (gold, silver, copper, platinum, palladium) | "[quote removed: 31 words]" | Section snippet 'Data and methodologies' (ScienceDirect preview) | abstract_only | https://www.sciencedirect.com/science/article/pii/S0960077921010304 (2026-09-25 02:58:02 PDT) | True |
| K5-012 | Transparency in Commodities Markets (EFMA 2017 working paper) (Aspris, Foley, Gratton, O'Neill, 2017) | 2012-02-14 to 2015-04-30 (day) | TRTH one-minute data, precious metals futures and ETFs around the London fixes | [quote removed: 35 words]" | Data section (pdftotext page 6) | fetched_full_text | http://efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2017-Athens/papers/EFMA2017_0580_fullpaper.pdf (2026-09-25 02:43:05 PDT) | True |
| K5-013 | Benchmarks in the spotlight: The impact on exchange traded markets (Aspris, Foley, O'Neill, 2020) | unknown | exchange-listed precious metals products around the Fix reforms | "" | Abstract (IDEAS/RePEc; OpenAlex) | abstract_only | https://api.openalex.org/works/doi:10.1002/fut.22120 (2026-09-25 02:56:21 PDT) | None |
| K5-019 | Examining the impact of macroeconomic announcements on gold futures in a VAR-GARCH framework (Smales, 2015) | 2006-11-24 to 2012-12-31 (day) | TRTH transaction-level data, COMEX gold futures, nearest contract | "[quote removed: 36 words]" | Section 2, Data (pdftotext page 3) | fetched_full_text | https://web.archive.org/web/2023id_/https://espace.curtin.edu.au/bitstream/20.500.11937/28039/2/227202.pdf (2026-09-25 02:43:07 PDT) | True |
| K5-020 | Night trading and market quality: Evidence from Chinese and US precious metal futures markets (Jiang, Kellard, Liu, 2020) | 2008-01 to 2016-04 (month) | Chinese (SHFE) and US (COMEX) gold and silver futures, intraday market quality measures | [quote removed: 26 words] | Introduction (pdftotext page 2) | fetched_full_text | https://repository.essex.ac.uk/27740/1/fut.22147.pdf (2026-09-25 02:43:11 PDT) | True |
| K5-028 | Gold and oil prices: abnormal returns, momentum and contrarian effects (panel source) (Caporale, Plastun, 2021) | 2009-01-01 to 2020-03-31 (day) | daily and hourly gold and oil prices, MetaQuotes Software Corp. (broker data), GMT+3 | [quote removed: 19 words] | Methodology section | fetched_full_text | https://web.archive.org/web/2023/https://link.springer.com/article/10.1007/s11408-021-00380-w (2026-09-25 02:53:57 PDT) | True |
| K6-001 | Putting on the crush: Day trading the soybean complex spread (Rechner, Poitras, 1993) | 1978-02-01 to 1991-07-31 (day) | daily open and close of CBOT soybean, meal and oil futures (Commodity Systems Inc.), March/August/December contracts, GPM series | [quote removed: 26 words] | Data section (pdftotext page 4) | fetched_full_text | https://www.sfu.ca/~poitras/soy.pdf (2026-09-25 02:44:13 PDT) | True |
| K6-002 | On commodity price limits (Janardanan, Qiao, Rouwenhorst, 2019) | 1991-01-07 to 2016-05-23 (day) | daily opening and closing futures prices (Bloomberg), nine commodities with price limits incl. corn, soybeans, meal, oil, wheat, live cattle, lean hogs | "Our sample is from 01/07/1991 to 05/23/2016." | Section 2.3 (pdftotext page 8) | fetched_full_text | https://www.ou.edu/content/dam/price/Finance/energyfinanceconference/papers/Janardanan-et-al-Limits%20Paper.pdf (2026-09-25 02:44:13 PDT) | True |
| K6-003 | [quote removed: 16 words] | unknown | futures price changes and volatility on the day after limit-lock days (contracts unnamed in the abstract) | "" | Abstract (IDEAS/RePEc) | abstract_only | https://ideas.repec.org/a/wly/jfutmk/v20y2000i5p445-466.html (2026-09-25 02:44:14 PDT) | None |
| K6-008 | The soybean crush spread: Empirical evidence and trading strategies (Simon, 1999) | 1985-01 to 1995-02 (month) | soybean crush spread (CBOT soybean, meal, oil futures) | [quote removed: 22 words] | Abstract (IDEAS/RePEc) | abstract_only | https://ideas.repec.org/a/wly/jfutmk/v19y1999i3p271-289.html (2026-09-25 02:44:15 PDT) | True |
| K6-011 | Market Reaction to USDA's August Corn Crop Reports (farmdoc daily) (farmdoc daily (author per page), 2019) | 2009 to 2019 (year) | December corn futures price paths around August USDA crop reports (figures) | [quote removed: 21 words] | figure description paragraph | fetched_full_text | https://farmdocdaily.illinois.edu/2019/10/market-reaction-to-usda-august-corn-crop-reports.html (2026-09-25 02:44:15 PDT) | True |
| K6-014 | Intraday Market Effects in Electronic Soybean Futures Market during Non-Trading and Trading Hour Announcements (Joseph, Garcia, 2016) | 2010-06 to 2014-05 (month) | CME Globex time-and-sales, electronic soybean futures, around USDA report releases | "The announcement data reflect WASDE, CP, GS, AC, and PP reports from June 2010-May 2014." | USDA Reports and Price Data (pdftotext page 5) | fetched_full_text | https://web.archive.org/web/20241117204227/https://ageconsearch.umn.edu/record/235772/files/AAEA2016_USDA%20Report%20Effects.pdf (2026-09-25 02:44:16 PDT) | True |
| K6-015 | Gone in Ten Minutes: Intraday Evidence of Announcement Effects in the Electronic Corn Futures Market (Lehecka, Wang, Garcia, 2014) | 2009-07 to 2012-05 (month) | intraday CBOT electronic corn futures prices and volume around [quote removed: 26 words] | Abstract (Crossref) | abstract_only | https://api.crossref.org/works/10.1093/aepp/ppu010 (2026-09-25 02:55:25 PDT) | True |
| K6-018 | When does USDA information have the most impact on crop and livestock markets? (Isengildina-Massa, Cao, Karali, Irwin, 2021) | 1985 to 2018 (year) | daily futures returns, corn, soybeans, wheat, cotton, live cattle, lean hogs, around USDA reports | [quote removed: 18 words] | Abstract (pdftotext page 11) | fetched_full_text | https://vtechworks.lib.vt.edu/bitstreams/25def527-0597-478a-821f-c18b709cfdc7/download (2026-09-25 02:44:18 PDT) | True |
| K6-023 | Microstructure Noise and Realized Variance in the Live Cattle Futures Market (Couleau, Serra, Garcia, 2019) | 2011 to 2015 (year) | high-frequency live cattle futures transactions and quotes | "implications for realized volatility of returns in live cattle futures markets from 2011 to 2015." | Abstract (pdftotext page 4) | fetched_full_text | https://web.archive.org/web/20240828232526/https://ageconsearch.umn.edu/record/285873/files/Couleau_Serra_Garcia_NCCC-134_2017.pdf (2026-09-25 02:44:21 PDT) | True |
| K6-026 | Microstructure and high-frequency price discovery in the soybean complex (Zhou, Bagnarosa, Gohin, Pennings, 2023) | 2015 to 2015 (year) | CME market-by-order messages for soybean, soybean oil, soybean meal futures, 1-minute samples | [quote removed: 19 words] | Section 4 (data) (pdftotext page 8) | fetched_full_text | https://edepot.wur.nl/629433 (2026-09-25 02:44:28 PDT) | True |
| K6-028 | Do USDA Reports Align Trader Expectations? (Zhu, Adjemian, Bagnarosa, Gohin, 2026) | 2013 to 2020 (year) | high-frequency CME corn futures data [quote removed: 20 words] | Abstract (DataCite, AgEcon) | abstract_only | https://api.datacite.org/dois/10.22004/ag.econ.404355 (2026-09-25 02:55:29 PDT) | True |
| K6-035 | Are price limits cooling off agricultural futures markets? (He, Serra, 2022) | 2014 to 2019 (year) | intraday lean hog and live cattle futures and options data | "we use intraday futures and options data from 2014 to 2019" | Abstract (IDEAS/RePEc) | abstract_only | https://ideas.repec.org/a/wly/ajagec/v104y2022i5p1724-1746.html (2026-09-25 02:44:34 PDT) | True |
| K6-037 | [quote removed: 19 words] (Arnade, Hoffman, Effland, 2021) | 1999 to 2017 (year) | daily corn futures prices and USDA WASDE corn production forecasts, month-specific models | "Each of the 6 month-specific models consisted of daily data from 1999 to 2017." | Summary / Introduction (pdftotext page 7) | fetched_full_text | https://web.archive.org/web/20241127112920/https://ageconsearch.umn.edu/record/313488/files/The%20Impact%20of%20Public%20Information%20on%20Commodity%20Market%20Performance--The%20Response%20of%20Corn%20Futures%20to%20USDA%20Corn%20Production%20Forecasts.pdf (2026-09-25 02:53:30 PDT) | True |
| K6-044 | Soybean Crush Spread Arbitrage: Trading Strategies and Market Efficiency (Mitchell, 2007) | unknown | soybean crush spread arbitrage trading rules | "" | Abstract (Crossref) | abstract_only | https://api.crossref.org/works/10.2139/ssrn.987507 (2026-09-25 02:55:26 PDT) | None |
| K6-048 | Grain, Oilseed and Lumber Price Limit FAQ (CME Group, 2026) | unknown (no data sample: documentation) | CME product documentation (grain price-limit FAQ); no empirical sample | "" | whole page | fetched_full_text | https://web.archive.org/web/2026/https://www.cmegroup.com/articles/faqs/grain-oilseed-and-lumber-price-limit-faq.html (2026-09-25 02:44:57 PDT) | None |
| K6-050 | Soybean Crush Reference Guide (CME Group, 2026) | unknown (no data sample: documentation) | CME Soybean Crush Reference Guide (product documentation); no empirical sample | "" | whole document | fetched_full_text | https://web.archive.org/web/20260117183628/https://www.cmegroup.com/education/files/soybean-crush-reference-guide.pdf (2026-09-25 02:45:00 PDT) | None |
| K7-002 | Price discovery in Bitcoin: The impact of unregulated markets (Alexander, Heck, 2020) | 2019-04-01 to 2020-01-31 (day) | minute-by-minute transaction data, CME and Bakkt bitcoin futures and unregulated spot and derivatives venues | [quote removed: 26 words]" | Section 3 (data) | fetched_full_text | https://sussex.figshare.com/ndownloader/files/41093948 (2026-09-25 02:51:12 PDT) | True |
| K7-011 | Bitcoin intraday time series momentum (Shen, Urquhart, Wang, 2022) | 2013-01-01 to 2020-12-31 (day) | tick data from bitcoincharts.com for five USD exchanges (Bitfinex, Bitstamp, CEX.IO, Coinbase, Kraken), aggregated to 1-minute | [quote removed: 29 words]" | Section 2 (data) and Table 1 (pdftotext page 8, 32) | fetched_full_text | https://centaur.reading.ac.uk/100181/3/21Sep2021Bitcoin%20Intraday%20Time-Series%20Momentum.R2.pdf (2026-09-25 02:44:43 PDT) | True |
| K7-012 | On the Intraday Behavior of Bitcoin (De Nicola, 2021) | 2015-03-01 to 2018-06-27 (day) | one-minute Bitstamp bitcoin prices (Kaggle dump by Zielinski) | "[quote removed: 25 words]" | Data section (pdftotext page 3) | fetched_full_text | https://ledger.pitt.edu/ojs/ledger/article/download/213/212 (2026-09-25 02:44:46 PDT) | True |
| K7-018 | Intraday return predictability in the cryptocurrency markets: Momentum, reversal, or both (Wen, Bouri, Xu, Zhao, 2022) | 2013-03-03 to 2020-05-31 (day) | high-frequency Bitcoin price data (also Ethereum, Litecoin, Ripple) | "Using high-frequency price data on Bitcoin from March 3, 2013, to May 31, 2020" | Abstract (Crossref record of SSRN 4080253) | abstract_only | https://api.crossref.org/works/10.2139/ssrn.4080253 (2026-09-25 02:55:26 PDT) | True |
| K7-022 | Are simple technical trading rules profitable in bitcoin markets? (Deprez, Frommel, 2024) | 2012 to 2022 (year) | Bitstamp BTC-USD tick-by-tick transactions resampled to daily, 60, 30 and 10 minutes | "[quote removed: 30 words]" | Section 2, Data (pdftotext page 3) | fetched_full_text | https://biblio.ugent.be/publication/01HY3C3S169G1N6QNYR55NZMFB/file/01HY60XZGZYHNQ6188MSVJT0SG.pdf (2026-09-25 02:44:47 PDT) | True |
| K7-025 | Price Discovery in Cryptocurrency Markets (Plazuelo Pascual, Tardon Rubio, Toro Cebada, Hernando Veciana, 2025) | 2024-03-05 to 2024-09-06 (day) | tick-by-tick Binance spot BTC and CME Micro Bitcoin futures (MBT) on five selected event days in 2024 | [quote removed: 45 words] | Section 3.3, Tables 3.20 and 3.32 (pdftotext page 70, 82) | fetched_full_text | https://arxiv.org/pdf/2506.08718 (2026-09-25 02:44:50 PDT) | True |
| K7-040 | How to Profitably Trade Bitcoin's Overnight Sessions (Quantpedia, 2023) | 2015-10-08 to 2024-10-15 (day) | hourly BTC data from Gemini (practitioner blog) | "[quote removed: 21 words]" | Methodology & Approaches, Data | fetched_full_text | https://web.archive.org/web/2026/https://quantpedia.com/how-to-profitably-trade-bitcoins-overnight-sessions/ (2026-09-25 02:44:51 PDT) | True |
| K7-041 | Surprisingly Profitable Pre-Holiday Drift Signal for Bitcoin (Quantpedia, 2024) | 2018-01 to 2025-06 (month) | daily closing prices, BITO ETF (2018-2021 futures proxy) | "[quote removed: 19 words]" | Methodology & Data | fetched_full_text | https://web.archive.org/web/2026/https://quantpedia.com/surprisingly-profitable-pre-holiday-drift-signal-for-bitcoin/ (2026-09-25 02:44:51 PDT) | True |
| K7-042 | Seasonality in Bitcoin Intraday Trend Trading (Concretum Group, 2025) | 2018 to 2025 (year) | Bitcoin high-frequency trend-following benchmark (practitioner article) | "[quote removed: 17 words]" | article body | fetched_full_text | https://concretumgroup.com/seasonality-in-bitcoin-intraday-trend-trading/ (2026-09-25 02:44:52 PDT) | True |
| K8-001 | The effect of oil price shocks on asset markets: Evidence from oil inventory news (Alquist, Ellwanger, Jin, 2020) | 2003-10 to 2017-10 (month) | EIA WPSR oil-inventory news, crude futures, SPY, Treasury futures, FX rates (CAD etc. from April 2006) | [quote removed: 38 words] | Section 3.2, data (pdftotext page 11) | fetched_full_text | https://www.bankofcanada.ca/wp-content/uploads/2020/03/swp2020-8.pdf (2026-09-25 02:44:54 PDT) | True |
| K8-003 | The timing of the flight to gold: An intra-day analysis of gold and the S&P500 (Baur, Kuck, 2020) | 2007 to 2018 (year) | high-frequency intra-day gold and S&P 500 data, 5-minute returns | "We use high-frequency intra-day gold and S&P500 data covering the period from 2007 to 2018" | Abstract (SSRN page, Wayback 2025 copy) | abstract_only | https://web.archive.org/web/2026/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3243111 (2026-09-25 02:44:54 PDT) | True |
| K8-006 | Exchange rates and commodity prices: Measuring causality at multiple horizons (Zhang, Dufour, Galbraith, 2016) | 2005-01-03 to 2009-12-31 (day) | 5-minute WTI oil price and CAD/USD exchange rate (the member's horizon-one evidence); daily data 1986-2015 for the main analysis | "This sample extends from 03/01/2005 to 31/12/2009. // over the period 1986-2015" | Section 4 robustness (5-minute); abstract (daily) (pdftotext page 19, 2) | fetched_full_text | https://jeanmariedufour.research.mcgill.ca/Zhang_Dufour_Galbraith_2014_CommoditypriceXRateCausality_W.pdf (2026-09-25 02:44:57 PDT) | True |
| R-K1-067 | Intraday Share Price Volatility and Leveraged ETF Rebalancing (Shum, Hejazi, Haryanto, Rodier, 2015) | 2006 to 2011 (year) | end-of-day volatility of stocks and leveraged ETF rebalancing | [quote removed: 19 words] | Abstract (Crossref) | abstract_only | https://api.crossref.org/works/10.1093/rof/rfv061 (2026-09-25 02:55:27 PDT) | True |
| R-K3-014 | Case study: Asset managers' exposure to the WM/Refinitiv 4:00 p.m. fixing rate (CME Group, None) | unknown (no data sample: documentation) | CME case study, FX BTIC and the WM/Refinitiv 4 p.m. fix (product documentation); no empirical sample | "" | whole page | fetched_full_text | https://web.archive.org/web/2026/https://www.cmegroup.com/articles/case-study/case-study-asset-managers-exposure-to-the-wm-refinitiv-400-pm-fixing-rate.html (2026-09-25 02:58:54 PDT) | None |
| R-K6-032 | Intraday market momentum in coffee futures: Dynamics and drivers (Couleau, Trujillo-Barrera, Etienne, 2026) | 2010-01 to 2021-11 (month) | high-frequency tick data, ICE Coffee 'C' futures | "[quote removed: 26 words]" | Abstract (ScienceDirect preview, firecrawl) | abstract_only | https://www.sciencedirect.com/science/article/pii/S2405851325000819 (2026-09-25 02:58:25 PDT) | True |
| R-Rosa2022 | Understanding intraday momentum strategies (Rosa, 2022) | unknown | out-of-sample test of the overnight-return intraday momentum strategy (market not named in the abstract) | "" | Abstract (Crossref; OpenAlex) | abstract_only | https://api.openalex.org/works/doi:10.1002/fut.22375 (2026-09-25 02:56:20 PDT) | None |

## Rows recorded as unknown, and why

| Source | Members (role) | Why unknown |
|---|---|---|
| D1-D11 | K1-cp3-01 (supporting), K2-cp3-01 (supporting), K3-cp3-01 (supporting), K4-cp3-01 (supporting), K5-cp3-01 (supporting), K6-cp3-01 (supporting), K7-cp3-01 (supporting) | The fetched page states no data sample or test period (no backtest); the D.1 log marks its mechanism as uncited narrative. Recorded unknown. |
| D1f-Crabel1990 | K1-cp3-01 (supporting), K2-cp3-01 (supporting), K3-cp3-01 (supporting), K4-cp3-01 (supporting), K5-cp3-01 (supporting), K6-cp3-01 (supporting), K7-cp3-01 (supporting) | Named as the Family H source in reports/stage_d1f_confirmation_list.md 2.1 A3 ('Sources: Crabel ... as carried in D.1's family B and D notes'). Not in any log with a retrieved passage. A search found copies only on third-party hosts (buysidedigest.com PDF, Scribd, dokumen.pub) that do not appear to be authorised; not fetched. Book, copyright 1990. |
| K3-040 | K1-cp1-01 (other) | SSRN 4605208 has been removed ('This paper has been removed from SSRN', Wayback 2025 capture); DOI resolver 403; no Wayback capture of the abstract; OpenAlex/Crossref carry no abstract. A same-titled SSRN 2730304 (Liu, Liu, Wang, Zhou, Zhu, 2016; a different author list from the registry's Kosowski et al.) was read by firecrawl: its abstract states no sample period. |
| K3-hdr-ECB | K3-ecbfix-01 (other) | Cited by K3-ecbfix-01 for 'except on TARGET closing days' (event set), via the K3 catalog header. |
| K5-002 | K5-preauc-01 (supporting) | The abstract says only 'We study the impact and changes to the precious metal Fixing structure that took place in 2014 and 2015'; it names the reform years, not the data sample. Full text: SSRN PDF bot-walled (firecrawl returns the abstract page), Scribd copy behind a client challenge (curl and firecrawl), Wayback CDX rate-limited (429). |
| K5-013 | K5-pmfix-01 (other) | The abstract states no data period. Wiley full text closed (OpenAlex closed); SSRN 3562073 blocked. |
| K6-003 | K6-limitcont-01 (supporting) | The abstract states no data period. Wiley full text closed (OpenAlex closed). |
| K6-044 | K6-crushgap-01 (supporting) | The abstract states no data period. SSRN full text blocked; Wayback captures of the SSRN delivery link are HTML (E.0 log). |
| K6-048 | K6-limitcont-01 (other) | Rule documentation cited for limit resets (P-K6-048-a,b,d), not for evidence. No data sample exists to record. |
| K6-050 | K6-crushgap-01 (other) | Cited for crush weights (P-K6-050-a,b). A price chart is included but no study sample. Wayback 2025-09 capture. |
| R-K3-014 | K3-mehedge-01 (other) | Cited by K3-mehedge-01 only for the fact that fix flow can route into CME FX futures via BTIC. URL found by firecrawl_search; Wayback 2026 capture. |
| R-Rosa2022 | K1-cp1-01 (other), K5-cp1-01 (other), K6-cp1-01 (other) | The abstract states no data period. Wiley full text closed (OpenAlex closed, Semantic Scholar no PDF). |

## Source notes

- D1-A10: Data section repeats: 'with the sample period ranging from December 1974 to May 2020'. Instrument-level start dates differ by contract (not transcribed).
- D1-A28: Full text not reached: SSRN abstract page reachable only through firecrawl (its PDF link redirects to the abstract; SSRN abstract says 'Based on high frequency data of the S&P 500 ETF from 1993–2013'); Wayback SSRN 403/404; OpenAlex/firecrawl search found no open full text. The other ETFs' windows are not stated in the abstract.
- D1-B2: 'frst' is the fetched text's rendering of 'first' (ligature dropped by pdftotext); quoted as fetched.
- D1-B4: Sub-samples 1983-03-30 to 1992-06-29, 1992-06-30 to 2001-10-11, 2001-10-12 to 2011-01-26 (Table 2).
- D1-B5: Abstract says 'spanning 2021 through 2025'; OOS test years 2023, 2024, 2025.
- K1-002: Wayback 2024 copy of the MDPI HTML article. Cited by K1-cp3-01 only as not covered (X-13).
- K2-003: Blog post, Sept 22, 2026.
- K2-005: Also a June 2011 roll-cycle trade table and a forecast for Monday, August 29, 2011. Cited by K2-monthend-01 for roll timing, not as mechanism support.
- K2-007: Secondary minute-by-minute comparison sample: 'we analyze minute-by-minute data extended back to August 2003' (Introduction); the log gives August 1, 2003 - December 31, 2007 for it.
- K2-021: last given as 'the end of 2018' (year granularity for the end). The futures panel's own sample dates (Table 8) were not separately confirmed.
- K3-001: Read version: ECB Third FX Workshop draft (Nov 2013) of the JFM 2015 article.
- K3-002: Post-reform subsample for predictability: February 15, 2015 to June 30, 2016.
- K3-003: Read version: MPRA 81583 (Sept 2017).
- K3-005: The E.0 log gives 1 January 2018 to 31 December 2020; the fetched text states only the years.
- K3-010: SSRN full text blocked; Wayback has no capture (404).
- K3-016: Read version: INSEAD working paper, June 2020 (JF 2024). Spot sample 1999-01..2018-12; CME futures 2009-01..2018-12.
- K3-017: Figure note gives the same span: [quote removed: 21 words]
- K3-018: The futures database's own dates are not stated separately in the passage found; subsets 2010-01-01..2013-03-31 and 2013-06-01..2013-12-31 (footnote 7).
- K3-019: Two windows: 2010-10-28..2015-06-05 and 2017-01-15..2017-06-14 (2016 excluded).
- K3-020: Two documents: Stage 1 protocol (Pacific-Basin Finance Journal 84, 102311; iris.unitn.it PDF) gives 'from February 15, 2015 ... to the end of 2023'; Stage 2 results (DOI 10.1016/j.pacfin.2024.102652, ScienceDirect via firecrawl; Macquarie PDF 403) give 15 February 2015 to 31 December 2023. The entry's P-K3-020-c is from the Stage 2 abstract.
- K3-021: Most pairs 2010-01..2014-03; four pairs from 2008-01.
- K3-023: Read version: SNB Working Paper 2011-04.
- K3-024: Read version: SNB Working Paper 2007-03.
- K3-025: The source's own abstract (ScienceDirect preview via firecrawl; Crossref and OpenAlex have none) states no sample period. The window is quoted from K3-023's fetched full text describing this paper; the lead decides whether a secondary description counts. Elsevier full text closed; Wayback timed out; no working paper found (OpenAlex closed).
- K4-001: Read version: accepted manuscript (University of Reading CentAUR). The intraday 5-minute data's own dates were not separately confirmed here.
- K4-037: Elsevier full text closed (OpenAlex/Semantic Scholar: no OA copy); SSRN PDF bot-walled.
- K4-050: SSRN full text blocked; Wayback no capture (404).
- K5-001: Sub-sample 18 August 2011 to 31 December 2012. UWA accepted manuscript via Wayback (live UWA URL returned 403).
- K5-006: The log also records a shortened gold window of seven months either side of 2015-03-20 (P-K5-006-g).
- K5-008: Publisher preview page (abstract, highlights, section snippets) via firecrawl rawHtml; full text paywalled. 'beginning of 2020' recorded as 2020-01.
- K5-012: EFMA 2017 conference draft.
- K5-019: The digits 2, 3 and 4 inside the passage are footnote markers in the fetched text. Read version: Curtin manuscript via Wayback.
- K5-020: Cited by K5-preauc-01 only for COMEX opening-time context.
- K5-028: The introduction of the same fetched text says 'over the period 01.01.2009–01.09.2019'; the Methodology and abstract say 01.01.2009–31.03.2020. Dates are DD.MM.YYYY. Wayback 2023 capture of the Springer OA HTML.
- K6-001: The abstract of the same fetched text says 'over the period February 1, 1978 to July 30, 1991'; the data section's July 31 is recorded. Sub-periods February 1978 to May 1987 and June 1987 to July 1991.
- K6-002: Dates are in US format (MM/DD/YYYY). Read version: February 2017 working paper.
- K6-008: Wiley full text closed (OpenAlex closed).
- K6-011: farmdoc daily blog, Oct 4, 2019. Figure 1's surprise history ('in at least two decades') is not dated more precisely.
- K6-014: Read version: Wayback copy of the AgEcon PDF.
- K6-015: OUP full text closed (OpenAlex closed; Semantic Scholar CLOSED).
- K6-018: Cited by K6-limitcont-01 as a frequency guide only.
- K6-023: Read version: NCCC-134 2017 paper; the log says the AJAE version uses 2011-2016 (not fetched).
- K6-028: AgEcon PDF not re-fetched (AgEcon WAF); E.0 log also abstract only.
- K6-035: Wiley full text closed (OpenAlex closed, Semantic Scholar no PDF).
- K6-037: Footnote: 'One table in this report uses data from 1992 to 2017.' Wayback copy of the AgEcon PDF (ERS ERR-293).
- K7-002: Author accepted manuscript (Sussex figshare) fetched by firecrawl_scrape; curl got a 202 WAF challenge and 403. Open-interest data 6 September 2019 to 31 January 2020.
- K7-011: Table 1 start dates by exchange: Bitstamp 2013-01-01, Bitfinex 2013-04-02, Kraken 2014-01-09, CEX.IO 2014-07-20, Coinbase 2014-12-03; all end 2020-12-31.
- K7-018: Elsevier NAJEF full text closed; SSRN blocked.
- K7-022: '3' after Bitstamp is a footnote marker. The period before 2013 initialises the rules ('We use the period before 2013 to initialize our technical trading rules').
- K7-025: Not a continuous window: five event days (2024-03-05, 04-30, 05-20, 08-05, 09-06).
- K7-040: Wayback 2025-07 capture of the Quantpedia post.
- K7-041: Wayback 2025-09 capture of the Quantpedia post.
- K7-042: Subsamples 2018-2020H1 and 2020H2-2025 (Figure 2 caption).
- K8-001: Read version: Bank of Canada SWP 2020-8. CAD from April 2006 to 2017-10.
- K8-003: Elsevier FRL full text closed (OpenAlex closed, Semantic Scholar CLOSED); SSRN PDF blocked.
- K8-006: 5-minute dates are DD/MM/YYYY. The member rests on the 5-minute evidence; the daily sample is 1986-2015.
- R-K1-067: OUP PDF 403; University of Toronto TSpace copy returned HTTP 500.
- R-K6-032: Elsevier full text closed (OpenAlex closed); curl of Wayback timed out; firecrawl returned the preview page.

## Fetch log (PDT)

| Time (PDT) | Key | URL or query | Result | Kind | Words |
|---|---|---|---|---|---|
| 2026-09-25 02:42:09 PDT | D1-A10 | https://academicweb.nd.edu/~zda/intramom.pdf | 200 application/pdf https://academicweb.nd.edu/~zda/intramom.pdf | pdf | 22953 |
| 2026-09-25 02:42:11 PDT | D1-B2 | https://www.cftc.gov/sites/default/files/Stoploss_final_ada.pdf | 200 application/pdf https://www.cftc.gov/sites/default/files/Stoploss_ | pdf | 6685 |
| 2026-09-25 02:42:11 PDT | D1-B3 | https://www.cftc.gov/sites/default/files/idc/groups/public/@economicanalysis/documents/file/oce_flashcrash0314.pdf | 200 application/pdf https://www.cftc.gov/sites/default/files/idc/group | pdf | 17811 |
| 2026-09-25 02:42:12 PDT | D1-B4 | http://www.econ.umu.se/ueslpnr/ues845.pdf | 200 application/pdf http://www.econ.umu.se/ueslpnr/ues845.pdf | pdf | 3435 |
| 2026-09-25 02:42:13 PDT | D1-B5 | https://arxiv.org/pdf/2605.04004 | 200 application/pdf https://arxiv.org/pdf/2605.04004 | pdf | 5971 |
| 2026-09-25 02:42:13 PDT | D1-D11 | https://bookmap.com/blog/narrow-range-breakouts-why-volatility-compression-leads-to-expansion | 200 text/html; charset=utf-8 https://bookmap.com/blog/narrow-range-bre | html | 2181 |
| 2026-09-25 02:42:14 PDT | K2-007 | https://www.skidmore.edu/economics/documents/KurovSancettaStrasserWolfe-2017PriceDriftBeforeUSMacro.pdf | 200 application/pdf https://www.skidmore.edu/economics/documents/Kurov | pdf | 24858 |
| 2026-09-25 02:42:15 PDT | K2-021 | https://www.kristaschwarz.com/EOM.pdf | 200 application/pdf https://www.kristaschwarz.com/EOM.pdf | pdf | 11073 |
| 2026-09-25 02:42:15 PDT | K2-003 | https://libertystreeteconomics.newyorkfed.org/2026/09/treasury-trading-at-the-close/ | 200 text/html; charset=UTF-8 https://libertystreeteconomics.newyorkfed | html | 3520 |
| 2026-09-25 02:42:16 PDT | K2-005 | https://www.quantitativebrokers.com/blog/basics-of-us-treasury-futures-roll-microstructure | 200 text/html;charset=utf-8 https://www.quantitativebrokers.com/blog/b | html | 2098 |
| 2026-09-25 02:42:26 PDT | K3-001 | https://www.ecb.europa.eu/events/pdf/conferences/131216/Third_FX_Workshop_MELVIN_PRINS_Equity%20hedging%20and%20exchange%20rates%20Nov%202013.pdf | 200 application/pdf https://www.ecb.europa.eu/events/pdf/conferences/1 | pdf | 7546 |
| 2026-09-25 02:42:27 PDT | K3-002 | https://www.nber.org/system/files/working_papers/w23327/w23327.pdf | 200 application/pdf https://www.nber.org/system/files/working_papers/w | pdf | 11936 |
| 2026-09-25 02:42:29 PDT | K3-003 | https://mpra.ub.uni-muenchen.de/81583/1/MPRA_paper_81583.pdf | 200 application/pdf https://mpra.ub.uni-muenchen.de/81583/1/MPRA_paper | pdf | 28082 |
| 2026-09-25 02:42:31 PDT | K3-004 | https://core.ac.uk/download/250072485.pdf | 200 application/pdf https://pdf.core.ac.uk/corefilesystem/pdf/14838/25 | pdf | 5044 |
| 2026-09-25 02:42:33 PDT | K3-005 | https://arxiv.org/pdf/2301.13204 | 200 application/pdf https://arxiv.org/pdf/2301.13204 | pdf | 2681 |
| 2026-09-25 02:42:34 PDT | K3-016 | https://sites.insead.edu/facultyresearch/research/file.cfm?fid=66802 | 200 application/pdf;charset=UTF-8 https://sites.insead.edu/facultyrese | pdf | 18222 |
| 2026-09-25 02:42:36 PDT | K3-017 | https://www.brandeis.edu/economics/RePEc/brd/doc/Brandeis_WP101R.pdf | 200 application/pdf https://www.brandeis.edu/economics/RePEc/brd/doc/B | pdf | 18566 |
| 2026-09-25 02:42:36 PDT | K3-018 | https://www.norges-bank.no/contentassets/619c8b75e1ed4ba691e8ad6a006855e6/39-panagiotou---the-wmr-fix-and-its-impact-on-currency-markets-.pdf | 200 application/pdf https://www.norges-bank.no/contentassets/619c8b75e | pdf | 15497 |
| 2026-09-25 02:42:37 PDT | K3-019 | https://www.fca.org.uk/publication/occasional-papers/occasional-paper-46.pdf | 200 application/pdf https://www.fca.org.uk/publication/occasional-pape | pdf | 32508 |
| 2026-09-25 02:42:37 PDT | K3-020 | https://iris.unitn.it/bitstream/11572/404030/2/1-s2.0-S0927538X24000623-main.pdf | 200 application/pdf;charset=UTF-8 https://iris.unitn.it/bitstream/1157 | pdf | 10906 |
| 2026-09-25 02:42:40 PDT | K3-021 | https://arxiv.org/pdf/1501.07778 | 200 application/pdf https://arxiv.org/pdf/1501.07778 | pdf | 14729 |
| 2026-09-25 02:42:40 PDT | K3-022 | https://www.nber.org/system/files/working_papers/w22820/w22820.pdf | 200 application/pdf https://www.nber.org/system/files/working_papers/w | pdf | 15505 |
| 2026-09-25 02:42:42 PDT | K3-023 | https://www.snb.ch/public/asset/en/www-snb-ch/publications/research/working-papers/2011/working_paper_2011_04/publications0_en/working_paper_2011_04.n.pdf | 200 application/pdf;charset=ISO-8859-1 https://www.snb.ch/public/asset | pdf | 7131 |
| 2026-09-25 02:42:44 PDT | K3-024 | https://www.snb.ch/public/asset/en/www-snb-ch/publications/research/working-papers/2007/working_paper_2007_03/publications0_en/working_paper_2007_03.n.pdf | 200 application/pdf;charset=ISO-8859-1 https://www.snb.ch/public/asset | pdf | 13831 |
| 2026-09-25 02:42:45 PDT | K1-002 | https://web.archive.org/web/2024/https://www.mdpi.com/1911-8074/16/12/508 | 200 text/html; charset=UTF-8 https://web.archive.org/web/2024122317212 | html | 19931 |
| 2026-09-25 02:42:57 PDT | K4-001 | https://centaur.reading.ac.uk/90003/1/NG_paper_final_round.pdf | 200 application/pdf https://centaur.reading.ac.uk/90003/1/NG_paper_fin | pdf | 15001 |
| 2026-09-25 02:42:59 PDT | K4-037 | http://web.archive.org/web/20250507014439/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3553682 | 429 text/html http://web.archive.org/web/20250507014439/https://papers | html | 103 |
| 2026-09-25 02:43:00 PDT | K5-028 | https://web.archive.org/web/2024id_/https://link.springer.com/content/pdf/10.1007/s11408-021-00380-w.pdf | 404 text/html https://web.archive.org/web/20210718092534id_/https://li | html | 77 |
| 2026-09-25 02:43:03 PDT | K5-001 | https://research-repository.uwa.edu.au/files/4725264/A0205_use_this.pdf | 403 text/html; charset=UTF-8 https://research-repository.uwa.edu.au/fi | html | 3 |
| 2026-09-25 02:43:03 PDT | K5-006 | http://www.acrn-journals.eu/resources/jofrp09m.pdf | 200 application/pdf http://www.acrn-journals.eu/resources/jofrp09m.pdf | pdf | 11512 |
| 2026-09-25 02:43:05 PDT | K5-012 | http://efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2017-Athens/papers/EFMA2017_0580_fullpaper.pdf | 200 application/pdf http://efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20M | pdf | 10627 |
| 2026-09-25 02:43:06 PDT | K5-013 | https://ideas.repec.org/a/wly/jfutmk/v40y2020i11p1691-1710.html | 200 text/html; charset=UTF-8 https://ideas.repec.org/a/wly/jfutmk/v40y | html | 2453 |
| 2026-09-25 02:43:07 PDT | K5-019 | https://web.archive.org/web/2023id_/https://espace.curtin.edu.au/bitstream/20.500.11937/28039/2/227202.pdf | 200 application/pdf;charset=ISO-8859-1 https://web.archive.org/web/202 | pdf | 3165 |
| 2026-09-25 02:43:11 PDT | K5-020 | https://repository.essex.ac.uk/27740/1/fut.22147.pdf | 200 application/pdf https://repository.essex.ac.uk/27740/1/fut.22147.p | pdf | 14168 |
| 2026-09-25 02:44:13 PDT | K6-001 | https://www.sfu.ca/~poitras/soy.pdf | 200 application/pdf https://www.sfu.ca/~poitras/soy.pdf | pdf | 6380 |
| 2026-09-25 02:44:13 PDT | K6-002 | https://www.ou.edu/content/dam/price/Finance/energyfinanceconference/papers/Janardanan-et-al-Limits%20Paper.pdf | 200 application/pdf https://www.ou.edu/content/dam/price/Finance/energ | pdf | 15523 |
| 2026-09-25 02:44:14 PDT | K6-003 | https://ideas.repec.org/a/wly/jfutmk/v20y2000i5p445-466.html | 200 text/html; charset=UTF-8 https://ideas.repec.org/a/wly/jfutmk/v20y | html | 973 |
| 2026-09-25 02:44:15 PDT | K6-008 | https://ideas.repec.org/a/wly/jfutmk/v19y1999i3p271-289.html | 200 text/html; charset=UTF-8 https://ideas.repec.org/a/wly/jfutmk/v19y | html | 1352 |
| 2026-09-25 02:44:15 PDT | K6-011 | https://farmdocdaily.illinois.edu/2019/10/market-reaction-to-usda-august-corn-crop-reports.html | 200 text/html; charset=UTF-8 https://farmdocdaily.illinois.edu/2019/10 | html | 5292 |
| 2026-09-25 02:44:16 PDT | K6-014 | https://web.archive.org/web/20241117204227/https://ageconsearch.umn.edu/record/235772/files/AAEA2016_USDA%20Report%20Effects.pdf | 200 application/pdf https://web.archive.org/web/20241117204227/https:/ | pdf | 7966 |
| 2026-09-25 02:44:18 PDT | K6-018 | https://vtechworks.lib.vt.edu/bitstreams/25def527-0597-478a-821f-c18b709cfdc7/download | 200 application/pdf;charset=UTF-8 https://vtechworks.lib.vt.edu/server | pdf | 9021 |
| 2026-09-25 02:44:21 PDT | K6-023 | https://web.archive.org/web/20240828232526/https://ageconsearch.umn.edu/record/285873/files/Couleau_Serra_Garcia_NCCC-134_2017.pdf | 200 application/pdf https://web.archive.org/web/20240828232527/https:/ | pdf | 10687 |
| 2026-09-25 02:44:28 PDT | K6-026 | https://edepot.wur.nl/629433 | 200 application/pdf https://edepot.wur.nl/629433 | pdf | 13420 |
| 2026-09-25 02:44:34 PDT | K6-035 | https://ideas.repec.org/a/wly/ajagec/v104y2022i5p1724-1746.html | 200 text/html; charset=UTF-8 https://ideas.repec.org/a/wly/ajagec/v104 | html | 3031 |
| 2026-09-25 02:44:43 PDT | K7-002 | https://ndownloader.figshare.com/files/41093948 | 202 text/html; charset=UTF-8 https://ndownloader.figshare.com/files/41 | none | 0 |
| 2026-09-25 02:44:43 PDT | K7-011 | https://centaur.reading.ac.uk/100181/3/21Sep2021Bitcoin%20Intraday%20Time-Series%20Momentum.R2.pdf | 200 application/pdf https://centaur.reading.ac.uk/100181/3/21Sep2021Bi | pdf | 13340 |
| 2026-09-25 02:44:46 PDT | K7-012 | https://ledger.pitt.edu/ojs/ledger/article/download/213/212 | 200 application/pdf https://ledger.pitt.edu/ojs/ledger/article/downloa | pdf | 10051 |
| 2026-09-25 02:44:47 PDT | K7-022 | https://biblio.ugent.be/publication/01HY3C3S169G1N6QNYR55NZMFB/file/01HY60XZGZYHNQ6188MSVJT0SG.pdf | 200 application/pdf https://backoffice.biblio.ugent.be/download/01HY3C | pdf | 12951 |
| 2026-09-25 02:44:50 PDT | K7-025 | https://arxiv.org/pdf/2506.08718 | 200 application/pdf https://arxiv.org/pdf/2506.08718 | pdf | 27991 |
| 2026-09-25 02:44:51 PDT | K7-040 | https://web.archive.org/web/2026/https://quantpedia.com/how-to-profitably-trade-bitcoins-overnight-sessions/ | 200 text/html; charset=UTF-8 https://web.archive.org/web/2025070511025 | html | 3325 |
| 2026-09-25 02:44:51 PDT | K7-041 | https://web.archive.org/web/2026/https://quantpedia.com/surprisingly-profitable-pre-holiday-drift-signal-for-bitcoin/ | 200 text/html; charset=UTF-8 https://web.archive.org/web/2025090820214 | html | 2205 |
| 2026-09-25 02:44:52 PDT | K7-042 | https://concretumgroup.com/seasonality-in-bitcoin-intraday-trend-trading/ | 200 text/html; charset=UTF-8 https://concretumgroup.com/seasonality-in | html | 1223 |
| 2026-09-25 02:44:54 PDT | K8-001 | https://www.bankofcanada.ca/wp-content/uploads/2020/03/swp2020-8.pdf | 200 application/pdf https://www.bankofcanada.ca/wp-content/uploads/202 | pdf | 11382 |
| 2026-09-25 02:44:54 PDT | K8-003 | https://web.archive.org/web/2026/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3243111 | 200 text/html;charset=UTF-8 https://web.archive.org/web/20250117015045 | html | 603 |
| 2026-09-25 02:44:57 PDT | K8-006 | https://jeanmariedufour.research.mcgill.ca/Zhang_Dufour_Galbraith_2014_CommoditypriceXRateCausality_W.pdf | 200 application/pdf https://jeanmariedufour.research.mcgill.ca/Zhang_D | pdf | 14131 |
| 2026-09-25 02:44:57 PDT | K6-048 | https://web.archive.org/web/2026/https://www.cmegroup.com/articles/faqs/grain-oilseed-and-lumber-price-limit-faq.html | 200 text/html; charset=UTF-8 https://web.archive.org/web/2026050910025 | html | 1145 |
| 2026-09-25 02:45:00 PDT | K6-050 | https://web.archive.org/web/20260117183628/https://www.cmegroup.com/education/files/soybean-crush-reference-guide.pdf | 200 application/pdf https://web.archive.org/web/20250907002044/https:/ | pdf | 4250 |
| 2026-09-25 02:47:18 PDT | K3-020b | https://researchers.mq.edu.au/en/publications/to-fix-or-not-to-fix-the-fix-reassessing-the-effectiveness-of-the/ | 200 text/html;charset=UTF-8 https://researchers.mq.edu.au/en/publicati | html | 1433 |
| 2026-09-25 02:47:30 PDT | K3-020b | https://researchers.mq.edu.au/files/454662772/1-s2.0-S0927538X24004049-main.pdf | 403 text/html; charset=UTF-8 https://researchers.mq.edu.au/files/45466 | html | 3 |
| 2026-09-25 02:47:35 PDT | K3-020b | https://web.archive.org/web/2026id_/https://researchers.mq.edu.au/files/454662772/1-s2.0-S0927538X24004049-main.pdf | 404 text/html https://web.archive.org/web/2026id_/https://researchers. | html | 77 |
| 2026-09-25 02:47:55 PDT | K3-020b | https://www.sciencedirect.com/science/article/pii/S0927538X24004049 | firecrawl_scrape markdown | firecrawl_md | 16797 |
| 2026-09-25 02:50:31 PDT | K7-002 | https://ndownloader.figshare.com/files/41093948 | 202 text/html; charset=UTF-8 https://ndownloader.figshare.com/files/41 | none | 0 |
| 2026-09-25 02:50:32 PDT | K7-002 | https://sussex.figshare.com/ndownloader/files/41093948 | 403 text/html https://sussex.figshare.com/ndownloader/files/41093948 | html | 4 |
| 2026-09-25 02:51:12 PDT | K7-002 | https://sussex.figshare.com/ndownloader/files/41093948 | firecrawl_scrape markdown | firecrawl_md | 20762 |
| 2026-09-25 02:52:13 PDT | D1-A28 | https://web.archive.org/web/2026/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2440866 | 403 text/html; charset=UTF-8 https://web.archive.org/web/2026070107232 | html | 3 |
| 2026-09-25 02:52:14 PDT | D1-A28 | https://web.archive.org/web/2024id_/https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID2440866_code286880.pdf?abstractid=2440866 | 404 text/html https://web.archive.org/web/2024id_/https://papers.ssrn. | html | 77 |
| 2026-09-25 02:53:03 PDT | D1-A28 | https://ideas.repec.org/a/eee/jfinec/v129y2018i2p394-414.html | 200 text/html; charset=UTF-8 https://ideas.repec.org/a/eee/jfinec/v129 | html | 3420 |
| 2026-09-25 02:53:23 PDT | K6-037 | https://web.archive.org/web/20241126074523/https://ageconsearch.umn.edu/record/313488 | 200 text/html; charset=UTF-8 https://web.archive.org/web/2024112711292 | html | 398 |
| 2026-09-25 02:53:30 PDT | K6-037 | https://web.archive.org/web/20241127112920/https://ageconsearch.umn.edu/record/313488/files/The%20Impact%20of%20Public%20Information%20on%20Commodity%20Market%20Performance--The%20Response%20of%20Corn%20Futures%20to%20USDA%20Corn%20Production%20Forecasts.pdf | 200 application/pdf https://web.archive.org/web/20241126074523/https:/ | pdf | 15664 |
| 2026-09-25 02:53:39 PDT | K5-028 | https://link.springer.com/article/10.1007/s11408-021-00380-w | 200 text/html; charset=utf-8 https://link.springer.com/article/10.1007 | html | 37 |
| 2026-09-25 02:53:40 PDT | K5-001 | https://web.archive.org/web/2024id_/https://research-repository.uwa.edu.au/files/4725264/A0205_use_this.pdf | 200 application/pdf https://web.archive.org/web/20240604113035id_/http | pdf | 19813 |
| 2026-09-25 02:53:44 PDT | K4-037 | http://web.archive.org/web/20250507014439/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3553682 | 200 text/html;charset=UTF-8 http://web.archive.org/web/20250507014439/ | html | 784 |
| 2026-09-25 02:53:57 PDT | K5-028 | https://web.archive.org/web/2023/https://link.springer.com/article/10.1007/s11408-021-00380-w | 200 text/html;charset=utf-8 https://web.archive.org/web/20220321143356 | html | 6373 |
| 2026-09-25 02:54:10 PDT | K5-002 | https://web.archive.org/web/2026/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2657767 | 200 text/html;charset=UTF-8 https://web.archive.org/web/20250426080346 | html | 516 |
| 2026-09-25 02:54:11 PDT | K3-010 | https://web.archive.org/web/2026/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7008318 | 404 text/html https://web.archive.org/web/2026/https://papers.ssrn.com | html | 77 |
| 2026-09-25 02:54:12 PDT | K3-040 | https://web.archive.org/web/2026/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4605208 | 410 text/html;charset=UTF-8 https://web.archive.org/web/20250503180634 | html | 157 |
| 2026-09-25 02:54:13 PDT | K4-050 | https://web.archive.org/web/2026/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7428398 | 404 text/html https://web.archive.org/web/2026/https://papers.ssrn.com | html | 77 |
| 2026-09-25 02:54:48 PDT | K5-002 | https://www.scribd.com/document/527300533/SSRN-id2657767 | 200 text/html; charset=utf-8 https://www.scribd.com/document/527300533 | html | 37 |
| 2026-09-25 02:55:25 PDT | K6-015 | https://api.crossref.org/works/10.1093/aepp/ppu010 | 200 | crossref_abstract | 132 |
| 2026-09-25 02:55:26 PDT | K6-044 | https://api.crossref.org/works/10.2139/ssrn.987507 | 200 | crossref_abstract | 94 |
| 2026-09-25 02:55:26 PDT | K7-018 | https://api.crossref.org/works/10.1016/j.najef.2022.101733 | 200 | crossref_abstract | 0 |
| 2026-09-25 02:55:26 PDT | K7-018 | https://api.crossref.org/works/10.2139/ssrn.4080253 | 200 | crossref_abstract | 145 |
| 2026-09-25 02:55:27 PDT | R-Rosa2022 | https://api.crossref.org/works/10.1002/fut.22375 | 200 | crossref_abstract | 98 |
| 2026-09-25 02:55:27 PDT | R-K1-067 | https://api.crossref.org/works/10.1093/rof/rfv061 | 200 | crossref_abstract | 100 |
| 2026-09-25 02:55:27 PDT | R-K1-067 | https://api.crossref.org/works/10.2139/ssrn.2161057 | 200 | crossref_abstract | 0 |
| 2026-09-25 02:55:27 PDT | K3-010 | https://api.crossref.org/works/10.2139/ssrn.7008318 | 200 | crossref_abstract | 290 |
| 2026-09-25 02:55:28 PDT | K4-050 | https://api.crossref.org/works/10.2139/ssrn.7428398 | 200 | crossref_abstract | 304 |
| 2026-09-25 02:55:28 PDT | K3-040 | https://api.crossref.org/works/10.2139/ssrn.4605208 | 200 | crossref_abstract | 0 |
| 2026-09-25 02:55:29 PDT | K6-028 | https://api.datacite.org/dois/10.22004/ag.econ.404355 | 200 | crossref_abstract | 174 |
| 2026-09-25 02:55:29 PDT | K3-025 | https://api.crossref.org/works/10.1016/0378-4266(95)00084-T | 200 | crossref_abstract | 0 |
| 2026-09-25 02:55:30 PDT | K4-037 | https://api.crossref.org/works/10.1016/j.econmod.2020.03.004 | 200 | crossref_abstract | 0 |
| 2026-09-25 02:55:30 PDT | K8-003 | https://api.crossref.org/works/10.2139/ssrn.3243111 | 200 | crossref_abstract | 0 |
| 2026-09-25 02:55:53 PDT | R-K1-067 | https://academic.oup.com/rof/article-pdf/20/6/2379/26320274/rfv061.pdf | 403 text/html; charset=UTF-8 https://academic.oup.com/rof/article-pdf/ | html | 3 |
| 2026-09-25 02:55:53 PDT | R-K1-067 | https://utoronto.scholaris.ca/bitstreams/55d149e5-bf5c-4211-a446-6326d2397019/download | 500 text/html https://utoronto.scholaris.ca/bitstreams/55d149e5-bf5c-4 | html | 37 |
| 2026-09-25 02:56:20 PDT | R-K6-032 | https://api.openalex.org/works/doi:10.1016/j.jcomm.2025.100537 | openalex abstract_inverted_index | openalex_abstract | 0 |
| 2026-09-25 02:56:20 PDT | K5-008 | https://api.openalex.org/works/doi:10.1016/j.chaos.2021.111676 | openalex abstract_inverted_index | openalex_abstract | 0 |
| 2026-09-25 02:56:20 PDT | K3-025 | https://api.openalex.org/works/doi:10.1016/0378-4266(95)00084-T | openalex abstract_inverted_index | openalex_abstract | 0 |
| 2026-09-25 02:56:20 PDT | R-Rosa2022 | https://api.openalex.org/works/doi:10.1002/fut.22375 | openalex abstract_inverted_index | openalex_abstract | 98 |
| 2026-09-25 02:56:20 PDT | K3-040 | https://api.openalex.org/works/doi:10.2139/ssrn.4605208 | openalex abstract_inverted_index | openalex_abstract | 0 |
| 2026-09-25 02:56:21 PDT | K5-013 | https://api.openalex.org/works/doi:10.1002/fut.22120 | openalex abstract_inverted_index | openalex_abstract | 109 |
| 2026-09-25 02:56:37 PDT | K3-025 | https://web.archive.org/web/20240424id_/https://www.sciencedirect.com/science/article/pii/037842669500084T | 000  https://web.archive.org/web/20240424id_/https://www.sciencedirect | none | 0 |
| 2026-09-25 02:56:38 PDT | K5-008 | https://web.archive.org/web/2024id_/https://www.sciencedirect.com/science/article/pii/S0960077921010304 | 000  https://web.archive.org/web/2024id_/https://www.sciencedirect.com | none | 0 |
| 2026-09-25 02:56:38 PDT | R-K6-032 | https://web.archive.org/web/2026id_/https://www.sciencedirect.com/science/article/pii/S2405851325000819 | 000  https://web.archive.org/web/2026id_/https://www.sciencedirect.com | none | 0 |
| 2026-09-25 02:58:02 PDT | K5-008 | https://www.sciencedirect.com/science/article/pii/S0960077921010304 | firecrawl_scrape markdown | firecrawl_md | 2610 |
| 2026-09-25 02:58:25 PDT | R-K6-032 | https://www.sciencedirect.com/science/article/pii/S2405851325000819 | firecrawl_scrape markdown | firecrawl_md | 2250 |
| 2026-09-25 02:58:25 PDT | K3-025 | https://www.sciencedirect.com/science/article/pii/037842669500084T | firecrawl_scrape markdown | firecrawl_md | 1545 |
| 2026-09-25 02:58:39 PDT | K3-hdr-ECB | https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html | 200 text/html; charset=UTF-8 https://www.ecb.europa.eu/stats/policy_an | html | 2129 |
| 2026-09-25 02:58:54 PDT | R-K3-014 | https://web.archive.org/web/2026/https://www.cmegroup.com/articles/case-study/case-study-asset-managers-exposure-to-the-wm-refinitiv-400-pm-fixing-rate.html | 200 text/html; charset=UTF-8 https://web.archive.org/web/2026060620394 | html | 1230 |
| 2026-09-25 02:59:10 PDT | R-Rosa2022 | wayback available: onlinelibrary.wiley.com/doi/full/10.1002/fut.22375 | {"url": "onlinelibrary.wiley.com/doi/full/10.1002/fut.22375", "archive | wayback_availability | 0 |
| 2026-09-25 02:59:18 PDT | K6-003 | wayback available: onlinelibrary.wiley.com/doi/abs/10.1002/(SICI)1096-9934(200005)20:5<445::AID-FUT3>3.0.CO;2-W | {"url": "onlinelibrary.wiley.com/doi/abs/10.1002/(SICI)1096-9934(20000 | wayback_availability | 0 |
| 2026-09-25 02:59:22 PDT | K5-013 | wayback available: onlinelibrary.wiley.com/doi/full/10.1002/fut.22120 | {"url": "onlinelibrary.wiley.com/doi/full/10.1002/fut.22120", "archive | wayback_availability | 0 |
| 2026-09-25 02:59:30 PDT | K6-044 | wayback available: papers.ssrn.com/sol3/papers.cfm?abstract_id=987507 | {"url": "papers.ssrn.com/sol3/papers.cfm?abstract_id=987507", "archive | wayback_availability | 0 |
| 2026-09-25 02:59:34 PDT | K3-040 | wayback available: papers.ssrn.com/sol3/papers.cfm?abstract_id=4605208 | {"url": "papers.ssrn.com/sol3/papers.cfm?abstract_id=4605208", "archiv | wayback_availability | 0 |
| 2026-09-25 02:59:38 PDT | K7-018 | wayback available: papers.ssrn.com/sol3/papers.cfm?abstract_id=4080253 | {"url": "papers.ssrn.com/sol3/papers.cfm?abstract_id=4080253", "archiv | wayback_availability | 0 |
| 2026-09-25 02:59:44 PDT | R-K1-067 | wayback available: academic.oup.com/rof/article/20/6/2379/2461230 | {"url": "academic.oup.com/rof/article/20/6/2379/2461230", "archived_sn | wayback_availability | 0 |
| 2026-09-25 02:59:52 PDT | K4-037 | wayback available: www.sciencedirect.com/science/article/pii/S0264999319310417 | {"url": "www.sciencedirect.com/science/article/pii/S0264999319310417", | wayback_availability | 0 |
| 2026-09-25 02:59:59 PDT | K8-003 | wayback available: www.sciencedirect.com/science/article/pii/S1544612319301448 | {"url": "www.sciencedirect.com/science/article/pii/S1544612319301448", | wayback_availability | 0 |
| 2026-09-25 03:00:06 PDT | K5-002 | wayback available: papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID3121826_code2102355.pdf?abstractid=2657767&mirid=1 | {"url": "papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID3121826_code2102355. | wayback_availability | 0 |
| 2026-09-25 03:00:18 PDT | R-Rosa2022 | https://doi.org/10.1002/fut.22375 | 403 text/html; charset=UTF-8 https://onlinelibrary.wiley.com/doi/10.10 | html | 3 |
| 2026-09-25 03:00:18 PDT | K6-003 | https://doi.org/10.1002/(SICI)1096-9934(200005)20:5%3C445::AID-FUT3%3E3.0.CO;2-W | 403 text/html; charset=UTF-8 https://onlinelibrary.wiley.com/doi/10.10 | html | 3 |
| 2026-09-25 03:00:19 PDT | K5-013 | https://doi.org/10.1002/fut.22120 | 403 text/html; charset=UTF-8 https://onlinelibrary.wiley.com/doi/10.10 | html | 3 |
| 2026-09-25 03:00:19 PDT | K6-044 | https://doi.org/10.2139/ssrn.987507 | 403 text/html; charset=UTF-8 https://papers.ssrn.com/sol3/papers.cfm?a | html | 3 |
| 2026-09-25 03:00:19 PDT | K3-040 | https://doi.org/10.2139/ssrn.4605208 | 403 text/html; charset=UTF-8 https://papers.ssrn.com/sol3/papers.cfm?a | html | 3 |
| 2026-09-25 03:00:19 PDT | K4-037 | https://doi.org/10.1016/j.econmod.2020.03.004 | 200 text/html;charset=UTF-8 https://linkinghub.elsevier.com/retrieve/p | html | 1 |
| 2026-09-25 03:00:20 PDT | K8-003 | https://doi.org/10.1016/j.frl.2019.05.005 | 200 text/html;charset=UTF-8 https://linkinghub.elsevier.com/retrieve/p | html | 1 |
| 2026-09-25 03:00:20 PDT | K7-018 | https://doi.org/10.1016/j.najef.2022.101733 | 200 text/html;charset=UTF-8 https://linkinghub.elsevier.com/retrieve/p | html | 1 |
| 2026-09-25 03:00:21 PDT | K3-025 | https://doi.org/10.1016/0378-4266(95)00084-T | 200 text/html;charset=UTF-8 https://linkinghub.elsevier.com/retrieve/p | html | 1 |
| 2026-09-25 03:00:21 PDT | K5-002 | https://doi.org/10.2139/ssrn.2657767 | 403 text/html; charset=UTF-8 https://papers.ssrn.com/sol3/papers.cfm?a | html | 3 |
| 2026-09-25 03:00:22 PDT | K6-008 | https://doi.org/10.1002/(SICI)1096-9934(199905)19:3%3C271::AID-FUT2%3E3.0.CO;2-P | 403 text/html; charset=UTF-8 https://onlinelibrary.wiley.com/doi/10.10 | html | 3 |
| 2026-09-25 03:00:22 PDT | K6-035 | https://doi.org/10.1111/ajae.12306 | 403 text/html; charset=UTF-8 https://onlinelibrary.wiley.com/doi/10.11 | html | 3 |
| 2026-09-25 03:00:22 PDT | K6-015 | https://doi.org/10.1093/aepp/ppu010 | 403 text/html; charset=UTF-8 https://onlinelibrary.wiley.com/doi/10.10 | html | 3 |
| 2026-09-25 03:00:22 PDT | D1-A28 | https://doi.org/10.1016/j.jfineco.2018.05.009 | 200 text/html;charset=UTF-8 https://linkinghub.elsevier.com/retrieve/p | html | 1 |
| 2026-09-25 03:00:51 PDT | K3-040 | https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2730304 | firecrawl_scrape markdown | firecrawl_md | 642 |

Other lookups not in the table above (all PDT, 2026-09-25): OpenAlex and Semantic Scholar open-access checks by DOI at 02:47 (K3-020 Stage 2), 02:51-02:52 (K5-013, K6-003, K6-008, K6-035, K6-015, K6-044, K7-018, K8-003), 02:55 (Rosa 2022, Shum et al., K3-025, K4-037, coffee paper) - all closed except Shum et al. (bronze; both OA links failed) and K6-044 (SSRN only); logged in scratch oalog.jsonl. firecrawl_search queries: 02:52 "Gao Han Li Zhou Market intraday momentum pdf"; 02:54 "Did the New Fix, Fix the Fix Nilsson"; 02:58 "cmegroup Asset managers exposure WM/Refinitiv"; 03:00 "Kosowski Overnight-Intraday Reversal Everywhere pdf"; 03:01 "Crabel 1990 Day Trading with Short Term Price Patterns". firecrawl_scrape: 02:47 ScienceDirect K3-020 Stage 2; 02:51 Sussex figshare K7-002; 02:52 SSRN 2440866 abstract and delivery link (A28; both return the abstract page); 02:55 Scribd K5-002 (client challenge); 02:57 a wrong ScienceDirect PII (unrelated article, discarded); 02:58 ScienceDirect K5-008, coffee paper, K3-025; 03:00 SSRN 2730304 (K3-040). Wayback CDX for K5-002 at 02:54 returned 429.
Scratch directory with every fetched file, text extraction and script: /tmp/claude-1000/-home-kiros-li-Documents-GitHub-PropExperiment/ee707266-bbda-4ccb-84dc-81ce0d628d05/scratchpad/e2a_sources
