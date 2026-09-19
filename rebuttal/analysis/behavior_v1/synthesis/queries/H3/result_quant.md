# H3: under latency, observe share is the widest cross-model separation and tracks survival ordering at matched dose

## Test as run

- Rows: keeper LATSTRESS cells, low effort, arms paused, replay 4/8/16 Hz, terra injected by dose.
- Metrics: observe_share = observe_turns_trace / decision_turns_trace; observe_ticks_share_trace (share of sim ticks consumed by observe turns); decision_efficiency_trace; clock_share; max_observe_run_trace.
- Contrast by controller within arm (bootstrap CI, 2000 resamples); pairwise differences; within-cell bootstrap Pearson r of observe share with survival_fraction.
- Matched dose: cell realized gap shown on both axes (median per-decision, mean); the 8 Hz cells are NOT at matched dose across models (terra 13, luna 19, Nemotron 31.5 on the median axis).

## observe_share by controller within arm

| arm | terra | luna | nemotron | terra-luna | luna-nemotron | terra-nemotron |
|---|---|---|---|---|---|---|
| paused | 0.018 [0.011,0.025] n5 | 0.017 [0.014,0.019] n10 | 0.096 [0.084,0.109] n6 | 0.001 [-0.007,0.009] | -0.079 [-0.092,-0.067]* | -0.078 [-0.092,-0.064]* |
| replay_4Hz | 0.147 [0.100,0.184] n5 | - | - | - | - | - |
| replay_8Hz | 0.081 [0.056,0.109] n10 | 0.349 [0.310,0.395] n40 | 0.505 [0.495,0.520] n35 | -0.268 [-0.321,-0.222]* | -0.156 [-0.198,-0.111]* | -0.424 [-0.454,-0.394]* |
| replay_16Hz | 0.098 [0.071,0.133] n10 | 0.246 [0.206,0.290] n40 | 0.515 [0.500,0.530] n35 | -0.148 [-0.198,-0.100]* | -0.269 [-0.311,-0.226]* | -0.417 [-0.449,-0.381]* |

(* = difference CI excludes 0)

## observe_ticks_share_trace by controller within arm

| arm | terra | luna | nemotron | terra-luna | luna-nemotron | terra-nemotron |
|---|---|---|---|---|---|---|
| paused | 0.000 [0.000,0.000] n5 | 0.000 [0.000,0.000] n10 | 0.000 [0.000,0.000] n6 | 0.000 [0.000,0.000] | -0.000 [-0.000,-0.000]* | -0.000 [-0.000,-0.000]* |
| replay_4Hz | 0.131 [0.091,0.164] n5 | - | - | - | - | - |
| replay_8Hz | 0.071 [0.050,0.095] n10 | 0.340 [0.300,0.387] n40 | 0.458 [0.444,0.478] n35 | -0.269 [-0.320,-0.225]* | -0.118 [-0.164,-0.073]* | -0.387 [-0.418,-0.359]* |
| replay_16Hz | 0.089 [0.063,0.116] n10 | 0.241 [0.199,0.288] n40 | 0.452 [0.437,0.466] n35 | -0.152 [-0.202,-0.105]* | -0.210 [-0.255,-0.167]* | -0.363 [-0.392,-0.332]* |

(* = difference CI excludes 0)

## decision_efficiency_trace by controller within arm

| arm | terra | luna | nemotron | terra-luna | luna-nemotron | terra-nemotron |
|---|---|---|---|---|---|---|
| paused | 0.593 [0.577,0.606] n5 | 0.580 [0.576,0.584] n10 | 0.478 [0.461,0.494] n6 | 0.013 [-0.004,0.027] | 0.102 [0.085,0.120]* | 0.115 [0.091,0.137]* |
| replay_4Hz | 0.837 [0.804,0.879] n5 | - | - | - | - | - |
| replay_8Hz | 0.900 [0.873,0.928] n10 | 0.625 [0.584,0.658] n40 | 0.493 [0.476,0.504] n35 | 0.275 [0.233,0.325]* | 0.132 [0.092,0.170]* | 0.408 [0.377,0.440]* |
| replay_16Hz | 0.849 [0.819,0.874] n10 | 0.708 [0.678,0.737] n40 | 0.481 [0.466,0.496] n35 | 0.141 [0.101,0.179]* | 0.227 [0.197,0.258]* | 0.368 [0.336,0.397]* |

