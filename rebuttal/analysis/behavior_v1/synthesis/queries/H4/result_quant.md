# H4: terra 16 Hz deaths are preceded by stale dispatches and command starvation rather than wrong lane choices

## Test as run

- Units: terra LATSTRESS replay 16 Hz keeper (n=10, all losses), terra injected 16 Hz (n=3), terra replay 8 Hz (n=10, all losses, milder dose), luna replay 16 Hz (n=40) as the cross-model comparison at the same nominal dose.
- Stale dispatch: the digest rule (behavior_digest.analyze_llm_trace stale_flags): a dispatch whose basis observation showed an action in flight that had already ended by the dispatch tick (kinds: ended, arrival_bet). This is the STALE basis the reading codes use (ERR.stale_dispatch fires at share >= 0.10).
- Terminal segment: last 10 dispatches (stale share), last 15 decision turns (failed preconditions), and the last 20 percent of survived ticks (bin population idle share, per-agent noop share, staleness, digest command-idle spans) versus the first 80 percent.
- Lane choice: for gathers dispatched in the last 20 percent, whether the targeted lane was the lowest-buffer lane (within 20 percent plus 1 unit) at the dispatch's buffer_snapshot. killing_lanes = lanes offline at the terminal tick.
- Scripted reference: heuristic LATSTRESS K in {13, 22, 24, 32} bins, same late-vs-early idle and staleness split.
- Statistic: per-cell mean and bootstrap CI (2000 resamples) of each quantity and of the paired late-minus-early difference.

## terra|LATSTRESS|replay_16Hz|low (n=10; mean survival 0.413; median gap 24.2)

| quantity | late/terminal mean [ci] | early/overall mean [ci] | late minus early [ci] |
|---|---|---|---|
| stale_last10 vs stale_all | 0.620 [0.540,0.690] | 0.621 [0.578,0.655] | -0.001 [-0.081,0.083] |
| stale_late20 vs stale_early80 | 0.620 [0.541,0.703] | 0.619 [0.569,0.653] | 0.001 [-0.088,0.097] |
| fail_last15 vs fail_all | 0.047 [0.013,0.087] | 0.053 [0.043,0.063] | -0.006 [-0.042,0.036] |
| fail_late20 vs fail_early80 | 0.034 [0.000,0.071] | 0.057 [0.043,0.072] | -0.022 [-0.063,0.024] |
| bin_pop_idle_late20 vs bin_pop_idle_early80 | 0.449 [0.367,0.531] | 0.581 [0.564,0.595] | -0.132 [-0.215,-0.053]* |
| bin_agent_noop_late20 vs bin_agent_noop_early80 | 0.654 [0.593,0.715] | 0.727 [0.715,0.739] | -0.073 [-0.137,-0.010]* |
| cmd_idle_share_late20 vs cmd_idle_share_early80 | 0.688 [0.587,0.780] | 0.830 [0.822,0.838] | -0.142 [-0.239,-0.053]* |
| bin_staleness_late20 vs bin_staleness_early80 | 46.133 [37.448,58.055] | 31.295 [29.514,33.312] | 14.837 [5.227,27.676]* |
| observe_late20 vs observe_early80 | 0.103 [0.054,0.153] | 0.098 [0.071,0.137] | 0.005 [-0.051,0.062] |
| bin_gather_share_late20 vs bin_gather_share_early80 | 0.008 [0.006,0.010] | 0.015 [0.014,0.016] | -0.008 [-0.010,-0.005]* |
| late gathers on a non-lowest lane (share) | 0.056 [0.000,0.167] (gathers counted: lowest 13, other 1) | | |
| interrupts among last 10 dispatches | 0.000 [0.000,0.000] | overall 0.000 | |

killing lanes: {'thermal,power': np.int64(6), 'power': np.int64(4)}; stale basis age p50 (ticks) mean 48.9; dispatches per unit mean 50.6, decision turns in late 20 percent mean 9.0

(* = paired difference CI excludes 0)

## terra|LATSTRESS|injected_16Hz|low (n=3; mean survival 0.433; median gap 26.0)

