# H5: the heuristic degrades with K through idleness at gate boundaries; LLMs degrade with gap through polling and stale dispatches

## Test as run

- Scripted side: population_idle_share_bin, idle_run_p90_bin, busy_fraction_bin, staleness_mean_bin, staleness_p95_bin, deposits_per_ktick, survival by K for heuristic in three reference grids: local/behavior_heuristic_ref_v1 LATSTRESS (cv=0, K in 1..32, constants), misc/econ-screen-v1 E133B50 (cv=0.5, K in 1..64, n=30 per K, bootstrap CI), corrected/phase12_scripted_1x_v1 L0 and L1 (K in 1..96, n=30 per K).
- LLM side: the same bin metrics plus observe_share, failed_pre_per100 (failed preconditions per 100 decision turns), error_rate_trace, interrupts_per100disp by cell on LATSTRESS (keeper, low effort), positioned by realized gap (median per-decision axis, gap_med; mean axis in parentheses).
- Trend statistic: bootstrap Pearson r and OLS slope of each metric on gap within controller over episodes (LLM) or over K cells (scripted).

## heuristic LATSTRESS (local ref, cv=0)

| K | n | surv | deposits_per_ktick | population_idle_share_bin | idle_run_p90_bin | busy_fraction_bin | staleness_mean_bin | staleness_p95_bin | gathers_per_trip_bin | same_zone_share_bin |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 1.000 | 42.3 | 0.055 | 3.000 | 0.885 | 10.5 | 31.0 | 1.345 | 0.660 |
| 4 | 3 | 1.000 | 42.6 | 0.126 | 11.0 | 0.671 | 8.887 | 29.0 | 2.041 | 0.429 |
| 7 | 3 | 1.000 | 34.3 | 0.456 | 23.0 | 0.358 | 8.299 | 23.0 | 4.000 | 0.853 |
| 8 | 3 | 0.963 | 30.3 | 0.490 | 27.0 | 0.334 | 9.074 | 22.0 | 4.000 | 0.864 |
| 13 | 3 | 0.521 | 17.5 | 0.578 | 47.0 | 0.281 | 13.9 | 27.0 | 4.000 | 0.874 |
| 22 | 3 | 0.469 | 9.738 | 0.633 | 83.0 | 0.240 | 22.4 | 42.0 | 4.000 | 0.888 |
| 24 | 3 | 0.461 | 9.926 | 0.666 | 91.0 | 0.207 | 23.3 | 45.0 | 4.000 | 0.898 |
| 32 | 3 | 0.372 | 6.144 | 0.657 | 123.0 | 0.211 | 31.0 | 60.0 | 4.000 | 0.890 |

Trend over K (cell means): population_idle_share_bin r=0.83; idle_run_p90_bin r=1.00; staleness_mean_bin r=0.97; surv r=-0.92

## heuristic E133B50 (econ-screen, cv=0.5, n=30 per K)

