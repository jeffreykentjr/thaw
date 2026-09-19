# H1: batching carries the paused capability ordering

Hypothesis: gathers per trip terra > luna > Nemotron with non-overlapping CIs on every 1x paused config.

## Test as run

- Rows: keeper_cell == True, cadence_arm paused, reasoning_effort low; grouped by controller within level.
- Metrics: gathers_per_trip_bin (bin; gather onsets per outpost trip), items_on_return_mean_trace (trace; inventory units at return, of a possible 20), slots_used_max_trace.
- Statistic: mean, median, percentile-bootstrap 95 percent CI of the mean (2000 resamples). Two-group differences with bootstrap CIs for terra minus luna and luna minus Nemotron.
- Scripted references: local/behavior_heuristic_ref_v1 K=1 (heuristic, heuristic_cw, dp_replay), deterministic constants.

## E133B50 paused, low effort

### gathers_per_trip_bin

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 8 | 3.53 | 3.58 | [3.35, 3.67] |
| luna | 4 | 3.03 | 3.49 | [2.06, 3.57] |
| nemotron | 9 | 1.25 | 1.13 | [1.04, 1.48] |

- difference terra minus luna: 0.50 [-0.12, 1.49]
- difference luna minus nemotron: 1.78 [0.80, 2.44] (CI excludes 0)
- difference terra minus nemotron: 2.28 [2.00, 2.55] (CI excludes 0)
- scripted K=1: heuristic K=1 1.95; heuristic_cw K=1 4.00; dp_replay K=1 4.00

### items_on_return_mean_trace

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 8 | 17.5 | 17.6 | [16.7, 18.1] |
| luna | 4 | 15.5 | 17.7 | [10.6, 18.3] |
| nemotron | 9 | 7.3 | 8.0 | [5.8, 8.8] |

- difference terra minus luna: 1.9 [-1.1, 6.8]
- difference luna minus nemotron: 8.2 [3.2, 11.8] (CI excludes 0)
- difference terra minus nemotron: 10.1 [8.4, 11.7] (CI excludes 0)

### slots_used_max_trace

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 8 | 4.00 | 4.00 | (const) |
| luna | 4 | 4.00 | 4.00 | (const) |
| nemotron | 9 | 3.00 | 4.00 | [2.00, 4.00] |

- difference terra minus luna: 0.00 [0.00, 0.00]
- difference luna minus nemotron: 1.00 [0.00, 2.00]
- difference terra minus nemotron: 1.00 [0.00, 2.00]

Per-episode luna (ascending gathers per trip):

- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_paused/luna_E133B50_paused_s203_a1 (gathers_per_trip_bin=1.565, surv=0.55, loss)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_paused/luna_E133B50_paused_s202_a1 (gathers_per_trip_bin=3.433, surv=1.00, win)
- misc/seed-w2_luna_econ/seed_w2_luna_econ/luna_E133B50_paused/luna_E133B50_paused_s201_a1 (gathers_per_trip_bin=3.548, surv=1.00, win)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_paused/luna_E133B50_paused_s201_a1 (gathers_per_trip_bin=3.586, surv=1.00, win)

## E160S130B50 paused, low effort

### gathers_per_trip_bin

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 3.67 | 3.74 | [3.47, 3.80] |
| luna | 10 | 3.01 | 3.29 | [2.42, 3.53] |
| nemotron | 8 | 1.03 | 1.00 | [0.94, 1.16] |

- difference terra minus luna: 0.66 [0.12, 1.28] (CI excludes 0)
- difference luna minus nemotron: 1.98 [1.40, 2.50] (CI excludes 0)
- difference terra minus nemotron: 2.64 [2.40, 2.81] (CI excludes 0)
- scripted K=1: heuristic K=1 2.17; heuristic_cw K=1 4.00; dp_replay K=1 4.00

### items_on_return_mean_trace

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 18.4 | 18.8 | [17.4, 19.0] |
| luna | 10 | 15.6 | 17.8 | [12.5, 18.4] |
| nemotron | 8 | 5.9 | 5.0 | [4.8, 7.5] |

- difference terra minus luna: 2.8 [0.0, 6.0] (CI excludes 0)
- difference luna minus nemotron: 9.8 [6.5, 12.7] (CI excludes 0)
- difference terra minus nemotron: 12.5 [10.6, 14.0] (CI excludes 0)

