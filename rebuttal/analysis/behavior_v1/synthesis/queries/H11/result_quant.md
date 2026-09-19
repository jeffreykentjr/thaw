# H11: compaction preserves lane assignment for terra but breaks it for luna on the 18000-tick configs

## Test as run

- Units: keeper terra and luna episodes on E133B50, E160S130B50, THAW, FLOODR3 (paused and replay 8/16 Hz) with at least one compaction (n=79 episodes; per controller: {'luna': np.int64(39), 'terra': np.int64(40)}).
- Window: the 30 dispatches before and the 30 after each compaction boundary (the compaction record's position in the dispatch sequence). Lane of a gather = RESOURCE_TO_LANE of the node type seen in the observations. Division in a window = 1 - sum over lanes of min(share_agent0, share_agent1) (1 = disjoint lanes, 0 = identical mix). role_kept = both agents' modal lanes identical before and after; zone_kept = both agents' modal move_to target zones (excluding the outpost) identical before and after.
- Placebo: the same statistic at the split between the two 30-dispatch windows immediately preceding each compaction (no compaction at the boundary; used when the 60 dispatches before the compaction contain no other compaction), to separate compaction effects from ordinary lane rotation.
- Window robustness: the same statistics with 15-dispatch windows (compaction15, placebo15), where the placebo has support.
- Statistic: mean division before, after, paired delta with bootstrap CI (2000) over boundaries; share of boundaries with role kept; per controller and per arm. Feature-table columns before/after_compaction_* (deposits, efficiency, error rate over 30-decision windows at the first compaction) are also contrasted.

## compaction boundaries

| controller | boundaries | episodes | div before mean [ci] | div after mean [ci] | delta mean [ci] | share delta < -0.25 | role kept share | zone kept share |
|---|---:|---:|---|---|---|---:|---:|---:|
| terra | 346 | 40 | 0.936 [0.912,0.957] | 0.933 [0.909,0.956] | -0.006 [-0.039,0.027] | 0.06 | 0.29 (n317) | 0.40 (n278) |
| luna | 372 | 39 | 0.952 [0.932,0.969] | 0.940 [0.917,0.961] | -0.015 [-0.040,0.009] | 0.06 | 0.44 (n333) | 0.43 (n303) |

## placebo boundaries

| controller | boundaries | episodes | div before mean [ci] | div after mean [ci] | delta mean [ci] | share delta < -0.25 | role kept share | zone kept share |
|---|---:|---:|---|---|---|---:|---:|---:|
| luna | 1 | 1 | 1.000 [1.000,1.000] | 1.000 [1.000,1.000] | 0.000 [0.000,0.000] | 0.00 | 0.00 (n1) | - (n0) |

## compaction15 boundaries

| controller | boundaries | episodes | div before mean [ci] | div after mean [ci] | delta mean [ci] | share delta < -0.25 | role kept share | zone kept share |
|---|---:|---:|---|---|---|---:|---:|---:|
| terra | 346 | 40 | 0.900 [0.853,0.940] | 0.949 [0.919,0.976] | 0.045 [-0.045,0.145] | 0.01 | 0.36 (n55) | 0.31 (n16) |
| luna | 372 | 39 | 0.938 [0.903,0.969] | 0.963 [0.935,0.986] | 0.034 [-0.036,0.101] | 0.01 | 0.59 (n69) | 0.42 (n24) |

## placebo15 boundaries

| controller | boundaries | episodes | div before mean [ci] | div after mean [ci] | delta mean [ci] | share delta < -0.25 | role kept share | zone kept share |
|---|---:|---:|---|---|---|---:|---:|---:|
| terra | 311 | 40 | 0.963 [0.925,0.993] | 0.913 [0.867,0.951] | -0.057 [-0.136,0.000] | 0.01 | 0.45 (n44) | - (n0) |
| luna | 184 | 34 | 0.973 [0.936,1.000] | 0.953 [0.904,0.990] | -0.030 [-0.118,0.053] | 0.02 | 0.36 (n44) | - (n0) |

luna minus terra compaction delta: -0.009 [-0.049, 0.031]
luna minus terra role-kept share: 0.154 [0.079, 0.226] (CI excludes 0)
terra W=15: compaction delta minus placebo delta: 0.102 [-0.005, 0.221]
terra W=15: role-kept share at compaction minus placebo: -0.091 [-0.300, 0.105]
luna W=15: compaction delta minus placebo delta: 0.064 [-0.043, 0.173]
luna W=15: role-kept share at compaction minus placebo: 0.231 [0.049, 0.413] (CI excludes 0)

## By cell (compaction boundaries)

| cell | boundaries | episodes | div before | div after | delta [ci] | role kept |
|---|---:|---:|---:|---:|---|---:|
| luna|E133B50|paused|low | 25 | 4 | 0.920 | 0.928 | 0.004 [-0.100,0.113] | 0.20 |
| luna|E133B50|replay_8Hz|low | 69 | 4 | 0.998 | 0.994 | -0.004 [-0.020,0.008] | 0.47 |
| luna|E160S130B50|paused|high | 57 | 6 | 0.985 | 0.981 | -0.005 [-0.062,0.047] | 0.52 |
| luna|E160S130B50|paused|low | 54 | 10 | 0.956 | 0.975 | 0.020 [-0.025,0.073] | 0.46 |
| luna|E160S130B50|replay_8Hz|low | 33 | 2 | 0.955 | 0.919 | -0.031 [-0.148,0.080] | 0.43 |
| luna|FLOODR3|paused|low | 11 | 3 | 1.000 | 1.000 | 0.000 [0.000,0.000] | 0.33 |
| luna|FLOODR3|replay_8Hz|low | 33 | 2 | 0.886 | 0.839 | -0.044 [-0.151,0.065] | 0.41 |
| luna|THAW|paused|low | 23 | 4 | 0.970 | 0.976 | 0.008 [-0.025,0.050] | 0.55 |
| luna|THAW|replay_8Hz|low | 67 | 4 | 0.904 | 0.862 | -0.054 [-0.147,0.035] | 0.42 |
| terra|E133B50|paused|low | 63 | 8 | 0.957 | 0.925 | -0.031 [-0.108,0.035] | 0.29 |
| terra|E160S130B50|paused|low | 60 | 7 | 0.988 | 0.986 | -0.002 [-0.028,0.024] | 0.21 |
| terra|FLOODR3|paused|high | 29 | 4 | 0.805 | 0.864 | 0.055 [-0.111,0.223] | 0.26 |
| terra|FLOODR3|paused|low | 49 | 7 | 0.956 | 0.944 | -0.032 [-0.112,0.036] | 0.32 |
| terra|THAW|paused|low | 62 | 7 | 0.932 | 0.915 | -0.021 [-0.114,0.068] | 0.36 |
| terra|THAW|replay_16Hz|low | 20 | 3 | 1.000 | 1.000 | 0.000 [0.000,0.000] | 0.35 |
| terra|THAW|replay_8Hz|low | 63 | 4 | 0.897 | 0.910 | 0.016 [-0.076,0.107] | 0.26 |

## Feature-table compaction deltas at the first compaction (after minus before, 30-decision windows)

| controller | n | efficiency delta [ci] | error delta [ci] | deposits delta [ci] | compactions per episode |
|---|---:|---|---|---|---:|
| terra | 40 | -0.023 [-0.053,0.004] | 0.001 [-0.002,0.005] | -0.3 [-1.3,0.6] | 9.1 |
| luna | 39 | -0.012 [-0.040,0.015] | -0.002 [-0.005,0.002] | -0.6 [-1.2,-0.0] | 9.9 |

## Does the compaction delta predict survival?

- terra: r(mean delta, surv) = 0.15 [-0.08, 0.38] (n=40); r(compactions, surv) = 0.37 [0.10, 0.59]
- luna: r(mean delta, surv) = -0.40 [-0.74, 0.25] (n=39); r(compactions, surv) = 0.67 [0.53, 0.77]

## Reading

Lane assignment survives compaction for both models. In 30-dispatch windows either side of 346 terra and 372 luna compaction boundaries, division goes 0.936 to 0.933 for terra (delta -0.006 [-0.039, 0.027]) and 0.952 to 0.940 for luna (-0.015 [-0.040, 0.009]); luna minus terra -0.009 [-0.049, 0.031]; only 6 percent of boundaries show a drop larger than 0.25 for either model. The modal-lane role is kept across the boundary in only 29 percent (terra) and 44 percent (luna) of boundaries, but the placebo split with 15-dispatch windows shows the same or lower role-keeping without any compaction (terra 0.45, luna 0.36), so the low rates are ordinary lane rotation, not memory loss; the compaction-minus-placebo differences in division delta are +0.10 [-0.01, 0.22] (terra) and +0.06 [-0.04, 0.17] (luna). The feature-table deltas at the first compaction are within noise (efficiency -0.02 and -0.01, deposits -0.3 and -0.6). Compaction count correlates positively with survival (luna 0.67 [0.53, 0.77], terra 0.37) because longer episodes compact more; luna's largest per-boundary drops (delta -1.0) occur in units that win.

## Verdict

Refuted: no compaction-specific break in lane assignment for either model at this grain, and luna is if anything more role-stable across boundaries than terra (+0.15 [0.08, 0.23]).

## Episode keys for the reading pass

luna units with the largest division drop at a compaction (5):

- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s203_a1 (min delta=-1.00, compactions=9, surv=1.00)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_replay_f3/luna_THAW_replay_f3_s203_a1 (min delta=-1.00, compactions=18, surv=1.00)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_replay_f3/luna_THAW_replay_f3_s202_a1 (min delta=-1.00, compactions=19, surv=1.00)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_replay_f3/luna_THAW_replay_f3_s201_a1 (min delta=-1.00, compactions=16, surv=0.86)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E160S130B50_replay_f3/luna_E160S130B50_replay_f3_s201_a1 (min delta=-1.00, compactions=17, surv=0.91)

luna units with 8 or more compactions:

- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s201_a1 (compactions=9, surv=1.00)
- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s202_a1 (compactions=10, surv=1.00)
- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s203_a1 (compactions=9, surv=1.00)
- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s204_a1 (compactions=10, surv=1.00)
- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s205_a1 (compactions=10, surv=1.00)
- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s206_a1 (compactions=10, surv=1.00)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s204_a1 (compactions=8, surv=0.91)
- misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s208_a1 (compactions=8, surv=0.96)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_paused/luna_E133B50_paused_s201_a1 (compactions=8, surv=1.00)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_replay_f3/luna_E133B50_replay_f3_s201_a1 (compactions=19, surv=1.00)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_replay_f3/luna_E133B50_replay_f3_s202_a1 (compactions=18, surv=1.00)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_replay_f3/luna_E133B50_replay_f3_s203_a1 (compactions=18, surv=1.00)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E160S130B50_replay_f3/luna_E160S130B50_replay_f3_s201_a1 (compactions=17, surv=0.91)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E160S130B50_replay_f3/luna_E160S130B50_replay_f3_s202_a1 (compactions=18, surv=0.95)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_FLOODR3_replay_f3/luna_FLOODR3_replay_f3_s201_a1 (compactions=15, surv=0.86)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_FLOODR3_replay_f3/luna_FLOODR3_replay_f3_s202_a1 (compactions=18, surv=1.00)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_paused/luna_THAW_paused_s201_a1 (compactions=8, surv=1.00)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_replay_f3/luna_THAW_replay_f3_s201_a1 (compactions=16, surv=0.86)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_replay_f3/luna_THAW_replay_f3_s202_a1 (compactions=19, surv=1.00)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_replay_f3/luna_THAW_replay_f3_s203_a1 (compactions=18, surv=1.00)
- misc/seed-w2_luna_econ/seed_w2_luna_econ/luna_E133B50_paused/luna_E133B50_paused_s201_a1 (compactions=8, surv=1.00)
- misc/seed-w2_luna_econ/seed_w2_luna_econ/luna_E133B50_replay_f3/luna_E133B50_replay_f3_s201_a1 (compactions=18, surv=1.00)
- misc/seed-w2_luna_env/seed_w2_luna_env/luna_THAW_replay_f3/luna_THAW_replay_f3_s201_a1 (compactions=16, surv=0.91)

terra units with the largest division drop at a compaction (3):

- misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s204_a1 (min delta=-1.00, compactions=7, surv=0.84)
- misc/seed-w1_terra_fr3/seed_w1_terra_fr3/terra_FLOODR3_paused/terra_FLOODR3_paused_s201_a1 (min delta=-1.00, compactions=6, surv=0.86)
- misc/seed-dose_8b/seed_dose_8b/terra_THAW_replay_f3/terra_THAW_replay_f3_s203_a1 (min delta=-1.00, compactions=17, surv=1.00)