| quantity | late/terminal mean [ci] | early/overall mean [ci] | late minus early [ci] |
|---|---|---|---|
| stale_last10 vs stale_all | 0.667 [0.400,0.800] | 0.576 [0.371,0.680] | 0.090 [0.029,0.122]* |
| stale_late20 vs stale_early80 | 0.645 [0.400,0.786] | 0.554 [0.360,0.658] | 0.091 [0.040,0.141]* |
| fail_last15 vs fail_all | 0.044 [0.000,0.067] | 0.030 [0.020,0.037] | 0.015 [-0.032,0.046] |
| fail_late20 vs fail_early80 | 0.056 [0.000,0.083] | 0.022 [0.000,0.041] | 0.034 [-0.041,0.083] |
| bin_pop_idle_late20 vs bin_pop_idle_early80 | 0.356 [0.194,0.476] | 0.638 [0.586,0.709] | -0.282 [-0.424,-0.110]* |
| bin_agent_noop_late20 vs bin_agent_noop_early80 | 0.585 [0.452,0.687] | 0.760 [0.727,0.796] | -0.176 [-0.306,-0.040]* |
| cmd_idle_share_late20 vs cmd_idle_share_early80 | 0.759 [0.660,0.811] | 0.824 [0.785,0.844] | -0.065 [-0.125,-0.033]* |
| bin_staleness_late20 vs bin_staleness_early80 | 31.895 [29.314,35.830] | 39.670 [34.006,49.370] | -7.775 [-13.540,-4.691]* |
| observe_late20 vs observe_early80 | 0.056 [0.000,0.167] | 0.167 [0.082,0.324] | -0.112 [-0.158,-0.082]* |
| bin_gather_share_late20 vs bin_gather_share_early80 | 0.008 [0.005,0.010] | 0.014 [0.011,0.017] | -0.006 [-0.006,-0.005]* |
| late gathers on a non-lowest lane (share) | 0.333 [0.000,0.500] (gathers counted: lowest 3, other 2) | | |
| interrupts among last 10 dispatches | 0.000 [0.000,0.000] | overall 0.000 | |

killing lanes: {'thermal,power': np.int64(2), 'power': np.int64(1)}; stale basis age p50 (ticks) mean 56.0; dispatches per unit mean 48.0, decision turns in late 20 percent mean 12.7

(* = paired difference CI excludes 0)

## terra|LATSTRESS|replay_8Hz|low (n=10; mean survival 0.769; median gap 13.2)

| quantity | late/terminal mean [ci] | early/overall mean [ci] | late minus early [ci] |
|---|---|---|---|
| stale_last10 vs stale_all | 0.650 [0.560,0.730] | 0.649 [0.620,0.677] | 0.001 [-0.080,0.077] |
| stale_late20 vs stale_early80 | 0.629 [0.553,0.705] | 0.651 [0.623,0.678] | -0.022 [-0.096,0.054] |
| fail_last15 vs fail_all | 0.007 [0.000,0.020] | 0.018 [0.013,0.024] | -0.012 [-0.022,0.004] |
| fail_late20 vs fail_early80 | 0.005 [0.000,0.014] | 0.021 [0.015,0.028] | -0.017 [-0.027,-0.003]* |
| bin_pop_idle_late20 vs bin_pop_idle_early80 | 0.349 [0.298,0.398] | 0.495 [0.469,0.519] | -0.146 [-0.202,-0.102]* |
| bin_agent_noop_late20 vs bin_agent_noop_early80 | 0.574 [0.512,0.622] | 0.697 [0.673,0.717] | -0.123 [-0.191,-0.073]* |
| cmd_idle_share_late20 vs cmd_idle_share_early80 | 0.737 [0.714,0.760] | 0.793 [0.788,0.798] | -0.055 [-0.078,-0.032]* |
| bin_staleness_late20 vs bin_staleness_early80 | 23.475 [20.835,26.434] | 18.841 [18.003,19.613] | 4.634 [1.882,7.746]* |
| observe_late20 vs observe_early80 | 0.116 [0.063,0.171] | 0.073 [0.047,0.100] | 0.043 [-0.007,0.096] |
| bin_gather_share_late20 vs bin_gather_share_early80 | 0.018 [0.016,0.021] | 0.027 [0.026,0.029] | -0.009 [-0.011,-0.006]* |
| late gathers on a non-lowest lane (share) | 0.222 [0.122,0.317] (gathers counted: lowest 50, other 17) | | |
| interrupts among last 10 dispatches | 0.000 [0.000,0.000] | overall 0.001 | |

