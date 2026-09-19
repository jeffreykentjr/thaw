# Cross-source verification

Episodes checked: 2245

## Scripted survival ticks: RESULT_JSON == summary; bin reaches the terminal tick

Compared: 1627; mismatches: 0

Bin records past the terminal tick (bin_last_tick - survival_ticks): min 0, median 1, p95 9, max 26; features are computed on records with tick <= survival_ticks.

## Bin goods cumsum == summary deposits_total

Compared: 1598; mismatches: 1

| episode | detail |
|---|---|
| misc/econ-screen-v1/econ_screen_v1/heuristic_E133B50_k4/heuristic_E133B50_k4_s2_a1 | bin=175 summary=176 |

## Trace successful deposits == bin goods

Compared: 606; mismatches: 0

## Trace buffer_snapshot.integrity at tick_after == bin base_health (1e-3)

Compared: 599; mismatches: 22

Mean per-episode agreement: 1.000

| episode | detail |
|---|---|
| corrected/phase12_llm_1x_v1/luna_L0_paused/luna_L0_paused_s9_a1 | agreement=0.996 max_abs_diff=0.100 rows=269 |
| corrected/phase12_llm_1x_v1/luna_L0_replay_f1/luna_L0_replay_f1_s10_a1 | agreement=0.998 max_abs_diff=0.100 rows=1092 |
| corrected/phase12_llm_1x_v1/luna_L0_replay_f1/luna_L0_replay_f1_s2_a8 | agreement=0.999 max_abs_diff=0.100 rows=789 |
| corrected/phase12_llm_1x_v1/luna_L1_replay_f1/luna_L1_replay_f1_s10_a1 | agreement=0.998 max_abs_diff=0.100 rows=1214 |
| corrected/phase12_llm_1x_v1/luna_L1_replay_f1/luna_L1_replay_f1_s1_a1 | agreement=0.998 max_abs_diff=0.100 rows=571 |
| corrected/phase12_llm_1x_v1/luna_L1_replay_f1/luna_L1_replay_f1_s1_a8 | agreement=0.997 max_abs_diff=0.100 rows=391 |
| corrected/phase12_llm_1x_v1/luna_L1_replay_f1/luna_L1_replay_f1_s3_a1 | agreement=0.998 max_abs_diff=0.100 rows=447 |
| corrected/phase12_llm_1x_v1/luna_L1_replay_f1/luna_L1_replay_f1_s4_a1 | agreement=0.999 max_abs_diff=0.100 rows=995 |
| corrected/phase12_llm_1x_v1/luna_L1_replay_f1/luna_L1_replay_f1_s7_a1 | agreement=0.999 max_abs_diff=0.100 rows=928 |
| corrected/phase12_llm_1x_v1/terra_L0_replay_f1/terra_L0_replay_f1_s10_a1 | agreement=0.999 max_abs_diff=0.100 rows=1599 |
| corrected/phase12_llm_1x_v1/terra_L1_replay_f1/terra_L1_replay_f1_s10_a1 | agreement=0.998 max_abs_diff=0.100 rows=1227 |
| corrected/phase12_llm_1x_v1/terra_L1_replay_f1/terra_L1_replay_f1_s8_a1 | agreement=0.998 max_abs_diff=0.100 rows=1260 |
| corrected/phase12_llm_1x_v1/terra_L1_replay_f1/terra_L1_replay_f1_s9_a1 | agreement=0.999 max_abs_diff=0.100 rows=979 |
| misc/econ-probe-luna-rate-hard/econ_probe_luna-rate-hard/luna_E160S130B50_replay_f3/luna_E160S130B50_replay_f3_s0_a1 | agreement=0.997 max_abs_diff=1.900 rows=1002 |
| misc/env-nemotron/env_nemotron/nemotron_THAW_replay_f3/nemotron_THAW_replay_f3_s0_a2 | agreement=0.997 max_abs_diff=0.100 rows=320 |
| misc/seed-dose_16/seed_dose_16/terra_THAW_replay_f4/terra_THAW_replay_f4_s203_a1 | agreement=0.999 max_abs_diff=0.200 rows=695 |
| misc/seed-dose_8b/seed_dose_8b/terra_THAW_replay_f3/terra_THAW_replay_f3_s204_a1 | agreement=0.999 max_abs_diff=0.700 rows=1444 |
| misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s206_a1 | agreement=0.999 max_abs_diff=0.100 rows=872 |
| misc/seed-p_luna_inj4/seed_p_luna_inj4/luna_LATSTRESS_injected/luna_LATSTRESS_injected_s201_a1 | agreement=0.998 max_abs_diff=0.300 rows=495 |
| misc/seed-p_luna_inj4/seed_p_luna_inj4/luna_LATSTRESS_injected/luna_LATSTRESS_injected_s203_a1 | agreement=0.998 max_abs_diff=1.050 rows=517 |
| misc/seed-p_luna_inj4/seed_p_luna_inj4/luna_LATSTRESS_injected/luna_LATSTRESS_injected_s205_a1 | agreement=0.998 max_abs_diff=0.450 rows=526 |
| misc/seed-t1_nemo_env/seed_t1_nemo_env/nemotron_FLOODR3_replay_f3/nemotron_FLOODR3_replay_f3_s201_a1 | agreement=0.995 max_abs_diff=0.100 rows=215 |

