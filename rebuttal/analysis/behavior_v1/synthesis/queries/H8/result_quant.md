# H8: THAW reactivity ordering: terra reassigns to unlocked zones within one service loop, luna late, Nemotron never; the heuristic reacts but does not plan

## Test as run

- Rows: THAW keeper cells (paused and replay 8/16 Hz, low effort) and local reference cells (heuristic, heuristic_cw at K in 1,8,16,32; dp_replay K=1). Service loop for the THAW config (digest service_loop_ticks): 500 ticks.
- Metrics: env_reassign_lag_mean_bin (ticks from an unlock event to the first gather in a zone unused in the prior 500 ticks; NaN when no new zone is ever gathered = blind), share of episodes with a defined lag, share with lag <= one service loop, far_node_share_bin (whole episode), zone5_visit_share_bin + zone6_visit_share_bin (the unlocked zones), n_unlock_events_bin, thaw_half_tick_bin, thaw_progress_final_bin, env_deposit_lag_mean_bin, survival, deposits_per_ktick.
- Statistic: mean, median, bootstrap CI (2000); scripted cells are constants.

## LLM THAW cells

| cell | n | lag defined | lag <= loop | env_reassign_lag_mean_bin | far_node_share_bin | zone5_visit_share_bin | zone6_visit_share_bin | n_unlock_events_bin | thaw_half_tick_bin | thaw_progress_final_bin | env_deposit_lag_mean_bin | surv | deposits_per_ktick | spatial_division_score_bin | gathers_per_trip_bin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna|THAW|paused|low | 4 | 1.00 | 0.75 | 311 [116,552] (n4) | 0.199 [0.111,0.297] (n4) | 0.005 [0.000,0.016] (n4) | 0.006 [0.000,0.018] (n4) | 1.8 [1.2,2.0] (n4) | 10999 (n4) | 0.728 [0.594,0.897] (n4) | 318 [163,462] (n4) | 0.790 [0.678,0.936] (n4) | 5.21 [4.63,5.74] (n4) | 0.745 [0.425,0.963] (n4) | 2.91 [2.25,3.58] (n4) |
| luna|THAW|replay_8Hz|low | 4 | 1.00 | 0.75 | 343 [165,520] (n4) | 0.307 [0.239,0.347] (n4) | 0.035 [0.011,0.054] (n4) | 0.006 [0.002,0.008] (n4) | 2.0 (n4) | 10999 (n4) | 0.924 [0.879,0.969] (n4) | 283 [114,453] (n4) | 0.943 [0.886,1.000] (n4) | 6.40 [6.17,6.64] (n4) | 0.433 [0.235,0.731] (n4) | 3.52 [3.36,3.69] (n4) |
| nemotron|THAW|paused|low | 5 | 0.00 | 0.00 | - (n0) | 0.097 [0.022,0.172] (n5) | 0.000 (n5) | 0.000 (n5) | 0.0 (n5) | - (n0) | 0.188 [0.148,0.242] (n5) | - (n0) | 0.358 [0.318,0.410] (n5) | 2.24 [1.86,2.63] (n5) | 0.537 [0.330,0.784] (n5) | 1.17 [0.92,1.49] (n5) |
| nemotron|THAW|replay_8Hz|low | 5 | 0.00 | 0.00 | - (n0) | 0.338 [0.160,0.462] (n5) | 0.000 (n5) | 0.000 (n5) | 0.0 (n5) | - (n0) | 0.119 [0.099,0.138] (n5) | - (n0) | 0.280 [0.254,0.307] (n5) | 1.38 [1.02,1.74] (n5) | 0.878 [0.700,1.000] (n5) | 1.83 [1.02,2.97] (n5) |
| terra|THAW|paused|low | 7 | 1.00 | 1.00 | 54 [3,106] (n7) | 0.390 [0.350,0.428] (n7) | 0.036 [0.026,0.048] (n7) | 0.025 [0.013,0.039] (n7) | 2.0 (n7) | 10999 (n7) | 0.961 [0.943,0.969] (n7) | 326 [287,359] (n7) | 0.988 [0.963,1.000] (n7) | 6.93 [6.51,7.29] (n7) | 0.512 [0.342,0.690] (n7) | 3.66 [3.41,3.85] (n7) |
| terra|THAW|replay_16Hz|low | 3 | 1.00 | 0.67 | 418 [32,1003] (n3) | 0.227 [0.140,0.292] (n3) | 0.038 [0.028,0.048] (n3) | 0.008 [0.000,0.014] (n3) | 2.0 (n3) | 10999 (n3) | 0.814 [0.673,0.931] (n3) | 277 [4,527] (n3) | 0.845 [0.740,0.944] (n3) | 5.47 [5.33,5.54] (n3) | 0.636 [0.250,1.000] (n3) | 3.58 [3.54,3.65] (n3) |
| terra|THAW|replay_8Hz|low | 4 | 1.00 | 1.00 | 175 [16,334] (n4) | 0.317 [0.211,0.400] (n4) | 0.079 [0.047,0.129] (n4) | 0.031 [0.013,0.055] (n4) | 2.0 (n4) | 10999 (n4) | 0.947 [0.904,0.969] (n4) | 342 [182,497] (n4) | 0.971 [0.912,1.000] (n4) | 6.54 [6.32,6.74] (n4) | 0.531 [0.311,0.785] (n4) | 3.36 [2.99,3.72] (n4) |

