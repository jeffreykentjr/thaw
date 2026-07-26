# NeurIPS Rebuttal Evidence

## Archived matched zero-shot runs

| Model/run | n | Reward | Survival | Deposits | Invalid |
|---|---:|---:|---:|---:|---:|
| Qwen/Qwen3.5-27B / 20260503T162310Z | 10 | 52.18 | 23673 | 122.2 | 25.6 |
| Qwen/Qwen3.5-27B / 20260504T064526Z | 10 | 47.07 | 22344 | 112.2 | 13.6 |
| Qwen/Qwen3.5-4B / 20260503T162356Z | 10 | 17.55 | 14802 | 44.4 | 141.0 |

## Actual archived inference gaps

| Run | n | Median ticks | Median p95 ticks | Median seconds |
|---|---:|---:|---:|---:|
| qwen_qwen3p5_27b__route_interconnected__3p0hz__20260503T162310Z | 10 | 16.0 | 34.5 | 5.33 |
| qwen_qwen3p5_27b__route_interconnected__3p0hz__20260504T064526Z | 10 | 18.0 | 38.0 | 6.00 |
| qwen_qwen3p5_4b__route_interconnected__3p0hz__20260503T162356Z | 10 | 13.0 | 30.0 | 4.33 |

## Final RL policy outcomes

| Run | step | n | wins | mean survival | range | horizon |
|---|---:|---:|---:|---:|---:|---:|
| qwen_qwen3p5_4b__route_interconnected__3p0hz__20260503T162356Z | 9 | 10 | 0 | 13212 | 9193-18805 | 36000 |
| qwen_qwen3p5_4b__route_phased__4p0hz__20260501T182413Z | 9 | 15 | 0 | 4509 | 4022-5436 | 18000 |

## Frontier groups

| Condition | n | wins (Wilson 95%) | last tick | reward | deposits | invalid rate | latency p50 ms | equiv ticks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_4hz_continuous | 3 | 0 ([0.00, 0.56]) | 129.7 | 0.00 | 0.0 | 0.000 | 1494.7 | 6.0 |
| luna_4hz_synchronous | 3 | 0 ([0.00, 0.56]) | 1676.0 | 1.38 | 3.0 | 0.000 | 1443.0 | 5.8 |
| luna_60hz_complete | 5 | 0 ([0.00, 0.43]) | 4557.8 | 1.15 | 2.2 | 0.000 | 1452.1 | 87.1 |
| qwen4b_4hz_continuous | 3 | 0 ([0.00, 0.56]) | 638.0 | 0.11 | 0.0 | 0.000 | 8050.5 | 32.2 |
| qwen4b_4hz_synchronous | 3 | 0 ([0.00, 0.56]) | 1988.3 | 1.26 | 2.7 | 0.000 | 5630.3 | 22.5 |
| qwen4b_60hz_complete | 5 | 0 ([0.00, 0.43]) | 3964.0 | -0.24 | 0.0 | 0.000 | 6359.1 | 381.5 |
| terra_2hz_continuous | 3 | 0 ([0.00, 0.56]) | 65.3 | 0.00 | 0.0 | 0.033 | 1367.0 | 2.7 |
| terra_4hz_continuous | 3 | 0 ([0.00, 0.56]) | 114.3 | 0.00 | 0.0 | 0.000 | 1397.0 | 5.6 |
| terra_4hz_synchronous | 3 | 0 ([0.00, 0.56]) | 1575.0 | 1.40 | 3.0 | 0.017 | 1346.5 | 5.4 |
| terra_60hz_complete | 5 | 0 ([0.00, 0.43]) | 4514.8 | 1.81 | 4.2 | 0.017 | 1233.8 | 74.0 |
| terra_60hz_synchronous_complete | 3 | 0 ([0.00, 0.56]) | 4964.3 | 6.15 | 13.0 | 0.019 | 1453.6 | 87.2 |
| terra_8hz_continuous | 3 | 0 ([0.00, 0.56]) | 221.0 | 0.03 | 0.0 | 0.000 | 1331.0 | 10.6 |
| terra_interconnected_3hz | 3 | 0 ([0.00, 0.56]) | 456.0 | 0.74 | 1.0 | 0.013 | 1391.5 | 4.2 |
| terra_medium_4hz | 3 | 0 ([0.00, 0.56]) | 146.3 | 0.00 | 0.0 | 0.000 | 1613.3 | 6.5 |
| terra_sop_60hz_complete | 1 | 0 ([0.00, 0.79]) | 4729.0 | 1.47 | 3.0 | 0.000 | 1390.7 | 83.4 |
| terra_sop_60hz_synchronous_complete | 1 | 0 ([0.00, 0.79]) | 5263.0 | 5.42 | 11.0 | 0.029 | 1620.5 | 97.2 |