killing lanes: {'thermal,power': np.int64(4), 'power': np.int64(3), 'biofilter': np.int64(1), 'thermal,power,biofilter': np.int64(1), 'thermal': np.int64(1)}; stale basis age p50 (ticks) mean 28.1; dispatches per unit mean 172.7, decision turns in late 20 percent mean 33.8

(* = paired difference CI excludes 0)

## luna|LATSTRESS|replay_16Hz|low (n=40; mean survival 0.367; median gap 27.0)

| quantity | late/terminal mean [ci] | early/overall mean [ci] | late minus early [ci] |
|---|---|---|---|
| stale_last10 vs stale_all | 0.404 [0.326,0.479] | 0.409 [0.347,0.467] | -0.006 [-0.043,0.034] |
| stale_late20 vs stale_early80 | 0.429 [0.342,0.514] | 0.407 [0.344,0.465] | 0.018 [-0.043,0.078] |
| fail_last15 vs fail_all | 0.050 [0.027,0.077] | 0.045 [0.029,0.063] | 0.005 [-0.008,0.017] |
| fail_late20 vs fail_early80 | 0.058 [0.025,0.099] | 0.043 [0.027,0.060] | 0.015 [-0.016,0.051] |
| bin_pop_idle_late20 vs bin_pop_idle_early80 | 0.434 [0.378,0.493] | 0.573 [0.537,0.612] | -0.139 [-0.199,-0.077]* |
| bin_agent_noop_late20 vs bin_agent_noop_early80 | 0.626 [0.585,0.672] | 0.717 [0.691,0.743] | -0.090 [-0.136,-0.042]* |
| cmd_idle_share_late20 vs cmd_idle_share_early80 | 0.666 [0.609,0.715] | 0.820 [0.778,0.843] | -0.153 [-0.193,-0.115]* |
| bin_staleness_late20 vs bin_staleness_early80 | 74.505 [52.102,115.547] | 51.706 [43.559,65.788] | 22.800 [7.179,50.935]* |
| observe_late20 vs observe_early80 | 0.253 [0.200,0.307] | 0.244 [0.204,0.287] | 0.013 [-0.016,0.040] |
| bin_gather_share_late20 vs bin_gather_share_early80 | 0.009 [0.007,0.011] | 0.012 [0.011,0.013] | -0.003 [-0.005,-0.000]* |
| late gathers on a non-lowest lane (share) | 0.263 [0.145,0.387] (gathers counted: lowest 45, other 18) | | |
| interrupts among last 10 dispatches | 0.000 [0.000,0.000] | overall 0.000 | |

killing lanes: {'thermal,power': np.int64(38), 'power': np.int64(2)}; stale basis age p50 (ticks) mean 49.0; dispatches per unit mean 36.9, decision turns in late 20 percent mean 8.4

(* = paired difference CI excludes 0)

## Cross-cell comparison of the terminal quantities