## Scripted THAW references (constants)

| controller | K | lag defined | env_reassign_lag_mean_bin | far_node_share_bin | zone5_visit_share_bin | zone6_visit_share_bin | n_unlock_events_bin | thaw_half_tick_bin | thaw_progress_final_bin | env_deposit_lag_mean_bin | surv | deposits_per_ktick | spatial_division_score_bin | gathers_per_trip_bin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dp_replay | 1 | 1.00 | 212 | 0.441 | 0.022 | 0.007 | 2.0 | 10999 | 0.969 | 488 | 1.000 | 7.56 | 0.353 | 4.00 |
| heuristic | 1 | 1.00 | 575 | 0.051 | 0.007 | 0.000 | 1.0 | 10999 | 0.566 | 393 | 0.657 | 6.17 | 0.100 | 2.15 |
| heuristic | 8 | 1.00 | 185 | 0.101 | 0.014 | 0.000 | 1.0 | 10999 | 0.562 | 57 | 0.654 | 6.03 | 0.014 | 2.32 |
| heuristic | 16 | 1.00 | 377 | 0.046 | 0.011 | 0.000 | 2.0 | 10999 | 0.680 | 169 | 0.744 | 6.34 | 0.190 | 2.49 |
| heuristic | 32 | 0.00 | - | 0.000 | 0.000 | 0.000 | 0.0 | - | 0.407 | - | 0.548 | 5.67 | 0.000 | 4.00 |
| heuristic_cw | 1 | 1.00 | 681 | 0.250 | 0.054 | 0.000 | 2.0 | 10999 | 0.969 | 99 | 1.000 | 10.22 | 0.000 | 4.00 |
| heuristic_cw | 8 | 1.00 | 185 | 0.101 | 0.014 | 0.000 | 1.0 | 10999 | 0.562 | 57 | 0.654 | 6.03 | 0.014 | 2.32 |
| heuristic_cw | 16 | 1.00 | 377 | 0.046 | 0.011 | 0.000 | 2.0 | 10999 | 0.680 | 169 | 0.745 | 6.34 | 0.190 | 2.49 |
| heuristic_cw | 32 | 0.00 | - | 0.000 | 0.000 | 0.000 | 0.0 | - | 0.468 | - | 0.590 | 5.84 | 0.125 | 4.00 |

## Pairwise contrasts on THAW paused (low effort)

### env_reassign_lag_mean_bin

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 54 | 4 | [3, 106] |
| luna | 4 | 311 | 266 | [116, 552] |

- difference terra minus luna: -257 [-497, -56] (CI excludes 0)
- difference luna minus nemotron: not computable
- difference terra minus nemotron: not computable

