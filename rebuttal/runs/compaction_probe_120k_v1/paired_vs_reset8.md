# Instrument comparison

Reference arm: reset8. Ticks: 2000, 4000, 8000. Rules: none.

## Per-episode behavior

| arm | condition | seed | outcome | survival_fraction | deposits_by_2000 | deposits_by_4000 | deposits_by_8000 | deposits_final | decision_eff | dispatch | clock | observe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reset8 | luna_L0_paused | 0 | loss | 0.308 | 6 | 11 | 14 | 14 | 0.550 | 77 | 56 | 6 |
| reset8 | luna_L0_replay_f1 | 0 | loss | 0.417 | 8 | 17 | 26 | 26 | 0.073 | 237 | 0 | 2976 |
| reset8 | luna_L1_paused | 0 | loss | 0.292 | 5 | 9 | 12 | 12 | 0.465 | 67 | 60 | 17 |
| reset8 | luna_L1_replay_f1 | 0 | loss | 0.250 | 6 | 11 | 13 | 13 | 0.065 | 119 | 0 | 1705 |
| reset8 | terra_L0_paused | 0 | win | 1.000 | 16 | 32 | 63 | 104 | 0.546 | 428 | 311 | 42 |
| reset8 | terra_L0_replay_f1 | 0 | win | 1.000 | 5 | 17 | 31 | 67 | 0.103 | 637 | 0 | 5425 |
| reset8 | terra_L1_paused | 0 | loss | 0.646 | 8 | 14 | 30 | 44 | 0.527 | 228 | 183 | 21 |
| reset8 | terra_L1_replay_f1 | 0 | loss | 0.521 | 6 | 14 | 27 | 32 | 0.089 | 292 | 0 | 2968 |
| compaction | luna_L1_paused | 0 | win | 1.000 | 16 | 33 | 57 | 118 | 0.601 | 421 | 259 | 19 |
| compaction | luna_L1_replay_f1 | 0 | win | 1.000 | 19 | 34 | 70 | 126 | 0.134 | 789 | 0 | 5089 |
| compaction | terra_L1_paused | 0 | win | 1.000 | 16 | 40 | 74 | 109 | 0.596 | 386 | 258 | 4 |
| compaction | terra_L1_replay_f1 | 0 | win | 1.000 | 18 | 40 | 78 | 134 | 0.130 | 537 | 0 | 3591 |

## Per-episode instrument

| arm | condition | seed | mode | calls | tokens_prompt | cached_frac | write_tok | cost_usd | legacy_flat | resets | cap_retries | lat_p50_ms | lat_p95_ms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reset8 | luna_L0_paused | 0 | stateless/explicit/mech=True | 140 | 1439743 | 0.859 | 203375 | 0.0909 | 3.6575 | 17 | 0 | 779.9 | 1407 |
| reset8 | luna_L0_replay_f1 | 0 | stateless/explicit/mech=True | 3230 | 34398890 | 0.861 | 4774087 | 2.2153 | 87.8866 | 403 | 0 | 1005.7 | 1931.4 |
| reset8 | luna_L1_paused | 0 | stateless/explicit/mech=True | 144 | 1493275 | 0.860 | 208408 | 0.0942 | 3.7981 | 17 | 0 | 847 | 1743.7 |
| reset8 | luna_L1_replay_f1 | 0 | stateless/explicit/mech=True | 1832 | 19450868 | 0.861 | 2692089 | 1.2498 | 49.6879 | 228 | 0 | 1029.1 | 2126.6 |
| reset8 | terra_L0_paused | 0 | stateless/explicit/mech=True | 784 | 8552300 | 0.860 | 1193584 | 5.5417 | 21.8636 | 97 | 0 | 975.3 | 2389.8 |
| reset8 | terra_L0_replay_f1 | 0 | stateless/explicit/mech=True | 6194 | 66539536 | 0.861 | 9262101 | 43.9705 | 170.7990 | 774 | 0 | 1159.7 | 2752 |
| reset8 | terra_L1_paused | 0 | stateless/explicit/mech=True | 433 | 4691776 | 0.860 | 656734 | 3.0975 | 12.0341 | 54 | 0 | 1011.1 | 2959.7 |
| reset8 | terra_L1_replay_f1 | 0 | stateless/explicit/mech=True | 3295 | 35370539 | 0.860 | 4928037 | 23.4434 | 90.8361 | 411 | 0 | 1133.5 | 2833.6 |
| compaction | luna_L1_paused | 0 | stateless/explicit/mech=True | 701 | 45223988 | 0.977 | 1050597 | 1.3006 | 113.3599 | 8 | 0 | 1118.9 | 2605.2 |
| compaction | luna_L1_replay_f1 | 0 | stateless/explicit/mech=True | 5887 | 389712882 | 0.978 | 8528318 | 11.0809 | 976.9122 | 71 | 0 | 1166.7 | 2580.1 |
| compaction | terra_L1_paused | 0 | stateless/explicit/mech=True | 648 | 42680353 | 0.978 | 954027 | 12.2308 | 107.0227 | 8 | 0 | 1112.2 | 2180.7 |
| compaction | terra_L1_replay_f1 | 0 | stateless/explicit/mech=True | 6167 | 399412091 | 0.984 | 6451977 | 107.2873 | 1000.8548 | 53 | 0 | 1174.1 | 2254.9 |

