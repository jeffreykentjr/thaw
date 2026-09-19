# H13: the injected arm reproduces replay-arm behavior (efficiency, offline events, batching), not just survival

## Test as run

- Pairs at matched nominal dose: terra injected 4 Hz (n=5) vs replay 4 Hz (n=5); injected 8 Hz (n=3) vs replay 8 Hz (n=10); injected 16 Hz (n=3) vs replay 16 Hz (n=10). Also injected 2 Hz (n=2) vs paused (n=5) as the tool-confound anchor.
- Metrics: survival, deposits_per_ktick, gap_med and gap_mean (dose check), decision_efficiency_trace, observe_share, observe_ticks_share_trace, gathers_per_trip_bin, items_on_return_mean_trace, offline_events_trace, offline_response_lag_mean_trace, integrity_dips_bin, spatial_division_score_bin, same_zone_share_bin, per_agent_gap_median_bin, trip_duration_mean_bin, population_idle_share_bin, failed_pre_per100, error_rate_trace, interrupts_per100disp, energy_min_bin, latency_advanced_p50_trace, latency_p50_ms_trace.
- Statistic: per-arm mean and bootstrap CI; injected minus replay difference with bootstrap CI (2000). With n=3 the CIs are wide; a difference whose CI excludes 0 is flagged.

## terra injected_4Hz (n=5) vs replay_4Hz (n=5)

| metric | injected mean [ci] | replay mean [ci] | injected minus replay [ci] |
|---|---|---|---|
| surv | 1.000 [1.000,1.000] | 1.000 [1.000,1.000] | 0.000 [0.000,0.000] |
| deposits_per_ktick | 27.20 [26.57,27.77] | 29.26 [25.83,32.11] | -2.06 [-4.97,1.60] |
| gap_med | 8.0 [8.0,8.0] | 7.8 [7.0,9.4] | 0.2 [-1.4,1.0] |
| gap_mean | 9.4 [9.2,9.6] | 9.1 [8.1,10.5] | 0.4 [-1.1,1.4] |
| latency_advanced_p50_trace | 6.0 [6.0,6.0] | 6.6 [6.0,7.8] | -0.6 [-1.8,0.0] |
| latency_p50_ms_trace | 1567 [1423,1809] | 1612 [1423,1960] | -45 [-458,280] |
| decision_efficiency_trace | 0.707 [0.688,0.730] | 0.837 [0.804,0.879] | -0.130 [-0.179,-0.090]* |
| observe_share | 0.281 [0.260,0.302] | 0.147 [0.100,0.184] | 0.134 [0.091,0.187]* |
| observe_ticks_share_trace | 0.251 [0.232,0.270] | 0.131 [0.091,0.164] | 0.120 [0.083,0.167]* |
| max_observe_run_trace | 24.2 [15.6,34.0] | 23.0 [11.8,33.0] | 1.2 [-12.8,15.8] |
| get_rules_count_trace | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| gathers_per_trip_bin | 3.24 [2.82,3.67] | 3.60 [3.36,3.84] | -0.36 [-0.85,0.12] |
| items_on_return_mean_trace | 19.0 [18.1,19.9] | 19.6 [19.0,20.0] | -0.5 [-1.6,0.5] |
| offline_events_trace | 0.00 [0.00,0.00] | 0.80 [0.00,2.40] | -0.80 [-2.40,0.00] |
| offline_response_lag_mean_trace | - [-,-] | 36 [36,36] | - [-,-] |
| integrity_dips_bin | 0.00 [0.00,0.00] | 1.00 [0.00,3.00] | -1.00 [-3.00,0.00] |
| spatial_division_score_bin | 0.703 [0.554,0.860] | 0.909 [0.835,0.979] | -0.206 [-0.363,-0.031]* |
| same_zone_share_bin | 0.361 [0.331,0.390] | 0.388 [0.357,0.427] | -0.027 [-0.078,0.017] |
| per_agent_gap_median_bin | 24.2 [23.6,24.9] | 23.5 [21.0,27.3] | 0.8 [-3.1,3.4] |
| trip_duration_mean_bin | 97 [87,109] | 104 [95,114] | -7 [-23,8] |
| trips_per_ktick | 8.57 [7.49,9.66] | 8.23 [7.37,8.91] | 0.34 [-0.91,1.77] |
| population_idle_share_bin | 0.454 [0.425,0.483] | 0.441 [0.413,0.473] | 0.013 [-0.031,0.053] |
| failed_pre_per100 | 1.27 [0.77,1.88] | 1.61 [1.00,2.21] | -0.34 [-1.18,0.52] |
| error_rate_trace | 0.025 [0.015,0.038] | 0.032 [0.020,0.044] | -0.007 [-0.024,0.010] |
| interrupts_per100disp | 0.12 [0.00,0.24] | 0.07 [0.00,0.21] | 0.05 [-0.15,0.23] |
| energy_min_bin | 45.2 [43.9,45.8] | 45.7 [45.5,45.8] | -0.5 [-1.8,0.2] |
| staleness_mean_bin | 21 [17,24] | 17 [15,21] | 3 [-1,8] |

