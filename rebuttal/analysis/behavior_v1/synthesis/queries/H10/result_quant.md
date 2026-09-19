# H10: Nemotron's single-slot trips and same-lane convergence are stable across conditions and effort (a policy trait, not a condition response)

## Test as run

- Rows: every Nemotron episode with a bin (keeper and non-keeper, all levels, arms, efforts; infra-excluded dropped; the corrected/phase12 episodes with reasoning_effort unset are excluded because their gathers_per_trip reads ~1.0 with slots_used_max 0, an older trace/bin schema), grouped by cell; terra and luna likewise for the spread comparison.
- Metrics: gathers_per_trip_bin, slots_used_max_trace, items_on_return_mean_trace (single-slot trips); spatial_division_score_bin, same_zone_share_bin, division_score_trace, gather_power_per_ktick_trace share of all lane gathers (same-lane convergence on power).
- Stability statistic: between-cell sd of cell means divided by pooled within-cell sd (ratio < 1 means cells overlap, i.e. the trait does not move with condition), and the range of cell means; bootstrap CIs per cell (2000).

## nemotron: by cell (n episodes)

| cell | n | keeper | gathers_per_trip_bin | slots_used_max_trace | items_on_return_mean_trace | spatial_division_score_bin | same_zone_share_bin | division_score_trace | power_gather_share | surv |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| nemotron|E133B50|paused|high | 10 | 8 | 1.35 [1.18,1.51] | 3.30 [2.70,3.80] | 7.1 [6.3,7.9] | 0.475 [0.330,0.625] | 0.061 [0.051,0.072] | 0.424 [0.296,0.551] | 0.548 [0.529,0.570] | 0.507 [0.446,0.557] |
| nemotron|E133B50|paused|low | 12 | 9 | 1.29 [1.08,1.49] | 2.92 [2.17,3.67] | 7.6 [6.0,9.2] | 0.519 [0.367,0.666] | 0.098 [0.071,0.124] | 0.276 [0.160,0.413] | 0.583 [0.459,0.708] | 0.394 [0.348,0.440] |
| nemotron|E133B50|replay_8Hz|low | 8 | 8 | 1.50 [1.07,2.11] | 2.75 [1.88,3.62] | 8.5 [5.8,12.4] | 0.814 [0.661,0.958] | 0.249 [0.138,0.354] | 0.281 [0.101,0.517] | 0.788 [0.698,0.883] | 0.284 [0.261,0.307] |
| nemotron|E160S130B50|paused|low | 9 | 8 | 1.03 [0.95,1.15] | 1.56 [1.00,2.22] | 5.8 [4.8,7.3] | 0.678 [0.453,0.901] | 0.083 [0.056,0.118] | 0.316 [0.191,0.464] | 0.612 [0.520,0.702] | 0.264 [0.251,0.278] |
| nemotron|E160S130B50|replay_8Hz|low | 7 | 7 | 1.37 [1.04,1.87] | 2.71 [1.86,3.57] | 7.0 [5.4,9.5] | 0.890 [0.727,1.000] | 0.206 [0.154,0.262] | 0.103 [0.017,0.205] | 0.628 [0.402,0.774] | 0.237 [0.222,0.246] |
| nemotron|FLOODR3|paused|low | 5 | 4 | 1.83 [1.31,2.36] | 3.60 [2.80,4.00] | 9.6 [7.1,12.2] | 0.702 [0.454,0.949] | 0.095 [0.068,0.122] | 0.511 [0.190,0.832] | 0.412 [0.283,0.557] | 0.450 [0.349,0.552] |
| nemotron|FLOODR3|replay_8Hz|low | 3 | 3 | 1.91 [1.17,2.75] | 3.33 [2.00,4.00] | 9.5 [5.8,13.8] | 0.711 [0.333,1.000] | 0.432 [0.120,0.696] | 0.237 [0.095,0.467] | 0.436 [0.067,0.625] | 0.262 [0.225,0.283] |
| nemotron|LATSTRESS|paused|low | 6 | 6 | 1.00 [0.75,1.31] | 3.00 [2.00,3.83] | 5.6 [3.9,8.0] | 0.351 [0.145,0.575] | 0.304 [0.265,0.354] | 0.231 [0.102,0.351] | 0.582 [0.508,0.654] | 0.790 [0.680,0.903] |
| nemotron|LATSTRESS|replay_16Hz|low | 34 | 34 | 1.35 [1.09,1.71] | 1.35 [1.09,1.71] | 6.8 [5.4,8.5] | 0.939 [0.864,1.000] (n33) | 0.477 [0.440,0.518] | 0.439 [0.273,0.606] (n33) | 0.738 [0.647,0.826] | 0.290 [0.286,0.294] |
| nemotron|LATSTRESS|replay_8Hz|low | 34 | 34 | 1.25 [1.03,1.53] | 1.29 [1.06,1.59] | 6.4 [5.2,7.8] | 0.934 [0.864,0.990] (n33) | 0.500 [0.458,0.541] | 0.303 [0.171,0.444] (n33) | 0.643 [0.577,0.704] | 0.312 [0.306,0.318] |
| nemotron|THAW|paused|low | 8 | 5 | 1.26 [1.00,1.54] | 3.00 [2.25,3.75] | 6.6 [5.3,8.2] | 0.557 [0.413,0.719] | 0.085 [0.060,0.109] | 0.456 [0.344,0.630] | 0.625 [0.562,0.681] | 0.358 [0.332,0.392] |
| nemotron|THAW|replay_8Hz|low | 8 | 5 | 1.68 [1.17,2.42] | 2.88 [1.75,3.63] | 8.4 [5.9,12.1] | 0.924 [0.812,1.000] | 0.297 [0.264,0.337] | 0.299 [0.066,0.601] | 0.698 [0.592,0.814] | 0.290 [0.265,0.318] |

