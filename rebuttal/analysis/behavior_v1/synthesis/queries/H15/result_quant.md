# H15: mechanics errors rise with dose for terra and luna (failed preconditions per 100 turns), and Nemotron's error rate falls under replay because it stops acting

## Test as run

- Rows: keeper LATSTRESS cells (low effort) positioned by realized gap (gap_med; mean axis in parentheses), plus the 1x-config paused vs replay 8 Hz cells for Nemotron.
- Metrics: failed_pre_per100 (failed preconditions per 100 decision turns), failed preconditions per 100 dispatch turns, error_rate_trace, invalid_count_trace, interrupts_per100disp, share_advance_gt_gather_duration_trace; 'stops acting' operationalized as dispatch turns per 1000 survived ticks and decision turns per 1000 ticks, observe_share, deposits_per_dispatch.
- Trend: bootstrap Pearson r and OLS slope of failed_pre_per100 on gap_med within controller over LATSTRESS episodes; cell means with bootstrap CIs.

## LATSTRESS cells by realized gap

| cell | n | gap_med (mean) | failed_pre_per100 | failed_pre_per100disp | error_rate_trace | invalid_count_trace | interrupts_per100disp | share_advance_gt_gather_duration_trace | dispatch_per_ktick | decision_per_ktick | observe_share | deposits_per_dispatch | surv |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna|LATSTRESS|paused|low | 10 | 4.0 (6.6) | 0.10 [0.04,0.17] | 0.18 [0.08,0.30] | 0.002 [0.001,0.003] | 0.9 [0.4,1.5] | 0.14 [0.04,0.29] | 0.000 | 143.2 [136.2,150.1] | 247.0 [234.9,258.7] | 0.017 [0.014,0.019] | 0.263 [0.260,0.266] | 1.000 |
| luna|LATSTRESS|replay_8Hz|low | 40 | 19.0 (20.7) | 2.54 [1.61,3.56] | 3.82 [2.52,5.32] | 0.051 [0.032,0.071] | 3.1 [2.0,4.4] | 0.35 [0.15,0.58] | 1.000 | 43.1 [39.9,45.7] | 67.3 [62.9,70.4] | 0.349 [0.310,0.395] | 0.218 [0.211,0.225] | 0.463 [0.440,0.487] |
| luna|LATSTRESS|replay_16Hz|low | 40 | 27.0 (34.0) | 4.54 [2.88,6.34] | 5.88 [3.70,8.25] | 0.091 [0.058,0.127] | 2.4 [1.5,3.4] | 0.07 [0.00,0.21] | 1.000 | 26.3 [24.5,28.0] | 37.0 [34.7,38.6] | 0.246 [0.206,0.290] | 0.205 [0.191,0.217] | 0.367 [0.353,0.381] |
| nemotron|LATSTRESS|paused|low | 6 | 2.0 (7.5) | 2.12 [0.98,3.27] | 4.54 [2.09,7.10] | 0.044 [0.020,0.068] | 18.8 [9.3,28.7] | 1.59 [0.18,3.62] | 0.000 | 141.4 [122.4,160.6] | 295.9 [259.6,331.6] | 0.096 [0.084,0.109] | 0.156 [0.142,0.170] | 0.790 [0.680,0.903] |
| nemotron|LATSTRESS|replay_8Hz|low | 35 | 31.5 (41.0) | 0.10 [0.00,0.26] | 0.30 [0.00,0.79] | 0.003 [0.000,0.006] | 0.1 [0.0,0.3] | 0.00 | 1.000 | 22.6 [21.1,23.7] | 46.0 [43.0,48.0] | 0.505 [0.495,0.520] | 0.164 [0.151,0.177] | 0.311 [0.305,0.318] |
| nemotron|LATSTRESS|replay_16Hz|low | 35 | 45.5 (61.1) | 0.38 [0.09,0.76] | 0.82 [0.20,1.63] | 0.008 [0.002,0.015] | 0.1 [0.0,0.2] | 0.00 | 1.000 | 14.2 [13.2,15.0] | 29.2 [27.4,30.5] | 0.515 [0.500,0.530] | 0.123 [0.108,0.136] | 0.289 [0.286,0.293] |
| terra|LATSTRESS|paused|low | 5 | 4.0 (7.5) | 0.25 [0.12,0.36] | 0.43 [0.21,0.60] | 0.005 [0.002,0.007] | 1.8 [0.8,2.6] | 0.13 [0.04,0.23] | 0.000 | 124.5 [113.2,136.5] | 209.8 [191.1,229.0] | 0.018 [0.011,0.025] | 0.255 [0.247,0.263] | 1.000 |
| terra|LATSTRESS|injected_2Hz|low | 2 | 6.0 (7.2) | 0.53 [0.31,0.75] | 1.11 [0.71,1.52] | 0.011 [0.006,0.015] | 5.0 [3.0,7.0] | 0.46 [0.22,0.71] | 0.274 [0.272,0.277] | 126.6 [121.1,132.0] | 269.9 [266.3,273.4] | 0.525 [0.497,0.554] | 0.262 [0.257,0.266] | 1.000 |
| terra|LATSTRESS|replay_4Hz|low | 5 | 7.0 (8.5) | 1.61 [1.00,2.21] | 1.89 [1.22,2.56] | 0.032 [0.020,0.044] | 6.8 [4.4,8.8] | 0.07 [0.00,0.21] | 0.984 [0.979,0.989] | 105.1 [92.9,114.1] | 126.4 [107.7,137.7] | 0.147 [0.100,0.184] | 0.278 [0.274,0.282] | 1.000 |
| terra|LATSTRESS|injected_4Hz|low | 5 | 8.0 (9.5) | 1.27 [0.77,1.88] | 1.79 [1.10,2.67] | 0.025 [0.015,0.038] | 6.2 [3.8,9.2] | 0.12 [0.00,0.24] | 0.982 [0.975,0.988] | 99.1 [97.3,101.6] | 140.3 [138.2,143.3] | 0.281 [0.260,0.302] | 0.274 [0.268,0.281] | 1.000 |
| terra|LATSTRESS|injected_8Hz|low | 3 | 13.0 (14.3) | 2.84 [2.46,3.45] | 3.05 [2.69,3.64] | 0.057 [0.049,0.069] | 5.7 [5.0,6.0] | 0.15 [0.00,0.45] | 1.000 | 66.7 [65.3,67.4] | 71.7 [70.4,73.7] | 0.042 [0.017,0.061] | 0.256 [0.242,0.266] | 0.807 [0.699,0.946] |
| terra|LATSTRESS|replay_8Hz|low | 10 | 13.2 (15.3) | 1.82 [1.27,2.39] | 2.04 [1.40,2.69] | 0.036 [0.025,0.048] | 3.4 [2.4,4.4] | 0.09 [0.00,0.23] | 1.000 | 62.5 [60.2,65.0] | 69.4 [68.4,70.5] | 0.081 [0.056,0.109] | 0.253 [0.246,0.261] | 0.769 [0.702,0.840] |
| terra|LATSTRESS|replay_16Hz|low | 10 | 24.2 (27.5) | 5.27 [4.32,6.31] | 6.20 [5.11,7.39] | 0.105 [0.086,0.126] | 2.9 [2.5,3.3] | 0.00 | 1.000 | 33.0 [31.5,34.3] | 38.8 [37.7,39.8] | 0.098 [0.071,0.133] | 0.236 [0.228,0.243] | 0.413 [0.396,0.430] |
| terra|LATSTRESS|injected_16Hz|low | 3 | 26.0 (28.6) | 2.97 [2.04,3.70] | 3.54 [2.94,4.17] | 0.059 [0.041,0.074] | 1.7 [1.0,2.0] | 0.00 | 1.000 | 30.3 [24.8,33.1] | 36.5 [35.8,37.1] | 0.141 [0.063,0.286] | 0.231 [0.228,0.235] | 0.433 [0.391,0.492] |