| K | n | surv | deposits_per_ktick | population_idle_share_bin | idle_run_p90_bin | busy_fraction_bin | staleness_mean_bin | staleness_p95_bin | gathers_per_trip_bin | same_zone_share_bin |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 30 | 0.780 | 6.343 | 0.028 | 24.0 | 0.953 | 92.9 | 224.0 | 1.769 | 0.282 |
| 4 | 30 | 1.000 | 10.0 [9.9,10.1] | 0.006 [0.006,0.007] | 9.767 [9.600,9.900] | 0.938 [0.937,0.939] | 85.7 [84.8,86.6] | 229.6 [225.7,233.6] | 3.162 [3.099,3.226] | 0.162 [0.153,0.170] |
| 8 | 30 | 1.000 | 10.1 [10.0,10.1] | 0.024 [0.022,0.026] | 20.9 [20.5,21.3] | 0.872 [0.869,0.874] | 81.4 [80.1,82.5] | 233.4 [229.0,237.6] | 3.620 [3.583,3.655] | 0.212 [0.197,0.227] |
| 12 | 30 | 1.000 | 9.513 [9.435,9.583] | 0.051 [0.048,0.053] | 33.6 [33.0,34.1] | 0.804 [0.802,0.807] | 77.5 [76.6,78.4] | 231.2 [227.9,234.8] | 3.790 [3.759,3.817] | 0.264 [0.243,0.284] |
| 16 | 30 | 1.000 | 8.867 [8.802,8.935] | 0.088 [0.084,0.091] | 47.7 [46.7,48.7] | 0.742 [0.738,0.746] | 72.9 [71.8,74.1] | 220.8 [216.5,225.2] | 3.819 [3.787,3.852] | 0.274 [0.240,0.309] |
| 20 | 30 | 0.996 [0.992,0.999] | 8.133 [8.058,8.215] | 0.142 [0.136,0.148] | 65.4 [63.9,67.0] | 0.673 [0.669,0.677] | 68.0 [67.2,68.8] | 208.9 [206.1,212.0] | 3.887 [3.862,3.910] | 0.368 [0.332,0.404] |
| 24 | 30 | 0.927 [0.901,0.952] | 7.292 [7.213,7.378] | 0.188 [0.179,0.197] | 86.3 [84.6,88.0] | 0.624 [0.619,0.629] | 69.6 [68.8,70.4] | 217.0 [213.6,220.5] | 3.924 [3.901,3.946] | 0.431 [0.398,0.463] |
| 28 | 30 | 0.847 [0.833,0.863] | 6.670 [6.598,6.747] | 0.244 [0.231,0.255] | 104.5 [102.1,106.8] | 0.570 [0.562,0.578] | 67.0 [66.0,68.1] | 206.1 [202.7,210.1] | 3.935 [3.904,3.961] | 0.465 [0.423,0.505] |
| 32 | 30 | 0.761 [0.751,0.771] | 6.184 [6.100,6.270] | 0.281 [0.270,0.293] | 122.9 [120.5,125.1] | 0.527 [0.522,0.533] | 66.0 [65.6,66.4] | 200.3 [198.7,202.0] | 3.954 [3.929,3.974] | 0.508 [0.466,0.550] |
| 40 | 30 | 0.545 [0.514,0.576] | 5.059 [4.938,5.178] | 0.359 [0.348,0.369] | 159.7 [155.9,163.7] | 0.464 [0.460,0.468] | 72.1 [71.3,72.9] | 212.4 [209.8,215.0] | 3.994 [3.984,4.000] | 0.602 [0.566,0.634] |
| 48 | 30 | 0.435 [0.418,0.454] | 4.282 [4.174,4.376] | 0.405 [0.390,0.419] | 196.9 [191.9,202.3] | 0.426 [0.419,0.432] | 79.0 [78.0,80.1] | 225.1 [221.4,228.9] | 4.000 | 0.623 [0.584,0.656] |
| 64 | 30 | 0.385 [0.381,0.391] | 3.428 [3.365,3.480] | 0.469 [0.458,0.479] | 266.4 [258.3,274.7] | 0.370 [0.365,0.376] | 91.2 [89.7,92.7] | 235.6 [230.0,241.9] | 4.000 | 0.679 [0.647,0.707] |

Trend over K (cell means): population_idle_share_bin r=0.98; idle_run_p90_bin r=0.99; staleness_mean_bin r=-0.07; surv r=-0.86

## heuristic L0 (phase12 scripted, n=30 per K)