## terra: by cell (n episodes)

| cell | n | keeper | gathers_per_trip_bin | slots_used_max_trace | items_on_return_mean_trace | spatial_division_score_bin | same_zone_share_bin | division_score_trace | power_gather_share | surv |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| terra|E133B50|paused|low | 10 | 8 | 3.52 [3.37,3.64] | 4.00 | 17.4 [16.8,18.0] | 0.494 [0.372,0.622] | 0.219 [0.189,0.250] | 0.462 [0.335,0.599] | 0.489 [0.479,0.500] | 1.000 |
| terra|E160S130B50|paused|low | 8 | 7 | 3.67 [3.50,3.79] | 4.00 | 18.4 [17.5,19.0] | 0.519 [0.393,0.642] | 0.158 [0.129,0.188] | 0.512 [0.382,0.641] | 0.480 [0.458,0.500] | 0.975 [0.925,1.000] |
| terra|FLOODR3|paused|high | 4 | 4 | 3.64 [3.46,3.86] | 4.00 | 17.8 [16.9,19.1] | 0.442 [0.197,0.680] | 0.200 [0.148,0.251] | 0.363 [0.047,0.680] | 0.445 [0.416,0.476] | 0.943 [0.881,1.000] |
| terra|FLOODR3|paused|low | 9 | 7 | 3.70 [3.62,3.79] | 4.00 | 18.3 [17.8,18.8] | 0.575 [0.372,0.779] | 0.188 [0.134,0.240] | 0.577 [0.405,0.756] | 0.433 [0.420,0.446] | 0.908 [0.866,0.955] |
| terra|L0|paused|low | 2 | 2 | 3.58 [3.43,3.72] | 4.00 | 17.8 [17.0,18.7] | 0.934 [0.930,0.939] | 0.462 [0.451,0.473] | 0.934 [0.930,0.939] | 0.499 [0.484,0.515] | 1.000 |
| terra|L0|replay_8Hz|low | 2 | 2 | 3.06 [2.56,3.57] | 4.00 | 17.0 [15.6,18.4] | 0.723 [0.446,1.000] | 0.502 [0.476,0.528] | 0.769 [0.538,1.000] | 0.419 [0.348,0.490] | 0.636 [0.445,0.828] |
| terra|L1|paused|low | 2 | 0 | 3.53 [3.27,3.79] | 4.00 | 17.9 [16.6,19.2] | 0.964 [0.929,1.000] | 0.310 [0.297,0.323] | 0.964 [0.929,1.000] | 0.504 [0.481,0.527] | 1.000 |
| terra|LATSTRESS|injected_16Hz|low | 3 | 3 | 2.46 [2.14,3.00] | 4.00 | 12.7 [10.7,15.0] | 0.952 [0.857,1.000] | 0.480 [0.373,0.633] | 0.952 [0.857,1.000] | 0.474 [0.400,0.556] | 0.433 [0.391,0.492] |
| terra|LATSTRESS|injected_2Hz|low | 2 | 2 | 2.59 [2.37,2.82] | 4.00 | 16.0 [14.9,17.1] | 0.783 [0.665,0.900] | 0.377 [0.317,0.438] | 0.783 [0.665,0.902] | 0.496 [0.492,0.500] | 1.000 |
| terra|LATSTRESS|injected_4Hz|low | 5 | 5 | 3.24 [2.82,3.67] | 4.00 | 19.0 [18.1,19.9] | 0.703 [0.554,0.860] | 0.361 [0.331,0.390] | 0.702 [0.550,0.859] | 0.500 [0.496,0.504] | 1.000 |
| terra|LATSTRESS|injected_8Hz|low | 3 | 3 | 2.59 [2.15,3.06] | 4.00 | 14.5 [13.1,16.9] | 0.587 [0.071,0.960] | 0.315 [0.261,0.358] | 0.722 [0.476,0.960] | 0.485 [0.465,0.508] | 0.807 [0.699,0.946] |
| terra|LATSTRESS|paused|low | 5 | 5 | 2.50 [2.18,2.82] | 4.00 | 15.7 [14.7,16.7] | 0.880 [0.811,0.958] | 0.575 [0.523,0.630] | 0.876 [0.803,0.958] | 0.495 [0.479,0.513] | 1.000 |
| terra|LATSTRESS|replay_16Hz|low | 10 | 10 | 2.37 [2.08,2.64] | 3.80 [3.40,4.00] | 13.5 [11.7,15.0] | 0.973 [0.936,1.000] | 0.524 [0.488,0.556] | 0.973 [0.936,1.000] | 0.478 [0.456,0.500] | 0.413 [0.396,0.430] |
| terra|LATSTRESS|replay_4Hz|low | 5 | 5 | 3.60 [3.36,3.84] | 4.00 | 19.6 [19.0,20.0] | 0.909 [0.835,0.979] | 0.388 [0.357,0.427] | 0.891 [0.782,0.979] | 0.496 [0.478,0.511] | 1.000 |
| terra|LATSTRESS|replay_8Hz|low | 10 | 10 | 2.63 [2.29,2.98] | 4.00 | 14.7 [13.1,16.5] | 0.729 [0.554,0.876] | 0.397 [0.359,0.433] | 0.708 [0.527,0.863] | 0.490 [0.475,0.508] | 0.769 [0.702,0.840] |
| terra|THAW|paused|low | 11 | 7 | 3.67 [3.47,3.82] | 4.00 | 18.4 [17.4,19.2] | 0.470 [0.348,0.606] | 0.189 [0.156,0.221] | 0.397 [0.296,0.510] | 0.476 [0.466,0.485] | 0.987 [0.969,1.000] |
| terra|THAW|replay_16Hz|low | 3 | 3 | 3.58 [3.54,3.65] | 4.00 | 18.1 [17.2,19.2] | 0.636 [0.250,1.000] | 0.202 [0.097,0.258] | 0.632 [0.228,0.979] | 0.466 [0.453,0.490] | 0.845 [0.740,0.944] |
| terra|THAW|replay_8Hz|low | 6 | 4 | 3.06 [2.49,3.55] | 3.67 [3.00,4.00] | 15.3 [12.1,17.9] | 0.560 [0.352,0.800] | 0.154 [0.119,0.188] | 0.518 [0.287,0.792] | 0.463 [0.443,0.480] | 0.874 [0.679,0.994] |