## Within-controller trend of error metrics on gap_med (LATSTRESS, all keeper arms)

| controller | metric | n | r | r ci95 | slope per tick | slope ci95 |
|---|---|---:|---:|---|---:|---|
| terra | failed_pre_per100 | 43 | 0.79 | [0.69, 0.88] | 0.1999 | [0.1374, 0.2670] |
| terra | failed_pre_per100disp | 43 | 0.78 | [0.69, 0.87] | 0.2289 | [0.1601, 0.3034] |
| terra | error_rate_trace | 43 | 0.79 | [0.69, 0.88] | 0.0040 | [0.0027, 0.0053] |
| terra | interrupts_per100disp | 43 | -0.35 | [-0.51, -0.20] | -0.0078 | [-0.0130, -0.0035] |
| terra | dispatch_per_ktick | 43 | -0.95 | [-0.96, -0.93] | -4.2433 | [-4.7136, -3.7943] |
| terra | deposits_per_dispatch | 43 | -0.73 | [-0.84, -0.59] | -0.0017 | [-0.0022, -0.0013] |
| terra | failed_pre_per100 (replay/injected arms only) | 38 | 0.74 | [0.62, 0.86] | | |
| luna | failed_pre_per100 | 89 | -0.08 | [-0.23, 0.07] | -0.0356 | [-0.1031, 0.0357] |
| luna | failed_pre_per100disp | 89 | -0.10 | [-0.26, 0.06] | -0.0558 | [-0.1486, 0.0399] |
| luna | error_rate_trace | 89 | -0.08 | [-0.23, 0.07] | -0.0007 | [-0.0021, 0.0007] |
| luna | interrupts_per100disp | 89 | -0.21 | [-0.33, -0.08] | -0.0113 | [-0.0216, -0.0042] |
| luna | dispatch_per_ktick | 89 | -0.78 | [-0.84, -0.72] | -2.6780 | [-3.3851, -1.9538] |
| luna | deposits_per_dispatch | 89 | -0.46 | [-0.73, -0.25] | -0.0016 | [-0.0020, -0.0011] |
| luna | failed_pre_per100 (replay/injected arms only) | 79 | -0.32 | [-0.44, -0.18] | | |
| nemotron | failed_pre_per100 | 75 | -0.28 | [-0.56, 0.03] | -0.0192 | [-0.0391, 0.0017] |
| nemotron | failed_pre_per100disp | 75 | -0.27 | [-0.53, 0.03] | -0.0408 | [-0.0840, 0.0044] |
| nemotron | error_rate_trace | 75 | -0.30 | [-0.57, 0.01] | -0.0004 | [-0.0008, 0.0000] |
| nemotron | interrupts_per100disp | 75 | -0.38 | [-0.57, -0.25] | -0.0195 | [-0.0476, 0.0000] |
| nemotron | dispatch_per_ktick | 75 | -0.71 | [-0.82, -0.55] | -1.6172 | [-2.2982, -0.7902] |
| nemotron | deposits_per_dispatch | 75 | -0.13 | [-0.38, 0.11] | -0.0004 | [-0.0010, 0.0003] |
| nemotron | failed_pre_per100 (replay/injected arms only) | 69 | 0.08 | [-0.10, 0.24] | | |