### slots_used_max_trace

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 4.00 | 4.00 | (const) |
| luna | 10 | 3.50 | 4.00 | [2.80, 4.00] |
| nemotron | 8 | 1.62 | 1.00 | [1.12, 2.38] |

- difference terra minus luna: 0.50 [0.00, 1.20]
- difference luna minus nemotron: 1.88 [0.92, 2.70] (CI excludes 0)
- difference terra minus nemotron: 2.38 [1.62, 3.00] (CI excludes 0)

Per-episode luna (ascending gathers per trip):

- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s207_a1 (gathers_per_trip_bin=1.000, surv=0.31, loss)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s201_a1 (gathers_per_trip_bin=1.643, surv=0.35, loss)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s206_a1 (gathers_per_trip_bin=2.897, surv=0.82, loss)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s203_a1 (gathers_per_trip_bin=3.179, surv=0.85, loss)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s204_a1 (gathers_per_trip_bin=3.219, surv=0.91, loss)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E160S130B50_paused/luna_E160S130B50_paused_s202_a1 (gathers_per_trip_bin=3.367, surv=0.85, loss)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E160S130B50_paused/luna_E160S130B50_paused_s201_a1 (gathers_per_trip_bin=3.409, surv=0.71, loss)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s208_a1 (gathers_per_trip_bin=3.621, surv=0.96, loss)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s202_a1 (gathers_per_trip_bin=3.885, surv=0.85, loss)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s205_a1 (gathers_per_trip_bin=3.923, surv=0.87, loss)

## THAW paused, low effort

### gathers_per_trip_bin

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 3.66 | 3.79 | [3.41, 3.85] |
| luna | 4 | 2.91 | 3.07 | [2.25, 3.58] |
| nemotron | 5 | 1.17 | 1.08 | [0.92, 1.49] |

- difference terra minus luna: 0.74 [0.05, 1.52] (CI excludes 0)
- difference luna minus nemotron: 1.74 [0.96, 2.45] (CI excludes 0)
- difference terra minus nemotron: 2.49 [2.08, 2.82] (CI excludes 0)
- scripted K=1: heuristic K=1 2.15; heuristic_cw K=1 4.00; dp_replay K=1 4.00

### items_on_return_mean_trace

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 18.3 | 18.8 | [17.1, 19.2] |
| luna | 4 | 14.8 | 15.6 | [11.7, 17.8] |
| nemotron | 5 | 6.2 | 6.2 | [4.8, 7.6] |

- difference terra minus luna: 3.6 [0.3, 7.3] (CI excludes 0)
- difference luna minus nemotron: 8.6 [4.9, 11.8] (CI excludes 0)
- difference terra minus nemotron: 12.1 [10.3, 13.8] (CI excludes 0)

### slots_used_max_trace

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 4.00 | 4.00 | (const) |
| luna | 4 | 3.75 | 4.00 | [3.25, 4.00] |
| nemotron | 5 | 2.80 | 3.00 | [1.80, 3.80] |

- difference terra minus luna: 0.25 [0.00, 0.75]
- difference luna minus nemotron: 0.95 [-0.10, 2.00]
- difference terra minus nemotron: 1.20 [0.20, 2.20] (CI excludes 0)

Per-episode luna (ascending gathers per trip):

- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_paused/luna_THAW_paused_s202_a1 (gathers_per_trip_bin=1.889, surv=0.65, loss)
- misc/seed-w2_luna_env/seed_w2_luna_env/luna_THAW_paused/luna_THAW_paused_s201_a1 (gathers_per_trip_bin=2.615, surv=0.74, loss)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_paused/luna_THAW_paused_s201_a1 (gathers_per_trip_bin=3.517, surv=1.00, win)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_paused/luna_THAW_paused_s203_a1 (gathers_per_trip_bin=3.636, surv=0.77, loss)

## FLOODR3 paused, low effort

### gathers_per_trip_bin

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 3.69 | 3.65 | [3.60, 3.78] |
| luna | 3 | 2.98 | 3.78 | [1.15, 4.00] |
| nemotron | 4 | 1.65 | 1.63 | [1.13, 2.16] |

- difference terra minus luna: 0.71 [-0.31, 2.50]
- difference luna minus nemotron: 1.33 [-0.38, 2.62]
- difference terra minus nemotron: 2.04 [1.50, 2.59] (CI excludes 0)
- scripted K=1: heuristic K=1 2.67; heuristic_cw K=1 4.00