## luna: by cell (n episodes)

| cell | n | keeper | gathers_per_trip_bin | slots_used_max_trace | items_on_return_mean_trace | spatial_division_score_bin | same_zone_share_bin | division_score_trace | power_gather_share | surv |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna|E133B50|paused|high | 3 | 0 | 3.45 [3.40,3.50] | 4.00 | 16.8 [16.2,17.1] | 0.990 [0.970,1.000] | 0.203 [0.165,0.232] | 0.990 [0.970,1.000] | 0.491 [0.484,0.496] | 1.000 |
| luna|E133B50|paused|low | 8 | 4 | 3.30 [2.79,3.61] | 4.00 | 16.7 [14.1,18.3] | 0.749 [0.536,0.934] | 0.166 [0.142,0.197] | 0.804 [0.649,0.935] | 0.477 [0.464,0.490] | 0.944 [0.831,1.000] |
| luna|E133B50|replay_16Hz|low | 3 | 0 | 1.98 [1.00,3.17] | 3.00 [1.00,4.00] | 10.2 [5.0,16.4] | 0.478 [0.100,0.929] | 0.187 [0.096,0.314] | 0.804 [0.650,0.929] | 0.391 [0.300,0.565] | 0.391 [0.306,0.469] |
| luna|E133B50|replay_2Hz|low | 3 | 0 | 2.49 [2.21,2.74] | 4.00 | 12.5 [11.0,13.9] | 0.929 [0.899,0.966] | 0.068 [0.051,0.083] | 0.930 [0.898,0.966] | 0.486 [0.479,0.496] | 1.000 |
| luna|E133B50|replay_4Hz|low | 3 | 0 | 2.90 [2.69,3.03] | 4.00 | 13.9 [13.7,14.0] | 0.709 [0.483,0.933] | 0.135 [0.121,0.147] | 0.649 [0.330,0.906] | 0.478 [0.469,0.487] | 1.000 |
| luna|E133B50|replay_8Hz|low | 8 | 4 | 3.40 [3.17,3.59] | 4.00 | 17.0 [16.1,18.0] | 0.579 [0.374,0.786] | 0.164 [0.127,0.203] | 0.654 [0.497,0.823] | 0.476 [0.463,0.489] | 1.000 |
| luna|E133|paused|low | 2 | 0 | 3.60 [3.50,3.71] | 4.00 | 17.7 [17.6,17.7] | 0.936 [0.873,1.000] | 0.214 [0.173,0.255] | 0.937 [0.874,1.000] | 0.480 [0.464,0.496] | 1.000 |
| luna|E140|paused|low | 2 | 0 | 3.41 [3.34,3.47] | 4.00 | 17.1 [17.0,17.3] | 0.799 [0.633,0.964] | 0.126 [0.114,0.138] | 0.849 [0.733,0.965] | 0.472 [0.466,0.479] | 1.000 |
| luna|E160S130B50|paused|high | 6 | 6 | 3.89 [3.77,3.98] | 4.00 | 19.4 [18.7,19.9] | 0.627 [0.434,0.822] | 0.172 [0.144,0.197] | 0.605 [0.384,0.827] | 0.471 [0.447,0.490] | 1.000 |
| luna|E160S130B50|paused|low | 11 | 10 | 3.05 [2.50,3.54] | 3.55 [2.91,4.00] | 15.8 [12.9,18.4] | 0.772 [0.650,0.888] | 0.155 [0.134,0.178] | 0.784 [0.671,0.893] | 0.469 [0.453,0.484] | 0.767 [0.630,0.884] |
| luna|E160S130B50|replay_8Hz|low | 3 | 2 | 3.17 [2.50,3.60] | 4.00 | 16.1 [12.7,18.6] | 0.221 [0.097,0.364] | 0.209 [0.135,0.301] | 0.428 [0.337,0.595] | 0.485 [0.455,0.519] | 0.872 [0.750,0.953] |
| luna|FLOODR3|paused|low | 4 | 3 | 3.07 [1.81,3.89] | 3.50 [2.50,4.00] | 15.7 [9.2,19.7] | 0.608 [0.394,0.775] | 0.102 [0.070,0.120] | 0.711 [0.656,0.766] | 0.398 [0.370,0.419] | 0.652 [0.437,0.836] |
| luna|FLOODR3|replay_8Hz|low | 2 | 2 | 3.12 [3.03,3.21] | 4.00 | 15.4 [14.8,16.0] | 0.406 [0.342,0.471] | 0.140 [0.122,0.158] | 0.474 [0.315,0.633] | 0.409 [0.374,0.444] | 0.926 [0.855,0.997] |
| luna|LATSTRESS|paused|low | 10 | 10 | 2.60 [2.43,2.75] | 4.00 | 12.9 [11.9,13.7] | 0.876 [0.760,0.955] | 0.469 [0.418,0.514] | 0.885 [0.784,0.955] | 0.491 [0.481,0.500] | 1.000 |
| luna|LATSTRESS|replay_16Hz|low | 39 | 39 | 2.35 [2.08,2.61] | 3.26 [2.97,3.51] | 13.0 [11.6,14.5] | 0.892 [0.809,0.957] | 0.550 [0.524,0.576] | 0.935 [0.884,0.976] | 0.433 [0.408,0.459] | 0.370 [0.356,0.382] |
| luna|LATSTRESS|replay_8Hz|low | 39 | 39 | 1.91 [1.67,2.17] | 3.05 [2.77,3.33] | 10.2 [8.9,11.5] | 0.722 [0.629,0.810] | 0.506 [0.481,0.530] | 0.778 [0.706,0.843] | 0.445 [0.428,0.460] | 0.468 [0.448,0.492] |
| luna|THAW|paused|low | 7 | 4 | 2.62 [1.98,3.23] | 3.29 [2.43,3.86] | 13.3 [9.9,16.6] | 0.641 [0.411,0.853] | 0.147 [0.117,0.191] | 0.647 [0.379,0.871] | 0.480 [0.454,0.504] | 0.721 [0.567,0.865] |
| luna|THAW|replay_8Hz|low | 6 | 4 | 3.22 [2.77,3.58] | 4.00 | 16.4 [14.3,17.9] | 0.432 [0.278,0.637] | 0.183 [0.137,0.226] | 0.553 [0.345,0.770] | 0.466 [0.437,0.495] | 0.820 [0.660,0.962] |