| K | n | surv | deposits_per_ktick | population_idle_share_bin | idle_run_p90_bin | busy_fraction_bin | staleness_mean_bin | staleness_p95_bin | gathers_per_trip_bin | same_zone_share_bin |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 30 | 1.000 | 6.167 | 0.027 | 24.0 | 0.955 | 93.7 | 224.0 | 1.682 | 0.267 |
| 8 | 30 | 1.000 | 10.1 [10.1,10.2] | 0.023 [0.022,0.024] | 20.3 [20.1,20.6] | 0.872 [0.870,0.874] | 81.4 [79.9,82.7] | 237.5 [232.1,242.6] | 3.642 [3.609,3.675] | 0.185 [0.166,0.202] |
| 16 | 30 | 1.000 | 8.720 [8.639,8.800] | 0.091 [0.086,0.095] | 48.3 [47.4,49.1] | 0.742 [0.738,0.746] | 75.1 [73.9,76.4] | 231.1 [226.6,235.7] | 3.835 [3.806,3.865] | 0.298 [0.270,0.325] |
| 24 | 30 | 1.000 | 7.265 [7.204,7.328] | 0.189 [0.182,0.197] | 84.8 [83.4,86.2] | 0.626 [0.621,0.631] | 72.7 [71.9,73.5] | 231.0 [228.1,234.1] | 3.936 [3.918,3.955] | 0.389 [0.345,0.429] |
| 32 | 30 | 1.000 | 6.257 [6.191,6.331] | 0.274 [0.262,0.285] | 121.0 [118.6,123.2] | 0.534 [0.527,0.541] | 69.8 [69.0,70.5] | 217.5 [214.4,220.6] | 3.970 [3.952,3.986] | 0.449 [0.405,0.490] |
| 48 | 30 | 0.986 [0.972,0.997] | 4.679 [4.621,4.736] | 0.405 [0.395,0.415] | 196.4 [193.3,199.5] | 0.408 [0.404,0.412] | 73.8 [73.3,74.3] | 203.3 [201.1,205.6] | 3.981 [3.964,3.994] | 0.552 [0.503,0.600] |
| 64 | 30 | 0.637 [0.606,0.667] | 3.474 [3.385,3.570] | 0.472 [0.461,0.483] | 267.7 [261.6,274.3] | 0.352 [0.348,0.357] | 89.1 [87.6,90.5] | 226.0 [221.3,231.2] | 3.997 [3.992,4.000] | 0.623 [0.582,0.660] |
| 96 | 30 | 0.455 [0.419,0.484] | 2.323 [2.166,2.456] | 0.572 [0.562,0.581] | 409.5 [397.1,421.7] | 0.288 [0.284,0.293] | 118.4 [116.5,120.3] | 273.9 [269.4,278.6] | 4.000 | 0.766 [0.750,0.781] |

Trend over K (cell means): population_idle_share_bin r=0.97; idle_run_p90_bin r=1.00; staleness_mean_bin r=0.61; surv r=-0.90

## heuristic L1 (phase12 scripted, n=30 per K)

