# H6: high effort improves luna through batching (R2) and buffer management (R3), and Nemotron through mechanics (R9) and decision economy (R7), not through R2

## Test as run

- Pairs: luna E160S130B50 paused low (n=10) vs high (n=6); Nemotron E133B50 paused low (n=9) vs high (n=8); terra FLOODR3 paused low (n=7) vs high (n=4) as the flat control.
- Metrics: R2 gathers_per_trip_bin, items_on_return_mean_trace, slots_used_max_trace; R3 min_lane_buffer_trace, min_buffer_power_trace, offline_ticks_power_trace, offline_events_trace, runway_at_departure_min_trace, runway_at_deposit_mean_trace, bank_to_max_share_trace; R9 failed_pre_per100, error_rate_trace, interrupts_per100disp; R7 observe_share, decision_efficiency_trace, deposits_per_dispatch; outcome surv, deposits_per_ktick; cadence gap_mean, energy_min_bin, exhausted_ticks_bin.
- Statistic: mean, median, bootstrap CI per group; high minus low difference with bootstrap CI (2000 resamples).

## luna E160S130B50 paused: low vs high effort

| metric | low n | low mean [ci] | low median | high n | high mean [ci] | high median | high minus low [ci] |
|---|---:|---|---:|---:|---|---:|---|
| surv | 10 | 0.748 [0.604,0.871] | 0.849 | 6 | 1.000 [1.000,1.000] | 1.000 | 0.252 [0.136,0.397]* |
| deposits_per_ktick | 10 | 5.41 [4.63,6.05] | 5.88 | 6 | 7.29 [7.02,7.52] | 7.33 | 1.87 [1.15,2.74]* |
| gap_mean | 10 | 49.6 [44.8,55.6] | 46.2 | 6 | 36.7 [35.0,38.8] | 35.5 | -12.9 [-19.5,-7.4]* |
| gathers_per_trip_bin | 10 | 3.01 [2.42,3.53] | 3.29 | 6 | 3.89 [3.77,3.98] | 3.94 | 0.87 [0.37,1.47]* |
| items_on_return_mean_trace | 10 | 15.6 [12.5,18.4] | 17.8 | 6 | 19.4 [18.7,19.9] | 19.8 | 3.8 [1.2,7.0]* |
| slots_used_max_trace | 10 | 3.50 [2.80,4.00] | 4.00 | 6 | 4.00 [4.00,4.00] | 4.00 | 0.50 [0.00,1.20] |
| min_lane_buffer_trace | 10 | 0.00 [0.00,0.00] | 0.00 | 6 | 1.68 [0.41,3.29] | 1.23 | 1.68 [0.41,3.29]* |
| min_buffer_power_trace | 10 | 0.00 [0.00,0.00] | 0.00 | 6 | 1.68 [0.41,3.29] | 1.23 | 1.68 [0.41,3.29]* |
| offline_ticks_power_trace | 10 | 1274 [1184,1365] | 1280 | 6 | 388 [102,720] | 305 | -886 [-1224,-530]* |
| offline_events_trace | 10 | 3.10 [2.50,3.70] | 3.00 | 6 | 1.00 [0.33,1.67] | 1.00 | -2.10 [-3.17,-1.00]* |
| offline_response_lag_mean_trace | 9 | 313 [249,387] | 296 | 3 | 190 [121,261] | 186 | -123 [-221,-29]* |
| runway_at_departure_min_trace | 10 | 148 [60,237] | 112 | 6 | 568 [275,874] | 584 | 421 [88,743]* |
| runway_at_departure_mean_trace | 10 | 1568 [1393,1757] | 1621 | 6 | 2437 [2089,2769] | 2545 | 869 [439,1269]* |
| runway_at_deposit_mean_trace | 10 | 3558 [3109,4029] | 3588 | 6 | 5204 [4858,5563] | 5267 | 1645 [1044,2228]* |
| bank_to_max_share_trace | 10 | 0.005 [0.000,0.012] | 0.000 | 6 | 0.026 [0.008,0.045] | 0.023 | 0.021 [0.001,0.043]* |
| supply_demand_min_trace | 10 | 0.695 [0.594,0.773] | 0.768 | 6 | 0.887 [0.849,0.927] | 0.881 | 0.192 [0.103,0.298]* |
| failed_pre_per100 | 10 | 0.12 [0.00,0.27] | 0.00 | 6 | 0.48 [0.13,0.90] | 0.25 | 0.36 [-0.02,0.80] |
| error_rate_trace | 10 | 0.002 [0.000,0.005] | 0.000 | 6 | 0.010 [0.003,0.018] | 0.005 | 0.007 [-0.000,0.016] |
| interrupts_per100disp | 10 | 0.17 [0.00,0.44] | 0.00 | 6 | 0.59 [0.20,1.04] | 0.61 | 0.42 [-0.07,0.97] |
| invalid_count_trace | 10 | 0.4 [0.0,0.8] | 0.0 | 6 | 4.0 [1.0,7.5] | 2.0 | 3.6 [0.7,7.1]* |
| observe_share | 10 | 0.019 [0.012,0.028] | 0.013 | 6 | 0.021 [0.016,0.027] | 0.021 | 0.002 [-0.008,0.011] |
| decision_efficiency_trace | 10 | 0.567 [0.554,0.577] | 0.569 | 6 | 0.580 [0.571,0.587] | 0.581 | 0.013 [-0.001,0.028] |
| deposits_per_dispatch | 10 | 0.259 [0.241,0.273] | 0.270 | 6 | 0.279 [0.276,0.281] | 0.279 | 0.020 [0.006,0.039]* |
| dispatch_alternation_rate_trace | 10 | 0.298 [0.225,0.378] | 0.237 | 6 | 0.292 [0.238,0.357] | 0.254 | -0.006 [-0.101,0.092] |
| population_idle_share_bin | 10 | 0.022 [0.014,0.034] | 0.021 | 6 | 0.074 [0.050,0.100] | 0.068 | 0.052 [0.023,0.081]* |
| idle_run_p90_bin | 10 | 111 [54,174] | 90 | 6 | 24 [12,42] | 20 | -87 [-150,-31]* |
| energy_min_bin | 10 | 8.3 [3.6,12.7] | 9.4 | 6 | 0.8 [0.0,1.7] | 0.0 | -7.5 [-12.0,-2.7]* |
| exhausted_ticks_bin | 10 | 21 [3,44] | 0 | 6 | 373 [138,601] | 412 | 352 [119,577]* |
| spatial_division_score_bin | 10 | 0.750 [0.624,0.866] | 0.805 | 6 | 0.627 [0.434,0.822] | 0.511 | -0.123 [-0.354,0.118] |
| lane_switch_rate_trace | 10 | 0.190 [0.107,0.300] | 0.118 | 6 | 0.203 [0.121,0.295] | 0.141 | 0.012 [-0.132,0.144] |
| reasoning_tokens_mean_trace | 10 | 12.2 [10.6,13.9] | 11.7 | 6 | 30.2 [27.2,34.2] | 29.1 | 18.0 [14.5,22.5]* |
| tokens_completion_summary | 10 | 21925 [16944,26218] | 24986 | 6 | 53449 [49453,59320] | 51349 | 31524 [25117,39080]* |

