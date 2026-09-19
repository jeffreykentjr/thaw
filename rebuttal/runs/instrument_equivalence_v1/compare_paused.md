# Instrument comparison

Reference arm: A. Ticks: 2000, 4000, 8000. Rules: default.

## Per-episode behavior

| arm | condition | seed | outcome | survival_fraction | deposits_by_2000 | deposits_by_4000 | deposits_by_8000 | deposits_final | decision_eff | dispatch | clock | observe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | terra_L1_paused | 101 | loss | 0.785 | 8 | 16 | 35 | 73 | 0.533 | 329 | 251 | 34 |
| A | terra_L1_paused | 102 | loss | 0.764 | 16 | 34 | 54 | 78 | 0.555 | 346 | 246 | 31 |
| A | terra_L1_paused | 103 | loss | 0.778 | 14 | 37 | 62 | 84 | 0.531 | 360 | 273 | 42 |
| B | terra_L1_paused | 101 | loss | 0.820 | 12 | 38 | 64 | 87 | 0.543 | 370 | 265 | 45 |
| B | terra_L1_paused | 102 | loss | 0.841 | 17 | 36 | 62 | 95 | 0.549 | 402 | 282 | 46 |
| B | terra_L1_paused | 103 | loss | 0.848 | 7 | 17 | 52 | 83 | 0.538 | 364 | 272 | 35 |
| C | terra_L1_paused | 101 | loss | 0.757 | 7 | 18 | 47 | 76 | 0.545 | 329 | 243 | 31 |
| C | terra_L1_paused | 102 | loss | 0.750 | 10 | 17 | 33 | 52 | 0.528 | 261 | 212 | 20 |
| C | terra_L1_paused | 103 | loss | 0.889 | 10 | 28 | 61 | 85 | 0.546 | 370 | 268 | 37 |

## Per-episode instrument

| arm | condition | seed | mode | calls | tokens_prompt | cached_frac | write_tok | cost_usd | legacy_flat | resets | cap_retries | lat_p50_ms | lat_p95_ms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | terra_L1_paused | 101 | chained/off/mech=False | 617 | 11972520 | 0.790 | 2508901 | 9.5845 | 30.3863 | 77 | 0 | 1374.6 | 6255.4 |
| A | terra_L1_paused | 102 | chained/off/mech=False | 623 | 12079360 | 0.790 | 2532331 | 9.6616 | 30.6490 | 77 | 0 | 1162.7 | 3143.9 |
| A | terra_L1_paused | 103 | chained/off/mech=False | 678 | 13140396 | 0.790 | 2754323 | 10.4971 | 33.3321 | 84 | 0 | 1102.7 | 2917.7 |
| B | terra_L1_paused | 101 | chained/off/mech=True | 682 | 13325425 | 0.789 | 2805929 | 10.6995 | 33.8183 | 85 | 0 | 1299.2 | 5720.3 |
| B | terra_L1_paused | 102 | chained/off/mech=True | 732 | 14294065 | 0.790 | 3002718 | 11.4308 | 36.2551 | 91 | 0 | 1151.3 | 2943.8 |
| B | terra_L1_paused | 103 | chained/off/mech=True | 677 | 13223494 | 0.790 | 2773679 | 10.5562 | 33.5337 | 84 | 0 | 1165.6 | 2759.3 |
| C | terra_L1_paused | 101 | stateless/explicit/mech=True | 604 | 6571349 | 0.861 | 910810 | 4.2822 | 16.8297 | 75 | 0 | 1287.4 | 5973.6 |
| C | terra_L1_paused | 102 | stateless/explicit/mech=True | 494 | 5343701 | 0.861 | 739658 | 3.4725 | 13.6802 | 61 | 0 | 997.8 | 2719.5 |
| C | terra_L1_paused | 103 | stateless/explicit/mech=True | 678 | 7405173 | 0.861 | 1029531 | 4.8514 | 18.9788 | 84 | 0 | 1018.9 | 3042.7 |

## B minus A: paired differences