| K | n | surv | deposits_per_ktick | population_idle_share_bin | idle_run_p90_bin | busy_fraction_bin | staleness_mean_bin | staleness_p95_bin | gathers_per_trip_bin | same_zone_share_bin |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 30 | 0.927 | 6.051 | 0.026 | 14.0 | 0.962 | 92.1 | 211.0 | 1.629 | 0.190 |
| 8 | 30 | 1.000 | 10.0 [9.9,10.1] | 0.024 [0.022,0.026] | 20.8 [20.4,21.1] | 0.873 [0.871,0.874] | 83.1 [82.1,84.0] | 238.4 [234.7,242.0] | 3.658 [3.613,3.706] | 0.215 [0.196,0.234] |
| 16 | 30 | 1.000 | 8.844 [8.769,8.913] | 0.088 [0.085,0.092] | 47.6 [46.8,48.4] | 0.743 [0.740,0.746] | 73.3 [72.1,74.5] | 221.0 [216.9,225.3] | 3.805 [3.779,3.832] | 0.267 [0.234,0.299] |
| 24 | 30 | 1.000 | 7.393 [7.319,7.467] | 0.195 [0.187,0.204] | 86.0 [84.0,87.9] | 0.617 [0.612,0.622] | 68.9 [67.9,70.0] | 214.9 [211.3,218.6] | 3.930 [3.909,3.950] | 0.420 [0.379,0.457] |
| 32 | 30 | 0.973 [0.960,0.985] | 6.200 [6.138,6.260] | 0.286 [0.277,0.295] | 123.9 [122.0,126.0] | 0.524 [0.519,0.528] | 65.9 [65.5,66.3] | 200.2 [198.7,201.7] | 3.949 [3.927,3.967] | 0.506 [0.464,0.543] |
| 48 | 30 | 0.687 [0.667,0.705] | 4.476 [4.390,4.548] | 0.406 [0.394,0.417] | 197.3 [193.1,201.5] | 0.417 [0.413,0.421] | 75.9 [75.2,76.8] | 210.3 [207.4,213.6] | 3.988 [3.975,3.998] | 0.611 [0.570,0.648] |
| 64 | 30 | 0.414 [0.396,0.439] | 3.372 [3.312,3.439] | 0.465 [0.454,0.477] | 264.9 [256.3,273.6] | 0.370 [0.364,0.376] | 91.1 [89.7,92.6] | 234.7 [229.1,240.8] | 4.000 | 0.669 [0.635,0.700] |
| 96 | 30 | 0.240 [0.229,0.257] | 1.973 [1.938,2.032] | 0.583 [0.568,0.597] | 390.9 [372.3,410.3] | 0.277 [0.267,0.286] | 114.7 [112.3,117.4] | 260.1 [253.1,267.4] | 4.000 | 0.763 [0.742,0.781] |

Trend over K (cell means): population_idle_share_bin r=0.97; idle_run_p90_bin r=1.00; staleness_mean_bin r=0.60; surv r=-0.93

## LLM LATSTRESS cells by realized gap