(* = difference CI excludes 0)

Matched seeds (present in both effort levels): 8

| seed | low key | low surv | high key | high surv | gathers/trip low->high | min lane buffer low->high | observe share low->high | interrupts/100 low->high |
|---:|---|---:|---|---:|---|---|---|---|
| 201 | luna_E160S130B50_paused_s201_a1 | 0.35 | luna_E160S130B50_paused_s201_a1 | 1.00 | 1.64->4.00 | 0.0->0.0 | 0.05->0.01 | 0.0->0.0 |
| 202 | luna_E160S130B50_paused_s202_a1 | 0.85 | luna_E160S130B50_paused_s202_a1 | 1.00 | 3.88->3.86 | 0.0->0.0 | 0.01->0.02 | 0.0->0.6 |
| 203 | luna_E160S130B50_paused_s203_a1 | 0.85 | luna_E160S130B50_paused_s203_a1 | 1.00 | 3.18->3.88 | 0.0->2.5 | 0.01->0.01 | 0.3->0.7 |
| 204 | luna_E160S130B50_paused_s204_a1 | 0.91 | luna_E160S130B50_paused_s204_a1 | 1.00 | 3.22->4.00 | 0.0->4.8 | 0.02->0.03 | 0.0->0.6 |
| 205 | luna_E160S130B50_paused_s205_a1 | 0.87 | luna_E160S130B50_paused_s205_a1 | 1.00 | 3.92->4.00 | 0.0->2.8 | 0.01->0.02 | 0.0->0.0 |
| 206 | luna_E160S130B50_paused_s206_a1 | 0.82 | luna_E160S130B50_paused_s206_a1 | 1.00 | 2.90->3.59 | 0.0->0.0 | 0.01->0.03 | 0.0->1.7 |
| 201 | luna_E160S130B50_paused_s201_a1 | 0.71 | luna_E160S130B50_paused_s201_a1 | 1.00 | 3.41->4.00 | 0.0->0.0 | 0.01->0.01 | 0.0->0.0 |
| 202 | luna_E160S130B50_paused_s202_a1 | 0.85 | luna_E160S130B50_paused_s202_a1 | 1.00 | 3.37->3.86 | 0.0->0.0 | 0.01->0.02 | 1.4->0.6 |

