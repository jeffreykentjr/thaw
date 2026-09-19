# H2: terra's matched-gap advantage on LATSTRESS is spatial division and outage recovery, not batching or observe economy

## Test as run

- LLM cells: terra LATSTRESS replay 8 Hz (keeper, n=10), terra injected 8 Hz (n=3), and luna replay 8 Hz (n=40) for contrast.
- Reference: local/behavior_heuristic_ref_v1 heuristic on LATSTRESS at K in {1,4,7,8,13,22,24,32}, cv=0 (deterministic constants; three seeds, zero variance).
- Matched gap: on the program's axis (median per-decision gap; see gap-axis note) terra 8 Hz sits at 13.2 (realized_gap_median_trace, cell median) so the reference is heuristic K=13 exactly; on the mean axis (realized_mean_gap_summary) it sits at 15.3 and the reference is interpolated between K=13 and K=22. Both are shown.
- luna 8 Hz sits at 19.0 (median axis) / 20.7 (mean axis); reference interpolated at both.
- Metrics: spatial_division_score_bin, same_zone_share_bin, both_at_outpost_share_bin, role_stability_bin, zone_entropy_bin, integrity_dips_bin (outages visible to both strata), offline_events_trace and offline_response_lag_mean_trace (trace, LLM only), gathers_per_trip_bin, items_on_return_mean_trace, observe_share, decision_efficiency_trace, deposits_per_ktick, trips_per_ktick, trip_duration_mean_bin, population_idle_share_bin, per_agent_gap_median_bin, min_buffer_power (trace for LLM, OBS-sampled log for scripted), survival.
- Statistic: mean, median, bootstrap 95 percent CI (2000 resamples); scripted values are constants. Within terra 8 Hz: bootstrap Pearson r of each metric with survival_fraction.

## Table: terra 8 Hz vs heuristic at matched gap (and luna 8 Hz)