| cell | n | gap_med (mean) | surv | deposits_per_ktick | population_idle_share_bin | idle_run_p90_bin | busy_fraction_bin | staleness_mean_bin | observe_share | failed_pre_per100 | error_rate_trace | interrupts_per100disp | latency_advanced_p50_trace | share_advance_gt_gather_duration_trace |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna|LATSTRESS|paused|low | 10 | 4.0 (6.6) | 1.000 | 37.7 [35.9,39.3] | 0.296 [0.236,0.353] | 32.6 [27.9,37.6] | 0.462 [0.422,0.505] | 64.4 [47.7,80.5] | 0.017 [0.014,0.019] | 0.103 [0.044,0.172] | 0.002 [0.001,0.003] | 0.144 [0.037,0.294] | 0.000 | 0.000 |
| luna|LATSTRESS|replay_8Hz|low | 40 | 19.0 (20.7) | 0.463 [0.440,0.487] | 9.423 [8.626,10.149] | 0.442 [0.410,0.483] | 132.7 [106.1,179.4] | 0.367 [0.339,0.393] | 46.1 [33.0,69.4] | 0.349 [0.310,0.395] | 2.544 [1.607,3.565] | 0.051 [0.032,0.071] | 0.347 [0.149,0.583] | 12.0 [11.5,12.5] | 1.000 |
| luna|LATSTRESS|replay_16Hz|low | 40 | 27.0 (34.0) | 0.367 [0.353,0.381] | 5.584 [5.032,6.090] | 0.545 [0.511,0.581] | 188.0 [162.2,230.1] | 0.301 [0.278,0.324] | 56.3 [45.6,75.4] | 0.246 [0.206,0.290] | 4.540 [2.877,6.343] | 0.091 [0.058,0.127] | 0.071 [0.000,0.214] | 22.8 [22.1,23.4] | 1.000 |
| nemotron|LATSTRESS|paused|low | 6 | 2.0 (7.5) | 0.790 [0.680,0.903] | 22.2 [18.2,26.3] | 0.093 [0.078,0.107] | 33.9 [27.4,40.3] | 0.719 [0.647,0.792] | 21.9 [17.1,27.6] | 0.096 [0.084,0.109] | 2.117 [0.980,3.273] | 0.044 [0.020,0.068] | 1.593 [0.178,3.621] | 0.000 | 0.000 |
| nemotron|LATSTRESS|replay_8Hz|low | 35 | 31.5 (41.0) | 0.311 [0.305,0.318] | 3.782 [3.496,4.044] | 0.474 [0.425,0.515] | 189.1 [175.7,200.7] | 0.423 [0.387,0.464] | 64.0 [44.7,93.0] | 0.505 [0.495,0.520] | 0.103 [0.000,0.260] | 0.003 [0.000,0.006] | 0.000 | 18.9 [18.1,19.6] | 1.000 |
| nemotron|LATSTRESS|replay_16Hz|low | 35 | 45.5 (61.1) | 0.289 [0.286,0.293] | 1.769 [1.561,1.937] | 0.506 [0.470,0.538] | 299.7 [261.6,343.4] | 0.380 [0.355,0.405] | 85.8 [67.1,110.4] | 0.515 [0.500,0.530] | 0.378 [0.092,0.762] | 0.008 [0.002,0.015] | 0.000 | 30.1 [29.0,31.0] | 1.000 |
| terra|LATSTRESS|paused|low | 5 | 4.0 (7.5) | 1.000 | 31.8 [28.8,35.2] | 0.457 [0.392,0.528] | 43.0 [32.7,54.2] | 0.386 [0.344,0.423] | 96.1 [67.0,124.4] | 0.018 [0.011,0.025] | 0.254 [0.119,0.361] | 0.005 [0.002,0.007] | 0.135 [0.040,0.229] | 0.000 | 0.000 |
| terra|LATSTRESS|injected_2Hz|low | 2 | 6.0 (7.2) | 1.000 | 33.1 [31.1,35.1] | 0.360 [0.352,0.367] | 25.4 [24.0,26.8] | 0.408 [0.399,0.417] | 29.1 [18.9,39.3] | 0.525 [0.497,0.554] | 0.532 [0.313,0.751] | 0.011 [0.006,0.015] | 0.462 [0.216,0.708] | 3.000 | 0.274 [0.272,0.277] |
| terra|LATSTRESS|replay_4Hz|low | 5 | 7.0 (8.5) | 1.000 | 29.3 [25.8,32.1] | 0.441 [0.413,0.473] | 35.9 [28.8,45.3] | 0.346 [0.321,0.364] | 17.4 [15.1,20.8] | 0.147 [0.100,0.184] | 1.607 [1.001,2.212] | 0.032 [0.020,0.044] | 0.070 [0.000,0.211] | 6.600 [6.000,7.800] | 0.984 [0.979,0.989] |
| terra|LATSTRESS|injected_4Hz|low | 5 | 8.0 (9.5) | 1.000 | 27.2 [26.6,27.8] | 0.454 [0.425,0.483] | 36.6 [35.7,37.5] | 0.331 [0.308,0.354] | 20.8 [17.4,24.3] | 0.281 [0.260,0.302] | 1.268 [0.769,1.878] | 0.025 [0.015,0.038] | 0.117 [0.000,0.236] | 6.000 | 0.982 [0.975,0.988] |
| terra|LATSTRESS|injected_8Hz|low | 3 | 13.0 (14.3) | 0.807 [0.699,0.946] | 17.1 [16.3,17.5] | 0.478 [0.436,0.523] | 62.8 [58.9,68.4] | 0.313 [0.279,0.347] | 17.0 [16.6,17.4] | 0.042 [0.017,0.061] | 2.842 [2.459,3.448] | 0.057 [0.049,0.069] | 0.149 [0.000,0.448] | 11.7 [11.0,12.0] | 1.000 |
| terra|LATSTRESS|replay_8Hz|low | 10 | 13.2 (15.3) | 0.769 [0.702,0.840] | 15.9 [14.9,16.9] | 0.466 [0.441,0.490] | 67.3 [61.4,73.6] | 0.328 [0.307,0.350] | 19.8 [18.9,20.6] | 0.081 [0.056,0.109] | 1.821 [1.270,2.392] | 0.036 [0.025,0.048] | 0.094 [0.000,0.231] | 12.0 [11.6,12.4] | 1.000 |
| terra|LATSTRESS|replay_16Hz|low | 10 | 24.2 (27.5) | 0.413 [0.396,0.430] | 7.801 [7.269,8.309] | 0.555 [0.532,0.576] | 135.7 [122.2,148.3] | 0.288 [0.272,0.302] | 34.3 [32.4,36.4] | 0.098 [0.071,0.133] | 5.267 [4.318,6.309] | 0.105 [0.086,0.126] | 0.000 | 22.6 [21.9,23.2] | 1.000 |
| terra|LATSTRESS|injected_16Hz|low | 3 | 26.0 (28.6) | 0.433 [0.391,0.492] | 6.984 [5.844,7.555] | 0.581 [0.533,0.646] | 139.3 [105.4,182.6] | 0.275 [0.240,0.303] | 38.1 [33.1,46.7] | 0.141 [0.063,0.286] | 2.973 [2.041,3.704] | 0.059 [0.041,0.074] | 0.000 | 24.2 [23.0,25.0] | 1.000 |