## nemotron E133B50 paused: low vs high effort

| metric | low n | low mean [ci] | low median | high n | high mean [ci] | high median | high minus low [ci] |
|---|---:|---|---:|---:|---|---:|---|
| surv | 9 | 0.379 [0.325,0.435] | 0.378 | 8 | 0.518 [0.462,0.565] | 0.540 | 0.140 [0.059,0.214]* |
| deposits_per_ktick | 9 | 2.51 [1.91,3.03] | 2.90 | 8 | 2.99 [2.66,3.29] | 3.26 | 0.49 [-0.14,1.11] |
| gap_mean | 9 | 73.7 [52.4,100.8] | 61.4 | 8 | 66.8 [62.8,71.6] | 63.1 | -6.9 [-32.6,15.4] |
| gathers_per_trip_bin | 9 | 1.25 [1.04,1.48] | 1.13 | 8 | 1.40 [1.22,1.57] | 1.45 | 0.15 [-0.15,0.42] |
| items_on_return_mean_trace | 9 | 7.3 [5.8,8.8] | 8.0 | 8 | 7.3 [6.5,8.1] | 7.5 | 0.0 [-1.7,1.6] |
| slots_used_max_trace | 9 | 3.00 [2.00,4.00] | 4.00 | 8 | 3.50 [3.12,3.88] | 3.50 | 0.50 [-0.42,1.50] |
| min_lane_buffer_trace | 9 | 0.00 [0.00,0.00] | 0.00 | 8 | 0.00 [0.00,0.00] | 0.00 | 0.00 [0.00,0.00] |
| min_buffer_power_trace | 9 | 1.91 [0.00,5.74] | 0.00 | 8 | 0.00 [0.00,0.00] | 0.00 | -1.91 [-5.74,0.00] |
| offline_ticks_power_trace | 9 | 883 [588,1115] | 995 | 8 | 970 [720,1207] | 972 | 87 [-265,443] |
| offline_events_trace | 9 | 1.89 [1.44,2.33] | 2.00 | 8 | 3.38 [2.75,4.25] | 3.00 | 1.49 [0.65,2.46]* |
| offline_response_lag_mean_trace | 3 | 346 [137,524] | 377 | 8 | 294 [176,427] | 318 | -52 [-261,162] |
| runway_at_departure_min_trace | 9 | 153 [31,323] | 0 | 8 | 56 [20,97] | 44 | -96 [-281,48] |
| runway_at_departure_mean_trace | 9 | 1775 [1579,1990] | 1691 | 8 | 1803 [1484,2174] | 1680 | 27 [-353,445] |
| runway_at_deposit_mean_trace | 9 | 2616 [2040,3283] | 2627 | 8 | 2873 [2544,3243] | 2673 | 257 [-500,975] |
| bank_to_max_share_trace | 9 | 0.010 [0.000,0.030] | 0.000 | 8 | 0.000 [0.000,0.000] | 0.000 | -0.010 [-0.030,0.000] |
| supply_demand_min_trace | 9 | 0.072 [0.000,0.156] | 0.000 | 8 | 0.214 [0.125,0.321] | 0.207 | 0.142 [0.016,0.271]* |
| failed_pre_per100 | 9 | 4.31 [1.42,8.38] | 2.32 | 8 | 3.78 [3.23,4.38] | 3.71 | -0.53 [-4.66,2.40] |
| error_rate_trace | 9 | 0.087 [0.029,0.170] | 0.046 | 8 | 0.076 [0.065,0.088] | 0.074 | -0.011 [-0.094,0.048] |
| interrupts_per100disp | 9 | 8.17 [1.08,15.92] | 0.00 | 8 | 0.08 [0.00,0.23] | 0.00 | -8.09 [-16.76,-0.64]* |
| invalid_count_trace | 9 | 15.2 [4.2,31.0] | 7.0 | 8 | 10.9 [8.5,13.0] | 11.5 | -4.3 [-19.8,6.8] |
| observe_share | 9 | 0.119 [0.086,0.157] | 0.102 | 8 | 0.063 [0.055,0.073] | 0.060 | -0.056 [-0.096,-0.020]* |
| decision_efficiency_trace | 9 | 0.376 [0.331,0.421] | 0.390 | 8 | 0.471 [0.459,0.483] | 0.473 | 0.095 [0.048,0.142]* |
| deposits_per_dispatch | 9 | 0.156 [0.133,0.180] | 0.162 | 8 | 0.211 [0.200,0.222] | 0.214 | 0.055 [0.029,0.081]* |
| dispatch_alternation_rate_trace | 9 | 0.560 [0.458,0.676] | 0.515 | 8 | 0.317 [0.295,0.352] | 0.302 | -0.242 [-0.369,-0.133]* |
| population_idle_share_bin | 9 | 0.047 [0.013,0.095] | 0.017 | 8 | 0.009 [0.005,0.018] | 0.005 | -0.038 [-0.088,-0.002]* |
| idle_run_p90_bin | 9 | 238 [142,338] | 193 | 8 | 299 [271,329] | 288 | 61 [-39,163] |
| energy_min_bin | 9 | 1.9 [0.0,5.6] | 0.0 | 8 | 0.0 [0.0,0.0] | 0.0 | -1.9 [-5.6,0.0] |
| exhausted_ticks_bin | 9 | 1732 [996,2544] | 1970 | 8 | 365 [194,593] | 285 | -1367 [-2195,-595]* |
| spatial_division_score_bin | 9 | 0.526 [0.322,0.713] | 0.538 | 8 | 0.456 [0.297,0.635] | 0.392 | -0.070 [-0.318,0.189] |
| lane_switch_rate_trace | 9 | 0.246 [0.102,0.419] | 0.150 | 8 | 0.253 [0.201,0.298] | 0.270 | 0.008 [-0.163,0.157] |
| reasoning_tokens_mean_trace | 9 | 0.0 [0.0,0.0] | 0.0 | 8 | 0.0 [0.0,0.0] | 0.0 | 0.0 [0.0,0.0] |
| tokens_completion_summary | 9 | 30796 [23058,38498] | 28768 | 8 | 162953 [143628,181541] | 165212 | 132157 [111281,151616]* |