## Paired arm contrasts (difference CI)

- terra replay_8Hz minus paused, failed_pre_per100: 1.567 [0.994, 2.122] (CI excludes 0)
- terra replay_8Hz minus paused, error_rate_trace: 0.031 [0.020, 0.042] (CI excludes 0)
- terra replay_8Hz minus paused, dispatch_per_ktick: -61.941 [-73.966, -50.356] (CI excludes 0)
- terra replay_16Hz minus replay_8Hz, failed_pre_per100: 3.446 [2.330, 4.762] (CI excludes 0)
- terra replay_16Hz minus replay_8Hz, error_rate_trace: 0.069 [0.047, 0.095] (CI excludes 0)
- terra replay_16Hz minus replay_8Hz, dispatch_per_ktick: -29.560 [-32.201, -26.739] (CI excludes 0)
- terra replay_16Hz minus paused, failed_pre_per100: 5.013 [4.058, 6.170] (CI excludes 0)
- terra replay_16Hz minus paused, error_rate_trace: 0.100 [0.081, 0.123] (CI excludes 0)
- terra replay_16Hz minus paused, dispatch_per_ktick: -91.501 [-103.538, -79.546] (CI excludes 0)
- luna replay_8Hz minus paused, failed_pre_per100: 2.441 [1.574, 3.502] (CI excludes 0)
- luna replay_8Hz minus paused, error_rate_trace: 0.049 [0.031, 0.070] (CI excludes 0)
- luna replay_8Hz minus paused, dispatch_per_ktick: -100.122 [-107.494, -92.145] (CI excludes 0)
- luna replay_16Hz minus replay_8Hz, failed_pre_per100: 1.996 [0.040, 4.061] (CI excludes 0)
- luna replay_16Hz minus replay_8Hz, error_rate_trace: 0.040 [0.001, 0.081] (CI excludes 0)
- luna replay_16Hz minus replay_8Hz, dispatch_per_ktick: -16.770 [-20.068, -13.405] (CI excludes 0)
- luna replay_16Hz minus paused, failed_pre_per100: 4.437 [2.757, 6.228] (CI excludes 0)
- luna replay_16Hz minus paused, error_rate_trace: 0.089 [0.055, 0.125] (CI excludes 0)
- luna replay_16Hz minus paused, dispatch_per_ktick: -116.892 [-123.904, -109.403] (CI excludes 0)
- nemotron replay_8Hz minus paused, failed_pre_per100: -2.014 [-3.230, -0.826] (CI excludes 0)
- nemotron replay_8Hz minus paused, error_rate_trace: -0.041 [-0.066, -0.017] (CI excludes 0)
- nemotron replay_8Hz minus paused, dispatch_per_ktick: -118.765 [-138.355, -98.761] (CI excludes 0)
- nemotron replay_16Hz minus replay_8Hz, failed_pre_per100: 0.275 [-0.065, 0.685]
- nemotron replay_16Hz minus replay_8Hz, error_rate_trace: 0.005 [-0.003, 0.013]
- nemotron replay_16Hz minus replay_8Hz, dispatch_per_ktick: -8.423 [-9.990, -6.659] (CI excludes 0)
- nemotron replay_16Hz minus paused, failed_pre_per100: -1.739 [-3.018, -0.535] (CI excludes 0)
- nemotron replay_16Hz minus paused, error_rate_trace: -0.036 [-0.063, -0.011] (CI excludes 0)
- nemotron replay_16Hz minus paused, dispatch_per_ktick: -127.188 [-146.265, -107.459] (CI excludes 0)