### far_node_share_bin

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 0.390 | 0.400 | [0.350, 0.428] |
| luna | 4 | 0.199 | 0.189 | [0.111, 0.297] |
| nemotron | 5 | 0.097 | 0.111 | [0.022, 0.172] |

- difference terra minus luna: 0.190 [0.084, 0.293] (CI excludes 0)
- difference luna minus nemotron: 0.102 [-0.018, 0.223]
- difference terra minus nemotron: 0.293 [0.206, 0.377] (CI excludes 0)

### zone5_visit_share_bin

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 0.036 | 0.028 | [0.026, 0.048] |
| luna | 4 | 0.005 | 0.000 | [0.000, 0.016] |
| nemotron | 5 | 0.000 | 0.000 | (const) |

- difference terra minus luna: 0.031 [0.017, 0.045] (CI excludes 0)
- difference luna minus nemotron: 0.005 [0.000, 0.016]
- difference terra minus nemotron: 0.036 [0.026, 0.048] (CI excludes 0)

### zone6_visit_share_bin

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 0.025 | 0.018 | [0.013, 0.039] |
| luna | 4 | 0.006 | 0.000 | [0.000, 0.018] |
| nemotron | 5 | 0.000 | 0.000 | (const) |

- difference terra minus luna: 0.019 [0.003, 0.036] (CI excludes 0)
- difference luna minus nemotron: 0.006 [0.000, 0.018]
- difference terra minus nemotron: 0.025 [0.012, 0.039] (CI excludes 0)

### surv

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 7 | 0.988 | 1.000 | [0.963, 1.000] |
| luna | 4 | 0.790 | 0.755 | [0.678, 0.936] |
| nemotron | 5 | 0.358 | 0.338 | [0.318, 0.410] |

- difference terra minus luna: 0.198 [0.051, 0.310] (CI excludes 0)
- difference luna minus nemotron: 0.431 [0.311, 0.584] (CI excludes 0)
- difference terra minus nemotron: 0.629 [0.572, 0.677] (CI excludes 0)

## Per-episode THAW paused and replay (LLM)