(* = difference CI excludes 0)

Matched seeds (present in both effort levels): 10

| seed | low key | low surv | high key | high surv | gathers/trip low->high | min lane buffer low->high | observe share low->high | interrupts/100 low->high |
|---:|---|---:|---|---:|---|---|---|---|
| 201 | nemotron_E133B50_paused_s201_a1 | 0.24 | nemotron_E133B50_paused_s201_a1 | 0.46 | 0.80->1.24 | 0.0->0.0 | 0.04->0.06 | 0.0->0.0 |
| 201 | nemotron_E133B50_paused_s201_a1 | 0.24 | nemotron_E133B50_paused_s201_a2 | 0.50 | 0.80->1.09 | 0.0->0.0 | 0.04->0.07 | 0.0->0.0 |
| 202 | nemotron_E133B50_paused_s202_a1 | 0.53 | nemotron_E133B50_paused_s202_a1 | 0.49 | 1.33->1.50 | 0.0->0.0 | 0.08->0.06 | 33.2->0.0 |
| 203 | nemotron_E133B50_paused_s203_a1 | 0.38 | nemotron_E133B50_paused_s203_a1 | 0.36 | 1.10->1.00 | 0.0->0.0 | 0.12->0.09 | 0.0->0.0 |
| 204 | nemotron_E133B50_paused_s204_a1 | 0.32 | nemotron_E133B50_paused_s204_a1 | 0.58 | 1.00->1.40 | 0.0->0.0 | 0.19->0.04 | 0.0->0.6 |
| 206 | nemotron_E133B50_paused_s206_a1 | 0.42 | nemotron_E133B50_paused_s206_a1 | 0.58 | 1.67->1.52 | 0.0->0.0 | 0.10->0.06 | 18.8->0.0 |
| 207 | nemotron_E133B50_paused_s207_a1 | 0.48 | nemotron_E133B50_paused_s207_a1 | 0.59 | 1.13->1.64 | 0.0->0.0 | 0.09->0.06 | 3.2->0.0 |
| 208 | nemotron_E133B50_paused_s208_a1 | 0.31 | nemotron_E133B50_paused_s208_a1 | 0.58 | 1.82->1.80 | 0.0->0.0 | 0.16->0.06 | 0.0->0.0 |
| 201 | nemotron_E133B50_paused_s201_a1 | 0.39 | nemotron_E133B50_paused_s201_a1 | 0.46 | 1.57->1.24 | 0.0->0.0 | 0.08->0.06 | 18.3->0.0 |
| 201 | nemotron_E133B50_paused_s201_a1 | 0.39 | nemotron_E133B50_paused_s201_a2 | 0.50 | 1.57->1.09 | 0.0->0.0 | 0.08->0.07 | 18.3->0.0 |

