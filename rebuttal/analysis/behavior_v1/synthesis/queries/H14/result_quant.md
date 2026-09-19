# H14: observe used as a clock in the no-clock-tool anchor is harmless at low dose but becomes the dominant cost at 8 Hz and above

## Test as run

- Rows: terra LATSTRESS injected cells by dose (2 Hz n=2, 4 Hz n=5, 8 Hz n=3, 16 Hz n=3; clock tools dropped at every dose), with the replay cells (clock tools also dropped) and paused (clock tools present) for comparison.
- Metrics: observe_ticks_share_trace (share of survived sim ticks consumed by observe turns), observe_share (of decision turns), max_observe_run_trace, zero_advance_observe_share_trace, get_rules_count_trace, decision_efficiency_trace, wait_for/advance counts (clock tools), survival, deposits_per_ktick, gap_med.
- 'Dominant cost' operationalized as observe_ticks_share >= 0.5 (more than half of the survived ticks pass during observe turns). Trend: bootstrap Pearson r of observe_ticks_share with dose (replay rate) over injected episodes.

## By arm

| arm | n | observe_ticks_share_trace | observe_share | max_observe_run_trace | zero_advance_observe_share_trace | get_rules_count_trace | decision_efficiency_trace | advance_ticks_count_trace | wait_for_count_trace | clock_share | surv | deposits_per_ktick | gap_med | latency_advanced_p50_trace | decision_turns_trace | observe_turns_trace |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| paused | 5 | 0.000 | 0.018 [0.011,0.025] | 2.0 | 0.892 [0.819,0.941] | 0.0 | 0.593 [0.577,0.606] | 99.0 [74.6,123.6] | 185.2 [155.4,210.8] | 0.387 [0.368,0.410] | 1.000 | 31.77 [28.80,35.20] | 3.8 [3.4,4.0] | 0.0 | 734 [669,802] | 13 [8,18] |
| injected_2Hz | 2 | 0.460 [0.432,0.488] | 0.525 [0.497,0.554] | 89.0 [46.0,132.0] | - | 0.0 | 0.469 [0.443,0.496] | 0.0 | 0.0 | 0.000 | 1.000 | 33.14 [31.14,35.14] | 6.0 | 3.0 | 944 [932,957] | 496 [463,530] |
| replay_4Hz | 5 | 0.131 [0.091,0.164] | 0.147 [0.100,0.184] | 23.0 [11.8,33.0] | - | 0.0 | 0.837 [0.804,0.879] | 0.0 | 0.0 | 0.000 | 1.000 | 29.26 [25.83,32.11] | 7.8 [7.0,9.4] | 6.6 [6.0,7.8] | 442 [377,482] | 68 [42,87] |
| injected_4Hz | 5 | 0.251 [0.232,0.270] | 0.281 [0.260,0.302] | 24.2 [15.6,34.0] | - | 0.0 | 0.707 [0.688,0.730] | 0.0 | 0.0 | 0.000 | 1.000 | 27.20 [26.57,27.77] | 8.0 | 6.0 | 491 [484,501] | 138 [126,150] |
| replay_8Hz | 10 | 0.071 [0.050,0.095] | 0.081 [0.056,0.109] | 2.1 [2.0,2.3] | - | 0.0 | 0.900 [0.873,0.928] | 0.0 | 0.0 | 0.000 | 0.769 [0.702,0.840] | 15.85 [14.94,16.89] | 13.6 [13.2,14.0] | 12.0 [11.6,12.4] | 187 [169,207] | 14 [11,18] |
| injected_8Hz | 3 | 0.046 [0.030,0.056] | 0.042 [0.017,0.061] | 2.0 | - | 0.0 | 0.930 [0.914,0.948] | 0.0 | 0.0 | 0.000 | 0.807 [0.699,0.946] | 17.06 [16.35,17.51] | 12.7 [12.0,13.0] | 11.7 [11.0,12.0] | 203 [174,244] | 9 [3,15] |
| replay_16Hz | 10 | 0.089 [0.063,0.116] | 0.098 [0.071,0.133] | 2.0 | - | 0.0 | 0.849 [0.819,0.874] | 0.0 | 0.0 | 0.000 | 0.413 [0.396,0.430] | 7.80 [7.27,8.31] | 24.3 [23.4,25.4] | 22.6 [21.9,23.2] | 56 [53,59] | 6 [4,7] |
| injected_16Hz | 3 | 0.146 [0.060,0.313] | 0.141 [0.063,0.286] | 2.0 | - | 0.0 | 0.829 [0.694,0.905] | 0.0 | 0.0 | 0.000 | 0.433 [0.391,0.492] | 6.98 [5.84,7.55] | 26.5 [25.0,28.5] | 24.2 [23.0,25.0] | 55 [49,63] | 7 [4,14] |

Trend over injected episodes: r(replay rate, observe_ticks_share) = -0.555 [-0.956, -0.101] (n=13); r(gap_med, observe_ticks_share) = -0.443.
Share of injected episodes with observe_ticks_share >= 0.5: injected_2Hz 0.00, injected_4Hz 0.00, injected_8Hz 0.00, injected_16Hz 0.00

## Per-episode injected