| metric | n | mean_diff | min | max | same_sign | sign_flip_p | per-seed diffs |
|---|---|---|---|---|---|---|---|
| survival_fraction | 3 | 0.060 | 0.035 | 0.076 | 3 | n/a | s101:0.035, s102:0.076, s103:0.070 |
| survival_ticks | 3 | 1084 | 626 | 1375 | 3 | n/a | s101:626, s102:1375, s103:1251 |
| deposits_final | 3 | 10 | -1 | 17 | 2 | n/a | s101:14, s102:17, s103:-1 |
| decision_efficiency | 3 | 0.003 | -0.006 | 0.009 | 2 | n/a | s101:0.009, s102:-0.006, s103:0.007 |
| dispatch_turns | 3 | 33.7 | 4 | 56 | 3 | n/a | s101:41, s102:56, s103:4 |
| clock_turns | 3 | 16.3 | -1 | 36 | 2 | n/a | s101:14, s102:36, s103:-1 |
| observe_turns | 3 | 6.3 | -7 | 15 | 2 | n/a | s101:11, s102:15, s103:-7 |
| decision_turns | 3 | 57.7 | -1 | 109 | 2 | n/a | s101:65, s102:109, s103:-1 |
| deposits_by_2000 | 3 | -0.7 | -7 | 4 | 2 | n/a | s101:4, s102:1, s103:-7 |
| deposits_by_4000 | 3 | 1.3 | -20 | 22 | 2 | n/a | s101:22, s102:2, s103:-20 |
| deposits_by_8000 | 3 | 9 | -10 | 29 | 2 | n/a | s101:29, s102:8, s103:-10 |
| calls | 3 | 57.7 | -1 | 109 | 2 | n/a | s101:65, s102:109, s103:-1 |
| tokens_prompt | 3 | 1216902.7 | 83098 | 2214705 | 3 | n/a | s101:1352905, s102:2214705, s103:83098 |
| tokens_cached | 3 | 954530.3 | 63744 | 1744100 | 3 | n/a | s101:1055747, s102:1744100, s103:63744 |
| tokens_cache_write | 3 | 262257 | 19356 | 470387 | 3 | n/a | s101:297028, s102:470387, s103:19356 |
| tokens_completion | 3 | 3765.3 | -614 | 6932 | 2 | n/a | s101:4978, s102:6932, s103:-614 |
| cached_fraction | 3 | -0.001 | -0.001 | -0.000 | 3 | n/a | s101:-0.001, s102:-0.000, s103:-0.000 |
| cost_usd | 3 | 0.9812 | 0.0591 | 1.7692 | 3 | n/a | s101:1.1151, s102:1.7692, s103:0.0591 |
| cost_usd_legacy_flat | 3 | 3.0799 | 0.2016 | 5.6061 | 3 | n/a | s101:3.4320, s102:5.6061, s103:0.2016 |
| resets | 3 | 7.3 | 0 | 14 | 2 | n/a | s101:8, s102:14, s103:0 |
| output_cap_retries | 3 | 0 | 0 | 0 | 0 | n/a | s101:0, s102:0, s103:0 |
| latency_p50_ms | 3 | -8.0 | -75.4 | 62.9 | 2 | n/a | s101:-75.4, s102:-11.4, s103:62.9 |
| latency_p95_ms | 3 | -297.9 | -535.1 | -158.4 | 3 | n/a | s101:-535.1, s102:-200.1, s103:-158.4 |

### B: verdict PASS

Minimum pairs for a FLAG: 3.

| rule | verdict | n | all_same_sign | all_exceed | threshold | magnitudes |
|---|---|---|---|---|---|---|
| survival_fraction | PASS | 3 | True | False | abs 0.1 | 0.035, 0.076, 0.070 |
| deposits_by_4000 | PASS | 3 | False | False | rel 0.25 | 1.375, 0.059, 0.541 |
| deposits_by_8000 | PASS | 3 | False | False | rel 0.25 | 0.829, 0.148, 0.161 |
| decision_efficiency | PASS | 3 | False | False | abs 0.1 | 0.009, 0.006, 0.007 |

## C minus A: paired differences