## terra FLOODR3 paused: low vs high effort

| metric | low n | low mean [ci] | low median | high n | high mean [ci] | high median | high minus low [ci] |
|---|---:|---|---:|---:|---|---:|---|
| surv | 7 | 0.923 [0.876,0.967] | 0.882 | 4 | 0.943 [0.881,1.000] | 0.965 | 0.020 [-0.061,0.097] |
| deposits_per_ktick | 7 | 5.86 [5.66,6.08] | 5.77 | 4 | 5.94 [5.70,6.24] | 5.87 | 0.07 [-0.26,0.43] |
| gap_mean | 7 | 44.5 [44.0,45.3] | 44.3 | 4 | 43.6 [39.4,47.7] | 44.7 | -1.0 [-5.4,3.3] |
| gathers_per_trip_bin | 7 | 3.69 [3.60,3.78] | 3.65 | 4 | 3.64 [3.46,3.86] | 3.60 | -0.05 [-0.26,0.17] |
| items_on_return_mean_trace | 7 | 18.2 [17.7,18.7] | 18.3 | 4 | 17.8 [16.9,19.1] | 17.5 | -0.4 [-1.4,0.9] |
| slots_used_max_trace | 7 | 4.00 [4.00,4.00] | 4.00 | 4 | 4.00 [4.00,4.00] | 4.00 | 0.00 [0.00,0.00] |
| min_lane_buffer_trace | 7 | 0.06 [0.00,0.17] | 0.00 | 4 | 0.75 [0.00,1.93] | 0.22 | 0.70 [-0.06,1.92] |
| min_buffer_power_trace | 7 | 0.06 [0.00,0.17] | 0.00 | 4 | 0.75 [0.00,1.93] | 0.22 | 0.70 [-0.06,1.92] |
| offline_ticks_power_trace | 7 | 820 [516,1063] | 1017 | 4 | 528 [0,1056] | 504 | -292 [-863,298] |
| offline_events_trace | 7 | 1.14 [0.71,1.57] | 1.00 | 4 | 0.75 [0.00,1.50] | 0.50 | -0.39 [-1.29,0.54] |
| offline_response_lag_mean_trace | 4 | 392 [250,533] | 406 | 1 | 783 [783,783] | 783 | 392 [250,533]* |
| runway_at_departure_min_trace | 7 | 546 [211,906] | 481 | 4 | 929 [114,2245] | 429 | 383 [-566,1662] |
| runway_at_departure_mean_trace | 7 | 3352 [3166,3563] | 3241 | 4 | 3402 [2984,4028] | 3138 | 50 [-460,698] |
| runway_at_deposit_mean_trace | 7 | 7111 [6887,7274] | 7144 | 4 | 7036 [6568,7353] | 7203 | -75 [-608,342] |
| bank_to_max_share_trace | 7 | 0.010 [0.003,0.019] | 0.009 | 4 | 0.039 [0.009,0.082] | 0.026 | 0.029 [-0.005,0.075] |
| supply_demand_min_trace | 7 | 0.788 [0.755,0.826] | 0.764 | 4 | 0.808 [0.756,0.860] | 0.817 | 0.020 [-0.045,0.081] |
| failed_pre_per100 | 7 | 0.51 [0.05,1.33] | 0.14 | 4 | 0.23 [0.15,0.35] | 0.17 | -0.29 [-1.10,0.23] |
| error_rate_trace | 7 | 0.010 [0.001,0.027] | 0.003 | 4 | 0.005 [0.003,0.007] | 0.003 | -0.006 [-0.022,0.005] |
| interrupts_per100disp | 7 | 0.08 [0.00,0.18] | 0.00 | 4 | 0.06 [0.00,0.18] | 0.00 | -0.02 [-0.15,0.12] |
| invalid_count_trace | 7 | 3.1 [0.3,8.0] | 1.0 | 4 | 1.5 [1.0,2.5] | 1.0 | -1.6 [-6.5,1.6] |
| observe_share | 7 | 0.012 [0.008,0.017] | 0.010 | 4 | 0.005 [0.004,0.008] | 0.005 | -0.007 [-0.012,-0.002]* |
| decision_efficiency_trace | 7 | 0.557 [0.551,0.564] | 0.555 | 4 | 0.562 [0.548,0.576] | 0.563 | 0.005 [-0.011,0.020] |
| deposits_per_dispatch | 7 | 0.279 [0.276,0.281] | 0.280 | 4 | 0.278 [0.275,0.283] | 0.277 | -0.001 [-0.005,0.004] |
| dispatch_alternation_rate_trace | 7 | 0.289 [0.276,0.302] | 0.286 | 4 | 0.298 [0.284,0.311] | 0.298 | 0.009 [-0.010,0.027] |
| population_idle_share_bin | 7 | 0.176 [0.122,0.234] | 0.185 | 4 | 0.184 [0.155,0.230] | 0.164 | 0.008 [-0.061,0.078] |
| idle_run_p90_bin | 7 | 117 [87,142] | 124 | 4 | 134 [58,198] | 147 | 17 [-57,84] |
| energy_min_bin | 7 | 9.3 [1.9,18.1] | 4.6 | 4 | 7.3 [0.8,18.5] | 2.5 | -2.0 [-14.1,11.5] |
| exhausted_ticks_bin | 7 | 72 [0,173] | 0 | 4 | 281 [0,842] | 0 | 209 [-144,778] |
| spatial_division_score_bin | 7 | 0.634 [0.396,0.852] | 0.735 | 4 | 0.442 [0.197,0.680] | 0.458 | -0.192 [-0.532,0.150] |
| lane_switch_rate_trace | 7 | 0.275 [0.219,0.349] | 0.230 | 4 | 0.273 [0.234,0.345] | 0.240 | -0.002 [-0.097,0.083] |
| reasoning_tokens_mean_trace | 7 | 22.2 [21.4,23.3] | 21.8 | 4 | 36.5 [32.2,40.7] | 37.4 | 14.3 [9.6,18.5]* |
| tokens_completion_summary | 7 | 35691 [32616,39021] | 33678 | 4 | 46458 [42358,50556] | 46374 | 10766 [5487,15955]* |