| metric | terra replay 8Hz (n10) | terra injected 8Hz (n3) | luna replay 8Hz (n40) | heur K=13 | heur@15.3 (mean axis) | heur@19 (luna median axis) | heur K=22 | heur K=1 |
|---|---|---|---|---|---|---|---|---|
| surv | 0.769 [0.702,0.840] | 0.807 [0.699,0.946] | 0.463 [0.440,0.487] | 0.521 | 0.508 | 0.487 | 0.469 | 1.000 |
| deposits_per_ktick | 15.85 [14.94,16.89] | 17.06 [16.35,17.51] | 9.42 [8.63,10.15] | 17.54 | 15.52 | 12.34 | 9.74 | 42.29 |
| spatial_division_score_bin | 0.729 [0.554,0.876] | 0.587 [0.071,0.960] | 0.722 [0.629,0.810] | 0.000 | 0.000 | 0.000 | 0.000 | 0.013 |
| same_zone_share_bin | 0.397 [0.359,0.433] | 0.315 [0.261,0.358] | 0.518 [0.487,0.556] | 0.874 | 0.878 | 0.883 | 0.888 | 0.660 |
| both_at_outpost_share_bin | 0.384 [0.347,0.421] | 0.306 [0.261,0.358] | 0.491 [0.460,0.526] | 0.581 | 0.571 | 0.555 | 0.542 | 0.563 |
| role_stability_bin | 0.785 [0.565,0.935] | 0.644 [0.333,1.000] | 0.585 [0.444,0.726] | 0.000 | 0.000 | 0.000 | 0.000 | 0.667 |
| zone_entropy_bin | 1.353 [1.306,1.401] | 1.378 [1.351,1.404] | 1.254 [1.173,1.316] | 1.460 | 1.427 | 1.377 | 1.335 | 0.891 |
| integrity_dips_bin | 6.10 [4.90,7.40] | 5.67 [4.00,7.00] | 3.33 [2.95,3.70] | 1.00 | 1.26 | 1.67 | 2.00 | 4.00 |
| integrity_floor_bin | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 | 0.0 | 0.0 | 0.0 | 7.6 |
| offline_events_trace | 7.00 [6.00,8.10] | 6.33 [5.00,9.00] | 4.38 [4.03,4.78] | - | - | - | - | - |
| offline_response_lag_mean_trace | 81.4 [72.0,90.7] | 82.0 [59.1,110.0] | 139.1 [119.3,163.6] | - | - | - | - | - |
| offline_ticks_any_trace | 566.4 [530.2,602.6] | 502.7 [452.0,591.0] | 580.0 [532.2,656.4] | - | - | - | - | - |
| gathers_per_trip_bin | 2.63 [2.29,2.98] | 2.59 [2.15,3.06] | 1.91 [1.67,2.17] | 4.00 | 4.00 | 4.00 | 4.00 | 1.35 |
| items_on_return_mean_trace | 14.7 [13.1,16.5] | 14.5 [13.1,16.9] | 10.2 [8.9,11.5] | - | - | - | - | - |
| observe_share | 0.081 [0.056,0.109] | 0.042 [0.017,0.061] | 0.349 [0.310,0.395] | - | - | - | - | - |
| decision_efficiency_trace | 0.900 [0.873,0.928] | 0.930 [0.914,0.948] | 0.625 [0.584,0.658] | - | - | - | - | - |
| trips_per_ktick | 6.60 [5.99,7.22] | 7.01 [5.90,8.17] | 6.11 [5.51,6.67] | 5.48 | 5.01 | 4.26 | 3.65 | 31.43 |
| trip_duration_mean_bin | 125 [116,135] | 129 [111,149] | 127 [118,138] | 140 | 163 | 199 | 229 | 26 |
| population_idle_share_bin | 0.466 [0.441,0.490] | 0.478 [0.436,0.523] | 0.442 [0.410,0.483] | 0.578 | 0.593 | 0.615 | 0.633 | 0.055 |
| idle_run_p90_bin | 67 [61,74] | 63 [59,68] | 133 [106,179] | 47 | 56 | 71 | 83 | 3 |
| per_agent_gap_median_bin | 35.9 [34.6,37.4] | 35.0 [34.5,35.5] | 43.6 [41.3,46.0] | 26.0 | 30.7 | 38.0 | 44.0 | 8.0 |
| per_agent_gap_mean_bin | 42.8 [41.1,44.3] | 39.4 [37.7,41.3] | 58.2 [55.6,60.9] | 39.0 | 44.8 | 54.1 | 61.6 | 13.4 |
| min_buffer_power_trace | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 5.00 | 3.71 | 1.67 | 0.00 | 0.00 |
| min_lane_buffer_trace | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| failed_pre_per100 | 1.82 [1.27,2.39] | 2.84 [2.46,3.45] | 2.54 [1.61,3.56] | - | - | - | - | - |
| error_rate_trace | 0.036 [0.025,0.048] | 0.057 [0.049,0.069] | 0.051 [0.032,0.071] | - | - | - | - | - |
| far_node_share_bin | 0.029 [0.003,0.069] | 0.011 [0.000,0.034] | 0.006 [0.000,0.016] | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| wasted_return_share_bin | 0.053 [0.024,0.082] | 0.014 [0.000,0.043] | 0.075 [0.052,0.100] | 0.200 | 0.235 | 0.289 | 0.333 | 0.000 |

## Within terra 8 Hz: correlation of each metric with survival_fraction (n=10)

