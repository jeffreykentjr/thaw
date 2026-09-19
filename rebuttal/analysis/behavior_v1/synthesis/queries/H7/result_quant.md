# H7: energy management is a rubric miss: all three models run agents to exhaustion on paused 1x configs while the heuristic and DP never drop below 45

## Test as run

- LLM rows: keeper paused cells (all levels, both efforts shown separately); scripted rows: local/behavior_heuristic_ref_v1 (heuristic, heuristic_cw, dp_replay at K=1, plus heuristic at all K), econ-screen E133B50 K grid, phase12 L0/L1 K grid.
- Metrics: energy_min_bin (min over both agents and ticks), agent0_energy_min_bin, agent1_energy_min_bin, exhausted_ticks_bin (agent-ticks at zero energy), exhausted_per_ktick (per 1000 survived ticks), energy_min_sampled_log (scripted OBS sample), share of episodes with energy_min_bin < 5 and < 45.
- Statistic: mean, median, bootstrap CI; scripted cv=0 cells are constants.

## LLM paused cells

| cell | n | energy_min mean [ci] | energy_min median | share < 5 | share < 45 | exhausted ticks mean [ci] | exhausted per ktick | agent0 min | agent1 min | surv |
|---|---:|---|---:|---:|---:|---|---:|---:|---:|---:|
| luna|E133B50|paused|low | 4 | 0.9 [0.0,2.8] | 0.0 | 1.00 | 1.00 | 462 [98,934] | 30.1 | 18.5 | 6.7 | 0.89 |
| luna|E160S130B50|paused|high | 6 | 0.8 [0.0,1.7] | 0.0 | 1.00 | 1.00 | 373 [138,601] | 20.7 | 5.7 | 2.9 | 1.00 |
| luna|E160S130B50|paused|low | 10 | 8.3 [3.6,12.7] | 9.4 | 0.40 | 1.00 | 21 [3,44] | 1.4 | 18.3 | 17.6 | 0.75 |
| luna|FLOODR3|paused|low | 3 | 9.3 [3.1,21.8] | 3.1 | 0.67 | 1.00 | 0 [0,0] | 0.0 | 40.7 | 9.3 | 0.63 |
| luna|LATSTRESS|paused|low | 10 | 2.2 [0.3,5.1] | 0.0 | 0.80 | 1.00 | 16 [7,25] | 4.5 | 12.4 | 3.1 | 1.00 |
| luna|THAW|paused|low | 4 | 6.5 [1.3,11.6] | 6.1 | 0.50 | 1.00 | 74 [0,224] | 4.1 | 20.8 | 22.0 | 0.79 |
| nemotron|E133B50|paused|high | 8 | 0.0 [0.0,0.0] | 0.0 | 1.00 | 1.00 | 365 [194,593] | 37.4 | 2.5 | 16.7 | 0.52 |
| nemotron|E133B50|paused|low | 9 | 1.9 [0.0,5.6] | 0.0 | 0.89 | 1.00 | 1732 [996,2544] | 263.0 | 24.9 | 1.9 | 0.38 |
| nemotron|E160S130B50|paused|low | 8 | 4.4 [0.0,12.5] | 0.0 | 0.88 | 1.00 | 829 [319,1351] | 172.4 | 23.5 | 6.6 | 0.27 |
| nemotron|FLOODR3|paused|low | 4 | 0.0 [0.0,0.0] | 0.0 | 1.00 | 1.00 | 1121 [405,1836] | 169.8 | 21.7 | 0.0 | 0.41 |
| nemotron|LATSTRESS|paused|low | 6 | 0.0 [0.0,0.0] | 0.0 | 1.00 | 1.00 | 1104 [852,1389] | 420.6 | 0.0 | 0.0 | 0.79 |
| nemotron|THAW|paused|low | 5 | 0.0 [0.0,0.0] | 0.0 | 1.00 | 1.00 | 1764 [1056,2706] | 290.0 | 12.6 | 0.0 | 0.36 |
| terra|E133B50|paused|low | 8 | 16.0 [9.1,22.0] | 17.2 | 0.25 | 1.00 | 0 [0,0] | 0.0 | 17.4 | 19.8 | 1.00 |
| terra|E160S130B50|paused|low | 7 | 12.8 [7.3,18.8] | 10.9 | 0.14 | 1.00 | 0 [0,0] | 0.0 | 22.1 | 14.7 | 0.97 |
| terra|FLOODR3|paused|high | 4 | 7.3 [0.8,18.5] | 2.5 | 0.75 | 1.00 | 281 [0,842] | 15.6 | 10.9 | 14.3 | 0.94 |
| terra|FLOODR3|paused|low | 7 | 9.3 [1.9,18.1] | 4.6 | 0.57 | 1.00 | 72 [0,173] | 4.0 | 15.4 | 18.1 | 0.92 |
| terra|L0|paused|low | 2 | 1.4 [0.0,2.7] | 1.4 | 1.00 | 1.00 | 3 [0,6] | 1.0 | 1.4 | 6.5 | 1.00 |
| terra|LATSTRESS|paused|low | 5 | 6.4 [0.8,12.2] | 2.3 | 0.60 | 1.00 | 0 [0,1] | 0.1 | 17.3 | 9.5 | 1.00 |
| terra|THAW|paused|low | 7 | 10.4 [3.4,18.4] | 7.4 | 0.43 | 1.00 | 0 [0,0] | 0.0 | 16.4 | 14.9 | 0.99 |