## Stability across cells (cells with n >= 3)

| controller | metric | n cells | n episodes | grand mean | min cell mean | max cell mean | between sd / pooled within sd |
|---|---|---:|---:|---:|---:|---:|---:|
| nemotron | gathers_per_trip_bin | 12 | 144 | 1.34 | 1.00 | 1.91 | 0.38 |
| nemotron | slots_used_max_trace | 12 | 144 | 2.12 | 1.29 | 3.60 | 0.71 |
| nemotron | items_on_return_mean_trace | 12 | 144 | 7.0 | 5.6 | 9.6 | 0.34 |
| nemotron | spatial_division_score_bin | 12 | 144 | 0.783 | 0.351 | 0.939 | 0.85 |
| nemotron | same_zone_share_bin | 12 | 144 | 0.318 | 0.061 | 0.500 | 1.53 |
| nemotron | division_score_trace | 12 | 144 | 0.342 | 0.103 | 0.511 | 0.31 |
| nemotron | power_gather_share | 12 | 144 | 0.646 | 0.412 | 0.788 | 0.53 |
| nemotron | surv | 12 | 144 | 0.344 | 0.237 | 0.790 | 2.80 |
| terra | gathers_per_trip_bin | 14 | 92 | 3.19 | 2.37 | 3.70 | 1.30 |
| terra | slots_used_max_trace | 14 | 92 | 3.96 | 3.67 | 4.00 | 0.34 |
| terra | items_on_return_mean_trace | 14 | 92 | 16.8 | 12.7 | 19.6 | 1.09 |
| terra | spatial_division_score_bin | 14 | 92 | 0.658 | 0.442 | 0.973 | 0.78 |
| terra | same_zone_share_bin | 14 | 92 | 0.302 | 0.154 | 0.575 | 2.28 |
| terra | division_score_trace | 14 | 92 | 0.640 | 0.363 | 0.973 | 0.88 |
| terra | power_gather_share | 14 | 92 | 0.476 | 0.433 | 0.500 | 0.69 |
| terra | surv | 14 | 92 | 0.858 | 0.413 | 1.000 | 2.31 |
| luna | gathers_per_trip_bin | 15 | 153 | 2.58 | 1.91 | 3.89 | 0.74 |
| luna | slots_used_max_trace | 15 | 153 | 3.47 | 3.00 | 4.00 | 0.50 |
| luna | items_on_return_mean_trace | 15 | 153 | 13.5 | 10.2 | 19.4 | 0.64 |
| luna | spatial_division_score_bin | 15 | 153 | 0.746 | 0.221 | 0.990 | 0.78 |
| luna | same_zone_share_bin | 15 | 153 | 0.367 | 0.068 | 0.550 | 2.06 |
| luna | division_score_trace | 15 | 153 | 0.795 | 0.428 | 0.990 | 0.76 |
| luna | power_gather_share | 15 | 153 | 0.454 | 0.391 | 0.491 | 0.56 |
| luna | surv | 15 | 153 | 0.641 | 0.370 | 1.000 | 2.13 |