(* = difference CI excludes 0)

## clock_share by controller within arm

| arm | terra | luna | nemotron | terra-luna | luna-nemotron | terra-nemotron |
|---|---|---|---|---|---|---|
| paused | 0.387 [0.368,0.410] n5 | 0.402 [0.396,0.408] n10 | 0.406 [0.395,0.421] n6 | -0.015 [-0.036,0.008] | -0.004 [-0.019,0.010] | -0.020 [-0.044,0.006] |
| replay_4Hz | 0.000 [0.000,0.000] n5 | - | - | - | - | - |
| replay_8Hz | 0.000 [0.000,0.000] n10 | 0.000 [0.000,0.000] n40 | 0.000 [0.000,0.000] n35 | 0.000 [0.000,0.000] | 0.000 [0.000,0.000] | 0.000 [0.000,0.000] |
| replay_16Hz | 0.000 [0.000,0.000] n10 | 0.000 [0.000,0.000] n40 | 0.000 [0.000,0.000] n35 | 0.000 [0.000,0.000] | 0.000 [0.000,0.000] | 0.000 [0.000,0.000] |

(* = difference CI excludes 0)

## max_observe_run_trace by controller within arm

| arm | terra | luna | nemotron | terra-luna | luna-nemotron | terra-nemotron |
|---|---|---|---|---|---|---|
| paused | 2.0 [2.0,2.0] n5 | 2.0 [2.0,2.0] n10 | 6.5 [2.7,12.7] n6 | 0.0 [0.0,0.0] | -4.5 [-10.5,-0.7]* | -4.5 [-10.7,-0.7]* |
| replay_4Hz | 23.0 [11.8,33.0] n5 | - | - | - | - | - |
| replay_8Hz | 2.1 [2.0,2.3] n10 | 2.2 [2.1,2.3] n40 | 2.4 [2.0,3.2] n35 | -0.1 [-0.3,0.2] | -0.2 [-1.1,0.2] | -0.3 [-1.2,0.2] |
| replay_16Hz | 2.0 [2.0,2.0] n10 | 2.0 [2.0,2.0] n40 | 2.1 [2.0,2.2] n35 | 0.0 [0.0,0.0] | -0.1 [-0.2,0.0] | -0.1 [-0.2,0.0] |

(* = difference CI excludes 0)

## surv by controller within arm

| arm | terra | luna | nemotron | terra-luna | luna-nemotron | terra-nemotron |
|---|---|---|---|---|---|---|
| paused | 1.000 [1.000,1.000] n5 | 1.000 [1.000,1.000] n10 | 0.790 [0.680,0.903] n6 | 0.000 [0.000,0.000] | 0.210 [0.096,0.315]* | 0.210 [0.099,0.320]* |
| replay_4Hz | 1.000 [1.000,1.000] n5 | - | - | - | - | - |
| replay_8Hz | 0.769 [0.702,0.840] n10 | 0.463 [0.440,0.487] n40 | 0.311 [0.305,0.318] n35 | 0.305 [0.227,0.378]* | 0.152 [0.129,0.177]* | 0.458 [0.386,0.527]* |
| replay_16Hz | 0.413 [0.396,0.430] n10 | 0.367 [0.353,0.381] n40 | 0.289 [0.286,0.293] n35 | 0.045 [0.024,0.067]* | 0.078 [0.063,0.093]* | 0.123 [0.107,0.141]* |

(* = difference CI excludes 0)

## Cell dose positions