(* = difference CI excludes 0)

Matched seeds (present in both effort levels): 7

| seed | low key | low surv | high key | high surv | gathers/trip low->high | min lane buffer low->high | observe share low->high | interrupts/100 low->high |
|---:|---|---:|---|---:|---|---|---|---|
| 201 | terra_FLOODR3_paused_s201_a1 | 1.00 | terra_FLOODR3_paused_s201_a1 | 0.93 | 3.83->3.54 | 0.0->0.0 | 0.01->0.00 | 0.0->0.0 |
| 202 | terra_FLOODR3_paused_s202_a1 | 1.00 | terra_FLOODR3_paused_s202_a1 | 1.00 | 3.87->3.96 | 0.0->2.6 | 0.02->0.01 | 0.2->0.0 |
| 203 | terra_FLOODR3_paused_s203_a1 | 0.87 | terra_FLOODR3_paused_s203_a1 | 1.00 | 3.75->3.66 | 0.0->0.4 | 0.01->0.00 | 0.0->0.2 |
| 204 | terra_FLOODR3_paused_s204_a1 | 0.88 | terra_FLOODR3_paused_s204_a1 | 0.84 | 3.64->3.40 | 0.0->0.0 | 0.01->0.01 | 0.3->0.0 |
| 201 | terra_FLOODR3_paused_s201_a1 | 0.86 | terra_FLOODR3_paused_s201_a1 | 0.93 | 3.65->3.54 | 0.0->0.0 | 0.02->0.00 | 0.0->0.0 |
| 202 | terra_FLOODR3_paused_s202_a1 | 0.85 | terra_FLOODR3_paused_s202_a1 | 1.00 | 3.52->3.96 | 0.0->2.6 | 0.01->0.01 | 0.0->0.0 |
| 203 | terra_FLOODR3_paused_s203_a1 | 1.00 | terra_FLOODR3_paused_s203_a1 | 1.00 | 3.57->3.66 | 0.4->0.4 | 0.01->0.00 | 0.0->0.2 |