### items_on_return_mean_trace

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 18.2 | 18.3 | [17.7, 18.7] |
| luna | 3 | 15.1 | 19.4 | [5.8, 20.0] |
| nemotron | 4 | 8.6 | 9.1 | [6.1, 11.1] |

- difference terra minus luna: 3.1 [-1.9, 12.3]
- difference luna minus nemotron: 6.5 [-2.3, 13.1]
- difference terra minus nemotron: 9.6 [7.0, 12.4] (CI excludes 0)

### slots_used_max_trace

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 4.00 | 4.00 | (const) |
| luna | 3 | 3.33 | 4.00 | [2.00, 4.00] |
| nemotron | 4 | 3.50 | 4.00 | [2.50, 4.00] |

- difference terra minus luna: 0.67 [0.00, 2.00]
- difference luna minus nemotron: -0.17 [-1.50, 1.00]
- difference terra minus nemotron: 0.50 [0.00, 1.50]

Per-episode luna (ascending gathers per trip):

- misc/seed-t1_luna_env/seed_t1_luna_env/luna_FLOODR3_paused/luna_FLOODR3_paused_s201_a1 (gathers_per_trip_bin=1.154, surv=0.35, loss)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_FLOODR3_paused/luna_FLOODR3_paused_s203_a1 (gathers_per_trip_bin=3.783, surv=0.90, loss)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_FLOODR3_paused/luna_FLOODR3_paused_s202_a1 (gathers_per_trip_bin=4.000, surv=0.66, loss)

## LATSTRESS paused, low effort

### gathers_per_trip_bin

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 5 | 2.50 | 2.36 | [2.18, 2.82] |
| luna | 10 | 2.60 | 2.69 | [2.43, 2.75] |
| nemotron | 6 | 1.00 | 0.97 | [0.75, 1.31] |

- difference terra minus luna: -0.10 [-0.45, 0.29]
- difference luna minus nemotron: 1.60 [1.26, 1.90] (CI excludes 0)
- difference terra minus nemotron: 1.50 [1.05, 1.92] (CI excludes 0)
- scripted K=1: heuristic K=1 1.35; dp_replay K=1 4.00

### items_on_return_mean_trace

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 5 | 15.7 | 15.3 | [14.7, 16.7] |
| luna | 10 | 12.9 | 13.5 | [11.9, 13.7] |
| nemotron | 6 | 5.6 | 4.6 | [3.9, 8.0] |

- difference terra minus luna: 2.8 [1.5, 4.2] (CI excludes 0)
- difference luna minus nemotron: 7.3 [4.8, 9.3] (CI excludes 0)
- difference terra minus nemotron: 10.2 [7.4, 12.3] (CI excludes 0)

### slots_used_max_trace

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 5 | 4.00 | 4.00 | (const) |
| luna | 10 | 4.00 | 4.00 | (const) |
| nemotron | 6 | 3.00 | 3.50 | [2.00, 3.83] |

- difference terra minus luna: 0.00 [0.00, 0.00]
- difference luna minus nemotron: 1.00 [0.17, 2.00] (CI excludes 0)
- difference terra minus nemotron: 1.00 [0.17, 2.00] (CI excludes 0)

Per-episode luna (ascending gathers per trip):

- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s205_a1 (gathers_per_trip_bin=2.136, surv=1.00, win)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s209_a1 (gathers_per_trip_bin=2.206, surv=1.00, win)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s210_a1 (gathers_per_trip_bin=2.305, surv=1.00, win)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s204_a1 (gathers_per_trip_bin=2.542, surv=1.00, win)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s201_a1 (gathers_per_trip_bin=2.667, surv=1.00, win)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s203_a1 (gathers_per_trip_bin=2.714, surv=1.00, win)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s202_a1 (gathers_per_trip_bin=2.756, surv=1.00, win)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s207_a1 (gathers_per_trip_bin=2.804, surv=1.00, win)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s206_a1 (gathers_per_trip_bin=2.854, surv=1.00, win)
- misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s208_a1 (gathers_per_trip_bin=2.978, surv=1.00, win)

## Ordering summary (gathers_per_trip_bin, CI of the mean)

