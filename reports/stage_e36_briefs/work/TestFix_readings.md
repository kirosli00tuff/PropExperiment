# TestFix readings (RULES36 rule 8; test code only, for the lead)

TF-1 ref_qi1s, no price change of a side at or after t - 1 s, two updates sharing ts_recv at exactly t - 1 s at one price.
- Protocol v1.1:433 (F10.7): "[quote removed: 18 words]". R-S7-2 and R-S8-1 name "the state as of t - 1 s when there was no change" as the set's start, in a sentence about validity.
- Readings: (a) F10.7 literal, both tied updates are in the minimum; (b) only the last tied update.
- Chosen: (a) in REF; accepted by the lead. Now two LT12 cases (no_change_shared_ts_*). R-S3-E06 and R-S5-B1 bound the set only at a change. Validity is the same under both (tied states at one price with a defined side share M_ZL's definedness unless bad, and a bad one is a change). (a) gives the smaller minimum. A and B both give (a) on a scratch probe (TestFix_lt12_r4.md); no real-data count taken.