| episode | cell | surv | lag | far node | z5 | z6 | unlocks | thaw half tick | deposits/ktick |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_THAW_paused_s202_a1 | luna|THAW|paused|low | 0.65 | 61 | 0.08 | 0.000 | 0.000 | 1 | 10999 | 4.28 |
| luna_THAW_paused_s201_a1 | luna|THAW|paused|low | 0.74 | 252 | 0.16 | 0.000 | 0.000 | 2 | 10999 | 5.08 |
| luna_THAW_paused_s203_a1 | luna|THAW|paused|low | 0.77 | 280 | 0.22 | 0.000 | 0.000 | 2 | 10999 | 5.80 |
| luna_THAW_paused_s201_a1 | luna|THAW|paused|low | 1.00 | 652 | 0.34 | 0.021 | 0.024 | 2 | 10999 | 5.67 |
| luna_THAW_replay_f3_s201_a1 | luna|THAW|replay_8Hz|low | 0.86 | 180 | 0.21 | 0.000 | 0.000 | 2 | 10999 | 6.02 |
| luna_THAW_replay_f3_s201_a1 | luna|THAW|replay_8Hz|low | 0.91 | 150 | 0.34 | 0.061 | 0.006 | 2 | 10999 | 6.32 |
| luna_THAW_replay_f3_s202_a1 | luna|THAW|replay_8Hz|low | 1.00 | 486 | 0.35 | 0.042 | 0.008 | 2 | 10999 | 6.61 |
| luna_THAW_replay_f3_s203_a1 | luna|THAW|replay_8Hz|low | 1.00 | 556 | 0.33 | 0.035 | 0.009 | 2 | 10999 | 6.67 |
| nemotron_THAW_paused_s201_a1 | nemotron|THAW|paused|low | 0.30 | - | 0.11 | 0.000 | 0.000 | 0 | - | 2.03 |
| nemotron_THAW_paused_s201_a1 | nemotron|THAW|paused|low | 0.33 | - | 0.00 | 0.000 | 0.000 | 0 | - | 1.53 |
| nemotron_THAW_paused_s202_a1 | nemotron|THAW|paused|low | 0.34 | - | 0.21 | 0.000 | 0.000 | 0 | - | 2.14 |
| nemotron_THAW_paused_s204_a1 | nemotron|THAW|paused|low | 0.37 | - | 0.00 | 0.000 | 0.000 | 0 | - | 2.74 |
| nemotron_THAW_paused_s203_a1 | nemotron|THAW|paused|low | 0.46 | - | 0.16 | 0.000 | 0.000 | 0 | - | 2.76 |
| nemotron_THAW_replay_f3_s201_a1 | nemotron|THAW|replay_8Hz|low | 0.24 | - | 0.50 | 0.000 | 0.000 | 0 | - | 0.91 |
| nemotron_THAW_replay_f3_s204_a1 | nemotron|THAW|replay_8Hz|low | 0.24 | - | 0.40 | 0.000 | 0.000 | 0 | - | 0.91 |
| nemotron_THAW_replay_f3_s201_a1 | nemotron|THAW|replay_8Hz|low | 0.30 | - | 0.45 | 0.000 | 0.000 | 0 | - | 1.69 |
| nemotron_THAW_replay_f3_s203_a1 | nemotron|THAW|replay_8Hz|low | 0.30 | - | 0.00 | 0.000 | 0.000 | 0 | - | 1.47 |
| nemotron_THAW_replay_f3_s202_a1 | nemotron|THAW|replay_8Hz|low | 0.32 | - | 0.33 | 0.000 | 0.000 | 0 | - | 1.93 |
| terra_THAW_paused_s201_a1 | terra|THAW|paused|low | 0.91 | 179 | 0.31 | 0.064 | 0.004 | 2 | 10999 | 5.84 |
| terra_THAW_paused_s202_a1 | terra|THAW|paused|low | 1.00 | 4 | 0.46 | 0.028 | 0.033 | 2 | 10999 | 7.44 |
| terra_THAW_paused_s203_a1 | terra|THAW|paused|low | 1.00 | 2 | 0.38 | 0.027 | 0.010 | 2 | 10999 | 7.00 |
| terra_THAW_paused_s204_a1 | terra|THAW|paused|low | 1.00 | 183 | 0.42 | 0.056 | 0.012 | 2 | 10999 | 7.17 |
| terra_THAW_paused_s205_a1 | terra|THAW|paused|low | 1.00 | 2 | 0.44 | 0.035 | 0.037 | 2 | 10999 | 7.44 |
| terra_THAW_paused_s206_a1 | terra|THAW|paused|low | 1.00 | 2 | 0.32 | 0.021 | 0.061 | 2 | 10999 | 6.44 |
| terra_THAW_paused_s207_a1 | terra|THAW|paused|low | 1.00 | 6 | 0.40 | 0.022 | 0.018 | 2 | 10999 | 7.17 |
| terra_THAW_replay_f4_s202_a1 | terra|THAW|replay_16Hz|low | 0.74 | 218 | 0.25 | 0.048 | 0.014 | 2 | 10999 | 5.33 |
| terra_THAW_replay_f4_s201_a1 | terra|THAW|replay_16Hz|low | 0.85 | 32 | 0.14 | 0.028 | 0.000 | 2 | 10999 | 5.54 |
| terra_THAW_replay_f4_s203_a1 | terra|THAW|replay_16Hz|low | 0.94 | 1003 | 0.29 | 0.039 | 0.011 | 2 | 10999 | 5.53 |
| terra_THAW_replay_f3_s201_a1 | terra|THAW|replay_8Hz|low | 0.88 | 331 | 0.16 | 0.057 | 0.009 | 2 | 10999 | 6.48 |
| terra_THAW_replay_f3_s203_a1 | terra|THAW|replay_8Hz|low | 1.00 | 10 | 0.37 | 0.042 | 0.026 | 2 | 10999 | 6.83 |
| terra_THAW_replay_f3_s204_a1 | terra|THAW|replay_8Hz|low | 1.00 | 336 | 0.32 | 0.154 | 0.023 | 2 | 10999 | 6.22 |
| terra_THAW_replay_f3_s202_a1 | terra|THAW|replay_8Hz|low | 1.00 | 23 | 0.43 | 0.065 | 0.065 | 2 | 10999 | 6.61 |