## Within-controller trends on gap_med over LATSTRESS episodes (all keeper arms pooled)

| controller | metric | n | r | r ci95 | slope per tick of gap | slope ci95 |
|---|---|---:|---:|---|---:|---|
| terra | population_idle_share_bin | 43 | 0.69 | [0.45, 0.86] | 0.0063 | [0.0039, 0.0086] |
| terra | idle_run_p90_bin | 43 | 0.94 | [0.90, 0.97] | 5.3500 | [4.5508, 6.1455] |
| terra | staleness_mean_bin | 43 | -0.21 | [-0.43, 0.31] | -0.7153 | [-1.9336, 0.5185] |
| terra | observe_share | 43 | -0.18 | [-0.44, 0.16] | -0.0028 | [-0.0085, 0.0019] |
| terra | failed_pre_per100 | 43 | 0.79 | [0.69, 0.88] | 0.1999 | [0.1374, 0.2670] |
| terra | error_rate_trace | 43 | 0.79 | [0.69, 0.88] | 0.0040 | [0.0027, 0.0053] |
| terra | interrupts_per100disp | 43 | -0.35 | [-0.51, -0.20] | -0.0078 | [-0.0130, -0.0035] |
| terra | surv | 43 | -0.95 | [-0.97, -0.92] | -0.0306 | [-0.0332, -0.0285] |
| luna | population_idle_share_bin | 89 | 0.40 | [0.23, 0.56] | 0.0049 | [0.0027, 0.0072] |
| luna | idle_run_p90_bin | 89 | 0.47 | [0.23, 0.89] | 4.1642 | [3.0369, 4.9948] |
| luna | staleness_mean_bin | 89 | -0.02 | [-0.16, 0.31] | -0.0698 | [-0.5886, 0.4440] |
| luna | observe_share | 89 | 0.57 | [0.43, 0.69] | 0.0078 | [0.0060, 0.0092] |
| luna | failed_pre_per100 | 89 | -0.08 | [-0.23, 0.07] | -0.0356 | [-0.1031, 0.0357] |
| luna | error_rate_trace | 89 | -0.08 | [-0.23, 0.07] | -0.0007 | [-0.0021, 0.0007] |
| luna | interrupts_per100disp | 89 | -0.21 | [-0.33, -0.08] | -0.0113 | [-0.0216, -0.0042] |
| luna | surv | 89 | -0.79 | [-0.85, -0.72] | -0.0151 | [-0.0188, -0.0113] |
| nemotron | population_idle_share_bin | 75 | 0.61 | [0.34, 0.78] | 0.0062 | [0.0033, 0.0081] |
| nemotron | idle_run_p90_bin | 75 | 0.82 | [0.74, 0.89] | 5.2234 | [4.0598, 6.6108] |
| nemotron | staleness_mean_bin | 75 | 0.19 | [-0.16, 0.83] | 0.7589 | [-0.7909, 1.9877] |
| nemotron | observe_share | 75 | 0.72 | [0.53, 0.82] | 0.0056 | [0.0031, 0.0074] |
| nemotron | failed_pre_per100 | 75 | -0.28 | [-0.56, 0.03] | -0.0192 | [-0.0391, 0.0017] |
| nemotron | error_rate_trace | 75 | -0.30 | [-0.57, 0.01] | -0.0004 | [-0.0008, 0.0000] |
| nemotron | interrupts_per100disp | 75 | -0.38 | [-0.57, -0.25] | -0.0195 | [-0.0476, 0.0000] |
| nemotron | surv | 75 | -0.67 | [-0.79, -0.50] | -0.0062 | [-0.0090, -0.0028] |