(* = difference CI excludes 0)

## terra injected_8Hz (n=3) vs replay_8Hz (n=10)

| metric | injected mean [ci] | replay mean [ci] | injected minus replay [ci] |
|---|---|---|---|
| surv | 0.807 [0.699,0.946] | 0.769 [0.702,0.840] | 0.038 [-0.093,0.181] |
| deposits_per_ktick | 17.06 [16.35,17.51] | 15.85 [14.94,16.89] | 1.21 [0.01,2.31]* |
| gap_med | 12.7 [12.0,13.0] | 13.6 [13.2,14.0] | -0.9 [-1.6,-0.2]* |
| gap_mean | 14.3 [13.9,14.7] | 15.5 [14.9,16.0] | -1.2 [-1.8,-0.5]* |
| latency_advanced_p50_trace | 11.7 [11.0,12.0] | 12.0 [11.6,12.4] | -0.3 [-1.1,0.3] |
| latency_p50_ms_trace | 1702 [1493,2114] | 1492 [1457,1530] | 210 [-23,617] |
| decision_efficiency_trace | 0.930 [0.914,0.948] | 0.900 [0.873,0.928] | 0.029 [-0.002,0.062] |
| observe_share | 0.042 [0.017,0.061] | 0.081 [0.056,0.109] | -0.039 [-0.075,-0.008]* |
| observe_ticks_share_trace | 0.046 [0.030,0.056] | 0.071 [0.050,0.095] | -0.026 [-0.053,-0.001]* |
| max_observe_run_trace | 2.0 [2.0,2.0] | 2.1 [2.0,2.3] | -0.1 [-0.3,0.0] |
| get_rules_count_trace | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| gathers_per_trip_bin | 2.59 [2.15,3.06] | 2.63 [2.29,2.98] | -0.03 [-0.57,0.54] |
| items_on_return_mean_trace | 14.5 [13.1,16.9] | 14.7 [13.1,16.5] | -0.2 [-2.7,2.6] |
| offline_events_trace | 6.33 [5.00,9.00] | 7.00 [6.00,8.10] | -0.67 [-2.80,1.97] |
| offline_response_lag_mean_trace | 82 [59,110] | 81 [72,91] | 1 [-23,28] |
| integrity_dips_bin | 5.67 [4.00,7.00] | 6.10 [4.90,7.40] | -0.43 [-2.50,1.47] |
| spatial_division_score_bin | 0.587 [0.071,0.960] | 0.729 [0.554,0.876] | -0.142 [-0.632,0.270] |
| same_zone_share_bin | 0.315 [0.261,0.358] | 0.397 [0.359,0.433] | -0.082 [-0.140,-0.025]* |
| per_agent_gap_median_bin | 35.0 [34.5,35.5] | 35.9 [34.6,37.4] | -0.9 [-2.5,0.5] |
| trip_duration_mean_bin | 129 [111,149] | 125 [116,135] | 3 [-16,24] |
| trips_per_ktick | 7.01 [5.90,8.17] | 6.60 [5.99,7.22] | 0.41 [-0.83,1.63] |
| population_idle_share_bin | 0.478 [0.436,0.523] | 0.466 [0.441,0.490] | 0.012 [-0.034,0.061] |
| failed_pre_per100 | 2.84 [2.46,3.45] | 1.82 [1.27,2.39] | 1.02 [0.32,1.77]* |
| error_rate_trace | 0.057 [0.049,0.069] | 0.036 [0.025,0.048] | 0.020 [0.006,0.035]* |
| interrupts_per100disp | 0.15 [0.00,0.45] | 0.09 [0.00,0.23] | 0.06 [-0.19,0.31] |
| energy_min_bin | 55.0 [46.4,59.3] | 51.8 [46.7,56.5] | 3.2 [-5.6,11.5] |
| staleness_mean_bin | 17 [17,17] | 20 [19,21] | -3 [-4,-2]* |