## Scripted boundary cells

| Controller/config/mode | K | cv | n | wins | Wilson 95% | survival |
|---|---:|---:|---:|---:|---:|---:|
| dp_replay/route_interconnected/exhaustive | 30 | 0.00 | 30 | 28 | [0.79, 0.98] | 36000 |
| dp_replay/route_interconnected/exhaustive | 30 | 0.25 | 30 | 25 | [0.66, 0.93] | 36000 |
| dp_replay/route_interconnected/exhaustive | 30 | 0.50 | 30 | 19 | [0.46, 0.78] | 35999 |
| dp_replay/route_interconnected/exhaustive | 30 | 0.75 | 30 | 26 | [0.70, 0.95] | 35999 |
| dp_replay/route_interconnected/exhaustive | 30 | 1.00 | 30 | 26 | [0.70, 0.95] | 36000 |
| dp_replay/route_interconnected/exhaustive | 40 | 0.00 | 30 | 0 | [0.00, 0.11] | 35368 |
| dp_replay/route_interconnected/exhaustive | 40 | 0.25 | 30 | 2 | [0.02, 0.21] | 35375 |
| dp_replay/route_interconnected/exhaustive | 40 | 0.50 | 30 | 2 | [0.02, 0.21] | 34821 |
| dp_replay/route_interconnected/exhaustive | 40 | 0.75 | 30 | 0 | [0.00, 0.11] | 32380 |
| dp_replay/route_interconnected/exhaustive | 40 | 1.00 | 30 | 0 | [0.00, 0.11] | 27307 |
| dp_replay/route_interconnected/exhaustive | 50 | 0.00 | 30 | 0 | [0.00, 0.11] | 23740 |
| dp_replay/route_interconnected/exhaustive | 50 | 0.25 | 30 | 0 | [0.00, 0.11] | 23867 |
| dp_replay/route_interconnected/exhaustive | 50 | 0.50 | 30 | 0 | [0.00, 0.11] | 23780 |
| dp_replay/route_interconnected/exhaustive | 50 | 0.75 | 30 | 0 | [0.00, 0.11] | 22971 |
| dp_replay/route_interconnected/exhaustive | 50 | 1.00 | 30 | 0 | [0.00, 0.11] | 22224 |
| dp_replay/route_interconnected/first_feasible | 20 | 0.00 | 30 | 30 | [0.89, 1.00] | 36000 |
| dp_replay/route_interconnected/first_feasible | 20 | 0.25 | 30 | 28 | [0.79, 0.98] | 36000 |
| dp_replay/route_interconnected/first_feasible | 20 | 0.50 | 30 | 26 | [0.70, 0.95] | 36000 |
| dp_replay/route_interconnected/first_feasible | 20 | 0.75 | 30 | 29 | [0.83, 0.99] | 36000 |
| dp_replay/route_interconnected/first_feasible | 20 | 1.00 | 30 | 26 | [0.70, 0.95] | 35999 |
| dp_replay/route_interconnected/first_feasible | 30 | 0.00 | 30 | 25 | [0.66, 0.93] | 36000 |
| dp_replay/route_interconnected/first_feasible | 30 | 0.25 | 30 | 27 | [0.74, 0.97] | 36000 |
| dp_replay/route_interconnected/first_feasible | 30 | 0.50 | 30 | 21 | [0.52, 0.83] | 35999 |
| dp_replay/route_interconnected/first_feasible | 30 | 0.75 | 30 | 23 | [0.59, 0.88] | 36000 |
| dp_replay/route_interconnected/first_feasible | 30 | 1.00 | 30 | 23 | [0.59, 0.88] | 36000 |
| dp_replay/route_interconnected/first_feasible | 40 | 0.00 | 30 | 0 | [0.00, 0.11] | 29653 |
| dp_replay/route_interconnected/first_feasible | 40 | 0.25 | 30 | 0 | [0.00, 0.11] | 29202 |
| dp_replay/route_interconnected/first_feasible | 40 | 0.50 | 30 | 0 | [0.00, 0.11] | 28146 |
| dp_replay/route_interconnected/first_feasible | 40 | 0.75 | 30 | 0 | [0.00, 0.11] | 27210 |
| dp_replay/route_interconnected/first_feasible | 40 | 1.00 | 30 | 0 | [0.00, 0.11] | 26382 |
| dp_replay/route_phased/exhaustive | 0 | 0.00 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/exhaustive | 20 | 0.00 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/exhaustive | 20 | 0.25 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/exhaustive | 20 | 0.50 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/exhaustive | 20 | 0.75 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/exhaustive | 20 | 1.00 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/exhaustive | 30 | 0.00 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/exhaustive | 30 | 0.25 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/exhaustive | 30 | 0.50 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/exhaustive | 30 | 0.75 | 30 | 26 | [0.70, 0.95] | 17439 |
| dp_replay/route_phased/exhaustive | 30 | 1.00 | 30 | 5 | [0.07, 0.34] | 14567 |
| dp_replay/route_phased/exhaustive | 40 | 0.00 | 30 | 0 | [0.00, 0.11] | 13795 |
| dp_replay/route_phased/exhaustive | 40 | 0.25 | 30 | 0 | [0.00, 0.11] | 13789 |
| dp_replay/route_phased/exhaustive | 40 | 0.50 | 30 | 0 | [0.00, 0.11] | 13667 |
| dp_replay/route_phased/exhaustive | 40 | 0.75 | 30 | 0 | [0.00, 0.11] | 13169 |
| dp_replay/route_phased/exhaustive | 40 | 1.00 | 30 | 0 | [0.00, 0.11] | 11804 |
| dp_replay/route_phased/first_feasible | 0 | 0.00 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/first_feasible | 10 | 0.00 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/first_feasible | 10 | 0.25 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/first_feasible | 10 | 0.50 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/first_feasible | 10 | 0.75 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/first_feasible | 10 | 1.00 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/first_feasible | 20 | 0.00 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/first_feasible | 20 | 0.25 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/first_feasible | 20 | 0.50 | 30 | 30 | [0.89, 1.00] | 18000 |
| dp_replay/route_phased/first_feasible | 20 | 0.75 | 30 | 24 | [0.63, 0.90] | 17486 |
| dp_replay/route_phased/first_feasible | 20 | 1.00 | 30 | 5 | [0.07, 0.34] | 15568 |
| dp_replay/route_phased/first_feasible | 30 | 0.00 | 30 | 0 | [0.00, 0.11] | 13926 |
| dp_replay/route_phased/first_feasible | 30 | 0.25 | 30 | 0 | [0.00, 0.11] | 13712 |
| dp_replay/route_phased/first_feasible | 30 | 0.50 | 30 | 0 | [0.00, 0.11] | 12858 |
| dp_replay/route_phased/first_feasible | 30 | 0.75 | 30 | 0 | [0.00, 0.11] | 12068 |
| dp_replay/route_phased/first_feasible | 30 | 1.00 | 30 | 0 | [0.00, 0.11] | 11002 |
| heuristic/route_interconnected/- | 10 | 0.00 | 30 | 30 | [0.89, 1.00] | 36000 |
| heuristic/route_interconnected/- | 10 | 0.25 | 30 | 29 | [0.83, 0.99] | 36000 |
| heuristic/route_interconnected/- | 10 | 0.50 | 30 | 30 | [0.89, 1.00] | 36000 |
| heuristic/route_interconnected/- | 10 | 0.75 | 30 | 30 | [0.89, 1.00] | 36000 |
| heuristic/route_interconnected/- | 10 | 1.00 | 30 | 29 | [0.83, 0.99] | 36000 |
| heuristic/route_interconnected/- | 20 | 0.00 | 30 | 30 | [0.89, 1.00] | 36000 |
| heuristic/route_interconnected/- | 20 | 0.25 | 30 | 30 | [0.89, 1.00] | 36000 |
| heuristic/route_interconnected/- | 20 | 0.50 | 30 | 27 | [0.74, 0.97] | 35974 |
| heuristic/route_interconnected/- | 20 | 0.75 | 30 | 14 | [0.30, 0.64] | 35613 |
| heuristic/route_interconnected/- | 20 | 1.00 | 30 | 0 | [0.00, 0.11] | 33641 |
| heuristic/route_interconnected/- | 30 | 0.00 | 30 | 0 | [0.00, 0.11] | 29040 |
| heuristic/route_interconnected/- | 30 | 0.25 | 30 | 0 | [0.00, 0.11] | 28294 |
| heuristic/route_interconnected/- | 30 | 0.50 | 30 | 0 | [0.00, 0.11] | 27859 |
| heuristic/route_interconnected/- | 30 | 0.75 | 30 | 0 | [0.00, 0.11] | 26914 |
| heuristic/route_interconnected/- | 30 | 1.00 | 30 | 0 | [0.00, 0.11] | 25381 |
| heuristic/route_phased/- | 0 | 0.00 | 30 | 0 | [0.00, 0.11] | 11841 |
| heuristic/route_phased/- | 10 | 0.00 | 30 | 30 | [0.89, 1.00] | 18000 |
| heuristic/route_phased/- | 10 | 0.25 | 30 | 30 | [0.89, 1.00] | 18000 |
| heuristic/route_phased/- | 10 | 0.50 | 30 | 30 | [0.89, 1.00] | 18000 |
| heuristic/route_phased/- | 10 | 0.75 | 30 | 27 | [0.74, 0.97] | 17973 |
| heuristic/route_phased/- | 10 | 1.00 | 30 | 17 | [0.39, 0.73] | 17882 |
| heuristic/route_phased/- | 20 | 0.00 | 30 | 0 | [0.00, 0.11] | 13753 |
| heuristic/route_phased/- | 20 | 0.25 | 30 | 1 | [0.01, 0.17] | 15858 |
| heuristic/route_phased/- | 20 | 0.50 | 30 | 0 | [0.00, 0.11] | 15741 |
| heuristic/route_phased/- | 20 | 0.75 | 30 | 1 | [0.01, 0.17] | 13989 |
| heuristic/route_phased/- | 20 | 1.00 | 30 | 0 | [0.00, 0.11] | 12647 |