| cell | n | gap median axis | gap mean axis | latency_advanced_p50 | survival |
|---|---:|---:|---:|---:|---:|
| luna|LATSTRESS|paused|low | 10 | 4.0 | 6.6 | 0.0 | 1.000 |
| luna|LATSTRESS|replay_16Hz|low | 40 | 27.0 | 34.0 | 23.0 | 0.367 |
| luna|LATSTRESS|replay_8Hz|low | 40 | 19.0 | 20.7 | 12.0 | 0.463 |
| nemotron|LATSTRESS|paused|low | 6 | 2.0 | 7.5 | 0.0 | 0.790 |
| nemotron|LATSTRESS|replay_16Hz|low | 35 | 45.5 | 61.1 | 30.0 | 0.289 |
| nemotron|LATSTRESS|replay_8Hz|low | 35 | 31.5 | 41.0 | 19.0 | 0.311 |
| terra|LATSTRESS|injected_16Hz|low | 3 | 26.0 | 28.6 | 24.5 | 0.433 |
| terra|LATSTRESS|injected_2Hz|low | 2 | 6.0 | 7.2 | 3.0 | 1.000 |
| terra|LATSTRESS|injected_4Hz|low | 5 | 8.0 | 9.5 | 6.0 | 1.000 |
| terra|LATSTRESS|injected_8Hz|low | 3 | 13.0 | 14.3 | 12.0 | 0.807 |
| terra|LATSTRESS|paused|low | 5 | 4.0 | 7.5 | 0.0 | 1.000 |
| terra|LATSTRESS|replay_16Hz|low | 10 | 24.2 | 27.5 | 22.8 | 0.413 |
| terra|LATSTRESS|replay_4Hz|low | 5 | 7.0 | 8.5 | 6.0 | 1.000 |
| terra|LATSTRESS|replay_8Hz|low | 10 | 13.2 | 15.3 | 12.0 | 0.769 |

## Within-cell correlation of observe_share with survival_fraction

| cell | n | r | ci95 | r(decision_efficiency, surv) | r(observe_ticks_share, surv) |
|---|---:|---:|---|---:|---:|
| luna|LATSTRESS|replay_16Hz|low | 40 | -0.685 | [-0.816, -0.502] | 0.651 | -0.685 |
| luna|LATSTRESS|replay_8Hz|low | 40 | -0.663 | [-0.786, -0.478] | 0.628 | -0.673 |
| nemotron|LATSTRESS|paused|low | 6 | 0.487 | [-0.820, 0.983] | 0.006 | -0.989 |
| nemotron|LATSTRESS|replay_16Hz|low | 35 | -0.330 | [-0.539, -0.033] | 0.381 | -0.060 |
| nemotron|LATSTRESS|replay_8Hz|low | 35 | -0.040 | [-0.232, 0.151] | -0.014 | 0.087 |
| terra|LATSTRESS|replay_16Hz|low | 10 | -0.251 | [-0.826, 0.732] | 0.393 | -0.289 |
| terra|LATSTRESS|replay_8Hz|low | 10 | -0.652 | [-0.951, 0.003] | 0.624 | -0.590 |

## Which metric separates the three models most at 8 Hz (range of cell means divided by pooled within-cell sd)

| metric | terra | luna | nemotron | range / pooled sd |
|---|---:|---:|---:|---:|
| surv | 0.769 | 0.463 | 0.311 | 6.74 |
| deposits_per_ktick | 15.854 | 9.423 | 3.782 | 6.54 |
| per_agent_gap_median_trace | 28.150 | 35.936 | 79.088 | 6.19 |
| decision_efficiency_trace | 0.900 | 0.625 | 0.493 | 4.51 |
| integrity_dips_bin | 6.100 | 3.325 | 1.171 | 4.28 |
| observe_share | 0.081 | 0.349 | 0.505 | 4.22 |
| observe_ticks_share_trace | 0.071 | 0.340 | 0.458 | 3.71 |
| gap_med | 13.550 | 18.974 | 31.486 | 3.64 |
| items_on_return_mean_trace | 14.707 | 10.189 | 6.373 | 2.09 |
| gathers_per_trip_bin | 2.626 | 1.915 | 1.255 | 1.76 |
| trip_duration_mean_bin | 125.307 | 127.357 | 171.468 | 1.60 |
| failed_pre_per100 | 1.821 | 2.544 | 0.103 | 1.09 |
| error_rate_trace | 0.036 | 0.051 | 0.003 | 1.07 |
| energy_min_bin | 51.781 | 60.320 | 51.844 | 1.04 |
| same_zone_share_bin | 0.397 | 0.518 | 0.486 | 0.97 |
| spatial_division_score_bin | 0.729 | 0.722 | 0.934 | 0.84 |
| population_idle_share_bin | 0.466 | 0.442 | 0.474 | 0.26 |