| episode | rate | surv | gap_med | observe ticks share | observe share | max observe run | decision eff | deposits/ktick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_LATSTRESS_injected_s201_a1 (seed-p_terra_inj2) | 2 | 1.00 | 6.0 | 0.432 | 0.497 | 46 | 0.496 | 35.14 |
| terra_LATSTRESS_injected_s202_a1 (seed-p_terra_inj2) | 2 | 1.00 | 6.0 | 0.488 | 0.554 | 132 | 0.443 | 31.14 |
| terra_LATSTRESS_injected_s201_a1 (seed-p_terra_inj4) | 4 | 1.00 | 8.0 | 0.218 | 0.243 | 9 | 0.748 | 28.00 |
| terra_LATSTRESS_injected_s202_a1 (seed-p_terra_inj4) | 4 | 1.00 | 8.0 | 0.249 | 0.269 | 40 | 0.706 | 27.14 |
| terra_LATSTRESS_injected_s203_a1 (seed-p_terra_inj4) | 4 | 1.00 | 8.0 | 0.260 | 0.301 | 20 | 0.689 | 27.14 |
| terra_LATSTRESS_injected_s204_a1 (seed-p_terra_inj4) | 4 | 1.00 | 8.0 | 0.245 | 0.272 | 22 | 0.713 | 27.71 |
| terra_LATSTRESS_injected_s205_a1 (seed-p_terra_inj4) | 4 | 1.00 | 8.0 | 0.285 | 0.317 | 30 | 0.677 | 26.00 |
| terra_LATSTRESS_injected_s202_a1 (seed-p_terra_inj8) | 8 | 0.70 | 13.0 | 0.030 | 0.017 | 2 | 0.948 | 16.35 |
| terra_LATSTRESS_injected_s203_a1 (seed-p_terra_inj8) | 8 | 0.77 | 12.0 | 0.050 | 0.047 | 2 | 0.927 | 17.33 |
| terra_LATSTRESS_injected_s201_a1 (seed-p_terra_inj8) | 8 | 0.95 | 13.0 | 0.056 | 0.061 | 2 | 0.914 | 17.51 |
| terra_LATSTRESS_injected_s202_a1 (seed-p_terra_inj16) | 16 | 0.39 | 28.5 | 0.313 | 0.286 | 2 | 0.694 | 5.84 |
| terra_LATSTRESS_injected_s201_a1 (seed-p_terra_inj16) | 16 | 0.42 | 26.0 | 0.067 | 0.074 | 2 | 0.889 | 7.55 |
| terra_LATSTRESS_injected_s203_a1 (seed-p_terra_inj16) | 16 | 0.49 | 25.0 | 0.060 | 0.063 | 2 | 0.905 | 7.55 |

## Does observe cost track survival within the 8 and 16 Hz cells (injected and replay pooled)?

- ('injected_8Hz', 'replay_8Hz'): r(observe_ticks_share, surv) = -0.473 [-0.817, 0.289] (n=13)
- ('injected_16Hz', 'replay_16Hz'): r(observe_ticks_share, surv) = -0.373 [-0.761, 0.086] (n=13)

## Reading

Observe-as-clock is a low-dose phenomenon: with the clock tools dropped, terra spends 0.46 [0.43, 0.49] of survived ticks in observe turns at 2 Hz (max observe run 89, decision efficiency 0.47) and still survives 1.00; the share falls to 0.25 at 4 Hz, 0.05 at 8 Hz and 0.15 at 16 Hz (r with replay rate -0.56 [-0.96, -0.10]), and no injected episode at any dose reaches 0.5. At 8 Hz the injected arm observes less than the replay arm (0.04 vs 0.08), because once each turn's latency advances the clock by 12 or more ticks there is nothing left for observe to wait for. The one high value at 16 Hz (s202, 0.31) is the lowest survivor in its cell (0.39), and the pooled 16 Hz correlation with survival is -0.37 [-0.76, 0.09].

## Verdict

Refuted in its second half: the cost is largest at the lowest dose and harmless there (survival 1.00), and it is not the dominant cost at 8 Hz and above, where it is small.

## Episode keys for the reading pass

Injected records (all 13), sorted by observe ticks share:

- misc/seed-p_terra_inj2/seed_p_terra_inj2/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1 (observe_ticks_share_trace=0.488, surv=1.00, win)
- misc/seed-p_terra_inj2/seed_p_terra_inj2/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1 (observe_ticks_share_trace=0.432, surv=1.00, win)
- misc/seed-p_terra_inj16/seed_p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1 (observe_ticks_share_trace=0.313, surv=0.39, loss)
- misc/seed-p_terra_inj4/seed_p_terra_inj4/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s205_a1 (observe_ticks_share_trace=0.285, surv=1.00, win)
- misc/seed-p_terra_inj4/seed_p_terra_inj4/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1 (observe_ticks_share_trace=0.260, surv=1.00, win)
- misc/seed-p_terra_inj4/seed_p_terra_inj4/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1 (observe_ticks_share_trace=0.249, surv=1.00, win)
- misc/seed-p_terra_inj4/seed_p_terra_inj4/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s204_a1 (observe_ticks_share_trace=0.245, surv=1.00, win)
- misc/seed-p_terra_inj4/seed_p_terra_inj4/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1 (observe_ticks_share_trace=0.218, surv=1.00, win)
- misc/seed-p_terra_inj16/seed_p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1 (observe_ticks_share_trace=0.067, surv=0.42, loss)
- misc/seed-p_terra_inj16/seed_p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1 (observe_ticks_share_trace=0.060, surv=0.49, loss)
- misc/seed-p_terra_inj8/seed_p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1 (observe_ticks_share_trace=0.056, surv=0.95, loss)
- misc/seed-p_terra_inj8/seed_p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1 (observe_ticks_share_trace=0.050, surv=0.77, loss)
- misc/seed-p_terra_inj8/seed_p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1 (observe_ticks_share_trace=0.030, surv=0.70, loss)