## Nemotron: effort and arm contrasts on E133B50

### gathers_per_trip_bin

| cell | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| nemotron|E133B50|paused|high | 8 | 1.40 | 1.45 | [1.22, 1.57] |
| nemotron|E133B50|paused|low | 9 | 1.25 | 1.13 | [1.04, 1.48] |
| nemotron|E133B50|replay_8Hz|low | 8 | 1.50 | 1.12 | [1.07, 2.11] |

- difference nemotron|E133B50|paused|high minus nemotron|E133B50|paused|low: 0.15 [-0.15, 0.42]
- difference nemotron|E133B50|replay_8Hz|low minus nemotron|E133B50|paused|low: 0.25 [-0.24, 0.89]

### slots_used_max_trace

| cell | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| nemotron|E133B50|paused|high | 8 | 3.50 | 3.50 | [3.12, 3.88] |
| nemotron|E133B50|paused|low | 9 | 3.00 | 4.00 | [2.00, 4.00] |
| nemotron|E133B50|replay_8Hz|low | 8 | 2.75 | 3.00 | [1.88, 3.62] |

- difference nemotron|E133B50|paused|high minus nemotron|E133B50|paused|low: 0.50 [-0.42, 1.50]
- difference nemotron|E133B50|replay_8Hz|low minus nemotron|E133B50|paused|low: -0.25 [-1.54, 1.04]