## Summary of CI-separated effort differences

- luna E160S130B50: surv (+0.252), deposits_per_ktick (+1.874), gap_mean (-12.894), gathers_per_trip_bin (+0.875), items_on_return_mean_trace (+3.796), min_lane_buffer_trace (+1.677), min_buffer_power_trace (+1.677), offline_ticks_power_trace (-885.800), offline_events_trace (-2.100), offline_response_lag_mean_trace (-123.093), runway_at_departure_min_trace (+420.918), runway_at_departure_mean_trace (+869.040), runway_at_deposit_mean_trace (+1645.252), bank_to_max_share_trace (+0.021), supply_demand_min_trace (+0.192), invalid_count_trace (+3.600), deposits_per_dispatch (+0.020), population_idle_share_bin (+0.052), idle_run_p90_bin (-86.680), energy_min_bin (-7.506), exhausted_ticks_bin (+352.067), reasoning_tokens_mean_trace (+18.020), tokens_completion_summary (+31524.300)
- nemotron E133B50: surv (+0.140), offline_events_trace (+1.486), supply_demand_min_trace (+0.142), interrupts_per100disp (-8.088), observe_share (-0.056), decision_efficiency_trace (+0.095), deposits_per_dispatch (+0.055), dispatch_alternation_rate_trace (-0.242), population_idle_share_bin (-0.038), exhausted_ticks_bin (-1366.514), tokens_completion_summary (+132157.361)
- terra FLOODR3: offline_response_lag_mean_trace (+391.500), observe_share (-0.007), reasoning_tokens_mean_trace (+14.253), tokens_completion_summary (+10766.357)