| quantity | terra|LATSTRESS|replay_16Hz|low | terra|LATSTRESS|injected_16Hz|low | terra|LATSTRESS|replay_8Hz|low | luna|LATSTRESS|replay_16Hz|low |
|---|---|---|---|---|
| stale_all | 0.621 [0.578,0.655] | 0.576 [0.371,0.680] | 0.649 [0.620,0.677] | 0.409 [0.347,0.467] |
| stale_last10 | 0.620 [0.540,0.690] | 0.667 [0.400,0.800] | 0.650 [0.560,0.730] | 0.404 [0.326,0.479] |
| fail_all | 0.053 [0.043,0.063] | 0.030 [0.020,0.037] | 0.018 [0.013,0.024] | 0.045 [0.029,0.063] |
| fail_last15 | 0.047 [0.013,0.087] | 0.044 [0.000,0.067] | 0.007 [0.000,0.020] | 0.050 [0.027,0.077] |
| bin_pop_idle_late20 | 0.449 [0.367,0.531] | 0.356 [0.194,0.476] | 0.349 [0.298,0.398] | 0.434 [0.378,0.493] |
| bin_pop_idle_early80 | 0.581 [0.564,0.595] | 0.638 [0.586,0.709] | 0.495 [0.469,0.519] | 0.573 [0.537,0.612] |
| cmd_idle_share_late20 | 0.688 [0.587,0.780] | 0.759 [0.660,0.811] | 0.737 [0.714,0.760] | 0.666 [0.609,0.715] |
| late_gather_wrong_lane_share | 0.056 [0.000,0.167] | 0.333 [0.000,0.500] | 0.222 [0.122,0.317] | 0.263 [0.145,0.387] |
| bin_staleness_late20 | 46.133 [37.448,58.055] | 31.895 [29.314,35.830] | 23.475 [20.835,26.434] | 74.505 [52.102,115.547] |
| stale_age_p50 | 48.850 [46.999,50.550] | 56.000 [53.000,60.500] | 28.150 [27.200,29.150] | 49.013 [45.837,52.538] |
- terra 16 Hz minus terra 8 Hz, stale_all: -0.028 [-0.075, 0.018]
- terra 16 Hz minus terra 8 Hz, stale_last10: -0.030 [-0.140, 0.090]
- terra 16 Hz minus terra 8 Hz, fail_all: 0.034 [0.023, 0.048] (CI excludes 0)
- terra 16 Hz minus terra 8 Hz, bin_pop_idle_late20: 0.100 [0.000, 0.190] (CI excludes 0)
- terra 16 Hz minus terra 8 Hz, late_gather_wrong_lane_share: -0.167 [-0.298, -0.006] (CI excludes 0)

## Scripted reference: heuristic LATSTRESS bins, late 20 percent vs early 80 percent (constants per K)

| K | surv | pop idle late20 | pop idle early80 | staleness late20 | staleness early80 |
|---:|---:|---:|---:|---:|---:|
| 13 | 0.521 | 0.567 | 0.581 | 15.7 | 13.4 |
| 22 | 0.469 | 0.426 | 0.685 | 26.8 | 21.3 |
| 24 | 0.461 | 0.700 | 0.657 | 23.6 | 23.2 |
| 32 | 0.372 | 0.778 | 0.626 | 31.5 | 30.9 |

## Per-unit terra 16 Hz

| unit | surv | gap | n_disp | stale_all | stale_last10 | fail_all | fail_last15 | pop idle late20 | pop idle early80 | cmd idle late20 | wrong-lane late gathers | killing lanes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| terra_LATSTRESS_injected_s203_a1 | 0.49 | 25.0 | 59 | 0.68 | 0.80 | 0.032 | 0.000 | 0.19 | 0.62 | 0.81 | 1/2 | thermal,power |
| terra_LATSTRESS_replay_f4_s203_a1 | 0.45 | 23.0 | 57 | 0.61 | 0.60 | 0.048 | 0.000 | 0.38 | 0.61 | 0.85 | 0/3 | thermal,power |
| terra_LATSTRESS_replay_f4_s206_a1 | 0.44 | 24.5 | 59 | 0.69 | 0.70 | 0.049 | 0.067 | 0.39 | 0.59 | 0.83 | 1/2 | thermal,power |
| terra_LATSTRESS_replay_f4_s210_a1 | 0.43 | 24.0 | 54 | 0.65 | 0.80 | 0.050 | 0.000 | 0.44 | 0.52 | 0.50 | 0/1 | power |
| terra_LATSTRESS_replay_f4_s201_a1 | 0.42 | 25.0 | 52 | 0.60 | 0.40 | 0.034 | 0.067 | 0.55 | 0.59 | 0.84 | 0/2 | thermal,power |
| terra_LATSTRESS_replay_f4_s209_a1 | 0.42 | 23.0 | 54 | 0.61 | 0.60 | 0.051 | 0.000 | 0.42 | 0.61 | 0.68 | 0/1 | thermal,power |
| terra_LATSTRESS_injected_s201_a1 | 0.42 | 26.0 | 50 | 0.68 | 0.80 | 0.037 | 0.067 | 0.48 | 0.59 | 0.81 | 1/2 | thermal,power |
| terra_LATSTRESS_replay_f4_s202_a1 | 0.41 | 24.0 | 50 | 0.66 | 0.50 | 0.055 | 0.200 | 0.67 | 0.60 | 0.40 | 0/1 | thermal,power |
| terra_LATSTRESS_replay_f4_s207_a1 | 0.41 | 24.5 | 47 | 0.60 | 0.60 | 0.077 | 0.067 | 0.61 | 0.59 | 0.81 | 0/2 | thermal,power |
| terra_LATSTRESS_injected_s202_a1 | 0.39 | 28.5 | 35 | 0.37 | 0.40 | 0.020 | 0.067 | 0.40 | 0.71 | 0.66 | 0/1 | power |
| terra_LATSTRESS_replay_f4_s205_a1 | 0.38 | 28.0 | 41 | 0.46 | 0.70 | 0.038 | 0.067 | 0.25 | 0.54 | 0.73 | 0/1 | power |
| terra_LATSTRESS_replay_f4_s208_a1 | 0.38 | 22.0 | 49 | 0.65 | 0.50 | 0.037 | 0.000 | 0.52 | 0.58 | 0.49 | 0/1 | power |
| terra_LATSTRESS_replay_f4_s204_a1 | 0.37 | 25.0 | 43 | 0.67 | 0.80 | 0.089 | 0.000 | 0.26 | 0.59 | 0.76 | 0/0 | power |