| metric | pearson r | ci95 | n |
|---|---:|---|---:|
| deposits_per_ktick | 0.889 | [0.588, 0.979] | 10 |
| spatial_division_score_bin | 0.320 | [-0.251, 0.813] | 10 |
| same_zone_share_bin | -0.043 | [-0.654, 0.526] | 10 |
| both_at_outpost_share_bin | 0.217 | [-0.421, 0.667] | 10 |
| role_stability_bin | 0.177 | [-0.625, 0.711] | 10 |
| zone_entropy_bin | 0.409 | [-0.229, 0.832] | 10 |
| integrity_dips_bin | -0.056 | [-0.682, 0.407] | 10 |
| offline_events_trace | -0.241 | [-0.796, 0.399] | 10 |
| offline_response_lag_mean_trace | 0.286 | [-0.591, 0.779] | 10 |
| offline_ticks_any_trace | -0.046 | [-0.725, 0.670] | 10 |
| gathers_per_trip_bin | 0.868 | [0.572, 0.978] | 10 |
| items_on_return_mean_trace | 0.779 | [0.355, 0.937] | 10 |
| observe_share | -0.652 | [-0.951, 0.003] | 10 |
| decision_efficiency_trace | 0.624 | [0.036, 0.951] | 10 |
| trips_per_ktick | -0.642 | [-0.929, -0.225] | 10 |
| trip_duration_mean_bin | 0.696 | [0.235, 0.920] | 10 |
| population_idle_share_bin | 0.555 | [-0.191, 0.885] | 10 |
| idle_run_p90_bin | -0.324 | [-0.815, 0.194] | 10 |
| per_agent_gap_median_bin | -0.733 | [-0.963, -0.100] | 10 |
| per_agent_gap_mean_bin | -0.671 | [-0.950, -0.175] | 10 |
| failed_pre_per100 | 0.048 | [-0.703, 0.641] | 10 |
| error_rate_trace | 0.048 | [-0.703, 0.641] | 10 |
| far_node_share_bin | 0.741 | [0.606, 0.916] | 10 |
| wasted_return_share_bin | 0.148 | [-0.590, 0.753] | 10 |

## Heuristic reference curve on LATSTRESS by K (constants)

| K | surv | deposits_per_ktick | spatial_division_score_bin | same_zone_share_bin | integrity_dips_bin | gathers_per_trip_bin | population_idle_share_bin | trip_duration_mean_bin | per_agent_gap_median_bin | min_buffer_power_log |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 1.000 | 42.286 | 0.013 | 0.660 | 4.000 | 1.345 | 0.055 | 26.273 | 8.000 | 0.000 |
| 4.0 | 1.000 | 42.571 | 0.013 | 0.429 | 2.000 | 2.041 | 0.126 | 35.151 | 12.000 | 0.000 |
| 7.0 | 1.000 | 34.286 | 0.000 | 0.853 | 2.000 | 4.000 | 0.456 | 80.667 | 24.500 | 0.000 |
| 8.0 | 0.963 | 30.258 | 0.000 | 0.864 | 3.000 | 4.000 | 0.490 | 89.692 | 16.000 | 0.000 |
| 13.0 | 0.521 | 17.544 | 0.000 | 0.874 | 1.000 | 4.000 | 0.578 | 140.000 | 26.000 | 5.000 |
| 22.0 | 0.469 | 9.738 | 0.000 | 0.888 | 2.000 | 4.000 | 0.633 | 228.667 | 44.000 | 0.000 |
| 24.0 | 0.461 | 9.926 | 0.000 | 0.898 | 2.000 | 4.000 | 0.666 | 249.000 | 48.000 | 0.000 |
| 32.0 | 0.372 | 6.144 | 0.000 | 0.890 | 1.000 | 4.000 | 0.657 | 328.667 | 64.000 | 0.000 |

dp_replay K=1: surv=1.0, deposits_per_ktick=34.571, spatial_division_score_bin=0.125, same_zone_share_bin=0.632, gathers_per_trip_bin=4.0, population_idle_share_bin=0.473

## terra replay 8 Hz per episode

| episode | surv | outcome | gap_med | division | same_zone | offline_events | resp_lag | integrity_dips | gathers/trip | observe_share |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_LATSTRESS_replay_f3_s206_a1 | 0.96 | loss | 13.0 | 0.94 | 0.46 | 5 | 98 | 5 | 3.61 | 0.03 |
| terra_LATSTRESS_replay_f3_s208_a1 | 0.89 | loss | 13.0 | 1.00 | 0.33 | 7 | 78 | 5 | 3.06 | 0.07 |
| terra_LATSTRESS_replay_f3_s205_a1 | 0.88 | loss | 13.0 | 0.74 | 0.36 | 5 | 110 | 5 | 3.33 | 0.06 |
| terra_LATSTRESS_replay_f3_s201_a1 | 0.80 | loss | 14.0 | 1.00 | 0.45 | 9 | 71 | 8 | 2.59 | 0.10 |
| terra_LATSTRESS_replay_f3_s204_a1 | 0.78 | loss | 13.0 | 0.28 | 0.46 | 6 | 73 | 5 | 2.94 | 0.07 |
| terra_LATSTRESS_replay_f3_s210_a1 | 0.76 | loss | 14.0 | 0.77 | 0.36 | 9 | 75 | 10 | 1.91 | 0.03 |
| terra_LATSTRESS_replay_f3_s203_a1 | 0.72 | loss | 13.0 | 0.55 | 0.29 | 10 | 51 | 9 | 2.20 | 0.03 |
| terra_LATSTRESS_replay_f3_s207_a1 | 0.69 | loss | 13.5 | 0.90 | 0.45 | 5 | 87 | 3 | 2.57 | 0.15 |
| terra_LATSTRESS_replay_f3_s209_a1 | 0.66 | loss | 15.0 | 0.24 | 0.38 | 8 | 77 | 6 | 2.12 | 0.10 |
| terra_LATSTRESS_replay_f3_s202_a1 | 0.57 | loss | 14.0 | 0.88 | 0.44 | 6 | 93 | 5 | 1.93 | 0.16 |