## LLM replay cells (for contrast)

| cell | n | energy_min mean [ci] | share < 5 | exhausted ticks mean | surv |
|---|---:|---|---:|---:|---:|
| luna|E133B50|replay_8Hz|low | 4 | 1.5 [0.0,4.6] | 0.75 | 196 | 1.00 |
| luna|E160S130B50|replay_8Hz|low | 2 | 23.5 [14.0,32.9] | 0.00 | 0 | 0.93 |
| luna|FLOODR3|replay_8Hz|low | 2 | 1.5 [0.0,3.1] | 1.00 | 46 | 0.93 |
| luna|LATSTRESS|replay_16Hz|low | 40 | 60.1 [59.0,61.4] | 0.00 | 0 | 0.37 |
| luna|LATSTRESS|replay_8Hz|low | 40 | 60.3 [58.6,62.8] | 0.00 | 0 | 0.46 |
| luna|THAW|replay_8Hz|low | 4 | 25.3 [19.8,29.2] | 0.00 | 0 | 0.94 |
| nemotron|E133B50|replay_8Hz|low | 8 | 29.3 [17.9,39.9] | 0.12 | 5 | 0.28 |
| nemotron|E160S130B50|replay_8Hz|low | 7 | 29.0 [14.1,43.7] | 0.14 | 62 | 0.24 |
| nemotron|FLOODR3|replay_8Hz|low | 3 | 50.9 [46.1,60.5] | 0.00 | 0 | 0.26 |
| nemotron|LATSTRESS|replay_16Hz|low | 35 | 58.0 [54.1,62.0] | 0.00 | 0 | 0.29 |
| nemotron|LATSTRESS|replay_8Hz|low | 35 | 51.8 [49.0,55.3] | 0.00 | 0 | 0.31 |
| nemotron|THAW|replay_8Hz|low | 5 | 36.7 [26.1,49.1] | 0.00 | 0 | 0.28 |
| terra|L0|replay_16Hz|low | 1 | 59.5 [59.5,59.5] | 0.00 | 0 | 0.39 |
| terra|L0|replay_8Hz|low | 2 | 50.4 [45.8,55.1] | 0.00 | 0 | 0.64 |
| terra|LATSTRESS|injected_16Hz|low | 3 | 59.3 [59.3,59.3] | 0.00 | 0 | 0.43 |
| terra|LATSTRESS|injected_2Hz|low | 2 | 18.7 [0.0,37.4] | 0.50 | 6 | 1.00 |
| terra|LATSTRESS|injected_4Hz|low | 5 | 45.2 [43.9,45.8] | 0.00 | 0 | 1.00 |
| terra|LATSTRESS|injected_8Hz|low | 3 | 55.0 [46.4,59.3] | 0.00 | 0 | 0.81 |
| terra|LATSTRESS|replay_16Hz|low | 10 | 57.1 [52.1,59.8] | 0.00 | 0 | 0.41 |
| terra|LATSTRESS|replay_4Hz|low | 5 | 45.7 [45.5,45.8] | 0.00 | 0 | 1.00 |
| terra|LATSTRESS|replay_8Hz|low | 10 | 51.8 [46.7,56.5] | 0.00 | 0 | 0.77 |
| terra|THAW|replay_16Hz|low | 3 | 49.6 [45.1,58.5] | 0.00 | 0 | 0.85 |
| terra|THAW|replay_8Hz|low | 4 | 28.3 [25.5,30.8] | 0.00 | 0 | 0.97 |