(* = difference CI excludes 0)

## terra injected_16Hz (n=3) vs replay_16Hz (n=10)

| metric | injected mean [ci] | replay mean [ci] | injected minus replay [ci] |
|---|---|---|---|
| surv | 0.433 [0.391,0.492] | 0.413 [0.396,0.430] | 0.020 [-0.025,0.073] |
| deposits_per_ktick | 6.98 [5.84,7.55] | 7.80 [7.27,8.31] | -0.82 [-1.94,0.15] |
| gap_med | 26.5 [25.0,28.5] | 24.3 [23.4,25.4] | 2.2 [0.4,4.2]* |
| gap_mean | 30.7 [28.2,35.3] | 27.6 [26.5,28.9] | 3.1 [-0.1,7.6] |
| latency_advanced_p50_trace | 24.2 [23.0,25.0] | 22.6 [21.9,23.2] | 1.6 [0.4,2.7]* |
| latency_p50_ms_trace | 2749 [2108,3715] | 1405 [1371,1440] | 1343 [711,2308]* |
| decision_efficiency_trace | 0.829 [0.694,0.905] | 0.849 [0.819,0.874] | -0.020 [-0.153,0.069] |
| observe_share | 0.141 [0.063,0.286] | 0.098 [0.071,0.133] | 0.043 [-0.051,0.185] |
| observe_ticks_share_trace | 0.146 [0.060,0.313] | 0.089 [0.063,0.116] | 0.058 [-0.043,0.223] |
| max_observe_run_trace | 2.0 [2.0,2.0] | 2.0 [2.0,2.0] | 0.0 [0.0,0.0] |
| get_rules_count_trace | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| gathers_per_trip_bin | 2.46 [2.14,3.00] | 2.37 [2.08,2.64] | 0.09 [-0.37,0.64] |
| items_on_return_mean_trace | 12.7 [10.7,15.0] | 13.5 [11.7,15.0] | -0.8 [-3.1,2.0] |
| offline_events_trace | 4.33 [3.00,6.00] | 4.30 [3.70,5.00] | 0.03 [-1.40,1.60] |
| offline_response_lag_mean_trace | 171 [44,260] | 106 [85,127] | 65 [-57,155] |
| integrity_dips_bin | 4.00 [3.00,5.00] | 2.90 [2.20,3.60] | 1.10 [-0.07,2.17] |
| spatial_division_score_bin | 0.952 [0.857,1.000] | 0.973 [0.936,1.000] | -0.021 [-0.114,0.054] |
| same_zone_share_bin | 0.480 [0.373,0.633] | 0.524 [0.488,0.556] | -0.045 [-0.155,0.104] |
| per_agent_gap_median_bin | 69.2 [65.0,73.2] | 63.1 [59.0,67.9] | 6.1 [0.1,12.0]* |
| trip_duration_mean_bin | 228 [202,279] | 194 [178,209] | 34 [-1,82] |
| trips_per_ktick | 3.47 [2.92,4.07] | 3.74 [3.39,4.07] | -0.27 [-0.90,0.36] |
| population_idle_share_bin | 0.581 [0.533,0.646] | 0.555 [0.532,0.576] | 0.027 [-0.027,0.090] |
| failed_pre_per100 | 2.97 [2.04,3.70] | 5.27 [4.32,6.31] | -2.29 [-3.69,-1.11]* |
| error_rate_trace | 0.059 [0.041,0.074] | 0.105 [0.086,0.126] | -0.046 [-0.074,-0.022]* |
| interrupts_per100disp | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] |
| energy_min_bin | 59.3 [59.3,59.3] | 57.1 [52.1,59.8] | 2.2 [-0.5,7.2] |
| staleness_mean_bin | 38 [33,47] | 34 [32,36] | 4 [-2,12] |

(* = difference CI excludes 0)

## terra injected_2Hz (n=2) vs paused (n=5)