## Idle share at matched gap: LLM cell vs heuristic K (LATSTRESS)

| cell | gap_med | LLM pop idle | heur pop idle @gap_med | LLM idle_run_p90 | heur idle_run_p90 @gap | LLM staleness_mean | heur staleness @gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| luna|LATSTRESS|paused|low | 4.0 | 0.296 | 0.126 | 33 | 11 | 64 | 9 |
| luna|LATSTRESS|replay_8Hz|low | 19.0 | 0.442 | 0.615 | 133 | 71 | 46 | 20 |
| luna|LATSTRESS|replay_16Hz|low | 27.0 | 0.545 | 0.662 | 188 | 103 | 56 | 26 |
| nemotron|LATSTRESS|paused|low | 2.0 | 0.093 | 0.079 | 34 | 6 | 22 | 10 |
| nemotron|LATSTRESS|replay_8Hz|low | 31.5 | 0.474 | 0.657 | 189 | 121 | 64 | 31 |
| nemotron|LATSTRESS|replay_16Hz|low | 45.5 | 0.506 | 0.657 | 300 | 123 | 86 | 31 |
| terra|LATSTRESS|paused|low | 4.0 | 0.457 | 0.126 | 43 | 11 | 96 | 9 |
| terra|LATSTRESS|injected_2Hz|low | 6.0 | 0.360 | 0.346 | 25 | 19 | 29 | 8 |
| terra|LATSTRESS|replay_4Hz|low | 7.0 | 0.441 | 0.456 | 36 | 23 | 17 | 8 |
| terra|LATSTRESS|injected_4Hz|low | 8.0 | 0.454 | 0.490 | 37 | 27 | 21 | 9 |
| terra|LATSTRESS|injected_8Hz|low | 13.0 | 0.478 | 0.578 | 63 | 47 | 17 | 14 |
| terra|LATSTRESS|replay_8Hz|low | 13.2 | 0.466 | 0.580 | 67 | 48 | 20 | 14 |
| terra|LATSTRESS|replay_16Hz|low | 24.2 | 0.555 | 0.665 | 136 | 92 | 34 | 24 |
| terra|LATSTRESS|injected_16Hz|low | 26.0 | 0.581 | 0.663 | 139 | 99 | 38 | 25 |

## Reading