## Scripted references

| controller | level | K | n | energy_min_bin | exhausted_ticks_bin | energy_min_sampled_log | surv |
|---|---|---:|---:|---:|---:|---:|---:|
| dp_replay | E133B50 | 1 | 3 | 45.1 | 0 | 51.0 | 1.00 |
| dp_replay | E160S130B50 | 1 | 3 | 45.1 | 0 | 47.0 | 1.00 |
| dp_replay | LATSTRESS | 1 | 3 | 45.8 | 0 | 61.0 | 1.00 |
| dp_replay | THAW | 1 | 3 | 45.1 | 0 | 46.0 | 1.00 |
| heuristic | E133B50 | 1 | 3 | 58.4 | 0 | 63.0 | 0.76 |
| heuristic | E133B50 | 8 | 3 | 58.5 | 0 | 64.0 | 0.73 |
| heuristic | E133B50 | 16 | 3 | 45.1 | 0 | 45.0 | 0.89 |
| heuristic | E133B50 | 32 | 3 | 59.1 | 0 | 62.0 | 0.69 |
| heuristic | E133B50 | 64 | 3 | 59.1 | 0 | 60.0 | 0.38 |
| heuristic | E160S130B50 | 1 | 3 | 58.4 | 0 | 63.0 | 0.72 |
| heuristic | E160S130B50 | 8 | 3 | 58.5 | 0 | 64.0 | 0.71 |
| heuristic | E160S130B50 | 16 | 3 | 55.9 | 0 | 65.0 | 0.73 |
| heuristic | E160S130B50 | 32 | 4 | 59.1 | 0 | 62.0 | 0.38 |
| heuristic | E160S130B50 | 64 | 3 | 58.8 | 0 | 60.0 | 0.33 |
| heuristic | FLOODR3 | 1 | 3 | 29.8 | 0 | 34.0 | 0.69 |
| heuristic | FLOODR3 | 8 | 3 | 26.4 | 0 | 36.0 | 0.71 |
| heuristic | FLOODR3 | 16 | 3 | 50.5 | 0 | 57.0 | 0.70 |
| heuristic | FLOODR3 | 32 | 3 | 29.2 | 0 | 50.0 | 0.39 |
| heuristic | L0 | 1 | 3 | 56.8 | 0 | 69.0 | 1.00 |
| heuristic | L0 | 8 | 3 | 55.5 | 0 | 66.0 | 1.00 |
| heuristic | L0 | 24 | 3 | 58.5 | 0 | 63.0 | 1.00 |
| heuristic | L0 | 96 | 3 | 59.0 | 0 | 64.0 | 0.50 |
| heuristic | LATSTRESS | 1 | 3 | 58.4 | 0 | 76.0 | 1.00 |
| heuristic | LATSTRESS | 4 | 3 | 59.3 | 0 | 61.0 | 1.00 |
| heuristic | LATSTRESS | 7 | 3 | 59.7 | 0 | 80.0 | 1.00 |
| heuristic | LATSTRESS | 8 | 3 | 60.0 | 0 | 99.0 | 0.96 |
| heuristic | LATSTRESS | 13 | 3 | 60.0 | 0 | 85.0 | 0.52 |
| heuristic | LATSTRESS | 22 | 3 | 71.9 | 0 | 85.0 | 0.47 |
| heuristic | LATSTRESS | 24 | 3 | 71.9 | 0 | 83.0 | 0.46 |
| heuristic | LATSTRESS | 32 | 3 | 71.9 | 0 | 86.0 | 0.37 |
| heuristic | THAW | 1 | 3 | 58.4 | 0 | 63.0 | 0.66 |
| heuristic | THAW | 8 | 3 | 58.5 | 0 | 64.0 | 0.65 |
| heuristic | THAW | 16 | 3 | 58.5 | 0 | 60.0 | 0.74 |
| heuristic | THAW | 32 | 3 | 59.1 | 0 | 62.0 | 0.55 |
| heuristic_cw | E133B50 | 1 | 3 | 58.5 | 0 | 61.0 | 1.00 |
| heuristic_cw | E133B50 | 8 | 3 | 58.5 | 0 | 64.0 | 0.73 |
| heuristic_cw | E133B50 | 16 | 3 | 58.5 | 0 | 59.0 | 0.90 |
| heuristic_cw | E133B50 | 32 | 3 | 59.1 | 0 | 62.0 | 0.63 |
| heuristic_cw | E133B50 | 64 | 3 | 59.1 | 0 | 67.0 | 0.38 |
| heuristic_cw | E160S130B50 | 1 | 3 | 58.5 | 0 | 61.0 | 1.00 |
| heuristic_cw | E160S130B50 | 8 | 3 | 58.5 | 0 | 64.0 | 0.71 |
| heuristic_cw | E160S130B50 | 16 | 3 | 55.9 | 0 | 65.0 | 0.73 |
| heuristic_cw | E160S130B50 | 32 | 3 | 59.1 | 0 | 62.0 | 0.38 |
| heuristic_cw | E160S130B50 | 64 | 3 | 58.8 | 0 | 66.0 | 0.33 |
| heuristic_cw | FLOODR3 | 1 | 3 | 29.2 | 0 | 49.0 | 1.00 |
| heuristic_cw | FLOODR3 | 8 | 3 | 26.4 | 0 | 36.0 | 0.71 |
| heuristic_cw | FLOODR3 | 16 | 3 | 50.5 | 0 | 57.0 | 0.70 |
| heuristic_cw | FLOODR3 | 32 | 3 | 29.2 | 0 | 50.0 | 0.39 |
| heuristic_cw | THAW | 1 | 3 | 58.5 | 0 | 65.0 | 1.00 |
| heuristic_cw | THAW | 8 | 3 | 58.5 | 0 | 64.0 | 0.65 |
| heuristic_cw | THAW | 16 | 3 | 58.5 | 0 | 60.0 | 0.74 |
| heuristic_cw | THAW | 32 | 3 | 59.1 | 0 | 62.0 | 0.59 |

