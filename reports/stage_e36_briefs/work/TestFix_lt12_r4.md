# LT12 r4 per case (R-S8-3; synthetic streams only; hand values written before any run)

JSON: b4_runs/LT12_r4.json. Script: TestFix_scratch/lt12_table.py. REF is ref_qi1s under R-S3-E06, R-S5-B1, R-S5-B2, R-S7-2, R-S8-1 and TF-1 (a), which the lead accepted (TestFix_readings.md).
B reads AsOfStates.every_update (dayB36.py:293). B here holds FixCoderB3's R-S8-1 change (bookB36 mtime 14:55:18, its implB suite passed at 14:56; its full build is still running, so the B code could still change). The 21 first cases keep their hand values (compared with B3Check's stored run).

Run: 15:00:58 MST 2026-11-04; feat36 f29af27c0551, bookB36 009c81cd0b00. Totals passing: A 32/32, B 32/32, REF 32/32

## Per case

| provider | case | feature | hand | REF | A | B |
|---|---|---|---|---|---|---|
| TestCoder | qi_rise_then_fall | F10_7 | 0.166667 | pass | pass | pass |
| TestCoder | qi_bid_increase | F10_7 | -1.000000 | pass | pass | pass |
| TestCoder | qi_ask_decrease | F10_7 | 1.000000 | pass | pass | pass |
| TestCoder | qi_both_zero | F10_7 | invalid | pass | pass | pass |
| TestCoder | qi_old_change | F10_7 | -0.500000 | pass | pass | pass |
| TestCoder | cr_reduction_on_t | F10_9 | -0.333333 | pass | pass | pass |
| TestCoder | cr_reduction_on_later_record | F10_9 | -0.333333 | pass | pass | pass |
| TestCoder | cr_reduction_in_next_batch | F10_9 | -0.538462 | pass | pass | pass |
| TestCoder | cr_side_n_trade | F10_9 | -0.333333 | pass | pass | pass |
| TestCoder | e06_bid_shared_ts_fall | F10_7 | -0.142857 | pass | pass | pass |
| TestCoder | e06_ask_shared_ts_rise | F10_7 | 0.333333 | pass | pass | pass |
| TestCoder | b1_tie_change_at_t_minus_1s | F10_7 | -0.142857 | pass | pass | pass |
| TestCoder | b2_locked_state_in_minimum | F10_7 | invalid | pass | pass | pass |
| TestCoder | s7_2_zero_side_locked_state | F10_7 | invalid | pass | pass | pass |
| TestCoder | s8_1_bad_as_of_t_minus_1s_both_change | F10_7 | -1.000000 | pass | pass | pass |
| TestCoder | s8_1_bad_inside_second_both_change | F10_7 | 1.000000 | pass | pass | pass |
| TestCoder | s8_1_first_good_after_bad_raw_above | F10_7 | invalid | pass | pass | pass |
| TestCoder | s8_1_first_good_after_bad_raw_below | F10_7 | invalid | pass | pass | pass |
| TestCoder | no_change_shared_ts_inside | F10_7 | -0.454545 | pass | pass | pass |
| TestCoder | no_change_shared_ts_at_t_minus_1s | F10_7 | -0.454545 | pass | pass | pass |
| FeatureCoder | fc_f10_7_rise_then_fall_0905 | F10_7 | 0.200000 | pass | pass | pass |
| FeatureCoder | fc_f10_7_rise_0906 | F10_7 | -1.000000 | pass | pass | pass |
| FeatureCoder | fc_f10_9_placement_on_t | F10_9 | -0.636364 | pass | pass | pass |
| FeatureCoder | fc_f10_9_placement_later | F10_9 | -0.636364 | pass | pass | pass |
| FeatureCoder2 | fc2_qi1s_rise_then_fall | F10_7 | 0.200000 | pass | pass | pass |
| FeatureCoder2 | fc2_cr_on_t | F10_9 | -1.000000 | pass | pass | pass |
| FeatureCoder2 | fc2_cr_on_c | F10_9 | -1.000000 | pass | pass | pass |
| FeatureCoder2 | fc2_cr_fall_filled_by_a | F10_9 | invalid | pass | pass | pass |
| FeatureCoder2 | fc2_cr_side_n_fill | F10_9 | invalid | pass | pass | pass |
| FeatureCoder2 | fc2_cr_side_b_at_bid | F10_9 | -1.000000 | pass | pass | pass |
| FeatureCoder2 | fc2_cr_ask_rose | F10_9 | 1.000000 | pass | pass | pass |
| FeatureCoder2 | fc2_cr_no_carry | F10_9 | -1.000000 | pass | pass | pass |

## Discrimination: the reading each promoted case rejects

`value by rejected reading` is the hand value of that reading; `ref under it` is ref_qi1s with that one reading switched on.

| case | ruling | hand | rejected reading | value by rejected reading | ref under it | rejects | B before FixCoderB3 (backup) | same, bad term removed only |
|---|---|---|---|---|---|---|---|---|
| e06_bid_shared_ts_fall | R-S3-E06 | -0.142857 | shared_ts_in_set | -0.600000 | -0.600000 | yes | pass -0.142857 | pass -0.142857 |
| e06_ask_shared_ts_rise | R-S3-E06, ask symmetric | 0.333333 | shared_ts_in_set | 0.818182 | 0.818182 | yes | pass 0.333333 | pass 0.333333 |
| b1_tie_change_at_t_minus_1s | R-S5-B1 | -0.142857 | shared_ts_in_set | -0.454545 | -0.454545 | yes | pass -0.142857 | pass -0.142857 |
| b2_locked_state_in_minimum | R-S5-B2 | invalid | instant_only | 0.111111 | 0.111111 | yes | pass invalid | pass invalid |
| s7_2_zero_side_locked_state | R-S7-2 | invalid | zero_side_unchecked | -1.000000 | -1.000000 | yes | pass invalid | pass invalid |
| s8_1_bad_as_of_t_minus_1s_both_change | R-S8-1 (i) | -1.000000 | bad_term | invalid | invalid | yes | FAIL invalid | pass -1.000000 |
| s8_1_bad_inside_second_both_change | R-S8-1 (i) | 1.000000 | bad_term | invalid | invalid | yes | FAIL invalid | pass 1.000000 |
| s8_1_first_good_after_bad_raw_above | R-S8-1 (ii) | invalid | raw_change | 1.000000 | 1.000000 | yes | pass invalid | FAIL 1.000000 |
| s8_1_first_good_after_bad_raw_below | R-S8-1 (ii), mirror | invalid | raw_change | -1.000000 | -1.000000 | yes | pass invalid | FAIL -1.000000 |
| no_change_shared_ts_inside | R-S3-E06 plus F10.7's minimum per TF-1 | -0.454545 | b_of | 0.058824 | 0.058824 | yes | pass -0.454545 | pass -0.454545 |
| no_change_shared_ts_at_t_minus_1s | R-S3-E06 plus F10.7's minimum per TF-1 | -0.454545 | b_of | 0.058824 | 0.058824 | yes | pass -0.454545 | pass -0.454545 |

Rejected reading b_of is "B(of): AsOfStates.of instead of every_update". The current bookB36 run with AsOfStates.of gives: no_change_shared_ts_inside 0.058824; no_change_shared_ts_at_t_minus_1s 0.058824, so the two b_of cases fail that state set in B's real code.