## Reading

The reactivity ordering holds on THAW paused: terra reassigns 54 ticks [3, 106] after the unlock, within one 500-tick service loop in 7 of 7 units; luna 311 [116, 552], within the loop in 3 of 4 (terra minus luna -257 [-497, -56]); Nemotron never gathers a new zone after the unlock in 5 of 5 paused and 5 of 5 replay units (lag undefined, the blind case). Far-node share follows the same order (terra 0.39 [0.35, 0.43], luna 0.20, Nemotron 0.10; terra-luna 0.19 [0.08, 0.29]) and so does use of the unlocked zones 5 and 6 (visit share terra 0.061, luna 0.011, Nemotron 0.000). The heuristic reacts but late and without planning: lag 575 at K=1 (185 to 377 at K=8 and 16, undefined at 32), far-node share 0.05, zone 5 share 0.007; the commit-window variant is similar (681, 0.25); the DP plans for the unlock (lag 212, far-node share 0.44, zone 5 share 0.022), which terra matches. Latency delays terra's reaction (175 at 8 Hz, 418 at 16 Hz) without removing it.

## Verdict

Supported on every clause: terra within one loop, luna late, Nemotron blind, the heuristic reactive but not planning; terra's far-node use matches the DP's.

## Episode keys for the reading pass

All 5 Nemotron THAW paused units:

- misc/seed-t1_nemo_env/seed_t1_nemo_env/nemotron_THAW_paused/nemotron_THAW_paused_s201_a1 (surv=0.33, loss)
- misc/seed-t1_nemo_env/seed_t1_nemo_env/nemotron_THAW_paused/nemotron_THAW_paused_s202_a1 (surv=0.34, loss)
- misc/seed-t1_nemo_env/seed_t1_nemo_env/nemotron_THAW_paused/nemotron_THAW_paused_s203_a1 (surv=0.46, loss)
- misc/seed-t1_nemo_env/seed_t1_nemo_env/nemotron_THAW_paused/nemotron_THAW_paused_s204_a1 (surv=0.37, loss)
- misc/seed-w2_nemo_env/seed_w2_nemo_env/nemotron_THAW_paused/nemotron_THAW_paused_s201_a1 (surv=0.30, loss)

luna THAW paused (4) and terra THAW paused (7):

- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_paused/luna_THAW_paused_s201_a1 (env_reassign_lag_mean_bin=651.500, surv=1.00, win)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_paused/luna_THAW_paused_s202_a1 (env_reassign_lag_mean_bin=61.000, surv=0.65, loss)
- misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_paused/luna_THAW_paused_s203_a1 (env_reassign_lag_mean_bin=280.500, surv=0.77, loss)
- misc/seed-w2_luna_env/seed_w2_luna_env/luna_THAW_paused/luna_THAW_paused_s201_a1 (env_reassign_lag_mean_bin=252.500, surv=0.74, loss)
- misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/terra_THAW_paused_s201_a1 (env_reassign_lag_mean_bin=179.000, surv=0.91, loss)
- misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/terra_THAW_paused_s202_a1 (env_reassign_lag_mean_bin=4.000, surv=1.00, win)
- misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/terra_THAW_paused_s203_a1 (env_reassign_lag_mean_bin=2.500, surv=1.00, win)
- misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/terra_THAW_paused_s204_a1 (env_reassign_lag_mean_bin=183.000, surv=1.00, win)
- misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/terra_THAW_paused_s205_a1 (env_reassign_lag_mean_bin=1.500, surv=1.00, win)
- misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/terra_THAW_paused_s206_a1 (env_reassign_lag_mean_bin=2.500, surv=1.00, win)
- misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/terra_THAW_paused_s207_a1 (env_reassign_lag_mean_bin=5.500, surv=1.00, win)