| level | terra | luna | nemotron | terra>luna CI-separated | luna>nemotron CI-separated |
|---|---|---|---|---|---|
| E133B50 | 3.53 [3.35,3.67] n8 | 3.03 [2.06,3.57] n4 | 1.25 [1.04,1.48] n9 | False | True |
| E160S130B50 | 3.67 [3.47,3.80] n7 | 3.01 [2.42,3.53] n10 | 1.03 [0.94,1.16] n8 | False | True |
| THAW | 3.66 [3.41,3.85] n7 | 2.91 [2.25,3.58] n4 | 1.17 [0.92,1.49] n5 | False | True |
| FLOODR3 | 3.69 [3.60,3.78] n7 | 2.98 [1.15,4.00] n3 | 1.65 [1.13,2.16] n4 | False | False |
| LATSTRESS | 2.50 [2.18,2.82] n5 | 2.60 [2.43,2.75] n10 | 1.00 [0.75,1.31] n6 | False | True |

## gathers_per_trip_bin vs survival across all paused low-effort keeper episodes (1x configs)

pearson r = 0.943 [0.912, 0.968] (n=76); within-controller:
- terra: r = 0.390 [-0.003, 0.692] (n=29)
- luna: r = 0.841 [0.525, 0.946] (n=21)
- nemotron: r = 0.404 [-0.020, 0.727] (n=26)

## Reading

The paused capability ordering in batching holds in point estimate on every 1x config: gathers per trip terra 3.53 to 3.69, luna 2.91 to 3.03, Nemotron 1.03 to 1.65, and items on return terra 17.5 to 18.4, luna 14.8 to 15.6, Nemotron 5.9 to 8.6 of 20. The Nemotron gap is CI-separated everywhere but FLOODR3 (n=3 luna). The terra-luna gap is not the clean separation the first look claimed: the mean CIs overlap on all four configs, and the bootstrap difference excludes 0 only on E160S130B50 (0.66 [0.12, 1.28]) and THAW (0.74 [0.05, 1.52]), not on E133B50 (0.50 [-0.12, 1.49]) or FLOODR3 (0.71 [-0.31, 2.50]). The luna cells are small and bimodal: one or two units per config sit at 1.0 to 1.9 gathers per trip and lose (E133B50 s203 1.57 at 0.55, THAW s202 1.89 at 0.65, FLOODR3 s201 1.15 at 0.35, E160S130B50 s207 1.00 at 0.31), and within luna gathers per trip tracks survival at r = 0.84 [0.53, 0.95], so luna's mean batching is pulled down by the units that fail rather than by a uniform three-slot habit. On LATSTRESS paused the order reverses (luna 2.60 vs terra 2.50, both far below the DP's 4.0) while items on return still separate terra (15.7 vs 12.9, 2.8 [1.5, 4.2]).

## Verdict

Mixed. The ordering terra > luna > Nemotron holds in point estimate on all four 1x configs and is CI-separated for luna > Nemotron on three of four (plus LATSTRESS), but terra > luna is separated by the bootstrap difference on only two of four configs and never by non-overlapping mean CIs; on LATSTRESS paused the terra-luna order is absent. The hypothesis as written (non-overlapping CIs on every config) is not supported; the weaker claim (batching carries the ordering, with luna's deficit concentrated in its losing units) is.

## Episode keys for the reading pass

5 luna paused 1x units at three-slot loads (items on return 10 to 16.5 of 20), for why the fourth slot is skipped:

- misc/seed-w2_luna_env/seed_w2_luna_env/luna_THAW_paused/luna_THAW_paused_s201_a1 (items_on_return_mean_trace=13.654, surv=0.74, loss)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s206_a1 (items_on_return_mean_trace=14.241, surv=0.82, loss)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s204_a1 (items_on_return_mean_trace=16.406, surv=0.91, loss)

5 luna paused 1x units with the lowest gathers per trip (the losing tail):

- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s207_a1 (gathers_per_trip_bin=1.000, surv=0.31, loss)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_FLOODR3_paused/luna_FLOODR3_paused_s201_a1 (gathers_per_trip_bin=1.154, surv=0.35, loss)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_paused/luna_E133B50_paused_s203_a1 (gathers_per_trip_bin=1.565, surv=0.55, loss)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s201_a1 (gathers_per_trip_bin=1.643, surv=0.35, loss)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_paused/luna_THAW_paused_s202_a1 (gathers_per_trip_bin=1.889, surv=0.65, loss)

terra paused units with the highest gathers per trip (contrast, 3):

- misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1 (gathers_per_trip_bin=3.963, surv=1.00, win)
- misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/terra_THAW_paused_s207_a1 (gathers_per_trip_bin=3.939, surv=1.00, win)
- misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/terra_THAW_paused_s205_a1 (gathers_per_trip_bin=3.914, surv=1.00, win)