## Observed agent.zone vs geometry-inferred zone (episodes below 0.98 listed)

Compared: 506; mismatches: 0

Mean per-episode agreement: 1.000

## Log OBS positions vs bin positions (within 1 unit; scripted logs)

Compared: 1627; mismatches: 0

## Summary decision_turns and latency_p50 recomputed from trace

Compared: 511; mismatches: 0

## Scripted cv=0 cells: bin hashes across seeds

file = sha256 of the .bin file (includes wall_time_ms, sim_time, decision_latency_us); content = sha256 of the behavior arrays only (ticks, actions, positions, energy, goods, base_health, routes, nodes, thaw) over ticks <= survival_ticks.

| batch | config | controller | K | seeds | distinct file hashes | distinct content hashes |
|---|---|---|---:|---:|---:|---:|
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | dp_replay | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | heuristic | 16 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | heuristic | 32 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | heuristic | 64 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | heuristic | 8 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | heuristic | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | heuristic_cw | 16 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | heuristic_cw | 32 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | heuristic_cw | 64 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | heuristic_cw | 8 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m133_b50_1x | heuristic_cw | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | dp_replay | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | heuristic | 16 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | heuristic | 32 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | heuristic | 64 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | heuristic | 8 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | heuristic | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | heuristic_cw | 16 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | heuristic_cw | 32 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | heuristic_cw | 64 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | heuristic_cw | 8 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | econ_m160_s130_b50_1x | heuristic_cw | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | flood_r3bypass_1x | heuristic | 16 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | flood_r3bypass_1x | heuristic | 32 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | flood_r3bypass_1x | heuristic | 8 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | flood_r3bypass_1x | heuristic | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | flood_r3bypass_1x | heuristic_cw | 16 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | flood_r3bypass_1x | heuristic_cw | 32 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | flood_r3bypass_1x | heuristic_cw | 8 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | flood_r3bypass_1x | heuristic_cw | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | latstress_1x | dp_replay | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | latstress_1x | heuristic | 13 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | latstress_1x | heuristic | 22 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | latstress_1x | heuristic | 24 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | latstress_1x | heuristic | 32 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | latstress_1x | heuristic | 4 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | latstress_1x | heuristic | 7 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | latstress_1x | heuristic | 8 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | latstress_1x | heuristic | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | level0_1x | heuristic | 24 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | level0_1x | heuristic | 8 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | level0_1x | heuristic | 96 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | level0_1x | heuristic | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | thaw_econ133_1x | dp_replay | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | thaw_econ133_1x | heuristic | 16 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | thaw_econ133_1x | heuristic | 32 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | thaw_econ133_1x | heuristic | 8 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | thaw_econ133_1x | heuristic | None | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | thaw_econ133_1x | heuristic_cw | 16 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | thaw_econ133_1x | heuristic_cw | 32 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | thaw_econ133_1x | heuristic_cw | 8 | 3 | 3 | 1 |
| local/behavior_heuristic_ref_v1 | thaw_econ133_1x | heuristic_cw | None | 3 | 3 | 1 |

## Source availability (stratum, bin, trace, log)

- ('llm', False, True, True): 12
- ('llm', True, True, True): 606
- ('scripted', True, False, True): 1627