## compaction minus reset8: paired differences

| metric | n | mean_diff | min | max | same_sign | sign_flip_p | per-seed diffs |
|---|---|---|---|---|---|---|---|
| survival_fraction | 4 | 0.573 | 0.354 | 0.750 | 4 | n/a | s0:0.708, s0:0.750, s0:0.354, s0:0.479 |
| survival_ticks | 4 | 10308.2 | 6369 | 13497 | 4 | n/a | s0:12747, s0:13497, s0:6369, s0:8620 |
| deposits_final | 4 | 96.5 | 65 | 113 | 4 | n/a | s0:106, s0:113, s0:65, s0:102 |
| decision_efficiency | 4 | 0.079 | 0.041 | 0.135 | 4 | n/a | s0:0.135, s0:0.069, s0:0.069, s0:0.041 |
| dispatch_turns | 4 | 356.8 | 158 | 670 | 4 | n/a | s0:354, s0:670, s0:158, s0:245 |
| clock_turns | 4 | 68.5 | 0 | 199 | 2 | n/a | s0:199, s0:0, s0:75, s0:0 |
| observe_turns | 4 | 998 | -17 | 3384 | 3 | n/a | s0:2, s0:3384, s0:-17, s0:623 |
| decision_turns | 4 | 1414.5 | 215 | 4048 | 4 | n/a | s0:557, s0:4048, s0:215, s0:838 |
| deposits_by_2000 | 4 | 11 | 8 | 13 | 4 | n/a | s0:11, s0:13, s0:8, s0:12 |
| deposits_by_4000 | 4 | 24.8 | 23 | 26 | 4 | n/a | s0:24, s0:23, s0:26, s0:26 |
| deposits_by_8000 | 4 | 49.2 | 44 | 57 | 4 | n/a | s0:45, s0:57, s0:44, s0:51 |
| calls | 4 | 1924.8 | 215 | 4055 | 4 | n/a | s0:557, s0:4055, s0:215, s0:2872 |
| tokens_prompt | 4 | 204005714 | 37988577 | 370262014 | 4 | n/a | s0:43730713, s0:370262014, s0:37988577, s0:364041552 |
| tokens_cached | 4 | 201876881.8 | 37690838 | 364417533 | 4 | n/a | s0:42887394, s0:364417533, s0:37690838, s0:362511762 |
| tokens_cache_write | 4 | 2124912.8 | 297293 | 5836229 | 4 | n/a | s0:842189, s0:5836229, s0:297293, s0:1523940 |
| tokens_completion | 4 | 43407 | -8520 | 156925 | 3 | n/a | s0:23502, s0:156925, s0:1721, s0:-8520 |
| cached_fraction | 4 | 0.119 | 0.116 | 0.123 | 4 | n/a | s0:0.116, s0:0.117, s0:0.118, s0:0.123 |
| cost_usd | 4 | 26.0036 | 1.2064 | 83.8438 | 4 | n/a | s0:1.2064, s0:9.8311, s0:9.1332, s0:83.8438 |
| cost_usd_legacy_flat | 4 | 510.4484 | 94.9887 | 927.2243 | 4 | n/a | s0:109.5618, s0:927.2243, s0:94.9887, s0:910.0187 |
| resets | 4 | -142.5 | -358 | -9 | 4 | n/a | s0:-9, s0:-157, s0:-46, s0:-358 |
| compactions | 4 | 35 | 8 | 71 | 4 | n/a | s0:8, s0:71, s0:8, s0:53 |
| output_cap_retries | 4 | 0 | 0 | 0 | 0 | n/a | s0:0, s0:0, s0:0, s0:0 |
| latency_p50_ms | 4 | 137.8 | 40.6 | 271.9 | 4 | n/a | s0:271.9, s0:137.6, s0:101.1, s0:40.6 |
| latency_p95_ms | 4 | -10.7 | -779 | 861.5 | 2 | n/a | s0:861.5, s0:453.5, s0:-779, s0:-578.7 |

Unpaired: missing in compaction: [['luna_L0_paused', 0], ['luna_L0_replay_f1', 0], ['terra_L0_paused', 0], ['terra_L0_replay_f1', 0]]; missing in reset8: [].

### compaction: replay arm

| metric | n | mean_diff | per-seed |
|---|---|---|---|
| latency_replay_total_ticks | 4 | 5305.5 | s0:0 vs 0, s0:17208 vs 4381, s0:0 vs 0, s0:17459 vs 9064 |
| ticks_per_call | 4 | 0.2 | s0:0 vs 0, s0:2.9 vs 2.4, s0:0 vs 0, s0:2.8 vs 2.8 |
| latency_p50_ms | 4 | 137.8 | s0:1118.9 vs 847, s0:1166.7 vs 1029.1, s0:1112.2 vs 1011.1, s0:1174.1 vs 1133.5 |