## One-factor route_phased ablations

| Variant | K | n | wins | Wilson 95% | survival |
|---|---:|---:|---:|---:|---:|
| route_phased_rebuttal_4scientists | 0 | 30 | 30 | [0.89, 1.00] | 18000 |
| route_phased_rebuttal_4scientists | 10 | 30 | 30 | [0.89, 1.00] | 18000 |
| route_phased_rebuttal_richer_graph | 0 | 30 | 0 | [0.00, 0.11] | 11841 |
| route_phased_rebuttal_richer_graph | 10 | 30 | 30 | [0.89, 1.00] | 18000 |
| route_phased_rebuttal_symmetric_drains | 0 | 30 | 0 | [0.00, 0.11] | 17663 |
| route_phased_rebuttal_symmetric_drains | 10 | 30 | 30 | [0.89, 1.00] | 18000 |

## Seed-count sensitivity

| Controller/config/mode | K | cv | n | wins | Wilson 95% |
|---|---:|---:|---:|---:|---:|
| dp_replay/route_interconnected/exhaustive | 30 | 0.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.00 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.00 | 30 | 28 | [0.79, 0.98] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.25 | 5 | 4 | [0.38, 0.96] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.25 | 10 | 6 | [0.31, 0.83] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.25 | 20 | 16 | [0.58, 0.92] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.25 | 30 | 25 | [0.66, 0.93] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.50 | 5 | 3 | [0.23, 0.88] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.50 | 10 | 3 | [0.11, 0.60] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.50 | 20 | 10 | [0.30, 0.70] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.50 | 30 | 19 | [0.46, 0.78] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.75 | 5 | 4 | [0.38, 0.96] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.75 | 10 | 9 | [0.60, 0.98] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.75 | 20 | 18 | [0.70, 0.97] |
| dp_replay/route_interconnected/exhaustive | 30 | 0.75 | 30 | 26 | [0.70, 0.95] |
| dp_replay/route_interconnected/exhaustive | 30 | 1.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_interconnected/exhaustive | 30 | 1.00 | 10 | 9 | [0.60, 0.98] |
| dp_replay/route_interconnected/exhaustive | 30 | 1.00 | 20 | 17 | [0.64, 0.95] |
| dp_replay/route_interconnected/exhaustive | 30 | 1.00 | 30 | 26 | [0.70, 0.95] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.00 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.00 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.00 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.00 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.25 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.25 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.25 | 20 | 1 | [0.01, 0.24] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.25 | 30 | 2 | [0.02, 0.21] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.50 | 5 | 1 | [0.04, 0.62] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.50 | 10 | 1 | [0.02, 0.40] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.50 | 20 | 2 | [0.03, 0.30] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.50 | 30 | 2 | [0.02, 0.21] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.75 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.75 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.75 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/exhaustive | 40 | 0.75 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/exhaustive | 40 | 1.00 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/exhaustive | 40 | 1.00 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/exhaustive | 40 | 1.00 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/exhaustive | 40 | 1.00 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.00 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.00 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.00 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.00 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.25 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.25 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.25 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.25 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.50 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.50 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.50 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.50 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.75 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.75 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.75 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/exhaustive | 50 | 0.75 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/exhaustive | 50 | 1.00 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/exhaustive | 50 | 1.00 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/exhaustive | 50 | 1.00 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/exhaustive | 50 | 1.00 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.00 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.00 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.25 | 5 | 4 | [0.38, 0.96] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.25 | 10 | 9 | [0.60, 0.98] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.25 | 20 | 19 | [0.76, 0.99] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.25 | 30 | 28 | [0.79, 0.98] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.50 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.50 | 10 | 9 | [0.60, 0.98] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.50 | 20 | 18 | [0.70, 0.97] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.50 | 30 | 26 | [0.70, 0.95] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.75 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.75 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.75 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_interconnected/first_feasible | 20 | 0.75 | 30 | 29 | [0.83, 0.99] |
| dp_replay/route_interconnected/first_feasible | 20 | 1.00 | 5 | 4 | [0.38, 0.96] |
| dp_replay/route_interconnected/first_feasible | 20 | 1.00 | 10 | 8 | [0.49, 0.94] |
| dp_replay/route_interconnected/first_feasible | 20 | 1.00 | 20 | 18 | [0.70, 0.97] |
| dp_replay/route_interconnected/first_feasible | 20 | 1.00 | 30 | 26 | [0.70, 0.95] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.00 | 20 | 18 | [0.70, 0.97] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.00 | 30 | 25 | [0.66, 0.93] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.25 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.25 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.25 | 20 | 18 | [0.70, 0.97] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.25 | 30 | 27 | [0.74, 0.97] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.50 | 5 | 2 | [0.12, 0.77] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.50 | 10 | 7 | [0.40, 0.89] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.50 | 20 | 15 | [0.53, 0.89] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.50 | 30 | 21 | [0.52, 0.83] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.75 | 5 | 4 | [0.38, 0.96] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.75 | 10 | 8 | [0.49, 0.94] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.75 | 20 | 18 | [0.70, 0.97] |
| dp_replay/route_interconnected/first_feasible | 30 | 0.75 | 30 | 23 | [0.59, 0.88] |
| dp_replay/route_interconnected/first_feasible | 30 | 1.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_interconnected/first_feasible | 30 | 1.00 | 10 | 9 | [0.60, 0.98] |
| dp_replay/route_interconnected/first_feasible | 30 | 1.00 | 20 | 17 | [0.64, 0.95] |
| dp_replay/route_interconnected/first_feasible | 30 | 1.00 | 30 | 23 | [0.59, 0.88] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.00 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.00 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.00 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.00 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.25 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.25 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.25 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.25 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.50 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.50 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.50 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.50 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.75 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.75 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.75 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/first_feasible | 40 | 0.75 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_interconnected/first_feasible | 40 | 1.00 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_interconnected/first_feasible | 40 | 1.00 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_interconnected/first_feasible | 40 | 1.00 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_interconnected/first_feasible | 40 | 1.00 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_phased/exhaustive | 0 | 0.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/exhaustive | 0 | 0.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/exhaustive | 0 | 0.00 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/exhaustive | 0 | 0.00 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.00 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.00 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.25 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.25 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.25 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.25 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.50 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.50 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.50 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.50 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.75 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.75 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.75 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 0.75 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 1.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 1.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 1.00 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/exhaustive | 20 | 1.00 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.00 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.00 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.25 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.25 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.25 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.25 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.50 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.50 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.50 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.50 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.75 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.75 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/exhaustive | 30 | 0.75 | 20 | 18 | [0.70, 0.97] |
| dp_replay/route_phased/exhaustive | 30 | 0.75 | 30 | 26 | [0.70, 0.95] |
| dp_replay/route_phased/exhaustive | 30 | 1.00 | 5 | 2 | [0.12, 0.77] |
| dp_replay/route_phased/exhaustive | 30 | 1.00 | 10 | 4 | [0.17, 0.69] |
| dp_replay/route_phased/exhaustive | 30 | 1.00 | 20 | 4 | [0.08, 0.42] |
| dp_replay/route_phased/exhaustive | 30 | 1.00 | 30 | 5 | [0.07, 0.34] |
| dp_replay/route_phased/exhaustive | 40 | 0.00 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_phased/exhaustive | 40 | 0.00 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_phased/exhaustive | 40 | 0.00 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_phased/exhaustive | 40 | 0.00 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_phased/exhaustive | 40 | 0.25 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_phased/exhaustive | 40 | 0.25 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_phased/exhaustive | 40 | 0.25 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_phased/exhaustive | 40 | 0.25 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_phased/exhaustive | 40 | 0.50 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_phased/exhaustive | 40 | 0.50 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_phased/exhaustive | 40 | 0.50 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_phased/exhaustive | 40 | 0.50 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_phased/exhaustive | 40 | 0.75 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_phased/exhaustive | 40 | 0.75 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_phased/exhaustive | 40 | 0.75 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_phased/exhaustive | 40 | 0.75 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_phased/exhaustive | 40 | 1.00 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_phased/exhaustive | 40 | 1.00 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_phased/exhaustive | 40 | 1.00 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_phased/exhaustive | 40 | 1.00 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_phased/first_feasible | 0 | 0.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/first_feasible | 0 | 0.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/first_feasible | 0 | 0.00 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/first_feasible | 0 | 0.00 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.00 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.00 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.25 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.25 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.25 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.25 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.50 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.50 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.50 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.50 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.75 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.75 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.75 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 0.75 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 1.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 1.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 1.00 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/first_feasible | 10 | 1.00 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.00 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.00 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.00 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.00 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.25 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.25 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.25 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.25 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.50 | 5 | 5 | [0.57, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.50 | 10 | 10 | [0.72, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.50 | 20 | 20 | [0.84, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.50 | 30 | 30 | [0.89, 1.00] |
| dp_replay/route_phased/first_feasible | 20 | 0.75 | 5 | 4 | [0.38, 0.96] |
| dp_replay/route_phased/first_feasible | 20 | 0.75 | 10 | 9 | [0.60, 0.98] |
| dp_replay/route_phased/first_feasible | 20 | 0.75 | 20 | 17 | [0.64, 0.95] |
| dp_replay/route_phased/first_feasible | 20 | 0.75 | 30 | 24 | [0.63, 0.90] |
| dp_replay/route_phased/first_feasible | 20 | 1.00 | 5 | 2 | [0.12, 0.77] |
| dp_replay/route_phased/first_feasible | 20 | 1.00 | 10 | 2 | [0.06, 0.51] |
| dp_replay/route_phased/first_feasible | 20 | 1.00 | 20 | 4 | [0.08, 0.42] |
| dp_replay/route_phased/first_feasible | 20 | 1.00 | 30 | 5 | [0.07, 0.34] |
| dp_replay/route_phased/first_feasible | 30 | 0.00 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_phased/first_feasible | 30 | 0.00 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_phased/first_feasible | 30 | 0.00 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_phased/first_feasible | 30 | 0.00 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_phased/first_feasible | 30 | 0.25 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_phased/first_feasible | 30 | 0.25 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_phased/first_feasible | 30 | 0.25 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_phased/first_feasible | 30 | 0.25 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_phased/first_feasible | 30 | 0.50 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_phased/first_feasible | 30 | 0.50 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_phased/first_feasible | 30 | 0.50 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_phased/first_feasible | 30 | 0.50 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_phased/first_feasible | 30 | 0.75 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_phased/first_feasible | 30 | 0.75 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_phased/first_feasible | 30 | 0.75 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_phased/first_feasible | 30 | 0.75 | 30 | 0 | [0.00, 0.11] |
| dp_replay/route_phased/first_feasible | 30 | 1.00 | 5 | 0 | [0.00, 0.43] |
| dp_replay/route_phased/first_feasible | 30 | 1.00 | 10 | 0 | [0.00, 0.28] |
| dp_replay/route_phased/first_feasible | 30 | 1.00 | 20 | 0 | [0.00, 0.16] |
| dp_replay/route_phased/first_feasible | 30 | 1.00 | 30 | 0 | [0.00, 0.11] |
| heuristic/route_interconnected/- | 10 | 0.00 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.00 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.00 | 20 | 20 | [0.84, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.00 | 30 | 30 | [0.89, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.25 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.25 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.25 | 20 | 20 | [0.84, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.25 | 30 | 29 | [0.83, 0.99] |
| heuristic/route_interconnected/- | 10 | 0.50 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.50 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.50 | 20 | 20 | [0.84, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.50 | 30 | 30 | [0.89, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.75 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.75 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.75 | 20 | 20 | [0.84, 1.00] |
| heuristic/route_interconnected/- | 10 | 0.75 | 30 | 30 | [0.89, 1.00] |
| heuristic/route_interconnected/- | 10 | 1.00 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_interconnected/- | 10 | 1.00 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_interconnected/- | 10 | 1.00 | 20 | 20 | [0.84, 1.00] |
| heuristic/route_interconnected/- | 10 | 1.00 | 30 | 29 | [0.83, 0.99] |
| heuristic/route_interconnected/- | 20 | 0.00 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_interconnected/- | 20 | 0.00 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_interconnected/- | 20 | 0.00 | 20 | 20 | [0.84, 1.00] |
| heuristic/route_interconnected/- | 20 | 0.00 | 30 | 30 | [0.89, 1.00] |
| heuristic/route_interconnected/- | 20 | 0.25 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_interconnected/- | 20 | 0.25 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_interconnected/- | 20 | 0.25 | 20 | 20 | [0.84, 1.00] |
| heuristic/route_interconnected/- | 20 | 0.25 | 30 | 30 | [0.89, 1.00] |
| heuristic/route_interconnected/- | 20 | 0.50 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_interconnected/- | 20 | 0.50 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_interconnected/- | 20 | 0.50 | 20 | 18 | [0.70, 0.97] |
| heuristic/route_interconnected/- | 20 | 0.50 | 30 | 27 | [0.74, 0.97] |
| heuristic/route_interconnected/- | 20 | 0.75 | 5 | 2 | [0.12, 0.77] |
| heuristic/route_interconnected/- | 20 | 0.75 | 10 | 5 | [0.24, 0.76] |
| heuristic/route_interconnected/- | 20 | 0.75 | 20 | 8 | [0.22, 0.61] |
| heuristic/route_interconnected/- | 20 | 0.75 | 30 | 14 | [0.30, 0.64] |
| heuristic/route_interconnected/- | 20 | 1.00 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_interconnected/- | 20 | 1.00 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_interconnected/- | 20 | 1.00 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_interconnected/- | 20 | 1.00 | 30 | 0 | [0.00, 0.11] |
| heuristic/route_interconnected/- | 30 | 0.00 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_interconnected/- | 30 | 0.00 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_interconnected/- | 30 | 0.00 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_interconnected/- | 30 | 0.00 | 30 | 0 | [0.00, 0.11] |
| heuristic/route_interconnected/- | 30 | 0.25 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_interconnected/- | 30 | 0.25 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_interconnected/- | 30 | 0.25 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_interconnected/- | 30 | 0.25 | 30 | 0 | [0.00, 0.11] |
| heuristic/route_interconnected/- | 30 | 0.50 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_interconnected/- | 30 | 0.50 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_interconnected/- | 30 | 0.50 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_interconnected/- | 30 | 0.50 | 30 | 0 | [0.00, 0.11] |
| heuristic/route_interconnected/- | 30 | 0.75 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_interconnected/- | 30 | 0.75 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_interconnected/- | 30 | 0.75 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_interconnected/- | 30 | 0.75 | 30 | 0 | [0.00, 0.11] |
| heuristic/route_interconnected/- | 30 | 1.00 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_interconnected/- | 30 | 1.00 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_interconnected/- | 30 | 1.00 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_interconnected/- | 30 | 1.00 | 30 | 0 | [0.00, 0.11] |
| heuristic/route_phased/- | 0 | 0.00 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_phased/- | 0 | 0.00 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_phased/- | 0 | 0.00 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_phased/- | 0 | 0.00 | 30 | 0 | [0.00, 0.11] |
| heuristic/route_phased/- | 10 | 0.00 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_phased/- | 10 | 0.00 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_phased/- | 10 | 0.00 | 20 | 20 | [0.84, 1.00] |
| heuristic/route_phased/- | 10 | 0.00 | 30 | 30 | [0.89, 1.00] |
| heuristic/route_phased/- | 10 | 0.25 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_phased/- | 10 | 0.25 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_phased/- | 10 | 0.25 | 20 | 20 | [0.84, 1.00] |
| heuristic/route_phased/- | 10 | 0.25 | 30 | 30 | [0.89, 1.00] |
| heuristic/route_phased/- | 10 | 0.50 | 5 | 5 | [0.57, 1.00] |
| heuristic/route_phased/- | 10 | 0.50 | 10 | 10 | [0.72, 1.00] |
| heuristic/route_phased/- | 10 | 0.50 | 20 | 20 | [0.84, 1.00] |
| heuristic/route_phased/- | 10 | 0.50 | 30 | 30 | [0.89, 1.00] |
| heuristic/route_phased/- | 10 | 0.75 | 5 | 4 | [0.38, 0.96] |
| heuristic/route_phased/- | 10 | 0.75 | 10 | 8 | [0.49, 0.94] |
| heuristic/route_phased/- | 10 | 0.75 | 20 | 18 | [0.70, 0.97] |
| heuristic/route_phased/- | 10 | 0.75 | 30 | 27 | [0.74, 0.97] |
| heuristic/route_phased/- | 10 | 1.00 | 5 | 4 | [0.38, 0.96] |
| heuristic/route_phased/- | 10 | 1.00 | 10 | 6 | [0.31, 0.83] |
| heuristic/route_phased/- | 10 | 1.00 | 20 | 12 | [0.39, 0.78] |
| heuristic/route_phased/- | 10 | 1.00 | 30 | 17 | [0.39, 0.73] |
| heuristic/route_phased/- | 20 | 0.00 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_phased/- | 20 | 0.00 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_phased/- | 20 | 0.00 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_phased/- | 20 | 0.00 | 30 | 0 | [0.00, 0.11] |
| heuristic/route_phased/- | 20 | 0.25 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_phased/- | 20 | 0.25 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_phased/- | 20 | 0.25 | 20 | 1 | [0.01, 0.24] |
| heuristic/route_phased/- | 20 | 0.25 | 30 | 1 | [0.01, 0.17] |
| heuristic/route_phased/- | 20 | 0.50 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_phased/- | 20 | 0.50 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_phased/- | 20 | 0.50 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_phased/- | 20 | 0.50 | 30 | 0 | [0.00, 0.11] |
| heuristic/route_phased/- | 20 | 0.75 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_phased/- | 20 | 0.75 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_phased/- | 20 | 0.75 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_phased/- | 20 | 0.75 | 30 | 1 | [0.01, 0.17] |
| heuristic/route_phased/- | 20 | 1.00 | 5 | 0 | [0.00, 0.43] |
| heuristic/route_phased/- | 20 | 1.00 | 10 | 0 | [0.00, 0.28] |
| heuristic/route_phased/- | 20 | 1.00 | 20 | 0 | [0.00, 0.16] |
| heuristic/route_phased/- | 20 | 1.00 | 30 | 0 | [0.00, 0.11] |