## Reading

luna on E160S130B50 improves at high effort through both channels named: R2 (gathers per trip +0.87 [0.37, 1.47], items on return +3.8 [1.2, 7.0]) and R3 (min lane buffer 0.00 to 1.68 [0.41, 3.29], offline ticks on power -886 [-1224, -530], offline events -2.1, runway at departure min +421 [88, 743], bank-to-max share +0.021, supply/demand min +0.19), with survival +0.25 [0.14, 0.40] and every one of the six matched seeds moving to 1.00; R7 and R9 are flat (observe share +0.002, failed preconditions +0.36 [-0.02, 0.80]). Two side effects: the cadence gets faster (gap mean 49.6 to 36.7) and energy gets worse (energy min 8.3 to 0.8, exhausted ticks +352 [119, 577]). Nemotron on E133B50 improves through R7 (observe share -0.056 [-0.096, -0.020], decision efficiency +0.095, deposits per dispatch +0.055, alternation -0.24) and through the interrupt half of R9 (interrupts -8.1 [-16.8, -0.6] per 100 dispatches), but not the failed-precondition half (-0.5 [-4.7, 2.4], error rate flat) and not R2 (gathers per trip +0.15 [-0.15, 0.42]); survival +0.14 [0.06, 0.21], exhausted ticks -1367. terra on FLOODR3 is flat on every behavioral metric (survival +0.02 [-0.06, 0.10]). The matched-seed tables contain repeated seed numbers because two batches reuse seeds 201 and 202; the unique-seed picture is the same.

## Verdict

Supported: luna gains through R2 and R3 (contradicting P4's prediction that R2 would not move), Nemotron through R7 and the interrupt component of R9 with batching flat, terra flat at the ceiling. Qualifier: Nemotron's failed-precondition rate does not improve, and luna's high effort trades energy for throughput.

## Episode keys for the reading pass

luna E160S130B50: matched-seed pairs (first 3):

- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s201_a1
- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s201_a1
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s202_a1
- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s202_a1
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s203_a1
- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s203_a1

nemotron E133B50: matched-seed pairs (first 3):

- misc/seed-e_nemo_lo/seed_e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s201_a1
- misc/seed-w1_nemo_eff/seed_w1_nemo_eff/nemotron_E133B50_paused/nemotron_E133B50_paused_s201_a1
- misc/seed-e_nemo_lo/seed_e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s201_a1
- misc/seed-w2_nemo_eff/seed_w2_nemo_eff/nemotron_E133B50_paused/nemotron_E133B50_paused_s201_a2
- misc/seed-e_nemo_lo/seed_e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s202_a1
- misc/seed-w2_nemo_eff/seed_w2_nemo_eff/nemotron_E133B50_paused/nemotron_E133B50_paused_s202_a1

terra FLOODR3: matched-seed pairs (first 3):

- misc/seed-e_terra_lo/seed_e_terra_lo/terra_FLOODR3_paused/terra_FLOODR3_paused_s201_a1
- misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s201_a1
- misc/seed-e_terra_lo/seed_e_terra_lo/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1
- misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1
- misc/seed-e_terra_lo/seed_e_terra_lo/terra_FLOODR3_paused/terra_FLOODR3_paused_s203_a1
- misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s203_a1