## Reading

Under replay the three models separate cleanly on observe share: at 8 Hz terra 0.081 [0.056, 0.109], luna 0.349 [0.310, 0.395], Nemotron 0.505 [0.495, 0.520], every pairwise difference CI-separated at both 8 and 16 Hz, and decision efficiency mirrors it (0.90 / 0.63 / 0.49). The ordering matches survival at each nominal rate (0.77 / 0.46 / 0.31 at 8 Hz). Two corrections to the hypothesis as stated. First, the 8 Hz cells are not at matched dose (gap_med 13.2 / 19.0 / 31.5), so the ordering is at matched nominal rate; on the per-turn axis terra and luna are both at 12 ticks per turn and still differ by 0.27 in observe share. Second, among behavioral (non-outcome) metrics observe share and decision efficiency are the widest separators (range over pooled sd 4.2 and 4.5), essentially tied with integrity dips (4.3) and well above batching (1.8), but outcome-adjacent metrics (deposits per ktick 6.5, per-agent gap 6.2) separate more. Within cells, observe share predicts survival for luna (8 Hz r -0.66 [-0.79, -0.48]; 16 Hz -0.69) and terra 8 Hz (-0.65 [-0.95, 0.00]) but not for Nemotron at 8 Hz (-0.04 [-0.23, 0.15]), whose polling is uniform (0.46 to 0.72 in every unit). In the paused arm observe share is 0.02 for terra and luna and 0.10 for Nemotron, so polling is a latency-arm behavior, not a trait.

## Verdict

Supported, with two qualifiers: the separation is at matched nominal rate rather than matched realized gap, and for Nemotron observe share is a constant of the cell rather than a within-cell survival predictor.

## Episode keys for the reading pass

5 Nemotron 8 Hz units with the highest observe share:

- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s226_a1 (observe_share=0.724, surv=0.31, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s236_a1 (observe_share=0.529, surv=0.30, loss)
- misc/seed-tl_nemo2/seed_tl_nemo2/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s205_a1 (observe_share=0.524, surv=0.31, loss)
- misc/seed-tl_nemo/seed_tl_nemo/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s201_a1 (observe_share=0.521, surv=0.30, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s217_a1 (observe_share=0.520, surv=0.30, loss)

5 Nemotron 8 Hz units with the lowest observe share:

- misc/seed-tl_nemo/seed_tl_nemo/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s203_a1 (observe_share=0.480, surv=0.34, loss)
- misc/seed-tl_nemo2/seed_tl_nemo2/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s204_a1 (observe_share=0.476, surv=0.30, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s228_a1 (observe_share=0.472, surv=0.32, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s238_a1 (observe_share=0.469, surv=0.30, loss)
- misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s211_a1 (observe_share=0.455, surv=0.32, loss)

luna 8 Hz: 5 highest and 5 lowest observe share:

- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s217_a1 (observe_share=1.000, surv=0.27, loss)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s209_a1 (observe_share=0.472, surv=0.39, loss)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s210_a1 (observe_share=0.466, surv=0.37, loss)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s206_a1 (observe_share=0.463, surv=0.42, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s238_a1 (observe_share=0.459, surv=0.37, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s232_a1 (observe_share=0.216, surv=0.52, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s223_a1 (observe_share=0.207, surv=0.49, loss)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s202_a1 (observe_share=0.191, surv=0.55, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s226_a1 (observe_share=0.175, surv=0.51, loss)
- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s231_a1 (observe_share=0.112, surv=0.46, loss)