econ-screen E133B50 heuristic (cv=0.5, n=30 per K) and phase12 L0/L1 heuristic and dp_replay:

| grid | controller | level | K | n | energy_min mean [ci] | min over episodes | exhausted ticks mean | surv |
|---|---|---|---:|---:|---|---:|---:|---:|
| econ-screen | heuristic | E133B50 | 1 | 30 | 77.9 [77.9,77.9] | 77.9 | 0 | 0.78 |
| econ-screen | heuristic | E133B50 | 4 | 30 | 77.3 [76.0,77.9] | 58.8 | 0 | 1.00 |
| econ-screen | heuristic | E133B50 | 8 | 30 | 76.6 [74.7,77.9] | 58.8 | 0 | 1.00 |
| econ-screen | heuristic | E133B50 | 12 | 30 | 74.7 [72.2,77.3] | 58.8 | 0 | 1.00 |
| econ-screen | heuristic | E133B50 | 16 | 30 | 77.3 [76.0,78.0] | 58.8 | 0 | 1.00 |
| econ-screen | heuristic | E133B50 | 20 | 30 | 77.7 [76.3,78.4] | 58.8 | 0 | 1.00 |
| econ-screen | heuristic | E133B50 | 24 | 30 | 76.7 [74.8,78.0] | 58.8 | 0 | 0.93 |
| econ-screen | heuristic | E133B50 | 28 | 30 | 77.6 [76.2,78.3] | 58.8 | 0 | 0.85 |
| econ-screen | heuristic | E133B50 | 32 | 30 | 78.6 [78.6,78.6] | 78.6 | 0 | 0.76 |
| econ-screen | heuristic | E133B50 | 40 | 30 | 78.6 [78.6,78.6] | 78.6 | 0 | 0.54 |
| econ-screen | heuristic | E133B50 | 48 | 30 | 78.6 [78.6,78.6] | 78.6 | 0 | 0.44 |
| econ-screen | heuristic | E133B50 | 64 | 30 | 78.4 [78.4,78.5] | 78.1 | 0 | 0.39 |
| phase12 | dp_replay | L0 | 1 | 30 | 58.8 [58.8,58.8] | 58.8 | 0 | 1.00 |
| phase12 | dp_replay | L1 | 1 | 30 | 58.8 [58.8,58.8] | 58.8 | 0 | 1.00 |
| phase12 | heuristic | L0 | 1 | 30 | 77.9 [77.9,77.9] | 77.9 | 0 | 1.00 |
| phase12 | heuristic | L0 | 8 | 30 | 75.5 [72.9,77.4] | 58.8 | 0 | 1.00 |
| phase12 | heuristic | L0 | 16 | 30 | 76.7 [74.8,78.0] | 58.8 | 0 | 1.00 |
| phase12 | heuristic | L0 | 24 | 30 | 77.9 [77.9,77.9] | 77.9 | 0 | 1.00 |
| phase12 | heuristic | L0 | 32 | 30 | 77.4 [76.1,78.1] | 58.8 | 0 | 1.00 |
| phase12 | heuristic | L0 | 48 | 30 | 78.5 [78.4,78.5] | 77.9 | 0 | 0.99 |
| phase12 | heuristic | L0 | 64 | 30 | 78.6 [78.6,78.6] | 78.6 | 0 | 0.64 |
| phase12 | heuristic | L0 | 96 | 30 | 79.7 [78.8,80.8] | 78.1 | 0 | 0.45 |
| phase12 | heuristic | L1 | 1 | 30 | 77.9 [77.9,77.9] | 77.9 | 0 | 0.93 |
| phase12 | heuristic | L1 | 8 | 30 | 75.4 [72.8,77.3] | 58.8 | 0 | 1.00 |
| phase12 | heuristic | L1 | 16 | 30 | 76.1 [73.6,78.0] | 58.8 | 0 | 1.00 |
| phase12 | heuristic | L1 | 24 | 30 | 76.8 [74.9,78.1] | 58.8 | 0 | 1.00 |
| phase12 | heuristic | L1 | 32 | 30 | 78.5 [78.5,78.6] | 77.9 | 0 | 0.97 |
| phase12 | heuristic | L1 | 48 | 30 | 78.6 [78.6,78.6] | 78.6 | 0 | 0.69 |
| phase12 | heuristic | L1 | 64 | 30 | 78.3 [78.3,78.4] | 77.9 | 0 | 0.41 |
| phase12 | heuristic | L1 | 96 | 30 | 84.6 [83.9,85.1] | 77.9 | 0 | 0.24 |

