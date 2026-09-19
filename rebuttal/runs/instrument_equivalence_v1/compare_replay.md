# Instrument comparison

Reference arm: A. Ticks: 2000, 4000, 8000. Rules: default.

## Per-episode behavior

| arm | condition | seed | outcome | survival_fraction | deposits_by_2000 | deposits_by_4000 | deposits_by_8000 | deposits_final | decision_eff | dispatch | clock | observe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | terra_L1_replay_f1 | 101 | loss | 0.500 | 4 | 11 | 24 | 26 | 0.123 | 296 | 0 | 2051 |
| C | terra_L1_replay_f1 | 101 | loss | 0.604 | 4 | 9 | 25 | 33 | 0.106 | 350 | 0 | 2884 |

## Per-episode instrument

| arm | condition | seed | mode | calls | tokens_prompt | cached_frac | write_tok | cost_usd | legacy_flat | resets | cap_retries | lat_p50_ms | lat_p95_ms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | terra_L1_replay_f1 | 101 | chained/off/mech=False | 2406 | 46477313 | 0.790 | 9752970 | 37.5625 | 118.2031 | 300 | 0 | 1352.9 | 3473.4 |
| C | terra_L1_replay_f1 | 101 | stateless/explicit/mech=True | 3295 | 35425210 | 0.860 | 4968186 | 23.6040 | 91.0084 | 411 | 0 | 1186.9 | 3110.2 |

## C minus A: paired differences

| metric | n | mean_diff | min | max | same_sign | sign_flip_p | per-seed diffs |
|---|---|---|---|---|---|---|---|
| survival_fraction | 1 | 0.104 | 0.104 | 0.104 | 1 | n/a | s101:0.104 |
| survival_ticks | 1 | 1875 | 1875 | 1875 | 1 | n/a | s101:1875 |
| deposits_final | 1 | 7 | 7 | 7 | 1 | n/a | s101:7 |
| decision_efficiency | 1 | -0.017 | -0.017 | -0.017 | 1 | n/a | s101:-0.017 |
| dispatch_turns | 1 | 54 | 54 | 54 | 1 | n/a | s101:54 |
| clock_turns | 1 | 0 | 0 | 0 | 0 | n/a | s101:0 |
| observe_turns | 1 | 833 | 833 | 833 | 1 | n/a | s101:833 |
| decision_turns | 1 | 887 | 887 | 887 | 1 | n/a | s101:887 |
| deposits_by_2000 | 1 | 0 | 0 | 0 | 0 | n/a | s101:0 |
| deposits_by_4000 | 1 | -2 | -2 | -2 | 1 | n/a | s101:-2 |
| deposits_by_8000 | 1 | 1 | 1 | 1 | 1 | n/a | s101:1 |
| calls | 1 | 889 | 889 | 889 | 1 | n/a | s101:889 |
| tokens_prompt | 1 | -11052103 | -11052103 | -11052103 | 1 | n/a | s101:-11052103 |
| tokens_cached | 1 | -6269097 | -6269097 | -6269097 | 1 | n/a | s101:-6269097 |
| tokens_cache_write | 1 | -4784784 | -4784784 | -4784784 | 1 | n/a | s101:-4784784 |
| tokens_completion | 1 | 43554 | 43554 | 43554 | 1 | n/a | s101:43554 |
| cached_fraction | 1 | 0.070 | 0.070 | 0.070 | 1 | n/a | s101:0.070 |
| cost_usd | 1 | -13.9585 | -13.9585 | -13.9585 | 1 | n/a | s101:-13.9585 |
| cost_usd_legacy_flat | 1 | -27.1947 | -27.1947 | -27.1947 | 1 | n/a | s101:-27.1947 |
| resets | 1 | 111 | 111 | 111 | 1 | n/a | s101:111 |
| output_cap_retries | 1 | 0 | 0 | 0 | 0 | n/a | s101:0 |
| latency_p50_ms | 1 | -166 | -166 | -166 | 1 | n/a | s101:-166 |
| latency_p95_ms | 1 | -363.2 | -363.2 | -363.2 | 1 | n/a | s101:-363.2 |

### C: replay arm

| metric | n | mean_diff | per-seed |
|---|---|---|---|
| latency_replay_total_ticks | 1 | 1826 | s101:10477 vs 8651 |
| ticks_per_call | 1 | -0.4 | s101:3.2 vs 3.6 |
| latency_p50_ms | 1 | -166 | s101:1186.9 vs 1352.9 |

### C: verdict INSUFFICIENT_PAIRS (n=1)

Minimum pairs for a FLAG: 3.

| rule | verdict | n | all_same_sign | all_exceed | threshold | magnitudes |
|---|---|---|---|---|---|---|
| survival_fraction | INSUFFICIENT_PAIRS (n=1) | 1 | True | True | abs 0.1 | 0.104 |
| deposits_by_4000 | INSUFFICIENT_PAIRS (n=1) | 1 | True | False | rel 0.25 | 0.182 |
| deposits_by_8000 | INSUFFICIENT_PAIRS (n=1) | 1 | True | False | rel 0.25 | 0.042 |
| decision_efficiency | INSUFFICIENT_PAIRS (n=1) | 1 | True | False | abs 0.1 | 0.017 |
| replay_latency_p50 | PASS | 1 | - | - | rel 0.15 | 1353 -> 1187 ms (-12.3%) |