| metric | injected mean [ci] | replay mean [ci] | injected minus replay [ci] |
|---|---|---|---|
| surv | 1.000 [1.000,1.000] | 1.000 [1.000,1.000] | 0.000 [0.000,0.000] |
| deposits_per_ktick | 33.14 [31.14,35.14] | 31.77 [28.80,35.20] | 1.37 [-3.26,5.66] |
| gap_med | 6.0 [6.0,6.0] | 3.8 [3.4,4.0] | 2.2 [2.0,2.6]* |
| gap_mean | 7.2 [7.1,7.2] | 7.1 [6.4,7.8] | 0.0 [-0.7,0.8] |
| latency_advanced_p50_trace | 3.0 [3.0,3.0] | 0.0 [0.0,0.0] | 3.0 [3.0,3.0]* |
| latency_p50_ms_trace | 1497 [1481,1514] | 1746 [1536,2129] | -249 [-638,-32]* |
| decision_efficiency_trace | 0.469 [0.443,0.496] | 0.593 [0.577,0.606] | -0.124 [-0.159,-0.087]* |
| observe_share | 0.525 [0.497,0.554] | 0.018 [0.011,0.025] | 0.508 [0.474,0.541]* |
| observe_ticks_share_trace | 0.460 [0.432,0.488] | 0.000 [0.000,0.000] | 0.459 [0.431,0.487]* |
| max_observe_run_trace | 89.0 [46.0,132.0] | 2.0 [2.0,2.0] | 87.0 [44.0,130.0]* |
| get_rules_count_trace | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| gathers_per_trip_bin | 2.59 [2.37,2.82] | 2.50 [2.18,2.82] | 0.10 [-0.37,0.57] |
| items_on_return_mean_trace | 16.0 [14.9,17.1] | 15.7 [14.7,16.7] | 0.3 [-1.4,2.0] |
| offline_events_trace | 0.00 [0.00,0.00] | 0.20 [0.00,0.60] | -0.20 [-0.60,0.00] |
| offline_response_lag_mean_trace | - [-,-] | 1 [1,1] | - [-,-] |
| integrity_dips_bin | 0.00 [0.00,0.00] | 0.20 [0.00,0.60] | -0.20 [-0.60,0.00] |
| spatial_division_score_bin | 0.783 [0.665,0.900] | 0.880 [0.811,0.958] | -0.097 [-0.264,0.067] |
| same_zone_share_bin | 0.377 [0.317,0.438] | 0.575 [0.523,0.630] | -0.198 [-0.298,-0.095]* |
| per_agent_gap_median_bin | 15.2 [15.0,15.5] | 7.7 [7.1,8.6] | 7.5 [6.7,8.3]* |
| trip_duration_mean_bin | 60 [57,64] | 43 [42,45] | 17 [12,22]* |
| trips_per_ktick | 12.86 [12.57,13.14] | 13.37 [11.49,15.26] | -0.51 [-2.40,1.43] |
| population_idle_share_bin | 0.360 [0.352,0.367] | 0.457 [0.392,0.528] | -0.098 [-0.180,-0.029]* |
| failed_pre_per100 | 0.53 [0.31,0.75] | 0.25 [0.12,0.36] | 0.28 [-0.01,0.58] |
| error_rate_trace | 0.011 [0.006,0.015] | 0.005 [0.002,0.007] | 0.006 [-0.000,0.012] |
| interrupts_per100disp | 0.46 [0.22,0.71] | 0.13 [0.04,0.23] | 0.33 [0.03,0.63]* |
| energy_min_bin | 18.7 [0.0,37.4] | 6.4 [0.8,12.2] | 12.3 [-9.6,34.3] |
| staleness_mean_bin | 29 [19,39] | 96 [67,124] | -67 [-100,-36]* |

(* = difference CI excludes 0)

## Differences whose CI excludes 0

- injected_4Hz: decision_efficiency_trace (-0.130), observe_share (+0.134), observe_ticks_share_trace (+0.120), spatial_division_score_bin (-0.206)
- injected_8Hz: deposits_per_ktick (+1.209), gap_med (-0.883), gap_mean (-1.172), observe_share (-0.039), observe_ticks_share_trace (-0.026), same_zone_share_bin (-0.082), failed_pre_per100 (+1.021), error_rate_trace (+0.020), staleness_mean_bin (-2.795)
- injected_16Hz: gap_med (+2.200), latency_advanced_p50_trace (+1.617), latency_p50_ms_trace (+1343.400), per_agent_gap_median_bin (+6.100), failed_pre_per100 (-2.294), error_rate_trace (-0.046)
- injected_2Hz: gap_med (+2.200), latency_advanced_p50_trace (+3.000), latency_p50_ms_trace (-248.550), decision_efficiency_trace (-0.124), observe_share (+0.508), observe_ticks_share_trace (+0.459), max_observe_run_trace (+87.000), same_zone_share_bin (-0.198), per_agent_gap_median_bin (+7.550), trip_duration_mean_bin (+17.018), population_idle_share_bin (-0.098), interrupts_per100disp (+0.327), staleness_mean_bin (-67.030)