## Nemotron on the 1x configs: paused vs replay 8 Hz

| cell | n | failed_pre_per100 | error_rate | interrupts/100disp | dispatch per ktick | observe share | surv |
|---|---:|---:|---:|---:|---:|---:|---:|
| nemotron|E133B50|paused|low | 9 | 4.31 | 0.087 | 8.17 | 16.0 | 0.119 | 0.379 |
| nemotron|E133B50|replay_8Hz|low | 8 | 4.68 | 0.094 | 11.75 | 11.2 | 0.664 | 0.284 |
| nemotron|E160S130B50|paused|low | 8 | 1.50 | 0.030 | 0.51 | 12.9 | 0.092 | 0.269 |
| nemotron|E160S130B50|replay_8Hz|low | 7 | 1.20 | 0.025 | 0.00 | 11.3 | 0.707 | 0.237 |
| nemotron|FLOODR3|paused|low | 4 | 5.41 | 0.112 | 13.17 | 17.1 | 0.130 | 0.415 |
| nemotron|FLOODR3|replay_8Hz|low | 3 | 0.45 | 0.009 | 0.76 | 10.3 | 0.757 | 0.262 |
| nemotron|THAW|paused|low | 5 | 2.83 | 0.057 | 0.41 | 14.4 | 0.108 | 0.358 |
| nemotron|THAW|replay_8Hz|low | 5 | 1.32 | 0.026 | 0.00 | 7.0 | 0.821 | 0.280 |

## Reading

terra's mechanics errors rise with dose: failed preconditions per 100 turns 0.25 paused, 1.61 at 4 Hz, 1.82 at 8 Hz, 5.27 at 16 Hz (r with gap 0.79 [0.69, 0.88], 0.20 per tick; 16 Hz minus 8 Hz +3.4 [2.3, 4.8]), and error rate likewise (0.005 to 0.105). luna rises by arm (0.10 paused, 2.54 at 8 Hz, 4.54 at 16 Hz; 16 minus 8 +2.0 [0.04, 4.1]) but within the replay arms the trend on realized gap is negative (-0.32 [-0.44, -0.18]); the rise is a step at the paused-to-replay transition and between arms, not a within-arm gradient. Nemotron's error rate falls under replay (2.12 paused to 0.10 at 8 Hz, -2.0 [-3.2, -0.8]; 0.38 at 16 Hz) as its dispatch rate collapses (141 to 23 to 14 dispatches per ktick; observe share 0.10 to 0.51): it stops acting. On the 1x configs the same pattern holds where Nemotron stops (FLOODR3 5.41 to 0.45, THAW 2.83 to 1.32) but not on E133B50 (4.31 to 4.68) where it keeps dispatching. Interrupts fall with dose for all three.

## Verdict

Supported: terra strongly, luna at the arm level with a within-arm reversal, and Nemotron's falling error rate is explained by its collapsing dispatch rate.

## Episode keys for the reading pass

terra 16 Hz units with the most failed preconditions per 100 turns (STALE basis check):

- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s204_a1 (failed_pre_per100=8.889, surv=0.37, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s207_a1 (failed_pre_per100=7.692, surv=0.41, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s202_a1 (failed_pre_per100=5.455, surv=0.41, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s209_a1 (failed_pre_per100=5.085, surv=0.42, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s210_a1 (failed_pre_per100=5.000, surv=0.43, loss)

luna 16 Hz units with the most failed preconditions:

- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f4/luna_LATSTRESS_replay_f4_s216_a1 (failed_pre_per100=17.241, surv=0.41, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f4/luna_LATSTRESS_replay_f4_s221_a1 (failed_pre_per100=15.789, surv=0.42, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f4/luna_LATSTRESS_replay_f4_s237_a1 (failed_pre_per100=14.583, surv=0.40, loss)

Nemotron 8 Hz units with the fewest dispatches per ktick:

- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s220_a1 (dispatch_per_ktick=2.105, surv=0.27, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s226_a1 (dispatch_per_ktick=13.889, surv=0.31, loss)
- misc/seed-tl_nemo2/seed_tl_nemo2/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s205_a1 (dispatch_per_ktick=18.570, surv=0.31, loss)