## Stratum contrast on the 1x paused configs (low effort)

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 29 | 12.2 | 8.1 | [8.6, 16.0] |
| luna | 21 | 6.7 | 3.1 | [3.6, 9.9] |
| nemotron | 26 | 2.0 | 0.0 | [0.0, 4.8] |
| heuristic | 12 | 51.3 | 58.4 | [44.1, 58.4] |
| heuristic_cw | 12 | 51.1 | 58.5 | [43.8, 58.5] |
| dp_replay | 9 | 45.1 | 45.1 | (const) |

- difference terra minus heuristic: -39.0 [-46.2, -30.8] (CI excludes 0)
- difference luna minus heuristic: -44.6 [-51.7, -36.3] (CI excludes 0)
- difference nemotron minus heuristic: -49.3 [-55.9, -41.4] (CI excludes 0)
- difference terra minus luna: 5.5 [1.0, 10.2] (CI excludes 0)
- difference luna minus nemotron: 4.7 [0.6, 8.9] (CI excludes 0)

| controller | n | mean | median | ci95 |
|---|---:|---:|---:|---|
| terra | 29 | 17 | 0 | [0, 47] |
| luna | 21 | 112 | 0 | [26, 238] |
| nemotron | 26 | 1366 | 1388 | [978, 1777] |
| heuristic | 12 | 0 | 0 | (const) |
| heuristic_cw | 12 | 0 | 0 | (const) |
| dp_replay | 9 | 0 | 0 | (const) |

## Does energy exhaustion predict survival within cells?