## Reading

At the matched gap on the program's axis (terra 8 Hz gap_med 13.2, heuristic K=13 exact), the heuristic survives 0.52 while terra survives 0.77 [0.70, 0.84], and neither batching nor observe economy can be the reason: the gated heuristic batches 4.0 gathers per trip against terra's 2.63 [2.29, 2.98], and terra's observe share is 0.08. Deposits per survived ktick are actually higher for the heuristic (17.5 vs 15.9 [14.9, 16.9]). What differs is coverage and recovery: spatial division 0.73 [0.55, 0.88] vs 0.00, same-zone share 0.40 vs 0.87 (the gated heuristic sends both agents to the same critical zone), role stability 0.79 vs 0.00, shorter and more frequent trips (125 vs 140 ticks; 6.6 vs 5.5 per ktick), lower population idle (0.47 vs 0.58), and many recovered outages (7.0 offline events with an 81-tick response lag and 6.1 integrity dips, against the heuristic's single, fatal dip). The mean-axis reference (heuristic interpolated at 15.3) gives the same picture (survival 0.51, division 0). Two qualifiers: within terra's own ten episodes survival tracks batching (r 0.87 [0.57, 0.98]) and deposits per ktick (0.89), not division (0.32 [-0.25, 0.81]) or offline events (-0.24); and luna at gap 19 has the same division (0.72) yet sits at the heuristic (0.46 vs 0.49) with a slower outage response (139 ticks), so division alone is not the advantage; division plus fast recovery is.

## Verdict

Supported for the cross-stratum contrast: terra's edge over the heuristic at matched gap coincides with spatial division and outage recovery and cannot be batching (the heuristic batches more) or observe economy (terra barely observes). Qualified by the within-terra finding that batching, not division, separates terra's better episodes from its worse ones, and by luna showing that division without fast recovery does not beat the heuristic.

## Episode keys for the reading pass

All 10 terra replay 8 Hz units:

- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s206_a1 (surv=0.96, loss)
- misc/seed-tl_terra_8b/seed_tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s208_a1 (surv=0.89, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s205_a1 (surv=0.88, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s201_a1 (surv=0.80, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s204_a1 (surv=0.78, loss)
- misc/seed-tl_terra_8b/seed_tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s210_a1 (surv=0.76, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s203_a1 (surv=0.72, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s207_a1 (surv=0.69, loss)
- misc/seed-tl_terra_8b/seed_tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s209_a1 (surv=0.66, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s202_a1 (surv=0.57, loss)

Heuristic K=13 reference cell (digest):

- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k13/heuristic_LATSTRESS_k13_s1_a1 (surv=0.52, loss)
- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k13/heuristic_LATSTRESS_k13_s2_a1 (surv=0.52, loss)
- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k13/heuristic_LATSTRESS_k13_s3_a1 (surv=0.52, loss)

terra injected 8 Hz (same dose, tools dropped):

- misc/seed-p_terra_inj8/seed_p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1 (surv=0.95, loss)
- misc/seed-p_terra_inj8/seed_p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1 (surv=0.70, loss)
- misc/seed-p_terra_inj8/seed_p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1 (surv=0.77, loss)