| metric | n | mean_diff | min | max | same_sign | sign_flip_p | per-seed diffs |
|---|---|---|---|---|---|---|---|
| survival_fraction | 3 | 0.023 | -0.028 | 0.111 | 2 | n/a | s101:-0.028, s102:-0.014, s103:0.111 |
| survival_ticks | 3 | 417.3 | -499 | 2001 | 2 | n/a | s101:-499, s102:-250, s103:2001 |
| deposits_final | 3 | -7.3 | -26 | 3 | 2 | n/a | s101:3, s102:-26, s103:1 |
| decision_efficiency | 3 | -0.000 | -0.027 | 0.015 | 2 | n/a | s101:0.011, s102:-0.027, s103:0.015 |
| dispatch_turns | 3 | -25 | -85 | 10 | 1 | n/a | s101:0, s102:-85, s103:10 |
| clock_turns | 3 | -15.7 | -34 | -5 | 3 | n/a | s101:-8, s102:-34, s103:-5 |
| observe_turns | 3 | -6.3 | -11 | -3 | 3 | n/a | s101:-3, s102:-11, s103:-5 |
| decision_turns | 3 | -47.3 | -129 | 0 | 2 | n/a | s101:-13, s102:-129, s103:0 |
| deposits_by_2000 | 3 | -3.7 | -6 | -1 | 3 | n/a | s101:-1, s102:-6, s103:-4 |
| deposits_by_4000 | 3 | -8 | -17 | 2 | 2 | n/a | s101:2, s102:-17, s103:-9 |
| deposits_by_8000 | 3 | -3.3 | -21 | 12 | 2 | n/a | s101:12, s102:-21, s103:-1 |
| calls | 3 | -47.3 | -129 | 0 | 2 | n/a | s101:-13, s102:-129, s103:0 |
| tokens_prompt | 3 | -5957351 | -6735659 | -5401171 | 3 | n/a | s101:-5401171, s102:-6735659, s103:-5735223 |
| tokens_cached | 3 | -4252071 | -4942728 | -3803054 | 3 | n/a | s101:-3803054, s102:-4942728, s103:-4010431 |
| tokens_cache_write | 3 | -1705185.3 | -1792673 | -1598091 | 3 | n/a | s101:-1598091, s102:-1792673, s103:-1724792 |
| tokens_completion | 3 | -6622.3 | -12972 | -1530 | 3 | n/a | s101:-5365, s102:-12972, s103:-1530 |
| cached_fraction | 3 | 0.071 | 0.070 | 0.071 | 3 | n/a | s101:0.071, s102:0.071, s103:0.070 |
| cost_usd | 3 | -5.7123 | -6.1890 | -5.3023 | 3 | n/a | s101:-5.3023, s102:-6.1890, s103:-5.6457 |
| cost_usd_legacy_flat | 3 | -14.9596 | -16.9689 | -13.5566 | 3 | n/a | s101:-13.5566, s102:-16.9689, s103:-14.3534 |
| resets | 3 | -6 | -16 | 0 | 2 | n/a | s101:-2, s102:-16, s103:0 |
| output_cap_retries | 3 | 0 | 0 | 0 | 0 | n/a | s101:0, s102:0, s103:0 |
| latency_p50_ms | 3 | -112.0 | -164.9 | -83.8 | 3 | n/a | s101:-87.2, s102:-164.9, s103:-83.8 |
| latency_p95_ms | 3 | -193.7 | -424.4 | 125 | 2 | n/a | s101:-281.8, s102:-424.4, s103:125 |

### C: verdict PASS

Minimum pairs for a FLAG: 3.

| rule | verdict | n | all_same_sign | all_exceed | threshold | magnitudes |
|---|---|---|---|---|---|---|
| survival_fraction | PASS | 3 | False | False | abs 0.1 | 0.028, 0.014, 0.111 |
| deposits_by_4000 | PASS | 3 | False | False | rel 0.25 | 0.125, 0.500, 0.243 |
| deposits_by_8000 | PASS | 3 | False | False | rel 0.25 | 0.343, 0.389, 0.016 |
| decision_efficiency | PASS | 3 | False | False | abs 0.1 | 0.011, 0.027, 0.015 |