The heuristic half holds in every reference grid: population idle share rises monotonically with K (LATSTRESS 0.06 at K=1 to 0.66 at K=32, r 0.83 over cells; E133B50 0.03 to 0.47, r 0.98; L0 and L1 r 0.97), idle_run_p90 tracks K exactly (r 1.00), busy fraction falls from 0.89 to 0.21, and survival falls with it; bin staleness rises with K only on LATSTRESS (r 0.97). The LLM half is model-specific rather than uniform. Idle also rises with realized gap for all three models (terra r 0.69 [0.45, 0.86], luna 0.40, Nemotron 0.61), but at matched gap the LLMs idle less than the heuristic (terra 0.47 vs 0.58 at gap 13; 0.56 vs 0.67 at 24), so the gate-boundary idleness is the heuristic's larger deficit, not the LLMs'. Polling rises with gap for luna (observe share r 0.57 [0.43, 0.69]) and Nemotron (0.72 [0.53, 0.82]) but not terra (-0.18). Stale dispatches, read as failed preconditions per 100 turns, rise with gap for terra (r 0.79 [0.69, 0.88], 0.20 per tick) but not luna (-0.08) or Nemotron (-0.28). Interrupts fall with gap for all three.

## Verdict

Mixed. The scripted half is supported (idle at gate boundaries, monotone in K in three grids). The LLM half splits by model: terra degrades through stale and failed dispatches, luna and Nemotron through polling, and all three also accumulate idle with gap, though less than the heuristic at the same gap.

## Episode keys for the reading pass

terra 8 Hz: 3 highest failed_pre_per100 and 3 highest population idle:

- misc/seed-tl_terra_8b/seed_tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s209_a1 (failed_pre_per100=3.205, surv=0.66, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s201_a1 (failed_pre_per100=3.141, surv=0.80, loss)
- misc/seed-tl_terra_8b/seed_tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s210_a1 (failed_pre_per100=2.286, surv=0.76, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s201_a1 (population_idle_share_bin=0.513, surv=0.80, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s204_a1 (population_idle_share_bin=0.510, surv=0.78, loss)
- misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s205_a1 (population_idle_share_bin=0.502, surv=0.88, loss)

luna 8 Hz: 3 highest failed_pre_per100 and 3 highest population idle:

- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s231_a1 (failed_pre_per100=12.245, surv=0.46, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s226_a1 (failed_pre_per100=9.524, surv=0.51, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s237_a1 (failed_pre_per100=8.547, surv=0.48, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s217_a1 (population_idle_share_bin=1.000, surv=0.27, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s212_a1 (population_idle_share_bin=0.591, surv=0.41, loss)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s209_a1 (population_idle_share_bin=0.581, surv=0.39, loss)

nemotron 8 Hz: 3 highest failed_pre_per100 and 3 highest population idle:

- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s234_a1 (failed_pre_per100=1.887, surv=0.30, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s226_a1 (failed_pre_per100=1.724, surv=0.31, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s211_a1 (failed_pre_per100=0.000, surv=0.32, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s215_a1 (population_idle_share_bin=0.810, surv=0.37, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s211_a1 (population_idle_share_bin=0.732, surv=0.32, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s230_a1 (population_idle_share_bin=0.588, surv=0.32, loss)

Scripted digests: heuristic LATSTRESS K=13, 22, 32 (local ref):

- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k13/heuristic_LATSTRESS_k13_s1_a1 (surv=0.52, loss)
- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k13/heuristic_LATSTRESS_k13_s2_a1 (surv=0.52, loss)
- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k13/heuristic_LATSTRESS_k13_s3_a1 (surv=0.52, loss)
- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k22/heuristic_LATSTRESS_k22_s1_a1 (surv=0.47, loss)
- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k22/heuristic_LATSTRESS_k22_s2_a1 (surv=0.47, loss)
- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k22/heuristic_LATSTRESS_k22_s3_a1 (surv=0.47, loss)
- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k32/heuristic_LATSTRESS_k32_s1_a1 (surv=0.37, loss)
- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k32/heuristic_LATSTRESS_k32_s2_a1 (surv=0.37, loss)
- local/behavior_heuristic_ref_v1/heuristic_LATSTRESS_k32/heuristic_LATSTRESS_k32_s3_a1 (surv=0.37, loss)