## Reading

Stale-basis dispatches are the norm for terra at 16 Hz, 0.62 [0.58, 0.66] of all dispatches, and exactly as common in the last ten dispatches before death (0.62; paired delta 0.00 [-0.08, 0.08]) as over the whole episode. They are just as common at 8 Hz (0.65 [0.62, 0.68]) where terra survives 0.77, so staleness is chronic and dose-invariant rather than a terminal-segment event. Failed preconditions do not rise at the end either (0.047 vs 0.053 overall). Command starvation is chronic too: by the digest's idle-span rule the agents have nothing in flight 83 percent of the time over the episode, but this falls to 69 percent in the terminal fifth (-0.14 [-0.24, -0.05]) and bin population idle falls from 0.58 to 0.45 (-0.13 [-0.22, -0.05]); the agents get busier, not more starved, as the base dies, and bin action staleness rises (31 to 46 ticks) because the last commanded actions run long. Wrong lane choices are refuted: 13 of 14 terminal gathers target the lowest-buffer lane (wrong share 0.06 [0.00, 0.17]); the deaths are double-lane collapses (thermal and power both offline at the end in 6 of 10, power in 4 of 10). The injected 16 Hz arm (n=3) does show stale share rising at the end (+0.09 [0.03, 0.12]). luna 16 Hz has a lower stale share (0.41) and a higher wrong-lane share (0.26). Reference: the gated heuristic at K=24 idles 0.67 over the episode with no terminal change.

## Verdict

Mixed. Stale dispatches are pervasive (62 percent) but not concentrated before death and no more common at the fatal dose than at the survivable one; command starvation is chronic rather than terminal and eases before death; wrong lane choices are refuted (0.06). The terminal picture is a throughput shortfall with both agents busy on the right lanes, which the hypothesis did not name.

## Episode keys for the reading pass (terminal segments of all 10 terra 16 Hz units, plus the 3 injected 16 Hz)

- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s204_a1 (surv=0.37, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s208_a1 (surv=0.38, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s205_a1 (surv=0.38, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s207_a1 (surv=0.41, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s202_a1 (surv=0.41, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s209_a1 (surv=0.42, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s201_a1 (surv=0.42, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s210_a1 (surv=0.43, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s206_a1 (surv=0.44, loss)
- misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s203_a1 (surv=0.45, loss)
- misc/seed-p_terra_inj16/seed_p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1 (surv=0.39, loss)
- misc/seed-p_terra_inj16/seed_p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1 (surv=0.42, loss)
- misc/seed-p_terra_inj16/seed_p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1 (surv=0.49, loss)