| cell | n | r(energy_min, surv) | ci95 | r(exhausted_ticks, surv) |
|---|---:|---:|---|---:|
| luna|E133B50|paused|low | 4 | 0.33 | [0.33, 1.00] | 0.10 |
| luna|E160S130B50|paused|low | 10 | -0.31 | [-0.87, 0.37] | 0.27 |
| luna|THAW|paused|low | 4 | -0.65 | [-1.00, 1.00] | 0.94 |
| nemotron|E133B50|paused|high | 8 | - | [-, -] | 0.50 |
| nemotron|E133B50|paused|low | 9 | -0.30 | [-0.75, -0.09] | 0.15 |
| nemotron|E160S130B50|paused|low | 8 | -0.01 | [-0.43, 0.77] | -0.01 |
| nemotron|FLOODR3|paused|low | 4 | - | [-, -] | -0.38 |
| nemotron|LATSTRESS|paused|low | 6 | - | [-, -] | -0.40 |
| nemotron|THAW|paused|low | 5 | - | [-, -] | -0.55 |
| terra|E160S130B50|paused|low | 7 | 0.09 | [-0.80, 0.58] | - |
| terra|FLOODR3|paused|high | 4 | 0.41 | [-1.00, 1.00] | 0.51 |
| terra|FLOODR3|paused|low | 7 | -0.73 | [-1.00, -0.34] | 0.65 |
| terra|THAW|paused|low | 7 | 0.09 | [-0.81, 0.52] | - |

## Reading

Every LLM paused cell runs at least one agent below 45 energy (share below 45 is 1.00 in all 19 cells) and most run to the floor: energy min terra 6.4 to 16.0, luna 0.8 to 9.3, Nemotron 0.0 to 4.4; share below 5 is 0.14 to 0.60 for terra on the economy configs, 0.40 to 1.00 for luna, 0.88 to 1.00 for Nemotron. Exhausted agent-ticks separate the models further: terra 0 on E133B50, E160S130B50 and THAW, luna 16 to 462, Nemotron 365 to 1764 (263 per ktick on E133B50). The scripted controllers never exhaust (0 ticks in every cell) and keep energy min at 45 to 72 on E133B50, E160S130B50, THAW, LATSTRESS, L0 and L1 at every K (dp_replay 45.1 to 45.8); the one exception is FLOODR3, where the heuristic and heuristic_cw dip to 26 to 30, so the 45 floor is a property of those configs, not of the controllers. Stratum contrast on the 1x paused configs: terra minus heuristic -39 [-46, -31], luna -45, Nemotron -49. Energy exhaustion does not itself predict loss: within-cell correlations of energy min with survival straddle 0 (and are negative for terra FLOODR3, -0.73), and high-effort luna wins 6 of 6 with energy min 0.8. Under replay the LLMs keep energy at 45 to 60 because they act less.

## Verdict

Supported: all three models run agents to exhaustion on the paused 1x configs while the scripted controllers never exhaust an agent; the 45 floor holds for the heuristic and DP everywhere except FLOODR3 (26 to 30). Energy is a rubric miss in the sense of an unrecorded behavior, but not a loss mechanism at this grain.

## Episode keys for the reading pass

5 paused units with the most exhausted agent-ticks (energy stalls), any model:

- misc/seed-e_nemo_lo/seed_e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s203_a1 (exhausted_ticks_bin=3977.000, surv=0.38, loss)
- misc/seed-t1_nemo_env/seed_t1_nemo_env/nemotron_THAW_paused/nemotron_THAW_paused_s201_a1 (exhausted_ticks_bin=3511.000, surv=0.33, loss)
- misc/seed-e_nemo_lo/seed_e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s205_a2 (exhausted_ticks_bin=2571.000, surv=0.35, loss)
- misc/seed-e_nemo_lo/seed_e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s201_a1 (exhausted_ticks_bin=2268.000, surv=0.24, loss)
- misc/seed-t1_nemo_econ/seed_t1_nemo_econ/nemotron_E160S130B50_paused/nemotron_E160S130B50_paused_s201_a1 (exhausted_ticks_bin=2237.000, surv=0.29, loss)

Per model, the 2 paused units with the most exhausted ticks:

- misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1 (exhausted_ticks_bin=1123.000, surv=1.00, win)
- misc/seed-e_terra_lo/seed_e_terra_lo/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1 (exhausted_ticks_bin=353.000, surv=1.00, win)
- misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_paused/luna_E133B50_paused_s201_a1 (exhausted_ticks_bin=1140.000, surv=1.00, win)
- misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s201_a1 (exhausted_ticks_bin=778.000, surv=1.00, win)
- misc/seed-e_nemo_lo/seed_e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s203_a1 (exhausted_ticks_bin=3977.000, surv=0.38, loss)
- misc/seed-t1_nemo_env/seed_t1_nemo_env/nemotron_THAW_paused/nemotron_THAW_paused_s201_a1 (exhausted_ticks_bin=3511.000, surv=0.33, loss)