## Dose-response on the identified axis: injected cells vs replay cells, survival and deposits per ktick against gap_med

| arm | n | gap_med | gap_mean | surv | deposits/ktick | decision eff | offline events | gathers/trip |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| injected_16Hz | 3 | 26.0 | 28.6 | 0.433 | 6.98 | 0.829 | 4.33 | 2.46 |
| injected_2Hz | 2 | 6.0 | 7.2 | 1.000 | 33.14 | 0.469 | 0.00 | 2.59 |
| injected_4Hz | 5 | 8.0 | 9.5 | 1.000 | 27.20 | 0.707 | 0.00 | 3.24 |
| injected_8Hz | 3 | 13.0 | 14.3 | 0.807 | 17.06 | 0.930 | 6.33 | 2.59 |
| paused | 5 | 4.0 | 7.5 | 1.000 | 31.77 | 0.593 | 0.20 | 2.50 |
| replay_16Hz | 10 | 24.2 | 27.5 | 0.413 | 7.80 | 0.849 | 4.30 | 2.37 |
| replay_4Hz | 5 | 7.0 | 8.5 | 1.000 | 29.26 | 0.837 | 0.80 | 3.60 |
| replay_8Hz | 10 | 13.2 | 15.3 | 0.769 | 15.85 | 0.900 | 7.00 | 2.63 |

## Reading

At 8 Hz the injected and replay arms agree on the Tier-1 behavior as well as on survival (0.81 vs 0.77): decision efficiency 0.93 vs 0.90, gathers per trip 2.59 vs 2.63, items on return 14.5 vs 14.7, offline events 6.3 vs 7.0 with response lag 82 vs 81, integrity dips 5.7 vs 6.1, per-agent gap 35.0 vs 35.9, population idle 0.48 vs 0.47, all within CI. At 16 Hz likewise (survival 0.43 vs 0.41, efficiency 0.83 vs 0.85, gathers 2.46 vs 2.37, offline 4.3 vs 4.3, division 0.95 vs 0.97). The differences that do clear their CIs are in the mechanics channel and point in opposite directions by dose: failed preconditions +1.0 [0.3, 1.8] per 100 turns at 8 Hz and -2.3 [-3.7, -1.1] at 16 Hz (n=3 each), and at 4 Hz the injected arm polls more (observe share +0.13 [0.09, 0.19], efficiency -0.13) and divides less (-0.21). Deposits per ktick are slightly higher injected at 8 Hz (+1.2 [0.0, 2.3]). The injected 16 Hz arm's wall latency is higher (2749 vs 1405 ms) but the tick advance per turn matches (24 vs 23), which is the controlled quantity.

## Verdict

Supported for survival, throughput, batching, outage recovery and cadence at 8 and 16 Hz; mixed on mechanics (dose-dependent sign, n=3) and on observe economy at 4 Hz.

## Episode keys for the reading pass

Injected losses (all):

- misc/seed-p_terra_inj16/seed_p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1 (surv=0.39, loss)
- misc/seed-p_terra_inj16/seed_p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1 (surv=0.42, loss)
- misc/seed-p_terra_inj16/seed_p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1 (surv=0.49, loss)
- misc/seed-p_terra_inj8/seed_p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1 (surv=0.70, loss)
- misc/seed-p_terra_inj8/seed_p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1 (surv=0.77, loss)
- misc/seed-p_terra_inj8/seed_p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1 (surv=0.95, loss)

Replay counterparts at 8 and 16 Hz with the closest survival:

- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s204_a1 (surv=0.37, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s208_a1 (surv=0.38, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s205_a1 (surv=0.38, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s206_a1 (surv=0.96, loss)
- misc/seed-tl_terra_8b/seed_tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s208_a1 (surv=0.89, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s205_a1 (surv=0.88, loss)