### same_zone_share_bin

| cell | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| nemotron|E133B50|paused|high | 8 | 0.064 | 0.062 | [0.052, 0.077] |
| nemotron|E133B50|paused|low | 9 | 0.094 | 0.088 | [0.061, 0.128] |
| nemotron|E133B50|replay_8Hz|low | 8 | 0.249 | 0.254 | [0.138, 0.354] |

- difference nemotron|E133B50|paused|high minus nemotron|E133B50|paused|low: -0.030 [-0.065, 0.003]
- difference nemotron|E133B50|replay_8Hz|low minus nemotron|E133B50|paused|low: 0.156 [0.047, 0.262] (CI excludes 0)

### spatial_division_score_bin

| cell | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| nemotron|E133B50|paused|high | 8 | 0.456 | 0.392 | [0.297, 0.635] |
| nemotron|E133B50|paused|low | 9 | 0.526 | 0.538 | [0.322, 0.713] |
| nemotron|E133B50|replay_8Hz|low | 8 | 0.814 | 0.875 | [0.661, 0.958] |

- difference nemotron|E133B50|paused|high minus nemotron|E133B50|paused|low: -0.070 [-0.318, 0.189]
- difference nemotron|E133B50|replay_8Hz|low minus nemotron|E133B50|paused|low: 0.288 [0.054, 0.522] (CI excludes 0)

### power_gather_share

| cell | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| nemotron|E133B50|paused|high | 8 | 0.545 | 0.531 | [0.522, 0.570] |
| nemotron|E133B50|paused|low | 9 | 0.615 | 0.636 | [0.475, 0.750] |
| nemotron|E133B50|replay_8Hz|low | 8 | 0.788 | 0.757 | [0.698, 0.883] |

- difference nemotron|E133B50|paused|high minus nemotron|E133B50|paused|low: -0.070 [-0.207, 0.072]
- difference nemotron|E133B50|replay_8Hz|low minus nemotron|E133B50|paused|low: 0.174 [0.013, 0.339] (CI excludes 0)

## Share of Nemotron episodes at single-slot trips (gathers_per_trip_bin <= 1.5) and both agents on power (power_gather_share >= 0.6)

- all Nemotron episodes with a bin: n=149, gathers/trip <= 1.5 in 0.78; <= 2.0 in 0.91; power gather share >= 0.6 in 0.58 (n with trace 149); same_zone_share >= 0.5 in 0.16
- terra: n=111, gathers/trip <= 1.5 in 0.01; power gather share >= 0.6 in 0.00; same_zone_share >= 0.5 in 0.13
- luna: n=163, gathers/trip <= 1.5 in 0.18; power gather share >= 0.6 in 0.01; same_zone_share >= 0.5 in 0.33

## Reading

Single-slot trips are a Nemotron trait: gathers per trip runs 1.00 to 1.91 across its 12 cells (between-cell sd over pooled within-cell sd 0.38), items on return 5.6 to 9.6 (0.34), and 78 percent of 149 Nemotron episodes sit at or below 1.5 gathers per trip against 1 percent of terra's and 18 percent of luna's; high effort does not move it (+0.15 [-0.15, 0.42]). Convergence on the power lane is present in every cell (power gather share 0.41 to 0.79, grand mean 0.65; 58 percent of episodes at or above 0.6 vs 0 and 1 percent for terra and luna) but its degree responds to latency: replay raises it on E133B50 from 0.62 to 0.79 [0.01, 0.34] and raises spatial division from 0.53 to 0.81 [0.05, 0.52] at the same time (agents in different zones on the same lane), and same-zone share moves with condition from 0.06 to 0.50 (ratio 1.53), driven by LATSTRESS geometry. For comparison terra's and luna's batching does move with condition (ratios 1.30 and 0.74, LATSTRESS pulling both down).

## Verdict

Supported for single-slot trips (stable across condition and effort) and for the presence of power convergence; its magnitude is a condition response under latency, so the convergence half is a trait in kind but not in degree.

## Episode keys for the reading pass

Nemotron keeper units with the highest and lowest gathers per trip (3 each):

- misc/seed-tl_nemo2/seed_tl_nemo2/nemotron_LATSTRESS_paused/nemotron_LATSTRESS_paused_s205_a2 (gathers_per_trip_bin=0.593, surv=0.60, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s212_a1 (gathers_per_trip_bin=0.667, surv=0.30, loss)
- misc/seed-tl_nemo2/seed_tl_nemo2/nemotron_LATSTRESS_paused/nemotron_LATSTRESS_paused_s204_a1 (gathers_per_trip_bin=0.691, surv=0.65, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f4/nemotron_LATSTRESS_replay_f4_s227_a1 (gathers_per_trip_bin=4.000, surv=0.30, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s215_a1 (gathers_per_trip_bin=4.000, surv=0.37, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f4/nemotron_LATSTRESS_replay_f4_s226_a1 (gathers_per_trip_bin=4.000, surv=0.30, loss)

Nemotron keeper units with the highest same_zone_share (convergence):

- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f4/nemotron_LATSTRESS_replay_f4_s227_a1 (same_zone_share_bin=0.876, surv=0.30, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s215_a1 (same_zone_share_bin=0.815, surv=0.37, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s235_a1 (same_zone_share_bin=0.777, surv=0.31, loss)